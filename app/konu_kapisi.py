"""Konu kapısı: tarım, hayvancılık, su ürünleri ve gıdayla ilgisi olmayan yayın hafızaya araştırma diye girmesin.

Neden var (22 Aralık 2026): geniş aramalar "maliyet nasıl düşer" sorusuna endoskopi suyunu, deniz enerjisi kaplamasını, sigara
yaygınlığını ve diş kanalı yıkamasını ("irrigation") getirmişti. Bulgu kapısı (app/bulgu_kapisi.py) cümlenin bulgu olup olmadığına
bakar, konusuna bakmaz.

Kural: tarıma özgü bir sözcük (ürün, hayvan, tarım işi, zararlı) başlıkta ya da bulguda geçiyorsa yayın geçer. Hem tarımda hem başka
alanda kullanılan sözcük (irrigation, plant, soil, food, rural) tek başına yetmez, iki tanesi birlikte aranır. Başlık tıp, diş, yol,
deniz enerjisi gibi başka bir alanı anıyorsa tarıma özgü sözcüğün başlıkta olması gerekir.

Haber başlığı için kural daha çekingendir (`haber_disi`), çünkü başlıkların çoğu yabancı dildedir ve sözlük hepsini bilmez.
Yalnız üç durumda elenir: başlığın içeriği yoktur (hava durumu, yayın kurulu, düzeltme notu, tek başına tür adı); kaynağın akışı
geneldir (`config/global_sources.json` "filter": "agri_only") ve başlık tarımı anmaz; bilim kaynağının başlığı açıkça başka alanı
anar (tıp, yeni tür tanımı).

Sınavı `config/konu_sinavi.json` içindedir (elle etiketlenmiş gerçek yayınlar ve haberler); `tests/test_konu_kapisi.py` her
değişiklikte ölçer. Kapıdan kaçan başlık sınava eklenerek kapatılır.
"""
from __future__ import annotations

from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re

from app.category_map import is_agricultural, normalize

V2_KATMAN = "Veri temizleme ve doğrulama"
KOK = Path(__file__).resolve().parents[1]
SINAV = KOK / "config" / "konu_sinavi.json"
KAYNAKLAR = KOK / "config" / "global_sources.json"
EN_COK_PAY = 0.03  # 22 Aralık 2026 ölçümü: 7.312 yayının binde 6'sı konu dışı

# Tarıma özgü: biri yeter. Ürün ve hayvan adları ayrıca config/sebep_sonuc.json ile uygulanabilirlik.EK_URUNLER'den gelir.
OZGU = r"""agro\w* agri\w* (?<!wind\ )(?<!solar\ )farm(?:s|er|ers|ing|land|yard|ed|gate)? crops? cropping cropland cultivars? livestock cattle cows? dairy milking bovin\w* calf calves heifers? bulls? beef
 buffalo\w* ewes? lambs? lambing sheep ovine goats? caprine swine pigs? piglets? pork sows? poultry broilers? chicks? chickens? hens? eggs? avian ducks? geese goose quails? turkeys poults? rabbits?
 pigeons? equine mares? ruminants? rumen\w* ruminal honeybees? honey beekeep\w* royal\ jelly beehives? apicultur\w* apiar\w* pollinat\w* aquacultur\w* aquafeed\w* fish fisheries fishmeal trout salmon\w* carp tilapia
 seabass sea\ bass dicentrarchus bream shrimps? feedlots? feedstuffs? fodders? forages? silages? haylage hay pastures? grazing overgraz\w* grasslands? rangelands? herders? pastoral\w* manures? compost\w* biofertili\w* vermicompost\w* fertili[sz]\w*
 greenhouses?(?!\ gas) glasshouse\w* orchards? vineyards? grapevines? winegrapes? viticult\w* horticult\w* rootstocks? scions? grafted fruits? vegetables? berries nuts tubers? cereals? grains?(?!\ (?:boundar|size)) legum\w* pulses oilseed\w* corn squash gourds? pumpkins? mulberr\w* citrus
 groundnuts? beans? peas? pisum cowpeas? brassica\w* mango\w* papaya\w* pineapple\w* cassava yams? sugarcane coffee cocoa coconut\w* tamarind chilli ginger spices plantations? palma mustard lupins? clovers? ryegrass corylus camellia\ sinensis aloe\ vera
 weeds? weeding herbicid\w* insecticid\w* fungicid\w* pesticid\w* biopesticid\w* pests? parasitoid\w* natural\ enem\w* aphids? whitefl\w* thrips nematod\w* meloidogyne phytophthora fusarium botrytis rhizoctonia alternaria xanthomonas puccinia
 rhizobi\w* mycorrhiz\w* endophyt\w* phytopath\w* entomopath\w* agronom\w* tillage plough\w* sowing sown seedlings? germplasm landraces? (?<!energy\ )harvest\w* postharvest preharvest tractors? balers? sprayers? boom\ spray\w* knapsack irrigated drip\ irrigation deficit\ irrigation
 evapotranspiration fertigation intercropp\w* agroforest\w* mulch\w* sprinklers? cent(?:er|re)\ pivot micro\ irrigation irrigation\ (?:systems?|schedul\w*|waters?|canals?|management|efficiency|performance|ponds?|pump\w*|units?|schemes?|interval) watering\ system
 soil\ (?:loss\w*|erosion|fertility|organic|moisture|salinity|resistance|health) groundwater\ (?:depletion|use) plant\ (?:diseases?|breeding|density|densities|factor(?:y|ies)) rural\ (?:credit|employment|poverty|development|youth|households?|migration) nurser(?:y|ies) multi\ environment\w* biogas anaerobic\ digestion subsurface\ drainage land\ consolidation farmland land\ fragmentation mastitis fasciolosis gumboro litter\ (?:moisture|ammonia|depth) bedding\ material\w*
 insect\ meals? monogastric variable\ rate geographical\ indications? producer\ organi[sz]ations? micropropagation seed\ (?:systems?|security|yield|quality|treatment|rate) yield\ gaps? smallholders? peasants? slaughter\w* carcass\w* meats? cheeses?
 food\ (?:waste\w*|safety|security|loss(?:es)?|prices?|commodit\w*|supply|self|industr\w*|processing|chains?) functional\ foods? feed\ (?:quality|safety|intake|efficiency|conversion) mycotoxins? aflatoxins? endometritis
 milk yogh?urts? whey wool silkworm\w* olive\ oil flours? breads? wines? winer\w* juices?
 riego cultivos? ganad\w* leche plantacion\w* siembra sembrada pepino cunicul\w* elevage bovins? betail lait cereales landwirt\w* suinicol\w*
 tarim\w* ciftci\w* hayvancili\w* ziraat\w* zirai\w* sulama\w* gubre\w* tohum\w* hasat\w* sera(?:lar|larda|da|ci\w*)? sut(?:u|un)? sigir\w* koyun\w* keci\w* bugday\w* misir arpa pamuk\w* silaj\w* yem(?:i|in|ler|leri|lerin)? zeytin\w* meyve\w* sebze\w* yerfistig\w* pirasa"""
# Hem tarımda hem başka alanda geçer: iki ayrı sözcük birlikte aranır.
GENEL = r"""plants? soils? irrigat\w* foods? rural yields? feed(?:s|ing)? seeds? drought\w* rainfall weather groundwater cultivat\w* breeding genotypes? germinat\w* leaf leaves foliar roots? rhizospher\w*
 shelf\ life ammonia nitrogen cooperatives? producers? growers? cold\ chain dehydration drying land\ use biomass straw husks? residues? pathogens? climate\ change salinity nutrients? supply\ chain slurry diets? dietary insects?
 bitki\w* toprak\w* kirsal\w* verim\w* gida\w* kooperatif\w*"""
# Başka alan: başlıkta geçerse tarıma özgü sözcük de başlıkta olmalıdır.
BASKA = r"""endoscop\w* dental dentin\w* root\ canal\w* endodont\w* osseointegration implants? patients? surger\w* surgical hospital\w* clinical\ trial\w* cancer tumou?r\w* smoking pedestrians? crosswalks? drivers?\ visual vehicles? railway\w* asphalt bitum\w* concrete
 energy\ harvest\w* piezoelectric thin\ films? marine\ energy tidal\ (?:energy|power|turbines?) offshore wind\ (?:turbine|farm)s? photovoltaic\ (?:cell|module)s? sovereign\ debt occupational\ (?:health|injur\w*) industrial\ hygiene lithium batter(?:y|ies) hydrodeoxygenation quantum\ dots? telescop\w* spacecraft"""

# Genel akışlı kaynağın başlığında ayrıca aranan tarım sözcükleri (yabancı dil; Hindistan ve Malezya ürünleri).
HABER_OZGU = r"""landbouw\w* veeteelt\w* visserij\w* boer(?:en|derij)? gewas\w* rijst\w* oogst\w* \w*ernte\w* agrar\w* getreide\w* vieh\w* schlacht\w* \w*milch\w* schwein\w* rinder\w* kartoffel\w* \w*gemuse\w* \w*obst acker\w* dunge\w*
 coltivazion\w* zootecn\w* allevament\w* vendemmia olivicol\w* pecuari\w* cultiv\w* avicol\w* porcin\w* aftosa\w* pesca\w* sawit kelapa pekebun petani rabies zoono\w* foot\ and\ mouth hayvan\w*
 cardamom pepper turmeric sugar paddy oil\ palms? palm\ oil edible\ oil food\ (?:import|export|grain|inflation)\w* kharif rabi mandis?"""
# Türkçe haber başlığında tarıma özgü sözcükler. Son sessizi yumuşayan biçimler (pamuğun, çeltiği) ayrıca yazılır.
HABER_TR = r"""pamug\w* celtig?k?\w* hububat\w* bakliyat\w* tahil\w* yagli\ tohum\w* aricili\w* aricilar\w* ari\ yetistiric\w* arili\ kovan\w* kovan(?:i|in|lar\w*)? bal\ uretim\w* besicili\w* mera(?:lar\w*|si|nin|da)? buzagi\w* inek\w* inegi\w* danacili\w*
 karkas\w* kirmizi\ et\w* kanatli\ et\w* et\ (?:kesim|ithalat|fiyat)\w* kesim\ fiyat\w* kurbanlik\w* pirinc\ (?:fiyat|ithalat|uretim|ihracat)\w* un\ ihracat\w* pancar\w* seker\ pancar\w* tarla\w* bahceci\w* fide(?:ci\w*|ler\w*|si)? fidan(?:lar\w*|cili\w*|i|lik\w*)? bagci\w* bagbozum\w*
 balikcili\w* su\ urunler\w* alabalik\w* kultur\ balig\w* yas\ cay\w* zirai\w* pestisit\w* sap\ hastali\w* kahverengi\ kokarca\w* lisansli\ depo\w* toprak\ mahsul\w* arazi\ toplulastirma\w* cig\ sut\w* kuraklik\w* don\ (?:zarar|vurdu|riski|uyari)\w*
 ciftlig\w* destekleme\ odeme\w* gida\ (?:ihracat|ithalat)\w* beyaz\ et(?:i|in|te)? balig(?:i|in|a|ini|inda)? hamsi\w*"""
# Ürün adı olduğu halde günlük dilde başka anlama da gelen sözcükler: başlıkta üretim ya da ticaret sözcüğü de aranır.
COK_ANLAMLI = r"""cay nar dut nane tere mantar kaplica defne melisa papatya safran keten kenevir hashas kiraz bakla roka pazi sumak acur aspir dari muz kivi limon biber elma turp soya misir gul igde fig kimyon turunc kekik iskorpit rezene adacayi"""
URETIM_SOZU = re.compile(r"\b(?:uretic\w*|uretim\w*|uretti\w*|yetistir\w*|ihrac\w*|ithal\w*|hasa[dt]\w*|fiyat\w*|bahce\w*|rekolte\w*|verim\w*|zararli\w*|dikim\w*|dikil\w*|ekil\w*|ekimi\w*|tarla\w*|mahsul\w*"
                         r"|agac\w*|fide\w*|fidan\w*|tescil\w*|cografi isaret\w*|kilo\w*|ton\w*|cift[cl]\w*|dondu|don|dolu|kurakli\w*|hastalig\w*|destek\w*|prim\w*|alim\w*|gelecegi)\b")
# Ek almış ürün adı: çoğul, iyelik ve durum ekleri (domatesin, elmada, kayısılar, üzümünün, patatesten).
EK = (r"(?:l[ae]r)?(?:[iu]|[iu]n|n[iu]n|y[iu]|s[iu]|[iu]n[iu]n|s[iu]n[iu]n|s[iu]n[iu]|[iu]n[iu]|[iu]nd[ae]|s[iu]nd[ae]|y?[ae]|[iu]n[ae]|s[iu]n[ae]|[dt][ae]|[dt][ae]n|[iu]nd[ae]n|s[iu]nd[ae]n|y?l[ae]"
      r"|c[iu]|c[iu]l[iu]k\w*|c[iu]l[ae]r\w*|l[iu]k)?")
BORSA_YORUMU = r"""stocks?\ to\ watch broker\ s\ call f\ o\ tracker tech\ query sensex nifty bulls\ on real\ estate"""
# İçeriği olmayan başlık: kayıt hiçbir soruya cevap vermez.
ICERIKSIZ = r"""^(?:issue\ information|editorial\ board|cover\ (?:image|picture)|front\ matter|back\ matter|(?:table\ of\ )?contents|newsletter(?:\ \d+)?|obituary|call\ for\ papers|reviewer\ acknowledg\w*)$ ^(?:corrigendum|erratum|errata|correction|retraction)\b
 \bcorrigendum\ to\b \bclima\ hoy\ en\b \bpronostico\ del\ tiempo\b \bprevisao\ do\ tempo\b \bprognoza\ pogody\b"""
# Bilim kaynağının başlığında açıkça başka alan: tıp ve tür tanımı (taksonomi).
BASKA_YAYIN = r"""cancers? carcinom\w* leuk\w*mia lymphoma\w* melanoma\w* tumou?r\w* gliom\w* diabet\w* neuropath\w* neurodegenerat\w* neuroinflammat\w* alzheimer\w* parkinson\w* epilep\w* cardio\w* cardiac myocard\w* hypertensi\w* stroke atheroscler\w* thrombo\w*
 nephro\w* renal asthma pulmonary covid\w* sars hiv malaria dengue zika patients? surger\w* surgical dental denture\w* orthodont\w* periodont\w* pregnan\w* infants? pa?ediatric\w* adolescen\w* older\ adults elderly psychiatr\w* schizophreni\w* autism nurses? nursing hospital\w* pharmacokinetic\w*
 drug\ delivery wound\ healing bone\ regeneration osteo\w* arthrit\w* snakebite\w* venom\w* ophthalm\w* glaucoma retinopath\w* radiotherap\w* chemotherap\w* immunotherap\w* anticancer cytotoxic\w* mice rats? wistar murine
 spp?\ nov gen\ nov comb\ nov nom\ nov new\ species new\ genus lectotyp\w* neotyp\w* cretaceous jurassic triassic miocene pliocene pleistocene eocene devonian fossils? dinosaur\w* hominin\w* chiroptera primates? gorilla\w* chimpanzee\w* whales? dolphins? seabirds? penguin\w* sharks? amphibian\w*
 frogs? snakes? lizards? cephalopod\w*"""
MISIR_ULKESI = re.compile(r"\bM[ıi]s[ıi]r(?:['’`´]\w+|(?=\s+(?:[Cc]umhurbaşkan|[Dd]ışişleri|[Bb]aşbakan|[Dd]evlet|[Hh]ükûmet|[Hh]ükümet|[Oo]rdu|[Pp]olis|[Mm]illi|[Ll]ig|[Pp]iramit|[Ll]irası)))|\b[Bb]iber(?=\s+gaz)")  # "Mısır'da seçim": kesme işaretiyle ek alan ya da kurum adı izleyen ülkedir; "biber gazı" da ürün değildir
TUR_ADI = re.compile(r"^[A-Z][a-z]{3,} (?:[a-z]{4,}(?: [a-z]{4,})?)$")  # yalnız Latince tür adı: "Girella fimbriata"


def _desen(metin):
    # "\ " sözcük içi boşluktur; ayırıcı boşluk ve satır sonu seçenekleri böler.
    return re.compile(r"\b(?:" + "|".join(re.split(r"(?<!\\)\s+", metin.strip())) + r")\b")


@lru_cache(maxsize=1)
def _desenler():
    from app.uygulanabilirlik import EK_URUNLER, URUNLER
    veri = json.loads(URUNLER.read_text(encoding="utf-8"))
    adlar = {normalize(u[1]).split()[-1] for u in (*veri["urunler"], *EK_URUNLER)} | {normalize(u[0]) for u in veri["urunler"]}
    # "Fig. 3" incir değildir; "turkey" ülke adı da olduğu için ayrıca aranmaz.
    urun = r"\b(?:" + "|".join(sorted(re.escape(re.sub(r"(?<=[a-z]{3})(?:y|o)$", "", a)) for a in adlar if len(a) > 3)) + r"|figs?(?!\ ?s?\d)|tea|rye|oats?)(?:y|o|s|es|ies|oes|os)?\b"
    return re.compile(_desen(OZGU).pattern + "|" + urun), _desen(GENEL), _desen(BASKA)


def tarimsal(baslik, bulgu="", dergi="") -> bool:
    """Yayın tarım, hayvancılık, su ürünleri ya da gıda konusunda mı? Dergi adı biliniyorsa o da okunur ("Food Chemistry")."""
    ozgu, genel, baska = _desenler()
    baslik = MISIR_ULKESI.sub(" ", baslik or "")
    b, m = normalize(baslik), normalize(f"{baslik} {bulgu or ''}")
    if ozgu.search(b):
        return True
    if baska.search(b):
        return False
    d = normalize(dergi or "")
    return bool(ozgu.search(m) or ozgu.search(d) or genel.search(d)) or len(set(genel.findall(m))) >= 2


@lru_cache(maxsize=1)
def _haber_desenleri():
    icerik = "|".join(re.split(r"(?<!\\)\s+", ICERIKSIZ.strip()))
    return _desen(HABER_OZGU), _desen(BORSA_YORUMU), re.compile(icerik), _desen(BASKA_YAYIN), _desen(GENEL)


@lru_cache(maxsize=1)
def _kaynak_kaydi():
    return {k["name"]: k for k in json.loads(KAYNAKLAR.read_text(encoding="utf-8"))}


def kaynak(ad) -> dict:
    """Yayıncının kaynak kaydı (kind, filter); kayıtta yoksa boş."""
    return _kaynak_kaydi().get(ad or "", {})


def _yumusak(ad):
    """Sessiz yumuşaması: mercimek → mercimeg, kabak → kabag. Ünlüyle başlayan ekten önce geçerlidir."""
    return ad[:-1] + "g" if len(ad) > 4 and ad.endswith("k") else None


@lru_cache(maxsize=1)
def _turkce_urun():
    """Türkçe ürün adları, ek almış biçimleriyle: (tek başına yeten, üretim sözcüğü isteyen)."""
    from app.uygulanabilirlik import EK_URUNLER, URUNLER
    adlar = {normalize(u[0]) for u in (*json.loads(URUNLER.read_text(encoding="utf-8"))["urunler"], *EK_URUNLER)}
    cok = set(COK_ANLAMLI.split())
    # "taze soğan", "kuru biber" gibi adların son sözcüğü değil kendisi aranır; tek sözcüklüler ayrıca eklenir.
    def desen(liste):
        govde = [re.escape(a) for a in liste] + [re.escape(y) for a in liste if (y := _yumusak(a))]
        return re.compile(r"\b(?:" + "|".join(sorted(govde, key=len, reverse=True)) + ")" + EK + r"\b")
    return desen((adlar - cok) | {"sogan", "fasulye", "nohut", "mercimek"}), desen(cok)


def _turkce_tarim(m):
    """`m`: normalize edilmiş başlık. Türkçe ek almış ürün adı ya da tarıma özgü Türkçe haber sözcüğü."""
    ozgu, cok = _turkce_urun()
    return bool(_desen(HABER_TR).search(m) or ozgu.search(m) or (cok.search(m) and URETIM_SOZU.search(m)))


def tarim_basligi(baslik) -> bool:
    """Genel akıştaki başlık tarım haberi mi? Akış ve site haritası okuyucuları da bunu kullanır (filter: "agri_only")."""
    ek, borsa, *_ = _haber_desenleri()
    baslik = MISIR_ULKESI.sub(" ", baslik or "")
    m = normalize(baslik)
    return not borsa.search(m) and (is_agricultural(baslik) or tarimsal(baslik) or bool(ek.search(m)) or _turkce_tarim(m))


def haber_disi(baslik, kayit=None, urunlu=False) -> str | None:
    """Başlık hafızaya haber diye girmesin mi? → nedeni ya da None. `kayit`: kaynağın kaydı, `urunlu`: metinde ürün bulundu."""
    _, _, icerik, baska, genel = _haber_desenleri()
    kayit, m = kayit or {}, normalize(baslik or "")
    if icerik.search(m) or (kayit.get("kind") == "research" and TUR_ADI.match((baslik or "").strip()) and not tarimsal(baslik)):
        return "başlıkta bilgi yok"
    if kayit.get("filter") == "agri_only":
        return None if tarim_basligi(baslik) else "genel kaynağın tarım dışı haberi"
    if kayit.get("kind") in ("research", "official") and not urunlu and baska.search(m) and not genel.search(m) and not tarim_basligi(baslik):
        return "başka alanın yayını"
    return None


def konu_disi(e) -> bool:
    """Araştırma kaydı (origin "science") konu dışı mı? Editörün ve sistemin kendi kayıtlarına bakılmaz."""
    p = e["payload"]
    if e["kind"] != "research" or e["origin"] != "science" or not p.get("title"):
        return False
    bulgu = str(p.get("finding") or "")
    return not tarimsal(p["title"], "" if bulgu.lower().startswith("künye") else bulgu, p.get("venue"))


def geri_cek(db_path, gun=None) -> tuple[list, dict]:
    """Kapı kurulmadan önce girmiş konu dışı kayıtlar için "geri çekildi" sürümü. Kayıt silinmez, eski sürümü tabloda kalır.
    Pay beklenmedik ölçüde büyükse kural bozulmuş demektir: hiçbiri çekilmez, sayısı rapora yazılır."""
    from app import knowledge
    e = [x for x in knowledge.latest(db_path, ["research"]) if x["origin"] == "science"]
    dis = [x for x in e if konu_disi(x)]
    r = {"bakilan": len(e), "konu_disi": len(dis), "geri_cekilen": 0}
    if len(dis) > max(20, EN_COK_PAY * len(e)):
        return [], {**r, "durum": "durduruldu: konu dışı sayılan kayıt beklenenden çok, kural incelenmeli"}
    out = [knowledge.geri_cekme_surumu(x, "tarım dışı konu", f"başlık: {x['payload']['title'][:200]}",
                                       {"editor": "konu kapısı (otomatik)", "tarih": str(gun or date.today()), "yer": "app/konu_kapisi.py"}) for x in dis]
    return out, {**r, "geri_cekilen": len(out), "durum": "tamam"}


def sinav(dosya=SINAV) -> dict:
    """Etiketli başlıklarda ölçüm: konu dışının ne kadarı tutuluyor, tarımın ne kadarı yanlışlıkla eleniyor (yayın ve haber ayrı)."""
    v = json.loads(Path(dosya).read_text(encoding="utf-8"))
    gecer = {"yayinlar": lambda y: tarimsal(y["baslik"], y.get("bulgu"), y.get("dergi")),
             "haberler": lambda y: haber_disi(y["baslik"], kaynak(y["yayinci"])) is None}
    out = {}
    for ad, kural in gecer.items():
        dis, ic = [y for y in v[ad] if not y["tarim"]], [y for y in v[ad] if y["tarim"]]
        kacan, yanlis = [y["baslik"] for y in dis if kural(y)], [y["baslik"] for y in ic if not kural(y)]
        out[ad] = {"konu_disi": len(dis), "tarim": len(ic), "kacan": kacan, "yanlis_elenen": yanlis,
                   "yakalama": round(1 - len(kacan) / len(dis), 3), "koruma": round(1 - len(yanlis) / len(ic), 3)}
    return out
