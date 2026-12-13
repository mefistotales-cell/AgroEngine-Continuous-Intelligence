"""SPB tablo hücresi ve standart aktarım kayıtları (PR #365 eksik tamamlama) için bütünlük testleri.

Girdiler depodaki sıkıştırılmış çıktılardır; PDF'ler depoda olmadığından okuma yeniden yapılmaz,
yalnız okunmuş kayıtların iç tutarlılığı ve sayfa görüntüsüyle doğrulanmış değerler denetlenir.
"""
import csv
import collections
import gzip
import json
import pathlib

import pytest

U = pathlib.Path(__file__).resolve().parents[1] / "datasets" / "bilgi_hazinesi" / "uretici"
BELGELER = {"sut", "kanatli", "makine", "antep", "incir", "suurun2", "turuncgil"}
KABUL_DOGRULAMA = {"satır_doğrulandı", "küme_doğrulandı", "pdftotext_yapı_doğrulandı", "görsel_doğrulandı",
                   "iki_okuma_uyumlu", "pdftotext_belirteci_uyumlu"}


def _oku(ad):
    with gzip.open(U / ad, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def hucre():
    return _oku("spb_hucre.csv.gz")


@pytest.fixture(scope="module")
def std():
    return _oku("spb_std.csv.gz")


def _anahtar(r):
    return (r["belge"], r["tablo"], r["pdf_sayfa"], r["satir"], r["sutun"])


# --- mükerrerlik ---
def test_hucre_anahtari_tekil(hucre):
    say = collections.Counter(_anahtar(r) for r in hucre)
    assert [k for k, v in say.items() if v > 1] == []


def test_standart_kayit_hucreye_bire_bir_bagli(hucre, std):
    hk = {_anahtar(r): r for r in hucre}
    sk = collections.Counter((r["belge"], r["tablo"], r["pdf_sayfa"], r["hucre_satir"], r["hucre_sutun"]) for r in std)
    assert [k for k, v in sk.items() if v > 1] == [], "bir hücre iki standart kayda dönüşmemeli"
    assert all(k in hk for k in sk), "her standart kayıt bir ham hücreye bağlı olmalı"
    # ham hücre katmanı standart sayfayı doğru gösteriyor
    for r in std:
        h = hk[(r["belge"], r["tablo"], r["pdf_sayfa"], r["hucre_satir"], r["hucre_sutun"])]
        assert h["standart_sayfa"] == r["sayfa"]
    assert sum(1 for r in hucre if r["standart_sayfa"]) == len(std)


def test_icerik_mukerreri_yalniz_bilinen(std):
    """Aynı sayfa+il+alanlar iki kez yazılmamalı (ör. Su Ürünleri Ek T22/T23'te iki tabloda tekrarlanan ülke satırları)."""
    g = collections.defaultdict(list)
    for r in std:
        g[(r["sayfa"], r["il"], r["alanlar_json"])].append((r["belge"], r["tablo"]))
    cift = sorted(tuple(sorted(v)) for v in g.values() if len(v) > 1)
    assert cift == []


def test_anahtar_mukerreri_yok(std):
    """Değer alanları dışındaki tüm alanlar (sayfa, il, yıl, ürün, birim, program…) aynı olan iki standart kayıt olmamalı:
    aynı anahtara iki farklı değer düşmesi sütun/satır eşleme hatasıdır (ör. 'Pay (%)' sütununun miktar olarak yazılması)."""
    g = collections.defaultdict(list)
    for r in std:
        a = json.loads(r["alanlar_json"])
        anahtar = tuple(sorted((k, str(v)) for k, v in a.items() if k not in DEGER_ALANI.get(r["sayfa"], ())))
        g[(r["sayfa"], r["il"], anahtar)].append((r["belge"], r["tablo"], r["pdf_sayfa"], r["hucre_satir"], r["hucre_sutun"]))
    assert [v for v in g.values() if len(v) > 1] == []


def test_regresyon_pay_sutunu_aktarilmadi(std):
    for r in std:
        if r["belge"] == "sut" and r["tablo"] in ("Docling tablo 70", "Docling tablo 71"):
            assert "Pay" not in r["not_"].split("sütun: '")[1].split("'")[0], r["not_"][:200]


def test_regresyon_sut_ek14_il_satirlari(hucre):
    """Ek Tablo 14: Docling Çanakkale ile Tokat satırlarını birleştirmiş, Tokat/Çorum/Adıyaman/Van'ı düşürmüştü."""
    rs = [r for r in hucre if r["belge"] == "sut" and r["tablo"] == "Docling tablo 85"]
    iller = {r["satir_etiketi"] for r in rs}
    assert {"Çanakkale", "Tokat", "Çorum", "Adıyaman", "Van"} <= iller and "Çanakkale Tokat" not in iller
    (tk,) = [r for r in rs if r["satir_etiketi"] == "Tokat" and r["sutun_basligi"] == "Toplam Sığır Sütü"]
    assert tk["belgedeki_yazim"] == "311.142"


def test_regresyon_kanatli_t12_gtip(std):
    rs = [json.loads(r["alanlar_json"]) for r in std if r["belge"] == "kanatli" and r["tablo"] == "Tablo 12"]
    assert rs and {a["HS_kodu"] for a in rs} == {"0207", "0407", "0408"}


def test_regresyon_turuncgil_ek220_ikinci_limon_aktarilmadi(std):
    for r in std:
        if r["belge"] == "turuncgil" and r["tablo"] == "EK 2.20":
            assert "2. grup" not in r["alanlar_json"]


def test_regresyon_incir_maliyet_tek_toplam(std):
    rs = [json.loads(r["alanlar_json"]) for r in std if r["belge"] == "incir" and r["tablo"] == "Tablo 2.11" and r["sayfa"] == "Bitkisel maliyet"]
    assert sorted(a.get("Toplam_maliyet") or a.get("Verim") for a in rs) == [81.03, 159.0, 12883.73]


# --- değer ve sütun eşleşmesi ---
DEGER_ALANI = {"Üretim verim": ("Üretim", "Alan", "Verim"), "Ticaret": ("Miktar", "Değer"), "Destek politika": ("Tutar",), "Ürün fiyat": ("Fiyat",),
               "Girdi fiyat": ("Fiyat",), "Makine varlığı": ("Adet",), "SPB sektör göstergesi (ek)": ("Değer",), "Hayvan varlığı (ek)": ("Sayı",),
               "Hayvan performans": ("Süt_miktarı",), "Hayvancılık maliyet": ("Toplam_maliyet",), "Bitkisel maliyet": ("Verim", "Toplam_maliyet")}


def test_standart_deger_hucre_sayisiyla_ayni(hucre, std):
    hk = {_anahtar(r): r for r in hucre}
    for r in std:
        a = json.loads(r["alanlar_json"])
        alan = [k for k in DEGER_ALANI[r["sayfa"]] if k in a]
        assert len(alan) == 1, (r["belge"], r["tablo"], a)
        h = hk[(r["belge"], r["tablo"], r["pdf_sayfa"], r["hucre_satir"], r["hucre_sutun"])]
        assert float(h["sayi"]) == a[alan[0]]


def test_ticaret_akis_ve_birim(std):
    for r in std:
        if r["sayfa"] != "Ticaret":
            continue
        a = json.loads(r["alanlar_json"])
        assert a.get("Akış") in ("İhracat", "İthalat", "İhracat (yeniden)", "Transit"), a
        if "Miktar" in a:
            assert a.get("Birim"), a
        if "Değer" in a:
            assert a.get("Para_birimi"), a


def test_birim_bos_degil(std):
    """Birimi belgede yazmayan tablolar notla belirtilmeli; değer alanı birimsiz kalmamalı."""
    eksik = collections.Counter()
    for r in std:
        a = json.loads(r["alanlar_json"])
        b = a.get("Birim") or a.get("Üretim_birimi") or a.get("Para_birimi") or a.get("Alan_birimi") or a.get("Verim_birimi")
        if r["sayfa"] in ("Makine varlığı",):
            continue  # adet sütunu
        if not b and "birim" not in r["not_"].lower():
            eksik[(r["belge"], r["tablo"])] += 1
    assert not eksik, eksik


# --- dönem ---
def test_yil_araligi(std):
    for r in std:
        y = json.loads(r["alanlar_json"]).get("Yıl")
        assert y is None or 1960 <= y <= 2026, (r["belge"], r["tablo"], y)
        if y is None:
            assert "yıl" in r["not_"].lower() or "dönem" in r["not_"].lower(), (r["belge"], r["tablo"])


def test_projeksiyon_aktarilmadi(hucre):
    assert not [r for r in hucre if r["projeksiyon"] == "True" and r["standart_sayfa"]]


# --- doğrulama ---
def test_dogrulanmayan_hucre_aktarilmadi(hucre, std):
    hk = {_anahtar(r): r for r in hucre}
    for r in std:
        h = hk[(r["belge"], r["tablo"], r["pdf_sayfa"], r["hucre_satir"], r["hucre_sutun"])]
        assert h["dogrulama"] in KABUL_DOGRULAMA, h["dogrulama"]
        if h["dogrulama"] == "küme_doğrulandı":  # satır hizası ayrıca (görüntü/düzen) kontrol edilmeden aktarılmaz
            assert "satır hizası ayrıca kontrol edildi" in r["dogrulama"] and "Görsel inceleme:" in r["not_"], (r["belge"], r["tablo"])


@pytest.mark.parametrize("ad", ["spb_makine_ek1_pdfplumber.json", "spb_suurun_ek_pdfplumber.json"])
def test_ucuncu_okuma_dosyalari_dogrulanmamis_hucre_icermez(ad):
    d = json.loads((U / ad).read_text(encoding="utf-8"))["tablolar"]
    for tab, satirlar in d.items():
        for s in satirlar:
            assert s[3] in KABUL_DOGRULAMA, (tab, s)


# --- kaynak ---
def test_her_hucrede_belge_referansi_ve_birincil_kaynak(hucre):
    assert {r["belge"] for r in hucre} <= BELGELER
    for r in hucre:
        assert r["tablo"] and int(r["pdf_sayfa"]) > 0
        assert r["birincil_kaynak_belgeye_gore"]
        if not r["belge_ici_kaynak"]:
            assert r["birincil_kaynak_belgeye_gore"].startswith("Belirtilmemiş")


def test_tablo_alti_kurum_satiri_kaynak_olarak_alindi(hucre):
    """Su Ürünleri SPB'de kaynak 'Kaynak:' önekiyle değil tablo altında '(TÜİK, 2024)' biçiminde yazılı."""
    t40 = [r for r in hucre if r["belge"] == "suurun2" and r["tablo"] == "Docling tablo 84"]
    assert t40 and all(r["birincil_kaynak_belgeye_gore"] == "TÜİK&BSGM" for r in t40)


# --- regresyon: sayfa görüntüsüyle doğrulanmış değerler ---
def _bul(hucre, belge, tablo, satir, sutun):
    return [r for r in hucre if r["belge"] == belge and r["tablo"] == tablo and r["satir_etiketi"] == satir and r["sutun_basligi"] == sutun]


def test_regresyon_antep_t7_cin_2015(hucre):
    (r,) = _bul(hucre, "antep", "Tablo 7", "Çin", "2015")
    assert r["belgedeki_yazim"] == "82"  # Docling 124 okumuştu


def test_regresyon_suurun_ek21_izmir_belge_yazimi_korunur(hucre):
    (r,) = _bul(hucre, "suurun2", "Docling tablo 85", "İzmir", "Toplam")
    assert r["belgedeki_yazim"] == "109.996"  # belgede yazım hatası (59 + 106.937 = 106.996); değiştirilmez
    sag = _bul(hucre, "suurun2", "Docling tablo 85", "Zonguldak", "İçsu")
    assert [x["belgedeki_yazim"] for x in sag] == ["0"]  # sağ yarı il adları Docling'de kaybolmuştu


def test_regresyon_suurun_ek11_alt_satirlar(hucre):
    (r,) = _bul(hucre, "suurun2", "Docling tablo 74", "Zargana", "2014")
    assert r["belgedeki_yazim"] == "334"  # Docling satır kaydırmıştı (219)


def test_regresyon_birim_celiskisi_aktarilmadi(hucre):
    ek22 = [r for r in hucre if r["belge"] == "suurun2" and r["tablo"] == "Docling tablo 86" and "Miktar" in r["sutun_basligi"]]
    assert ek22 and not [r for r in ek22 if r["standart_sayfa"]]
    yum = [r for r in hucre if r["belge"] == "kanatli" and r["tablo"] == "Tablo 11" and "Yumurta" in r["sutun_basligi"]]
    assert yum and not [r for r in yum if r["standart_sayfa"]]


def test_regresyon_makine_bolunmus_yedi_haneli(hucre):
    r = [x for x in hucre if x["belge"] == "makine" and x["tablo"] == "Docling tablo 33" and x["satir_etiketi"].startswith("Kulaklı Traktör Pulluğu")]
    assert r and all(float(x["sayi"]) >= 1_000_000 for x in r if x["yil"] and int(x["yil"]) >= 2009)


# --- sütun eşleşmesi (pdfplumber çizgili ızgara ile üçüncü okuma) ---
def test_sutun_denetimi_uyumsuz_hucre_aktarilmadi(hucre):
    uy = [r for r in hucre if r["sutun_denetimi"] == "uyumsuz"]
    assert not [r for r in uy if r["standart_sayfa"]]
    assert all(r["dogrulama"] == "doğrulanamadı" for r in uy)


def test_sutun_denetimi_kapsami(hucre):
    """Turunçgil hücrelerinin büyük çoğunluğu pdfplumber ızgarasıyla aynı sütunda okunmuş olmalı."""
    tg = [r for r in hucre if r["belge"] == "turuncgil" and r["sutun_denetimi"]]
    sayim = collections.Counter(r["sutun_denetimi"] for r in tg)
    assert sayim["uyumlu"] / sum(sayim.values()) > 0.9, sayim


def test_regresyon_turuncgil_ek421_adana_kaymasi(hucre):
    """EK 4.21 Adana satırında boş Yangın hücresi Docling'de sonraki değerleri sola kaydırmıştı; görselden okundu."""
    beklenen = {"Deprem": "12,40", "Dolu": "6.374,72", "Fırtına": "409,82", "Sel ve Su Baskını": "16,40",
                "Heyelan": "22,89", "Sıcak Hava": "2.102,19", "Taşıt Çarpması": "37,64"}
    for s, v in beklenen.items():
        (r,) = _bul(hucre, "turuncgil", "EK 4.21", "Adana", s)
        assert r["belgedeki_yazim"] == v and r["dogrulama"] == "görsel_doğrulandı"
    assert not _bul(hucre, "turuncgil", "EK 4.21", "Adana", "Yangın")


# --- sayı biçimi ---
@pytest.mark.parametrize("belge,tablo,satir,sutun,beklenen", [
    ("incir", "Tablo 4.1", "2005", None, 56327.0),        # '56,327' kuru incir (ton): virgül binlik
    ("incir", "Tablo 4.2", "2005", None, 285000.0),       # '285,000' taze incir (ton)
    ("turuncgil", "EK 2.28", "2005", "İhracat Miktarı (ton)", 193538.0),
    ("turuncgil", "EK 2.28", "2005", "Miktar İndeksi", 212.7),
])
def test_regresyon_ingilizce_sayi_bicimi(hucre, belge, tablo, satir, sutun, beklenen):
    rs = [r for r in hucre if r["belge"] == belge and r["tablo"] == tablo and r["satir_etiketi"] == satir and (sutun is None or r["sutun_basligi"] == sutun)]
    assert rs and float(rs[0]["sayi"]) == beklenen and "İngilizce sayı biçimi" in rs[0]["uyarilar"]


def test_virgul_binlik_tablolarinda_virgullu_ondalik_yok(hucre):
    import re
    by = collections.defaultdict(list)
    for r in hucre:
        by[(r["belge"], r["tablo"])].append(r)
    for k, rs in by.items():
        if any("virgül binlik" in (r["uyarilar"] or "") for r in rs):
            assert not [r for r in rs if re.fullmatch(r"-?\d+,\d{1,2}", (r["belgedeki_yazim"] or "").strip())], k


# --- mükerrer ve çelişkili belge tabloları ---
def test_turuncgil_mukerrer_ve_celiskili_tablolar_aktarilmadi(hucre):
    for tablo in ("EK 1.11", "EK 2.21"):
        rs = [r for r in hucre if r["belge"] == "turuncgil" and r["tablo"] == tablo]
        assert rs and not [r for r in rs if r["standart_sayfa"]], tablo
    ek111 = [r for r in hucre if r["tablo"] == "EK 1.11" and r["belge"] == "turuncgil"]
    assert "ÇELİŞKİ" in ek111[0]["disarida_tablo_nedenleri"]
