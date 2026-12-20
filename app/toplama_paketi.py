"""Dağıtık bilgi toplama: sunucu toplar, GitHub işler (V7 dağıtık toplama talimatı, 13 Aralık 2026).

Sunucu her bilgi türünü (haber, bilimsel, istatistik, iklim, maliyet, fenoloji, hayvancılık, teknoloji, belge) bir
**paket zarfına** koyar ve kendi giden kutusunda (`<state>/outbox/`) saklar. Zarf: tür, kaynak, tarih, lisans, sürüm,
doğrulama durumu (her zaman `aday`: bilimsel doğrulama GitHub'da, kesin bilgi değildir), kayıt sayısı ve kayıtların
SHA-256 özeti. Paket kimliği içerikten türer: aynı içerik iki kez paketlenirse aynı kimliği alır.

Aktarım (iş akışı dondurması sürerken mevcut kanal): `server_sync export` giden kutusundaki paketleri en eskiden
başlayarak bütçe kadar `latest.json`'a koyar; `server-sync.yml` paketi SSH ile yalnız okuyarak çeker; `ingest` her
paketi SHA-256 ile doğrular, `server_packages` tablosuna kimliğiyle bir kez yazar (tekrar gelen paket ikinci kayıt
oluşturmaz) ve türün birleştiricisine verir. Onay hazinenin kendisidir: sunucu her döngü başında `data` dalından
hazineyi indirir; `onaylari_uygula` yalnız `server_packages`'ta kimliği ve özeti eşleşen paketleri giden kutusundan
siler. Onaylanmayan paket kalır ve sonraki dışa aktarımda yeniden gönderilir (kontrollü yeniden deneme). Okunurken
özeti tutmayan dosya silinmez, `outbox/bozuk/` klasörüne alınır.

Hazineye tek yazar GitHub'daki birleştirme sürecidir; sunucu hazineye yazmaz.
"""
from app.consistency import open_archive_db
import gzip
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Ortak bilgi hazinesi"
TURLER = ("haber", "kaynak_durumu", "bilimsel", "istatistik", "iklim", "maliyet", "fenoloji", "hayvancilik",
          "teknoloji", "belge")
DOGRULAMA = "aday"
PAKET_BUTCESI = 40_000_000  # dışa aktarımda paketlerin açık JSON toplamı (sıkıştırılmış paket sınırı 30 MB)
PKG_DDL = ("CREATE TABLE IF NOT EXISTS server_packages (paket_id VARCHAR PRIMARY KEY, tur VARCHAR, kaynak VARCHAR, "
           "tarih VARCHAR, lisans VARCHAR, surum VARCHAR, sha256 VARCHAR, kayit_sayisi INTEGER, dogrulama VARCHAR, "
           "alindi TIMESTAMP, sonuc JSON)")
ORTAM_DDL = ("CREATE TABLE IF NOT EXISTS kaynak_ortam_basari (name VARCHAR, ortam VARCHAR, gun DATE, deneme INTEGER, "
             "basari INTEGER, son_hata VARCHAR, son_basari VARCHAR, PRIMARY KEY (name, ortam, gun))")
ORTAMLAR = ("github", "sunucu")


def ozet(kayitlar):
    """Kayıtların kanonik JSON'unun SHA-256'sı (anahtar sırası ve boşluktan bağımsız)."""
    return hashlib.sha256(json.dumps(kayitlar, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()


def zarf(tur, kaynak, kayitlar, tarih, lisans, surum, kaynak_adresi=None, ek=None):
    if tur not in TURLER:
        raise ValueError(f"Bilinmeyen bilgi türü: {tur}")
    if not isinstance(kayitlar, list):
        raise ValueError("Kayıtlar liste olmalı")
    sha = ozet(kayitlar)
    return {"paket_id": hashlib.sha256(f"{tur}|{kaynak}|{sha}".encode()).hexdigest()[:32], "tur": tur,
            "kaynak": str(kaynak), "kaynak_adresi": kaynak_adresi, "tarih": str(tarih), "lisans": str(lisans or "belirtilmedi"),
            "surum": str(surum or ""), "dogrulama": DOGRULAMA, "kayit_sayisi": len(kayitlar), "sha256": sha,
            "olusturma": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "ek": ek or {}, "kayitlar": kayitlar}


def dogrula(z):
    """Zarfın yapısı ve özeti; bozuksa ValueError (kayıt yazılmaz, onay verilmez, paket yeniden gelir)."""
    if not isinstance(z, dict) or z.get("tur") not in TURLER or not isinstance(z.get("kayitlar"), list):
        raise ValueError("Geçersiz paket zarfı")
    if z.get("dogrulama") != DOGRULAMA:
        raise ValueError("Sunucu paketi yalnız aday bilgi taşır")
    if len(str(z.get("paket_id", ""))) != 32 or z.get("kayit_sayisi") != len(z["kayitlar"]) or ozet(z["kayitlar"]) != z.get("sha256"):
        raise ValueError(f"Paket özeti tutmuyor: {z.get('paket_id')}")
    beklenen = hashlib.sha256(f"{z['tur']}|{z['kaynak']}|{z['sha256']}".encode()).hexdigest()[:32]
    if beklenen != z["paket_id"]:
        raise ValueError(f"Paket kimliği içerikle uyuşmuyor: {z.get('paket_id')}")
    return z


# --- Tablo farkı: sunucu toplayıcılarının hazineye yazdığı yeni satırlar ---------------------------------------
# Sunucu döngüsü hazinenin data dalı kopyasıyla başlar (taban), toplayıcılar ona yazar; döngü sonunda tabanda olmayan
# satırlar türüne göre paketlenir. Yalnız TOPLAYICI çıktısı tabloları: işleme çıktıları (karşılaştırma, çapraz
# doğrulama, analiz kuyruğu) GitHub'da üretilir. Hepsinin birincil anahtarı var: GitHub'da INSERT OR IGNORE.
TABLO_TURLERI = {"knowledge_entries": "bilimsel", "indicator_observations": "istatistik",
                 "indicator_verifications": "istatistik", "open_data_records": "istatistik",
                 "cost_observations": "maliyet", "cost_doc_progress": "maliyet", "livestock_records": "hayvancilik",
                 "livestock_versions": "hayvancilik", "livestock_identity": "hayvancilik", "source_files": "belge"}
TABLO_SINIRI = 50_000  # paket başına satır; aşılırsa bölünür


def _jsonla(v):
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    if isinstance(v, (list, tuple)):
        return [_jsonla(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _jsonla(x) for k, x in v.items()}
    return str(v)  # tarih, zaman, ondalık


def tablo_farki(taban, guncel):
    """{tablo: (ddl, sütunlar, [satır dict])}: güncel kopyada olup tabanda olmayan satırlar (izinli tablolar)."""
    import duckdb
    out = {}
    with open_archive_db(str(guncel), read_only=True) as db:
        var = {r[0]: r[1] for r in db.execute("SELECT table_name, sql FROM duckdb_tables() WHERE database_name = current_database()").fetchall()}
        db.execute(f"ATTACH '{Path(taban).resolve()}' AS taban (READ_ONLY)")
        tabanda = {r[0] for r in db.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = 'taban'").fetchall()}
        for t in TABLO_TURLERI:
            if t not in var:
                continue
            cols = [r[0] for r in db.execute(f"DESCRIBE {t}").fetchall()]
            liste = ", ".join(f'"{c}"' for c in cols)
            q = f"SELECT {liste} FROM {t}" + (f" EXCEPT SELECT {liste} FROM taban.{t}" if t in tabanda else "")
            rows = [dict(zip(cols, (_jsonla(v) for v in r))) for r in db.execute(q).fetchall()]
            if rows:
                out[t] = (var[t], cols, rows)
    return out


def tablo_paketleri(state, taban, guncel, ts, gun, surum):
    """Tablo farkını giden kutusuna paketler; paket kimlikleri döner."""
    ids = []
    for t, (ddl, cols, rows) in tablo_farki(taban, guncel).items():
        for i in range(0, len(rows), TABLO_SINIRI):
            z = zarf(TABLO_TURLERI[t], f"tablo:{t}@{ts}#{i // TABLO_SINIRI}", rows[i:i + TABLO_SINIRI], gun,
                     "satırdaki kaynağın koşulları (source/url alanı)", surum, ek={"tablo": t, "ddl": ddl, "sutunlar": cols})
            kutuya_koy(state, z)
            ids.append(z["paket_id"])
    return ids


def tablo_birlestir(z, arsiv):
    """Tablo paketini hazinedeki aynı tabloya ekler (INSERT OR IGNORE: tekrar gelen satır ikinci kayıt olmaz)."""
    import duckdb
    ek = z.get("ek") or {}
    t = ek.get("tablo")
    if TABLO_TURLERI.get(t) != z["tur"]:
        raise ValueError(f"İzinsiz tablo ya da tür: {t} / {z['tur']}")
    ddl = str(ek.get("ddl") or "")
    with open_archive_db(str(arsiv)) as db:
        if t not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            if not ddl.upper().startswith(f"CREATE TABLE {t.upper()}(") and not ddl.upper().startswith(f"CREATE TABLE {t.upper()} ("):
                raise ValueError(f"Tablo şeması geçersiz: {t}")
            db.execute(ddl)
        hedef = {r[0] for r in db.execute(f"DESCRIBE {t}").fetchall()}
        cols = [c for c in ek.get("sutunlar") or [] if c in hedef]
        if not cols or set(ek["sutunlar"]) - hedef:
            raise ValueError(f"Şema farkı: {t} ({sorted(set(ek.get('sutunlar') or []) - hedef)})")
        once = db.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        liste = ", ".join(f'"{c}"' for c in cols)
        db.executemany(f"INSERT OR IGNORE INTO {t} ({liste}) VALUES ({', '.join('?' * len(cols))})",
                       [[r.get(c) for c in cols] for r in z["kayitlar"]])
        yeni = db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] - once
    return {"tablo": t, "gelen": len(z["kayitlar"]), "yeni": yeni, "zaten_vardi": len(z["kayitlar"]) - yeni}


# --- Sunucu: giden kutusu -------------------------------------------------------------------------------------

def _kutu(state):
    return Path(state) / "outbox"


def kutuya_koy(state, z):
    """Atomik yazım; aynı kimlikli paket zaten varsa dokunulmaz. Yol döner."""
    d = _kutu(state)
    d.mkdir(parents=True, exist_ok=True)
    yol = d / f"{z['paket_id']}.json.gz"
    if yol.exists():
        return yol
    tmp = yol.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False)
    os.replace(tmp, yol)
    return yol


def kutudakiler(state, butce=PAKET_BUTCESI):
    """En eski paketten başlayarak bütçe kadar doğrulanmış zarf; bozuk dosya `bozuk/` klasörüne taşınır."""
    d = _kutu(state)
    if not d.exists():
        return [], {"bekleyen": 0, "bozuk": 0, "gonderilen": 0, "ertelenen": 0}
    dosyalar = sorted(d.glob("*.json.gz"), key=lambda p: (p.stat().st_mtime, p.name))
    secilen, toplam, bozuk = [], 0, 0
    for p in dosyalar:
        try:
            with gzip.open(p, "rt", encoding="utf-8") as f:
                z = dogrula(json.load(f))
        except (OSError, ValueError, EOFError):
            (d / "bozuk").mkdir(exist_ok=True)
            os.replace(p, d / "bozuk" / p.name)
            bozuk += 1
            continue
        boy = len(json.dumps(z, ensure_ascii=False))
        if secilen and toplam + boy > butce:
            continue
        secilen.append(z)
        toplam += boy
    bekleyen = len(dosyalar) - bozuk
    return secilen, {"bekleyen": bekleyen, "bozuk": bozuk, "gonderilen": len(secilen), "ertelenen": bekleyen - len(secilen)}


def onaylari_uygula(state, arsiv):
    """Hazinede (data dalından indirilen kopya) kimliği ve özeti eşleşen paketleri giden kutusundan siler."""
    d = _kutu(state)
    if not d.exists() or not Path(arsiv).exists():
        return 0
    import duckdb
    with open_archive_db(str(arsiv), read_only=True) as db:
        if "server_packages" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return 0
        onay = dict(db.execute("SELECT paket_id, sha256 FROM server_packages").fetchall())
    silinen = 0
    for p in d.glob("*.json.gz"):
        pid = p.name.split(".")[0]
        if pid not in onay:
            continue
        try:
            with gzip.open(p, "rt", encoding="utf-8") as f:
                sha = json.load(f).get("sha256")
        except (OSError, ValueError, EOFError):
            continue
        if sha == onay[pid]:
            p.unlink()
            silinen += 1
    return silinen


# --- Kaynak erişim hafızası: ortam başına başarı ---------------------------------------------------------------

def ortam_kaydet(db, ortam, kaynaklar, gun, ts=None):
    """Bir okuma turunun kaynak sonuçlarını (ad, durum, hata) ortam ve gün başına biriktirir."""
    if ortam not in ORTAMLAR:
        raise ValueError(f"Bilinmeyen ortam: {ortam}")
    db.execute(ORTAM_DDL)
    for k in kaynaklar:
        if k.get("status") == "sunucuda":
            continue  # bu ortam denemedi
        ok = int(k.get("status") == "ok")
        db.execute("INSERT INTO kaynak_ortam_basari VALUES (?,?,?,1,?,?,?) ON CONFLICT (name, ortam, gun) DO UPDATE SET "
                   "deneme = deneme + 1, basari = basari + excluded.basari, "
                   "son_hata = CASE WHEN excluded.basari = 1 THEN son_hata ELSE excluded.son_hata END, "
                   "son_basari = coalesce(excluded.son_basari, son_basari)",
                   [k["name"], ortam, gun, ok, None if ok else str(k.get("error") or k.get("status") or "")[:160],
                    ts if ok else None])


def oranlar(db, gun_sayisi=7):
    """{kaynak: {ortam: {deneme, basari, oran, son_basari}}} son `gun_sayisi` gün (salt okunur bağlantıda da)."""
    if "kaynak_ortam_basari" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
        return {}
    out = {}
    for name, ortam, den, bas, son in db.execute(
            "SELECT name, ortam, sum(deneme), sum(basari), max(son_basari) FROM kaynak_ortam_basari "
            "WHERE gun >= current_date - ?::INTEGER GROUP BY 1, 2", [gun_sayisi]).fetchall():
        out.setdefault(name, {})[ortam] = {"deneme": int(den), "basari": int(bas), "oran": round(bas / den, 3) if den else None,
                                           "son_basari": son}
    return out


# Toplama ilkesi (editör kararı, 13 Aralık 2026): kaynaklar sunucudan okunur, GitHub yalnız yayın (data dalı, arşiv,
# inceleme) için kullanılır. `sunucu`: sunucunun denediği her kaynak GitHub'da sorgulanmaz; `karma`: eski düzen
# (sunucu son 3 günde en az yarı yarıya başarılı ve taze değilse GitHub okur).
TOPLAMA_ILKESI = "sunucu"


def yonlendirme(db, simdi=None, en_az_oran=0.5, tazelik_saat=24, ilke=None):
    """Kaynak → okuyacak ortam. `sunucu` ilkesinde sunucunun son 3 günde denediği her kaynak `sunucu`dur (başarısız
    kaynak da; onarımı sunucuda yapılır). `karma` ilkesinde sunucu yeterince başarılı ve taze değilse `github`."""
    ilke = ilke or TOPLAMA_ILKESI
    simdi = simdi or datetime.now(timezone.utc)
    out = {}
    for name, o in oranlar(db, 3).items():
        s = o.get("sunucu") or {}
        if ilke == "sunucu":
            out[name] = "sunucu" if s.get("deneme") else "github"
            continue
        taze = False
        if s.get("son_basari"):
            try:
                t = datetime.strptime(s["son_basari"], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
                taze = (simdi - t).total_seconds() <= tazelik_saat * 3600
            except ValueError:
                taze = False
        out[name] = "sunucu" if s.get("oran") is not None and s["oran"] >= en_az_oran and taze else "github"
    return out


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Dağıtık toplama: giden kutusu ve onay")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("onay", help="Sunucuda: hazinede onaylanan paketleri giden kutusundan sil")
    o.add_argument("--state", default="/var/lib/agroengine")
    o.add_argument("--arsiv", required=True)
    d = sub.add_parser("durum", help="Giden kutusu özeti")
    d.add_argument("--state", default="/var/lib/agroengine")
    a = ap.parse_args(argv)
    if a.cmd == "onay":
        print(json.dumps({"onaylanan_silindi": onaylari_uygula(a.state, a.arsiv)}, ensure_ascii=False))
    else:
        _, kutu = kutudakiler(a.state, butce=0)
        print(json.dumps(kutu, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
