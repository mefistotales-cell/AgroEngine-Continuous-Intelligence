"""#421 — 20 gerçek araştırma pilotu: mevcut araştırma yürütücüsüyle (`app.arastirma_yurutucu`, 13 adım) çalıştırır.

Yeni motor yoktur. 11 konu `config/arastirma_sorulari.json` içindeki mevcut sorulara bağlanır; 9 konu için soru
dosyası `reports/pilot-20/sorular/` altındadır (aynı biçim). Her pilot ayrı alt süreçte çalışır; süre ve sürecin en
yüksek belleği ölçülür. Rapor yürütücünün kaynaklı Markdown raporudur; başına pilot kartı (istenen alanlar ve başarı
durumu), sonuna Bakanlık/TAGEM OpenAlex künye eşleşmeleri eklenir (künye ≠ bulgu). Hazineye ve siteye yazmaz.

    python scripts/pilot20.py --hazine research.duckdb [--yalniz 1,5]
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "reports" / "pilot-20"
SORULAR = ROOT / "config" / "arastirma_sorulari.json"
KUNYE = ROOT / "datasets" / "bilim" / "tob_kunyeler.jsonl.gz"
ILLER = [i["ad"] for i in json.loads((ROOT / "config" / "il_merkezleri.json").read_text(encoding="utf-8"))["iller"]]

# (no, kısa ad, başlık, mevcut soru kimliği ya da yeni soru, künye anahtar kelimeleri)
PILOTLAR = [
    (1, "sut-maliyeti", "Süt maliyeti", "prototip-b-sut-ekonomisi", ["dairy", "milk", "süt"]),
    (2, "besi-yem-donusumu", "Besi yem dönüşümü", "v7-besi-ekonomisi", ["fattening", "feed conversion", "beef", "besi"]),
    (3, "yerli-soya-alternatifleri", "Yerli soya alternatifleri", "v7-yerli-yem",
     ["soybean meal", "sunflower meal", "canola", "rapeseed meal", "legume", "faba", "pea", "küspe"]),
    (4, "kucukbas-mera-ekonomisi", "Küçükbaş mera ekonomisi", {
        "id": "pilot20-kucukbas-mera",
        "soru": "Türkiye'de koyun ve keçi yetiştiriciliğinde mera kullanımı, yem maliyeti ve sıcak stresi işletme ekonomisini nasıl etkiliyor; mera ıslahı ve rotasyonlu otlatma kârlılığı artırır mı?",
        "urunler": ["sheep", "goat"], "iller": [],
        "motorlar": ["yem", "hayvancilik", "thi", "pazar", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["pasture", "rangeland", "grazing", "mera"],
        "alternatifler": [{"ad": "rotasyonlu otlatma", "anahtar_kelimeler": ["rotational grazing"]},
                          {"ad": "mera ıslahı", "anahtar_kelimeler": ["pasture improvement", "rangeland improvement"]}]},
     ["sheep", "goat", "pasture", "rangeland", "grazing", "koyun", "keçi", "mera"]),
    (5, "bugday-maliyeti", "Buğday maliyeti", "v7-bugday-dunya-maliyet", ["wheat", "buğday"]),
    (6, "cukurova-misir", "Çukurova mısır", "prototip-a-cukurova-misir", ["maize", "corn", "mısır"]),
    (7, "narenciye-karliligi", "Narenciye kârlılığı", "prototip-c-cukurova-narenciye",
     ["citrus", "orange", "mandarin", "lemon", "narenciye", "turunçgil"]),
    (8, "aycicegi", "Ayçiçeği", {
        "id": "pilot20-aycicegi",
        "soru": "Trakya ve Konya'da ayçiçeği üretiminde maliyet, verim, kuraklık ve fiyat riski nasıl; kuraklığa dayanıklı çeşit ve azaltılmış toprak işleme geliri korur mu?",
        "urunler": ["sunflower"], "iller": ["Edirne", "Tekirdağ", "Kırklareli", "Konya"],
        "motorlar": ["iklim", "don", "toprak", "su", "uretim", "ekonomi", "pazar", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["sunflower", "Helianthus"],
        "alternatifler": [{"ad": "kuraklığa dayanıklı çeşit", "anahtar_kelimeler": ["drought tolerant", "drought tolerance"]},
                          {"ad": "azaltılmış toprak işleme", "anahtar_kelimeler": ["tillage", "no-till"]}]},
     ["sunflower", "helianthus", "ayçiçeği"]),
    (9, "akilli-sulama", "Akıllı sulama", {
        "id": "pilot20-akilli-sulama",
        "soru": "Adana ve Şanlıurfa'da mısır ve pamukta akıllı sulama (sensörlü planlama, damla, kısıntılı sulama) su tüketimini ve maliyeti verim kaybı olmadan ne kadar azaltabilir?",
        "urunler": ["maize", "cotton"], "iller": ["Adana", "Şanlıurfa"],
        "motorlar": ["iklim", "toprak", "su", "uretim", "ekonomi", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["irrigation scheduling", "smart irrigation"],
        "alternatifler": [{"ad": "damla sulama", "anahtar_kelimeler": ["drip"]},
                          {"ad": "sensörlü sulama planlaması", "anahtar_kelimeler": ["soil moisture sensor", "irrigation scheduling"]},
                          {"ad": "kısıntılı sulama", "anahtar_kelimeler": ["deficit irrigation"]}]},
     ["irrigation", "drip", "deficit irrigation", "sulama", "evapotranspiration"]),
    (10, "81-il-kuraklik", "81 il kuraklık", {
        "id": "pilot20-81-il-kuraklik",
        "soru": "Türkiye'nin 81 ilinde son on yılda kuraklık sıklığı (SPEI-12), yağış normali ve buğday üretimi nasıl; hangi iller öncelikli kuraklık riski taşıyor?",
        "urunler": ["wheat"], "iller": ILLER,
        "motorlar": ["iklim", "su", "uretim"],
        "anahtar_kelimeler": ["drought", "SPEI", "kuraklık"], "alternatifler": []},
     ["drought", "kuraklık", "water stress", "spei"]),
    (11, "zirai-don", "Zirai don", {
        "id": "pilot20-zirai-don",
        "soru": "Akdeniz, İç Anadolu ve Doğu Anadolu'da zirai don riski ekim takvimiyle nasıl örtüşüyor; hangi ürün ve illerde don koruması öncelikli?",
        "urunler": ["citrus", "tomato", "maize", "wheat"], "iller": ["Adana", "Mersin", "Antalya", "Konya", "Malatya"],
        "motorlar": ["iklim", "don", "uretim", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["frost", "freeze", "don"],
        "alternatifler": [{"ad": "don koruma (rüzgâr makinesi, yağmurlama)", "anahtar_kelimeler": ["frost protection", "wind machine"]}]},
     ["frost", "freeze", "chilling", "don", "cold stress"]),
    (12, "toprak-organik-madde", "Toprak organik madde", {
        "id": "pilot20-toprak-organik-madde",
        "soru": "Türkiye'nin 81 ilinde toprak organik karbonu (SoilGrids) ne düzeyde; örtü bitkisi, azaltılmış toprak işleme ve kompost organik maddeyi artırır mı?",
        "urunler": ["wheat", "maize"], "iller": ILLER,
        "motorlar": ["toprak", "iklim", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["soil organic carbon", "soil organic matter"],
        "alternatifler": [{"ad": "örtü bitkisi", "anahtar_kelimeler": ["cover crop"]},
                          {"ad": "azaltılmış toprak işleme", "anahtar_kelimeler": ["tillage", "no-till"]},
                          {"ad": "kompost", "anahtar_kelimeler": ["compost"]}]},
     ["soil organic", "organic carbon", "organic matter", "toprak", "compost", "cover crop"]),
    (13, "ai-hastalik-teshisi", "AI hastalık teşhisi", "v7-yz-bitki-hastaligi",
     ["deep learning", "machine learning", "artificial intelligence", "image", "disease detection", "yapay zeka"]),
    (14, "tarim-robotlari", "Tarım robotları", "v7-kucuk-uretici-robot", ["robot", "autonomous", "automation", "otomasyon"]),
    (15, "uydu-dron-hassas-tarim", "Uydu/dron hassas tarım", "v7-pamuk-hassas-tarim",
     ["remote sensing", "satellite", "UAV", "drone", "Sentinel", "NDVI", "precision agriculture"]),
    (16, "patent-firsatlari", "Patent fırsatları", "v7-patent-arge-konulari", ["patent", "innovation", "inovasyon"]),
    (17, "tagem-arastirmalari", "TAGEM araştırmaları", {
        "id": "pilot20-tagem",
        "soru": "TAGEM ve bağlı araştırma enstitülerinin bilimsel yayınları hangi ürün ve konularda yoğunlaşıyor; açık erişim, lisans ve Türkiye için öncelikli araştırma açıkları neler?",
        "urunler": ["wheat", "maize", "cotton", "citrus", "dairy"], "iller": [],
        "motorlar": ["bilim", "teknoloji"],
        "anahtar_kelimeler": ["TAGEM", "Agricultural Research"], "alternatifler": []},
     None),
    (18, "ab-turkiye-destekleri", "AB/Türkiye destekleri", {
        "id": "pilot20-destekler",
        "soru": "Konya ve Adana'da buğday, mısır, pamuk ve ayçiçeğinde Türkiye tarımsal destekleri üretici gelirinin ne kadarını oluşturuyor; AB proje fonlarından (CORDIS) Türkiye ortaklı tarım projeleri hangi alanlarda?",
        "urunler": ["wheat", "maize", "cotton", "sunflower"], "iller": ["Konya", "Adana"],
        "motorlar": ["uretim", "ekonomi", "pazar", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["subsidy", "support", "destek", "CAP", "IPARD"], "alternatifler": []},
     ["subsidy", "support polic", "agricultural polic", "destek", "IPARD"]),
    (19, "hasat-sonrasi-kayip", "Hasat sonrası kayıp", {
        "id": "pilot20-hasat-sonrasi",
        "soru": "Çukurova ve Antalya'da narenciye, domates ve buğdayda hasat sonrası kayıp ne düzeyde; soğuk zincir ve modifiye atmosfer ambalaj kaybı ve maliyeti azaltır mı?",
        "urunler": ["citrus", "tomato", "wheat"], "iller": ["Adana", "Mersin", "Antalya"],
        "motorlar": ["uretim", "pazar", "bilim", "teknoloji"],
        "anahtar_kelimeler": ["postharvest", "post-harvest", "storage"],
        "alternatifler": [{"ad": "soğuk zincir / soğuk depo", "anahtar_kelimeler": ["cold storage", "cold chain"]},
                          {"ad": "modifiye atmosfer ambalaj", "anahtar_kelimeler": ["modified atmosphere"]}]},
     ["postharvest", "post-harvest", "storage", "shelf life", "depolama", "hasat sonrası"]),
    (20, "turkiye-2035-yol-haritasi", "Türkiye 2035 yol haritası", "v7-turkiye-teknoloji",
     ["technology", "innovation", "digital", "teknoloji"]),
]


# Türkiye düzeyindeki sorularda il düzeyi motorları çalıştırmak için yedi coğrafi bölgeden birer örnek il.
# Yöntem seçimidir; temsil iddiası yoktur ve raporda böyle yazılır.
BOLGE_ILLERI = ["Konya", "Adana", "İzmir", "Bursa", "Samsun", "Erzurum", "Şanlıurfa"]


def tum_motorlu(soru):
    """Sorunun kopyası: 12 motorun hepsi; il yoksa bölge örneği iller."""
    from app.arastirma_yurutucu import MOTORLAR
    s = {**soru, "motorlar": list(MOTORLAR)}
    if not s.get("iller"):
        s["iller"] = list(BOLGE_ILLERI)
        s["iller_notu"] = "Türkiye düzeyi soru; il düzeyi motorlar için yedi bölgeden örnek il (temsil iddiası yok)"
    return s


def soru_al(tanim):
    if isinstance(tanim, dict):
        return tanim
    for s in json.loads(SORULAR.read_text(encoding="utf-8"))["sorular"]:
        if s["id"] == tanim:
            return s
    raise KeyError(tanim)


CALISTIR = ("import json, resource, sys\n"
            "from app import arastirma_yurutucu as y\n"
            "rc = y.main(sys.argv[1:])\n"
            "print('BELLEK', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)\n"
            "sys.exit(rc)\n")


def calistir(soru_yolu, hedef, hazine):
    t = time.monotonic()
    r = subprocess.run([sys.executable, "-c", CALISTIR, str(soru_yolu), "--out", str(hedef), "--hazine", *hazine],
                       cwd=ROOT, capture_output=True, text=True, timeout=1800)
    sure = round(time.monotonic() - t, 1)
    m = re.search(r"BELLEK (\d+)", r.stdout)
    return {"rc": r.returncode, "sure_sn": sure, "bellek_mb": round(int(m.group(1)) / 1024, 1) if m else None,
            "hata": (r.stderr or "")[-1500:] if r.returncode not in (0, 1) else None}


def kunyeler():
    if not KUNYE.exists():
        return []
    with gzip.open(KUNYE, "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def _desen(a):
    # Kısa İngilizce kelimede iki yanlı sınır (corn ≠ Cornus); Türkçe ve uzun ifadede yalnız baş sınırı (mısırda, sütün).
    if a.isascii() and len(a) <= 5:
        return rf"\b{re.escape(a)}(?:s|es)?\b"
    return rf"\b{re.escape(a)}"


def kunye_esle(kayitlar, anahtarlar):
    desen = re.compile("|".join(_desen(a) for a in anahtarlar), re.I)
    # Tarım dışı anlamdaki eşleşmeler (yazılım robotu, RPA) metinden çıkarılır.
    haric = re.compile(r"robotic process automation", re.I)
    return [k for k in kayitlar if desen.search(haric.sub("", " ".join([k.get("baslik") or ""] + (k.get("konular") or []))))]


def _kunye_satiri(k):
    lis = k.get("lisans") or "belirtilmemiş"
    bag = f"https://doi.org/{k['doi']}" if k.get("doi") else f"https://openalex.org/{k['openalex']}"
    return f"| {k.get('yil')} | {(k.get('baslik') or '').replace('|', '/')[:140]} | {(k.get('dergi') or '—').replace('|', '/')[:50]} | {lis} | {bag} |"


def kunye_bolumu(esler, toplam):
    acik = [k for k in esler if k.get("acik_erisim")]
    yil = [k for k in esler if (k.get("yil") or 0) >= 2010]
    sat = ["## Bakanlık/TAGEM yayınları (OpenAlex künyesi; künye ≠ bulgu)", "",
           f"Bakanlık ve bağlı kuruluş künye listesinde ({toplam} benzersiz yayın, `datasets/bilim/tob_kunyeler.jsonl.gz`) "
           f"başlık ya da konu eşleşmesi: **{len(esler)}** yayın; 2010 sonrası {len(yil)}, açık erişim {len(acik)}. "
           "Bu yayınların bulgu metni bu raporda okunmadı; sayılar yalnız künye sayımıdır.", ""]
    if esler:
        sat += ["En yeni 10 yayın:", "", "| Yıl | Başlık | Dergi | Lisans | Bağlantı |", "|---|---|---|---|---|"]
        sat += [_kunye_satiri(k) for k in sorted(esler, key=lambda k: (-(k.get("yil") or 0), k.get("openalex") or ""))[:10]]
    return "\n".join(sat) + "\n"


def tagem_bolumu(kayitlar):
    cfg = json.loads((ROOT / "config" / "tob_openalex.json").read_text(encoding="utf-8"))
    kurum = {k["openalex"]: k for k in cfg["kurumlar"] if k.get("grup") == "tagem"}
    tagem = [k for k in kayitlar if set(k.get("kurumlar") or []) & set(kurum)]
    say = Counter(i for k in tagem for i in (k.get("kurumlar") or []) if i in kurum)
    sat = ["## TAGEM yayın analizi (OpenAlex künyesi, `scripts/tob_openalex.py` → `config/tob_openalex.json`)", "",
           f"TAGEM grubundaki {len(kurum)} OpenAlex kurumunun benzersiz yayını: **{len(tagem)}** "
           f"(Bakanlık ve bağlı kuruluşların tümü: {len(kayitlar)}). Künye sayımıdır; bulgu metni okunmadı.", "",
           "| Kurum | OpenAlex | Künyede yayın |", "|---|---|---|"]
    sat += [f"| {kurum[i]['ad']} | {i} | {n} |" for i, n in say.most_common()]
    konu = Counter(c for k in tagem for c in (k.get("konular") or [])[:1])
    yil = Counter((k.get("yil") or 0) // 5 * 5 for k in tagem if k.get("yil"))
    lis = Counter("CC lisanslı" if str(k.get("lisans") or "").startswith("cc") else
                  ("açık erişim, CC dışı/lisans belirtilmemiş (yalnız bilgi)" if k.get("acik_erisim") else "kapalı (yalnız künye ve özet)")
                  for k in tagem)
    pdf = sum(1 for k in tagem if k.get("acik_erisim") and k.get("pdf"))
    sat += ["", "Ana konu (OpenAlex birincil konu), ilk 15:", "", "| Konu | Yayın |", "|---|---|"]
    sat += [f"| {k} | {v} |" for k, v in konu.most_common(15)]
    sat += ["", "Beş yıllık dönem:", "", "| Dönem | Yayın |", "|---|---|"]
    sat += [f"| {y}-{y + 4} | {v} |" for y, v in sorted(yil.items()) if y >= 1980]
    sat += ["", "Erişim ve lisans:", "", "| Durum | Yayın |", "|---|---|"] + [f"| {k} | {v} |" for k, v in lis.most_common()]
    sat += ["", f"Açık PDF adresi olan: {pdf}. Bunlar sunucuda `tob_belge` kuyruğundadır (CC önce, döngü başına 4 belge).",
            "", "En yeni 10 yayın:", "", "| Yıl | Başlık | Dergi | Lisans | Bağlantı |", "|---|---|---|---|---|"]
    sat += [_kunye_satiri(k) for k in sorted(tagem, key=lambda k: (-(k.get("yil") or 0), k.get("openalex") or ""))[:10]]
    return "\n".join(sat) + "\n"


# Bakanlık künyesinde eşleşmesi az (<15) olan konularda Türkiye adresli OpenAlex aramasıyla aday tamamlanır.
EK_ARAMA = {
    13: "plant disease detection deep learning", 14: "agricultural robot", 15: "remote sensing UAV precision agriculture",
    16: "agricultural innovation patent", 18: "agricultural support policy farmers", 20: "agricultural technology adoption Turkey",
    3: "soybean meal replacement ruminant feed", 4: "sheep goat pasture grazing", 11: "frost damage fruit",
    12: "soil organic carbon tillage", 19: "postharvest quality storage fruit",
}


def ek_arama(ifade, sayi=30):
    import urllib.parse
    from app import tob_belge as tb
    import urllib.request
    q = urllib.parse.urlencode({"search": ifade, "per_page": sayi,
                                "filter": "authorships.countries:tr,has_abstract:true,publication_year:2015-2026,type:article",
                                "select": "id,doi,title,publication_year,primary_location,open_access,best_oa_location"}, safe=":,")
    req = urllib.request.Request("https://api.openalex.org/works?" + q, headers={"User-Agent": tb.AJAN, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        isler = json.loads(r.read()).get("results", [])
    return [{"openalex": str(w["id"]).rsplit("/", 1)[-1], "doi": (w.get("doi") or "").replace("https://doi.org/", "") or None,
             "baslik": w.get("title") or "", "yil": w.get("publication_year"),
             "dergi": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
             "lisans": (w.get("best_oa_location") or {}).get("license"), "acik_erisim": bool((w.get("open_access") or {}).get("is_oa")),
             "kurumlar": [], "kaynak": "openalex_tr_arama"} for w in isler]


BULGU_ALANLARI = ("verim", "ekonomik", "girdiler", "anlamlilik", "uygulanabilirlik")
SAYI = re.compile(r"\d")


def ozet_bulgulari(secilen, getir=None):
    """Seçilen künyelerin OpenAlex özetlerinden `tob_belge.alanlar` ile bulgu alanları. Özet metni saklanmaz; yalnız
    en çok 300 karakterlik alıntı, alan adı ve künye bağlantısı döner. Ağ hatasında boş liste ve hata metni."""
    from app import tob_belge as tb
    from app import tob_envanter as te
    if not secilen:
        return [], None
    try:
        ozet = tb.openalex_ozetleri([k["openalex"] for k in secilen], getir)
    except Exception as e:  # noqa: BLE001
        return [], f"OpenAlex özetleri alınamadı: {str(e)[:150]}"
    c = te.yapilandirma()
    cfg = tb._cfg(c)
    out = []
    for k in secilen:
        metin = ozet.get(k["openalex"])
        if not metin:
            continue
        bag = f"https://doi.org/{k['doi']}" if k.get("doi") else f"https://openalex.org/{k['openalex']}"
        bl = [{"kind": "heading", "text": k.get("baslik") or "", "page": None}, {"kind": "heading", "text": "Özet", "page": None},
              {"kind": "text", "text": metin, "page": None}]
        al = tb.alanlar(bl, [], cfg, {"url": bag, "il": None, "kurum": None}, c["urun_sozlugu"], [], {}, c.get("konu_sozlugu"))
        bulgu = [(a, x["metin"][:300]) for a in BULGU_ALANLARI for x in (al.get(a) or [])
                 if isinstance(x, dict) and x.get("metin") and SAYI.search(x["metin"])]
        out.append({"kunye": k, "baglanti": bag, "amac": [x["metin"][:300] for x in (al.get("amac") or [])[:1] if isinstance(x, dict)],
                    "bulgular": bulgu[:4]})
    return out, None


def bulgu_bolumu(sonuc, secilen_n, hata):
    sayili = [r for r in sonuc if r["bulgular"]]
    sat = ["## Okunan bilimsel bulgular (OpenAlex özetleri; kısa alıntı, özet metni saklanmadı)", "",
           f"Künye eşleşmelerinden en yeni yayınlar (eşleşme azsa Türkiye adresli OpenAlex aramasıyla tamamlanır; "
           f"`kaynak: openalex_tr_arama`) — toplam {secilen_n} yayın seçildi; özeti olan {len(sonuc)}, sayısal bulgu çıkan **{len(sayili)}**. "
           "Alıntılar yayın özetindendir (tam metin değil); sayfa bilgisi özet için yoktur. Bulgular doğrulama adayıdır, "
           "editör doğrulaması yapılmadı; Türkiye koşuluna aktarımı saha kanıtı ister."]
    if hata:
        sat += ["", f"**Uyarı:** {hata}"]
    for r in sayili:
        k = r["kunye"]
        ek = " · Türkiye adresli arama" if k.get("kaynak") == "openalex_tr_arama" else ""
        sat += ["", f"- **{(k.get('baslik') or '')[:160]}** ({k.get('yil')}, {k.get('dergi') or '—'}; lisans: {k.get('lisans') or 'belirtilmemiş'}{ek}) — {r['baglanti']}"]
        sat += [f"  - {a}: “{m}”" for a, m in r["bulgular"]]
    return "\n".join(sat) + "\n", len(sayili)


MALIYET = OUT / "maliyet_kaynaklari.json"
# Maliyet yayınlarının konuya uygunluğu: başlık ya da alıntıda ürün/konu terimi geçmeli.
MALIYET_KONU = {
    1: r"\bsüt|\bmilk|dairy", 2: r"\bbesi|fattening|\bbeef|canlı ağırlık|live ?weight|feedlot", 3: r"soya|soybean|\byem|\bfeed|küspe|\bmeal",
    4: r"koyun|keçi|küçükbaş|\bsheep|\bgoat", 5: r"buğday|\bwheat", 6: r"mısır|\bmaize|\bcorn\b",
    7: r"turunçgil|narenciye|portakal|mandalina|limon|greyfurt|citrus|orange|mandarin|lemon|grapefruit",
    8: r"ayçiçeği|sunflower", 14: r"robot|otomasyon|automation|mekanizasyon|mechaniz|traktör|tractor|harvester|biçerdöver|\bmachine|makine",
    15: r"precision|hassas|drone|\bUAV|insansız|remote sensing|uzaktan algılama|variable rate|değişken oranlı", 9: r"sulama|irrigation", 18: r"destek|support|subsid", 19: r"hasat sonrası|postharvest|post-harvest|kayıp|loss",
}


def maliyet_kaynaklari(no):
    if not MALIYET.exists() or no not in MALIYET_KONU:
        return []
    d = json.loads(MALIYET.read_text(encoding="utf-8"))["pilotlar"].get(str(no), [])
    konu = re.compile(MALIYET_KONU[no], re.I)
    out = [k for k in d if "degerler" in k and konu.search(k["baslik"] + " " + " ".join(v["alinti"] for v in k["degerler"]))]
    return sorted(out, key=lambda k: (-(k.get("yil") or 0), k["openalex"]))


def maliyet_bolumu(kayitlar):
    sat = ["## Kaynaklı maliyet ve kârlılık değerleri (Türkiye adresli yayınlar, OpenAlex özeti; kısa alıntı)", "",
           f"Konuya uyan **{len(kayitlar)}** yayında birimli maliyet/gelir/kâr değeri bulundu (`scripts/pilot20_maliyet.py`). "
           "Değerler yayının kendi yılı, yeri ve yöntemiyle geçerlidir; birbirleriyle ya da bugünkü fiyatlarla toplanmaz, "
           "AgroEngine hesabı değildir ve editör doğrulaması bekler. Yıl farkı olan değerler güncel maliyet sayılmaz."]
    for k in kayitlar[:10]:
        bag = f"https://doi.org/{k['doi']}" if k.get("doi") else f"https://openalex.org/{k['openalex']}"
        sat += ["", f"- **{k['baslik'][:160]}** ({k.get('yil')}, {k.get('dergi') or '—'}; lisans: {k.get('lisans') or 'belirtilmemiş'}) — {bag}"]
        sat += [f"  - “{v['alinti']}”" for v in k["degerler"][:2]]
    return "\n".join(sat) + "\n"


# Sorusu maliyet ya da kârlılık olan pilotlar: "tamamlandı" için ekonomik hesap şarttır.
EKONOMIK = {1, 2, 4, 5, 6, 7, 8, 9, 18, 19}


def kart(no, baslik, soru, k, olcum, tob_n, ek_pdf=0, okunan=0, maliyet=()):
    s = k["sonuc"]
    adim = {a["adim"]: a["durum"] for a in k["adimlar"]}
    mot = s.get("motorlar") or {}
    mot_durum = {m: (v.get("durum") if isinstance(v, dict) else None) for m, v in (k.get("motor_gunlugu") or {}).items()} \
        if isinstance(k.get("motor_gunlugu"), dict) else {}
    if not mot_durum:
        mot_durum = {g.get("motor"): g.get("durum") for g in (k.get("motor_gunlugu") or []) if isinstance(g, dict)}
    kaynak = (s.get("kaynaklar") or {}).get("kaynaklar") or []
    doi = sorted({x["url"] for x in kaynak if "doi.org" in (x.get("url") or "")})
    eks = (s.get("eksikler") or {}).get("eksikler") or []
    eko = (s.get("ekonomi") or {}).get("sonuclar") or {}
    eko_h = [a for a, v in eko.items() if isinstance(v, dict) and v.get("hesaplandi")]
    eko_n = sorted({n for v in eko.values() if isinstance(v, dict) for n in (v.get("neden") or [])})
    bil = s.get("bilim") or {}
    tr = s.get("turkiye") or {}
    alt = (s.get("alternatif") or {}).get("alternatifler") or []
    okunmus = sum(a.get("okunmus_bulgu") or 0 for a in alt) + okunan
    adimlar_tamam = all(v in ("tamam", "kismi") for v in adim.values())
    veri = [m for m in mot if mot.get(m)]
    eksik_kalem = []
    guncel_maliyet = [m for m in maliyet if (m.get("yil") or 0) >= 2020]
    # Tüm motorlar çalıştığında ekonomi motoru her pilotta vardır; ekonomik değer yalnız sorusu maliyet/kârlılık olanda şarttır.
    if no in EKONOMIK and not eko_h and not guncel_maliyet:
        eksik_kalem.append("ekonomik hesap yapılamadı (" + "; ".join(eko_n[:3]) + ")" if eko_n else
                           "ekonomik hesap yapılamadı (maliyet kalemi kataloğu ve kaynaklı kullanım miktarı yok)")
    if not okunmus and not bil.get("okunmus_bulgu"):
        eksik_kalem.append("okunmuş sayısal bilimsel bulgu yok (künye var; özetlerde sayısal bulgu çıkmadı)")
    if not adimlar_tamam:
        eksik_kalem.append("yürütücü adımı başarısız: " + ", ".join(a for a, v in adim.items() if v not in ("tamam", "kismi")))
    if not adimlar_tamam:
        durum = "tamamlanmadı"
    elif eksik_kalem:
        durum = "kısmi"
    else:
        durum = "tamamlandı"
    sat = [f"# Pilot {no:02d} — {baslik}", "",
           f"**Soru:** {soru['soru']}", "",
           "| Alan | Değer |", "|---|---|",
           f"| Başarı durumu | **{durum}**" + (f" — {'; '.join(eksik_kalem)}" if eksik_kalem else "") + " |",
           f"| Görev | `{k['gorev_id']}` |",
           f"| İller | {', '.join(soru.get('iller') or []) if len(soru.get('iller') or []) <= 10 else str(len(soru['iller'])) + ' il'}"
           f"{' — ' + soru['iller_notu'] if soru.get('iller_notu') else ''} |",
           "| Yöntem | `app.arastirma_yurutucu` 13 adım (çerçeve → hafıza adayları); ortak hazine (`research.duckdb`, data dalı) salt okunur tarandı |",
           "| Motorlar | " + ", ".join(f"{m} ({mot_durum.get(m) or '—'})" for m in soru["motorlar"]) + " |",
           f"| Kaynak | {len(kaynak)} izlenebilir kaynak (adres + SHA-256), {len(doi)} DOI; Bakanlık/TAGEM künye eşleşmesi {tob_n if tob_n is not None else '—'} |",
           f"| Veri | {', '.join(veri) or 'yok'} motorlarından bulgu |",
           f"| Ekonomik hesap | {('yayınlanmış kaynaklı değer: ' + str(len(maliyet)) + ' yayın, 2020 sonrası ' + str(len(guncel_maliyet)) + ' (aşağıda; yayının kendi yılı ve yeri). AgroEngine hesabı: ') if maliyet else ''}{'hesaplandı: ' + ', '.join(eko_h) if eko_h else ('yapılmadı — ' + '; '.join(eko_n[:4]) if eko_n else ('soru kapsamında ekonomi motoru yok' if 'ekonomi' not in soru['motorlar'] else 'yapılmadı'))} |",
           f"| Bilimsel kanıt | hazine: eşleşen kayıt {bil.get('kayit', 0)}, düzey {bil.get('duzey', {})} ({bil.get('sonuc', '—')}); "
           f"OpenAlex özetlerinden sayısal bulgu çıkan yayın: {okunan} |",
           f"| Türkiye uyarlaması | öneri: {tr.get('recommendation', '—')}; eksik etkenler: {', '.join(tr.get('missing') or []) or '—'} |",
           f"| Eksikler | {len(eks)} (ayrıntı aşağıda) |",
           f"| İşlenen PDF | {ek_pdf} (bu çalıştırma PDF indirmez; PDF işleme sunucuda `tob_belge` adımındadır) |",
           f"| Süre / RAM | {olcum['sure_sn']} sn / {olcum['bellek_mb']} MB (en yüksek, alt süreç) |",
           "| Yayın | yok (iç analiz; publish_enabled false) |", "", "---", ""]
    return "\n".join(sat), durum, {"kaynak": len(kaynak), "doi": len(doi), "eksik": len(eks), "ekonomi": bool(eko_h),
                                   "okunmus_bulgu": okunmus, "ozet_bulgulu_yayin": okunan, "maliyet_yayini": len(maliyet),
                                   "maliyet_yayini_2020": len([m for m in maliyet if (m.get("yil") or 0) >= 2020]), "bilim_kayit": bil.get("kayit", 0)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hazine", nargs="*", default=[])
    ap.add_argument("--yalniz", default="")
    ap.add_argument("--tum-motor", dest="tum_motor", action=argparse.BooleanOptionalAction, default=True,
                    help="12 motorun hepsini çalıştır (varsayılan)")
    ap.add_argument("--ozet", type=int, default=40, help="pilot başına OpenAlex özeti okunacak en yeni künye sayısı (0: ağ yok)")
    a = ap.parse_args(argv)
    yalniz = {int(x) for x in a.yalniz.split(",") if x}
    (OUT / "sorular").mkdir(parents=True, exist_ok=True)
    tum = kunyeler()
    ozet = []
    baslangic = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for no, kisa, baslik, tanim, anahtar in PILOTLAR:
        if yalniz and no not in yalniz:
            continue
        soru = soru_al(tanim)
        if a.tum_motor:
            soru = tum_motorlu(soru)
        if isinstance(tanim, dict):
            soru_yolu = OUT / "sorular" / f"{no:02d}-{kisa}.json"
            soru_yolu.write_text(json.dumps(soru, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        else:
            soru_yolu = OUT / "sorular" / f"{no:02d}-{kisa}.json"
            soru_yolu.write_text(json.dumps(soru, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        hedef = OUT / f"{no:02d}-{kisa}"
        hedef.mkdir(parents=True, exist_ok=True)
        olcum = calistir(soru_yolu, hedef, a.hazine)
        kp = hedef / "kayit.json"
        if not kp.exists():
            (hedef / "rapor.md").write_text(f"# Pilot {no:02d} — {baslik}\n\n**Başarı durumu: tamamlanmadı.** Yürütücü çıktı "
                                            f"üretmedi (çıkış kodu {olcum['rc']}).\n\n```\n{olcum['hata']}\n```\n", encoding="utf-8")
            ozet.append({"no": no, "baslik": baslik, "durum": "tamamlanmadı", **olcum})
            continue
        k = json.loads(kp.read_text(encoding="utf-8"))
        esler = kunye_esle(tum, anahtar) if anahtar else None
        aday = esler if esler is not None else [x for x in tum if "tagem" in json.dumps(x.get("kurumlar"))] or tum
        if no == 17:
            tg = {x["openalex"] for x in json.loads((ROOT / "config" / "tob_openalex.json").read_text(encoding="utf-8"))["kurumlar"]
                  if x.get("grup") == "tagem"}
            aday = [x for x in tum if set(x.get("kurumlar") or []) & tg]
        secilen = sorted([x for x in aday if not x.get("geri_cekildi")],
                         key=lambda x: (-(x.get("yil") or 0), x.get("openalex") or ""))[:a.ozet]
        if a.ozet and no in EK_ARAMA and len(secilen) < 15:
            time.sleep(1)
            try:
                gor = {x["openalex"] for x in secilen}
                secilen += [x for x in ek_arama(EK_ARAMA[no]) if x["openalex"] not in gor][:a.ozet - len(secilen)]
            except Exception as e:  # noqa: BLE001
                print(f"{no:02d} ek arama hatası: {str(e)[:120]}", flush=True)
        if no > 1 and a.ozet:
            time.sleep(1)
        sonuc, hata = ozet_bulgulari(secilen) if a.ozet else ([], None)
        bolum, sayili = bulgu_bolumu(sonuc, len(secilen), hata)
        mk = maliyet_kaynaklari(no)
        ust, durum, say = kart(no, baslik, soru, k, olcum, len(esler) if esler is not None else len(tum), okunan=sayili, maliyet=mk)
        govde = (hedef / "rapor.md").read_text(encoding="utf-8")
        ek = tagem_bolumu(tum) if no == 17 else (kunye_bolumu(esler, len(tum)) if esler is not None else "")
        mb = (maliyet_bolumu(mk) + "\n") if no in MALIYET_KONU else ""
        (hedef / "rapor.md").write_text(ust + govde.rstrip() + "\n\n" + mb + bolum + "\n" + ek, encoding="utf-8")
        ozet.append({"no": no, "baslik": baslik, "durum": durum, **olcum, **say, "gorev_id": k["gorev_id"],
                     "tob_kunye": len(esler) if esler is not None else len(tum)})
        print(f"{no:02d} {baslik}: {durum} ({olcum['sure_sn']} sn, {olcum['bellek_mb']} MB)", flush=True)
    oz = OUT / "ozet.json"
    if yalniz and oz.exists():  # kısmi yeniden çalıştırma: öteki pilotların kaydı korunur
        eski = json.loads(oz.read_text(encoding="utf-8"))
        ozet = sorted([x for x in eski["pilotlar"] if x["no"] not in yalniz] + ozet, key=lambda x: x["no"])
        baslangic = eski["baslangic"]
    oz.write_text(json.dumps({"baslangic": baslangic, "pilotlar": ozet}, ensure_ascii=False, indent=1) + "\n",
                                   encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
