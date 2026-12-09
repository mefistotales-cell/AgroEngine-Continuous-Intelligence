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
# Çekimde okunan robots.txt kuralları (paket ham/robots/, 9 Aralık 2026 14.11).
ROBOTS = {
    "soilgrids": "files.isric.org robots.txt: User-agent: * / Disallow: (boş, hepsi serbest)",
    "aquastat": "data.apps.fao.org robots.txt: yalnız sorgulu katalog sayfaları yasak, Crawl-delay: 10 (istekler arası 10 sn); "
                "api.data.apps.fao.org robots.txt 404 (kural yok)",
    "geoboundaries": "www.geoboundaries.org robots.txt: Allow: /",
    "dsi": "dsi.gov.tr ve istatistik.tarimorman.gov.tr robots.txt otomatik erişimi yasaklıyor; cdniys.tarimorman.gov.tr robots.txt "
           "okunamadı. Dosyalar editör tarafından tarayıcıdan elle indirildi (editör beyanı, 9 Aralık 2026 15.36); "
           "SHA-256 değerleri indirme listesiyle 264/264 uyuştu.",
    "tuik": "veriportali.tuik.gov.tr robots.txt: User-agent: * Allow: /; tablolar editör tarafından tarayıcıdan indirildi "
            "(portal veri uçları otomatik isteklere HTTP 403 döndürdü, aşılmadı)",
}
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
    if il and il != ULKE and il not in iller and not (r.get("kaynak_id") == "dsi" and DSI_BOLGE.match(il)):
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
    """Kayıt sayımı. Sorunlu ve değeri boş satır kayıt değildir. Kaynağın kendi tahmini olarak işaretlediği satırlar
    (`kaynak_sembol`, config `sayilmayan_semboller`; ör. AQUASTAT E ve I) tabloda kalır, kayıt sayılmaz, ayrıca raporlanır.

    Aynı anahtar + aynı yöntem + aynı değer: mükerrer. Aynı anahtar + aynı yöntem + farklı değer: çelişkili (iki satır kalır,
    tek kayıt sayılır). Aynı anahtarın iki yöntemi (tek hücre ve il ortalaması) aynı ölçünün iki okumasıdır: tek kayıt sayılır,
    yöntem başına sayı ayrıca raporlanır.
    """
    disari = {k["id"]: set(k.get("sayilmayan_semboller", {})) for k in cfg["kaynaklar"]}
    sorunlu, bos, gecerli, kaynak_tahmini = [], 0, [], Counter()
    for i, r in enumerate(rows):
        s = satir_sorunlari(r, cfg, iller)
        if s:
            sorunlu.append({"satir": i + 2, "sorunlar": s})
        elif not str(r.get("deger") or "").strip():
            bos += 1
        elif str(r.get("kaynak_sembol") or "").strip() in disari.get(r["kaynak_id"].strip(), ()):
            kaynak_tahmini[f"{r['kaynak_id'].strip()}:{r['kaynak_sembol'].strip()}"] += 1  # kaynağın kendi tahmini: tabloda kalır, sayılmaz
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
    il_kapsami = {kid: len({k[1] for k in kayitlar if k[0] == kid and k[1] != ULKE and not DSI_BOLGE.match(k[1])})
                  for kid in kaynak_sayisi}
    return {
        "gelen_satir": len(rows),
        "sorunlu_satir": len(sorunlu),
        "bos_deger": bos,
        "kaynak_tahmini_sayilmadi": dict(sorted(kaynak_tahmini.items())),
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


SOILGRIDS_DOSYA = "soilgrids_il.csv.gz"
AQUASTAT_DOSYA = "aquastat_turkiye.csv.gz"
AQUASTAT_HAM = "ham/aquastat/aquastat_turkiye_en.csv"
EK = ("il_eslestirme.csv", "soilgrids_tek_hucre_noktalari.csv", "soilgrids_il_ici_bos_hucreler.csv", "ham_dosyalar_sha256.csv")


TUIK_DOSYA = "tuik_su_atiksu_il.csv.gz"
SULAMA_DOSYA = "tuik_sulama_il_2001.csv.gz"
# Sulama XLS'lerinde yıl yazmıyor. Türkiye satırı (3.022.127 işletme, 1.295.676 sulama yapan işletme, 35.057.488 dekar)
# FAO'nun "TURKEY – Agricultural Census 2001 – Explanatory Notes" belgesindeki 2001 Genel Tarım Sayımı sayılarıyla birebir
# (3 022 127; 1 295 676; 3 505 749 ha). Referans dönemi Ekim 2000 – Eylül 2001. Doğrulama: 9 Aralık 2026.
SULAMA_YIL = "2001"
SULAMA_YIL_KAYNAK = ("FAO, TURKEY - Agricultural Census 2001 - Explanatory Notes, "
                     "https://openknowledge.fao.org/server/api/core/bitstreams/4ac75318-def9-4c8b-bd61-8d40a4d6a02f/content")
SULAMA_TURKIYE_FAO = {"Toplam işletme sayısı": 3022127, "Sulama yapan işletme sayısı": 1295676}
TUIK_LISANS = "TÜİK yeniden kullanım (kaynak gösterilerek)"
TUIK_BOS = {"", "-", ":", "..", "...", "c", "x"}


def _ad_anahtari(s):
    """İl adı karşılaştırması için Türkçe duyarlı sade biçim (İ/ı, şapka ve noktalama farkı yok sayılır)."""
    import unicodedata
    s = s.replace("İ", "i").replace("I", "ı").lower().replace("ı", "i")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return "".join(c for c in s if c.isalnum())


def tuik_satirlari(paket, iller=None):
    """TÜİK veri portalı CSV'leri (tarayıcıdan, ';' ayraçlı, kod;etiket çiftleri) → uzun biçim. Değer yalnız ondalık
    virgülü noktaya çevrilerek birebir alınır. Gösterge adı: boyut etiketlerinin " | " ile birleşimi (etiketi "-" olan ya da
    kodu "_Z" olan boyut atlanır) + veri akışı.

    - Aynı veri akışının `ALLYEARS_` dosyası varsa yalnız o okunur (tek yıllık dosya atlanır, raporlanır).
    - İl tablolarında Türkiye toplamı düşer (il toplamından türetilmiş tekrar). `ham/tuik/ulusal/` altındaki yalnız Türkiye
      geneli tablolarda Türkiye satırı `il = Türkiye` olarak kalır.
    - İl adı MEDAS yazımından alınır; eşleşmeyen satır düşer ve raporlanır.
    """
    iller = iller if iller is not None else medas_illeri()
    ad_of = {_ad_anahtari(i): i for i in iller}
    kok = Path(paket) / "ham/tuik"
    dosyalar = sorted(kok.glob("*DF_SU_ATIKSU*.csv")) + sorted((kok / "ulusal").glob("*DF_SU_ATIKSU*.csv"))
    akis_of = {fp: re.search(r"\((TR,DF_[A-Z0-9_]+),([\d.]+)\)\.csv$", fp.name).group(1) for fp in dosyalar}
    tum_yillar = {akis_of[fp] for fp in dosyalar if fp.name.startswith("ALLYEARS_")}
    rows, dusen = [], Counter()
    for fp in dosyalar:
        akis = akis_of[fp]
        if akis in tum_yillar and not fp.name.startswith("ALLYEARS_"):
            dusen[f"tek yıllık dosya atlandı (ALLYEARS var): {akis}"] += 1
            continue
        ulusal = fp.parent.name == "ulusal"
        h = sha256_file(fp)
        with open(fp, encoding="utf-8-sig", newline="") as f:
            data = [r for r in csv.reader(f, delimiter=";") if any(x.strip() for x in r)]
        hdr, data = data[0], data[1:]
        ai, vi = hdr.index("REF_AREA"), hdr.index("Gözlem Değeri")
        ti, ui = hdr.index("Zaman (TIME_PERIOD)"), hdr.index("UNIT_MEASURE")
        gd, gz = hdr.index("GOZLEM_DURUMU"), hdr.index("GIZLILIK")
        boyutlar = list(range(0, ai, 2))
        yol = fp.relative_to(Path(paket)).as_posix()
        for r in data:
            kod, ad = r[ai], r[ai + 1]
            if kod == "TR" and not ulusal:
                dusen["Türkiye toplamı (il tablosu)"] += 1
                continue
            il = ULKE if kod == "TR" else ad_of.get(_ad_anahtari(ad))
            if (kod != "TR" and len(kod) != 5) or il is None:
                dusen[f"il dışı ya da eşleşmeyen: {kod} {ad}"] += 1
                continue
            parca = [r[i + 1].strip() for i in boyutlar if r[i] != "_Z" and r[i + 1].strip() not in ("", "-")]
            v = r[vi].strip()
            rows.append({"il": il, "yil": r[ti].strip(), "ay": "", "gosterge": " | ".join(parca) + f" [{akis}]",
                         "deger": "" if v.lower() in TUIK_BOS else v.replace(",", "."), "birim": r[ui + 1].strip(),
                         "kaynak_id": "tuik", "kaynak_turu": "resmi_istatistik", "yontem": "resmi_tablo",
                         "erisim_tarihi": "2026-12-09", "ham_dosya": yol, "sha256": h, "lisans": TUIK_LISANS,
                         "kaynak_gozlem_durumu": r[gd].strip(), "kaynak_gizlilik": r[gz].strip()})
    return rows, dict(dusen)


# TÜİK sulama tabloları (XLS, yayın tablosu 2.8 ve 2.9). Sütun → (gösterge, birim). A = işletme sayısı, B = sulanan alan.
SULAMA_ORTAK = {1: ("Toplam işletme sayısı", "Sayı"), 2: ("Sulama yapan işletme sayısı", "Sayı"), 3: ("Sulanan alan", "dekar")}
SULAMA_SUTUN = {
    "2.8": {4: "Salma sulama", 7: "Yağmurlama sulama", 10: "Damla sulama"},
    "2.9": {4: "Kuyu", 7: "Kaynak", 10: "Akarsu", 13: "Göl", 16: "Gölet", 19: "Baraj", 22: "Diğer kaynaklar"},
}
SULAMA_IL_ESKI_AD = {"afyon": "Afyonkarahisar"}  # yayındaki eski kısa ad → MEDAS yazımı


def sulama_satirlari(paket, iller=None):
    """TÜİK sulama XLS'leri (2001 Genel Tarım Sayımı tabloları 2.8 sulama sistemi, 2.9 sulama kaynağı) → uzun biçim.
    Dosyada yıl yazmıyor; yıl Türkiye satırının FAO 2001 sayım notuyla birebir uyuşmasından alınır (SULAMA_YIL_KAYNAK).
    Uyuşmazsa hata verir. "-" boş değerdir (tahminle doldurulmaz).
    Ortak sütunlar (toplam, sulama yapan işletme, sulanan alan) yalnız 2.8'den alınır; 2.9'dakilerle eşitliği denetlenir."""
    import xlrd
    iller = iller if iller is not None else medas_illeri()
    ad_of = {_ad_anahtari(i): i for i in iller}
    ad_of.update(SULAMA_IL_ESKI_AD)
    rows, ortak, uyusmayan = [], {}, []
    for fp in sorted((Path(paket) / "ham/tuik/sulama").glob("*.xls")):
        sh = xlrd.open_workbook(str(fp)).sheet_by_index(0)
        tablo = str(sh.cell_value(0, 0)).split()[0]
        konu = "sulama sistemi" if tablo == "2.8" else "sulama kaynağı"
        h, yol = sha256_file(fp), fp.relative_to(Path(paket)).as_posix()
        for r in range(sh.nrows):
            ad = str(sh.cell_value(r, 0)).strip()
            if _ad_anahtari(ad).startswith("turkiye"):
                for c, (g, _) in SULAMA_ORTAK.items():
                    if g in SULAMA_TURKIYE_FAO and int(sh.cell_value(r, c)) != SULAMA_TURKIYE_FAO[g]:
                        raise ValueError(f"{fp.name}: Türkiye {g} FAO 2001 sayımıyla uyuşmuyor; yıl doğrulanamaz")
                if round(sh.cell_value(r, 3) / 10) != 3505749:
                    raise ValueError(f"{fp.name}: Türkiye sulanan alan FAO 2001 sayımıyla uyuşmuyor")
            il = ad_of.get(_ad_anahtari(ad))
            if il is None:
                continue
            hucre = {c: sh.cell_value(r, c) for c in range(sh.ncols)}
            alanlar = []
            for c, (g, birim) in SULAMA_ORTAK.items():
                if tablo == "2.8":
                    alanlar.append((c, g, birim))
                else:
                    ortak.setdefault((il, g), None)
            for c, ad2 in SULAMA_SUTUN[tablo].items():
                alanlar += [(c, f"{ad2} | Sulama yapan işletme sayısı", "Sayı"), (c + 1, f"{ad2} | Sulanan alan", "dekar")]
            for c, g, birim in alanlar:
                v = hucre.get(c, "")
                v = "" if isinstance(v, str) else (str(int(v)) if float(v).is_integer() else str(v))
                rows.append({"il": il, "yil": SULAMA_YIL, "ay": "", "gosterge": f"{g} [TÜİK 2001 Genel Tarım Sayımı, tablo {tablo}, {konu}]", "deger": v,
                             "birim": birim, "kaynak_id": "tuik", "kaynak_turu": "resmi_istatistik", "yontem": "resmi_tablo",
                             "erisim_tarihi": "2026-12-09", "ham_dosya": yol, "sha256": h, "lisans": TUIK_LISANS})
            if tablo == "2.9":
                for c, (g, _) in SULAMA_ORTAK.items():
                    ortak[(il, g)] = hucre.get(c, "")
    ilk = {(r["il"], r["gosterge"].split(" [")[0]): r["deger"] for r in rows if "tablo 2.8" in r["gosterge"]}
    for (il, g), v in ortak.items():
        v = "" if isinstance(v, str) or v is None else (str(int(v)) if float(v).is_integer() else str(v))
        if ilk.get((il, g)) != v:
            uyusmayan.append({"il": il, "gosterge": g, "2.8": ilk.get((il, g)), "2.9": v})
    return rows, uyusmayan


DSI_DOSYA = "dsi_su_kaynaklari_2024.csv.gz"
DSI_LISANS = "DSİ resmî istatistik (lisans doğrulanmadı)"
DSI_BOLGE = re.compile(r"^DSİ \d{2}\. .*Bölge Müdürlüğü$")  # 2.14 bölge düzeyi alan adı (il değildir)


# Kaynakta bozuk yazılmış hücreler için editör onaylı okuma (9 Aralık 2026 16.23). Her biri, içe almada tablonun kendi
# özdeşlikleriyle (birim fiyat × bugünkü verim ≈ bugünkü üretim değeri; önce + artış = bugünkü) yeniden denetlenir.
_UD = "ÜRETİM DEĞERLERİ (TL/da) | Bugünkü Durumda (2)"
DSI_DUZELTME = {
    ("2.4", "2018", f"Mısır (01.11.20) | {_UD}", "1.245.3"): "1245.3",
    ("2.4", "2018", f"Şeker Pancarı (01.13.71) | {_UD}", "1.441.7"): "1441.7",
    ("2.4", "2018", f"Yem Bitkileri (01.19.10) | {_UD}", "1,076,0"): "1076.0",
    ("2.4", "2018", f"H. Meyve | {_UD}", "4.325.8"): "4325.8",
}


def _duzeltme_denetle(rows):
    """Düzeltilen 2.4 hücrelerini tablo özdeşlikleriyle denetler; tutmazsa içe alma durur."""
    d = {(r["yil"], r["gosterge"].split(" [")[0]): r["deger"] for r in rows if r["gosterge"].endswith("tablo 2.4]")}
    for (_, yil, g, _), v in DSI_DUZELTME.items():
        urun = g.split(" | ")[0]
        fiyat = float(d[(yil, f"{urun} | Birim fiyat (TL/kg)")])
        verim = float(d[(yil, f"{urun} | VERİM | Bugünkü Durumda (kg/da)")])
        once = float(d[(yil, f"{urun} | ÜRETİM DEĞERLERİ (TL/da) | Projeden Önce (1)")])
        artis = float(d[(yil, f"{urun} | ÜRETİM DEĞERLERİ (TL/da) | Artış (TL/da) (2-1)")])
        if abs(fiyat * verim - float(v)) > 0.5 or abs(once + artis - float(v)) > 0.15:
            raise ValueError(f"DSİ 2.4 düzeltmesi tablo özdeşliğiyle tutmuyor: {yil} {g} = {v}")


def _hucre(v):
    """Excel hücresi → metin, değer birebir (float'ın tam gösterimi; tam sayı float'ı sondaki .0 olmadan)."""
    if v is None:
        return ""
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else repr(v)
    v = str(v).strip()
    return "" if v in ("-", "#DIV/0!") else v


def _tablo(fp):
    if fp.suffix == ".xls":
        import xlrd
        sh = xlrd.open_workbook(str(fp)).sheet_by_index(0)
        return [[sh.cell_value(i, j) for j in range(sh.ncols)] for i in range(sh.nrows)]
    import openpyxl
    return [list(r) for r in openpyxl.load_workbook(fp, data_only=True).worksheets[0].iter_rows(values_only=True)]


def _yil(v):
    try:
        y = int(float(v))
        return y if 1900 < y < 2100 else None
    except (TypeError, ValueError):
        return None


def dsi_satirlari(paket, iller=None):
    """DSİ Su Kaynakları İstatistikleri 2024 seti (`ham/dsi/2024/`, editör elle indirdi) → uzun biçim. Değerler hücreden
    birebir; DSİ'nin kendi yayımladığı oran ve artışlar alınır, bizim türettiğimiz değer yoktur. Tablo sonundaki "değişim"
    ve "toplam" sütunları (DSİ'nin satır içi türetmesi) ile "1961-2007" gibi dönem aralığı sütunları alınmaz, raporlanır.

    İl tabloları (2.5, 2.13, 3.1, 4.8, 5.1): İBBS-3 il satırları; Türkiye satırı düşer (il toplamı), il toplamı Türkiye
    satırıyla denetlenir (2.5, 3.1, 5.1). Türkiye geneli tablolar (2.2, 2.3, 2.4): il = Türkiye.
    2.14: DSİ bölge müdürlüğü düzeyi (il değildir); il eşlemesi ayrı yardımcı tabloda (ek/), değer illere dağıtılmaz."""
    iller = iller if iller is not None else medas_illeri()
    ad_of = {_ad_anahtari(i): i for i in iller}
    kok = Path(paket) / "ham/dsi/2024"
    rows, dusen, denetim = [], Counter(), {}

    def ekle(il, yil, gosterge, deger, birim, fp, tablo):
        v, ham, duzeltme = _hucre(deger), "", ""
        if v and not _sayi(v):  # kaynakta bozuk yazılmış sayı (ör. "1.245.3"): ham metin saklanır
            ham = v
            v = DSI_DUZELTME.get((tablo, str(yil), gosterge, ham), "")
            duzeltme = "editör onaylı düzeltme (9 Aralık 2026 16.23); tablo özdeşliğiyle denetlendi" if v else ""
            dusen[f"kaynakta sayı olarak okunamayan hücre: {tablo} {yil} {gosterge} = {ham!r}"
                  + (f" → {v} (düzeltildi)" if v else " (boş)")] += 1
        rows.append({"il": il, "yil": str(yil), "ay": "", "gosterge": f"{gosterge} [DSİ tablo {tablo}]", "deger": v,
                     "kaynak_ham_deger": ham, "duzeltme": duzeltme,
                     "birim": birim, "kaynak_id": "dsi", "kaynak_turu": "resmi_istatistik", "yontem": "resmi_tablo",
                     "erisim_tarihi": "2026-12-09", "ham_dosya": fp.relative_to(Path(paket)).as_posix(),
                     "sha256": sha256_file(fp), "lisans": DSI_LISANS})

    def il_satirlari(t, kod_s=1, ad_s=2):
        for r in t:
            kod = str(r[kod_s] or "").strip()
            if not kod.startswith("TR"):
                continue
            if kod == "TR":
                yield ULKE, r
                continue
            il = ad_of.get(_ad_anahtari(str(r[ad_s] or "")))
            if il is None:
                dusen[f"eşleşmeyen il: {r[ad_s]}"] += 1
                continue
            yield il, r

    def toplam_denetle(tablo, turkiye, iller_degerleri):
        for anahtar, v in turkiye.items():
            if v in (None, ""):
                continue
            t = sum(float(x) for x in iller_degerleri.get(anahtar, []) if x not in (None, ""))
            if abs(t - float(v)) > max(0.6, abs(float(v)) * 1e-6):
                raise ValueError(f"DSİ {tablo}: {anahtar} il toplamı {t} Türkiye satırı {v} ile uyuşmuyor")
        denetim[tablo] = f"il toplamı Türkiye satırıyla uyuşuyor ({len(turkiye)} hücre)"

    for fp in sorted(kok.glob("*")):
        no = fp.name.split("_")[0].rstrip(".")
        no = ".".join(no.split(".")[:2])
        t = _tablo(fp)
        if no == "2.13":  # il × yıl sulama oranı 2019–2024
            yillar = {c: _yil(v) for c, v in enumerate(t[3]) if _yil(v)}
            for il, r in il_satirlari(t):
                if il == ULKE:
                    continue
                for c, y in yillar.items():
                    ekle(il, y, "Sulama oranı (DSİ'ce işletilen ve devredilen sulamalar)", r[c], "oran (0–1)", fp, "2.13")
            dusen["2.13 'Sulama Oranı Değişimi' sütunu alınmadı (DSİ türetmesi)"] += 1
        elif no == "2.5":  # il × yıl × işletme durumu sulama alanı 2019–2024
            basla = [c for c, v in enumerate(t[3]) if _yil(v)]
            ust, alt = t[4], t[5]
            tur, iller_d = {}, {}
            for il, r in il_satirlari(t):
                for c0 in basla:
                    y, son = _yil(t[3][c0]), None
                    for c in range(c0, c0 + 6):
                        u = " ".join(str(ust[c] or "").split()) or son
                        son = u
                        g = u + (" | " + " ".join(str(alt[c]).split()) if alt[c] else "")
                        if il == ULKE:
                            tur[(y, g)] = r[c]
                        else:
                            iller_d.setdefault((y, g), []).append(r[c])
                            ekle(il, y, g, r[c], "ha", fp, "2.5")
            toplam_denetle("2.5", tur, iller_d)
        elif no == "3.1":  # il × yıl taşkın koruma 2013–2024
            tur, iller_d = {}, {}
            for il, r in il_satirlari(t):
                for c in range(3, len(r)):
                    y = _yil(t[2][c]) or _yil(t[2][c - 1])
                    o = " ".join(str(t[4][c] or "").split())
                    if not y or not o:
                        continue
                    g, birim = ("Taşkın koruma tesisi sayısı", "adet") if o.startswith("Sayı") else ("Taşkından korunan alan", "ha")
                    if il == ULKE:
                        tur[(y, g)] = r[c]
                    else:
                        iller_d.setdefault((y, g), []).append(r[c])
                        ekle(il, y, g, r[c], birim, fp, "3.1")
            toplam_denetle("3.1", tur, iller_d)
        elif no == "5.1":  # il × yıl arazi toplulaştırma 2008–2024
            yillar = {c: _yil(v) for c, v in enumerate(t[3]) if _yil(v) and "-" not in str(v)}
            tur, iller_d = {}, {}
            for il, r in il_satirlari(t):
                for c, y in yillar.items():
                    if il == ULKE:
                        tur[(y,)] = r[c]
                    else:
                        iller_d.setdefault((y,), []).append(r[c])
                        ekle(il, y, "Toplulaştırılan alan", r[c], "ha", fp, "5.1")
            toplam_denetle("5.1", tur, iller_d)
            dusen["5.1 '1961-2007' birikimli ve 'Toplam Alan' sütunları alınmadı (dönem aralığı ve toplam)"] += 1
        elif no == "4.8":  # il × baraj × yıl doluluk 2010–2024 (aktif hacmi ≥ 3 hm³ barajlar)
            yillar = {c: _yil(v) for c, v in enumerate(t[3]) if _yil(v)}
            for il, r in il_satirlari(t):
                for c, y in yillar.items():
                    ekle(il, y, f"Baraj doluluk oranı | {str(r[3]).strip()}", r[c], "%", fp, "4.8")
        elif no == "2.2":  # Türkiye × yıl işletmeye açılan DSİ sulamaları
            yillar = {c: _yil(v) for c, v in enumerate(t[2]) if _yil(v)}
            ana = ""
            for r in t[4:]:
                etiket = " ".join(str(r[1] or "").split())
                if etiket:
                    ana = etiket
                g = (ana + (" | " + " ".join(str(r[2]).split()) if str(r[2] or "").strip() else "")) if etiket or r[2] else ""
                if not g or all(r[c] in ("", None) for c in yillar):
                    continue
                for c, y in yillar.items():
                    ekle(ULKE, y, g, r[c], "ha", fp, "2.2")
        elif no == "2.3":  # Türkiye × yıl sulanan alanda ürün grubu payı
            for r in t[5:]:
                y = _yil(r[1])
                if not y:
                    continue
                for c in range(2, len(r)):
                    if str(t[4][c] or "").strip():
                        ekle(ULKE, y, f"Sulanan alanda bitki deseni payı | {' '.join(str(t[4][c]).split())}", r[c], "%", fp, "2.3")
        elif no == "2.4":  # Türkiye × yıl × ürün: proje öncesi/sonrası verim ve üretim değeri
            basla = [c for c, v in enumerate(t[2]) if _yil(v)] + [len(t[2])]
            for i, c0 in enumerate(basla[:-1]):
                y = _yil(t[2][c0])
                etiket = {}
                ust = ""
                for c in range(c0, basla[i + 1]):
                    if str(t[3][c] or "").strip():
                        ust = " ".join(str(t[3][c]).split())
                    a = " ".join(str(t[4][c] or "").split())
                    if a:
                        etiket[c] = f"{ust} | {a}" if ust not in ("Birim Fiyat",) else f"Birim fiyat {a}"
                for r in t[5:]:
                    urun = " ".join(str(r[2] or "").split())
                    if not urun:
                        continue
                    kod = str(r[1] or "").strip()
                    for c, e in etiket.items():
                        birim = "TL/kg" if e.startswith("Birim fiyat") else "%" if "%" in e else "kg/da" if "kg/da" in e else "TL/da"
                        ekle(ULKE, y, f"{urun}{' (' + kod + ')' if kod else ''} | {e}", r[c], birim, fp, "2.4")
        elif no == "2.14":  # DSİ bölge × yıl ihtiyacın karşılanma oranı
            yillar = {c: _yil(v) for c, v in enumerate(t[3]) if _yil(v)}
            for r in t[4:]:
                if not str(r[1] or "").strip().isdigit():
                    continue
                bolge = " ".join(str(r[2]).split())
                bolge = bolge if bolge.endswith("Müdürlüğü") else bolge + " Müdürlüğü"
                for c, y in yillar.items():
                    ekle(bolge, y, "İhtiyacın karşılanma oranı (şebekeye alınan su / sulama suyu ihtiyacı)", r[c], "oran", fp, "2.14")
    rows = [r for r in rows if r["il"] != ULKE or any(t in r["gosterge"] for t in ("tablo 2.2]", "tablo 2.3]", "tablo 2.4]"))]
    if any(r["duzeltme"] for r in rows):
        _duzeltme_denetle(rows)
        denetim["2.4 düzeltme"] = "4 hücre tablo özdeşlikleriyle tutuyor"
    return rows, dict(dusen), denetim


def _yaz(rows, path, alanlar):
    path.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0: aynı girdi aynı baytları (ve aynı SHA-256'yı) verir
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
        import io
        f = io.TextIOWrapper(gz, encoding="utf-8", newline="")
        w = csv.DictWriter(f, fieldnames=alanlar, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        f.flush()
        f.detach()


EK_ACIKLAMA = {}


def _ek_kaydi(hedef, e, robots):
    kid = "dsi" if e in EK_ACIKLAMA else "geoboundaries" if "il_eslestirme" in e else "soilgrids"
    lis = {"dsi": DSI_LISANS, "geoboundaries": "CC BY-SA 2.0", "soilgrids": "CC BY 4.0"}[kid]
    return {"dosya": e, "kaynak_id": kid, "erisim_tarihi": "2026-12-09", "lisans": lis, "robots": robots.get(kid, ""),
            **({"aciklama": EK_ACIKLAMA[e]} if e in EK_ACIKLAMA else {}), "sha256": sha256_file(hedef / e)}


def ice_al(paket, hedef=DATA_DIR, robots=None):
    """Çekim paketini (ham/ ve cikti/ klasörleri) depo biçimine çevirir; değerlere dokunmaz.

    - SoilGrids: cikti/su_toprak_il.csv. Kaynak kimliği envanterdeki `soilgrids` olur (ürün adı manifestte), boş yıl `sabit`.
    - AQUASTAT: ham dosyadan birebir (çekim betiği değerleri 6 ondalığa yuvarlamıştı). İl `Türkiye`, kaynak `aquastat`,
      tür `kurumsal_derleme`; FAO işareti `kaynak_sembol` sütununda kalır.
    - Ek dosyalar (eşleme, tek hücre noktaları, boş hücreler, ham dosya listesi) `ek/` altına gzip'li kopyalanır.
    """
    paket, hedef = Path(paket), Path(hedef)
    robots = robots or {}
    for eski in list(hedef.glob("*.csv.gz")) + list(hedef.glob("bekleyen/*.csv.gz")):
        eski.unlink()  # yeniden üretim: eski tablolar kalmaz
    sg = []
    for r in read_rows(paket / "cikti/su_toprak_il.csv"):
        if r["kaynak_id"] != "isric-soilgrids-v2.0-1000m":
            raise ValueError(f"beklenmeyen kaynak: {r['kaynak_id']}")
        sg.append({**r, "kaynak_id": "soilgrids", "yil": r["yil"] or "sabit"})
    _yaz(sg, hedef / SOILGRIDS_DOSYA, list(ZORUNLU[:2]) + ["ay"] + list(ZORUNLU[2:]))
    ham = paket / AQUASTAT_HAM
    h = sha256_file(ham)
    aq = []
    with open(ham, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["Country"] != "Türkiye" or r["IsAggregate"] != "false":
                raise ValueError("AQUASTAT dosyasında Türkiye dışı ya da toplu satır var")
            aq.append({"il": ULKE, "yil": r["Year"], "ay": "", "gosterge": f"{r['Variable']} [{r['VariableCode']}]",
                       "deger": r["Value"].strip(),
                       # kaynakta birim boş ve açıklaması "No Measure" ise gösterge birimsizdir (endeks, oran, sayı)
                       "birim": r["Unit"] or ("birimsiz" if r["UnitDescription"] == "No Measure" else ""), "kaynak_id": "aquastat", "kaynak_turu": "kurumsal_derleme",
                       "yontem": "resmi_tablo", "erisim_tarihi": "2026-12-09", "ham_dosya": AQUASTAT_HAM, "sha256": h,
                       "lisans": "CC BY-NC-SA 4.0", "kaynak_sembol": r["Symbol"], "kaynak_sembol_aciklama": r["SymbolDescription"]})
    aq.sort(key=lambda r: (r["gosterge"], r["yil"]))
    _yaz(aq, hedef / AQUASTAT_DOSYA, list(ZORUNLU[:2]) + ["ay"] + list(ZORUNLU[2:]) + ["kaynak_sembol", "kaynak_sembol_aciklama"])
    tuik, tuik_dusen = tuik_satirlari(paket)
    if tuik:
        _yaz(tuik, hedef / TUIK_DOSYA, list(ZORUNLU[:2]) + ["ay"] + list(ZORUNLU[2:]) + ["kaynak_gozlem_durumu", "kaynak_gizlilik"])
    sulama, sulama_uyusmayan = sulama_satirlari(paket) if (paket / "ham/tuik/sulama").is_dir() else ([], [])
    if sulama:
        _yaz(sulama, hedef / SULAMA_DOSYA, list(ZORUNLU[:2]) + ["ay"] + list(ZORUNLU[2:]))
    dsi, dsi_dusen, dsi_denetim = dsi_satirlari(paket) if (paket / "ham/dsi/2024").is_dir() else ([], {}, {})
    if dsi:
        _yaz(dsi, hedef / DSI_DOSYA, list(ZORUNLU[:2]) + ["ay"] + list(ZORUNLU[2:]) + ["kaynak_ham_deger", "duzeltme"])
    ekler = []
    for ad in EK:
        if ad == "ham_dosyalar_sha256.csv":
            # Dosya adlarında tırnaksız virgül var (TÜİK "TR,DF_..."); satır sağdan bölünür: ad, bayt, sha256.
            lines = (paket / "cikti" / ad).read_text(encoding="utf-8").splitlines()
            rows = [dict(zip(("ham_dosya", "bayt", "sha256"), x.rsplit(",", 2))) for x in lines[1:] if x.strip()]
            bilinen = {r["ham_dosya"] for r in rows}
            for fp in sorted([*(paket / "ham/tuik").rglob("*"), *(paket / "ham/dsi").rglob("*")]):  # sonradan eklenen TÜİK ve DSİ ham dosyaları
                yol = fp.relative_to(paket / "ham").as_posix()
                if fp.is_file() and yol not in bilinen:
                    rows.append({"ham_dosya": yol, "bayt": str(fp.stat().st_size), "sha256": sha256_file(fp)})
        else:
            rows = read_rows(paket / "cikti" / ad)
        _yaz(rows, hedef / "ek" / (ad + ".gz"), list(rows[0]))
        ekler.append("ek/" + ad + ".gz")
    dsi_ek = {
        "DSI_214_Il_Bolge_Eslesmesi.csv": "İl → DSİ bölge müdürlüğü eşlemesi (2.14 için; DSİ metaverisi 11.12.2025, 81 il, "
                                          "metaverideki tabloyla birebir denetlendi). Bölge değeri illere dağıtılmaz.",
        "DSI_Idari_Yetki_Ornekleri.csv": "Bölge görev alanı istisnaları (DSİ faaliyet raporları 2024–2025): bazı ilçeler başka "
                                         "bölgeye bağlı; eşleme il düzeyindedir.",
        "DSI_Sulama_Sistem_Yontem_Ulusal_Ek_Bulgular.csv": "2.9 ve 2.10'un yayımlanmayan 2023–2024 yılları için ikincil kaynaklardaki "
                                                            "6 ulusal pay (Tarım Orman Şûrası çalışma belgesi, İDUSEP). K3: DSİ tablosu "
                                                            "değildir, kayıt sayılmaz; paydaları farklı, toplanmaz.",
    }
    for ad, aciklama in dsi_ek.items():
        kaynak = paket / "ham/dsi/ek" / ad
        if kaynak.is_file():
            with open(kaynak, encoding="utf-8-sig", newline="") as f:
                rows_ek = list(csv.DictReader(f))
            yol = "ek/" + ad.lower() + ".gz"
            _yaz(rows_ek, hedef / yol, list(rows_ek[0]))
            ekler.append(yol)
            EK_ACIKLAMA[yol] = aciklama
    dosyalar = [
        {"dosya": SOILGRIDS_DOSYA, "kaynak_id": "soilgrids", "urun": "ISRIC SoilGrids v2.0, 1000 m toplulaştırılmış (isric-soilgrids-v2.0-1000m)",
         "erisim_tarihi": "2026-12-09", "lisans": "CC BY 4.0", "robots": robots.get("soilgrids", ""), "satir": len(sg),
         "sha256": sha256_file(hedef / SOILGRIDS_DOSYA)},
        {"dosya": AQUASTAT_DOSYA, "kaynak_id": "aquastat", "urun": "FAO AQUASTAT Dissemination System (aquastat-ds), Türkiye",
         "erisim_tarihi": "2026-12-09", "lisans": "CC BY-NC-SA 4.0", "robots": robots.get("aquastat", ""), "satir": len(aq),
         "ham_sha256": h, "sha256": sha256_file(hedef / AQUASTAT_DOSYA)},
    ] + ([{"dosya": TUIK_DOSYA, "kaynak_id": "tuik",
            "urun": "TÜİK veri portalı, Su ve Atıksu İstatistikleri 2024, il düzeyi 4 tablo (tarayıcıdan CSV, varsayılan görünüm)",
            "erisim_tarihi": "2026-12-09", "lisans": TUIK_LISANS, "robots": robots.get("tuik", ""), "satir": len(tuik),
            "dusen_satir": tuik_dusen, "sha256": sha256_file(hedef / TUIK_DOSYA)}] if tuik else []) + ([{
            "dosya": SULAMA_DOSYA, "kaynak_id": "tuik",
            "urun": "TÜİK 2001 Genel Tarım Sayımı, tablo 2.8 (sulama sistemi) ve 2.9 (sulama kaynağı), il düzeyi XLS",
            "erisim_tarihi": "2026-12-09", "lisans": TUIK_LISANS, "robots": robots.get("tuik", ""), "satir": len(sulama),
            "yil_dogrulama": "Dosyada yıl yok; Türkiye satırı FAO 2001 sayım notuyla birebir: " + SULAMA_YIL_KAYNAK,
            "ortak_sutun_uyusmayan": sulama_uyusmayan, "sha256": sha256_file(hedef / SULAMA_DOSYA)}] if sulama else []) + ([{
            "dosya": DSI_DOSYA, "kaynak_id": "dsi",
            "urun": "DSİ Su Kaynakları İstatistikleri 2024 seti: 2.2, 2.3, 2.4 (Türkiye), 2.5, 2.13, 3.1, 4.8, 5.1 (il), 2.14 (DSİ bölgesi)",
            "erisim_tarihi": "2026-12-09", "lisans": DSI_LISANS, "robots": robots.get("dsi", ""), "satir": len(dsi),
            "dusen_satir": dsi_dusen, "toplam_denetimi": dsi_denetim,
            "duzeltme_notu": "2.4 tablosunda 2018 yılının 4 üretim değeri hücresi kaynakta bozuk yazılmış ('1.245.3', '1.441.7', "
                             "'1,076,0', '4.325.8'). Editör onayıyla (9 Aralık 2026 16.23) 1245.3, 1441.7, 1076.0 ve 4325.8 "
                             "okundu; ham metin kaynak_ham_deger sütununda. İçe alma her çalıştırmada tablonun özdeşlikleriyle "
                             "(birim fiyat × verim, önce + artış) denetler.",
            "not": "3.1 DSİ tarafından revize edildi: 2024 setindeki değerler 2023 bültenindekinden farklı (ör. Türkiye 2013 korunan "
                   "alan 1.567.910 ha, bültende 967.907,61 ha); güncel set kullanıldı.",
            "sha256": sha256_file(hedef / DSI_DOSYA)}] if dsi else []) + [_ek_kaydi(hedef, e, robots) for e in ekler]
    manifest = {"not": "Ham dosyalar depoda değil (SoilGrids 24 katman, 3,9 GB; geoBoundaries tam sınır dosyası). Listeleri ve "
                       "SHA-256'ları ek/ham_dosyalar_sha256.csv.gz içinde. Kaynak notları: KAYNAKLAR.md.",
                "dosyalar": dosyalar}
    (hedef / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"soilgrids_satir": len(sg), "aquastat_satir": len(aq), "tuik_satir": len(tuik), "tuik_dusen": tuik_dusen,
            "sulama_satir": len(sulama), "dsi_satir": len(dsi), "dsi_dusen": dsi_dusen, "dsi_denetim": dsi_denetim, "sulama_ortak_uyusmayan": len(sulama_uyusmayan), "ek": ekler}


def main(argv=None):
    """python -m app.su_toprak denetle [dizin] | ice-al <paket> [hedef]: denetim raporu (JSON). Sorun varsa çıkış kodu 1."""
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["ice-al"] and len(argv) >= 2:
        print(json.dumps(ice_al(argv[1], argv[2] if len(argv) > 2 else DATA_DIR, ROBOTS), ensure_ascii=False))
        return 0
    if not argv or argv[0] != "denetle":
        print(main.__doc__)
        return 2
    rapor = denetle(argv[1] if len(argv) > 1 else DATA_DIR)
    print(json.dumps(rapor, ensure_ascii=False, indent=1))
    return 0 if rapor["durum"] in ("gecti", "veri_yok") else 1


if __name__ == "__main__":
    sys.exit(main())
