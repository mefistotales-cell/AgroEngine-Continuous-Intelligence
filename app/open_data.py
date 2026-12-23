"""Açık resmî toplu kaynaklar (salt okur): USDA PSD, Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosya denetimi.

- USDA FAS PSD (apps.fas.usda.gov/psdonline, giriş gerektirmez): psd_alldata_csv.zip içinden Türkiye (TU) satırları,
  seçili ürünlerin alan, üretim, verim ve arz-talep kalemleri. USDA kendi tahminini yapar (ataşe raporları):
  TÜİK/FAO aktarımı değildir; çapraz doğrulamada bağımsız yayıncıdır. Kaynak okunamazsa diğer resmî yol, GitHub
  günlük kopyası ve depodaki doğrulanmış kopya sırayla denenir (datasets/usda/).
- Eurostat apro_cpsh1 (Avrupa Komisyonu, SDMX 2.1 API, giriş gerektirmez): Türkiye (geo=TR) bitkisel üretim;
  alan, üretim, verim (Türkiye verisi ulusal kaynaktan aktarılır: aktarım tutarlılığı).
- FAOSTAT toplu dosya: yalnız HEAD/koşullu istek; değiştiyse kaydedilir (indirme source-intake'tedir).
- Meteoroloji Genel Müdürlüğü (mgm.gov.tr; robots her şeye izin verir, yalnız /index.aspx/ yasak): ulusal günlük
  tahmin ve uyarı bülteni FTPDATA/analiz/sonSOA.xml (24 saatlik dönem, yayın numaralı). Genel durum, sıcaklık, rüzgâr,
  deniz ve Uyari1..8 alanları MGM'nin yazdığı metin olarak kaydedilir (yorum, il/parsel eşlemesi yok); dönem saatleri
  yerel saattir (TSİ). Dosya ETag'i değişmediyse yeniden ayrıştırılmaz. MeteoAlarm'ın Türkiye akışı Aralık 2026'da
  yayında değil (tüm "legacy" akışlar HTTP 500); kaynak MGM'nin kendisidir. V7 Aşama 5 (hava uyarıları).
- MGM Zirai Meteoroloji Bülteni (aylık PDF, FTPDATA/zirai/urunler/aylikbulten.pdf; her ay aynı adrese yazılır):
  metin katmanından yalnız açık cümleler okunur: Türkiye ve 7 bölgenin aylık yağışı (mm, normal, geçen yıl) ve
  ortalama sıcaklığı (°C, normal). Bölge değerleri yalnız 7 bölge başlığı ve 7 değer cümlesi birebir eşleşirse
  alınır; harita ve tablolar görüntüdür, okunmaz. MGM bülteni "kontrolden geçmemiş verilerle" hazırlar: her
  kayıtta bu not taşınır (kesin ölçüm gibi sunulmaz). Dosya değişmediyse indirilmez (koşullu istek).

- Avrupa Komisyonu Tarım-Gıda Veri Portalı (agridata.ec.europa.eu; API api.tech.ec.europa.eu/agrifood/api, giriş
  gerektirmez; robots.txt yok = serbest): AB piyasa gözlemevlerinin haftalık/aylık FİZİKSEL piyasa fiyatları (tahıl,
  süt ürünleri, sığır, domuz, kanatlı, yağlı tohum, pirinç, zeytinyağı, şeker, gübre); Akdeniz ve Türkiye'ye yakın
  üye ülkeler, son 35 gün. Fiyat, birim, ürün, pazar ve teslim aşaması portalın YAZDIĞI GİBİ kaydedilir (para birimi
  çevrilmez, vadeli işlem fiyatı değildir). Küresel 1000 haftalık programı: cuma, haftada bir.

- Dış ticaret aynası (app/ticaret_aynasi.py; BM Comtrade ve Eurostat Comext, giriş gerektirmez): Türkiye'nin bildirdiği
  ihracat ile alıcıların bildirdiği ithalat, miktar olarak; bütün ürünlerin son altı yılı bir haftada döner. Çapraz doğrulamada iki ayrı köken.

Borsa ve hal fiyatı bu depoda toplanmaz (editör kararı, 22 Aralık 2026): Çukurova Defteri deposundadır.

Her kaynak: robots.txt kapısı (app/robots_gate.py), TLS (app/tls.py), değişiklik kontrolü (app/source_files.py:
ETag/Last-Modified/SHA-256). Değişmeyen dosya yeniden ayrıştırılmaz. Kayıtlar `open_data_records` tablosuna
(aynı kayıt yeniden yazılmaz), her çalışma `source_yield` tablosuna (kaynak, zaman, yeni kayıt, durum).
Son 7 günün kaynak başına yeni kayıt raporu üretilir; bir kaynaktan 2 gündür hiç kayıt yoksa (başarılı okuma
olmadıysa) `veri-kaynagi-sessiz` issue'su açılır/güncellenir, kaynak dönünce kapanır.

Kullanım (open-data.yml):
  python -m app.open_data collect psd|eurostat|fao --archive A --out DIR
  python -m app.open_data report --archive A --out DIR [--apply]
  python -m app.open_data uyari --archive A --out DIR   (sunucu döngüsü, her döngü; değişmeyen bülten atlanır)
"""
from app import ticaret_aynasi
from app.consistency import open_archive_db
import argparse
import csv
import hashlib
import io
import json
import os
import re
import time
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
PSD_URL = "https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip"
# Aynı dosyanın büyük/küçük harf farkı: bazı ağlar bir yolu düşürüp ötekini verebiliyor (23 Aralık 2026).
PSD_URL_YEDEK = "https://apps.fas.usda.gov/PSDOnline/Downloads/psd_alldata_csv.zip"
PSD_ZAMAN_ASIMI = 45  # sunucu apps.fas.usda.gov'a ulaşamazsa 300 sn beklenmez, yedek kopyaya geçilir
PSD_COMMODITIES = {410000: "wheat", 430000: "barley", 440000: "maize", 2224000: "sunflower", 2631000: "cotton",
                   2222000: "soy", 422110: "rice"}  # kod sayı olarak karşılaştırılır (baştaki sıfır dosyada olmayabilir)
TURKEY_NAMES = {"turkey", "türkiye", "turkiye"}
PSD_ATTRIBUTES = {"Area Harvested", "Production", "Yield", "Beginning Stocks", "Imports", "Exports", "Domestic Consumption",
                  "Ending Stocks", "Feed Dom. Consumption"}
EUROSTAT_URL = ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/apro_cpsh1/A...TR"
                "?format=SDMX-CSV&startPeriod=2000")
FAO_BULK = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
HOSTS = {"psd": ["apps.fas.usda.gov"], "eurostat": ["ec.europa.eu"], "fao": ["bulks-faostat.fao.org"]}
MGM_SOA = "https://www.mgm.gov.tr/FTPDATA/analiz/sonSOA.xml"
MGM_ZIRAI = "https://www.mgm.gov.tr/FTPDATA/zirai/urunler/aylikbulten.pdf"
HOSTS["mgm"] = HOSTS["mgm_zirai"] = ["www.mgm.gov.tr"]
AB_API = "https://api.tech.ec.europa.eu/agrifood/api/"
AB_URUNLER = ("cereal", "dairy", "beef", "pigmeat", "poultry", "oilseeds", "rice", "oliveOil", "sugar", "fertiliser")
AB_ULKELER = "IT,ES,FR,GR,PT,CY,BG,RO,HU,PL,DE,NL"  # Akdeniz, Türkiye'ye komşu ve büyük üreticiler
AB_GUN = 35
HOSTS["ab_piyasa"] = ["api.tech.ec.europa.eu"]
HOSTS["ticaret"] = list(ticaret_aynasi.SUNUCULAR)
SOURCE_NAMES = {"psd": "USDA PSD", "eurostat": "Eurostat", "mgm": "Meteoroloji Genel Müdürlüğü",
                "mgm_zirai": "Meteoroloji Genel Müdürlüğü", "ab_piyasa": "Avrupa Komisyonu Tarım-Gıda Veri Portalı",
                "ticaret": ticaret_aynasi.KAYNAK}
# Sunucudan okunamayan dosyanın yedeği: apps.fas.usda.gov sunucuya cevap vermiyor (13-23 Aralık 2026), GitHub'a
# veriyor. "Açık veri yedeği" iş akışı dosyayı kaynağından indirip `veri-acik` Release ekine koyar. 23 Aralık 2026
# arşivi: son başarılı okuma 13.12; sunucu denemeleri `HTTPError: 404` (Release henüz yok, asıl hata gizlenmiş).
# Sıra: asıl adres → aynı dosyanın diğer resmî yolu → GitHub Release kopyası → depodaki doğrulanmış kopya.
# Kayıt ve atıf her zaman asıl kaynağa aittir; özeti tutmayan kopya kullanılmaz.
YEDEK_TABAN = "https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/releases/download/veri-acik/"
YEDEK = {"psd": (PSD_URL, "psd_alldata_csv.zip")}
YEDEK_GUN = 3
YEREL_KLASOR = Path(__file__).resolve().parents[1] / "datasets" / "usda"
YEREL_GUN = 14  # Release kopyası yokken depodaki kopya; günlük Release kadar taze olması beklenmez
SILENT_DAYS = 2
LABEL, TITLE = "veri-kaynagi-sessiz", "Veri kaynağı sessiz: son 2 günde kayıt yok"

DDL = ("CREATE TABLE IF NOT EXISTS open_data_records (source VARCHAR, dataset VARCHAR, series VARCHAR, subject VARCHAR, "
       "region VARCHAR, period VARCHAR, measure VARCHAR, value VARCHAR, unit VARCHAR, source_url VARCHAR, citation VARCHAR, "
       "first_seen VARCHAR, PRIMARY KEY (source, series, period, value))")
YIELD_DDL = ("CREATE TABLE IF NOT EXISTS source_yield (source VARCHAR, run_at VARCHAR, status VARCHAR, file_status VARCHAR, "
             "records INTEGER, new_records INTEGER, note VARCHAR, PRIMARY KEY (source, run_at))")


# ---------------------------------------------------------------- ayrıştırıcılar
def parse_psd(raw, accessed):
    """psd_alldata_csv.zip → Türkiye kayıtları (seçili ürün ve kalemler)."""
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        reader = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"))
        out, seen = [], {"rows": 0, "turkey": 0}
        for r in reader:
            seen["rows"] += 1
            try:
                code = int(str(r.get("Commodity_Code", "")).strip())
            except ValueError:
                continue
            country = str(r.get("Country_Code", "")).strip().upper()
            if country != "TU" and str(r.get("Country_Name", "")).strip().lower() not in TURKEY_NAMES:
                continue
            seen["turkey"] += 1
            if seen["turkey"] <= 3:
                seen.setdefault("sample", []).append({k: r.get(k) for k in ("Commodity_Code", "Market_Year", "Month",
                                                                             "Attribute_Description", "Unit_Description")})
            if code not in PSD_COMMODITIES:
                continue
            attr = str(r.get("Attribute_Description", "")).strip()
            if attr not in PSD_ATTRIBUTES:  # Month sütunu son güncelleme ayıdır (filtre değil)
                continue
            value, my = str(r.get("Value", "")).strip(), str(r.get("Market_Year", "")).strip()
            if not value or not my:
                continue
            unit = str(r.get("Unit_Description", "")).strip()
            out.append({"source": "USDA PSD", "dataset": "psd_alldata", "subject": PSD_COMMODITIES[code], "region": "Türkiye",
                        "period": f"{my}/{str(int(my) + 1)[-2:]}", "measure": attr, "value": value, "unit": unit,
                        "series": f"{code}|{r.get('Attribute_ID')}|{attr}", "source_url": PSD_URL,
                        "citation": f"USDA FAS, Production, Supply and Distribution (PSD) Online; erişim {accessed}"})
    if not out:  # tanı: başlık ve Türkiye satır sayısı (değer uydurulmaz)
        raise ValueError(f"PSD'de Türkiye kaydı çıkmadı: {seen}; örnek {seen.get('sample')}")
    return out


def parse_eurostat(raw, accessed):
    """Eurostat SDMX-CSV (apro_cpsh1, geo=TR) → kayıtlar. Değer ya da dönem yoksa alınmaz."""
    from app.cost_discovery import product_of
    out = []
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig", errors="replace"))):
        value, period = (r.get("OBS_VALUE") or "").strip(), (r.get("TIME_PERIOD") or "").strip()
        if not value or not period or (r.get("geo") or "").strip() != "TR":
            continue
        crop, struc = (r.get("crops") or "").strip(), (r.get("strucpro") or "").strip()
        out.append({"source": "Eurostat", "dataset": "apro_cpsh1", "subject": (product_of(crop) or [crop])[0], "region": "Türkiye",
                    "period": period, "measure": struc, "value": value,
                    "unit": {"AR": "1000 ha", "PR_HU_EU": "1000 t", "YI_HU_EU": "t/ha", "MA": "1000 ha"}.get(struc, struc),
                    "series": f"{crop}|{struc}", "source_url": EUROSTAT_URL,
                    "citation": f"Eurostat (apro_cpsh1), Crop production in EU standard humidity; erişim {accessed}",
                    "flag": (r.get("OBS_FLAG") or "").strip() or None})
    return out


def pdf_metni(raw, duzen=True):
    import shutil
    import subprocess
    import tempfile
    if not shutil.which("pdftotext"):
        raise RuntimeError("pdftotext kurulu değil (poppler-utils)")
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(raw)
        f.flush()
        r = subprocess.run(["pdftotext", *(["-layout"] if duzen else []), f.name, "-"], capture_output=True, timeout=120)
    if r.returncode:
        raise RuntimeError("pdftotext: " + r.stderr.decode("utf-8", "replace")[:200])
    return r.stdout.decode("utf-8", "replace")


# ---------------------------------------------------------------- MGM bültenleri
MGM_ALANLAR = ("GenelDurum", "HavaSicakligi", "RuzgarDurum", "DenizDurum", *(f"Uyari{i}" for i in range(1, 9)))
_MGM_ZAMAN = re.compile(r"^(\d{2})\.(\d{2})\.(20\d\d)-(\d{2}):(\d{2})$")


def _mgm_zaman(v):
    m = _MGM_ZAMAN.match((v or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}T{m.group(4)}:{m.group(5)}+03:00" if m else None


def parse_mgm_soa(raw, accessed):
    """MGM sonSOA.xml → kayıtlar. Dönem (başlama/bitiş) okunamazsa kayıt yok. Boş alanlar kayıt değildir.
    Konu: metnin "BAŞLIK:" öneki (ör. "KUVVETLİ YAĞIŞ UYARISI"), yoksa alan adı; metin olduğu gibi saklanır.
    Ölçü yalnız MGM'nin alan adıdır: Uyari alanı her zaman uyarı içermez (ör. Uyari8 kimi gün deniz tahminidir)."""
    import xml.etree.ElementTree as ET
    kemo = ET.fromstring(raw).find("Kemo")
    if kemo is None:
        return []
    bas, bit = _mgm_zaman(kemo.findtext("PeryotBaslama")), _mgm_zaman(kemo.findtext("PeryotBitis"))
    if not bas or not bit:
        return []
    yayin = (kemo.findtext("YayinNo") or "").strip()
    out = []
    for alan in MGM_ALANLAR:
        metin = re.sub(r"\s+", " ", kemo.findtext(alan) or "").strip()
        if not metin:
            continue
        bas_ek = metin.split(":", 1)[0].strip() if ":" in metin[:60] else ""
        out.append({"source": SOURCE_NAMES["mgm"], "dataset": f"sonSOA günlük tahmin ve uyarı bülteni (yayın {yayin})",
                    "series": f"soa|{alan}", "subject": bas_ek or alan, "region": "Türkiye", "period": f"{bas}/{bit}",
                    "measure": f"MGM alanı {alan}", "value": metin,
                    "unit": "metin (MGM'nin yazdığı gibi)", "source_url": MGM_SOA,
                    "citation": f"T.C. Meteoroloji Genel Müdürlüğü, sonSOA.xml yayın {yayin}; erişim {accessed}"})
    return out


AYLAR = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")
BOLGELER = ("Marmara", "Ege", "Akdeniz", "İç Anadolu", "Karadeniz", "Doğu Anadolu", "Güneydoğu Anadolu")
_SIRALI = sorted(BOLGELER, key=len, reverse=True)  # "Güneydoğu Anadolu" "Doğu Anadolu"dan önce denenir
_BUYUK = [b.replace("i", "İ").upper() for b in _SIRALI]
MGM_NOT = "MGM: kontrolden geçmemiş verilerle hazırlanmıştır"
_S = r"(\d+(?:\.\d+)?)"


def _bolge(ad):
    a = re.sub(r"\s+", " ", ad).strip()
    return next((b for b in BOLGELER if a in (b, b.replace("i", "İ").upper())), None)


def _sira(bolum, baslik_re, deger_re):
    """İki sütunlu sayfada başlıklar ve değer cümleleri aynı sırayla gelir: yalnız 7 bilinen başlık ve 7 değer
    birebir eşleşirse eşler; aksi hâlde bölge değeri alınmaz (yanlış bölgeye yazmaktansa boş)."""
    basliklar = [_bolge(m.group(1)) for m in re.finditer(baslik_re, bolum)]
    degerler = [m.groups() for m in re.finditer(deger_re, bolum)]
    if len(basliklar) != 7 or set(basliklar) != set(BOLGELER) or len(degerler) != 7:
        return []
    return list(zip(basliklar, degerler))


def parse_mgm_zirai(metin, accessed):
    """Zirai Meteoroloji Bülteni (pdftotext, düzensiz okuma sırası) → aylık yağış ve sıcaklık kayıtları."""
    t = re.sub(r"\s+", " ", metin)
    kunye = re.search(rf"({'|'.join(AYLAR)}) (20\d\d) Sayı: (\d+)", t)
    if not kunye:
        return []
    ay, yil, sayi = kunye.groups()
    period = f"{yil}-{AYLAR.index(ay) + 1:02d}"
    out = []

    def kayit(bolge, olcu, deger, birim):
        out.append({"source": SOURCE_NAMES["mgm_zirai"], "dataset": f"Zirai Meteoroloji Bülteni sayı {sayi}",
                    "series": f"zirai|{bolge}|{olcu}", "subject": olcu, "region": bolge, "period": period, "measure": olcu,
                    "value": deger, "unit": f"{birim} ({MGM_NOT})", "source_url": MGM_ZIRAI,
                    "citation": f"T.C. Meteoroloji Genel Müdürlüğü, Zirai Meteoroloji Bülteni {ay} {yil}, sayı {sayi}; erişim {accessed}"})
    yag = t.split("SICAKLIK DEĞERLENDİRMESİ")[0]
    sic = t.split("SICAKLIK DEĞERLENDİRMESİ", 1)[1].split("EKSTREM SICAKLIK")[0] if "SICAKLIK DEĞERLENDİRMESİ" in t else ""
    m = re.search(rf"Türkiye genelinde {yil} yılı {ay} ayında ortalama {_S} mm yağış kaydedilmiştir\. {ay} ayı normali {_S} mm "
                  rf"\((\d{{4}}-\d{{4}})\) ve geçen yıl {ay.lower()} ayı yağışı {_S} mm", yag, re.I)
    if m:
        kayit("Türkiye", "aylık yağış", m.group(1), "mm")
        kayit("Türkiye", f"aylık yağış normali {m.group(3)}", m.group(2), "mm")
        kayit("Türkiye", "geçen yıl aynı ay yağışı", m.group(4), "mm")
    for b, (deger, normal, gecen) in _sira(yag, rf"({'|'.join(_BUYUK)}) BÖLGESİ(?![’'])",
                                         rf"Bölgenin {ay.lower()} ayı yağışı {_S} mm, normali {_S} mm ve \d{{4}} yılı {ay} ayı yağışı {_S} mm"):
        kayit(b, "aylık yağış", deger, "mm")
        kayit(b, "aylık yağış normali", normal, "mm")
        kayit(b, "geçen yıl aynı ay yağışı", gecen, "mm")
    m = re.search(rf"(\d{{4}}-\d{{4}}) normalleri {ay} ayı ortalama sıcaklığı {_S} °C olup {yil} yılı {ay} ayı sıcaklığı da {_S} °C", sic)
    if m:
        kayit("Türkiye", "aylık ortalama sıcaklık", m.group(3), "°C")
        kayit("Türkiye", f"aylık ortalama sıcaklık normali {m.group(1)}", m.group(2), "°C")
    for b, (normal, deger) in _sira(sic, rf"({'|'.join(_SIRALI)}) Bölgesi(?![’'])",
                                     rf"uzun yıllar ortalama sıcaklığı {_S} °C (?:iken|olup),? {yil} {ay} ayı (?:da )?{_S} °C"):
        kayit(b, "aylık ortalama sıcaklık", deger, "°C")
        kayit(b, "uzun yıllar ortalama sıcaklığı", normal, "°C")                 # bültenin kendi ifadesi
    return out


def uyari(archive, out=None, now=None, opener=None):
    """MGM günlük tahmin ve uyarı bülteni ile aylık Zirai Meteoroloji Bülteni (sunucu döngüsü, her döngü): değişen
    dosya arşive yazılır. Değişmeyen dosya (ETag/SHA-256) ayrıştırılmaz; erişilemezse source_yield'a 'erişilemedi' düşer."""
    sonuc = {}
    for k in ("mgm", "mgm_zirai"):
        rep = collect(k, archive, out, opener=opener, now=now)
        sonuc[k] = {"durum": rep["status"], "dosya": rep.get("file_status"), "kayit": len(rep["records"]),
                    "not": rep.get("note", "")[:200]}
        if archive:
            sonuc[k].update(persist(rep, archive))
    print("UYARI " + json.dumps(sonuc, ensure_ascii=False))
    return sonuc


AB_URUN_ALANI = ("productName", "product", "category", "pigClass", "variety", "productType", "type", "productCode")
AB_ASAMA_ALANI = ("stageName", "marketStage", "stage", "priceType", "contractType")
AB_PAZAR_ALANI = ("marketName", "market", "sugarRegion")
AYLAR_EN = {a: i for i, a in enumerate(("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"), 1)}


def _ab_tarih(v):
    g, a, y = str(v).split("/")
    return f"{int(y):04d}-{int(a):02d}-{int(g):02d}"


def _ab_donem(r):
    if r.get("beginDate") and r.get("endDate"):
        return f"{_ab_tarih(r['beginDate'])}/{_ab_tarih(r['endDate'])}"
    if r.get("ym"):
        return str(r["ym"]).replace("/", "-")
    if r.get("year") and r.get("month") in AYLAR_EN:
        return f"{int(r['year']):04d}-{AYLAR_EN[r['month']]:02d}"
    return None


def parse_ab_piyasa(urun, veri, url, accessed):
    """Tarım-Gıda Veri Portalı fiyat satırları → kayıtlar. Değer ve birim yazıldığı gibi; dönemi ya da fiyatı
    okunamayan satır kayıt değildir (tahmin yok)."""
    out = []
    for r in veri if isinstance(veri, list) else []:
        donem, fiyat = _ab_donem(r), r.get("price")
        if not donem or fiyat in (None, "") or not r.get("unit"):
            continue
        ad = next((str(r[k]) for k in AB_URUN_ALANI if r.get(k) not in (None, "", "N.A.")), urun)
        nitelik = [str(r[k]) for k in AB_URUN_ALANI if r.get(k) not in (None, "", "N.A.")]
        asama = next((str(r[k]) for k in AB_ASAMA_ALANI if r.get(k)), "belirtilmemiş")
        pazar = next((str(r[k]) for k in AB_PAZAR_ALANI if r.get(k)), "")
        bolge = r.get("memberStateName") or r.get("sugarRegion") or "AB"
        out.append({"source": SOURCE_NAMES["ab_piyasa"], "dataset": f"agrifood_{urun}", "subject": ad,
                    "region": str(bolge) + (f" ({pazar})" if pazar and pazar != bolge else ""), "period": donem,
                    "measure": f"fiziksel piyasa fiyatı; aşama: {asama}", "value": str(fiyat).strip(),
                    "unit": f"{r['unit']} (portalın yazdığı gibi; para birimi fiyat metnindeki simgedir)",
                    "series": "|".join([urun, str(r.get("memberStateCode") or bolge), *nitelik, asama, pazar]),
                    "source_url": url,
                    "citation": f"Avrupa Komisyonu Tarım-Gıda Veri Portalı, {urun} fiyatları ({donem}); erişim {accessed}"})
    return out


def _collect_ab(archive, opener, accessed, now):
    import urllib.parse
    bas, son = (now - timedelta(days=AB_GUN)).strftime("%d/%m/%Y"), now.strftime("%d/%m/%Y")
    kayit, hata = [], []
    for urun in AB_URUNLER:
        url = AB_API + urun + "/prices?" + urllib.parse.urlencode(
            {"memberStateCodes": AB_ULKELER, "beginDate": bas, "endDate": son}, safe=",/")
        try:
            kayit += parse_ab_piyasa(urun, json.loads(_fetch(url, HOSTS["ab_piyasa"], None, opener=opener)["data"]), url, accessed)
        except Exception as e:  # bir ürün uç noktası düşerse diğerleri okunur
            hata.append(f"{urun}: {type(e).__name__}")
    if len(hata) == len(AB_URUNLER):
        raise OSError("hiçbir ürün okunamadı: " + "; ".join(hata))
    return _tekil(kayit), [], ("okunamayan: " + "; ".join(hata)) if hata else ""


def _okuma_sayisi(kaynak, archive):
    if not archive or not Path(archive).is_file():
        return 0
    with open_archive_db(str(archive), read_only=True) as db:
        if "source_yield" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return 0
        return db.execute("SELECT count(*) FROM source_yield WHERE source = ? AND status = 'ok'", [kaynak]).fetchone()[0]


def _collect_ticaret(archive, opener, accessed, now, bekle=time.sleep):
    konular, yillar = ticaret_aynasi.sira(_okuma_sayisi("ticaret", archive), now.year)
    kayit, hata = ticaret_aynasi.topla(lambda u: _fetch(u, HOSTS["ticaret"], None, opener=opener)["data"], konular, yillar, accessed, bekle)
    if not kayit:
        raise OSError("dış ticaret okunamadı: " + "; ".join(hata))
    return _tekil(kayit), [], ("okunamayan: " + "; ".join(hata)) if hata else ""


def _tekil(kayitlar):
    gor, out = set(), []
    for r in kayitlar:
        k = (r["series"], r["period"], r["value"])
        if k not in gor:
            gor.add(k)
            out.append(r)
    return out


def _fetch(url, hosts, meta, head_only=False, opener=None, timeout=300, retries=2):
    from app import robots_gate, source_files
    from app.cost_discovery import _get_once
    if not robots_gate.allowed(url, AGENT, lambda u: _get_once(u, hosts, None if opener is None else (lambda x: opener(x, {})[2]))):
        raise PermissionError("robots.txt izin vermiyor")
    if head_only:
        return source_files.head(url, meta, opener=opener, agent=AGENT)
    return source_files.fetch(url, meta, opener=opener, agent=AGENT, max_bytes=300_000_000, timeout=timeout, retries=retries)


def _hata_yaz(e):
    return f"{type(e).__name__}: {getattr(e, 'code', '') or str(e)[:200]}"


def _fetch_psd(meta, opener=None):
    """USDA PSD: önce kayıtlı adres, olmazsa aynı dosyanın diğer resmî yolu. İkisi de robots ve TLS ile okunur."""
    hatalar = []
    for url in (PSD_URL, PSD_URL_YEDEK):
        try:
            return _fetch(url, HOSTS["psd"], meta if url == PSD_URL else None, opener=opener,
                          timeout=PSD_ZAMAN_ASIMI, retries=1)
        except Exception as e:
            hatalar.append(f"{url}: {_hata_yaz(e)}")
    raise OSError("PSD kaynağı okunamadı: " + " | ".join(hatalar))


def yedekle(kaynak, out, opener=None, now=None):
    """GitHub işi: dosyayı kaynağından indirir (robots kapısı dahil), ayrıştırılabildiğini sınar, dosyayı ve künyesini `out` içine yazar."""
    now = now or datetime.now(timezone.utc)
    url, ad = YEDEK[kaynak]
    got = _fetch(url, HOSTS[kaynak], None, opener=opener)
    kayit = len({"psd": parse_psd}[kaynak](got["data"], now.date().isoformat()))
    kunye = {"kaynak": kaynak, "url": url, "dosya": ad, "okundu": now.isoformat(timespec="minutes"), "kayit": kayit, "publish_enabled": False,
             **{k: got["meta"].get(k) for k in ("sha256", "size", "etag", "last_modified")}}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / ad).write_bytes(got["data"])
    (Path(out) / f"{kaynak}-kunye.json").write_text(json.dumps(kunye, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ACIK_VERI_YEDEK " + json.dumps(kunye, ensure_ascii=False))
    return kunye


def _kopyayi_kullan(kunye, veri, meta, now, gun, etiket):
    """Künye + bayt → _fetch ile aynı biçim. Özet, adres ve yaş tutmazsa kullanılmaz. veri None: dosya değişmedi, indirilmedi."""
    url = YEDEK["psd"][0]
    okundu = datetime.fromisoformat(kunye["okundu"])
    if kunye.get("url") != url or now - okundu > timedelta(days=gun):
        raise ValueError(f"{etiket} kullanılmadı: {kunye.get('url')}, okunduğu gün {okundu:%d.%m.%Y}")
    if veri is not None and hashlib.sha256(veri).hexdigest() != kunye["sha256"]:
        raise ValueError(f"{etiket} özeti künyesiyle tutmuyor")
    meta = {**(meta or {})}
    durum = "yeni" if not meta.get("sha256") else "değişmedi" if meta["sha256"] == kunye["sha256"] else "değişti"
    an = now.isoformat(timespec="minutes")
    meta.update({k: kunye.get(k) for k in ("url", "sha256", "size", "etag", "last_modified")}, last_seen=an, status=durum,
                first_seen=meta.get("first_seen") or an, last_changed=meta.get("last_changed") if durum == "değişmedi" else an)
    return {"status": durum, "data": None if durum == "değişmedi" else veri, "meta": meta}


def _yedekten(kaynak, meta, now, opener=None):
    """Kaynağın GitHub'daki günlük kopyası; _fetch ile aynı biçimde döner. Künye asıl adresin kaydını tazeler."""
    from app import source_files
    url, ad = YEDEK[kaynak]

    def oku(dosya, sinir):
        try:
            return source_files.fetch(YEDEK_TABAN + dosya, None, opener=opener, agent=AGENT, max_bytes=sinir, timeout=120)["data"]
        except Exception as e:
            kod = getattr(e, "code", "")
            raise FileNotFoundError(f"yedek kopya yok ({YEDEK_TABAN}{dosya}): {_hata_yaz(e)}"
                                    + (f" HTTP {kod}" if kod else "")) from e
    kunye = json.loads(oku(f"{kaynak}-kunye.json", 100_000))
    okundu = datetime.fromisoformat(kunye["okundu"])
    if kunye.get("url") != url or now - okundu > timedelta(days=YEDEK_GUN):
        raise ValueError(f"yedek kopya kullanılmadı: {kunye.get('url')}, okunduğu gün {okundu:%d.%m.%Y}")
    meta_sha = (meta or {}).get("sha256")
    if meta_sha and meta_sha == kunye.get("sha256"):
        return _kopyayi_kullan(kunye, None, meta, now, YEDEK_GUN, "yedek kopya")
    veri = oku(ad, 300_000_000)
    return _kopyayi_kullan(kunye, veri, meta, now, YEDEK_GUN, "yedek kopya")


def _yerelden(kaynak, meta, now):
    """Release kopyası yokken depodaki doğrulanmış USDA dosyası. Ağ yok; özet künyeyle tutmalıdır."""
    url, ad = YEDEK[kaynak]
    kunye_yol, zip_yol = YEREL_KLASOR / f"{kaynak}-kunye.json", YEREL_KLASOR / ad
    if not kunye_yol.is_file() or not zip_yol.is_file():
        raise FileNotFoundError(f"depodaki {kaynak} kopyası yok ({YEREL_KLASOR})")
    kunye = json.loads(kunye_yol.read_text(encoding="utf-8"))
    if kunye.get("url") != url:
        raise ValueError(f"depodaki kopya kullanılmadı: {kunye.get('url')}")
    meta_sha = (meta or {}).get("sha256")
    if meta_sha and meta_sha == kunye.get("sha256"):
        return _kopyayi_kullan(kunye, None, meta, now, YEREL_GUN, "depodaki kopya")
    return _kopyayi_kullan(kunye, zip_yol.read_bytes(), meta, now, YEREL_GUN, "depodaki kopya")


class _Bitti(Exception):
    """Çok adresli kaynak (ab_piyasa) okundu: tek dosyalı kaynakların akışına girmez."""


def collect(source, archive=None, out=None, opener=None, now=None):
    from app import source_files
    now = now or datetime.now(timezone.utc)
    accessed = now.date().isoformat()
    url = {"psd": PSD_URL, "eurostat": EUROSTAT_URL, "fao": FAO_BULK, "mgm": MGM_SOA, "mgm_zirai": MGM_ZIRAI,
           "ab_piyasa": AB_API, "ticaret": ticaret_aynasi.COMTRADE}[source]
    meta = source_files.load_meta(archive).get(url)
    rep = {"source": source, "run_at": now.strftime("%Y%m%dT%H%M%SZ"), "status": "ok", "file": None, "records": [], "note": ""}
    try:
        if source == "ab_piyasa":
            rep["records"], rep["files"], rep["note"] = _collect_ab(archive, opener, accessed, now)
            rep["file_status"] = f"{AB_GUN} gün"
            raise _Bitti
        if source == "ticaret":
            rep["records"], rep["files"], rep["note"] = _collect_ticaret(archive, opener, accessed, now)
            rep["file_status"] = "listenin bir bölümü"
            raise _Bitti
        try:
            got = _fetch_psd(meta, opener) if source == "psd" else _fetch(
                url, HOSTS[source], meta, head_only=(source == "fao"), opener=opener)
        except Exception as e:
            if source not in YEDEK:
                raise
            hatalar = [_hata_yaz(e)]
            try:
                got = _yedekten(source, meta, now, opener)
                rep["note"] = f"kaynağın kendisi okunamadı ({type(e).__name__}); GitHub'daki günlük kopyadan okundu"
            except Exception as yedek_hata:
                hatalar.append("yedek " + _hata_yaz(yedek_hata))
                try:
                    got = _yerelden(source, meta, now)
                    rep["note"] = ("kaynak ve GitHub kopyası okunamadı (" + "; ".join(hatalar) +
                                   "); depodaki USDA kopyasından okundu")
                except Exception as yerel_hata:
                    hatalar.append("yerel " + _hata_yaz(yerel_hata))
                    raise RuntimeError("; ".join(hatalar)) from yerel_hata
        rep["file"] = got["meta"]
        rep["file_status"] = got["status"]
        if got["status"] != "değişmedi" and source != "fao":
            rep["records"] = {"psd": parse_psd, "eurostat": parse_eurostat, "mgm": parse_mgm_soa,
                              "mgm_zirai": lambda d, a: parse_mgm_zirai(pdf_metni(d, duzen=False), a)}[source](got["data"], accessed)
        elif source == "fao":
            rep["note"] = "FAOSTAT toplu dosya " + got["status"] + " (indirme source-intake'te)"
    except _Bitti:
        pass
    except Exception as e:
        rep.update(status="erişilemedi", note=f"{type(e).__name__}: {getattr(e, 'code', '') or str(e)[:600]}")
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / f"open-data-{source}.json").write_text(json.dumps(rep, ensure_ascii=False))
    print("OPEN_DATA " + json.dumps({k: rep.get(k) for k in ("source", "status", "file_status", "note")} | {"records": len(rep["records"])},
                                    ensure_ascii=False))
    return rep


def persist(rep, archive):
    """Kayıtlar ve çalışma verimi hazineye (tek yazar: open-data.yml persist adımı, durable-data eşzamanlılık grubu)."""
    import duckdb
    from app import source_files
    if rep.get("file") or rep.get("files"):
        source_files.persist([*([rep["file"]] if rep.get("file") else []), *rep.get("files", [])], archive)
    with open_archive_db(str(archive)) as db:
        db.execute(DDL)
        db.execute(YIELD_DDL)
        new = 0
        for r in rep.get("records", []):
            key = [r["source"], r["series"], r["period"], r["value"]]
            if db.execute("SELECT count(*) FROM open_data_records WHERE source=? AND series=? AND period=? AND value=?", key).fetchone()[0]:
                continue
            db.execute("INSERT INTO open_data_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                       [r["source"], r["dataset"], r["series"], r["subject"], r["region"], r["period"], r["measure"], r["value"],
                        r["unit"], r["source_url"], r["citation"], rep["run_at"]])
            new += 1
        db.execute("INSERT OR REPLACE INTO source_yield VALUES (?,?,?,?,?,?,?)",
                   [rep["source"], rep["run_at"], rep["status"], rep.get("file_status"), len(rep.get("records", [])), new,
                    rep.get("note")])
        total = db.execute("SELECT count(*) FROM open_data_records WHERE source=?",
                           [SOURCE_NAMES.get(rep["source"], rep["source"])]).fetchone()[0]
    print("OPEN_DATA_PERSIST " + json.dumps({"source": rep["source"], "new": new, "total": total}, ensure_ascii=False))
    return {"new": new, "total": total}


# Sunucu ilkesi (13 Aralık 2026): GitHub'ın open-data iş akışındaki uluslararası açık veriler sunucuda da okunur.
# Aralıklar iş akışı zamanlamasıyla aynı (USDA PSD günlük, FAOSTAT haftalık, Eurostat aylık, dış ticaret 6 saatte bir listenin bir bölümü); dosya değişmediyse
# (ETag / Last-Modified) ayrıştırılmaz. Yeni satırlar sunucu paketiyle GitHub'a gelir, yayın GitHub'dan.
KURESEL_ARALIK_SAAT = {"psd": 24, "fao": 24 * 7, "eurostat": 24 * 28, "ticaret": 6}


def _damga_yas_saat(dosya, now):
    try:
        ts = datetime.fromisoformat(json.loads(Path(dosya).read_text())["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return (now - ts).total_seconds() / 3600


def kuresel(archive, out=None, son_dizin=None, now=None, opener=None, aralik=None):
    """Sunucu döngüsü: KURESEL_ARALIK_SAAT'e göre zamanı gelen açık veri kaynaklarını toplar ve arşive yazar.
    Damga kaynak başınadır ve yalnız okuma başarılıysa yazılır; erişilemeyen kaynak sonraki döngüde yeniden denenir.
    Okunamayan kaynak da source_yield'a nedeniyle yazılır: 13-23 Aralık 2026'da USDA hiç okunamadı, adım her döngüde "ok" göründü."""
    from app.kaynak_kesfi import damgala
    now = now or datetime.now(timezone.utc)
    sonuc = {}
    for k, saat in (aralik or KURESEL_ARALIK_SAAT).items():
        damga = Path(son_dizin) / f"acik-veri-{k}-son.json" if son_dizin else None
        yas = _damga_yas_saat(damga, now) if damga else None
        if yas is not None and yas < saat:
            sonuc[k] = {"durum": "atlandi", "not": f"son okuma {round(yas, 1)} saat önce (aralık {saat} saat)"}
            continue
        rep = collect(k, archive, out, opener=opener, now=now)
        sonuc[k] = {"durum": rep["status"], "kayit": len(rep["records"]), "not": rep.get("note", "")[:200]}
        sonuc[k].update(persist(rep, archive))
        if rep["status"] == "ok" and damga:
            damgala(damga, now)
    print("KURESEL_ACIK_VERI " + json.dumps(sonuc, ensure_ascii=False))
    return sonuc


PIYASA_GUNU = 5  # Küresel 1000 haftalık programı (config/kuresel_1000.json): ekonomi ve piyasa kaynakları cuma


def piyasa(archive, out=None, son=None, now=None, opener=None):
    """Uluslararası fiziksel piyasa fiyatları (sunucu döngüsü): yalnız cuma, o gün en çok bir kez (damga).
    Damga yalnız okuma başarılıysa yazılır: erişilemezse aynı gün sonraki döngü yeniden dener."""
    from app.kaynak_kesfi import damgala, zamani_geldi
    now = now or datetime.now(timezone.utc)
    if now.isoweekday() != PIYASA_GUNU:
        print("PIYASA " + json.dumps({"atlandi": "haftalık kaynak: yalnız cuma okunur"}, ensure_ascii=False))
        return None
    if son and not zamani_geldi(son, now):
        print("PIYASA " + json.dumps({"atlandi": "bu hafta okundu"}, ensure_ascii=False))
        return None
    rep = collect("ab_piyasa", archive, out, opener=opener, now=now)
    sonuc = {"ab_piyasa": {"durum": rep["status"], "kayit": len(rep["records"]), "not": rep.get("note", "")[:300]}}
    if rep["status"] == "ok":
        if archive:
            sonuc["ab_piyasa"].update(persist(rep, archive))
        if son:
            damgala(son, now)
    print("PIYASA " + json.dumps(sonuc, ensure_ascii=False))
    return sonuc


# ---------------------------------------------------------------- rapor ve sessiz kaynak
def report(archive, now=None):
    """Son 7 günde kaynak başına yeni kayıt ve sessiz kaynaklar. Sessiz: son 2 günde başarılı okuma (ok) yok."""
    import duckdb
    now = now or datetime.now(timezone.utc)
    since7 = (now - timedelta(days=7)).strftime("%Y%m%dT%H%M%SZ")
    since2 = (now - timedelta(days=SILENT_DAYS)).strftime("%Y%m%dT%H%M%SZ")
    with open_archive_db(str(archive), read_only=True) as db:
        if "source_yield" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return {"week": {}, "silent": [], "totals": {}}
        week = {s: {"runs": n, "new_records": int(k or 0), "ok_runs": int(o or 0)} for s, n, k, o in db.execute(
            "SELECT source, count(*), sum(new_records), sum(CASE WHEN status='ok' THEN 1 ELSE 0 END) FROM source_yield "
            "WHERE run_at >= ? GROUP BY source ORDER BY source", [since7]).fetchall()}
        # Yalnız hâlâ okunan kaynaklar: okuması bırakılan kaynağın arşivdeki eski satırı "sessiz" alarmı üretmez.
        sources = [r[0] for r in db.execute("SELECT DISTINCT source FROM source_yield").fetchall() if r[0] in HOSTS]
        silent = []
        for s in sources:
            ok = db.execute("SELECT count(*) FROM source_yield WHERE source=? AND run_at >= ? AND status='ok'", [s, since2]).fetchone()[0]
            first = db.execute("SELECT min(run_at) FROM source_yield WHERE source=?", [s]).fetchone()[0]
            if not ok and first and first <= since2:
                silent.append(s)
        totals = {}
        if "open_data_records" in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            totals = dict(db.execute("SELECT source, count(*) FROM open_data_records GROUP BY source").fetchall())
    return {"week": week, "silent": sorted(silent), "totals": totals}


def render(rep):
    lines = ["# Açık veri kaynakları: son 7 gün", "", "| Kaynak | Çalışma | Başarılı | Yeni kayıt |", "|---|---|---|---|"]
    for s, w in rep["week"].items():
        lines.append(f"| {s} | {w['runs']} | {w['ok_runs']} | {w['new_records']} |")
    lines += ["", "Hazinedeki toplam: " + (", ".join(f"{k} {v}" for k, v in rep["totals"].items()) or "henüz yok"),
              "Sessiz kaynak (son 2 günde başarılı okuma yok): " + (", ".join(rep["silent"]) or "yok")]
    return "\n".join(lines) + "\n"


def sync_issue(rep, api):
    """Sessiz kaynak varsa tek issue açılır/güncellenir; yoksa açık issue kapatılır."""
    issues = [i for i in api.request("GET", f"/issues?state=open&labels={LABEL}&per_page=10") if "pull_request" not in i]
    body = render(rep) + "\nKaynak yeniden okununca bu issue kendiliğinden kapanır."
    if rep["silent"]:
        if issues:
            return api.request("PATCH", f"/issues/{issues[0]['number']}", {"body": body})["number"]
        try:
            api.request("GET", "/labels/" + LABEL)
        except Exception:
            api.request("POST", "/labels", {"name": LABEL, "color": "fbca04", "description": "Veri kaynağı 2 gündür sessiz"})
        return api.request("POST", "/issues", {"title": TITLE, "body": body, "labels": [LABEL]})["number"]
    for i in issues:
        api.request("PATCH", f"/issues/{i['number']}", {"state": "closed", "body": body})
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("collect")
    c.add_argument("source", choices=["psd", "eurostat", "fao", "mgm", "mgm_zirai", "ab_piyasa", "ticaret"])
    c.add_argument("--archive")
    c.add_argument("--out", default="open-data")
    y = sub.add_parser("yedekle", help="GitHub: sunucudan okunamayan dosyanın değiştirilmemiş kopyası ve künyesi (acik-veri-yedek.yml)")
    y.add_argument("source", choices=sorted(YEDEK))
    y.add_argument("--out", required=True)
    p = sub.add_parser("persist")
    p.add_argument("report")
    p.add_argument("--archive", required=True)
    r = sub.add_parser("report")
    r.add_argument("--archive", required=True)
    r.add_argument("--out", default="open-data")
    r.add_argument("--apply", action="store_true")
    pz = sub.add_parser("piyasa")
    pz.add_argument("--archive", required=True)
    pz.add_argument("--out", default="open-data")
    pz.add_argument("--son", help="son okuma damgası; yalnız cuma, haftada bir")
    k = sub.add_parser("kuresel", help="sunucu: USDA PSD, FAOSTAT, Eurostat, dış ticaret (aralıklı, damgalı)")
    k.add_argument("--archive", required=True)
    k.add_argument("--out", default="open-data")
    k.add_argument("--son-dizin", help="kaynak başına son okuma damgalarının klasörü")
    u = sub.add_parser("uyari")
    u.add_argument("--archive", required=True)
    u.add_argument("--out", default="open-data")
    a = ap.parse_args(argv)
    if a.cmd == "kuresel":
        kuresel(a.archive, a.out, a.son_dizin)
    elif a.cmd == "piyasa":
        piyasa(a.archive, a.out, a.son)
    elif a.cmd == "uyari":
        uyari(a.archive, a.out)
    elif a.cmd == "collect":
        collect(a.source, a.archive, a.out)
    elif a.cmd == "yedekle":
        yedekle(a.source, a.out)
    elif a.cmd == "persist":
        persist(json.loads(Path(a.report).read_text()), a.archive)
    else:
        rep = report(a.archive)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / "source-yield.md").write_text(render(rep), encoding="utf-8")
        print("SOURCE_YIELD " + json.dumps(rep, ensure_ascii=False))
        if a.apply:
            from app.pdf_tables import GitHub
            print(json.dumps({"issue": sync_issue(rep, GitHub(os.environ.get("GH_TOKEN"), os.environ["GITHUB_REPOSITORY"]))}))


if __name__ == "__main__":
    main()
