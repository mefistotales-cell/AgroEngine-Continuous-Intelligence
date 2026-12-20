"""Ortak orchestrator'ın araştırma yürütücüsü (V2 §15): tek bir araştırma sorusundan 13 adım.

`master_orchestrator` yayına giden editoryal adım çizelgesidir; bu modül aynı orchestrator'ın araştırma kısmını
yürütür ve sonucunu o çizelgeye işleyebilir (`grafa_isle`). Yeni bir uzman motor değildir: mevcut motorların
depodaki çıktılarını (`datasets/`) ve `agroengine_hesap`'ı salt okur, isteğe bağlı olarak ortak hazineyi
(DuckDB arşivi) salt okunur tarar. Hazineye yazmaz (tek yazar kuralı); 13. adım yalnız hafıza adayı üretir.

Adımlar:
  1 cerceve      soruyu, ürünleri, illeri ve istenen motorları doğrula
  2 eslestir     ürün ve ili veri anahtarlarına eşle (MEDAS, pazar, iklim ve don adları, plaka)
  3 hazine       ortak hazinede ürün/il geçen kayıtları say (arşiv verilmezse "taranmadı")
  4 eksikler     konu × ürün × il için hangi verinin bulunmadığını belirle
  5 motorlar     uzman motorları çalıştır; biri hata verirse diğerleri sürer
  6 kaynaklar    her kaynağın türünü, adresini ve özetini (SHA-256) denetle
  7 bilim        bilimsel kayıtları kanıt düzeyine göre say; künye ≠ bulgu
  8 turkiye      Türkiye uyarlama taraması (research_synthesis.turkey_screen)
  9 ekonomi      maliyet bileşenleri; tam maliyet, verim ve fiyat yoksa brüt marj ve başabaş üretilmez
  10 alternatif  soruda verilen alternatifler için kanıt var mı; kanıtsız karşılaştırma yapılmaz
  11 rapor       kaynaklı Markdown rapor ve SVG grafik
  12 belirsizlik belirsizlikler ve saha kanıtı ihtiyaçları
  13 hafiza      doğrulanmış (resmî, özetli) bilgiler için hafıza adayları; hazineye yazılmaz

Öğrenme: ortak ders kaydı (`app.arastirma_dersleri`, yalnız `etkin` dersler) bilim motorunda ve 7. adımda uygulanır
(konu dışı başlık dışlama, alıntı cümle sınıfı, kanıt tanımı, kişisel veri maskesi); koşu kaydı `dersler` alanında
uygulanan, karşılığı olmayan ve aday dersleri listeler. Deneyim belleği (`--kuyruk`) önceki koşuları okur ve yazar.

Her çalışma için görev kimliği, adım başına kullanılan motorlar, kaynaklar, süre ve hata kaydı tutulur
(`kayit.json`). Çıktılar iç analizdir: yayın yok, sitede görünmez.

    python -m app.arastirma_yurutucu SORU.json --out KLASOR [--hazine research.duckdb ...]
"""
from app.consistency import open_archive_db
import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"  # motor envanteri (V2 §12) katmanı

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets"

ADIMLAR = ["cerceve", "eslestir", "hazine", "eksikler", "motorlar", "kaynaklar", "bilim", "turkiye", "ekonomi",
           "alternatif", "rapor", "belirsizlik", "hafiza"]
ADIM_ADI = {"cerceve": "Sorunun çerçevesi", "eslestir": "Ürün ve coğrafya eşleştirme", "hazine": "Ortak hazine taraması",
            "eksikler": "Eksik bilgiler", "motorlar": "Uzman motorlar", "kaynaklar": "Kaynak doğrulama",
            "bilim": "Bilimsel kanıt", "turkiye": "Türkiye uyarlaması", "ekonomi": "Ekonomik hesap",
            "alternatif": "Alternatif çözümler", "rapor": "Rapor ve grafik", "belirsizlik": "Belirsizlik ve saha ihtiyacı",
            "hafiza": "Kalıcı hafıza adayları"}
MOTORLAR = ("iklim", "don", "toprak", "su", "uretim", "ekonomi", "pazar", "bilim", "teknoloji", "hayvancilik", "yem",
            "thi")
# İl listesi boş bırakılabilen (Türkiye düzeyinde çalışan) motorlar
ULUSAL_MOTORLAR = {"bilim", "teknoloji", "hayvancilik", "yem", "thi", "pazar"}
# Katalog anahtarı → TÜİK aylık üretici fiyatı anahtarı (bitkilerde MEDAS alt ürünleriyle aynı)
FIYAT_ANAHTARI = {"dairy": ["raw_cow_milk"], "sheep": ["raw_sheep_milk"], "goat": ["raw_goat_milk"],
                  # ürün anahtarı verilmemiş TÜİK maddeleri madde koduyla (madde:<kod>) bağlanır
                  "fig": ["madde:01_22_14_00_00"], "pistachio": ["madde:01_25_34_00_00"],
                  "poultry": ["madde:01_47_21_00_00"],
                  "aquaculture": ["madde:03_00_24_00_01", "madde:03_00_23_00_01", "madde:03_00_23_00_03",
                                  "madde:03_00_23_00_05"]}
# NASA POWER günlük THI yalnız rakımı ovaya yakın hücrelerde okunur (0,5° hücre; kıyı istasyonu dağ hücresine düşebilir)
NASA_OVA_RAKIM_M = 300
# Katalog anahtarı (agroengine_hesap) → MEDAS/pazar alt ürünleri, iklim-ürün bağı ve don rehberindeki Türkçe ad
ALT_URUN = {"citrus": ["orange", "mandarin", "lemon", "grapefruit"]}
# AgroEngine maliyet kataloğunda (config/agrovoc_concepts.json, AGROVOC'tan üretilir) olmayan, yalnız bilgi hazinesinden
# (TAGEM/TOB SPB) araştırılan ürünler. Maliyet hesabı yapılmaz; ekonomi motoru bunu eksik olarak yazar.
HAZINE_URUN = {"fig": "incir", "pistachio": "antepfıstığı", "aquaculture": "su ürünleri"}
TR_AD = {"maize": "mısır", "wheat": "buğday", "barley": "arpa", "cotton": "pamuk", "citrus": "narenciye",
         "sunflower": "ayçiçeği", "tomato": "domates", "pepper": "biber", "potato": "patates", "watermelon": "karpuz",
         "olive": "zeytin", "grape": "üzüm", "peanut": "yerfıstığı", "soy": "soya", "rice": "çeltik", **HAZINE_URUN}
DON_AD = {"maize": "mısır (dane)", "cotton": "pamuk", "tomato": "domates (yer)", "watermelon": "karpuz"}
HAYVANSAL = {"dairy", "cattle", "sheep", "goat", "poultry", "honey", "aquaculture"}
# TAGEM-DSİ 2017 rehberi × MEDAS tablosundaki 'anahtar' (ürün çeşidi ayrı satırdır; listedeki ilk ad birincildir).
# Verilmeyen ürünlerde anahtar TR_AD ile aynıdır.
REHBER_AD = {"maize": ["mısır (dane)", "mısır (silajlık)"], "tomato": ["domates (sofralık)", "domates (salçalık)"],
             "pepper": ["biber (sivri)", "biber (dolmalık)", "biber (salçalık)"],
             "olive": ["zeytin (yağlık)", "zeytin (sofralık)"], "grape": ["üzüm (sofralık)", "üzüm (şaraplık)"],
             "soy": ["soya fasülyesi"], "avocado": ["avokado"], "banana": ["muz"]}
# Ortak hazinede ve SPB standart kayıtlarında aranan Türkçe ürün/tür sözcükleri (sözcük başı eşleşmesi; metin eşleşmesi
# kaydın konuyla ilgili olduğunu kanıtlamaz). Verilmeyen ürünlerde TR_AD kullanılır.
HAZINE_TERIM = {"citrus": ["narenciye", "turunçgil", "portakal", "mandalina", "mandarin", "limon", "greyfurt"],
                "dairy": ["süt"], "cattle": ["sığır", "besi"], "sheep": ["koyun"], "goat": ["keçi"],
                "poultry": ["tavuk", "kanatlı", "piliç", "broyler", "yumurta"], "honey": ["arıcılık", "bal arısı", "bal üretim"],
                "avocado": ["avokado"], "banana": ["muz"], "soy": ["soya"],
                "fig": ["incir"], "pistachio": ["antep fıstığı", "antepfıstığı", "fıstık"],
                "aquaculture": ["su ürünleri", "balık", "alabalık", "levrek", "çipura", "midye", "hamsi", "akuakültür"]}
# PR #365: TAGEM/TOB sektör politika belgelerinin (SPB) standart kayıtları; araştırma salt okur
# Ürün sözcüğü geçse de ürüne ait olmayan kayıtlar (yetiştiricilik ≠ avcılık)
HAZINE_HARIC = {"aquaculture": ["avcılık", "avcılığı"]}
SPB_STD = Path("bilgi_hazinesi") / "uretici" / "spb_std.csv.gz"
SPB_ETIKET = ("Ürün", "Konu", "Tür")
# Türkiye AQUASTAT göstergeleri (FAO kodu); her biri için en son resmî (A) kayıt ve en son kayıt ayrı verilir
AQUASTAT_KOD = ("4250", "4254", "4253", "4313", "4461", "4331", "4550", "4557", "4188")
AQUASTAT_SEMBOL = {"A": "resmî", "E": "tahmin", "I": "imputasyon", "X": "dış kaynak"}
# Çok yıllık bitkiler: kuruluş (fidan, dikim) ile yıllık işletme maliyeti ayrılmalı (V2 §5); motor henüz ayırmıyor
COK_YILLIK = {"citrus", "olive", "grape", "avocado", "banana", "fig", "pistachio"}
TOPRAK_GOSTERGE = ("soc_0-5cm_mean", "phh2o_0-5cm_mean", "clay_0-5cm_mean", "sand_0-5cm_mean")
# 1 km il tablosunda olmayan, 250 m GEE özetinden okunan değişkenler (kaba parça, karbon yoğunluğu ve stoku, su tutma)
TOPRAK_GEE_EK = ("cfvo", "ocd", "ocs", "wv0033", "wv1500")


class AdimHatasi(Exception):
    pass


def _csv(path):
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _kaynak(ad, yol=None, url=None, tur="", donem="", lisans=""):
    k = {"ad": ad, "tur": tur, "donem": donem, "lisans": lisans}
    if url:
        k["url"] = url
    if yol:
        p = Path(yol)
        k["dosya"] = p.relative_to(ROOT).as_posix() if p.is_absolute() and ROOT in p.parents else str(p)
        if p.exists():
            k["sha256"] = _sha(p)
    return k


def _kucuk(x):
    """Türkçe büyük/küçük harf: İ→i, I→ı (str.lower 'İ'yi 'i̇' yapar)."""
    return str(x).replace("İ", "i").replace("I", "ı").lower()


def _terimler(u):
    return HAZINE_TERIM.get(u) or ([TR_AD[u]] if u in TR_AD else [])


def _spb_kayitlar(es, sayfalar, iller, data=DATA, urunler=None):
    """SPB standart kayıtlarından sayfası ve ili verilen, ürün/tür/konu metninde ürün sözcüğü geçen kayıtlar.
    Dönüş: [(ürün anahtarı, satır, alanlar)], dosya yolu (dosya yoksa boş liste ve None)."""
    yol = data / SPB_STD
    if not yol.exists():
        return [], None
    desen = {u: re.compile("|".join(r"(?<!\w)" + re.escape(t) for t in _terimler(u)))
             for u in (urunler or es["urunler"]) if _terimler(u)}
    out = []
    for r in _csv(yol):
        if r["sayfa"] not in sayfalar or r["il"] not in iller:
            continue
        a = json.loads(r["alanlar_json"])
        metin = _kucuk(" ".join(str(a.get(k) or "") for k in SPB_ETIKET))
        tum = _kucuk(" ".join(str(v) for v in a.values() if isinstance(v, str)))  # hariç tutma tüm metin alanlarında
        out += [(u, r, a) for u, d in desen.items() if d.search(metin) and not any(h in tum for h in HAZINE_HARIC.get(u, ()))]
    return out, yol


def _spb_son(kayitlar):
    """Aynı (ürün, il, sayfa, değer dışı alanlar) için yalnız en son yıl. Dönüş: {(ürün, il): [kayıt, ...]}.
    Her kayıt belge, tablo ve PDF sayfasıyla izlenebilir; değer belgedeki gibidir (dönüştürülmez)."""
    son = {}
    for u, r, a in kayitlar:
        deger = [(k, v) for k, v in a.items() if k != "Yıl" and isinstance(v, (int, float)) and not isinstance(v, bool)]
        if len(deger) != 1:
            continue
        etiket = {k: v for k, v in a.items() if k != "Yıl" and k != deger[0][0]}
        anahtar = (u, r["il"], r["sayfa"], deger[0][0], json.dumps(etiket, ensure_ascii=False, sort_keys=True))
        yil = a.get("Yıl")
        if anahtar in son and (son[anahtar]["yil"] or 0) >= (yil or 0):
            continue
        son[anahtar] = {"sayfa": r["sayfa"], "alanlar": etiket, "yil": yil, "deger_alani": deger[0][0], "deger": deger[0][1],
                        "kaynak": f"{r['belge']} SPB, {r['tablo']}, PDF s.{r['pdf_sayfa']}", "dogrulama": r["dogrulama"]}
    out = {}
    for (u, il, *_), k in sorted(son.items(), key=lambda x: (x[0][:3], -(x[1]["yil"] or 0))):
        out.setdefault((u, il), []).append(k)
    return out


def _aquastat_ozet(yol):
    """Türkiye AQUASTAT seçili göstergeleri: en son resmî (A) kayıt ve en son kayıt. Son kayıt resmî değilse ve resmî
    kayıttan %25'ten fazla ayrılıyorsa seri kırılması uyarısı yazılır (değer düzeltilmez)."""
    g = {}
    for r in _csv(yol):
        kod = re.search(r"\[(\d+)\]\s*$", r["gosterge"])
        if not kod or kod.group(1) not in AQUASTAT_KOD or not r["deger"]:
            continue
        x = g.setdefault(r["gosterge"], {"resmi": None, "son": None})
        k = {"yil": r["yil"], "deger": round(float(r["deger"]), 3), "birim": r["birim"], "sembol": r["kaynak_sembol"],
             "sembol_anlami": AQUASTAT_SEMBOL.get(r["kaynak_sembol"], r["kaynak_sembol"])}
        if not x["son"] or r["yil"] > x["son"]["yil"]:
            x["son"] = k
        if r["kaynak_sembol"] == "A" and (not x["resmi"] or r["yil"] > x["resmi"]["yil"]):
            x["resmi"] = k
    for x in g.values():
        rs, sn = x["resmi"], x["son"]
        if rs and sn["sembol"] != "A" and rs["deger"] and abs(sn["deger"] - rs["deger"]) / abs(rs["deger"]) > 0.25:
            x["uyari"] = (f"seri kırılması: {sn['yil']} {sn['sembol_anlami']} değeri {sn['deger']:g}, son resmî ({rs['yil']}) "
                          f"{rs['deger']:g}; resmî değer esas alınır, fark kaynakla doğrulanmadan yorumlanmaz")
    return g


def _sayi(x):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- uzman motor bağdaştırıcıları (salt okur)
# Her biri: {"bulgu": {il: {...}}, "kaynaklar": [...], "eksik": [(konu, ürün|None, il, neden)], "uyari": [...]}

# ERA5-Land / CHIRPS yıllık yağış oranı bu aralığın dışındaysa uyarı (81 il × 2015–2025 ölçümünde p10 0,82, p90 1,40)
YAGIS_ORAN_ARALIGI = (0.75, 1.35)


def _chirps_tarim_yillik(data, plaka, yillar):
    """CHIRPS il aylık tarım ağırlıklı yağıştan, 12 ayı tam olan yılların yıllık toplamı."""
    yol = data / "iklim" / "chirps_il_aylik.csv.gz"
    if not yol.exists():
        return {}
    top, ay = {}, {}
    for r in _csv(yol):
        y = int(r["yil"])
        if int(r["plaka"]) == plaka and y in yillar and r["yagis_mm_tarim"]:
            top[y] = top.get(y, 0.0) + float(r["yagis_mm_tarim"])
            ay[y] = ay.get(y, 0) + 1
    return {y: v for y, v in top.items() if ay[y] == 12 and v > 0}


def motor_iklim(es, data=DATA):
    """AgERA5 il yıllık tablosu il ağırlık merkezindeki TEK 0,1° hücredir; tarım alanını temsil etmeyebilir
    (ör. Mersin'in merkezi Toroslardadır). Bu yüzden tarım alanı ağırlıklı CHIRPS yağış normali yanına konur ve
    ikisi %30'dan fazla ayrışırsa uyarı yazılır. SPEI il alanı ortalamasıdır (CHIRPS + AgERA5 ET₀)."""
    yol = data / "iklim" / "agera5_il_yillik.csv.gz"
    man = json.loads((data / "iklim" / "agera5_manifest.json").read_text(encoding="utf-8")).get("il_hucreleri", {})
    iller = set(es["iller"])
    rows = [r for r in _csv(yol) if r["il"] in iller]
    bulgu, eksik, uyari = {}, [], ["İklim değerleri model/yeniden analiz türevidir, istasyon ölçümü değildir.",
                                   "AgERA5 il değerleri il ağırlık merkezindeki tek hücredir; tarım alanını temsil "
                                   "etmeyebilir. Tarım ağırlıklı değerler: CHIRPS yağış normali, AgERA5 ET₀ (su motoru)."]
    for il in es["iller"]:
        rr = [r for r in rows if r["il"] == il]
        if not rr:
            eksik.append(("iklim", None, il, "AgERA5 il serisinde yok"))
            continue
        ort = lambda k: round(sum(_sayi(r[k]) for r in rr) / len(rr), 1)  # noqa: E731
        h = man.get(str(int(rr[0]["plaka"])), {})
        bulgu[il] = {"plaka": int(rr[0]["plaka"]), "yontem": "tek_hucre_il_agirlik_merkezi",
                     "hucre": [h.get("hucre_enlem"), h.get("hucre_boylam")],
                     "donem": f"{min(r['yil'] for r in rr)}-{max(r['yil'] for r in rr)}", "yil_sayisi": len(rr),
                     "ort_sicaklik_c": ort("tmean_ort_c"), "yillik_yagis_mm": ort("yagis_toplam_mm"),
                     "don_gunu": ort("don_gunu_tmin_lt0"), "tmax_35_ustu_gun": ort("tmax_ge35_gun"),
                     "gdd_taban10": ort("gdd_taban10"), "en_uzun_kurak_dizi_gun": ort("en_uzun_kurak_dizi_gun")}
    e5 = data / "iklim" / "era5land_il_yillik.csv.gz"
    e5_rows = [r for r in _csv(e5) if r["il"] in iller and r["agirlik"] == "tarim"] if e5.exists() else []
    for il in list(bulgu):
        rr = [r for r in e5_rows if r["il"] == il]
        if not rr:
            eksik.append(("iklim", None, il, "tarım alanı ağırlıklı sıcaklık, don günü ve sıcak gün serisi yok "
                                             "(ERA5-Land il tablosunda bu il yok)"))
            continue
        ort = lambda k: round(sum(_sayi(r[k]) for r in rr) / len(rr), 1)  # noqa: E731
        bulgu[il]["era5land_tarim_agirlikli"] = {
            "donem": f"{min(r['yil'] for r in rr)}-{max(r['yil'] for r in rr)}", "yil_sayisi": len(rr),
            "ort_sicaklik_c": ort("t2m_ort_c"), "yillik_yagis_mm": ort("yagis_toplam_mm"),
            "don_gunu": ort("don_gunu_tmin_lt0"), "tmax_35_ustu_gun": ort("sicak_gun_tmax_ge35"),
            "kapsama": _sayi(rr[0]["kapsama"]), "gun_tanimi": "UTC"}
        ch = _chirps_tarim_yillik(data, int(rr[0]["plaka"]), {int(r["yil"]) for r in rr})
        if ch:
            e5y = {int(r["yil"]): _sayi(r["yagis_toplam_mm"]) for r in rr}
            oran = round(sum(e5y[y] for y in ch) / sum(ch.values()), 2)
            bulgu[il]["era5land_tarim_agirlikli"]["chirps_yagis_orani"] = {"oran": oran, "yil_sayisi": len(ch)}
            if not YAGIS_ORAN_ARALIGI[0] <= oran <= YAGIS_ORAN_ARALIGI[1]:
                bulgu[il]["era5land_tarim_agirlikli"]["yagis_uyarisi"] = (
                    f"ERA5-Land tarım ağırlıklı yağışı aynı yıllarda CHIRPS'in {oran:g} katı; bu ilde ERA5-Land yağışı "
                    "tek başına kullanılmamalı")
    if e5_rows:
        uyari.append("ERA5-Land tarım ağırlıklı değerler de yeniden analizdir (0,1°); AgERA5 tek hücre değeriyle farkı "
                     "temsil farkıdır, ölçüm hatası sayılmaz. Gün UTC'dir (TSİ değil).")
    chirps = data / "iklim" / "chirps_il_normal_1991_2020.csv.gz"
    plakalar = {b["plaka"]: il for il, b in bulgu.items()}
    for r in _csv(chirps):
        il = plakalar.get(int(r["plaka"]))
        if il and r["ay"] == "0" and r["normal_mm_tarim"]:
            t = _sayi(r["normal_mm_tarim"])
            bulgu[il]["chirps_tarim_yagis_normali_mm"] = t
            tek = bulgu[il]["yillik_yagis_mm"]
            if t and abs(tek - t) / t > 0.30:
                bulgu[il]["temsil_uyarisi"] = (f"tek hücre yağışı {tek:g} mm, tarım alanı normali {t:g} mm "
                                               f"(%{100 * (tek - t) / t:+.0f}); tek hücre değerleri bu il için tarımı temsil etmiyor")
    spei = {}
    for r in _csv(data / "iklim" / "kuraklik_spi_spei_il_aylik.csv.gz"):
        if r["il"] in iller and r["olcek_ay"] == "12" and r["ay"] == "12" and r["spei"]:
            spei.setdefault(r["il"], []).append((int(r["yil"]), float(r["spei"])))
    for il, s in spei.items():
        s.sort()
        son = s[-10:]
        if il in bulgu:
            bulgu[il]["spei12_aralik_son10"] = {"donem": f"{son[0][0]}-{son[-1][0]}",
                                                "kurak_yil_spei_lt_-1": sum(v < -1 for _, v in son)}
    return {"bulgu": bulgu, "eksik": eksik,
            "kaynaklar": [_kaynak("Copernicus AgERA5 il yıllık özeti (tek hücre)", yol, url="https://doi.org/10.24381/cds.6c68c9bb",
                                  tur="model_yeniden_analiz_turevi", donem="2015-2025", lisans="CC-BY"),
                          *([_kaynak("Copernicus ERA5-Land il yıllık özeti (tarım alanı ağırlıklı)", e5,
                                     url="https://doi.org/10.24381/cds.e2161bac", tur="model_yeniden_analiz_turevi",
                                     donem="2015-2025", lisans="CC BY 4.0")] if e5_rows else []),
                          _kaynak("CHIRPS il yağış normali 1991-2020 (tarım alanı ağırlıklı)", chirps,
                                  tur="uydu_istasyon_birlesik", donem="1991-2020"),
                          _kaynak("SPI/SPEI il aylık (CHIRPS + AgERA5 ET₀, il alanı ortalaması)",
                                  data / "iklim" / "kuraklik_spi_spei_il_aylik.csv.gz", tur="model_yeniden_analiz_turevi")],
            "uyari": uyari}


def motor_don(es, data=DATA):
    yol = data / "iklim" / "don_rehber_ekim_karsilastirma.csv"
    rows = list(_csv(yol))
    bulgu, eksik = {}, []
    for u in es["urunler"]:
        ad = DON_AD.get(u)
        for il in es["iller"]:
            r = next((r for r in rows if r["il"] == il and r["urun"] == ad), None) if ad else None
            if r is None:
                eksik.append(("don", u, il, "don–ekim karşılaştırması bu ürün için yok"))
                continue
            bulgu.setdefault(il, {})[u] = {"rehber_ekim_gunu": r["rehber_ekim_gunu"], "son_don_en_gec": r["son_don_en_gec"],
                                           "durum": r["durum"]}
    return {"bulgu": bulgu, "eksik": eksik,
            "kaynaklar": [_kaynak("Karaoğlu 2014 don takvimi × TAGEM-DSİ 2017 ekim rehberi", yol, tur="yayin_tablosu",
                                  donem="1978-2012")], "uyari": []}


def motor_toprak(es, data=DATA):
    yol = data / "su_toprak" / "soilgrids_il.csv.gz"
    iller = set(es["iller"])
    bulgu, eksik = {}, []
    for r in _csv(yol):
        if r["il"] in iller and r["yontem"] == "il_ortalamasi" and r["gosterge"] in TOPRAK_GOSTERGE:
            bulgu.setdefault(r["il"], {})[r["gosterge"]] = f"{r['deger']} {r['birim']}"
    eksik = [("toprak", None, il, "SoilGrids il ortalaması yok") for il in es["iller"] if il not in bulgu]
    gee = data / "su_toprak" / "ek" / "soilgrids_gee_250m_il_ozet.csv.gz"
    kaynaklar = [_kaynak("ISRIC SoilGrids 2.0 il ortalaması", yol, tur="model_tahmini", lisans="CC BY 4.0")]
    if gee.exists():
        for r in _csv(gee):
            if r["il_adi"] in bulgu and r["kod"] in TOPRAK_GEE_EK:
                bulgu[r["il_adi"]][f"{r['kod']}_{r['derinlik']}_250m"] = f"{r['ortalama']} {r['birim']}"
        kaynaklar.append(_kaynak("ISRIC SoilGrids 2.0, 250 m il özeti (Google Earth Engine, ek dosya)", gee,
                                 tur="model_tahmini", lisans="CC BY 4.0"))
    return {"bulgu": bulgu, "eksik": eksik, "kaynaklar": kaynaklar,
            "uyari": ["SoilGrids model tahminidir; tarla analizinin yerini tutmaz."]}


def motor_su(es, data=DATA):
    iller = set(es["iller"])
    bulgu, eksik = {}, []
    et0 = data / "iklim" / "agera5_et0_il_yillik.csv.gz"
    for r in _csv(et0):
        if r["il"] in iller and r["yontem"] == "tarim_agirlikli" and r["gosterge"] == "et0_toplam_mm":
            bulgu.setdefault(r["il"], {}).setdefault("et0_tarim_agirlikli_mm", {})[r["yil"]] = _sayi(r["deger"])
    for il, b in bulgu.items():
        v = b.pop("et0_tarim_agirlikli_mm")
        b["et0_yillik_ort_mm"] = round(sum(v.values()) / len(v), 0)
        b["et0_donem"] = f"{min(v)}-{max(v)}"
    rehber = data / "ekim" / "il_urun_rehber_medas.csv"
    for r in _csv(rehber):
        for u in es["urunler"]:
            if r["il"] in iller and r["anahtar"] in (REHBER_AD.get(u) or [TR_AD.get(u)]) and r["etc_merkez_mm"]:
                bulgu.setdefault(r["il"], {}).setdefault("urun_etc_cesit_mm", {}).setdefault(u, {})[r["anahtar"]] = \
                    _sayi(r["etc_merkez_mm"])
    for b in bulgu.values():
        for u, ces in (b.get("urun_etc_cesit_mm") or {}).items():
            b.setdefault("urun_etc_mm", {})[u] = ces[next(a for a in (REHBER_AD.get(u) or [TR_AD.get(u)]) if a in ces)]
    dsi = data / "su_toprak" / "dsi_su_kaynaklari_2024.csv.gz"
    for r in _csv(dsi):
        if r["il"] in iller and r["gosterge"].startswith("Sulama oranı") and r["deger"]:
            b = bulgu.setdefault(r["il"], {})
            if r["yil"] >= b.get("dsi_sulama_orani_yil", ""):
                b["dsi_sulama_orani"], b["dsi_sulama_orani_yil"] = _sayi(r["deger"]), r["yil"]
    tarife = _dsi_tarife()
    for il in es["iller"]:
        if il not in bulgu:
            eksik.append(("su", None, il, "ET₀ ve DSİ kaydı yok"))
        elif tarife:
            bulgu[il]["dsi_sulama_ucreti_turkiye_araligi"] = tarife
            eksik.append(("su", None, il, "ürün ve sulama birliği bazında DSİ sulama ücreti yok (yalnız Türkiye geneli "
                                          "en düşük–en yüksek aralığı); sulama maliyeti hesaplanmadı"))
        for u in es["urunler"]:
            if u not in bulgu.get(il, {}).get("urun_etc_mm", {}) and u not in HAYVANSAL:
                eksik.append(("su", u, il, "TAGEM-DSİ 2017 rehberinde bu ürün için il ETc yok"))
    aq = data / "su_toprak" / "aquastat_turkiye.csv.gz"
    ulusal = _aquastat_ozet(aq) if aq.exists() else {}
    return {"bulgu": bulgu, "eksik": eksik, "ulusal": {"aquastat": ulusal},
            "kaynaklar": [_kaynak("AgERA5 FAO-56 ET₀ (tarım ağırlıklı)", et0, tur="model_yeniden_analiz_turevi"),
                          *([_kaynak("FAO AQUASTAT Türkiye", aq, url="https://data.apps.fao.org/aquastat/",
                                     tur="kurumsal_derleme", lisans="CC BY-NC-SA 4.0")] if ulusal else []),
                          _kaynak("TAGEM-DSİ 2017 bitki su tüketimi rehberi × MEDAS", rehber, tur="resmi_yayin", donem="2017"),
                          _kaynak("DSİ 2024 istatistikleri, sulama oranı", dsi, tur="resmi_istatistik"),
                          *([_kaynak("DSİ sulama ücret tarifeleri 2017–2026 (ikincil derleme)",
                                     ROOT / "config" / "tepge_raporlari.json", tur="ikincil_derleme",
                                     donem=str(tarife["yil"]))] if tarife else [])],
            "uyari": ["Rehber ETc 2017 istasyon hesabıdır; tarla sulama ihtiyacı yöntem ve toprağa göre değişir.",
                      *(["AQUASTAT Türkiye düzeyidir; E/I/X sembollü değerler resmî değildir, seri kırılmaları ayrıca "
                         "işaretlidir."] if ulusal else []),
                      *(["DSİ sulama ücreti yalnız Türkiye geneli aralıktır (ürün ve birlik ayrımı yok, ikincil kaynak); "
                         "maliyete konmadı."] if tarife else [])]}


def _dsi_tarife(path=None):
    """DSİ sulama ücret tarifesi, en son yıl: alan (TL/da) ve hacim (TL/1000 m³) en düşük–en yüksek aralığı. İkincil
    derleme (editör onayı 11 Aralık 2026; Resmî Gazete metniyle karşılaştırılmadı). Ürün ayrımı yoktur."""
    path = path or ROOT / "config" / "tepge_raporlari.json"
    try:
        tt = [t for t in json.loads(Path(path).read_text(encoding="utf-8")).get("dsi_tarife_aktarimlari") or []
              if t.get("alan_tl_da")]
    except (OSError, ValueError):
        return None
    if not tt:
        return None
    t = max(tt, key=lambda x: x["yil"])
    return {"yil": t["yil"], "alan_tl_da": t["alan_tl_da"], "hacim_tl_1000m3": t["hacim_tl_1000m3"],
            "karar": t.get("karar"), "resmi_gazete_tarihi": t.get("resmi_gazete_tarihi"), "dogrulama": t.get("dogrulama")}


def _medas_urunleri(u):
    return set(ALT_URUN.get(u, [u]))


def motor_uretim(es, data=DATA):
    yol = data / "official" / "medas_il.csv.gz"
    iller = set(es["iller"])
    hedef = {u: _medas_urunleri(u) for u in es["urunler"] if u not in HAYVANSAL}
    ham = {}
    for r in _csv(yol):
        if r["province"] not in iller or r["metric"] not in ("crop_production", "crop_yield", "harvested_area",
                                                               "orchard_area"):
            continue
        for u, alt in hedef.items():
            if r["product"] in alt:
                ham.setdefault((r["province"], u), []).append(r)
    bulgu, eksik = {}, []
    for il in es["iller"]:
        for u in hedef:
            rr = ham.get((il, u), [])
            if not rr:
                eksik.append(("uretim", u, il, "MEDAS'ta kayıt yok"))
                continue
            son = max(int(r["year"]) for r in rr)
            sr = [r for r in rr if int(r["year"]) == son]
            uret = sum(_sayi(r["value"]) or 0 for r in sr if r["metric"] == "crop_production")
            verim = sorted({(r["product_name"], r["value"], r["unit"]) for r in sr if r["metric"] == "crop_yield"})
            seri = {}
            for r in rr:
                if r["metric"] == "crop_production":
                    seri[int(r["year"])] = seri.get(int(r["year"]), 0) + (_sayi(r["value"]) or 0)
            on = [seri[y] for y in sorted(seri)[-10:]]
            bulgu.setdefault(il, {})[u] = {"son_yil": son, "uretim_ton": round(uret), "verim": verim,
                                           "uretim_son10_min_max_ton": [round(min(on)), round(max(on))] if on else None,
                                           "son_yil_gecici_olabilir": True}
    spb, spb_yol = _spb_kayitlar(es, {"Üretim verim", "SPB sektör göstergesi (ek)"}, iller, data, list(hedef))
    spb = [x for x in spb if x[1]["sayfa"] == "Üretim verim" or "ağaç varlığı" in _kucuk(x[2].get("Konu", ""))]
    for (u, il), xs in _spb_son(spb).items():
        bulgu.setdefault(il, {}).setdefault(u, {})["spb"] = xs
    return {"bulgu": bulgu, "eksik": eksik,
            "kaynaklar": [_kaynak("TÜİK MEDAS bitkisel üretim il tablosu", yol, url="https://biruni.tuik.gov.tr/medas/",
                                  tur="resmi_istatistik"),
                          *([_kaynak("TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar", spb_yol,
                                     tur="resmi_yayin")] if spb else [])],
            "uyari": ["MEDAS son yıl geçici olabilir (TÜİK dipnotu); il toplamları Türkiye toplamına eşit olmayabilir."]}


def _maliyet_hesapla(il, u):
    from app import agroengine_hesap as ah
    return ah.calculate(ah.load(), il, u)


def _destek_ozet(d):
    """AgroEngine sonucundaki destek (tarimsal_destek.agroengine_destek): yıl başına koşulsuz temel destek ve koşullu
    destekler ayrı; koşullular toplanmaz (aynı alanda hepsi birden alınamayabilir)."""
    if not d:
        return None
    if not d.get("uygulanir"):
        return {"uygulanir": d.get("uygulanir"), "not": d.get("not")}
    yillar = {}
    for s in d.get("satirlar") or []:
        y = yillar.setdefault(s["yil"], {"temel_tl_da": None, "kosullu": {}})
        if s["destek"] == "temel":
            y["temel_tl_da"] = s["tl_da"]
        else:
            y["kosullu"][s["destek"]] = s["tl_da"]
    return {"uygulanir": True, "urun": d.get("urun"), "diger_urunler": d.get("diger_urunler"), "yillar": yillar,
            "not": d.get("not")}


def motor_ekonomi(es, data=DATA, hesap=None):
    hesap = hesap or _maliyet_hesapla
    bulgu, eksik, kaynaklar = {}, [], []
    for il in es["iller"]:
        for u in es["urunler"]:
            if u in HAZINE_URUN:
                eksik.append(("ekonomi", u, il, "AgroEngine maliyet kataloğunda yok (yalnız bilgi hazinesi ürünü); "
                                                "maliyet kalemi hesabı yapılmadı"))
                continue
            r = hesap(il, u)
            bil = {k: {"aralik": v.get("range"), "birim": v.get("unit")} for k, v in (r.get("components") or {}).items()}
            bulgu.setdefault(il, {})[u] = {"tam": bool(r.get("complete")), "toplam_aralik": r.get("total_range"),
                                           "kismi_toplam_aralik": r.get("partial_total_range"), "bilesenler": bil,
                                           "baslik": r.get("headline"), "fiyat_yillari": r.get("price_years", []),
                                           "destek": _destek_ozet(r.get("destek"))}
            for g in r.get("gaps") or []:
                eksik.append(("ekonomi", u, il, g.get("explanation") or g["component"]))
            for s in r.get("sources") or []:
                if isinstance(s, dict):
                    kaynaklar.append({"ad": s.get("title") or s.get("id"), "url": s.get("url"), "tur": "maliyet_kaynagi"})
    kaynaklar.append(_kaynak("AgroEngine girdi fiyatları", ROOT / "config" / "agroengine_girdi_fiyatlari.json",
                             tur="kaynakli_fiyat"))
    spb, spb_yol = _spb_kayitlar(es, {"Bitkisel maliyet", "Ürün fiyat", "Girdi fiyat", "Destek politika"},
                                 {"Türkiye", *es["iller"]}, data, [u for u in es["urunler"] if u not in HAYVANSAL])
    spb_ozet = {f"{il}/{u}": xs for (u, il), xs in _spb_son(spb).items()}
    if spb:
        kaynaklar.append(_kaynak("TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar", spb_yol, tur="resmi_yayin"))
    uyari = ["AgroEngine maliyeti türetilmiş iç analizdir; resmî maliyet değildir.",
             "Destek ayrı gelir kalemidir, maliyetten düşülmez; yalnız temel destek koşulsuz sayılır, diğerleri koşulludur "
             "(planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) ve kesin gelir sayılmaz."]
    cy = sorted(set(es["urunler"]) & COK_YILLIK)
    if cy:
        uyari.append(f"Çok yıllık ürün ({', '.join(cy)}): kuruluş ve yıllık işletme maliyeti ayrılmadı; 'tohum' kalemi kuruluşa "
                     "aittir. Ayrım editör kararı bekliyor; bu ürünlerde maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.")
    if spb_ozet:
        uyari.append("SPB maliyet, fiyat ve destek kayıtları belgedeki yıl ve birimiyle verilir; AgroEngine maliyet hesabına "
                     "konmaz (yıl, kapsam ve birim farklı olabilir).")
    return {"bulgu": bulgu, "eksik": eksik, "kaynaklar": kaynaklar, "uyari": uyari, "spb": spb_ozet}


def _ulusal_fiyat(es, data=DATA):
    """TÜİK Türkiye geneli aylık üretici fiyatı (il ya da borsa fiyatı değil): ürün başına son kayıt, son 12 kayıt aralığı
    ve bir yıl önceki aynı ay. Kayıt olmayan ay yoktur (sıfır sayılmaz); birim tablodaki gibidir."""
    yol = data / "pazar" / "tuik_uretici_fiyat_aylik.csv"
    if not yol.exists():
        return {}, None
    hedef = {u: FIYAT_ANAHTARI.get(u) or sorted(_medas_urunleri(u)) for u in es["urunler"]}
    tum = {}
    for r in _csv(yol):
        if r["urun_anahtari"]:
            tum.setdefault(r["urun_anahtari"], []).append(r)
        tum.setdefault("madde:" + r["madde_kodu"], []).append(r)
    out = {}
    for u, anahtarlar in hedef.items():
        for k in anahtarlar:
            rr = sorted(tum.get(k, []), key=lambda r: r["donem"])
            if not rr:
                continue
            son12 = rr[-12:]
            v = [float(r["deger"]) for r in son12]
            once = f"{int(rr[-1]['donem'][:4]) - 1}{rr[-1]['donem'][4:]}"
            out.setdefault(u, {})[k] = {
                "madde": rr[-1]["madde_adi"], "birim": rr[-1]["birim"], "son_donem": rr[-1]["donem"],
                "son_deger": float(rr[-1]["deger"]), "son12_kayit_donem": [son12[0]["donem"], son12[-1]["donem"]],
                "son12_min": min(v), "son12_max": max(v), "kayit": len(rr),
                "bir_yil_once": next((float(r["deger"]) for r in rr if r["donem"] == once), None)}
    kunye = json.loads((yol.with_name("tuik_uretici_fiyat_manifest.json")).read_text(encoding="utf-8"))
    kaynak = _kaynak("TÜİK aylık üretici fiyatları (Tarım-ÜFE madde fiyatı, SDMX " + kunye["kaynak_akis"] + ")", yol,
                     url=kunye["kaynak_url"], tur="resmi_istatistik",
                     donem=f"{kunye['donem'][0]}–{kunye['donem'][1]}", lisans=kunye["lisans"])
    return out, kaynak


def motor_pazar(es, data=DATA):
    mat, bor = data / "pazar" / "il_urun_pazar_matrisi.csv", data / "pazar" / "borsa_fiyatlari.csv"
    iller = set(es["iller"])
    bulgu, eksik, kaynaklar = {}, [], [_kaynak("İl × ürün pazar matrisi", mat, tur="turetilmis_kapsam")]
    hedef = {u: _medas_urunleri(u) for u in es["urunler"]}
    for r in _csv(mat):
        for u, alt in hedef.items():
            if r["il"] in iller and r["urun_anahtari"] in alt:
                b = bulgu.setdefault(r["il"], {}).setdefault(u, {"borsa_fiyat_kaydi": 0, "hal_bulteninde": False,
                                                                 "fiyatlar": []})
                b["borsa_fiyat_kaydi"] += int(r["borsa_fiyat_kaydi"] or 0)
                b["hal_bulteninde"] = b["hal_bulteninde"] or bool(r["hal_bulteninde"])
    for r in _csv(bor):
        for u, alt in hedef.items():
            if r["il"] in iller and r["urun_anahtari"] in alt:
                fiyat = {"urun": r["urun_bultendeki"], "tarih": r["bulten_tarihi"], "islem": r["islem_durumu"],
                         "en_az": _sayi(r["en_az"]), "en_cok": _sayi(r["en_cok"]), "para": r["para_birimi"],
                         "birim": r["birim"], "url": r["kaynak_url"]}
                bulgu.setdefault(r["il"], {}).setdefault(u, {"borsa_fiyat_kaydi": 0, "hal_bulteninde": False,
                                                             "fiyatlar": []})["fiyatlar"].append(fiyat)
                kaynaklar.append({"ad": r["kurum"], "url": r["kaynak_url"], "tur": "borsa_bulteni", "donem": r["bulten_tarihi"],
                                  "sha256": r["kaynak_sha256"]})
    for il in es["iller"]:
        for u in es["urunler"]:
            f = bulgu.get(il, {}).get(u, {}).get("fiyatlar", [])
            if not [x for x in f if x["islem"] == "islem_var"]:
                eksik.append(("pazar", u, il, "işlem görmüş borsa fiyatı yok"))
    ulusal, uk = _ulusal_fiyat(es, data)
    if uk:
        kaynaklar.append(uk)
    for u in es["urunler"]:
        if u not in ulusal:
            eksik.append(("pazar", u, None, "TÜİK ulusal üretici fiyatında bire bir eşleşen madde yok"))
    return {"bulgu": bulgu, "eksik": eksik, "kaynaklar": kaynaklar, "ulusal": ulusal,
            "uyari": ["İşlem olmayan günler sıfır fiyat sayılmaz; birim 'kanit_gerekli' olan fiyat kg fiyatı varsayılmaz.",
                      "TÜİK fiyatı Türkiye geneli aylık ortalama üretici fiyatıdır; il ya da borsa işlem fiyatı değildir."]}


def _anahtar_kelimeler(es):
    k = set()
    for u in es["urunler"]:
        k |= {u, TR_AD.get(u, u)} | set(ALT_URUN.get(u, []))
    k |= {w.lower() for w in es.get("anahtar_kelimeler", [])}
    return {x for x in k if x}


# TOB/TAGEM işlenmiş belgeleri (app.tob_belge; sunucuda DURUM/tob-erisim.sqlite3). Verilmezse okunmaz.
TOB_DURUM = None
# Ortak hazinedeki tam metin incelemesi (app.comparison.science_fulltext.bulgular, B2 ve üstü). arastir() koşu süresince
# verir; verilmezse künyeler "okunmadı" kalır. Salt okunur.
KANIT_ARSIVI = ()


def _hazine_kanitlari(arsivler):
    """DOI (küçük harf) → hazinedeki en son tam metin incelemesi."""
    from app.comparison import science_fulltext as sf
    out = {}
    for a in arsivler or ():
        for f in sf.bulgular(str(a), min_level="B2"):
            if f.get("doi"):
                out.setdefault(f["doi"].lower(), f)
    return out


def _kanit_ozeti(f):
    """Hazine incelemesi → motor kaydı: yöntem ve sonuç alıntıları (ortak ders kaydıyla sınıflı), konum, lisans notu."""
    al = lambda xs, n: [{"metin": x.get("text"), "konum": x.get("anchor") or x.get("page"), **({"etiket": x["label"]} if  # noqa: E731
                                                                                                    x.get("label") else {})}
                        for x in xs[:n]]
    sonuc = [{**_dersli_alinti({"metin": r.get("text") or ""}), "konum": r.get("anchor") or r.get("page"),
              "tablo": r.get("match")} for r in f["results"][:5]]
    return {"duzey": f["science_level"], "gerekce": f.get("level_reason"), "tasarim": al(f["design"], 2),
            "orneklem": al(f["sample"], 2), "kontrol": al(f["control"], 2), "sonuclar": sonuc,
            "sinirliliklar": al(f["limitations"], 2), "b4_adayi": f.get("b4_candidate", False),
            "lisans": f.get("license"), "alinti_yok": f.get("quotes_withheld"), "kaynak": f.get("source_url")}

# Ortak ders kaydının (config/arastirma_dersleri.json, app.arastirma_dersleri) bu yürütücüde uygulanan kural türleri.
# Yalnız `etkin` dersler uygulanır; `aday` dersler editör onayı bekler ve yalnız listelenir.
DERS_TURLERI = {"dislama": "bilim kayıtlarında konu dışı başlık ayrılır (silinmez, gerekçesiyle listelenir)",
                "arka_plan_kalibi": "alıntı cümlesi arka plan sınıfına girer",
                "bulgu_tanimi": "bulgu = sayı + karşılaştırma + birim",
                "kanit_tanimi": "yalnız bulgu sınıfı cümle kanıt sayılır",
                "desen": "terim eşleşmesi ortak desenle (sonunda boşluk = tam sözcük)"}


def ders_ozeti(path=None):
    """Koşu kaydı için: uygulanan etkin dersler, bu yürütücüde karşılığı olmayan etkin dersler ve adaylar."""
    from app import arastirma_dersleri as ad
    tum = ad.yukle(path or ad.YOL)
    tur = lambda d: (d.get("kural") or {}).get("tur")  # noqa: E731
    etkin = [d for d in tum if d.get("durum") == "etkin"]
    return {"uygulanan": [{"id": d["id"], "tur": tur(d), "nasil": DERS_TURLERI[tur(d)]} for d in etkin
                          if tur(d) in DERS_TURLERI and not (tur(d) == "dislama" and (d.get("kural") or {}).get("gorev"))],
            "bu_yurutucude_yok": [{"id": d["id"], "tur": tur(d)} for d in etkin
                                  if tur(d) not in DERS_TURLERI or (d.get("kural") or {}).get("gorev")],
            "aday": [d["id"] for d in tum if d.get("durum") == "aday"],
            "kaynak": "config/arastirma_dersleri.json"}


def _dersli_alinti(x):
    """TOB/TAGEM alıntısına ortak ders kaydıyla cümle sınıfı ekler; kişisel veri (e-posta) maskelenir."""
    from app import arastirma_dersleri as ad
    metin = ad.kisisel_temizle(x.get("metin") or "")
    return {**x, "metin": metin, "sinif": ad.cumle_sinifi(metin)}


def motor_bilim(es, data=DATA):
    yol = data / "bilim" / "eksik_arastirma.json"
    from app import arastirma_dersleri as ad
    kel = _anahtar_kelimeler(es)
    kayit, dislanan = [], []
    hazine = _hazine_kanitlari(KANIT_ARSIVI)
    for e in json.loads(yol.read_text(encoding="utf-8"))["entries"]:
        p = e["payload"]
        metin = (p.get("title") or "").lower()  # arama sorgusu değil, yalnız yayının başlığı
        if any(re.search(rf"\b{re.escape(k)}\b", metin) for k in kel):
            terim = ad.dislama_eslesmesi(p.get("title") or "")
            if terim:  # ortak ders kaydı (dışlama): konu dışı; silinmez, gerekçesiyle ayrılır
                dislanan.append({"baslik": p.get("title"), "doi": p.get("doi"), "terim": terim, "kaynak": "eksik_arastirma"})
                continue
            r = {"baslik": p.get("title"), "doi": p.get("doi"), "yil": p.get("year"),
                 "duzey": p.get("science_level"), "dogrulama": p.get("verification"),
                 "bulgu": p.get("finding"), "konum": p.get("location")}
            f = hazine.get((p.get("doi") or "").lower())
            if f:  # künye hazinede tam metinle incelenmiş: incelemenin sonucu kullanılır
                k = _kanit_ozeti(f)
                bulgu = next((x["metin"] for x in k["sonuclar"] if x["sinif"] == "bulgu"), None)
                r.update(duzey=k["duzey"], kanit=k,
                         dogrulama="tam metin incelendi (kural tabanlı otomatik çıkarım; editör doğrulaması değil)",
                         bulgu=bulgu or (f"tam metin incelendi; lisans alıntıya kapalı ({k['lisans']}): bulgu kaynağında "
                                         f"okunur" if k["alinti_yok"] else "tam metin incelendi; bulgu sınıfı sonuç cümlesi "
                                         "bulunamadı"))
            kayit.append(r)
    bulgu = {"kayitlar": kayit, "dislanan": dislanan}
    kaynaklar = [_kaynak("Eksik araştırma kayıtları (#289, Europe PMC künye)", yol, tur="bilimsel_kunye")]
    if any(x.get("kanit") for x in kayit):
        kaynaklar += [_kaynak("Ortak hazine: tam metin incelemesi (science_fulltext; Europe PMC JATS / yayıncı PDF)", a,
                              tur="bilimsel_tam_metin") for a in KANIT_ARSIVI]
    uyari = ["DOI ve künye bulunması bulgunun doğrulandığı anlamına gelmez."]
    if TOB_DURUM:
        from app import tob_belge
        tob = tob_belge.kanitlar(TOB_DURUM, es["urunler"])
        belgeler = []
        for b in tob["belgeler"]:
            terim = ad.dislama_eslesmesi(b.get("baslik") or "")
            if terim:
                dislanan.append({"baslik": b.get("baslik"), "kaynak_adresi": b.get("kaynak"), "terim": terim, "kaynak": "tob_tagem"})
                continue
            belgeler.append({**b, "verim": [_dersli_alinti(x) for x in b.get("verim") or []],
                             "ekonomik": [_dersli_alinti(x) for x in b.get("ekonomik") or []]})
        tob = {**tob, "belgeler": belgeler}
        if tob["belgeler"]:
            bulgu["tob_tagem"] = tob
            kaynaklar.append(_kaynak("TOB/TAGEM kurumsal belgeleri (Docling, kural tabanlı alıntı)", TOB_DURUM,
                                     tur="kurumsal_rapor", lisans="belgede belirtilmemiş; yeniden yayın editör kararı"))
            uyari.append("TOB/TAGEM alıntıları otomatik çıkarımdır, editör doğrulaması değildir; aynı başlıklı yayınlar tek "
                         "köken sayılır (bagimsiz_koken).")
    eksik = [] if kayit or bulgu.get("tob_tagem") else [("bilim", None, "Türkiye", "eşleşen bilimsel kayıt yok")]
    return {"bulgu": bulgu, "eksik": eksik, "kaynaklar": kaynaklar, "uyari": uyari}


def motor_teknoloji(es, data=DATA):
    yol = data / "agtech" / "projects.json"
    kel = _anahtar_kelimeler(es)
    proj = [p for p in json.loads(yol.read_text(encoding="utf-8"))
            if any(k in json.dumps(p, ensure_ascii=False).lower() for k in kel)]
    bulgu = {"projeler": [{"ad": p.get("name"), "bolge": p.get("region"), "basari_olcutu": p.get("success")} for p in proj]}
    kaynaklar = [_kaynak("AgTech pilot tasarımları", yol, tur="tasarim_gerceklesmemis")]
    uyari = ["Pilot tasarımları gerçekleşmiş saha denemesi değildir."]
    cordis = data / "agtech" / "cordis" / "cordis_tarim_projeleri.csv.gz"
    if cordis.exists():
        desen = re.compile(r"\b(?:" + "|".join(re.escape(k) for k in sorted(kel, key=len, reverse=True)) + r")\b", re.I)
        eslesen = [r for r in _csv(cordis) if desen.search(r["title"] or "")]
        tr = [r for r in eslesen if r["turkiye_ortakli"] == "1"]
        bulgu["cordis"] = {"baslikta_eslesen": len(eslesen), "turkiye_ortakli": len(tr),
                           "turkiye_ortakli_projeler": [{"id": r["id"], "kisaltma": r["acronym"], "baslik": r["title"],
                                                         "program": r["frameworkProgramme"], "baslangic": r["startDate"],
                                                         "bitis": r["endDate"]} for r in tr[:10]]}
        kaynaklar.append(_kaynak("CORDIS H2020 ve Horizon Europe tarım projeleri (editörün ara dosyasından)", cordis,
                                 url="https://cordis.europa.eu/", tur="proje_kaydi", donem="2014-2027", lisans="CC BY 4.0"))
        uyari.append("CORDIS eşleşmesi yalnız proje başlığındaki ürün adıdır; proje sonucu ya da kanıt değildir, ilgisiz "
                     "başlıklar (ör. arkeoloji) eşleşebilir.")
    return {"bulgu": bulgu, "eksik": [] if proj else [("teknoloji", None, "Türkiye", "eşleşen pilot/proje tasarımı yok")],
            "kaynaklar": kaynaklar, "uyari": uyari}


def motor_hayvancilik(es, data=DATA):
    yol = data / "hayvancilik" / "kayitlar.jsonl"
    tur = {"dairy": "sigir", "cattle": "sigir", "sheep": "koyun", "goat": "keci", "poultry": "tavuk", "honey": "bal_arisi"}
    hedef = {tur[u] for u in es["urunler"] if u in tur}
    bulgu = {}
    with open(yol, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["ulke"] == "Türkiye" and r["tur"] in hedef:
                b = bulgu.setdefault(r["tur"], {}).setdefault(r["gosterge"], {})
                if r["donem"] >= b.get("donem", ""):
                    b.update({"donem": r["donem"], "deger": r["deger"], "birim": r["birim"], "kanit": r["kanit_duzeyi"],
                              "kaynak": r["kaynak_url"]})
    eksik = [("hayvancilik", None, il, "il düzeyinde hayvan sayısı/süt üretimi kaydı yok (TÜİK indirmesi bekleniyor)")
             for il in es["iller"]]
    spb, spb_yol = _spb_kayitlar(es, {"Hayvan performans", "Hayvancılık maliyet", "Hayvan varlığı (ek)", "Üretim verim",
                                      "Ürün fiyat", "Girdi fiyat", "Destek politika"}, {"Türkiye", *es["iller"]}, data,
                                 [u for u in es["urunler"] if u in HAYVANSAL])
    spb_ozet = {f"{il}/{u}": xs for (u, il), xs in _spb_son(spb).items()}
    return {"bulgu": bulgu, "eksik": eksik, "spb": spb_ozet,
            "kaynaklar": [_kaynak("Hayvancılık kayıtları (FAOSTAT, ulusal)", yol, tur="resmi_istatistik"),
                          *([_kaynak("TAGEM/TOB sektör politika belgeleri (SPB), standart kayıtlar", spb_yol,
                                     tur="resmi_yayin")] if spb else [])],
            "uyari": ["Türkiye düzeyindedir; il düzeyi değildir.",
                      *(["SPB kayıtları belgedeki yıl ve birimiyle verilir; tarihsel maliyet ve fiyatlar güncel değer olarak "
                         "kullanılmaz."] if spb else [])]}


# yem_besin_basina_maliyet.csv senaryoları (mısır silajı, yonca kuru otu, süt yemi, buğday samanı) geviş getirenlere aittir
GEVIS_GETIREN = {"dairy", "cattle", "sheep", "goat"}


def motor_yem(es, data=DATA):
    yol = data / "hayvancilik" / "yem_besin_basina_maliyet.csv"
    disi = sorted(set(es["urunler"]) - GEVIS_GETIREN)
    eksik_tur = [("yem", u, "Türkiye", "bu tür için yem besin başına maliyet senaryosu yok (mevcut senaryolar geviş "
                                       "getiren yemleri); yem fiyatı varsa hayvancılık motorundaki SPB girdi fiyatlarındadır")
                 for u in disi]
    if not set(es["urunler"]) & GEVIS_GETIREN:
        return {"bulgu": {}, "eksik": eksik_tur, "kaynaklar": [],
                "uyari": ["Yem senaryoları geviş getiren hayvanlar içindir; bu türe uygulanmadı."]}
    rows = list(_csv(yol))
    return {"bulgu": {"senaryolar": [{"senaryo": r["senaryo"], "tl_kg_km": r["tl_kg_km"], "tl_mj_me": r["tl_mj_me"],
                                      "tl_kg_hp": r["tl_kg_hp"], "neden_bos": r["neden_bos"]} for r in rows]},
            "eksik": [("yem", None, "Türkiye", f"{r['senaryo']}: {r['neden_bos']}") for r in rows if r["neden_bos"]] + eksik_tur,
            "kaynaklar": [_kaynak("Yem besin başına maliyet", yol, tur="turetilmis")],
            "uyari": ["Besin değeri tek başına güvenli rasyon için yeterli değildir; hayvan sağlığı önerisi uzman doğrulaması ister."]}


def motor_thi(es, data=DATA):
    """Aylık öğle THI yaklaşımı (NRC 1971; iklim_thi). Eşik ve stres sınıfı yazılmaz (türe/ırka göre değişir,
    kaynaksız eşik yok). İl verilmezse 81 ilin son tam yıldaki en yüksek aylık değerinin dağılımı verilir."""
    yol = data / "iklim" / "thi_il_aylik.csv.gz"
    rows = list(_csv(yol))
    ay_sayisi = {}
    for r in rows:
        ay_sayisi[(r["il"], r["yil"])] = ay_sayisi.get((r["il"], r["yil"]), 0) + 1
    tam = [int(y) for (_, y), n in ay_sayisi.items() if n == 12]
    son = max(tam) if tam else None
    tepe = {}
    for r in rows:
        if int(r["yil"]) == son:
            v = _sayi(r["deger"])
            if r["il"] not in tepe or v > tepe[r["il"]][0]:
                tepe[r["il"]] = (v, int(r["ay"]))
    iller = [i for i in es["iller"] if i in tepe] or sorted(tepe)
    degerler = sorted(tepe[i][0] for i in iller)
    bulgu = {"yil": son, "yontem": "aylık öğle THI yaklaşımı, il ağırlık merkezi tek hücre",
             "il_sayisi": len(iller), "tepe_min": degerler[0] if degerler else None,
             "tepe_medyan": degerler[len(degerler) // 2] if degerler else None, "tepe_max": degerler[-1] if degerler else None,
             "en_yuksek_5": [{"il": i, "thi": tepe[i][0], "ay": tepe[i][1]}
                             for i in sorted(iller, key=lambda i: -tepe[i][0])[:5]]}
    kaynaklar = [_kaynak("THI il aylık (AgERA5 türevi, NRC 1971 formülü)", yol, tur="model_yeniden_analiz_turevi")]
    eksik = [("thi", None, "Türkiye", "öğle THI'sinin günlük serisi ve stres günü sayısı yok (günlük AgERA5 nem depoda yok)")]
    nasa = data / "iklim" / "nasa_power_nokta_aylik.csv.gz"
    if nasa.exists():
        istenen = set(es["iller"])
        tepe, ova_disi = {}, set()
        for r in _csv(nasa):
            if istenen and r["il"] not in istenen:
                continue
            if float(r["power_rakim_m"]) > NASA_OVA_RAKIM_M:
                ova_disi.add(r["nokta_id"])
                continue
            if int(r["yil"]) == son and r["thi_gunluk_ort_max"]:
                v = float(r["thi_gunluk_ort_max"])
                # aynı MERRA-2 hücresine (0,5° × 0,625°) düşen noktalar tek hücre sayılır; ilk noktanın adı kullanılır
                hucre = (round(float(r["enlem"]) / 0.5), round(float(r["boylam"]) / 0.625))
                if hucre in tepe and tepe[hucre][2][0] != r["nokta_id"]:
                    continue
                if hucre not in tepe or v > tepe[hucre][0]:
                    tepe[hucre] = (v, int(r["ay"]), (r["nokta_id"], r["ad"], r["il"], r["power_rakim_m"]))
        d = sorted(v for v, _, _ in tepe.values())
        bulgu["nasa_gunluk"] = {
            "yontem": "günlük ortalama T2M ve RH2M ile NRC 1971 THI'nin yıllık en yüksek değeri (öğle THI'si değil, ondan düşük)",
            "yil": son, "nokta": len(tepe), "rakim_siniri_m": NASA_OVA_RAKIM_M, "elenen_yuksek_hucre": len(ova_disi),
            "sayim": "ayrı MERRA-2 hücresi (aynı hücreye düşen noktalar bir kez)",
            "tepe_min": d[0] if d else None, "tepe_medyan": d[len(d) // 2] if d else None, "tepe_max": d[-1] if d else None,
            "en_yuksek_5": [{"nokta": k[1], "il": k[2], "hucre_rakim_m": k[3], "thi": v, "ay": a}
                            for v, a, k in sorted(tepe.values(), key=lambda x: -x[0])[:5]]}
        kaynaklar.append(_kaynak("NASA POWER nokta × ay özeti (MERRA-2 türevi, 0,5° hücre)", nasa, tur="model_yeniden_analiz_turevi"))
    return {"bulgu": bulgu, "eksik": eksik, "kaynaklar": kaynaklar,
            "uyari": ["THI eşiği ve stres sınıfı verilmedi: hayvan türü ve ırka göre değişir; aylık yaklaşım stres günü vermez.",
                      "NASA POWER günlük THI model türevidir ve yalnız rakımı ≤ 300 m hücrelerden okunur; ölçüm değildir."]}


MOTOR = {"thi": motor_thi, "iklim": motor_iklim, "don": motor_don, "toprak": motor_toprak, "su": motor_su, "uretim": motor_uretim,
         "ekonomi": motor_ekonomi, "pazar": motor_pazar, "bilim": motor_bilim, "teknoloji": motor_teknoloji,
         "hayvancilik": motor_hayvancilik, "yem": motor_yem}


# ---------------------------------------------------------------- adımlar

def adim_cerceve(ctx):
    s = ctx["soru"]
    for k in ("id", "soru", "urunler", "motorlar"):
        if not s.get(k):
            raise AdimHatasi(f"soruda '{k}' yok")
    if not isinstance(s.get("iller"), list):
        raise AdimHatasi("soruda 'iller' listesi yok (Türkiye düzeyi için boş liste)")
    if not s["iller"] and set(s["motorlar"]) - ULUSAL_MOTORLAR:
        raise AdimHatasi(f"il verilmeden çalışmayan motor: {sorted(set(s['motorlar']) - ULUSAL_MOTORLAR)}")
    if not re.fullmatch(r"[a-z0-9_-]+", s["id"]):
        raise AdimHatasi("id yalnız küçük harf, rakam, - ve _ içerebilir")
    bilinmeyen = sorted(set(s["motorlar"]) - set(MOTORLAR))
    if bilinmeyen:
        raise AdimHatasi(f"bilinmeyen motor: {bilinmeyen}")
    from app import agroengine_hesap as ah
    katalog = set(ah.crop_keys()) | set(HAZINE_URUN)
    yok = sorted(set(s["urunler"]) - katalog)
    if yok:
        raise AdimHatasi(f"katalogda olmayan ürün: {yok}")
    return {"soru": s["soru"], "urunler": s["urunler"], "iller": s["iller"] or ["Türkiye düzeyi"], "motorlar": s["motorlar"],
            "alternatifler": s.get("alternatifler", []), "motoru_olmayan_konular": s.get("motoru_olmayan_konular", [])}


def adim_eslestir(ctx):
    iller = {r["il"]: r["plaka"] for r in _csv(ctx["data"] / "iklim" / "agera5_il_yillik.csv.gz")}
    yok = [i for i in ctx["soru"]["iller"] if i not in iller]
    if yok:
        raise AdimHatasi(f"il adı tanınmadı: {yok}")
    return {"iller": ctx["soru"]["iller"], "plaka": {i: iller[i] for i in ctx["soru"]["iller"]},
            "urunler": ctx["soru"]["urunler"],
            "urun_anahtarlari": {u: {"medas_pazar": sorted(_medas_urunleri(u)), "turkce": TR_AD.get(u),
                                     "don": DON_AD.get(u), "hayvansal": u in HAYVANSAL,
                                     "hazine_terimleri": _terimler(u), "rehber": REHBER_AD.get(u) or [TR_AD.get(u)]}
                                 for u in ctx["soru"]["urunler"]},
            "anahtar_kelimeler": ctx["soru"].get("anahtar_kelimeler", [])}


def _tam_sozcuk(x):
    """DuckDB (RE2) için küçük harfli tam sözcük deseni; \\pL Unicode harftir (\\b yalnız ASCII'dir)."""
    return r"(^|\PL)" + re.escape(_kucuk(x)) + r"(\PL|$)"


def adim_hazine(ctx):
    """Ortak hazinede ürün terimi VE il adı geçen satırlar (tablo başına), ayrıca yalnız ürün terimi geçenler."""
    if not ctx["hazine"]:
        return {"taranmadi": "hazine arşivi verilmedi (--hazine)", "sayimlar": {}}
    import duckdb
    es = ctx["sonuc"]["eslestir"]
    urun = sorted({x for u in es["urunler"] for x in [u, es["urun_anahtarlari"][u]["turkce"]] +
                   es["urun_anahtarlari"][u]["medas_pazar"] + es["urun_anahtarlari"][u].get("hazine_terimleri", []) if x})
    iller = sorted(es["iller"])
    sayim = {}
    for yol in ctx["hazine"]:
        with open_archive_db(str(yol), read_only=True) as db:
            for (tablo,) in db.execute("SELECT table_name FROM duckdb_tables() WHERE schema_name='main' ORDER BY 1").fetchall():
                # Yalnız sütun değerleri taranır (sütun adları değil); terim tam sözcük olarak aranır ('süt' ≠ 'sütun').
                sutunlar = [d[0] for d in db.execute(f'SELECT * FROM "{tablo}" LIMIT 0').description]
                metin = "lower(concat_ws(' ', " + ", ".join(f'CAST("{c}" AS VARCHAR)' for c in sutunlar) + "))"
                u_kosul = "(" + " OR ".join(f"regexp_matches({metin}, ?)" for _ in urun) + ")"
                # il verilmezse (Türkiye düzeyi) ürün ∧ il sayımı yapılmaz
                i_kosul = "(" + " OR ".join(f"regexp_matches({metin}, ?)" for _ in iller) + ")" if iller else "FALSE"
                n_u, n_ui = db.execute(
                    f'SELECT count(*) FILTER (WHERE {u_kosul}), count(*) FILTER (WHERE {u_kosul} AND {i_kosul}) '
                    f'FROM "{tablo}"', [_tam_sozcuk(x) for x in urun] * 2 + [_tam_sozcuk(x) for x in iller]).fetchone()
                if n_u:
                    sayim[f"{Path(yol).stem}.{tablo}"] = {"urun": int(n_u), "urun_ve_il": int(n_ui)}
    return {"urun_terimleri": urun, "iller": iller, "sayimlar": sayim,
            "not": "Tam sözcük metin eşleşmesidir (yalnız değerler); kaydın konuyla ilgili olduğunu kanıtlamaz (ör. 'maize' yem "
                   "hammaddesi kaydında da geçer)."}


def adim_motorlar(ctx):
    es = ctx["sonuc"]["eslestir"]
    out = {}
    for m in ctx["soru"]["motorlar"]:
        t0 = time.monotonic()
        try:
            r = ctx["motor"][m](es, ctx["data"])
            r["durum"] = "tamam"
        except Exception as e:  # motor yalıtımı: biri düşerse diğerleri sürer
            r = {"durum": "basarisiz", "hata": f"{type(e).__name__}: {e}", "bulgu": {}, "eksik": [], "kaynaklar": [],
                 "uyari": []}
        r["sure_ms"] = round((time.monotonic() - t0) * 1000)
        out[m] = r
    return out


def adim_eksikler(ctx):
    mo = ctx["sonuc"].get("motorlar") or {}
    satir = [{"konu": k, "urun": u, "il": il, "neden": n} for r in mo.values() for (k, u, il, n) in r.get("eksik", [])]
    for konu in ctx["soru"].get("motoru_olmayan_konular", []):
        satir.append({"konu": konu, "urun": None, "il": None, "neden": "bu konu için uzman motor ya da veri yok"})
    for m, r in mo.items():
        if r.get("durum") == "basarisiz":
            satir.append({"konu": m, "urun": None, "il": None, "neden": f"motor çalışmadı: {r['hata']}"})
    return {"eksikler": satir, "konu_basina": {m: sum(1 for x in satir if x["konu"] == m) for m in mo}}


def adim_kaynaklar(ctx):
    mo = ctx["sonuc"].get("motorlar") or {}
    tum, gorulen = [], set()
    for m, r in mo.items():
        for k in r.get("kaynaklar", []):
            anahtar = (k.get("ad"), k.get("url"), k.get("dosya"))
            if anahtar in gorulen:
                continue
            gorulen.add(anahtar)
            durum = "izlenebilir" if (k.get("sha256") and (k.get("url") or k.get("dosya"))) else \
                ("adres_var_ozet_yok" if (k.get("url") or k.get("dosya")) else "izlenemez")
            tum.append({**k, "motor": m, "durum": durum})
    return {"kaynaklar": tum, "durum_sayisi": {d: sum(1 for k in tum if k["durum"] == d)
                                               for d in ("izlenebilir", "adres_var_ozet_yok", "izlenemez")},
            "not": "Ağdan yeniden indirilmedi; özet, depodaki dosyanın ya da bültenin kayıtlı SHA-256'sıdır."}


def adim_bilim(ctx):
    b = (ctx["sonuc"].get("motorlar") or {}).get("bilim")
    if not b or b.get("durum") != "tamam":
        return {"degerlendirilmedi": "bilim motoru çalışmadı ya da istenmedi"}
    k = b["bulgu"]["kayitlar"]
    duzey = {}
    for x in k:
        duzey[x["duzey"] or "belirsiz"] = duzey.get(x["duzey"] or "belirsiz", 0) + 1
    okunmamis = sum(1 for x in k if "okunmadı" in (x.get("bulgu") or ""))
    incelenen = [x for x in k if x.get("kanit")]
    tam_metin = {"incelenen": len(incelenen),
                 "duzey": {d: sum(1 for x in incelenen if x["kanit"]["duzey"] == d) for d in ("B2", "B3")},
                 "bulgu_cumlesi_olan": sum(1 for x in incelenen if any(s["sinif"] == "bulgu" for s in x["kanit"]["sonuclar"])),
                 "alinti_lisansla_kapali": sum(1 for x in incelenen if x["kanit"]["alinti_yok"]),
                 "tabloyla_eslesen_sonuc": sum(1 for x in incelenen for s in x["kanit"]["sonuclar"]
                                               if s.get("tablo") == "tabloyla eşleşti"),
                 "not": "Tam metin incelemesi kural tabanlı otomatik çıkarımdır; bulgu editör doğrulaması bekler."}
    siniflar = {}
    for belge in (b["bulgu"].get("tob_tagem") or {}).get("belgeler", []):
        for x in belge.get("verim", []) + belge.get("ekonomik", []):
            siniflar[x["sinif"]] = siniflar.get(x["sinif"], 0) + 1
    ders = {"dislanan": len(b["bulgu"].get("dislanan") or []), "alinti_siniflari": siniflar,
            "kanit_sayilan_alinti": siniflar.get("bulgu", 0),
            "not": "Ortak ders kaydı uygulandı: yalnız 'bulgu' sınıfı alıntı kanıt sayılır (D03, D08); konu dışı başlık "
                   "dışlandı (D01). Sınıf otomatik çıkarımdır, editör doğrulaması değildir."}
    return {"kayit": len(k), "duzey": duzey, "bulgu_metni_okunmamis": okunmamis, "ders": ders, "tam_metin": tam_metin,
            "bagimsizlik": "denetlenmedi (aynı deney verisini kullanan çalışmalar ayıklanmadı)",
            "sonuc": "kanıt değerlendirmesi yapılamaz: bulgu metni okunmamış" if okunmamis == len(k) and k else
                     ("eşleşen kayıt yok" if not k else "kısmi")}


def adim_turkiye(ctx):
    from app.research_synthesis import turkey_screen
    mo = ctx["sonuc"].get("motorlar") or {}
    tamam = lambda m: (mo.get(m) or {}).get("durum") == "tamam" and bool((mo.get(m) or {}).get("bulgu"))  # noqa: E731
    fiyat = any(f["islem"] == "islem_var" for il in (mo.get("pazar") or {}).get("bulgu", {}).values()
                for u in il.values() for f in u.get("fiyatlar", []))
    baglam = {"climate": "supported" if tamam("iklim") or tamam("thi") else "unknown", "soil": "supported" if tamam("toprak") else "unknown",
              "water": "supported" if tamam("su") else "unknown", "farm_scale": "unknown",
              "local_prices": "supported" if fiyat else "unknown", "infrastructure": "unknown", "regulation": "unknown",
              "animal_welfare_or_crop_health": "unknown"}
    r = turkey_screen(baglam)
    r["not"] = "'supported' yalnız verinin bulunduğunu gösterir; uygunluk puanı değildir."
    return r


def _bas_basa(maliyet, verim, fiyat):
    """Tam maliyet, verim (kg/da) ve fiyat (TL/kg) aralıklarıyla brüt marj ve başabaş; aralıkların uçları kullanılır."""
    gelir = [verim * fiyat[0], verim * fiyat[1]]
    return {"gelir_tl_da": [round(x, 2) for x in gelir],
            "brut_marj_tl_da": [round(gelir[0] - maliyet[1], 2), round(gelir[1] - maliyet[0], 2)],
            "basabas_fiyat_tl_kg": [round(maliyet[0] / verim, 4), round(maliyet[1] / verim, 4)],
            "duyarlilik_verim_eksi10_brut_marj": [round(0.9 * gelir[0] - maliyet[1], 2), round(0.9 * gelir[1] - maliyet[0], 2)]}


def _brut_gelir(verim, ulusal):
    """kg/da verim × TÜİK ulusal TL/kg üretici fiyatının son 12 kayıt aralığı. Maliyet içermez; marj değildir."""
    if not ulusal or ulusal["birim"] != "TL/kg":
        return None
    return {"brut_gelir_tl_da": [round(verim * ulusal["son12_min"], 2), round(verim * ulusal["son12_max"], 2)],
            "fiyat": f"{ulusal['madde']} {ulusal['son12_min']}–{ulusal['son12_max']} TL/kg "
                     f"({ulusal['son12_kayit_donem'][0]}–{ulusal['son12_kayit_donem'][1]}, son 12 kayıt)",
            "fiyat_turu": "Türkiye geneli aylık üretici fiyatı (il fiyatı değil)"}


def adim_ekonomi(ctx):
    mo = ctx["sonuc"].get("motorlar") or {}
    ek, ur, pz = ((mo.get(m) or {}).get("bulgu", {}) for m in ("ekonomi", "uretim", "pazar"))
    ulusal = (mo.get("pazar") or {}).get("ulusal") or {}
    out = {}
    for il in ctx["soru"]["iller"]:
        for u in ctx["soru"]["urunler"]:
            e = ek.get(il, {}).get(u)
            neden = []
            if not e:
                neden.append("AgroEngine maliyet kataloğunda yok (yalnız bilgi hazinesi ürünü)" if u in HAZINE_URUN
                             else "maliyet hesabı yok")
            elif not e["tam"]:
                neden.append(e.get("baslik") or "maliyet tam değil")
            verimler = [v for v in (ur.get(il, {}).get(u, {}).get("verim") or []) if v[2] == "Kg/Dekar"]
            if len(verimler) != 1:
                neden.append("kg/da verim tek değer değil" if verimler else "kg/da verim yok")
            fiyatlar = [f for f in pz.get(il, {}).get(u, {}).get("fiyatlar", [])
                        if f["islem"] == "islem_var" and f["para"] == "TL" and f["birim"] == "TL/kg"]
            if not fiyatlar:
                neden.append("TL/kg birimi doğrulanmış işlem fiyatı yok")
            if neden:
                kayit = {"hesaplandi": False, "neden": neden, "kismi_maliyet_aralik": e and e.get("kismi_toplam_aralik")}
                fu = ulusal.get(u) or {}
                if len(verimler) == 1 and len(fu) == 1:
                    bg = _brut_gelir(_sayi(verimler[0][1]), next(iter(fu.values())))
                    if bg:
                        kayit["brut_gelir"] = bg
                elif fu and not verimler:
                    birimler = sorted({v[2] for v in (ur.get(il, {}).get(u, {}).get("verim") or [])})
                    if birimler:
                        spb = ur.get(il, {}).get(u, {}).get("spb") or []
                        agac = sorted({x["kaynak"].split(",")[1].strip() for x in spb
                                       if "ağaç varlığı" in _kucuk(x["alanlar"].get("Konu", ""))})
                        alan = sorted({x["kaynak"].split(",")[1].strip() for x in spb if x["deger_alani"] == "Alan"})
                        kayit["brut_gelir_yok"] = (
                            f"verim birimi {', '.join(birimler)}; kg/da'ya çevrilmedi — " +
                            (f"SPB'de il alanı ({', '.join(alan)}) ve ağaç sayısı ({', '.join(agac)}) var, ancak alan genç "
                             "(meyve vermeyen) ağaçları da kapsıyor; çevirme yöntemi editör kararı bekliyor"
                             if agac and alan else "dekardaki ağaç sayısı kaynağı yok"))
                out[f"{il}/{u}"] = kayit
                continue
            f = fiyatlar[-1]
            out[f"{il}/{u}"] = {"hesaplandi": True, **_bas_basa(e["toplam_aralik"], _sayi(verimler[0][1]),
                                                                  [f["en_az"], f["en_cok"]]),
                                "fiyat_kaynagi": f["url"], "fiyat_tarihi": f["tarih"]}
    ulusal_ozet = {u: v for u, v in ulusal.items() if u in HAYVANSAL}
    return {"sonuclar": out, "ulusal_fiyat": ulusal_ozet,
            "kural": "Tam maliyet, kg/da verim ve TL/kg işlem fiyatının üçü de yoksa brüt marj, başabaş ve duyarlılık "
                     "üretilmez (yeterli veri olmadan tam hesap yok). Brüt gelir yalnız kg/da verim ve TÜİK ulusal TL/kg "
                     "üretici fiyatıyla verilir; maliyet içermez, marj değildir."}


def adim_alternatif(ctx):
    alt = ctx["soru"].get("alternatifler") or []
    b = ((ctx["sonuc"].get("motorlar") or {}).get("bilim") or {}).get("bulgu", {}).get("kayitlar", [])
    out = []
    for a in alt:
        kel = [k.lower() for k in a.get("anahtar_kelimeler", [a["ad"]])]
        es = [x for x in b if any(k in (x.get("baslik") or "").lower() for k in kel)]
        out.append({"alternatif": a["ad"], "eslesen_kayit": len(es), "okunmus_bulgu": sum(1 for x in es if "okunmadı" not in
                                                                                         (x.get("bulgu") or "")),
                    "karsilastirma": "yapılmadı: okunmuş bulgu yok" if not any("okunmadı" not in (x.get("bulgu") or "")
                                                                               for x in es) else "kanıt incelemesi gerekli"})
    return {"alternatifler": out}


def _svg_cubuk(baslik, veriler, birim):
    """Basit yatay çubuk grafik (bağımlılıksız). veriler: [(etiket, değer)]."""
    veriler = [(e, v) for e, v in veriler if v is not None]
    if not veriler:
        return None
    en = max(v for _, v in veriler) or 1
    h = 40 + 26 * len(veriler)
    sat = [f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{h}" font-family="sans-serif" font-size="12">',
           f'<text x="10" y="20" font-weight="bold">{baslik}</text>']
    for i, (e, v) in enumerate(veriler):
        y = 34 + 26 * i
        w = 380 * v / en
        sat += [f'<text x="10" y="{y + 14}">{e}</text>',
                f'<rect x="170" y="{y}" width="{w:.1f}" height="18" fill="#4a7c59"/>',
                f'<text x="{176 + w:.1f}" y="{y + 14}">{v:g} {birim}</text>']
    return "\n".join(sat + ["</svg>"]) + "\n"


def _spb_rapor(baslik, ozet, sinir=40):
    """SPB kayıtları tablosu; ürün/il başına en çok `sinir` satır (tamamı kayit.json'da)."""
    if not ozet:
        return []
    L = ["", f"## {baslik}", "", "| İl/ürün | Kayıt | Yıl | Değer | Kaynak |", "|---|---|---|---|---|"]
    for k, xs in ozet.items():
        for x in xs[:sinir]:
            et = "; ".join(f"{a}: {b}" for a, b in x["alanlar"].items() if b not in (None, ""))
            L.append(f"| {k} | {et.replace('|', '/')} | {x['yil'] or '—'} | {x['deger']:g} ({x['deger_alani']}) | {x['kaynak']} |")
        if len(xs) > sinir:
            L.append(f"| {k} | … ve {len(xs) - sinir} kayıt daha (kayit.json) | | | |")
    return L


def adim_rapor(ctx):
    s, r = ctx["soru"], ctx["sonuc"]
    mo = r.get("motorlar") or {}
    L = [f"# {s['soru']}", "", f"Görev: `{ctx['gorev_id']}` · iç analiz, yayın yok · {ctx['baslangic']}", "",
         "## Adımlar", "", "| # | Adım | Durum | Süre | Not |", "|---|---|---|---|---|"]
    for i, a in enumerate(ADIMLAR, 1):
        g = ctx["gunluk"].get(a)
        if g:
            L.append(f"| {i} | {ADIM_ADI[a]} | {g['durum']} | {g['sure_ms']} ms | {g.get('hata', '') or ''} |")
    L.insert(L.index("| 12 | " + ADIM_ADI["belirsizlik"] + " | " + ctx["gunluk"]["belirsizlik"]["durum"] + " | " +
                     str(ctx["gunluk"]["belirsizlik"]["sure_ms"]) + " ms | " + (ctx["gunluk"]["belirsizlik"].get("hata") or "") +
                     " |") if "belirsizlik" in ctx["gunluk"] else len(L), "| 11 | Rapor ve grafik | bu belge | — |  |")
    L += ["", "## Motorlar", "", "| Motor | Durum | Süre | Eksik | Uyarı |", "|---|---|---|---|---|"]
    for m, x in mo.items():
        L.append(f"| {m} | {x['durum']} | {x['sure_ms']} ms | {len(x.get('eksik', []))} | "
                 f"{'; '.join(x.get('uyari', [])) or x.get('hata', '')} |")
    ik = (mo.get("iklim") or {}).get("bulgu", {})
    if ik:
        L += ["", "## İklim", "", "AgERA5 sütunları il ağırlık merkezindeki tek hücredir (model türevi). Tarım alanını "
              "temsil eden değer CHIRPS tarım alanı ağırlıklı yağış normalidir.", "",
              "| İl | Hücre | Dönem | Sıcaklık °C | Yağış mm (tek hücre) | Yağış normali mm (tarım alanı, 1991-2020) | "
              "Tmax≥35 gün | Don günü | Kurak yıl (SPEI-12 < -1) |", "|---|---|---|---|---|---|---|---|---|"]
        for il, b in ik.items():
            sp = b.get("spei12_aralik_son10") or {}
            L.append(f"| {il} | {b['hucre'][0]}, {b['hucre'][1]} | {b['donem']} | {b['ort_sicaklik_c']} | {b['yillik_yagis_mm']} | "
                     f"{b.get('chirps_tarim_yagis_normali_mm', '—')} | {b['tmax_35_ustu_gun']} | {b['don_gunu']} | "
                     f"{sp.get('kurak_yil_spei_lt_-1', '—')}/{sp.get('donem', '—')} |")
        L += [f"- **{il}**: {b['temsil_uyarisi']}." for il, b in ik.items() if b.get("temsil_uyarisi")]
        e5 = {il: b["era5land_tarim_agirlikli"] for il, b in ik.items() if b.get("era5land_tarim_agirlikli")}
        if e5:
            L += ["", "ERA5-Land, tarım alanı ağırlıklı (0,1°, yeniden analiz; gün UTC). Tek hücreden farkı temsil farkıdır.", "",
                  "| İl | Dönem | Sıcaklık °C | Yağış mm | Tmax≥35 gün | Don günü | Tarım kapsaması |", "|---|---|---|---|---|---|---|"]
            L += [f"| {il} | {b['donem']} | {b['ort_sicaklik_c']} | {b['yillik_yagis_mm']} | {b['tmax_35_ustu_gun']} | "
                  f"{b['don_gunu']} | {b['kapsama']} |" for il, b in e5.items()]
            L += [f"- **{il}**: {b['yagis_uyarisi']}." for il, b in e5.items() if b.get("yagis_uyarisi")]
    ur = (mo.get("uretim") or {}).get("bulgu", {})
    if ur:
        L += ["", "## Üretim (TÜİK MEDAS)", "", "| İl | Ürün | Yıl | Üretim (ton) | Verim |", "|---|---|---|---|---|"]
        for il, us in ur.items():
            for u, b in us.items():
                if "son_yil" not in b:
                    continue
                v = "; ".join(f"{n}: {d} {bi}" for n, d, bi in b["verim"][:4])
                L.append(f"| {il} | {u} | {b['son_yil']} | {b['uretim_ton']:,} | {v} |".replace(",", "."))
    L += _spb_rapor("Üretim, alan ve ağaç varlığı (TAGEM/TOB SPB; her kaydın en son yılı)",
                    {f"{il}/{u}": b["spb"] for il, us in ur.items() for u, b in us.items() if b.get("spb")})
    dn = (mo.get("don") or {}).get("bulgu", {})
    if dn:
        L += ["", "## Don riski (Karaoğlu 2014 × TAGEM-DSİ 2017 ekim günü)", ""]
        L += [f"- {il} / {u}: ekim {b['rehber_ekim_gunu']}, son don en geç {b['son_don_en_gec']} → {b['durum']}"
              for il, us in dn.items() for u, b in us.items()]
    su = (mo.get("su") or {}).get("bulgu", {})
    if su:
        L += ["", "## Su", "", "| İl | ET₀ tarım ağırlıklı (mm/yıl) | Dönem | Ürün ETc (rehber, mm) | DSİ sulama oranı |",
              "|---|---|---|---|---|"]
        L += [f"| {il} | {b.get('et0_yillik_ort_mm', '—')} | {b.get('et0_donem', '—')} | "
              f"{'; '.join(f'{a}: {v:g}' for c in (b.get('urun_etc_cesit_mm') or {}).values() for a, v in c.items()) or '—'} | "
              f"{b.get('dsi_sulama_orani', '—')} ({b.get('dsi_sulama_orani_yil', '—')}) |" for il, b in su.items()]
        tf = next((b["dsi_sulama_ucreti_turkiye_araligi"] for b in su.values() if b.get("dsi_sulama_ucreti_turkiye_araligi")), None)
        if tf:
            L.append(f"\nDSİ sulama ücreti {tf['yil']} (Türkiye geneli, ürün ayrımı yok, ikincil derleme): alan "
                     f"{tf['alan_tl_da'][0]}–{tf['alan_tl_da'][1]} TL/da, hacim {tf['hacim_tl_1000m3'][0]}–"
                     f"{tf['hacim_tl_1000m3'][1]} TL/1000 m³. Maliyete konmadı.")
    aq = ((mo.get("su") or {}).get("ulusal") or {}).get("aquastat") or {}
    if aq:
        L += ["", "## Su: Türkiye düzeyi (FAO AQUASTAT)", "", "| Gösterge | Son resmî (A) | Son kayıt | Not |", "|---|---|---|---|"]
        for g, x in sorted(aq.items()):
            rs, sn = x["resmi"], x["son"]
            rm = f"{rs['deger']:g} {rs['birim']} ({rs['yil']})" if rs else "—"
            L.append(f"| {g} | {rm} | "
                     f"{sn['deger']:g} {sn['birim']} ({sn['yil']}, {sn['sembol_anlami']}) | {x.get('uyari', '')} |")
    tp = (mo.get("toprak") or {}).get("bulgu", {})
    if tp:
        L += ["", "## Toprak (ISRIC SoilGrids 2.0, model tahmini; tarla analizi değil)", ""]
        L += [f"- {il}: " + "; ".join(f"{k} {v}" for k, v in b.items()) for il, b in tp.items()]
    th = (mo.get("thi") or {}).get("bulgu", {})
    if th:
        L += ["", f"## Sıcaklık-nem indeksi (THI, {th['yil']}, {th['yontem']})", "",
              f"{th['il_sayisi']} ilde yılın en yüksek aylık öğle THI'si: en düşük {th['tepe_min']}, medyan {th['tepe_medyan']}, "
              f"en yüksek {th['tepe_max']}. Eşik ve stres sınıfı verilmedi (türe ve ırka göre değişir).", "",
              "| İl | En yüksek aylık THI | Ay |", "|---|---|---|"]
        L += [f"| {x['il']} | {x['thi']} | {x['ay']} |" for x in th["en_yuksek_5"]]
        ng = th.get("nasa_gunluk")
        if ng and ng["nokta"]:
            L += ["", f"**NASA POWER günlük ({ng['yil']}).** {ng['yontem']}. Rakımı ≤ {ng['rakim_siniri_m']} m olan "
                      f"{ng['nokta']} ayrı hücre ({ng['elenen_yuksek_hucre']} yüksek hücreli nokta elendi): en düşük {ng['tepe_min']}, "
                      f"medyan {ng['tepe_medyan']}, en yüksek {ng['tepe_max']}.", "",
                  "| Nokta | İl | Hücre rakımı m | En yüksek günlük THI | Ay |", "|---|---|---|---|---|"]
            L += [f"| {x['nokta']} | {x['il']} | {x['hucre_rakim_m']} | {x['thi']} | {x['ay']} |" for x in ng["en_yuksek_5"]]
    hv = (mo.get("hayvancilik") or {}).get("bulgu", {})
    if hv:
        yil = int(ctx["baslangic"][:4])
        L += ["", "## Hayvancılık (Türkiye düzeyi; her göstergenin en son kaydı)", "",
              f"*Tarihsel*: dönemi {yil - 1} yılından eski. Tarihsel fiyat ve maliyetler güncel değer olarak kullanılmaz.", "",
              "| Tür | Gösterge | Dönem | Güncellik | Değer | Birim | Kanıt |", "|---|---|---|---|---|---|---|"]
        for t, gs in hv.items():
            for g, b in sorted(gs.items()):
                yy = [int(x) for x in re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", str(b["donem"]))]
                guncel = "belirsiz" if not yy else ("güncel" if max(yy) >= yil - 1 else "tarihsel")
                L.append(f"| {t} | {g} | {b['donem']} | {guncel} | {b['deger']} | {b['birim']} | {b['kanit']} |")
    ym = (mo.get("yem") or {}).get("bulgu", {})
    if ym.get("senaryolar"):
        L += ["", "## Yem: besin başına maliyet", "", "| Senaryo | TL/kg KM | TL/MJ ME | TL/kg HP | Boş bırakılma nedeni |",
              "|---|---|---|---|---|"]
        L += [f"| {x['senaryo']} | {x['tl_kg_km'] or '—'} | {x['tl_mj_me'] or '—'} | {x['tl_kg_hp'] or '—'} | {x['neden_bos'] or ''} |"
              for x in ym["senaryolar"]]
    L += _spb_rapor("Hayvancılık (TAGEM/TOB SPB; her kaydın en son yılı, tarihsel değerler güncel değildir)",
                    (mo.get("hayvancilik") or {}).get("spb") or {})
    L += _spb_rapor("Maliyet, fiyat ve destek (TAGEM/TOB SPB; belgedeki yıl ve birimle, AgroEngine hesabına konmadı)",
                    (mo.get("ekonomi") or {}).get("spb") or {})
    pu = (mo.get("pazar") or {}).get("ulusal") or {}
    if pu:
        L += ["", "## Ulusal üretici fiyatı (TÜİK, Türkiye geneli aylık; il ya da borsa fiyatı değil)", "",
              "| Ürün | Madde | Son dönem | Son değer | Son 12 kayıt aralığı | Bir yıl önce aynı ay | Birim |",
              "|---|---|---|---|---|---|---|"]
        for u, ks in pu.items():
            for k, b in ks.items():
                L.append(f"| {u} | {b['madde']} | {b['son_donem']} | {b['son_deger']} | {b['son12_min']}–{b['son12_max']} "
                         f"({b['son12_kayit_donem'][0]}–{b['son12_kayit_donem'][1]}) | {b['bir_yil_once'] or '—'} | {b['birim']} |")
        L += ["", "Sezonluk üründe kayıt olmayan ay boştur (sıfır değil); son 12 kayıt 12 takvim ayından uzun bir döneme yayılabilir."]
    pz = (mo.get("pazar") or {}).get("bulgu", {})
    if pz:
        L += ["", "## Pazar (borsa bültenleri)", ""]
        for il, us in pz.items():
            for u, b in us.items():
                f = [x for x in b.get("fiyatlar", []) if x["islem"] == "islem_var"]
                L.append(f"- {il} / {u}: işlem görmüş fiyat {len(f)}; hal bülteninde {'var' if b.get('hal_bulteninde') else 'yok'}"
                         + ("; " + "; ".join(f"{x['urun']} {x['en_az']}–{x['en_cok']} {x['para']} (birim: {x['birim']}, {x['tarih']})"
                                             for x in f[:3]) if f else ""))
    eks = (r.get("eksikler") or {}).get("eksikler") or []
    if eks:
        L += ["", f"## Eksik bilgiler ({len(eks)})", ""]
        L += [f"- {e['konu']}{' / ' + e['urun'] if e['urun'] else ''}{' / ' + e['il'] if e['il'] else ''}: {e['neden']}" for e in eks]
    ek = r.get("ekonomi") or {}
    if ek.get("ulusal_fiyat") and not ek.get("sonuclar"):
        L += ["", "## Ekonomi", "", ek["kural"], ""]
        for u, ks in ek["ulusal_fiyat"].items():
            for k, b in ks.items():
                L.append(f"- **{u}** ({b['madde']}): {b['son_donem']} {b['son_deger']} {b['birim']}; bir yıl önce aynı ay "
                         f"{b['bir_yil_once'] or '—'}. Maliyet kalemi kataloğu olmadığı için marj ve süt/yem paritesi "
                         "hesaplanmadı (yem fiyatı kuru madde başına; aynı tabana çevrilmedi).")
    if ek.get("sonuclar"):
        L += ["", "## Ekonomi", "", ek["kural"], ""]
        for k, v in ek["sonuclar"].items():
            L.append(f"- **{k}**: " + ("brüt marj " + str(v["brut_marj_tl_da"]) + " TL/da; başabaş " +
                                       str(v["basabas_fiyat_tl_kg"]) + " TL/kg" if v["hesaplandi"] else
                                       "marj hesaplanmadı — " + "; ".join(v["neden"])))
            if v.get("brut_gelir"):
                bg = v["brut_gelir"]
                L.append(f"  - Brüt gelir (maliyet düşülmemiş, marj değil): {bg['brut_gelir_tl_da'][0]}–{bg['brut_gelir_tl_da'][1]} "
                         f"TL/da; fiyat {bg['fiyat']}; {bg['fiyat_turu']}.")
            if v.get("brut_gelir_yok"):
                L.append(f"  - Brüt gelir hesaplanmadı: {v['brut_gelir_yok']}.")
    ds = [(il, u, b["destek"]) for il, us in ((mo.get("ekonomi") or {}).get("bulgu") or {}).items()
          for u, b in us.items() if b.get("destek")]
    if ds:
        L += ["", "## Destek (ayrı gelir kalemi; maliyetten düşülmez)", "",
              "Temel destek koşulsuzdur; koşullu destekler (planlı üretim, sertifikalı tohum, yeraltı suyu kısıtı) kesin gelir "
              "sayılmaz ve toplanmaz.", "", "| İl | Ürün | Yıl | Temel TL/da | Koşullu TL/da |", "|---|---|---|---|---|"]
        for il, u, d in ds:
            if not d.get("uygulanir"):
                L.append(f"| {il} | {u} | — | — | {d.get('not') or 'uygulanmaz'} |")
                continue
            for y, x in d["yillar"].items():
                L.append(f"| {il} | {u} ({d['urun']}) | {y} | {x['temel_tl_da'] if x['temel_tl_da'] is not None else '—'} | "
                         f"{', '.join(f'{k}: {v:g}' for k, v in x['kosullu'].items()) or '—'} |")
    bl = r.get("bilim") or {}
    if "kayit" in bl:
        L += ["", "## Bilimsel kanıt", "", f"Eşleşen kayıt {bl['kayit']}; düzey {bl['duzey']}; bulgu metni okunmamış "
                                          f"{bl['bulgu_metni_okunmamis']}. Sonuç: {bl['sonuc']}. Bağımsızlık: {bl['bagimsizlik']}."]
        d = bl.get("ders") or {}
        if d:
            L += ["", f"Ortak ders kaydı: konu dışı diye ayrılan kayıt {d['dislanan']}; TOB/TAGEM alıntı sınıfları "
                      f"{d['alinti_siniflari'] or 'yok'}; kanıt sayılan alıntı {d['kanit_sayilan_alinti']}. {d['not']}"]
    tr = r.get("turkiye") or {}
    if tr:
        L += ["", "## Türkiye uyarlaması", "", f"Eksik etkenler: {', '.join(tr.get('missing', [])) or 'yok'}. {tr.get('not', '')}"]
    be = r.get("belirsizlik") or {}
    if be:
        L += ["", "## Belirsizlikler ve saha kanıtı ihtiyacı", ""] + [f"- {u}" for u in be.get("uyarilar", [])]
        L += [f"- **Saha:** {x}" for x in be.get("saha_ihtiyaci", [])]
    al = (r.get("alternatif") or {}).get("alternatifler") or []
    if al:
        L += ["", "## Alternatifler", ""] + [f"- {a['alternatif']}: {a['eslesen_kayit']} kayıt; {a['karsilastirma']}" for a in al]
    ks = r.get("kaynaklar") or {}
    if ks.get("kaynaklar"):
        L += ["", "## Kaynaklar", ""]
        for k in ks["kaynaklar"]:
            yer = k.get("url") or k.get("dosya") or ""
            L.append(f"- {k['ad']} ({k['tur']}{', ' + k['donem'] if k.get('donem') else ''}) — {yer}"
                     f"{' · sha256 ' + k['sha256'][:12] if k.get('sha256') else ''} · {k['durum']}")
    grafikler = {}
    if ik:
        svg = _svg_cubuk("Yıllık yağış normali, tarım alanı ağırlıklı (CHIRPS 1991-2020)",
                         [(il, b.get("chirps_tarim_yagis_normali_mm")) for il, b in ik.items()], "mm")
        if svg:
            grafikler["yagis.svg"] = svg
            L += ["", "![Yıllık yağış normali](yagis.svg)"]
    L += ["", "*AgroEngine iç analizi. Model türevi değerler ölçüm değildir; maliyetler türetilmiştir; yayın yapılmaz.*"]
    return {"markdown": "\n".join(L) + "\n", "grafikler": grafikler}


def adim_belirsizlik(ctx):
    r = ctx["sonuc"]
    mo = r.get("motorlar") or {}
    uyari = sorted({u for x in mo.values() for u in x.get("uyari", [])})
    saha = []
    for k, v in ((r.get("ekonomi") or {}).get("sonuclar") or {}).items():
        if not v["hesaplandi"]:
            saha.append(f"{k}: kaynaklı girdi kullanım miktarı ve yerel işlem fiyatı (üretici anketi / saha kaydı)")
    if (r.get("bilim") or {}).get("bulgu_metni_okunmamis"):
        saha.append("Bilimsel kayıtların tam metin incelemesi ve uzman etiketi")
    if "farm_scale" in (r.get("turkiye") or {}).get("missing", []):
        saha.append("İşletme ölçeği ve altyapı bilgisi (saha görüşmesi)")
    basarisiz = [m for m, x in mo.items() if x.get("durum") != "tamam"]
    return {"uyarilar": uyari, "saha_ihtiyaci": saha, "calismayan_motorlar": basarisiz,
            "eksik_sayisi": len((r.get("eksikler") or {}).get("eksikler", []))}


def adim_hafiza(ctx):
    mo = ctx["sonuc"].get("motorlar") or {}
    aday = []
    for il, us in ((mo.get("uretim") or {}).get("bulgu") or {}).items():
        for u, b in us.items():
            if "son_yil" in b:  # MEDAS kaydı (yalnız SPB kaydı olan ürün/il de olabilir)
                aday.append({"tur": "resmi_istatistik", "il": il, "urun": u, "yil": b["son_yil"],
                             "uretim_ton": b["uretim_ton"], "kaynak": "TÜİK MEDAS", "uyari": "son yıl geçici olabilir"})
            aday += [{"tur": "resmi_yayin", "il": il, "urun": u, "yil": x["yil"], "alanlar": x["alanlar"],
                      x["deger_alani"]: x["deger"], "kaynak": x["kaynak"], "dogrulama": x["dogrulama"]}
                     for x in b.get("spb") or []]
    return {"adaylar": aday, "yazildi": False,
            "neden": "Tek yazar kuralı: hazineye yalnız toplayıcı iş akışı yazar. Adaylar editör/toplayıcı için çıktı dosyasındadır; "
                     "yapay zekâ açıklaması ve türetilmiş maliyet aday değildir."}


ADIM = {"cerceve": adim_cerceve, "eslestir": adim_eslestir, "hazine": adim_hazine, "eksikler": adim_eksikler,
        "motorlar": adim_motorlar, "kaynaklar": adim_kaynaklar, "bilim": adim_bilim, "turkiye": adim_turkiye,
        "ekonomi": adim_ekonomi, "alternatif": adim_alternatif, "rapor": adim_rapor, "belirsizlik": adim_belirsizlik,
        "hafiza": adim_hafiza}
# Motorlar eksiklerden önce çalışır (eksikler motor çıktısından çıkar); günlük ve rapor V2 numarasıyla sıralanır.
CALISMA_SIRASI = ["cerceve", "eslestir", "hazine", "motorlar", "eksikler", "kaynaklar", "bilim", "turkiye", "ekonomi",
                  "alternatif", "belirsizlik", "hafiza", "rapor"]
ON_KOSUL = {"cerceve": [], "eslestir": ["cerceve"], "hazine": ["eslestir"], "motorlar": ["eslestir"], "eksikler": ["motorlar"],
            "kaynaklar": ["motorlar"], "bilim": ["motorlar"], "turkiye": ["motorlar"], "ekonomi": ["motorlar"],
            "alternatif": ["cerceve"], "belirsizlik": [], "hafiza": ["motorlar"], "rapor": []}


def gorev_kimligi(soru, simdi):
    h = hashlib.sha256(json.dumps(soru, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:8]
    return f"{soru.get('id', 'soru')}-{simdi.strftime('%Y%m%dT%H%M%SZ')}-{h}"


def arastir(soru, data=DATA, hazine=(), motor=None, simdi=None, kuyruk=None, kanit_arsivi=()):
    """13 adımı çalıştırır. Bir adım düşerse ona bağlı adımlar 'atlandi' olur, diğerleri sürer. Dönüş: kayıt sözlüğü.
    `kuyruk` (arastirma_kuyrugu SQLite) verilirse kalıcı öğrenme: önce önceki koşuların deneyimi okunur
    (`deneyim`: eksik başına kaçınılacak kaynaklar), sonra bu koşu deneyime yazılır (`deneyim_kaydi`)."""
    simdi = simdi or datetime.now(timezone.utc)
    ctx = {"soru": soru, "data": Path(data), "hazine": [Path(h) for h in hazine], "motor": motor or MOTOR,
           "sonuc": {}, "gunluk": {}, "gorev_id": gorev_kimligi(soru, simdi),
           "baslangic": simdi.strftime("%Y-%m-%dT%H:%M:%SZ")}
    t_bas = time.monotonic()
    global KANIT_ARSIVI
    eski_kanit = KANIT_ARSIVI
    KANIT_ARSIVI = tuple(str(a) for a in (list(hazine) + list(kanit_arsivi or ())) if Path(a).exists())
    try:
        _adimlari_calistir(ctx)
    finally:
        KANIT_ARSIVI = eski_kanit
    return _kayit(ctx, t_bas, simdi, kuyruk)


def _adimlari_calistir(ctx):
    for a in CALISMA_SIRASI:
        t0 = time.monotonic()
        # kısmi motor sonucu bağımlı adımları durdurmaz; yalnız başarısız/atlanan ön koşul durdurur
        eksik_on = [o for o in ON_KOSUL[a] if ctx["gunluk"].get(o, {}).get("durum") not in ("tamam", "kismi")]
        if eksik_on:
            ctx["gunluk"][a] = {"durum": "atlandi", "sure_ms": 0, "hata": f"ön koşul tamamlanmadı: {', '.join(eksik_on)}"}
            continue
        try:
            ctx["sonuc"][a] = ADIM[a](ctx)
            g = {"durum": "tamam"}
            if a == "motorlar":
                bas = [m for m, x in ctx["sonuc"][a].items() if x["durum"] != "tamam"]
                if bas:
                    g = {"durum": "kismi", "hata": "çalışmayan motor: " + ", ".join(bas)}
        except Exception as e:  # adım yalıtımı
            g = {"durum": "basarisiz", "hata": f"{type(e).__name__}: {e}",
                 "iz": traceback.format_exc(limit=3)[-600:]}
        g["sure_ms"] = round((time.monotonic() - t0) * 1000)
        ctx["gunluk"][a] = g


def _kayit(ctx, t_bas, simdi, kuyruk):
    mo = ctx["sonuc"].get("motorlar") or {}
    adimlar = []
    for i, a in enumerate(ADIMLAR, 1):
        g = ctx["gunluk"].get(a, {"durum": "atlandi", "sure_ms": 0})
        motorlar = list(mo) if a == "motorlar" else ([a] if a in MOTOR and a in mo else [])
        kaynak = [k.get("url") or k.get("dosya") for k in (ctx["sonuc"].get("kaynaklar") or {}).get("kaynaklar", [])
                  if a in ("kaynaklar", "rapor")]
        adimlar.append({"no": i, "adim": a, "ad": ADIM_ADI[a], **g, "motorlar": motorlar, "kaynaklar": kaynak})
    kayit = {"gorev_id": ctx["gorev_id"], "baslangic": ctx["baslangic"], "soru": ctx["soru"],
            "sure_ms": round((time.monotonic() - t_bas) * 1000), "adimlar": adimlar,
            "motor_gunlugu": {m: {"durum": x["durum"], "sure_ms": x["sure_ms"], "hata": x.get("hata"),
                                  "kaynak_sayisi": len(x.get("kaynaklar", [])), "eksik_sayisi": len(x.get("eksik", []))}
                              for m, x in mo.items()},
            "sonuc": {k: v for k, v in ctx["sonuc"].items() if k != "rapor"},
            "rapor": ctx["sonuc"].get("rapor"), "yayin": False, "site_gorunur": False, "ic_analiz": True}
    try:
        kayit["dersler"] = ders_ozeti()
    except Exception as e:  # noqa: BLE001 — ders kaydı okunamazsa koşu düşmez
        kayit["dersler"] = {"hata": f"{type(e).__name__}: {e}"[:200]}
    if kuyruk:
        ogren(kayit, kuyruk, simdi)
    return kayit


def ogren(kayit, kuyruk, simdi=None):
    """Kalıcı öğrenme hafızası: önceki deneyimi okur (yazmadan önce), sonra bu koşuyu deneyime yazar. Hata koşuyu
    düşürmez; `deneyim_hatasi` alanına yazılır."""
    from app import arastirma_kuyrugu as kq
    eks = ((kayit.get("sonuc") or {}).get("eksikler") or {}).get("eksikler") or []
    try:
        kayit["deneyim"] = kq.eksik_deneyimi(kuyruk, eks)
        kayit["deneyim_kaydi"] = kq.kosu_kaydet(kuyruk, kayit, simdi)
    except Exception as e:  # noqa: BLE001
        kayit["deneyim_hatasi"] = f"{type(e).__name__}: {e}"[:300]
    return kayit


def yaz(kayit, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rapor = kayit.pop("rapor", None) or {}
    (out / "kayit.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    if rapor.get("markdown"):
        (out / "rapor.md").write_text(rapor["markdown"], encoding="utf-8")
    for ad, svg in (rapor.get("grafikler") or {}).items():
        (out / ad).write_text(svg, encoding="utf-8")
    haf = (kayit["sonuc"].get("hafiza") or {})
    (out / "hafiza_adaylari.json").write_text(json.dumps(haf, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    kayit["rapor"] = rapor
    return out


def grafa_isle(db, run, kayit, actor="arastirma_yurutucu"):
    """Sonucu mevcut editoryal çizelgeye (master_orchestrator) işler; ön koşulu tamam olmayan adım işlenmez."""
    from app import master_orchestrator as master
    master.start(db, run, kayit["soru"]["soru"])
    g = {a["adim"]: a for a in kayit["adimlar"]}
    sonuc = kayit["sonuc"]
    bilim = sonuc.get("bilim") or {}
    # (çizelge adımı, yürütücü adımı, ek koşul): koşul tutmazsa adım "blocked" işlenir, "done" değil
    eslesme = [("coverage", "cerceve", True),
               ("source_discovery", "hazine", not (sonuc.get("hazine") or {}).get("taranmadi")),
               ("research", "motorlar", g["motorlar"]["durum"] == "tamam"),
               ("evidence", "bilim", bool(bilim.get("kayit")) and bilim.get("bulgu_metni_okunmamis", 0) < bilim.get("kayit", 0))]
    islenen, islenmeyen = [], []
    for adim, kaynak, kosul in eslesme:
        durum = g[kaynak]["durum"]
        if adim not in master.report(db, run)["ready"]:
            islenmeyen.append(adim)
            continue
        hedef = "done" if durum == "tamam" and kosul else "blocked"
        kanit = json.dumps({"gorev_id": kayit["gorev_id"], "adim": kaynak, "durum": durum, "kosul": kosul}, ensure_ascii=False)
        master.record(db, run, adim, hedef, kanit, actor)
        islenen.append((adim, hedef))
    return {"islenen": islenen, "islenmeyen": islenmeyen}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("soru")
    ap.add_argument("--out", required=True)
    ap.add_argument("--hazine", nargs="*", default=[])
    ap.add_argument("--kuyruk", help="kalıcı deneyim belleği (arastirma_kuyrugu SQLite); verilirse okunur ve yazılır")
    a = ap.parse_args(argv)
    soru = json.loads(Path(a.soru).read_text(encoding="utf-8"))
    kayit = arastir(soru, hazine=a.hazine, kuyruk=a.kuyruk)
    yaz(kayit, a.out)
    ozet = {x["adim"]: x["durum"] for x in kayit["adimlar"]}
    print("ARASTIRMA", json.dumps({"gorev_id": kayit["gorev_id"], "sure_ms": kayit["sure_ms"], "adimlar": ozet},
                                  ensure_ascii=False))
    return 0 if all(v in ("tamam", "kismi") for v in ozet.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
