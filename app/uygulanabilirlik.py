"""Uygulanabilirlik araştırması: yöntem başka nerede işe yaradı, Türkiye'de nerede uygulanabilir?

Editör isteği (22 Aralık 2026): yazı "kanıt gerekli" deyip durmasın; araştırmayı anlatsın, uygulanabilirliğini araştırsın,
faydasını ve hangi soruna çözüm getirebileceğini göstersin, konuları birbirine bağlasın. Bu modül yapay zekâ kullanmaz; yazara
(app/makale.py) numaralı kaynaklardan bir dosya hazırlar:

  1. Benzer denemeler: aynı yöntemin başka ülke, ürün ve işletmelerdeki sonucu (OpenAlex, Europe PMC; ücretsiz, özet).
     Sonuç bildirmeyen yayın alınmaz (app/bulgu_kapisi.py).
  2. Bilgi hazinesi: aynı konudaki, bulgusu bilinen kayıtlar.
  3. Türkiye ürün haritası: ürünün üretimi, en çok yetiştiği iller (TÜİK, son yıl) ve bu illerin yağışı (CHIRPS, 1991-2020). Üretimde TÜİK tek başına
     bırakılmaz: ABD Tarım Bakanlığı'nın bağımsız tahmini varsa ikisi birlikte, ayrışıyorlarsa aralık olarak verilir. İhracat hem Türkiye'nin hem
     alıcı ülkelerin gümrük kaydıyla gider (app/ticaret_aynasi.py).
  4. Türkiye senaryosu: araştırmada ölçülen verim artışı Türkiye'nin ortalama verimine ve hasat alanına oranlanır. Alışılmış
     uygulamayla değil gübresiz, susuz ya da işlemsiz parselle karşılaştıran sonuç oranlanmaz: farkı olduğundan büyük gösterir.

Ağ hatası dosyayı durdurmaz; ne bulunduysa yazara o gider. Yayın yoktur.
"""
from __future__ import annotations

from collections import defaultdict
import csv
from functools import lru_cache
import gzip
import json
from pathlib import Path
import re

from app import bulgu_kapisi, cozum_kesfi, ticaret_aynasi
from app import multilingual_pilot as mp
from app.comparison.draft import sentences
from app.consistency import archive_write_lock, open_archive_db

V2_KATMAN = "Uzman araştırma motorları"
KOK = Path(__file__).resolve().parents[1]
MEDAS = KOK / "datasets" / "official" / "medas_il.csv.gz"
YAGIS = KOK / "datasets" / "iklim" / "chirps_il_normal_1991_2020.csv.gz"
URUNLER = KOK / "config" / "sebep_sonuc.json"
TUIK, CHIRPS = "https://data.tuik.gov.tr", "https://doi.org/10.15780/G2JQ0P"
USDA, COMTRADE = "https://apps.fas.usda.gov/psdonline/app/index.html", "https://comtradeplus.un.org"
EN_AZ_IHRACAT = 1000  # ton: daha küçük ihracat yazının konusu değildir
ARASTIRMA_TURLERI = ("ana araştırma", "bağlantılı araştırma", "araştırma bulgusu")
SAGLAYICILAR = ("openalex", "europepmc")
EN_COK_BENZER, EN_COK_HAZINE, EN_COK_URUN, METIN_SINIRI, EN_AZ_OZET = 4, 2, 2, 2100, 300
# config/sebep_sonuc.json listesinde olmayan ürünler (o liste soru üretir; burada yalnız harita için gereken adlar durur).
EK_URUNLER = (
    ("üzüm", "grape", ("Sofralık Üzüm, Çekirdekli", "Sofralık Üzüm, Çekirdeksiz", "Kurutmalık Üzüm, Çekirdekli",
                       "Kurutmalık Üzüm, Çekirdeksiz", "Şaraplık Üzümler")),
    ("muz", "banana", ("Muz, Plantain Ve Benzerleri",)), ("çilek", "strawberry", ("Çilek",)), ("çay", "tea", ("Çay Yaprakları",)),
    ("greyfurt", "grapefruit", ("Greyfurt (Altıntop)",)), ("avokado", "avocado", ("Avokado",)), ("kivi", "kiwifruit", ("Kivi",)),
    ("nektarin", "nectarine", ("Nektarin",)), ("karnabahar", "cauliflower", ("Karnabahar",)), ("brokoli", "broccoli", ("Brokoli",)),
    ("kabak", "zucchini", ("Kabak (Sakız)",)), ("enginar", "artichoke", ("Enginar",)), ("bamya", "okra", ("Bamya",)),
    ("mantar", "mushroom", ("Mantar (Kültür)",)), ("sorgum", "sorghum", ("Sorgum (Yeşilot)",)), ("darı", "millet", ("Darı",)),
    ("karabuğday", "buckwheat", ("Kara Buğday",)), ("haşhaş", "poppy", ("Haşhaş Tohumu",)), ("kimyon", "cumin", ("Kimyon, İşlenmemiş",)),
    ("kekik", "oregano", ("Kekik, İşlenmemiş",)), ("lavanta", "lavender", ("Lavanta",)), ("keten", "flax", ("Keten Tohumu",)),
    ("maviyemiş", "blueberry", ("Maviyemiş",)), ("ahududu", "raspberry", ("Ahududu",)), ("keçiboynuzu", "carob", ("Keçiboynuzu (Harnup)",)),
    ("tatlı patates", "sweet potato", ("Tatlı Patates",)), ("Trabzon hurması", "persimmon", ("Trabzon Hurması (Cennet Elması)",)),
    ("bezelye", "pea", ("Bezelye, Taze", "Bezelye, Kuru")), ("yem bezelyesi", "forage pea", ("Bezelye (Yemlik)",)), ("barbunya", "borlotti bean", ("Barbunya, Taze",)),
    ("bakla", "faba bean", ("Bakla, Taze", "Bakla, Kuru (İnsan Tüketimi İçin)", "Bakla, Kuru (Yemlik)")), ("börülce", "cowpea", ("Börülce, Taze", "Börülce, Kuru")),
    ("acı bakla", "lupin", ("Acı Bakla (İnsan Tüketimi İçin)",)), ("mürdümük", "grass pea", ("Mürdümük (Yeşilot)", "Mürdümük")), ("burçak", "bitter vetch", ("Burçak (Yeşilot)", "Burçak (Dane)")),
    ("çayır otu", "meadow grass", ("Çayır Otu (Yeşilot)",)), ("İtalyan çimi", "ryegrass", ("İtalyan Çimi (Yemlik)",)), ("yem şalgamı", "forage turnip", ("Yem Şalgamı",)),
    ("hayvan pancarı", "fodder beet", ("Hayvan Pancarı",)), ("sudan otu", "sudangrass", ("Sudan Otu (Yemlik)",)), ("üçgül", "clover", ("Üçgül (Yeşilot)",)),
    ("taze soğan", "green onion", ("Soğan (Taze)",)), ("kuru biber", "dried pepper", ("Biber, Kuru, İşlenmemiş",)), ("turp", "radish", ("Turp (Kırmızı)", "Turp (Bayır)", "Turp (Beyaz)")),
    ("maydanoz", "parsley", ("Maydanoz",)), ("roka", "arugula", ("Roka",)), ("tere", "garden cress", ("Tere",)), ("dereotu", "dill", ("Dereotu",)), ("nane", "mint", ("Nane",)),
    ("semizotu", "purslane", ("Semizotu",)), ("pazı", "chard", ("Pazı",)), ("kereviz", "celery", ("Kereviz (Kök)", "Kereviz (Sap)")), ("kırmızı pancar", "beetroot", ("Kırmızı Pancar",)),
    ("şalgam", "turnip", ("Şalgam",)), ("yer elması", "jerusalem artichoke", ("Yer Elması",)), ("kuşkonmaz", "asparagus", ("Kuşkonmaz",)), ("acur", "armenian cucumber", ("Acur",)),
    ("bal kabağı", "pumpkin", ("Bal Kabağı",)), ("çerezlik kabak", "pumpkin seed", ("Kabak (Çerezlik)",)), ("kudret narı", "bitter melon", ("Kudret Narı",)),
    ("dut", "mulberry", ("Dut",)), ("yenidünya", "loquat", ("Yenidünya (Malta Eriği)",)), ("kızılcık", "cornelian cherry", ("Kızılcık",)), ("muşmula", "medlar", ("Muşmula",)),
    ("böğürtlen", "blackberry", ("Böğürtlen",)), ("frenk üzümü", "currant", ("Frenk Üzümü",)), ("hünnap", "jujube", ("Hünnap",)), ("iğde", "oleaster", ("İğde",)),
    ("kuşburnu", "rosehip", ("Kuşburnu",)), ("turunç", "sour orange", ("Turunç",)), ("bergamot", "bergamot", ("Bergamot",)), ("kamkat", "kumquat", ("Kamkat",)), ("pomelo", "pomelo", ("Pomelo",)),
    ("frenk inciri", "prickly pear", ("Frenk İnciri (Hint, Mısır İnciri)",)), ("çarkıfelek", "passion fruit", ("Çarkıfelek",)), ("altın çilek", "goldenberry", ("Altın Çilek (Yer Kirazı)",)),
    ("yağlık gül", "rosa damascena", ("Gül, Yağlık",)), ("defne", "bay laurel", ("Defne Yaprağı, İşlenmemiş",)), ("çörek otu", "black cumin", ("Çörek Otu Tohumu",)),
    ("anason", "anise", ("Anason, İşlenmemiş",)), ("rezene", "fennel", ("Rezene, İşlenmemiş",)), ("adaçayı", "salvia", ("Adaçayı",)), ("çemen otu", "fenugreek", ("Buy (Çemen Otu)",)),
    ("sumak", "sumac", ("Sumak, İşlenmemiş",)), ("fesleğen", "basil", ("Fesleğen (Reyhan)",)), ("biberiye", "rosemary", ("Kuşdili Bitkisi (Biberiye)",)), ("kişniş", "coriander", ("Kişniş, İşlenmemiş",)),
    ("melisa", "lemon balm", ("Oğul Otu (Melisa)",)), ("salep", "salep", ("Salep",)), ("safran", "saffron", ("Safran , İşlenmemiş",)), ("kapari", "caper", ("Kapari, İşlenmemiş",)),
    ("zencefil", "ginger", ("Zencefil, Kuru, İşlenmemiş",)), ("şeker otu", "stevia", ("Şeker Otu (Stevia)",)), ("papatya", "chamomile", ("Papatya",)), ("ekinezya", "echinacea", ("Ekinezya",)),
    ("sarı kantaron", "hypericum", ("Kantaron",)), ("ısırgan", "nettle", ("Isırgan Otu",)), ("kenevir", "hemp", ("Kenevir, Lif", "Kenevir Tohumu")), ("şerbetçiotu", "hop", ("Şerbetçiotu Kozalağı",)),
    ("kaplıca", "einkorn", ("Kaplıca",)), ("şeker kamışı", "sugarcane", ("Şeker Kamışı",)),
)
# Ürünün genel adı bütün çeşitlerinin toplamıdır: soru listesinde ayrı duran çeşit burada ana ürüne de eklenir.
TAMAMLAYAN = {"buğday": ("Durum Buğdayı",), "ayçiçeği": ("Ayçiçeği Tohumu (Çerezlik)",), "fiğ": ("Fiğ (Diğer) (Yeşil Ot)",),
              "lahana": ("Lahana (Kırmızı)", "Lahana (Kara Yaprak)", "Lahana (Brüksel)")}
# TÜİK'ten bağımsız ikinci sayı: ABD Tarım Bakanlığı'nın kendi tahmini. Yalnız sayısı gerçekten ayrı olan ürünler: 2008-2024'te ortanca fark buğday ve
# arpada %11, mısırda %8,5, ayçiçeğinde %24, soyada %29. Meyvede, yulaf, çavdar, kanola ve yer fıstığında fark %0'dır; orada TÜİK sayısı aktarılmıştır
# ve ikinci kaynak sayılmaz (23 Aralık 2026 ölçümü). Pirinç (işlenmiş) ile lif pamuğun ölçüsü TÜİK'le aynı değildir.
IKINCI = {"buğday": "wheat", "arpa": "barley", "mısır": "maize", "ayçiçeği": "sunflower", "soya": "soy"}
# Yazıdaki ürün → dış ticaret kaydındaki konular (app/ticaret_aynasi.py): ham ürün ile işlenmişi ayrı adla verilir.
TICARET = {"fındık": ("hazelnut_shelled",), "ceviz": ("walnut_inshell", "walnut_shelled"), "badem": ("almond_shelled",), "Antep fıstığı": ("pistachio_inshell", "pistachio_shelled"),
           "üzüm": ("grape_fresh", "raisin"), "kayısı": ("apricot", "dried_apricot"), "zeytin": ("olive_oil", "table_olive"), "domates": ("tomato", "tomato_paste"),
           "buğday": ("wheat", "wheat_flour"), "makarnalık buğday": ("wheat",), "ayçiçeği": ("sunflower", "sunflower_oil"), "çeltik": ("rice",), "soya": ("soy",), "kiraz": ("cherry",),
           "vişne": ("sour_cherry",), "nektarin": ("peach",), "şeker pancarı": ("sugar",), "bezelye": ("green_pea", "dry_pea"), "bakla": ("faba_bean",), "kuru soğan": ("onion",),
           "taze soğan": ("onion",), "brokoli": ("cauliflower",), "böğürtlen": ("raspberry",), "ahududu": ("raspberry",), "anason": ("anise",), "rezene": ("anise",),
           "kabak": ("zucchini",), "bal kabağı": ("zucchini",), "şalgam": ("carrot",), "narenciye": ("lemon", "mandarin", "orange", "grapefruit")}
YAKIN, UZAK = 5, 25  # yüzde: en çok 5 fark "uyuşuyor" (config/cross_verify.json), 25'ten büyük fark ayrıca söylenir
TURUNCGIL = ("portakal", "mandalina", "limon", "greyfurt")
GENEL_SOZCUK = frozenset(
    "about across after among analysis approach approaches assessment based between case challenges characterization comparative "
    "comparison different during effect effects efficacy evaluation evidence field from impact impacts improve improved improves improving "
    "increase increases influence integrated into investigation management method methods novel over performance potential production "
    "properties reduces relationship response responses results review role strategies strategy studies study system systems their "
    "through toward towards under upon using various with within without".split())
# "35 to 65 kg N ha-1", "120 kg/ha", "4.6 Mg ha−1": çiftçinin birimi dekardır; çeviriyi kod yapar, model hesap yapmaz.
_SAYI = r"\d+(?:[.,]\d+)?"
_HEKTAR = re.compile(rf"((?:{_SAYI}\s*(?:±\s*{_SAYI}\s*)?(?:\([^()\d]{{1,30}}\)\s*)?(?:to|and|or|,|-|–|−|/)?\s*){{1,4}})(kg|t|Mg|tons?|tonnes?)"
                     r"\s*[·.]?\s*(?:(?:N|P|K|P2O5|K2O)\s*)?(?:/\s*ha\b|ha\s*[-−–]\s*1|ha⁻¹|per\s+hectare)")


# Yayın özetindeki verim artışı ("increased cotton yield by 12%", "8-12% higher grain yield"). Aralık ya da iki işlemin sonucu birlikte alınır.
_YUZDE = r"(?<![\d.,])(?P<a>\d{1,2}(?:\.\d+)?)\s*(?:%|percent)?\s*(?:(?:-|to|and)\s*(?P<b>\d{1,2}(?:\.\d+)?)\s*)?(?:%|per ?cent)"
_ARTTI, _KADAR = r"(?:increas|improv|enhanc|rais|boost)\w*", r"(?:significantly )?(?:by|of) (?:about |approximately |around |nearly |on average |an average of |~ ?)?"
_VERIM = r"(?P<nitelik>(?:[a-z][a-z-]* ){0,4})yields?"
VERIM_ARTISI = tuple(re.compile(d) for d in (
    rf"{_ARTTI} (?:in )?{_VERIM} {_KADAR}{_YUZDE}", rf"{_VERIM} (?:(?:was|were|is|are|has|have|been|also|significantly) )*{_ARTTI} {_KADAR}{_YUZDE}",
    rf"{_VERIM} (?:was|were|is|are) (?:significantly |on average )?{_YUZDE} (?:higher|greater)(?! \w+ loss)", rf"{_YUZDE} (?:higher|greater|increase in|improvement in) {_VERIM}"))
# "yield" sözcüğünden hemen önce yalnız bunlar ya da ürünün adı gelebilir: yağ, şeker, saman verimi ve listede olmayan ürün oranlanmaz.
VERIM_NITELIGI = frozenset("a and annual average both bulb crop cane commercial crops economic final fruit grain head higher in kernel leaf lint marketable mean of on overall pod "
                           "root seed significantly the their total tuber was were with".split())
AZALDI = re.compile(r"\b(?:reduc|decreas|declin|lower)")
KIYAS_DISI = re.compile(r"\b(?:controls?|ck|untreated|unfertili[sz]ed|unirrigated|non-?(?:treated|fertili[sz]ed|irrigated|inoculated|mulched)|without|weedy|not treated|"
                        r"zero|no[- ](?:irrigation|fertili[sz]\w*|n|nitrogen|mulch\w*|treatment|application|amendment|compost|manure|inoculation)|salt stress|"
                        r"low(?:er|est)?|previous year|loss(?:es)?|pots?|greenhouse|b0|f0\w*|t0|n0|i0)\b")
EN_COK_ARTIS, SENARYO_PAYI = 40, (0.1, 0.25)  # yüzde 40 üstü artış çoğunlukla işlemsiz parsele göredir; senaryo alanın onda biri ve dörtte biri içindir


def arama_metni(baslik: str, en_cok: int = 7) -> str:
    """İngilizce makale başlığından arama metni: genel sözcükler çıkar, ayırt edici ilk sözcükler kalır."""
    sozcuk = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]{3,}", baslik or "")]
    return " ".join(list(dict.fromkeys(w for w in sozcuk if w not in GENEL_SOZCUK))[:en_cok])


def _sayi(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def dekar_karsiligi(metin: str) -> str:
    """Metindeki hektar değerlerinin dekar karşılığı: "hektara 35 kg = dekara 3,5 kg". Değer yoksa boş."""
    out = []
    for grup, birim in _HEKTAR.findall(metin or ""):
        carpan = 0.1 if birim == "kg" else 100  # kg/ha → kg/da; t/ha → kg/da
        for ham in re.findall(_SAYI, re.sub(rf"±\s*{_SAYI}", "", grup)):
            deger = float(ham.replace(",", "") if re.fullmatch(r"\d{1,3},\d{3}", ham) else ham.replace(",", "."))
            out.append(f"hektara {_sayi(deger)} {'kg' if birim == 'kg' else 'ton'} = dekara {_sayi(deger * carpan)} kg")
    return "; ".join(list(dict.fromkeys(out))[:12])


@lru_cache(maxsize=1)
def _urun_listesi() -> tuple:
    urun = (*(tuple(u) for u in json.loads(URUNLER.read_text(encoding="utf-8"))["urunler"]), *EK_URUNLER)
    urun = tuple((tr, en, (*cesit, *(c for c in TAMAMLAYAN.get(tr, ()) if c not in cesit))) for tr, en, cesit in urun)
    turuncgil = tuple(c for tr, _, cesit in urun if tr in TURUNCGIL for c in cesit)
    return (*urun, ("narenciye", "citrus", turuncgil))


@lru_cache(maxsize=2)
def _harita(dosya: str) -> dict:
    """{ürün: {"yil", "toplam", "hasat", "iller": [((il, plaka), ton)]}}: TÜİK il üretimi ve hasat alanı (dekar), her ürünün son yılı."""
    cesit = defaultdict(list)
    for tr, _, adlar in _urun_listesi():
        for c in adlar:
            cesit[c].append(tr)
    ham, hasat = defaultdict(lambda: defaultdict(float)), defaultdict(float)
    with gzip.open(dosya, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["metric"] in ("crop_production", "harvested_area") and r["value"]:
                for urun in cesit.get(r["product_name"], ()):
                    if r["metric"] == "harvested_area":
                        hasat[urun, int(r["year"])] += float(r["value"])
                    else:
                        ham[urun, int(r["year"])][r["province"], int(r["province_code"])] += float(r["value"])
    out = {}
    for (urun, yil), il in ham.items():
        toplam = sum(il.values())
        if toplam and yil > out.get(urun, {"yil": 0})["yil"]:
            out[urun] = {"yil": yil, "toplam": toplam, "hasat": hasat[urun, yil], "iller": sorted(il.items(), key=lambda x: (-x[1], x[0]))}
    return out


@lru_cache(maxsize=1)
def _yagis() -> dict:
    """{plaka: tarım alanlarına düşen yıllık yağış, mm}."""
    with gzip.open(YAGIS, "rt", encoding="utf-8") as f:
        return {int(r["plaka"]): float(r["normal_mm_tarim"]) for r in csv.DictReader(f) if r["ay"] == "0" and r["normal_mm_tarim"]}


def urun_adlari() -> list[str]:
    """Türkiye'de il üretimi bilinen ürünlerin Türkçe adları."""
    return [u[0] for u in _urun_listesi()]


def urunler(metin: str) -> list[str]:
    """Metinde adı geçen, Türkiye'de il üretimi bilinen ürünler (Türkçe ya da İngilizce adıyla), geçiş sırasıyla."""
    m = cozum_kesfi._kucuk(metin)
    gecen = {tr: [x.span() for ad in (re.escape(cozum_kesfi._kucuk(tr)), re.escape(en) + "(?:e?s)?") for x in re.finditer(rf"(?<!\w){ad}(?!\w)", m)]
             for tr, en, _ in _urun_listesi()}
    # "lemon balm" limon değildir: başka bir ürünün daha uzun adının içinde geçen sözcük sayılmaz.
    uzun = [s for b in gecen.values() for s in b]
    yer = {}
    for tr, b in gecen.items():
        b = [s for s in b if not any(u[0] <= s[0] and s[1] <= u[1] and u[1] - u[0] > s[1] - s[0] for u in uzun)]
        if b:
            yer[tr] = (min(b)[0], -len(tr))
    sirali = sorted(yer, key=yer.get)
    # "silajlık mısır" geçiyorsa ayrıca "mısır" sayılmaz.
    return [u for u in sirali if not any(u != o and u in o.split() for o in sirali)]


def buyukluk(v: float, birim: str = "ton") -> str:
    """Yazıda okunacak biçim: 8,5 milyon ton / 84 bin dekar / 950 ton."""
    if v >= 1_000_000:
        return f"{v / 1_000_000:.1f}".rstrip("0").rstrip(".").replace(".", ",") + f" milyon {birim}"
    return f"{v / 1000:.0f} bin {birim}" if v >= 1000 else f"{v:.0f} {birim}"


@lru_cache(maxsize=4)
def _bagimsiz(hazine_db: str) -> dict:
    """Hazinedeki TÜİK dışı sayılar: {"uretim": {(konu, yıl): ton}, "ticaret": {(konu, bölge): {yıl: {ölçü: ton}}}}.

    Süreç boyunca bir kez, yazım kilidi altında okunur: yazarlar aynı anda yapay zekâ kullanımını aynı dosyaya yazar ve DuckDB aynı süreçte
    okuma ile yazma bağlantısını birlikte açmaz (23 Aralık 2026: yazı masası bu yüzden yarıda kaldı)."""
    uretim, ticaret = {}, defaultdict(lambda: defaultdict(dict))
    with archive_write_lock(hazine_db), open_archive_db(hazine_db, read_only=True) as db:
        if "open_data_records" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return {"uretim": {}, "ticaret": {}}
        for kaynak, konu, bolge, donem, olcu, deger, birim in db.execute(
                "SELECT source, subject, region, period, measure, value, unit FROM open_data_records WHERE source IN ('USDA PSD', ?, ?) "
                "QUALIFY row_number() OVER (PARTITION BY source, series, region, period ORDER BY first_seen DESC, value) = 1",
                [ticaret_aynasi.KAYNAK, ticaret_aynasi.KAYNAK_AB]).fetchall():
            if kaynak != "USDA PSD":
                ticaret[konu, bolge][int(donem)][olcu] = float(deger)
            elif olcu == "Production" and birim == "(1000 MT)":
                uretim[konu, int(donem[:4])] = float(deger) * 1000
    return {"uretim": uretim, "ticaret": {k: dict(v) for k, v in ticaret.items()}}


def bagimsiz(hazine_db) -> dict | None:
    """Hazine okunamazsa yazı TÜİK sayısıyla yazılır."""
    try:
        return _bagimsiz(str(hazine_db)) if hazine_db else None
    except Exception as h:  # noqa: BLE001
        print(f"::warning::ikinci kaynak okunamadı: {type(h).__name__}: {str(h)[:160]}")
        return None


def _fark(a: float, b: float) -> float:
    return 100 * abs(a - b) / max(a, b)


def ikinci_uretim(urun: str, harita: dict, ikinci: dict) -> dict | None:
    """ABD Tarım Bakanlığı'nın aynı yıl için kendi tahmini ve TÜİK'e göre aralık. O yılın tahmini yoksa yoktur."""
    h = harita[urun]
    ton = ikinci["uretim"].get((IKINCI.get(urun), h["yil"]))
    if not ton:
        return None
    yil, tuik, fark = h["yil"], h["toplam"], _fark(ton, h["toplam"])
    satir = f"ABD Tarım Bakanlığı, Türkiye'nin {yil} yılı {urun} üretimini {buyukluk(ton)} olarak tahmin ediyor; TÜİK {buyukluk(tuik)} açıkladı. "
    if fark <= YAKIN:
        satir += "Birbirinden bağımsız iki kaynak uyuşuyor."
    else:
        satir += f"İki bağımsız kaynak arasında yüzde {fark:.0f} fark var; üretim {' ile '.join(buyukluk(v) for v in sorted((ton, tuik)))} arasında verilebilir."
        satir += " Fark büyük olduğundan tek bir sayı kesin kabul edilemez." if fark > UZAK else ""
    return {"tur": "Türkiye üretimi, ikinci kaynak", "baslik": f"ABD Tarım Bakanlığı üretim tahmini: {urun}", "yil": yil, "metin": satir, "kaynak": USDA}


def dis_ticaret(urun: str, ikinci: dict) -> dict | None:
    """Türkiye'nin bildirdiği ihracat ve alıcı ülkelerin kendi gümrük kaydı (son ortak yıl)."""
    konular = TICARET.get(urun) or next(((k,) for tr, en, _ in _urun_listesi() if tr == urun for k in (en.replace(" ", "_"),) if k in ticaret_aynasi.URUNLER), ())
    t, satir, yillar = ticaret_aynasi, [], []
    for k in konular:
        ortak, dunya = ikinci["ticaret"].get((k, t.BOLGE_ORTAK), {}), ikinci["ticaret"].get((k, t.BOLGE_DUNYA), {})
        yil = max((y for y, o in ortak.items() if o.get(t.TR_BILDIRIM) and o.get(t.ALICI_BILDIRIM) and dunya.get(y, {}).get(t.TR_BILDIRIM)), default=None)
        if yil is None or dunya[yil][t.TR_BILDIRIM] < EN_AZ_IHRACAT:
            continue
        ad, tr, alici = t.URUNLER[k][0], ortak[yil][t.TR_BILDIRIM], ortak[yil][t.ALICI_BILDIRIM]
        fark = _fark(tr, alici)
        satir.append(f"Türkiye {yil} yılında {buyukluk(dunya[yil][t.TR_BILDIRIM])} {ad} ihraç ettiğini bildirdi. İki tarafın da kayıt verdiği ülkelerde Türkiye'nin bildirimi "
                     f"{buyukluk(tr)}, alıcıların gümrük kaydı {buyukluk(alici)}: " + ("iki kayıt uyuşuyor." if fark <= YAKIN else f"arada yüzde {fark:.0f} fark var."))
        yillar.append(yil)
    if not satir:
        return None
    return {"tur": "Türkiye dış ticareti", "baslik": f"Birleşmiş Milletler dış ticaret kayıtları: {urun}", "yil": max(yillar), "metin": " ".join(satir), "kaynak": COMTRADE}


def turkiye_haritasi(metin: str, dosya: Path = MEDAS, ikinci: dict | None = None) -> list[dict]:
    """Yazının ürünü Türkiye'de nerede yetişiyor: üretim (TÜİK ve varsa bağımsız ikinci kaynak), önde gelen iller, bu illerin yağışı, dış ticaret."""
    harita, out, onde_iller = _harita(str(dosya)), [], {}
    for u in urunler(metin)[:EN_COK_URUN]:
        h = harita.get(u)
        if not h:
            continue
        pay = [(il, plaka, round(100 * v / h["toplam"])) for (il, plaka), v in h["iller"][:5]]
        onde = [x for x in pay if x[2] >= 1]
        onde_iller.update({il: plaka for il, plaka, _ in onde[:3]})
        satir = f"Türkiye'de {h['yil']} yılında {buyukluk(h['toplam'])} {u} üretildi."
        if h["hasat"]:
            satir += f" Hasat edilen alan {buyukluk(h['hasat'], 'dekar')}, ortalama verim dekara {1000 * h['toplam'] / h['hasat']:.0f} kilogram."
        satir += " Üretimdeki paylarıyla önde gelen iller: " + ", ".join(f"{il} yüzde {p}" for il, _, p in onde) + "."
        out.append({"tur": "Türkiye üretimi", "baslik": f"TÜİK bitkisel üretim istatistikleri: {u}", "yil": h["yil"], "metin": satir, "kaynak": TUIK})
        out += [x for x in (ikinci_uretim(u, harita, ikinci), dis_ticaret(u, ikinci)) if x] if ikinci else []
    yagis = [f"{il} {_yagis()[plaka]:.0f} mm" for il, plaka in onde_iller.items() if plaka in _yagis()]
    if yagis:
        out.append({"tur": "Türkiye iklimi", "baslik": "CHIRPS v3.0 yağış normali", "yil": "1991-2020", "kaynak": CHIRPS,
                    "metin": "Tarım alanlarına düşen uzun yıllar ortalaması yıllık yağış: " + ", ".join(yagis) + "."})
    return out


def verim_artisi(metin: str, baslik: str = "") -> dict | None:
    """Metinde ölçülmüş ilk verim artışı: {"urun", "alt", "ust"} (yüzde). Tek bir ürüne bağlanamayan artış alınmaz."""
    for cumle in sentences(cozum_kesfi.duz_metin(metin or "")):
        k = " ".join(re.sub(r"[−–—‐‑]", "-", cumle.lower()).split())
        if KIYAS_DISI.search(k):
            continue
        for m in (m for d in VERIM_ARTISI for m in d.finditer(k)):
            deger, nitelik = sorted(float(v) for v in (m["a"], m["b"]) if v), m["nitelik"]
            aday = urunler(nitelik) or next((u for u in (urunler(baslik), urunler(cumle)) if len(u) == 1), [])
            for tr, en, _ in _urun_listesi():
                nitelik = re.sub(rf"\b{en}(?:e?s)?\b", "", nitelik) if tr in aday else nitelik
            if (len(aday) == 1 and 1 <= deger[0] and deger[-1] <= EN_COK_ARTIS and not AZALDI.search(nitelik)
                    and set(nitelik.split()[-1:]) <= VERIM_NITELIGI):
                return {"urun": aday[0], "alt": deger[0], "ust": deger[-1]}
    return None


def turkiye_senaryosu(kaynaklar: list[dict], urun_metni: str, dosya: Path = MEDAS) -> dict | None:
    """Araştırmada ölçülen verim artışının Türkiye karşılığı: dekara kaç kilogram; alanın onda birinde ve dörtte birinde kaç ton. Hesap koddadır."""
    harita, konu = _harita(str(dosya)), urunler(urun_metni)
    for k in kaynaklar:
        if k["tur"] not in ARASTIRMA_TURLERI or not (e := verim_artisi(k["metin"], k["baslik"])):
            continue
        h = harita.get(e["urun"])
        if not h or not h["hasat"] or (konu and e["urun"] not in konu):
            continue
        ort, oran = 1000 * h["toplam"] / h["hasat"], sorted({e["alt"], e["ust"]})

        def yaz(bicim):
            return " ile ".join(dict.fromkeys(bicim(o / 100) for o in oran))
        return {"tur": "Türkiye senaryosu", "baslik": f"Türkiye senaryosu: {k['no']} numaralı araştırmadaki verim artışının TÜİK {h['yil']} {e['urun']} verisine oranı",
                "kunye": f"Senaryo hesabı: araştırmada ölçülen verim artışının TÜİK {h['yil']} {e['urun']} verimi ve hasat alanına oranlanması", "yil": h["yil"], "kaynak": TUIK,
                "metin": f"{k['no']} numaralı araştırmada {e['urun']} veriminde ölçülen yüzde {' ile '.join(_sayi(o) for o in oran)} artış, Türkiye'nin {h['yil']} ortalama verimine "
                         f"(dekara {ort:.0f} kilogram) oranlanırsa dekara {yaz(lambda o: f'{ort * o:.0f}')} kilogram ek ürün eder. Hasat edilen {buyukluk(h['hasat'], 'dekar')} alanın onda "
                         f"birinde uygulanması hâlinde toplam üretim artışı {yaz(lambda o: buyukluk(h['toplam'] * SENARYO_PAYI[0] * o))}, dörtte birine yayılması hâlinde "
                         f"{yaz(lambda o: buyukluk(h['toplam'] * SENARYO_PAYI[1] * o))} olur. Hesap, oransal etkinin aynı kalması koşuluna bağlıdır."}
    return None


def _metin(metin: str, sinir: int = 6000) -> str:
    """Düz metin. Uzunsa cümle sınırından ortası çıkarılır: özetin başı konuyu, sonu sonucu söyler. Hektar değerlerinin dekar
    karşılığı sona eklenir."""
    duz = " ".join(cozum_kesfi.duz_metin(metin).split())
    if len(duz) > sinir:
        bas, son = duz.rfind(". ", 0, sinir // 3), duz.find(". ", len(duz) - 2 * sinir // 3)
        duz = f"{duz[:bas + 1]} […] {duz[son + 2:]}" if 0 < bas < son else duz[:sinir]
    dekar = dekar_karsiligi(duz)
    return duz + (f" (Birim karşılığı: {dekar}.)" if dekar else "")


def ana_arastirma(ozet: dict, adres: str) -> dict:
    """Yazının konusu olan yayın (yenilik_takibi.ozet_getir çıktısı)."""
    ek = {k: ozet[k] for k in ("dergi", "kurumlar", "ulkeler") if ozet.get(k)}
    return {"tur": "ana araştırma", "baslik": ozet["baslik"], "yil": ozet.get("yil"), **ek, "metin": _metin(ozet["ozet"]), "kaynak": adres}


def _yakinlik(kok: set, baslik: str, sart=None) -> int:
    """Başlıktaki arama sözcüğü sayısı; konuya uzaksa 0. Kısa aramada en az iki, uzun aramada üç sözcük geçmelidir. sart: başlıkta
    ayrıca geçmesi gereken desen (keşif yazısında yağış ya da sıcaklık)."""
    n = len(kok & cozum_kesfi._kokler([baslik]))
    return n if n >= min(3, max(2, len(kok) // 2)) and (sart is None or sart.search(baslik)) else 0


def benzer_denemeler(arama: str, istemci=None, haric=(), en_cok: int = EN_COK_BENZER, sart=None) -> list[dict]:
    """Aynı yöntemin başka yerdeki sonuçları, başlığı konuya en yakın olan önce. Başlığı konuya uzak kalan ve sonuç bildirmeyen
    yayın alınmaz."""
    if len(arama.split()) < 2:
        return []
    r = cozum_kesfi.kesfet(arama, "", None, istemci=istemci or mp.Istemci(), saglayicilar=SAGLAYICILAR, n=10, metin_ust=0, arama=arama)
    kok = cozum_kesfi._kokler([arama])
    yakin = sorted(((_yakinlik(kok, a["baslik"], sart), a) for a in r["adaylar"]), key=lambda x: -x[0])
    out = []
    for baslikta, a in yakin:
        adres = f"https://doi.org/{a['doi']}" if a["doi"] else a["url"]
        if (not baslikta or not adres or adres.lower() in haric or len(a["ozet"] or "") < EN_AZ_OZET
                or a["ilgi"]["sorun_terimi"] < len(kok) // 2 or not bulgu_kapisi.sec(a["cozumler"])):
            continue
        ek = {k: v for k, v in (("dergi", a.get("dergi")), ("ulkeler", ", ".join(a["ulkeler"]))) if v}
        out.append({"tur": "bağlantılı araştırma", "baslik": a["baslik"], "yil": a["yil"], **ek,
                    "metin": _metin(a["ozet"], METIN_SINIRI), "kaynak": adres})
        if len(out) >= en_cok:
            break
    return out


def hazineden(sorgu: str, hafiza, haric=(), en_cok: int = EN_COK_HAZINE, sart=None) -> list[dict]:
    """Hazinedeki ilgili araştırmalardan bulgusu bilinenler: sistemin eski bilgisi yeni yazıya bağlanır."""
    if hafiza is None or not sorgu:
        return []
    kayit, kok = {e["key"]: e for e in hafiza.kayitlar}, cozum_kesfi._kokler([sorgu])
    out = []
    for x in hafiza.cagir(sorgu, ("research",), limit=20):
        p = kayit[x["anahtar"]]["payload"]
        adres = (x["kaynaklar"] or [""])[0]
        if not adres or adres.lower() in haric or not _yakinlik(kok, p.get("title") or "", sart) or not bulgu_kapisi.sinifla(p.get("finding"))[0]:
            continue
        out.append({"tur": "bağlantılı araştırma", "baslik": p.get("title") or x["ozet"], "yil": p.get("year"),
                    "metin": _metin(str(p["finding"]), METIN_SINIRI), "kaynak": adres})
        if len(out) >= en_cok:
            break
    return out


def dosya(ana: list[dict], urun_metni: str, arama: str = "", hafiza=None, istemci=None, sart=None, hazine_db=None, haric=()) -> list[dict]:
    """Numaralı kaynaklar: ana araştırma, benzer denemeler, hazinedeki ilgili bilgi, Türkiye'nin üretimi, dış ticareti, iklimi ve senaryosu.
    haric: aynı konudaki bitmiş yazıların yayınları; yeni yazı onları yineleyen değil, başka kanıt getiren yazı olsun."""
    from app import yazi_suzgeci  # döngüsel içe aktarma olmasın
    gorulen = {str(k["kaynak"]).lower() for k in ana} | {f"https://doi.org/{d}" for d in haric}
    try:
        benzer = benzer_denemeler(arama, istemci, gorulen, sart=sart) if arama else []
    except Exception as h:  # noqa: BLE001 — arama sitesi yanıt vermezse yazı eldeki kaynakla yazılır
        print(f"::warning::uygulanabilirlik araması yapılamadı: {type(h).__name__}: {str(h)[:160]}")
        benzer = []
    gorulen |= {b["kaynak"].lower() for b in benzer}
    ek = yazi_suzgeci.tekil_yayinlar([*benzer, *hazineden(arama, hafiza, gorulen, sart=sart)], ana)  # yılı olmayan ve ikinci kez gelen yayın alınmaz
    kaynaklar = [*ana, *ek, *turkiye_haritasi(urun_metni, ikinci=bagimsiz(hazine_db))]
    kaynaklar = [{"no": i, **k} for i, k in enumerate(kaynaklar, 1)]
    senaryo = turkiye_senaryosu(kaynaklar, urun_metni)
    return [*kaynaklar, {"no": len(kaynaklar) + 1, **senaryo}] if senaryo else kaynaklar
