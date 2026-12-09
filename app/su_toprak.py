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
    il_kapsami = {kid: len({k[1] for k in kayitlar if k[0] == kid and k[1] != ULKE}) for kid in kaynak_sayisi}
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
    virgülü noktaya çevrilerek birebir alınır. Türkiye toplamı ve il dışı satırlar düşer; il adı MEDAS yazımından alınır.
    Gösterge adı: boyut etiketlerinin " | " ile birleşimi (etiketi "-" olan ya da kodu "_Z" olan boyut atlanır) + veri akışı."""
    iller = iller if iller is not None else medas_illeri()
    ad_of = {_ad_anahtari(i): i for i in iller}
    rows, dusen = [], Counter()
    for fp in sorted((Path(paket) / "ham/tuik").glob("*DF_SU_ATIKSU*.csv")):
        m = re.search(r"\((TR,DF_[A-Z0-9_]+),([\d.]+)\)\.csv$", fp.name)
        akis = m.group(1)
        h = sha256_file(fp)
        with open(fp, encoding="utf-8-sig", newline="") as f:
            data = [r for r in csv.reader(f, delimiter=";") if any(x.strip() for x in r)]
        hdr, data = data[0], data[1:]
        ai, vi = hdr.index("REF_AREA"), hdr.index("Gözlem Değeri")
        ti, ui = hdr.index("Zaman (TIME_PERIOD)"), hdr.index("UNIT_MEASURE")
        gd, gz = hdr.index("GOZLEM_DURUMU"), hdr.index("GIZLILIK")
        boyutlar = [i for i in range(0, ai, 2)]
        for r in data:
            kod, ad = r[ai], r[ai + 1]
            if kod == "TR":
                dusen["Türkiye toplamı"] += 1
                continue
            il = ad_of.get(_ad_anahtari(ad))
            if len(kod) != 5 or il is None:
                dusen[f"il dışı ya da eşleşmeyen: {kod} {ad}"] += 1
                continue
            parca = [r[i + 1].strip() for i in boyutlar if r[i] != "_Z" and r[i + 1].strip() not in ("", "-")]
            v = r[vi].strip()
            rows.append({"il": il, "yil": r[ti].strip(), "ay": "", "gosterge": " | ".join(parca) + f" [{akis}]",
                         "deger": "" if v.lower() in TUIK_BOS else v.replace(",", "."), "birim": r[ui + 1].strip(),
                         "kaynak_id": "tuik", "kaynak_turu": "resmi_istatistik", "yontem": "resmi_tablo",
                         "erisim_tarihi": "2026-12-09", "ham_dosya": f"ham/tuik/{fp.name}", "sha256": h, "lisans": TUIK_LISANS,
                         "kaynak_gozlem_durumu": r[gd].strip(), "kaynak_gizlilik": r[gz].strip()})
    return rows, dict(dusen)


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


def ice_al(paket, hedef=DATA_DIR, robots=None):
    """Çekim paketini (ham/ ve cikti/ klasörleri) depo biçimine çevirir; değerlere dokunmaz.

    - SoilGrids: cikti/su_toprak_il.csv. Kaynak kimliği envanterdeki `soilgrids` olur (ürün adı manifestte), boş yıl `sabit`.
    - AQUASTAT: ham dosyadan birebir (çekim betiği değerleri 6 ondalığa yuvarlamıştı). İl `Türkiye`, kaynak `aquastat`,
      tür `kurumsal_derleme`; FAO işareti `kaynak_sembol` sütununda kalır.
    - Ek dosyalar (eşleme, tek hücre noktaları, boş hücreler, ham dosya listesi) `ek/` altına gzip'li kopyalanır.
    """
    paket, hedef = Path(paket), Path(hedef)
    robots = robots or {}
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
    ekler = []
    for ad in EK:
        if ad == "ham_dosyalar_sha256.csv":
            # Dosya adlarında tırnaksız virgül var (TÜİK "TR,DF_..."); satır sağdan bölünür: ad, bayt, sha256.
            lines = (paket / "cikti" / ad).read_text(encoding="utf-8").splitlines()
            rows = [dict(zip(("ham_dosya", "bayt", "sha256"), x.rsplit(",", 2))) for x in lines[1:] if x.strip()]
        else:
            rows = read_rows(paket / "cikti" / ad)
        _yaz(rows, hedef / "ek" / (ad + ".gz"), list(rows[0]))
        ekler.append("ek/" + ad + ".gz")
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
            "dusen_satir": tuik_dusen, "sha256": sha256_file(hedef / TUIK_DOSYA)}] if tuik else []) + [{"dosya": e, "kaynak_id": "geoboundaries" if "eslestirme" in e else "soilgrids", "erisim_tarihi": "2026-12-09",
          "lisans": "CC BY-SA 2.0" if "eslestirme" in e else "CC BY 4.0",
          "robots": robots.get("geoboundaries" if "eslestirme" in e else "soilgrids", ""), "sha256": sha256_file(hedef / e)}
         for e in ekler]
    manifest = {"not": "Ham dosyalar depoda değil (SoilGrids 24 katman, 3,9 GB; geoBoundaries tam sınır dosyası). Listeleri ve "
                       "SHA-256'ları ek/ham_dosyalar_sha256.csv.gz içinde. Kaynak notları: KAYNAKLAR.md.",
                "dosyalar": dosyalar}
    (hedef / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"soilgrids_satir": len(sg), "aquastat_satir": len(aq), "tuik_satir": len(tuik), "tuik_dusen": tuik_dusen, "ek": ekler}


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
