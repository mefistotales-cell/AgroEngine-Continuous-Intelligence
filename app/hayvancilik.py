"""Hayvancılık kayıtları. Dört arşivin türetilmiş satırları ve erişim notu.

Ağ yok. Ayrıştırıcılar metin ve FAOSTAT satırı alır. Sayı uydurulmaz, aralık orta noktaya
çekilmez, reklam satırı kanıt olmaz. FAOSTAT Türkiye resmi bayrağı TÜİK kökenlidir.
"""
import hashlib
import json
import re
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from pathlib import Path

from app.hayvancilik_akil import maliyet_denetle, parite_karsilastir, sor

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "hayvancilik.json"
KAYIT = ROOT / "datasets" / "hayvancilik" / "kayitlar.jsonl"
ERISIM = ROOT / "datasets" / "hayvancilik" / "erisim.json"

AY = {"ocak": "01", "subat": "02", "şubat": "02", "mart": "03", "nisan": "04", "mayis": "05", "mayıs": "05",
      "haziran": "06", "temmuz": "07", "agustos": "08", "ağustos": "08", "eylul": "09", "eylül": "09",
      "ekim": "10", "kasim": "11", "kasım": "11", "aralik": "12", "aralık": "12"}
FAO_ULKE = {"223": "Türkiye", "150": "Hollanda", "104": "İrlanda", "156": "Yeni Zelanda", "21": "Brezilya",
            "231": "ABD", "79": "Almanya", "68": "Fransa"}
# Türkçe İ harfi lower() ile birleşik nokta üretir. Köken kimliği sabit Latin yazılır.
FAO_KOKEN = {"223": "tuik", "150": "ulusal-resmi-hollanda", "104": "ulusal-resmi-irlanda",
             "156": "ulusal-resmi-yeni-zelanda", "21": "ulusal-resmi-brezilya", "231": "ulusal-resmi-abd",
             "79": "ulusal-resmi-almanya", "68": "ulusal-resmi-fransa"}
IL_DEGIL = {"AKDENİZ", "EGE", "MARMARA", "KARADENİZ", "ANADOLU", "DOĞU ANADOLU", "İÇ ANADOLU", "GENEL TOPLAM", "TOPLAM"}
FAO_TUR = {"882": "sigir", "867": "sigir", "866": "sigir", "951": "manda", "946": "manda", "947": "manda",
           "982": "koyun", "976": "koyun", "977": "koyun", "1020": "keci", "1016": "keci", "1017": "keci",
           "1058": "tavuk", "1057": "tavuk", "1062": "tavuk", "1182": "bal_arisi", "1181": "bal_arisi",
           "56": "yem_hammaddesi", "44": "yem_hammaddesi", "236": "yem_hammaddesi",
           "5058": "karma", "5059": "karma", "5085": "karma", "5062": "karma", "5063": "karma"}
FAO_GOSTERGE = {"5510": "fao_uretim", "5111": "fao_stok", "5112": "fao_stok", "5114": "fao_stok",
                "5417": "fao_verim", "5424": "fao_verim", "5318": "fao_sagilan", "5321": "fao_kesilen",
                "5313": "fao_yumurtaci", "5532": "fao_uretici_fiyat_usd", "5530": "fao_uretici_fiyat_lcu",
                "5539": "fao_uretici_fiyat_endeksi", "5610": "fao_ithalat_miktar", "5609": "fao_ithalat_miktar",
                "5608": "fao_ithalat_miktar", "5607": "fao_ithalat_miktar", "5910": "fao_ihracat_miktar",
                "5909": "fao_ihracat_miktar", "5908": "fao_ihracat_miktar", "5907": "fao_ihracat_miktar",
                "5622": "fao_ithalat_deger", "5922": "fao_ihracat_deger", "723113": "fao_emisyon_co2eq",
                "7225": "fao_emisyon_ch4", "71761": "fao_emisyon_yogunluk"}
# Flags.csv, FAOSTAT toplu dosyası, okuma 9 Aralık 2026.
FAO_BAYRAK = {
    "A": ("olcum", "Official figure / Official value"),
    "E": ("tahmin", "Estimated value"),
    "I": ("tahmin", "Value imputed by a receiving agency"),
    "F": ("tahmin", "Forecast value"),
    "X": ("dis_kurum", "Figure from external organization"),
    "B": ("seri_kirilmasi", "Time series break"),
}
FAO_ATLA = {"M", "L", ""}
LISANS_FAO = "CC BY 4.0"
LISANS_FAO_URL = "https://www.fao.org/contact-us/terms/db-terms-of-use/en"
YEM_SUTUN = ("broiler_yemi", "yumurta_yemi", "diger_kanatli", "kanatli_toplam", "kuzu_buzagi_yemi",
             "besi_yemi", "sut_yemi", "buyukbas_kucukbas_toplam", "diger_yem", "genel_toplam", "pay_yuzde")


def _id(*parca):
    raw = "|".join(str(p) for p in parca)
    return "hv-" + hashlib.sha256(raw.encode()).hexdigest()[:16]


def _bosluk(metin):
    return " ".join(str(metin or "").replace("\xa0", " ").split())


def tek_sayi(hucre):
    """Tek sayı. Aralık ve boş hücre None. Orta nokta üretilmez."""
    raw = _bosluk(hucre).replace("*", "")
    if not raw or raw in {"-", "–"}:
        return None
    if re.search(r"\d\s*[–\-]\s*\d", raw):
        return None
    s = raw.replace(" ", "")
    if s.count(",") == 1 and "." not in s:
        s = s.replace(",", ".")
    elif s.count(".") > 1 and "," not in s:
        s = s.replace(".", "")
    elif s.count(".") == 1 and "," not in s:
        sol, sag = s.split(".")
        if sag == "000" or (len(sag) == 3 and sol.isdigit()):
            s = sol + sag
    try:
        sayi = Decimal(s)
    except InvalidOperation:
        return None
    if not sayi.is_finite():
        return None
    return format(sayi, "f")


def binlik_sayi(hucre):
    """1.783.991 ve 5,80. Nokta binlik, virgül ondalık."""
    raw = _bosluk(hucre)
    if not re.fullmatch(r"\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?", raw):
        return None
    s = raw.replace(".", "").replace(",", ".")
    try:
        return format(Decimal(s), "f")
    except InvalidOperation:
        return None


class _Tablolar(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tablolar = []
        self._tablo = None
        self._satir = None
        self._hucre = None
        self._baslik = []
        self.zaman = ""

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        if tag == "table":
            self._tablo = {"baslik": "", "satirlar": []}
        elif tag == "caption" and self._tablo is not None:
            self._hucre = []
            self._baslik_modu = "caption"
        elif tag == "tr" and self._tablo is not None:
            self._satir = []
        elif tag in ("td", "th") and self._satir is not None:
            self._hucre = []
        elif tag == "time" and ad.get("datetime"):
            self.zaman = ad["datetime"][:10]

    def handle_endtag(self, tag):
        if tag == "caption" and self._hucre is not None and self._tablo is not None:
            self._tablo["baslik"] = _bosluk("".join(self._hucre))
            self._hucre = None
        elif tag in ("td", "th") and self._hucre is not None and self._satir is not None:
            self._satir.append(_bosluk("".join(self._hucre)))
            self._hucre = None
        elif tag == "tr" and self._satir is not None and self._tablo is not None:
            if any(self._satir):
                self._tablo["satirlar"].append(self._satir)
            self._satir = None
        elif tag == "table" and self._tablo is not None:
            self.tablolar.append(self._tablo)
            self._tablo = None

    def handle_data(self, data):
        if self._hucre is not None:
            self._hucre.append(data)
        if "dateModified" in data and not self.zaman:
            bulunan = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})', data)
            if bulunan:
                self.zaman = bulunan.group(1)


def html_tablolar(html):
    ayir = _Tablolar()
    ayir.feed(html)
    degisen = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})', html)
    yayin = degisen.group(1) if degisen else ayir.zaman
    return ayir.tablolar, yayin


def _kayit(**alan):
    alan.setdefault("il", "")
    alan.setdefault("bayrak", "")
    alan.setdefault("lisans_url", "")
    alan.setdefault("alinti", "")
    alan["alinti"] = _bosluk(alan["alinti"])[:500]
    alan["aciklama"] = _bosluk(alan.get("aciklama", ""))[:500]
    alan["yontem"] = _bosluk(alan.get("yontem", ""))[:800]
    return alan


def usk_fiyat_tablosu(html, *, url, erisim):
    tablolar, yayin = html_tablolar(html)
    out, atlanan = [], 0
    yil = ""
    for tablo in tablolar:
        for satir in tablo["satirlar"]:
            if len(satir) < 2:
                continue
            donem, hucre = satir[0], satir[1]
            yil_es = re.match(r"(\d{4})\s+YILI", donem, re.I)
            if yil_es and "TL" in hucre.upper():
                yil = yil_es.group(1)
                continue
            if not yil:
                continue
            deger = tek_sayi(hucre)
            if deger is None:
                if re.search(r"\d", hucre):
                    atlanan += 1
                continue
            out.append(_kayit(
                kayit_id=_id(url, "cig_sut_tavsiye_fiyati", yil, donem, deger),
                kaynak_url=url, yayin_tarihi=yayin, erisim_tarihi=erisim, ulke="Türkiye", tur="sigir",
                kalem="çiğ inek sütü tavsiye fiyatı", gosterge="cig_sut_tavsiye_fiyati",
                donem=f"{yil}: {donem}", deger=deger, birim="TL/L", kanit_duzeyi="K2", olcum_turu="hesap",
                lisans="doğrulanamadı", koken_id="usk", bayrak="",
                yontem="USK çiğ süt tavsiye fiyatı. Piyasa ölçümü değil. Sayfadaki yağ ve protein notu kaydın altındadır.",
                alinti=f"{donem} {hucre}", aciklama=""))
    return out, atlanan


def usk_parite_tablosu(html, *, url, erisim):
    tablolar, yayin = html_tablolar(html)
    out = []
    for tablo in tablolar:
        for satir in tablo["satirlar"]:
            if len(satir) < 2 or "PARİTE" in satir[1].upper():
                continue
            deger = tek_sayi(satir[1])
            if deger is None:
                continue
            ay_es = re.fullmatch(r"(\w+)\s+(20\d\d)", satir[0].strip())
            ay_no = AY.get(ay_es.group(1).lower()) if ay_es else None
            donem = f"{ay_es.group(2)}-{ay_no}" if ay_no else satir[0]
            out.append(_kayit(
                kayit_id=_id(url, "sut_yem_paritesi", donem, deger),
                kaynak_url=url, yayin_tarihi=yayin, erisim_tarihi=erisim, ulke="Türkiye", tur="sigir",
                kalem="çiğ süt / yem paritesi", gosterge="sut_yem_paritesi", donem=donem, deger=deger,
                birim="kg/L", kanit_duzeyi="K2", olcum_turu="hesap", lisans="doğrulanamadı", koken_id="usk",
                yontem="USK paritesi, destek hariç. Sepetin tam tarifi bu sayfada yok.",
                alinti=f"{satir[0]} {satir[1]}", aciklama=""))
    return out


def usk_yem_fiyatlari(html, *, url, erisim):
    tablolar, yayin = html_tablolar(html)
    out = []
    for tablo in tablolar:
        baslik = tablo["baslik"]
        es = re.search(r"(.+?)\s+Fiyatı\s+(\d{4})", baslik)
        if not es:
            continue
        kalem, yil = es.group(1).strip(), es.group(2)
        gosterge = "sut_yemi_fiyati" if "Süt Yemi" in baslik or "Sut Yemi" in baslik else "yem_fiyati"
        for satir in tablo["satirlar"]:
            if len(satir) < 2:
                continue
            ay = AY.get(satir[0].strip().lower())
            deger = tek_sayi(satir[1])
            if not ay or deger is None:
                continue
            out.append(_kayit(
                kayit_id=_id(url, gosterge, kalem, yil, ay, deger),
                kaynak_url=url, yayin_tarihi=yayin, erisim_tarihi=erisim, ulke="Türkiye", tur="sigir",
                kalem=kalem, gosterge=gosterge, donem=f"{yil}-{ay}", deger=deger, birim="TL/kg",
                kanit_duzeyi="K2", olcum_turu="hesap", lisans="doğrulanamadı", koken_id="usk",
                yontem="USK ortalama yem fiyatı grafiği. Örneklem ve yöntem sayfada ayrıntılanmıyor.",
                alinti=f"{baslik} {satir[0]} {satir[1]}", aciklama=""))
    return out


def _pdf_metni(metin):
    """Satırı yalnız rakam olan parçayı bir sonraki sayıya ekler. Ayrı sayıları birleştirmez."""
    parcalar, buf = [], ""
    for satir in metin.splitlines():
        s = re.sub(r"(?<=\d)\s+(?=[,.])", "", satir.strip())
        if re.fullmatch(r"\d{1,3}", s):
            buf += s
            continue
        if buf and re.match(r"\d", s):
            s = buf + re.sub(r"(?<=\d)\s+(?=\d)", "", s)
            buf = ""
        elif buf:
            parcalar.append(buf)
            buf = ""
        parcalar.append(s)
    if buf:
        parcalar.append(buf)
    return " ".join(parcalar)


def maliyet_metni(metin, *, url, erisim, donem):
    """PDF metninden tek litre maliyeti. Bölge sütunları karışıksa kayıt yazılmaz."""
    text = _pdf_metni(metin)
    baslik = re.search(r"ÇİĞ SÜT ÜRETİM MALİYETİ\s+([0-9]+,[0-9]+)\s*TL/Litre", text, re.I)
    eski = re.findall(r"MALİYET\s+([0-9]+,[0-9]+)", text)
    if baslik:
        deger = tek_sayi(baslik.group(1))
        kapsam = "USK, tüm bölgeler. " if "TÜM BÖLGELERE" in text.upper() else "USK maliyet tablosu. "
    elif eski and len(set(eski)) == 1:
        deger = tek_sayi(eski[0])
        kapsam = "USK litre maliyeti. Metin katmanında bölge sütunları ayrılamadığı için tek görülen değer yazıldı. "
    else:
        return []
    if deger is None:
        return []
    if "dahil edilmemiştir" in text.lower() and "destek" in text.lower():
        kapsam += "Devlet destekleri dahil değil. "
    if "10 baş ve üzeri" in text.lower() or "10 BAŞ VE ÜZERİ" in text:
        kapsam += "10 baş ve üzeri işletme. "
    if "VADELİ" in text:
        kapsam += "Vadeli alım esası. "
    if "PEŞİN" in text:
        kapsam += "Peşin alım esası. "
    if "HOLSTEİN" in text or "HOLSTEIN" in text.upper():
        kapsam += "Holstein kabulü. "
    kayitlar = [_kayit(
        kayit_id=_id(url, "litre_maliyeti", donem, deger),
        kaynak_url=url, yayin_tarihi="", erisim_tarihi=erisim, ulke="Türkiye", tur="sigir",
        kalem="çiğ süt üretim maliyeti", gosterge="litre_maliyeti", donem=donem, deger=deger, birim="TL/L",
        kanit_duzeyi="K2", olcum_turu="hesap", lisans="doğrulanamadı", koken_id="usk",
        yontem=kapsam.strip(), alinti=baslik.group(0) if baslik else f"MALİYET {eski[0]}", aciklama="")]
    ekler = (
        ("yem_gideri_tl_gun", r"(?:Yem Gideri|YEM\s*\([^)]*\)\s*GİDERİ).{0,50}?([0-9]+,[0-9]+)\s+([0-9]+,[0-9]+)", 2, "TL/gün"),
        ("diger_gider_tl_gun", r"DİĞER\s+GİDERLER.{0,180}?([0-9]+,[0-9]+)\s+([0-9]+,[0-9]+)", 2, "TL/gün"),
        ("gelir_tl_gun", r"GELİR TOPLAM\s+([0-9]+,[0-9]+)", 1, "TL/gün"),
        ("sut_verimi_lt_gun", r"SÜT VERİMİ(?:/GÜN/LT)?\s*\(?\s*LT\s*/?\s*GÜN\s*\)?\s*([0-9]+)", 1, "L/gün"),
    )
    for gosterge, desen, grup, birim in ekler:
        bulunan = re.search(desen, text, re.I)
        if not bulunan:
            if gosterge == "sut_verimi_lt_gun":
                bulunan = re.search(r"SÜT VERİMİ/GÜN/LT\s+([0-9]+)", text)
            if not bulunan:
                continue
        ham = bulunan.group(grup)
        sayi = tek_sayi(ham)
        if sayi is None:
            continue
        kayitlar.append(_kayit(
            kayit_id=_id(url, gosterge, donem, sayi),
            kaynak_url=url, yayin_tarihi="", erisim_tarihi=erisim, ulke="Türkiye", tur="sigir",
            kalem=gosterge, gosterge=gosterge, donem=donem, deger=sayi, birim=birim,
            kanit_duzeyi="K2", olcum_turu="hesap", lisans="doğrulanamadı", koken_id="usk",
            yontem=kapsam.strip(), alinti=bulunan.group(0)[:240], aciklama=""))
    return kayitlar


def gkgm_ozet_cumlesi(metin, *, url, erisim, yayin_notu):
    """GKGM adının geçtiği cümledeki 30,7 milyon ton. Yorum cümlesi kayıt olmaz."""
    duz = _bosluk(metin).replace("’", "'").replace("‘", "'")
    es = re.search(r"Gıda ve Kontrol Genel Müdürlüğü verilerine göre Türkiye'nin karma yem üretimi (\d{4}) yılında ([0-9]+,[0-9]+) milyon tona", duz)
    if not es:
        return []
    deger = tek_sayi(es.group(2))
    if deger is None:
        return []
    milyon = (Decimal(deger) * Decimal(1_000_000)).quantize(Decimal("1"))
    cumle = duz[max(0, es.start() - 20):es.end() + 80]
    return [_kayit(
        kayit_id=_id(url, "karma_yem_uretim", es.group(1), str(milyon)),
        kaynak_url=url, yayin_tarihi="", erisim_tarihi=erisim, ulke="Türkiye", il="", tur="karma",
        kalem="karma yem üretimi", gosterge="karma_yem_uretim", donem=es.group(1),
        deger=format(milyon, "f"), birim="ton", kanit_duzeyi="K3", olcum_turu="olcum",
        lisans="doğrulanamadı", koken_id="gkgm",
        yontem="TÜRKİYEM-BİR dergisi, Gıda ve Kontrol Genel Müdürlüğü verisine dayandığını yazıyor. " + yayin_notu,
        alinti=cumle, aciklama="Yayıncı TÜRKİYEM-BİR, köken GKGM. Bağımsız ikinci kaynak değil.")]


def il_yem_satiri(satir, *, url, erisim, yil, kaynak_satiri):
    """İl satırı. 11 sayı. Nokta binlik. Kaynak satırı yoksa kayıt üretilmez."""
    if "Gıda ve Kontrol" not in kaynak_satiri:
        return []
    parca = satir.split()
    if len(parca) < 12:
        return []
    sayilar = [binlik_sayi(p) for p in parca[-11:]]
    if any(s is None for s in sayilar):
        return []
    ad = " ".join(parca[:-11])
    if not ad or ad.upper() in IL_DEGIL or "BÖLGE" in ad.upper():
        return []
    out = []
    for gosterge, deger in zip(YEM_SUTUN, sayilar):
        birim = "yuzde" if gosterge == "pay_yuzde" else "ton"
        out.append(_kayit(
            kayit_id=_id(url, gosterge, yil, ad, deger),
            kaynak_url=url, yayin_tarihi="", erisim_tarihi=erisim, ulke="Türkiye", il=ad, tur="karma",
            kalem=gosterge, gosterge="il_" + gosterge, donem=yil, deger=deger, birim=birim,
            kanit_duzeyi="K3", olcum_turu="olcum", lisans="doğrulanamadı", koken_id="gkgm",
            yontem="TÜRKİYEM-BİR dergisindeki il tablosu. Kaynak satırı Gıda ve Kontrol Genel Müdürlüğü diyor.",
            alinti=kaynak_satiri[:240], aciklama=gosterge))
    return out


def fao_kayit(row, *, domain, erisim, yayin):
    """FAOSTAT normalleştirilmiş satırı. Bayrak listesi toplu dosyadaki Flags.csv."""
    try:
        yil = int(str(row.get("Year") or "0"))
        alan = str(row.get("Area Code") or "").strip()
        kalem_kod = str(row.get("Item Code") or "").strip()
        element = str(row.get("Element Code") or "").strip()
    except ValueError:
        return None
    if yil < 2000 or alan not in FAO_ULKE or kalem_kod not in FAO_TUR or element not in FAO_GOSTERGE:
        return None
    if domain == "pp" and str(row.get("Months Code") or "") not in ("", "7021"):
        return None
    bayrak = str(row.get("Flag") or "").strip()
    if bayrak in FAO_ATLA or bayrak not in FAO_BAYRAK:
        return None
    ham = str(row.get("Value") or "").strip()
    if ham == "":
        return None
    try:
        deger = format(Decimal(ham), "f")
    except InvalidOperation:
        return None
    olcum, bayrak_adi = FAO_BAYRAK[bayrak]
    notu = _bosluk(row.get("Note") or "")
    if "estimated" in notu.lower() and olcum != "model":
        olcum = "tahmin"
    if domain in ("emisyon", "yogunluk"):
        olcum = "model"
        kaynak_kod = str(row.get("Source") or "")
        koken = "unfccc" if "UNFCCC" in kaynak_kod.upper() else "fao-tier1" if "TIER" in kaynak_kod.upper() else "fao-model"
        kanit = "K4"
    elif alan == "223" and bayrak == "A" and domain in ("qcl", "pp", "trade") and olcum == "olcum":
        koken, kanit = "tuik", "K3"
    elif bayrak == "X":
        koken, kanit = "faostat-dis", "K2"
    elif olcum == "tahmin":
        koken, kanit = "fao-tahmin", "K2"
    else:
        koken = FAO_KOKEN[alan]
        kanit = "K3"
    return _kayit(
        kayit_id=_id("faostat", domain, alan, kalem_kod, element, yil, row.get("Source Code") or "", deger, bayrak),
        kaynak_url=f"https://www.fao.org/faostat/en/#data/{'QCL' if domain == 'qcl' else 'PP' if domain == 'pp' else 'TCL' if domain == 'trade' else 'GT' if domain == 'emisyon' else 'EI'}",
        yayin_tarihi=yayin, erisim_tarihi=erisim, ulke=FAO_ULKE[alan], tur=FAO_TUR[kalem_kod],
        kalem=_bosluk(row.get("Item")), gosterge=FAO_GOSTERGE[element], donem=str(yil), deger=deger,
        birim=_bosluk(row.get("Unit")) or _bosluk(row.get("Element")), kanit_duzeyi=kanit, olcum_turu=olcum,
        lisans=LISANS_FAO, lisans_url=LISANS_FAO_URL, koken_id=koken, bayrak=bayrak,
        yontem=f"FAOSTAT {domain}. Bayrak {bayrak}: {bayrak_adi}. FAO alan adı: {_bosluk(row.get('Area'))}.",
        alinti="", aciklama=notu)


def gecerli(kayit):
    zorunlu = ("kayit_id", "kaynak_url", "yayin_tarihi", "erisim_tarihi", "ulke", "tur", "kalem", "gosterge",
               "donem", "deger", "birim", "kanit_duzeyi", "olcum_turu", "lisans", "koken_id", "yontem")
    eksik = [ad for ad in zorunlu if ad not in kayit or kayit[ad] in (None,)]
    if eksik:
        raise ValueError("eksik alan: " + ", ".join(eksik))
    if not str(kayit["kaynak_url"]).startswith("https://"):
        raise ValueError("kaynak https olmalı")
    if kayit["kanit_duzeyi"] not in {"K1", "K2", "K3", "K4"}:
        raise ValueError("kanıt düzeyi")
    if kayit["olcum_turu"] not in {"olcum", "tahmin", "model", "hesap", "dis_kurum", "seri_kirilmasi"}:
        raise ValueError("ölçüm türü")
    if kayit["deger"] in ("", None):
        raise ValueError("boş değer")
    Decimal(kayit["deger"])
    if kayit["kanit_duzeyi"] == "reklam":
        raise ValueError("reklam kanıt olmaz")
    return True


def yukle(yol=KAYIT):
    yol = Path(yol)
    if not yol.exists():
        return []
    out = []
    for satir in yol.read_text(encoding="utf-8").splitlines():
        if satir.strip():
            kayit = json.loads(satir)
            gecerli(kayit)
            out.append(kayit)
    return out


def pilot_tanimlari(yol=CONFIG):
    veri = json.loads(Path(yol).read_text(encoding="utf-8"))
    if veri.get("publish_enabled") is not False:
        raise ValueError("publish_enabled kapalı olmalı")
    return veri["pilotlar"]


def raporlar(kayitlar, tanimlar=None):
    tanimlar = pilot_tanimlari() if tanimlar is None else tanimlar
    cikti = []
    for tanim in tanimlar:
        rapor = sor(tanim, kayitlar)
        rapor["parite_kontrol"] = []
        rapor["maliyet_kontrol"] = []
        if tanim["id"] == "sut_maliyeti":
            aylar = sorted({k["donem"] for k in kayitlar if k.get("gosterge") == "sut_yem_paritesi" and re.fullmatch(r"\d{4}-\d{2}", str(k.get("donem")))})
            for ay in aylar[-3:]:
                rapor["parite_kontrol"].append({"ay": ay, **parite_karsilastir(kayitlar, ay=ay)})
            donemler = sorted({k["donem"] for k in kayitlar if k.get("gosterge") == "litre_maliyeti"})
            for donem in donemler[-3:]:
                rapor["maliyet_kontrol"].append({"donem": donem, **maliyet_denetle(kayitlar, donem)})
        if tanim["id"] == "yem_maliyeti":
            from app.hayvancilik_hesap import besin_maliyeti
            fiyat = next((k for k in kayitlar if k.get("gosterge") == "sut_yemi_fiyati" and k.get("deger")), None)
            rapor["besin"] = besin_maliyeti(fiyat["deger"] if fiyat else None)
            rapor["besin"]["neden"] = "Kuru madde, enerji ve protein için bu dört arşivde kayıt yok." if fiyat else "Süt yemi fiyatı yok."
        cikti.append(rapor)
    return cikti


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Hayvancılık kayıtlarını denetler ve iki pilotu çalıştırır")
    parser.add_argument("komut", choices=("denetle", "rapor"))
    parser.add_argument("--kayit", default=str(KAYIT))
    args = parser.parse_args(argv)
    kayitlar = yukle(args.kayit)
    if args.komut == "denetle":
        print(json.dumps({"kayit": len(kayitlar), "publish_enabled": False}, ensure_ascii=False))
        return 0
    print(json.dumps(raporlar(kayitlar), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
