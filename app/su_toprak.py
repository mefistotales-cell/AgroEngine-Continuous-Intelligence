"""Su ve toprak katmanı (Aşama 1'in devamı): il × yıl (ya da ülke × yıl) su ve toprak göstergeleri.

Bu modül veri çekmez. Çekilmiş özet tabloları (`datasets/su_toprak/*.csv.gz`) ve `manifest.json`'u denetler ve kayıt
tanımına göre sayar (`docs/KAYIT_TANIMI.md`). Çekim ayrı yapılır; ham dosyalar depoya girmez, yalnız SHA-256'ları manifestte durur.

Satır biçimi (uzun): il, yil, [ay], gosterge, deger, birim, kaynak_id, kaynak_turu, yontem, erisim_tarihi, ham_dosya, sha256, lisans.
- il: MEDAS yazımı (`datasets/official/medas_il.csv.gz`), ülke düzeyi veri için "Türkiye".
- yil: dört hane; zamana bağlı olmayan toprak haritası için "sabit".
- yontem: tek_hucre (il merkezindeki hücre) ya da il_ortalamasi (il sınırı içindeki hücrelerin ortalaması); tablo verisinde
  (TÜİK, AQUASTAT) resmi_tablo. Editör kararı 9 Aralık 2026: tek hücre ve il ortalaması yan yana tutulur.

Kanıt rolü: nedensellik kanıtı. G3 adayı değildir, K1 sayılmaz (config/su_toprak.json `kanit_rolu`).
publish_enabled hiçbir yerde true olmaz.
"""
import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config/su_toprak.json"
DATA_DIR = ROOT / "datasets/su_toprak"
MEDAS_CSV = ROOT / "datasets/official/medas_il.csv.gz"
ULKE = "Türkiye"
KONU = "su_toprak"  # kayıt anahtarındaki ürün/tür alanı (iklimde "iklim")
ZORUNLU = ("il", "yil", "gosterge", "deger", "birim", "kaynak_id", "kaynak_turu", "yontem", "erisim_tarihi", "ham_dosya",
           "sha256", "lisans")
TARIH = re.compile(r"^\d{4}-\d{2}-\d{2}")
SHA = re.compile(r"^[0-9a-f]{64}$")


def load_config(path=CONFIG):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def medas_illeri(path=MEDAS_CSV):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return {r["province"] for r in csv.DictReader(f) if r.get("province")}


def read_rows(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def donem(r):
    """Kayıt dönemi: yıl, yıl-ay ya da "sabit" (zamana bağlı olmayan harita)."""
    y = str(r.get("yil") or "").strip()
    ay = str(r.get("ay") or "").strip()
    return f"{y}-{int(ay):02d}" if ay and y != "sabit" else y


def _sayi(v):
    try:
        float(str(v).replace(",", "."))
        return True
    except ValueError:
        return False


def satir_sorunlari(r, cfg, iller):
    """Bir satırın kayıt tanımına göre sorunları (boş liste: sorun yok). Boş değer sorun değildir, kayıt sayılmaz."""
    out = []
    eksik = [c for c in ZORUNLU if c != "deger" and not str(r.get(c) or "").strip()]
    if eksik:
        out.append("eksik alan: " + ", ".join(eksik))
    il = str(r.get("il") or "").strip()
    if il and il != ULKE and il not in iller:
        out.append(f"il adı MEDAS yazımında değil: {il}")
    y = str(r.get("yil") or "").strip()
    if y and not (y == "sabit" or re.fullmatch(r"\d{4}", y)):
        out.append(f"yıl dört hane ya da 'sabit' olmalı: {y}")
    ay = str(r.get("ay") or "").strip()
    if ay and not (ay.isdigit() and 1 <= int(ay) <= 12):
        out.append(f"ay 1–12 olmalı: {ay}")
    kaynaklar = {k["id"]: k for k in cfg["kaynaklar"]}
    k = kaynaklar.get(str(r.get("kaynak_id") or "").strip())
    if r.get("kaynak_id") and not k:
        out.append(f"kaynak config/su_toprak.json'da yok: {r.get('kaynak_id')}")
    if k and r.get("lisans") and r["lisans"].strip() != k["lisans"]:
        out.append(f"lisans kaynakla uyuşmuyor: {r['lisans']} (beklenen {k['lisans']})")
    if k and r.get("kaynak_turu") and r["kaynak_turu"].strip() != k["kaynak_turu"]:
        out.append(f"kaynak türü kaynakla uyuşmuyor: {r['kaynak_turu']} (beklenen {k['kaynak_turu']})")
    if r.get("yontem") and r["yontem"].strip() not in cfg["yontemler"]:
        out.append(f"yöntem bilinmiyor: {r['yontem']}")
    if k and r.get("yontem") and r["yontem"].strip() not in k["yontemler"]:
        out.append(f"yöntem bu kaynakta beklenmiyor: {r['yontem']}")
    if r.get("erisim_tarihi") and not TARIH.match(r["erisim_tarihi"].strip()):
        out.append(f"erişim tarihi YYYY-AA-GG olmalı: {r['erisim_tarihi']}")
    if r.get("sha256") and not SHA.match(r["sha256"].strip().lower()):
        out.append("sha256 64 haneli onaltılık olmalı")
    d = str(r.get("deger") or "").strip()
    if d and not _sayi(d):
        out.append(f"değer sayı değil: {d}")
    return out


def anahtar(r):
    """Kayıt anahtarı: (kaynak, il, "su_toprak", dönem, gösterge). Yöntem anahtarda değildir (bkz. say)."""
    return (r["kaynak_id"].strip(), r["il"].strip(), KONU, donem(r), r["gosterge"].strip())


def say(rows, cfg, iller):
    """Kayıt sayımı. Sorunlu ve değeri boş satır kayıt değildir.

    Aynı anahtar + aynı yöntem + aynı değer: mükerrer. Aynı anahtar + aynı yöntem + farklı değer: çelişkili (iki satır kalır,
    tek kayıt sayılır). Aynı anahtarın iki yöntemi (tek hücre ve il ortalaması) aynı ölçünün iki okumasıdır: tek kayıt sayılır,
    yöntem başına sayı ayrıca raporlanır.
    """
    sorunlu, bos, gecerli = [], 0, []
    for i, r in enumerate(rows):
        s = satir_sorunlari(r, cfg, iller)
        if s:
            sorunlu.append({"satir": i + 2, "sorunlar": s})
        elif not str(r.get("deger") or "").strip():
            bos += 1
        else:
            gecerli.append(r)
    gorulen, mukerrer = {}, 0
    cel = defaultdict(set)
    for r in gecerli:
        k = anahtar(r) + (r["yontem"].strip(),)
        v = float(str(r["deger"]).replace(",", "."))
        if k in gorulen:
            if gorulen[k] == v:
                mukerrer += 1
            else:
                cel[k] |= {gorulen[k], v}
        else:
            gorulen[k] = v
    kayitlar = {k[:5] for k in gorulen}
    yontem_sayisi = Counter(k[5] for k in gorulen)
    kaynak_sayisi = Counter(k[0] for k in kayitlar)
    il_kapsami = {kid: len({k[1] for k in kayitlar if k[0] == kid and k[1] != ULKE}) for kid in kaynak_sayisi}
    return {
        "gelen_satir": len(rows),
        "sorunlu_satir": len(sorunlu),
        "bos_deger": bos,
        "kayit": len(kayitlar),
        "mukerrer_satir": mukerrer,
        "mukerrer_orani": round(mukerrer / len(rows), 4) if rows else 0.0,
        "celiskili": [{"anahtar": list(k[:5]), "yontem": k[5], "degerler": sorted(v)} for k, v in sorted(cel.items())],
        "yontem_basina": dict(sorted(yontem_sayisi.items())),
        "kaynak_basina": dict(sorted(kaynak_sayisi.items())),
        "il_kapsami": il_kapsami,
        "sorunlar": sorunlu[:200],
    }


def manifest_sorunlari(data_dir, manifest):
    """Manifestteki her dosya var mı, SHA-256 uyuyor mu; dizindeki her tablo manifestte mi."""
    out = []
    data_dir = Path(data_dir)
    kayitli = {}
    for d in manifest.get("dosyalar", []):
        ad = d.get("dosya")
        if not ad:
            out.append("manifestte dosya adı olmayan kayıt")
            continue
        kayitli[ad] = d
        for alan in ("kaynak_id", "erisim_tarihi", "lisans", "robots", "sha256"):
            if not str(d.get(alan) or "").strip():
                out.append(f"{ad}: manifestte '{alan}' eksik")
        p = data_dir / ad
        if not p.is_file():
            out.append(f"{ad}: manifestte var, dizinde yok")
        elif d.get("sha256") and sha256_file(p) != str(d["sha256"]).lower():
            out.append(f"{ad}: SHA-256 uyuşmuyor")
    for p in sorted(data_dir.glob("*.csv.gz")):
        if p.name not in kayitli:
            out.append(f"{p.name}: dizinde var, manifestte yok")
    return out


def denetle(data_dir=DATA_DIR, cfg=None, iller=None):
    """Dizindeki bütün tabloları ve manifesti denetler; sayım raporu döner."""
    data_dir = Path(data_dir)
    cfg = cfg or load_config()
    iller = iller if iller is not None else medas_illeri()
    mpath = data_dir / "manifest.json"
    if not mpath.is_file():
        return {"durum": "veri_yok", "aciklama": f"{mpath} bulunamadı; çekim henüz depoya girmedi."}
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    rows, eksik_sutun, okunamayan = [], {}, {}
    for p in sorted(data_dir.glob("*.csv.gz")):
        try:
            part = read_rows(p)
        except (OSError, EOFError, UnicodeDecodeError, csv.Error) as e:  # bozuk dosya raporlanır, denetim sürer
            okunamayan[p.name] = f"{type(e).__name__}: {str(e)[:100]}"
            continue
        if part:
            yok = [c for c in ZORUNLU if c not in part[0]]
            if yok:
                eksik_sutun[p.name] = yok
        rows += part
    rapor = say(rows, cfg, iller)
    rapor["manifest_sorunlari"] = manifest_sorunlari(data_dir, manifest)
    rapor["eksik_sutun"] = eksik_sutun
    rapor["okunamayan"] = okunamayan
    temiz = not (rapor["sorunlu_satir"] or rapor["manifest_sorunlari"] or eksik_sutun or okunamayan)
    rapor["durum"] = "gecti" if temiz else "sorunlu"
    return rapor


def main(argv=None):
    """python -m app.su_toprak denetle [dizin]: denetim raporu (JSON). Sorun varsa çıkış kodu 1."""
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] != "denetle":
        print(main.__doc__)
        return 2
    rapor = denetle(argv[1] if len(argv) > 1 else DATA_DIR)
    print(json.dumps(rapor, ensure_ascii=False, indent=1))
    return 0 if rapor["durum"] in ("gecti", "veri_yok") else 1


if __name__ == "__main__":
    sys.exit(main())
