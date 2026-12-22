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

Hazineye tek yazar GitHub'daki birleştirme sürecidir; sunucu hazineye yazmaz. Onayı gelmemiş paketler sunucunun döngü kopyasına
işlenir (`bekleyenleri_isle`): bir döngünün bulgusu, eşitleme gelmeden başlayan sonraki döngüde de görünür.
"""
from app.consistency import open_archive_db
import gzip
import hashlib
import json
import os
import time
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
                 "livestock_versions": "hayvancilik", "livestock_identity": "hayvancilik", "source_files": "belge",
                 # Sunucunun yapay zekâ çağrıları, kaynak verimi, kusur geçmişi ve motor ölçümü: harcama denetimi, sessiz
                 # kaynak alarmı, kusur hazinesi ve motor bekçisi arşivden okur.
                 "model_usage": "istatistik", "source_yield": "istatistik", "defect_log": "istatistik", "motor_olcum": "istatistik",
                 # Bilgi bekçisinin onarımları, günlük ölçümü ve yargıç kararları (app/bilgi_bekcisi.py): geri çekmenin gerekçesi arşivde kalır.
                 "bilgi_onarim": "istatistik", "bilgi_olcum": "istatistik", "bilgi_yargi": "istatistik"}
# Aynı anahtarın satırı sonradan değişen tablo: arşivdeki eskiyse yeni gelen onu tazeler (değer: karşılaştırılan zaman sütunu).
TAZELENEN = {"source_files": "last_seen", "cost_doc_progress": "updated"}
BEKLEYEN_SURE = 300  # saniye; eşitleme günlerce gelmezse biriken paketler döngüyü tıkamaz (ölçüm: 10 bin satır 46 sn)
TABLO_SINIRI = 50_000  # paket başına satır; aşılırsa bölünür


def _jsonla(v):
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    if isinstance(v, (list, tuple)):
        return [_jsonla(x) for x in v]
    if isinstance(v, dict):
        return {str(k): _jsonla(x) for k, x in v.items()}
    return str(v)  # tarih, zaman, ondalık


def _dogrula_kanonik_payload(raw_payload, expected_sha, baglam):
    """Kanonik/sürüm JSON payload'ını ve SHA-256 eşleşmesini doğrular."""
    from app.hayvancilik_hazine import _payload_matches_sha

    if raw_payload is None or not isinstance(raw_payload, str) or not raw_payload.strip():
        raise ValueError(f"{baglam}: payload eksik/NULL")
    try:
        parsed = json.loads(raw_payload)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{baglam}: payload bozuk JSON") from exc
    if not isinstance(parsed, dict):
        raise ValueError(f"{baglam}: payload JSON nesnesi değil")
    if not _payload_matches_sha(raw_payload, parsed, expected_sha):
        raise ValueError(f"{baglam}: payload ile sha256 uyuşmuyor")
    return raw_payload


def _livestock_fark_null_coz(db, rows, var, tabanda):
    """tablo_farki içinde NULL payload'lı livestock_versions satırlarını doğrular ve gerekirse materyalize eder."""
    if not any(r.get("payload") is None for r in rows):
        return rows
    if "livestock_records" not in var:
        raise ValueError("livestock_versions NULL payload için kaynak DB'de livestock_records tablosu yok")
    kaynak_rec = {
        kid: (sha, raw)
        for kid, sha, raw in db.execute(
            "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM livestock_records"
        ).fetchall()
    }
    taban_rec = (
        {
            kid: (sha, raw)
            for kid, sha, raw in db.execute(
                "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM taban.livestock_records"
            ).fetchall()
        }
        if "livestock_records" in tabanda
        else {}
    )
    cozulmus = []
    for row in rows:
        item = dict(row)
        if item.get("payload") is None:
            kid = item.get("kayit_id")
            v_sha = item.get("sha256")
            src = kaynak_rec.get(kid)
            if src is None or src[0] != v_sha:
                raise ValueError(
                    f"Çözümlenemeyen NULL livestock_versions satırı (kaynak kanonik eşleşme yok): "
                    f"kayit_id={kid}, sha256={v_sha}"
                )
            src_payload = _dogrula_kanonik_payload(
                src[1], v_sha, f"Kaynak livestock_records (kayit_id={kid}, sha256={v_sha})"
            )
            base = taban_rec.get(kid)
            # Tabanda eşleşen geçerli kanonik kayıt yoksa (kayıt yok, SHA farklı veya payload geçersiz)
            # paket sırasından bağımsız ve veri kayıpsız aktarım için gerçek payload materyalize edilir.
            if base is None or base[0] != v_sha:
                item["payload"] = src_payload
            else:
                try:
                    _dogrula_kanonik_payload(base[1], v_sha, f"Taban livestock_records (kayit_id={kid})")
                except ValueError:
                    item["payload"] = src_payload
        cozulmus.append(item)
    return cozulmus


def tablo_farki(taban, guncel):
    """{tablo: (ddl, sütunlar, [satır dict])}: güncel kopyada olup tabanda olmayan satırlar (izinli tablolar)."""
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
            if t == "livestock_versions" and rows:
                rows = _livestock_fark_null_coz(db, rows, var, tabanda)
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


def _kaynak_livestock_payload_yukle(kaynak_arsiv):
    """Kaynak DB'den (kayit_id -> (sha256, payload)) haritasını salt okunur yükler."""
    if kaynak_arsiv is None:
        return {}
    with open_archive_db(str(kaynak_arsiv), read_only=True) as src_db:
        tables = {r[0] for r in src_db.execute("SHOW TABLES").fetchall()}
        if "livestock_records" not in tables:
            return {}
        return {
            kid: (sha, raw)
            for kid, sha, raw in src_db.execute(
                "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM livestock_records"
            ).fetchall()
        }


def _livestock_birlestir_satirlari_hazirla(db, kayitlar, *, kaynak_arsiv=None):
    """livestock_versions birleştirmesi öncesi NULL payload'ları hedef/kaynak kanonik SHA ile doğrular.

    Hedefte eşleşen kanonik (kayit_id, sha256) ve geçerli payload varsa NULL korunur; yoksa
    kaynak_arsiv verildiyse gerçek payload materyalize edilir, aksi halde ValueError fırlatılır.
    """
    mevcut_tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    hedef_rec = (
        {
            kid: (sha, raw)
            for kid, sha, raw in db.execute(
                "SELECT kayit_id, sha256, CAST(payload AS VARCHAR) FROM livestock_records"
            ).fetchall()
        }
        if "livestock_records" in mevcut_tablolar
        else {}
    )
    kaynak_rec = None
    hazir = []
    for r in kayitlar:
        item = dict(r)
        kid = item.get("kayit_id")
        v_sha = item.get("sha256")
        v_payload = item.get("payload")
        if v_payload is not None:
            _dogrula_kanonik_payload(v_payload, v_sha, f"Gelen livestock_versions (kayit_id={kid}, sha256={v_sha})")
            hazir.append(item)
            continue
        tgt = hedef_rec.get(kid)
        hedef_eslesti = False
        if tgt is not None and tgt[0] == v_sha:
            try:
                _dogrula_kanonik_payload(tgt[1], v_sha, f"Hedef livestock_records (kayit_id={kid})")
                hedef_eslesti = True
            except ValueError:
                hedef_eslesti = False
        if hedef_eslesti:
            hazir.append(item)
            continue
        if kaynak_arsiv is not None:
            if kaynak_rec is None:
                kaynak_rec = _kaynak_livestock_payload_yukle(kaynak_arsiv)
            src = kaynak_rec.get(kid)
            if src is not None and src[0] == v_sha:
                item["payload"] = _dogrula_kanonik_payload(
                    src[1], v_sha, f"Kaynak livestock_records (kayit_id={kid}, sha256={v_sha})"
                )
                hazir.append(item)
                continue
        neden = (
            "hedefte kanonik kayıt yok"
            if tgt is None
            else f"hedef kanonik SHA farklı (hedef={tgt[0]}, sürüm={v_sha})"
            if tgt[0] != v_sha
            else "hedef kanonik payload geçersiz/SHA uyuşmaz"
        )
        raise ValueError(
            f"Çözümlenemeyen veya çelişkili NULL livestock_versions satırı ({neden}): "
            f"kayit_id={kid}, sha256={v_sha}"
        )
    return hazir


def tablo_birlestir(z, arsiv, *, kaynak_arsiv=None):
    """Tablo paketini hazinedeki aynı tabloya atomik işlem içinde ekler; var olan satır korunur (TAZELENEN tabloda yenisi kazanır)."""
    ek = z.get("ek") or {}
    t = ek.get("tablo")
    if TABLO_TURLERI.get(t) != z["tur"]:
        raise ValueError(f"İzinsiz tablo ya da tür: {t} / {z['tur']}")
    ddl = str(ek.get("ddl") or "")
    with open_archive_db(str(arsiv)) as db:
        db.execute("BEGIN TRANSACTION")
        try:
            if t not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
                if not ddl.upper().startswith(f"CREATE TABLE {t.upper()}(") and not ddl.upper().startswith(f"CREATE TABLE {t.upper()} ("):
                    raise ValueError(f"Tablo şeması geçersiz: {t}")
                db.execute(ddl)
            hedef = {r[0] for r in db.execute(f"DESCRIBE {t}").fetchall()}
            cols = [c for c in ek.get("sutunlar") or [] if c in hedef]
            if not cols or set(ek["sutunlar"]) - hedef:
                raise ValueError(f"Şema farkı: {t} ({sorted(set(ek.get('sutunlar') or []) - hedef)})")
            kayitlar = z["kayitlar"]
            if t == "livestock_versions":
                kayitlar = _livestock_birlestir_satirlari_hazirla(db, kayitlar, kaynak_arsiv=kaynak_arsiv)
            once = db.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
            liste = ", ".join(f'"{c}"' for c in cols)
            catisma, zaman = "DO NOTHING", TAZELENEN.get(t)
            if zaman in cols:
                anahtar = db.execute("SELECT constraint_column_names FROM duckdb_constraints() WHERE table_name = ? "
                                     "AND constraint_type = 'PRIMARY KEY'", [t]).fetchone()[0]
                yaz = ", ".join(f'"{c}" = excluded."{c}"' for c in cols if c not in anahtar)
                catisma = f'DO UPDATE SET {yaz} WHERE excluded."{zaman}" > "{t}"."{zaman}"'
            db.executemany(f"INSERT INTO {t} ({liste}) VALUES ({', '.join('?' * len(cols))}) ON CONFLICT {catisma}",
                           [[r.get(c) for c in cols] for r in kayitlar])
            if t == "livestock_versions" and "livestock_records" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
                unresolved = db.execute(
                    "SELECT count(*) FROM livestock_versions v "
                    "LEFT JOIN livestock_records r ON r.kayit_id = v.kayit_id AND r.sha256 = v.sha256 "
                    "WHERE COALESCE(v.payload, r.payload) IS NULL"
                ).fetchone()[0]
                if unresolved:
                    raise ValueError(f"Birleştirme sonrası çözümlenemeyen NULL livestock_versions satırı: {unresolved}")
            yeni = db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] - once
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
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


def bekleyenleri_isle(state, arsiv, sure=BEKLEYEN_SURE):
    """Hazineye henüz ulaşmamış tablo paketlerini döngünün kendi kopyasına işler; paket kutuda kalır, yine gönderilir.

    22 Aralık 2026: araştırma havuzu 430 bulgu topladı, sonraki döngü eşitlemeden önceki arşivle başladığı için onları görmedi ve
    aynı konulara yeniden arama açtı. Eşitleme birkaç saatte bir gelir; bu arada bulgu kaybolmuş gibi davranılmaz.
    → {"islenen", "satir", "kalan", "tablolar", "hatalar"}. Süre dolarsa kalan paket sayısı yazılır. İşlenemeyen paket ötekileri durdurmaz, nedeni yazılır."""
    basla = time.monotonic()
    r = {"islenen": 0, "satir": 0, "kalan": 0, "tablolar": {}, "hatalar": []}
    with open_archive_db(str(arsiv), read_only=True) as db:
        var = {x[0] for x in db.execute("SHOW TABLES").fetchall()}
        onayli = {x[0] for x in db.execute("SELECT paket_id FROM server_packages").fetchall()} if "server_packages" in var else set()
    for p in sorted(_kutu(state).glob("*.json.gz"), key=lambda p: (p.stat().st_mtime, p.name)):
        if p.name.split(".")[0] in onayli:
            continue
        if time.monotonic() - basla >= sure:
            r["kalan"] += 1
            continue
        try:
            with gzip.open(p, "rt", encoding="utf-8") as f:
                z = dogrula(json.load(f))
            if not (z.get("ek") or {}).get("tablo"):
                continue  # haber ve kaynak durumu: tablo satırı değildir, birleştirme GitHub'da yapılır
            s = tablo_birlestir(z, arsiv)
        except Exception as h:
            r["hatalar"].append(f"{p.name.split('.')[0]}: {type(h).__name__}: {str(h)[:160]}")
            continue
        r["islenen"] += 1
        r["satir"] += s["yeni"]
        r["tablolar"][s["tablo"]] = r["tablolar"].get(s["tablo"], 0) + s["yeni"]
    return r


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
