"""KRO 1. parça: alan bazlı eksik bilgi dedektörü (Knowledge Recovery & Research Orchestrator).

Yeni bir motor ya da servis değildir. Ortak sınıflandırma hizmetinin (`app.ortak_sinif`) kararını ve hazırladığı
kaydı okur, kaydın 14 alanını tek tek denetler ve araştırılabilir eksikleri mevcut araştırma görev kuyruğuna
(`app.arastirma_kuyrugu.uret`) üçüncü görev kaynağı olarak verir. Kuyruk zaten tekil kimlik, kilit (kira), yeniden
deneme, geçmiş ve deneyim belleği taşır; burada tekrarlanmaz.

Kurallar:
  - Deterministik: ağ, yapay zekâ ve tahmin yok. Eksik alan doldurulmaz; yalnız işaretlenir ve görev tanımı olur.
  - Her alan için tek durum: `var`, `yok` ya da `uygulanmaz`. Bir alanın eksikliği kaydı başarısız saymaz.
    Ekonomik, teknik ve bilimsel alanlar yalnız ilgili motorun kayıtlarında aranır (`uygulanmaz` ayrı sayılır).
  - Sınıflandırma ve motor ataması eksikleri araştırma görevi olmaz: onları ortak sınıflandırmanın yapay zekâ ve
    inceleme kuyruğu zaten taşır (çift görev açılmaz). Başlığı olmayan kayıt editör incelemesine gider.
  - Görev kimliği (kayıt kimliği, alan) özetidir: aynı eksik ikinci görev açmaz. Kayıt kimliği haber kimliği
    (identity) varsa odur; aynı haberin tekrar sürümleri tek görev üretir.
  - Hazine salt okunur açılır; kuyruk ayrı SQLite dosyasıdır ve üretim yollarına yazılmaz.

    python -m app.eksik_dedektoru tara --db HAZINE.duckdb --cikti DIZIN [--kuyruk KUYRUK.sqlite] [--en-cok 500]
"""
import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

from app import ortak_sinif as o

V2_KATMAN = "Ortak orchestrator"  # motor envanteri (V2 §12) katmanı

# Talimat §3: denetlenen alanlar ve eksikse yazılan neden kodu (sıra raporda korunur).
ALANLAR = (
    ("baslik", "baslik_yok"),
    ("ozet", "ozet_yok"),
    ("icerik", "icerik_yok"),
    ("kaynak_adi", "kaynak_yok"),
    ("kaynak_adresi", "kaynak_adresi_yok"),
    ("yayin_tarihi", "tarih_yok"),
    ("cografi_kapsam", "cografya_yok"),
    ("urun_sektor", "urun_yok"),
    ("bilimsel_dayanak", "bilimsel_kanit_yok"),
    ("ekonomik_veri", "ekonomik_veri_yok"),
    ("teknik_veri", "teknik_bilgi_yok"),
    ("siniflandirma", "sinif_kurali_yok"),
    ("motor_atamasi", "motor_atamasi_yok"),
    ("kaynak_dogrulama", "kaynak_dogrulama_yok"),
)
NEDEN = dict(ALANLAR)
DURUMLAR = ("var", "yok", "uygulanmaz")

# Payload alan adlarında coğrafya ve ürün/sektör karşılığı (değer değil, alanın kendisi aranır).
COGRAFYA_ANAHTAR = ("il", "ilce", "ulke", "country", "region", "bolge", "location", "konum", "province", "geo", "area")
URUN_ANAHTAR = ("urun", "commodity", "crop", "product", "item", "sector", "sektor", "species", "tur_adi", "hayvan")
EKONOMIK_ANAHTAR = ("fiyat", "price", "deger", "value", "amount", "tutar", "maliyet", "cost")
# Metinde sayı + birim desenleri. Bulunmazsa "yok" değil "desen bulunamadı" anlamındadır; gerekçede yazılır.
SAYI = r"\d[\d.,]*"
EKONOMIK_DESEN = re.compile(rf"(?:{SAYI}\s*(?:tl|try|usd|eur|dolar|avro|euro|percent)\b|{SAYI}\s*(?:₺|\$|€|%)|"
                            rf"(?:₺|\$|€|%)\s*{SAYI}|yüzde\s*{SAYI})", re.I)
TEKNIK_DESEN = re.compile(rf"{SAYI}\s*(?:kg/da|kg/ha|l/da|l/ha|t/ha|ton/ha|kw|kwh|mw|ppm|mg/l|mg/kg|°c|ds/m|"
                          rf"mm|cm|dekar|da|ha|kg|ton|litre|lt)\b", re.I)
# "unverified" henüz denetlenmemiş demektir (doğrulama yok); doğrulanamadı yalnız çelişki ya da red durumudur.
DOGRULANDI = ("verified", "dogrulandi", "doğrulandı", "corroborated", "validated", "confirmed", "resmi_kaynak",
              "birincil_kaynakta_okundu", "otomatik_kontrol_gecti", "dogrulandı")
DOGRULANAMADI = ("dogrulanamadi", "doğrulanamadı", "conflict", "celiskili", "çelişkili", "rejected", "reddedildi")
# Ham payload'da kaynak adı, adresi ve yayın tarihi için tabloya özgü alan adları (ortak_sinif eşlemesine ek; salt okunur).
KAYNAK_ADI_ANAHTAR = ("publisher", "institution", "koken_id", "citation", "origins", "publishers", "venue", "provider")
KAYNAK_ADRES_ANAHTAR = ("kaynak_url", "source_url", "sources", "url", "link", "doi")
TARIH_ANAHTAR = ("yayin_tarihi", "published", "date", "tarih", "publication_date")
# knowledge_entries türleri: metin kayıtları özet/içerik taşır; yapısal kayıtlar (ölçüm, değer) taşımaz;
# işlem kayıtları (kaynak güvenilirlik ölçümü, editör düzeltmesi, öneri sonucu) eksik denetimine girmez.
YAPISAL_TURLER = {"feed_nutrient", "institutional_gap", "market_price", "gap_closure"}
ISLEM_TURLERI = {"source_reliability", "editor_correction", "recommendation_outcome"}
VERI_UYGULANMAZ_TUM = {"baslik", "ozet", "icerik", "bilimsel_dayanak", "teknik_veri"}

# Alan → uygulanabilirlik: yalnız bu motorların (birincil ya da yardımcı) kayıtlarında aranır.
MOTORA_BAGLI = {"ekonomik_veri": {"ekonomik_veri"}, "teknik_veri": {"agtech_arastirma"},
                "bilimsel_dayanak": {"agtech_arastirma", "hayvancilik_arastirmasi"}}


# Talimat §5: uzmanlık alanı ↔ mevcut beş motor. Kaynak doğrulama bileşeni `app.cross_verify`dir.
MOTOR_UZMANLIK = {"ortak_muhakeme": "tarim", "bolgesel_urun_takvimleri": "tarim", "hayvancilik_arastirmasi": "hayvancilik",
                  "ekonomik_veri": "ekonomi", "agtech_arastirma": "teknoloji"}
# Araştırma görevine dönüşen eksikler: araştırma kuyruğu konusu, öncelik, yöntem ve önerilen kaynak türleri (§4, §6).
ARASTIRMA = {
    "ozet": ("bilim", "P1", "orijinal kaynağı oku; özet kaynak metinden alınır", ["orijinal_kaynak"]),
    "icerik": ("bilim", "P1", "orijinal kaynağı oku; içerik kaynak metinden alınır", ["orijinal_kaynak"]),
    "kaynak_adi": ("bilim", "P1", "kaydın yayıncısını bul", ["orijinal_kaynak", "doi_kaydi"]),
    "kaynak_adresi": ("bilim", "P1", "kaydın kaynak adresini ya da DOI'sini bul", ["orijinal_kaynak", "doi_kaydi"]),
    "yayin_tarihi": ("bilim", "P2", "yayın tarihini kaynaktan doğrula", ["orijinal_kaynak"]),
    "cografi_kapsam": ("bilim", "P3", "kaydın coğrafi kapsamını kaynaktan belirle", ["orijinal_kaynak"]),
    "urun_sektor": ("uretim", "P3", "kaydın ürün ya da sektörünü kaynaktan belirle", ["orijinal_kaynak"]),
    "bilimsel_dayanak": ("bilim", "P2", "hakemli yayın ve araştırma kurumu kaydı ara",
                         ["hakemli_dergi", "doi_kaydi", "universite", "arastirma_enstitusu"]),
    "ekonomik_veri": ("ekonomi", "P1", "resmi istatistik ve piyasa verisi ara",
                      ["tuik", "bakanlik", "fao", "dunya_bankasi", "oecd", "avrupa_komisyonu"]),
    "teknik_veri": ("teknoloji", "P2", "teknik doküman, üretici belgesi ve uygulama örneği ara",
                    ["uretici_belgesi", "teknik_dokuman", "arastirma_enstitusu"]),
    "kaynak_dogrulama": ("bilim", "P2", "iddiayı bağımsız ikinci yayıncıda ara (çapraz doğrulama)",
                         ["bagimsiz_yayinci", "resmi_kaynak"]),
}
# Araştırma görevi olmayanlar ve gittikleri yer (çift görev açılmaz).
YONLENDIRME = {"baslik": "editor_incelemesi", "siniflandirma": "ortak_sinif_ai_ve_inceleme_kuyrugu",
               "motor_atamasi": "ortak_sinif_ai_ve_inceleme_kuyrugu"}
# Veri tablosu satırının doğrulaması satır başına araştırma değil, çapraz doğrulamadır (app.cross_verify).
VERI_YONLENDIRME = {"kaynak_dogrulama": "cross_verify"}


def _url_mu(v):
    return isinstance(v, str) and v.strip().lower().startswith(("http://", "https://", "doi:", "10."))


def _dolu(d, adlar):
    return next((d[a] for a in adlar if d.get(a) not in (None, "", [], {})), None)


def _metin(kayit):
    return " ".join((kayit.get("baslik") or "", kayit.get("aciklama") or "", (kayit.get("icerik") or "")[:4000],
                     kayit.get("tablo_metni") or ""))


# ortak_sinif.kayit_hazirla alan_ozeti'ni kurarken dışarıda bıraktığı anahtarlar (aynı sözleşme).
ALAN_OZETI_DISI = frozenset({"digest", "sha256", "first_seen", "seen_at", "_metin_alanlari", "eski", "anahtar"})


def _anahtar_var(d, adlar):
    """Ham payload'da (ortak_sinif.payload_coz çıktısı) adlardan biri alan adı olarak var mı?

    Eskiden ortak_sinif'in alan_ozeti'ne bakılırdı; main'de alan_ozeti haber kimliği olmayan kayıtlarda boş ({})
    bırakıldığı için kimliksiz kayıtlarda coğrafya/ürün/ekonomik alanlar yanlışlıkla "yok" sayılıyordu.
    Alan kümesi alan_ozeti ile aynıdır: payload_coz birleşik sözlüğü, ALAN_OZETI_DISI hariç; değer boş olsa da
    alanın kendisi sayılır."""
    return any(a in adlar or a.split("_")[0] in adlar for a in (d or {}) if a not in ALAN_OZETI_DISI)


def kayit_turu(karar):
    """metin | veri (tablo satırı) | yapisal (knowledge_entries ölçüm/değer) | islem | kapsam_disi."""
    if karar.get("durum") == "kapsam_disi":
        return "kapsam_disi"
    if karar.get("yontem") == "tablo_sozlesmesi":
        return "veri"
    tur = str(karar.get("tur") or "")
    if tur in ISLEM_TURLERI:
        return "islem"
    if tur in YAPISAL_TURLER:
        return "yapisal"
    return "metin"


def alan_durumlari(karar, kayit, d=None):
    """{alan: (durum, ayrıntı)}. Kapsam dışı ve işlem kayıtlarında hepsi uygulanmaz. `d` ham payload'dır (salt okunur)."""
    d = d or {}
    tur = kayit_turu(karar)
    if tur in ("kapsam_disi", "islem"):
        return {a: ("uygulanmaz", tur) for a, _ in ALANLAR}
    veri = tur == "veri"
    motorlar = {karar.get("motor")} | set(karar.get("ikincil_motorlar") or [])
    metin = _metin(kayit)
    nit = karar.get("nitelik") or {}
    sonuc = {}
    sonuc["baslik"] = ("var", "") if (kayit.get("baslik") or "").strip() else ("yok", "")
    sonuc["ozet"] = ("var", "") if (kayit.get("ozet_metni") or kayit.get("aciklama") or "").strip() else ("yok", "")
    sonuc["icerik"] = ("var", "") if (kayit.get("icerik") or "").strip() else ("yok", "")
    kaynak = (kayit.get("kaynak") or "").strip()
    ham_kaynak = d.get("source")
    if (kaynak and not _url_mu(kaynak)) or _dolu(d, KAYNAK_ADI_ANAHTAR) or (ham_kaynak and not _url_mu(ham_kaynak)):
        sonuc["kaynak_adi"] = ("var", "")
    else:
        sonuc["kaynak_adi"] = ("yok", "yalniz_adres" if kaynak or ham_kaynak else "")
    if kayit.get("url") or kayit.get("doi") or _url_mu(kaynak) or _url_mu(ham_kaynak) or _dolu(d, KAYNAK_ADRES_ANAHTAR):
        sonuc["kaynak_adresi"] = ("var", "doi" if kayit.get("doi") or d.get("doi") else "url")
    else:
        sonuc["kaynak_adresi"] = ("yok", "")
    sonuc["yayin_tarihi"] = ("var", "") if ((kayit.get("tarih") or "").strip() or _dolu(d, TARIH_ANAHTAR)) else ("yok", "")
    if veri:
        for a in VERI_UYGULANMAZ_TUM:
            sonuc[a] = ("uygulanmaz", "veri_tablosu_satiri")
    elif tur == "yapisal":
        for a in ("ozet", "icerik"):
            sonuc[a] = ("uygulanmaz", "yapisal_kayit")
    if karar.get("cografya") or _anahtar_var(d, COGRAFYA_ANAHTAR):
        sonuc["cografi_kapsam"] = ("var", "sozluk" if karar.get("cografya") else "payload_alani")
    else:
        sonuc["cografi_kapsam"] = ("yok", "")
    if karar.get("birincil_konu") or _anahtar_var(d, URUN_ANAHTAR):
        sonuc["urun_sektor"] = ("var", karar.get("birincil_konu") or "payload_alani")
    else:
        sonuc["urun_sektor"] = ("yok", "")
    for alan, bagli in MOTORA_BAGLI.items():
        if alan in sonuc:
            continue
        if not motorlar & bagli:
            sonuc[alan] = ("uygulanmaz", "motor_ilgisiz")
            continue
        if alan == "bilimsel_dayanak":
            ok = bool(kayit.get("doi")) or nit.get("kaynak_turu") in ("akademik", "akademik_kurum")
            sonuc[alan] = ("var", nit.get("kaynak_turu") or "doi") if ok else ("yok", f"kaynak_turu={nit.get('kaynak_turu')}")
        elif alan == "ekonomik_veri":
            ok = bool(EKONOMIK_DESEN.search(metin)) or _anahtar_var(d, EKONOMIK_ANAHTAR) or bool(_dolu(d, EKONOMIK_ANAHTAR))
            sonuc[alan] = ("var", "") if ok else ("yok", "sayi_birim_deseni_bulunamadi")
        else:
            ok = bool(TEKNIK_DESEN.search(metin))
            sonuc[alan] = ("var", "") if ok else ("yok", "teknik_birim_deseni_bulunamadi")
    durum = karar.get("durum")
    if durum == "atandi":
        sonuc["siniflandirma"] = ("var", karar.get("sinif") or "")
    elif karar.get("motor"):
        sonuc["siniflandirma"] = ("yok", "siniflandirma_guvensiz")
    else:
        sonuc["siniflandirma"] = ("yok", "sinif_kurali_yok")
    sonuc["motor_atamasi"] = ("var", karar["motor"]) if karar.get("motor") and durum == "atandi" else ("yok", "")
    dg = str(karar.get("dogrulama") or kayit.get("dogrulama") or "").lower()
    # Sözcük eşleşmesi: "unverified" içindeki "verified" doğrulandı sayılmaz.
    sozcuk = set(re.split(r"[^0-9a-zçğıöşüâîû_]+", dg))
    if sozcuk & set(DOGRULANAMADI):
        sonuc["kaynak_dogrulama"] = ("yok", "kaynak_dogrulanamadi")
    elif sozcuk & set(DOGRULANDI):
        sonuc["kaynak_dogrulama"] = ("var", dg[:40])
    else:
        sonuc["kaynak_dogrulama"] = ("yok", "kaynak_dogrulama_yok")
    return {a: sonuc[a] for a, _ in ALANLAR}


def neden_kodu(alan, durum, ayrinti):
    """Eksik alanın neden kodu. Sınıflandırma ve doğrulama ayrıntılı kodu taşır."""
    if durum != "yok":
        return None
    if alan in ("siniflandirma", "kaynak_dogrulama") and ayrinti:
        return ayrinti
    return NEDEN[alan]


def kayit_kimligi(karar, d=None):
    """Tekrar sürümleri tek kimlikte toplanır: haber kimliği (identity) varsa odur, yoksa kararlı anahtar.
    Veri tablosu satırlarında kaynak bilgisi veri kümesine aittir: kimlik (tablo, kaynak, veri kümesi) olur; böylece
    aynı kümenin binlerce satırı tek araştırma görevi üretir."""
    d = d or {}
    if kayit_turu(karar) == "veri":
        kume = _dolu(d, ("dataset", "koken_id", "source", "kaynak_url", "source_url", "institution")) or "kume_yok"
        return f'{str(karar.get("depo")).split(":")[0]}|veri_kumesi|{str(kume)[:200]}'
    if karar.get("haber_kimligi"):
        return f'{str(karar.get("depo")).split(":")[0]}|{karar["haber_kimligi"]}'
    return str(karar["anahtar"])


def degerlendir(karar, kayit, d=None):
    """Tek kayıt: alan durumları, neden kodları ve araştırılabilir eksikler. Kaydı ve kararı değiştirmez.
    `d` ham payload'dır (ortak_sinif.payload_coz); verilmezse yalnız hazırlanmış kayıt okunur."""
    alanlar = alan_durumlari(karar, kayit, d)
    tur = kayit_turu(karar)
    yon = {**YONLENDIRME, **(VERI_YONLENDIRME if tur == "veri" else {})}
    nedenler = [n for a, (dur, ay) in alanlar.items() if (n := neden_kodu(a, dur, ay))]
    arastir = [a for a, (dur, _) in alanlar.items() if dur == "yok" and a in ARASTIRMA and a not in yon]
    yonlen = {a: yon[a] for a, (dur, _) in alanlar.items() if dur == "yok" and a in yon}
    return {"kimlik": kayit_kimligi(karar, d), "kayit_turu": tur, "anahtar": karar["anahtar"], "depo": str(karar.get("depo")),
            "durum": karar.get("durum"), "motor": karar.get("motor"), "ikincil_motorlar": karar.get("ikincil_motorlar") or [],
            "cografya": karar.get("cografya") or [], "url": kayit.get("url") or "", "baslik": (kayit.get("baslik") or "")[:200],
            "gorulme": kayit.get("gorulme") or "", "alanlar": {a: v[0] for a, v in alanlar.items()},
            "ayrinti": {a: v[1] for a, v in alanlar.items() if v[1]}, "nedenler": nedenler, "arastirilacak": arastir,
            "yonlendirilen": yonlen}


def _gorev_id(kimlik, alan):
    return "kro-" + hashlib.sha256(json.dumps([kimlik, alan], ensure_ascii=False).encode()).hexdigest()[:16]


def gorev_tanimlari(sonuc):
    """Araştırılabilir eksikler → `arastirma_kuyrugu.uret` görev tanımları (talimat §4 alanları)."""
    out = []
    uzman = sorted({MOTOR_UZMANLIK[m] for m in [sonuc["motor"], *sonuc["ikincil_motorlar"]] if m in MOTOR_UZMANLIK})
    for alan in sonuc["arastirilacak"]:
        konu, oncelik, yontem, kaynaklar = ARASTIRMA[alan]
        if alan == "ekonomik_veri":
            uzman_g = sorted(set(uzman) | {"ekonomi"})
        elif alan in ("bilimsel_dayanak", "ozet", "icerik"):
            uzman_g = sorted(set(uzman) | {"bilim"})
        elif alan == "teknik_veri":
            uzman_g = sorted(set(uzman) | {"teknoloji"})
        else:
            uzman_g = uzman
        if alan == "kaynak_dogrulama":
            uzman_g = sorted(set(uzman_g) | {"kaynak_dogrulama"})
        onerilen = ([sonuc["url"]] if sonuc["url"] and "orijinal_kaynak" in kaynaklar else []) + kaynaklar
        neden = neden_kodu(alan, "yok", sonuc["ayrinti"].get(alan, ""))
        soru = {"kayit": sonuc["kimlik"], "alan": alan, "neden": neden, "yontem": yontem, "uzmanlik": uzman_g,
                "motorlar": [m for m in [sonuc["motor"], *sonuc["ikincil_motorlar"]] if m],
                "baslik": sonuc["baslik"][:160]}
        out.append({"gorev_id": _gorev_id(sonuc["kimlik"], alan), "kaynak": "kayit_eksigi",
                    "kaynak_kimligi": sonuc["kimlik"], "konu": konu, "urun": None,
                    "kapsam": ", ".join(sonuc["cografya"][:3]) or "belirtilmedi",
                    "eksik": f"{neden}: {sonuc['baslik'][:160] or sonuc['kimlik']}",
                    "gerekce": "KRO alan bazlı eksik dedektörü; " + json.dumps(soru, ensure_ascii=False),
                    "oncelik": oncelik, "eksiklik": "baslanmadi", "onerilen_kaynaklar": onerilen,
                    "talep_eden": "kro_eksik_dedektoru",
                    "basari_olcutu": "Doğrulanmış (A) kaynaklı bilgi; kayıt yeni sürüm olarak tamamlanır, orijinal değişmez. "
                                     "Kaynak bulunamazsa alan boş kalır (bilgi uydurulmaz)."})
    return out


def tara(hamlar, sozluk=None):
    """Akış halinde: her kayıt sınıflandırılır, değerlendirilir ve yalnız küçük özet tutulur (kararlar tutulmaz).
    Aynı kimliğin birden çok sürümünde yalnız en son görüleni görev adayıdır; diğerleri tekrar sürümü sayılır."""
    sozluk = sozluk or o.Sozluk.yukle()
    say = Counter()
    son = {}
    for ham in hamlar:
        try:
            karar = o.siniflandir(ham, sozluk)
        except Exception as e:  # noqa: BLE001 — kayıt kaybolmaz; teknik hata nedeniyle sayılır
            say["teknik_hata"] += 1
            say[f"teknik_hata:{type(e).__name__}"] += 1
            continue
        kayit = karar.pop("_kayit", None) or o.kayit_hazirla(ham)
        d, _ = o.payload_coz(ham)
        s = degerlendir(karar, kayit, d)
        say[f"kayit_turu:{s['kayit_turu']}"] += 1
        say["kayit"] += 1
        tablo = s["depo"].split(":")[0]
        for a, dur in s["alanlar"].items():
            say[f"alan:{a}:{dur}"] += 1
        for n in s["nedenler"]:
            say[f"neden:{n}"] += 1
            say[f"tablo:{tablo}:{n}"] += 1
        if s["nedenler"]:
            say["eksik_bilgili_kayit"] += 1
        for a, hedef in s["yonlendirilen"].items():
            say[f"yonlendirilen:{hedef}"] += 1
        onceki = son.get(s["kimlik"])
        if onceki is not None:
            say["veri_kumesi_satiri" if s["kayit_turu"] == "veri" else "tekrar_surumu"] += 1
            if (s["gorulme"], s["anahtar"]) < (onceki["gorulme"], onceki["anahtar"]):
                continue
        son[s["kimlik"]] = {k: s[k] for k in ("kimlik", "kayit_turu", "anahtar", "depo", "motor", "ikincil_motorlar", "cografya", "url",
                                                "baslik", "gorulme", "ayrinti", "arastirilacak")}
    return son, say


def kuyruktaki_gorevler(kuyruk):
    """Kuyruk SQLite'ında zaten bulunan görev kimlikleri (salt okunur; dosya yoksa boş küme).

    Dosya varsa ama okunamıyorsa hata yükselir: mevcut görevler bilinmeden seçim yapılmaz."""
    yol = Path(kuyruk)
    if not yol.is_file():
        return set()
    import sqlite3
    c = sqlite3.connect(f"{yol.resolve().as_uri()}?mode=ro", uri=True, timeout=20)
    try:
        if not c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='gorevler'").fetchone():
            return set()
        return {r[0] for r in c.execute("SELECT gorev_id FROM gorevler")}
    finally:
        c.close()


def rapor(son, say, en_cok, mevcut=None, hazine_okuma=None):
    """Sayım, mutabakat ve görev adayları.

    Mutabakat (tutar): her kayıtta her alan tek durumda sayılmış olmalı (alan sayımları = kayit) VE teknik_hata = 0
    VE hazine okumasında tablo/satır okuma hatası = 0. Karantina bilinçli dışlamadır, kayıp sayılmaz; ayrıca raporlanır.
    mevcut: kuyrukta zaten bulunan görev kimlikleri. --en-cok sınırı yalnız kuyrukta olmayan (yeni) adaylara uygulanır;
    böylece ardışık koşular kalan adaylara ilerler."""
    mevcut = mevcut or set()
    adaylar = [g for s in son.values() if s["arastirilacak"] for g in gorev_tanimlari(s)]
    sira = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
    adaylar.sort(key=lambda g: (sira.get(g["oncelik"], 9), g["gorev_id"]))
    alan = {a: {d: say.get(f"alan:{a}:{d}", 0) for d in DURUMLAR} for a, _ in ALANLAR}
    kayit = say.get("kayit", 0)
    teknik = say.get("teknik_hata", 0)
    alan_tutar = all(sum(v.values()) == kayit for v in alan.values())
    ho = dict(hazine_okuma or {})
    karantina_neden = {k[len("karantina:"):]: v for k, v in sorted(ho.items()) if k.startswith("karantina:")}
    karantina = sum(karantina_neden.values())
    okuma_hatasi = {k: ho[k] for k in ("tablo_okunamadi", "satir_ayristirilamadi") if ho.get(k)}
    tutar = alan_tutar and teknik == 0 and not okuma_hatasi
    yeni_adaylar = [g for g in adaylar if g["gorev_id"] not in mevcut]
    kuyrukta_mevcut = len(adaylar) - len(yeni_adaylar)
    secilen = yeni_adaylar if en_cok is None else yeni_adaylar[:max(en_cok, 0)]
    mutabakat = {
        "okunan": kayit + teknik + karantina + sum(okuma_hatasi.values()),
        "degerlendirilen": kayit, "teknik_hata": teknik, "karantina": karantina,
        "okuma_hatasi": sum(okuma_hatasi.values()), "alan_sayimi_tutar": alan_tutar,
        "kural": "tutar = alan_sayimi_tutar ve teknik_hata = 0 ve okuma_hatasi = 0; karantina bilinçli dışlamadır",
    }
    mutabakat["tutar"] = tutar
    return {"kayit": kayit, "teknik_hata": teknik,
            "teknik_hata_turu": {k[len("teknik_hata:"):]: v for k, v in sorted(say.items()) if k.startswith("teknik_hata:")},
            "karantina": karantina, "karantina_neden": karantina_neden, "okuma_hatasi": okuma_hatasi,
            "mutabakat": mutabakat,
            "eksik_bilgili_kayit": say.get("eksik_bilgili_kayit", 0), "tekil_kimlik": len(son),
            "tekrar_surumu": say.get("tekrar_surumu", 0), "veri_kumesinde_toplanan_satir": say.get("veri_kumesi_satiri", 0),
            "kayit_turu": {k[11:]: v for k, v in say.items() if k.startswith("kayit_turu:")}, "alan": alan, "tutar": tutar,
            "neden": dict(sorted(((k[6:], v) for k, v in say.items() if k.startswith("neden:")), key=lambda x: -x[1])),
            "tablo_neden": dict(sorted(((k[6:], v) for k, v in say.items() if k.startswith("tablo:")), key=lambda x: -x[1])),
            "yonlendirilen": {k[14:]: v for k, v in say.items() if k.startswith("yonlendirilen:")},
            "gorev_adayi": len(adaylar), "gorev_adayi_alan": dict(Counter(json.loads(g["gerekce"].split("; ", 1)[1])["alan"]
                                                                          for g in adaylar)),
            "kuyrukta_mevcut": kuyrukta_mevcut, "yeni_aday": len(yeni_adaylar),
            "kuyruga_verilecek": len(secilen), "sonraki_kosuya_kalan": len(yeni_adaylar) - len(secilen),
            "uzmanlik_dagilimi": dict(Counter(u for g in adaylar for u in json.loads(g["gerekce"].split("; ", 1)[1])["uzmanlik"])),
            "not": "Eksik alan doldurulmadı; yalnız işaretlendi. Ekonomik/teknik/bilimsel alan yalnız ilgili motorda arandı."}, secilen


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    alt = p.add_subparsers(dest="komut", required=True)
    t = alt.add_parser("tara")
    t.add_argument("--db", required=True, help="bilgi hazinesi DuckDB (salt okunur)")
    t.add_argument("--cikti", required=True)
    t.add_argument("--kuyruk", help="araştırma kuyruğu SQLite (verilmezse yalnız rapor)")
    t.add_argument("--en-cok", type=int, default=500,
                   help="bu koşuda kuyruğa verilecek en çok YENİ görev; kuyrukta olanlar atlanır, kalan sayılır")
    a = p.parse_args(argv)
    cikti = o.yol_guvenli(a.cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    bas = time.monotonic()
    kuyruk = o.yol_guvenli(a.kuyruk) if a.kuyruk else None
    son, say = tara(o.hazine_kayitlari(a.db))
    hazine_okuma = dict(getattr(o.hazine_kayitlari, "sayac", {}) or {})
    mevcut = kuyruktaki_gorevler(kuyruk) if kuyruk else set()
    r, secilen = rapor(son, say, a.en_cok, mevcut=mevcut, hazine_okuma=hazine_okuma)
    r["hazine_okuma"] = hazine_okuma
    if kuyruk:
        from app import arastirma_kuyrugu as aq
        r["kuyruk"] = aq.uret(str(kuyruk), secilen)
    else:
        r["kuyruk"] = "verilmedi"
    r["sure_sn"] = round(time.monotonic() - bas, 1)
    (cikti / "eksik_raporu.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: r[k] for k in ("kayit", "teknik_hata", "karantina", "eksik_bilgili_kayit", "tekil_kimlik",
                                        "tekrar_surumu", "gorev_adayi", "kuyrukta_mevcut", "kuyruga_verilecek",
                                        "sonraki_kosuya_kalan", "tutar", "kuyruk", "sure_sn")}, ensure_ascii=False))
    return 0 if r["tutar"] else 1


if __name__ == "__main__":
    sys.exit(main())
