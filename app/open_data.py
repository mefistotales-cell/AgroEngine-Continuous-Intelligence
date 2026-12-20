"""Açık resmî toplu kaynaklar (salt okur): USDA PSD, Eurostat apro_cpsh1 (geo=TR), FAOSTAT toplu dosya denetimi.

- USDA FAS PSD (apps.fas.usda.gov/psdonline, giriş gerektirmez): psd_alldata_csv.zip içinden Türkiye (TU) satırları,
  seçili ürünlerin alan, üretim, verim ve arz-talep kalemleri. USDA kendi tahminini yapar (ataşe raporları):
  TÜİK/FAO aktarımı değildir; çapraz doğrulamada bağımsız yayıncıdır.
- Eurostat apro_cpsh1 (Avrupa Komisyonu, SDMX 2.1 API, giriş gerektirmez): Türkiye (geo=TR) bitkisel üretim;
  alan, üretim, verim (Türkiye verisi ulusal kaynaktan aktarılır: aktarım tutarlılığı).
- FAOSTAT toplu dosya: yalnız HEAD/koşullu istek; değiştiyse kaydedilir (indirme source-intake'tedir).
- Adana Ticaret Borsası (adanatb.org.tr; robots her şeye izin verir): "Günlük İşlem Fiyatları" kategorisinin WordPress
  akışından son bültenler, her bültenin PDF'i (pdftotext -layout). Ürün başına en düşük ve en yüksek fiyat, belgede
  YAZILDIĞI GİBİ ("14,700", "27,000 – 28,000"); belge ölçü birimini yazmadığı için birim "TL" (tahmin yok).
  "İşlem gerçekleşmemiştir" satırları kayıt değildir. Çukurova pilotu (V7 Aşama 4).
- Gaziantep Ticaret Borsası (gtb.org.tr; robots her şeye izin verir): günlük bülten HTML tablosu (son 5 gün, ?tarih=).
  Tarih sayfa başlığından (işlem olmayan gün için site son bülteni gösterir). Sayfa aynı virgüllü biçimi kimi satırda
  ondalık ("17,887" TL/kg), kimi satırda binlik ("79,233" TL/baş) ayracı olarak yazar: her satır belgenin kendi
  satış tutarı ÷ miktar hesabıyla doğrulanır (`fiyat_okumasi`); hiçbir okuma tutmazsa değer yazıldığı gibi kalır.
- Polatlı Ticaret Borsası (bulten.polatliborsa.org.tr; robots.txt yok = serbest): günlük bülten JSON ucu
  (BultenGunluk.ashx?tarih=GG.AA.YYYY, son 5 gün). Grup toplamı satırları (fiyat 0) fiyat kaydı değildir.
- Mersin Ticaret Borsası (mersintb.org.tr; robots.txt yok = serbest): günlük bülten sayfasının kendi isteği
  (POST /SecilenTarih/GG-AA-YYYY, gövdesiz; son 5 gün). Tarih belgedeki PDF düğmesinden (`Export('GG-AA-YYYY')`) okunur
  ve istenen günle eşleşmezse kayıt yok. Yalnız birimi yazılı yaprak satırlar alınır; kategori ve ürün grubu toplam
  satırları (birimsiz) çift sayım olmasın diye atlanır. İşlem olmayan gün boş tablo döner.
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

Her kaynak: robots.txt kapısı (app/robots_gate.py), TLS (app/tls.py), değişiklik kontrolü (app/source_files.py:
ETag/Last-Modified/SHA-256). Değişmeyen dosya yeniden ayrıştırılmaz. Kayıtlar `open_data_records` tablosuna
(aynı kayıt yeniden yazılmaz), her çalışma `source_yield` tablosuna (kaynak, zaman, yeni kayıt, durum).
Son 7 günün kaynak başına yeni kayıt raporu üretilir; bir kaynaktan 2 gündür hiç kayıt yoksa (başarılı okuma
olmadıysa) `veri-kaynagi-sessiz` issue'su açılır/güncellenir, kaynak dönünce kapanır.

Kullanım (open-data.yml):
  python -m app.open_data collect psd|eurostat|fao --archive A --out DIR
  python -m app.open_data report --archive A --out DIR [--apply]
  python -m app.open_data borsa --archive A --out DIR [--son DURUM/borsa-son.json]   (sunucu döngüsü, günde bir)
  python -m app.open_data uyari --archive A --out DIR   (sunucu döngüsü, her döngü; değişmeyen bülten atlanır)
"""
from app.consistency import open_archive_db
import argparse
import csv
import io
import json
import os
import re
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

AGENT = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
PSD_URL = "https://apps.fas.usda.gov/psdonline/downloads/psd_alldata_csv.zip"
PSD_COMMODITIES = {410000: "wheat", 430000: "barley", 440000: "maize", 2224000: "sunflower", 2631000: "cotton",
                   2222000: "soy", 422110: "rice"}  # kod sayı olarak karşılaştırılır (baştaki sıfır dosyada olmayabilir)
TURKEY_NAMES = {"turkey", "türkiye", "turkiye"}
PSD_ATTRIBUTES = {"Area Harvested", "Production", "Yield", "Beginning Stocks", "Imports", "Exports", "Domestic Consumption",
                  "Ending Stocks", "Feed Dom. Consumption"}
EUROSTAT_URL = ("https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/apro_cpsh1/A...TR"
                "?format=SDMX-CSV&startPeriod=2000")
FAO_BULK = "https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
ADANATB_FEED = "https://adanatb.org.tr/category/bultenler/gunluk-islem/feed/"
ADANATB_BULTEN = 5  # akıştan en çok bu kadar bülten (değişmeyen PDF yeniden ayrıştırılmaz)
HOSTS = {"psd": ["apps.fas.usda.gov"], "eurostat": ["ec.europa.eu"], "fao": ["bulks-faostat.fao.org"],
         "adanatb": ["adanatb.org.tr", "www.adanatb.org.tr"]}
GTB_URL = "https://www.gtb.org.tr/gunluk-bulten"
PTB_URL = "https://bulten.polatliborsa.org.tr/BultenGunluk.ashx"
BORSA_GUN = 5
MTB_URL = "https://mersintb.org.tr/SecilenTarih/"
HOSTS.update({"gtb": ["www.gtb.org.tr", "gtb.org.tr"], "ptb": ["bulten.polatliborsa.org.tr"], "mtb": ["mersintb.org.tr"]})
MGM_SOA = "https://www.mgm.gov.tr/FTPDATA/analiz/sonSOA.xml"
MGM_ZIRAI = "https://www.mgm.gov.tr/FTPDATA/zirai/urunler/aylikbulten.pdf"
HOSTS["mgm"] = HOSTS["mgm_zirai"] = ["www.mgm.gov.tr"]
AB_API = "https://api.tech.ec.europa.eu/agrifood/api/"
AB_URUNLER = ("cereal", "dairy", "beef", "pigmeat", "poultry", "oilseeds", "rice", "oliveOil", "sugar", "fertiliser")
AB_ULKELER = "IT,ES,FR,GR,PT,CY,BG,RO,HU,PL,DE,NL"  # Akdeniz, Türkiye'ye komşu ve büyük üreticiler
AB_GUN = 35
HOSTS["ab_piyasa"] = ["api.tech.ec.europa.eu"]
SOURCE_NAMES = {"psd": "USDA PSD", "eurostat": "Eurostat", "adanatb": "Adana Ticaret Borsası",
                "gtb": "Gaziantep Ticaret Borsası", "ptb": "Polatlı Ticaret Borsası", "mtb": "Mersin Ticaret Borsası", "mgm": "Meteoroloji Genel Müdürlüğü",
                "mgm_zirai": "Meteoroloji Genel Müdürlüğü", "ab_piyasa": "Avrupa Komisyonu Tarım-Gıda Veri Portalı"}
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


TR_AY = {"OCAK": 1, "ŞUBAT": 2, "MART": 3, "NİSAN": 4, "MAYIS": 5, "HAZİRAN": 6, "TEMMUZ": 7, "AĞUSTOS": 8, "EYLÜL": 9,
         "EKİM": 10, "KASIM": 11, "ARALIK": 12}
_SAYI = r"\d{1,3}(?:[.,]\d{3})*(?:,\d+)?"
_DEGER = re.compile(rf"^{_SAYI}(?:\s*[–-]\s*{_SAYI})?$")
_ISLEM_YOK = "İşlem gerçekleşmemiştir"


def _adanatb_urun(ad):
    from app.cost_discovery import product_of
    u = product_of(ad)
    if u:
        return u[0]
    return "cotton" if re.match(r"(Çiğit|Roll\.)", ad) else ad


def parse_adanatb(text, pdf_url, accessed):
    """ATB günlük işlem fiyatları PDF metni (pdftotext -layout) → kayıtlar.

    Satır biçimleri: "Ad  değer  değer", yalnız "değer  değer" (ad önceki/sonraki satırlara bölünmüş) ya da ad parçası.
    Ad parçası, açık parantezi kapanmamış önceki satıra ya da "(" ile başlıyorsa ona eklenir; değilse sonraki satırındır.
    Tarih başlıktan ("11 ARALIK 2026 – GÜNLÜK İŞLEM FİYATLARI"); yoksa kayıt üretilmez."""
    m = re.search(r"(\d{1,2})\s+([A-ZÇĞİÖŞÜ]+)\s+(20\d\d)\s*[–-]\s*GÜNLÜK", text)
    if not m or m.group(2) not in TR_AY:
        return []
    period = f"{m.group(3)}-{TR_AY[m.group(2)]:02d}-{int(m.group(1)):02d}"
    satirlar, bekleyen, acik, bolum = [], [], None, "Serbest piyasa"
    for ham in text.splitlines():
        hucre = [h.strip() for h in re.split(r"\s{2,}", ham.strip()) if h.strip()]
        if not hucre or hucre[0].startswith("Ürün Adı") or "GÜNLÜK İŞLEM" in ham:
            continue
        if len(hucre) == 1 and "FİYAT" in hucre[0] and hucre[0].upper() == hucre[0]:
            bolum, acik, bekleyen = hucre[0], None, []          # ör. "2026 TMO BUĞDAY ALIM FİYATLARI"
            continue
        deger = [h for h in hucre if _DEGER.match(h) or h == _ISLEM_YOK]
        ad = " ".join(h for h in hucre if h not in deger)
        if len(deger) == 2:
            acik = {"ad": " ".join([*bekleyen, ad]).strip(), "dusuk": deger[0], "yuksek": deger[1], "bolum": bolum}
            satirlar.append(acik)
            bekleyen = []
            if ad:  # ad aynı satırdaysa satır tamamdır
                acik = None
        elif ad:
            if acik and (acik["ad"].count("(") > acik["ad"].count(")") or ad.startswith("(")):
                acik["ad"] = f"{acik['ad']} {ad}".strip()
            else:
                acik = None
                bekleyen.append(ad)
    out = []
    for r in satirlar:
        for olcu, v in (("en_dusuk", r["dusuk"]), ("en_yuksek", r["yuksek"])):
            if v == _ISLEM_YOK or not r["ad"]:
                continue
            out.append({"source": SOURCE_NAMES["adanatb"], "dataset": "gunluk_islem_fiyatlari", "subject": _adanatb_urun(r["ad"]),
                        "region": "Adana", "period": period, "measure": olcu, "value": v,
                        "unit": "TL (belgede ölçü birimi yazmıyor)", "series": f"{r['bolum']}|{r['ad']}|{olcu}",
                        "source_url": pdf_url,
                        "citation": f"Adana Ticaret Borsası, {period} günlük işlem fiyatları (PDF); erişim {accessed}"})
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


def adanatb_bultenleri(feed_raw):
    """Akıştan bülten adresleri (yeniden eskiye, izleme parametresiz, yalnız adanatb.org.tr)."""
    from app.source_intake import feed_root
    out = []
    for e in feed_root(feed_raw).iter():
        if e.tag.split("}")[-1] != "item":
            continue
        link = next(("".join(x.itertext()).strip() for x in e if x.tag.split("}")[-1] == "link"), "")
        link = link.split("?")[0]
        if re.match(r"^https://adanatb\.org\.tr/bultenler/gunluk-islem/[\w-]+/$", link) and link not in out:
            out.append(link)
    return out[:ADANATB_BULTEN]


def _collect_adanatb(archive, opener, accessed):
    """Akış → bülten sayfası → PDF. Değişmeyen PDF (ETag/SHA-256) yeniden ayrıştırılmaz."""
    from app import source_files
    metas = source_files.load_meta(archive)
    hosts = HOSTS["adanatb"]
    feed = _fetch(ADANATB_FEED, hosts, None, opener=opener)
    kayitlar, dosyalar, notlar = [], [], []
    for sayfa in adanatb_bultenleri(feed["data"]):
        govde = _fetch(sayfa, hosts, None, opener=opener)["data"].decode("utf-8", "replace")
        pdf = re.search(r'href="(https://adanatb\.org\.tr/wp-content/uploads/20\d\d/\d\d/\d{8}\.pdf)"', govde)
        if not pdf:
            notlar.append(f"PDF yok: {sayfa}")
            continue
        got = _fetch(pdf.group(1), hosts, metas.get(pdf.group(1)), opener=opener)
        dosyalar.append(got["meta"])
        if got["status"] != "değişmedi":
            kayitlar += parse_adanatb(pdf_metni(got["data"]), pdf.group(1), accessed)
    return kayitlar, dosyalar, "; ".join(notlar)


# ---------------------------------------------------------------- toplama
# ---------------------------------------------------------------- borsa bültenleri: tutarla doğrulanan fiyat
def _tr_sayi(v):
    """Türkçe biçim: nokta binlik, virgül ondalık ("4.078.500" → 4078500, "72.954.168,000" → 72954168)."""
    from decimal import Decimal
    return Decimal(str(v).strip().replace(".", "").replace(",", "."))


def _binlik_sayi(v):
    """Virgülü binlik ayracı sayan okuma ("79,233" → 79233); biçim uymazsa None."""
    from decimal import Decimal
    v = str(v).strip()
    return Decimal(v.replace(",", "")) if re.fullmatch(r"\d{1,3}(,\d{3})+", v) else None


def fiyat_okumasi(ortalama, miktar, tutar):
    """Ortalama fiyatın hangi okumasının belgenin satış tutarını verdiği: "ondalık", "binlik" ya da None.
    Ölçüt: |ortalama × miktar − tutar| ≤ tutarın %1'i (en az 1 TL)."""
    try:
        m, t = _tr_sayi(miktar), _tr_sayi(tutar)
    except Exception:  # noqa: BLE001
        return None
    if m <= 0 or t <= 0:
        return None
    for ad, oku in (("ondalık", _tr_sayi), ("binlik", _binlik_sayi)):
        try:
            o = oku(ortalama)
        except Exception:  # noqa: BLE001
            o = None
        if o is not None and abs(o * m - t) <= max(1, t / 100):
            return ad
    return None


def borsa_kayitlari(kaynak, bolge, period, urun, sekil, fiyatlar, miktar, birim, tutar, url, accessed):
    """Bir bülten satırı → kayıtlar. Fiyatlar tutarla doğrulanırsa sayıya çevrilir (birim TL/<birim>), doğrulanamazsa
    yazıldığı gibi kalır. Miktar ve satış tutarı her durumda kaydedilir (sonradan doğrulanabilsin)."""
    from app.cost_discovery import product_of
    okuma = fiyat_okumasi(fiyatlar["ortalama"], miktar, tutar)
    cevir = {"ondalık": _tr_sayi, "binlik": _binlik_sayi}.get(okuma)
    birim = (birim or "").strip().upper()
    out = []

    def ekle(olcu, deger, b):
        out.append({"source": SOURCE_NAMES[kaynak], "dataset": "gunluk_bulten", "subject": (product_of(urun) or [urun])[0],
                    "region": bolge, "period": period, "measure": olcu, "value": deger, "unit": b,
                    "series": f"{urun}|{sekil}|{olcu}", "source_url": url,
                    "citation": f"{SOURCE_NAMES[kaynak]}, {period} günlük bülten; erişim {accessed}"})
    for olcu, v in fiyatlar.items():
        if cevir:
            ekle(olcu, str(cevir(v)), f"TL/{birim} (satış tutarıyla doğrulandı)")
        else:
            ekle(olcu, str(v).strip(), "TL (ayraç belirsiz; satış tutarıyla doğrulanamadı, yazıldığı gibi)")
    ekle("miktar", str(_tr_sayi(miktar)), birim)
    ekle("satis_tutari", str(_tr_sayi(tutar)), "TL")
    return out


def parse_gtb(govde, url, accessed):
    """GTB günlük bülten sayfası → kayıtlar. Tarih başlıktan ("11.12.2026 - Günlük Bülten"); yoksa kayıt yok."""
    m = re.search(r"(\d{2})\.(\d{2})\.(20\d\d)\s*-\s*Günlük Bülten", govde)
    if not m:
        return []
    period = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
    out = []
    for tr in re.findall(r"<tr.*?</tr>", govde, re.S):
        h = [re.sub(r"\s+", " ", html_unescape(re.sub(r"<[^>]+>", " ", c))).strip()
             for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(h) < 8 or not h[0] or not _DEGER.match(h[3]):
            continue
        out += borsa_kayitlari("gtb", "Gaziantep", period, h[0], h[7], {"en_dusuk": h[1], "en_yuksek": h[2], "ortalama": h[3]},
                               h[4], h[5], h[6], url, accessed)
    return out


def parse_ptb(veri, period, url, accessed):
    """Polatlı BultenGunluk.ashx JSON → kayıtlar. Fiyatı 0 olan grup toplamları atlanır."""
    out = []
    for r in (veri or {}).get("Bulten") or []:
        if str(r.get("OrtFiyat", "0")).strip() in ("", "0") or not r.get("UrunAdi"):
            continue
        out += borsa_kayitlari("ptb", "Ankara (Polatlı)", period, r["UrunAdi"].strip(), str(r.get("Satis", "")).strip(),
                               {"en_dusuk": r["MinFiyat"], "en_yuksek": r["MaxFiyat"], "ortalama": r["OrtFiyat"]},
                               r["Miktar"], r.get("Birimi"), r["IslTut"], url, accessed)
    return out


def parse_mtb(govde, gun, url, accessed):
    """Mersin günlük bülten tablosu (HTML parçası) → kayıtlar. gun: istenen tarih (date). Belgedeki tarih uymazsa boş."""
    m = re.search(r"Export\('(\d{2})-(\d{2})-(20\d\d)'\)", govde)
    if not m or f"{m.group(3)}-{m.group(2)}-{m.group(1)}" != gun.isoformat():
        return []
    out = []
    for tr in re.findall(r"<tr.*?</tr>", govde, re.S):
        h = [re.sub(r"\s+", " ", html_unescape(re.sub(r"<[^>]+>", " ", c))).strip()
             for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(h) < 9 or not h[0] or not h[5] or not h[7]:                     # birimsiz = grup toplamı
            continue
        tl = [re.sub(r"\s*TL$", "", v) for v in h[1:4] + [h[6]]]
        if not all(_DEGER.match(v) for v in tl):
            continue
        out += borsa_kayitlari("mtb", "Mersin", gun.isoformat(), h[0], h[7], {"en_dusuk": tl[0], "en_yuksek": tl[1], "ortalama": tl[2]},
                               h[4], h[5], tl[3], url, accessed)
    return out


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


def html_unescape(v):
    import html
    return html.unescape(v)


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


def _gunler(now):
    return [(now - timedelta(days=i)).date() for i in range(BORSA_GUN)]


def _tekil(kayitlar):
    gor, out = set(), []
    for r in kayitlar:
        k = (r["series"], r["period"], r["value"])
        if k not in gor:
            gor.add(k)
            out.append(r)
    return out


def _collect_gtb(archive, opener, accessed, now):
    kayit = []
    for g in _gunler(now):
        url = f"{GTB_URL}?tarih={g:%d.%m.%Y}"
        kayit += parse_gtb(_fetch(url, HOSTS["gtb"], None, opener=opener)["data"].decode("utf-8", "replace"), url, accessed)
    return _tekil(kayit), [], ""


def _collect_ptb(archive, opener, accessed, now):
    kayit, bos = [], []
    for g in _gunler(now):
        url = f"{PTB_URL}?tarih={g:%d.%m.%Y}"
        satir = parse_ptb(json.loads(_fetch(url, HOSTS["ptb"], None, opener=opener)["data"]), g.isoformat(), url, accessed)
        kayit += satir
        if not satir:
            bos.append(g.isoformat())
    return _tekil(kayit), [], ("işlem yok: " + ", ".join(bos)) if bos else ""


def _collect_mtb(archive, opener, accessed, now):
    kayit, bos = [], []
    for g in _gunler(now):
        url = f"{MTB_URL}{g:%d-%m-%Y}"
        satir = parse_mtb(_post(url, HOSTS["mtb"], opener).decode("utf-8", "replace"), g, url, accessed)
        kayit += satir
        if not satir:
            bos.append(g.isoformat())
    return _tekil(kayit), [], ("işlem yok: " + ", ".join(bos)) if bos else ""


def _post(url, hosts, opener=None, max_bytes=5_000_000):
    """Gövdesiz POST (sayfanın kendi bülten isteği). robots kapısı ve izinli alan denetimi GET ile aynı."""
    import urllib.parse
    import urllib.request
    from app import robots_gate, tls
    from app.cost_discovery import _get_once
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.hostname not in hosts:
        raise ValueError("İzinli olmayan adres")
    if not robots_gate.allowed(url, AGENT, lambda x: _get_once(x, hosts, None if opener is None else (lambda y: opener(y, {})[2]))):
        raise PermissionError("robots.txt izin vermiyor")
    if opener:
        return opener(url, {"User-Agent": AGENT, "X-Yontem": "POST"})[2]
    req = urllib.request.Request(url, data=b"", method="POST", headers={"User-Agent": AGENT, "Content-Length": "0"})
    with tls.urlopen(req, timeout=60) as r:
        if urllib.parse.urlsplit(r.url).hostname not in hosts:
            raise ValueError("İzinli alan dışına yönlendirme")
        data = r.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError("yanıt çok büyük")
    return data


def _fetch(url, hosts, meta, head_only=False, opener=None):
    from app import robots_gate, source_files
    from app.cost_discovery import _get_once
    if not robots_gate.allowed(url, AGENT, lambda u: _get_once(u, hosts, None if opener is None else (lambda x: opener(x, {})[2]))):
        raise PermissionError("robots.txt izin vermiyor")
    if head_only:
        return source_files.head(url, meta, opener=opener, agent=AGENT)
    return source_files.fetch(url, meta, opener=opener, agent=AGENT, max_bytes=300_000_000, timeout=300)


class _Bitti(Exception):
    """adanatb dalı tamamlandı (tek dosyalı kaynakların akışına girmez)."""


def collect(source, archive=None, out=None, opener=None, now=None):
    from app import source_files
    now = now or datetime.now(timezone.utc)
    accessed = now.date().isoformat()
    url = {"psd": PSD_URL, "eurostat": EUROSTAT_URL, "fao": FAO_BULK, "adanatb": ADANATB_FEED, "gtb": GTB_URL,
           "ptb": PTB_URL, "mtb": MTB_URL, "mgm": MGM_SOA, "mgm_zirai": MGM_ZIRAI, "ab_piyasa": AB_API}[source]
    meta = source_files.load_meta(archive).get(url)
    rep = {"source": source, "run_at": now.strftime("%Y%m%dT%H%M%SZ"), "status": "ok", "file": None, "records": [], "note": ""}
    try:
        if source == "adanatb":
            rep["records"], rep["files"], rep["note"] = _collect_adanatb(archive, opener, accessed)
            rep["file_status"] = f"{len(rep['files'])} PDF"
            raise _Bitti
        if source in ("gtb", "ptb", "mtb", "ab_piyasa"):
            rep["records"], rep["files"], rep["note"] = {"gtb": _collect_gtb, "ptb": _collect_ptb, "mtb": _collect_mtb,
                                                         "ab_piyasa": _collect_ab}[source](archive, opener, accessed, now)
            rep["file_status"] = f"{AB_GUN} gün" if source == "ab_piyasa" else f"{BORSA_GUN} gün"
            raise _Bitti
        got = _fetch(url, HOSTS[source], meta, head_only=(source == "fao"), opener=opener)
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


BORSALAR = ("adanatb", "gtb", "ptb", "mtb")
BORSA_ARALIK_SAAT = 24


def borsa(archive, out=None, son=None, now=None, opener=None):
    """Ticaret borsası bültenleri (sunucu döngüsü): en çok BORSA_ARALIK_SAAT'te bir, her borsa son BORSA_GUN gün.
    Kayıtlar arşive (open_data_records) yazılır; sunucu paketi yeni satırları GitHub'a taşır (toplama_paketi).
    Damga yalnız en az bir borsa okunduysa yazılır: hepsi erişilemezse sonraki döngü yeniden dener."""
    from app.kaynak_kesfi import damgala, zamani_geldi
    now = now or datetime.now(timezone.utc)
    if son and not zamani_geldi(son, now):
        print("BORSA " + json.dumps({"atlandi": f"son okuma {BORSA_ARALIK_SAAT} saatten yeni"}, ensure_ascii=False))
        return None
    sonuc = {}
    for k in BORSALAR:
        rep = collect(k, archive, out, opener=opener, now=now)
        sonuc[k] = {"durum": rep["status"], "kayit": len(rep["records"]), "not": rep.get("note", "")[:200]}
        if rep["status"] == "ok":
            sonuc[k].update(persist(rep, archive))
    if son and any(v["durum"] == "ok" for v in sonuc.values()):
        damgala(son, now)
    print("BORSA " + json.dumps(sonuc, ensure_ascii=False))
    return sonuc


# Sunucu ilkesi (13 Aralık 2026): GitHub'ın open-data iş akışındaki uluslararası açık veriler sunucuda da okunur.
# Aralıklar iş akışı zamanlamasıyla aynı (USDA PSD günlük, FAOSTAT haftalık, Eurostat aylık); dosya değişmediyse
# (ETag / Last-Modified) ayrıştırılmaz. Yeni satırlar sunucu paketiyle GitHub'a gelir, yayın GitHub'dan.
KURESEL_ARALIK_SAAT = {"psd": 24, "fao": 24 * 7, "eurostat": 24 * 28}


def _damga_yas_saat(dosya, now):
    try:
        ts = datetime.fromisoformat(json.loads(Path(dosya).read_text())["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return (now - ts).total_seconds() / 3600


def kuresel(archive, out=None, son_dizin=None, now=None, opener=None, aralik=None):
    """Sunucu döngüsü: KURESEL_ARALIK_SAAT'e göre zamanı gelen açık veri kaynaklarını toplar ve arşive yazar.
    Damga kaynak başınadır ve yalnız okuma başarılıysa yazılır; erişilemeyen kaynak sonraki döngüde yeniden denenir."""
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
        if rep["status"] == "ok":
            sonuc[k].update(persist(rep, archive))
            if damga:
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
        sources = [r[0] for r in db.execute("SELECT DISTINCT source FROM source_yield").fetchall()]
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
    c.add_argument("source", choices=["psd", "eurostat", "fao", "adanatb", "gtb", "ptb", "mtb", "mgm", "mgm_zirai", "ab_piyasa"])
    c.add_argument("--archive")
    c.add_argument("--out", default="open-data")
    p = sub.add_parser("persist")
    p.add_argument("report")
    p.add_argument("--archive", required=True)
    r = sub.add_parser("report")
    r.add_argument("--archive", required=True)
    r.add_argument("--out", default="open-data")
    r.add_argument("--apply", action="store_true")
    b = sub.add_parser("borsa")
    b.add_argument("--archive", required=True)
    b.add_argument("--out", default="open-data")
    b.add_argument("--son", help="son okuma damgası; verilirse en çok 24 saatte bir okunur")
    pz = sub.add_parser("piyasa")
    pz.add_argument("--archive", required=True)
    pz.add_argument("--out", default="open-data")
    pz.add_argument("--son", help="son okuma damgası; yalnız cuma, haftada bir")
    k = sub.add_parser("kuresel", help="sunucu: USDA PSD, FAOSTAT, Eurostat (aralıklı, damgalı)")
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
    elif a.cmd == "borsa":
        borsa(a.archive, a.out, a.son)
    elif a.cmd == "collect":
        collect(a.source, a.archive, a.out)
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
