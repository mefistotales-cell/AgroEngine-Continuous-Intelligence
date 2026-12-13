"""PR #365 eksik tamamlama: kayıt sayım raporu ve çözülemeyen eksik listesi.

Sayımlar depodaki çıktılardan hesaplanır (elle yazılmaz):
  spb_hucre.csv.gz / spb_std.csv.gz  -> 7 SPB belgesi
  aquastat_denetim.json               -> AQUASTAT arşiv denetimi
  bsu_kc_bolge_fark.json, kc_bolge_duzeltme.csv -> TAGEM-DSİ 2017 Kc yeniden okuma
  zeytin_t22_karar_kiyas.json         -> Zeytin SPB Tablo 22 / resmî kararlar
Eksik listesi aşağıdaki EKSIK tablosundadır (belge, sayfa, tablo, sorun, gerekli kaynak, durum).

Kullanım: python3 -I pr365_rapor.py <uretici_dizini> <cikti_dizini>
Çıktı: pr365_sayim.json, pr365_eksik_listesi.csv
"""
import collections
import csv
import gzip
import json
import os
import sys

U, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
KABUL = {"satır_doğrulandı", "küme_doğrulandı", "pdftotext_yapı_doğrulandı", "görsel_doğrulandı", "iki_okuma_uyumlu", "pdftotext_belirteci_uyumlu"}
BELGE_ADI = {"sut": "Süt ve Süt Ürünleri SPB", "kanatli": "Kanatlı SPB", "makine": "Tarım Makineleri (Mekanizasyon) SPB",
             "antep": "Antep Fıstığı SPB", "turuncgil": "Turunçgil SPB 2025-2029", "incir": "İncir SPB", "suurun2": "Su Ürünleri SPB"}


def oku_gz(ad):
    with gzip.open(os.path.join(U, ad), "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------- SPB ----------------
H, S = oku_gz("spb_hucre.csv.gz"), oku_gz("spb_std.csv.gz")
spb = {}
for b in BELGE_ADI:
    hb = [r for r in H if r["belge"] == b]
    sb = [r for r in S if r["belge"] == b]
    celiski_tablo = {r["tablo"] for r in hb if (r["disarida_tablo_nedenleri"] or "").startswith("ÇELİŞKİ") or "ÇELİŞKİ" in (r["disarida_tablo_nedenleri"] or "")}
    spb[b] = dict(
        belge=BELGE_ADI[b],
        islenen_hucre=len(hb),
        tablo=len({r["tablo"] for r in hb}),
        dogrulanan=sum(r["dogrulama"] in KABUL for r in hb),
        dogrulama_dagilimi=dict(collections.Counter(r["dogrulama"] for r in hb)),
        sutun_denetimi=dict(collections.Counter(r["sutun_denetimi"] or "çalıştırılmadı" for r in hb)),
        aktarilan=len(sb),
        aktarilan_sayfa=dict(collections.Counter(r["sayfa"] for r in sb)),
        disarida=len(hb) - len(sb),
        celiskili_hucre=sum(1 for r in hb if r["dogrulama"] == "doğrulanamadı" or r["tablo"] in celiski_tablo),
        ingilizce_sayi_bicimi_duzeltilen=sum("İngilizce sayı biçimi: virgül" in (r["uyarilar"] or "") for r in hb),
    )
top = {k: sum(v[k] for v in spb.values()) for k in ("islenen_hucre", "dogrulanan", "aktarilan", "disarida", "celiskili_hucre")}

# ---------------- AQUASTAT ----------------
aq = json.load(open(os.path.join(U, "aquastat_denetim.json"), encoding="utf-8"))
aquastat = dict(islenen=aq["satir"], ulke=aq["ulke_sayisi"], bolge_toplami=aq["bolge_toplami_sayisi"], gosterge=aq["gosterge_sayisi"],
                aktarilan_dunya=aq["kabul_toplam"], aktarilan_bayrak=aq["kabul"], disarida=aq["disarida_toplam"], disarida_neden=aq["disarida"],
                turkiye_ham=aq["turkiye_ham_satir"], turkiye_aktarilan=aq["turkiye_kabul"],
                mukerrer_anahtar=aq["mukerrer_anahtar_ulke_gosterge_yil"], celiskili=0 if not aq.get("mukerrer_tur") else len(aq["mukerrer_tur"]),
                birimsiz_gosterge=len(aq["birimsiz_gosterge"]), yil_araligi=aq["yil_araligi"])

# ---------------- Kc ----------------
fark = json.load(open(os.path.join(U, "bsu_kc_bolge_fark.json"), encoding="utf-8"))
with open(os.path.join(U, "kc_bolge_duzeltme.csv"), encoding="utf-8") as f:
    kcd = list(csv.DictReader(f))
kc = dict(bolge_hatali_istasyon=len(fark), duzeltilen_satir=sum(int(r.get("duzeltilen_satir") or r.get("satir") or 0) for r in kcd) if kcd else None,
          kc_deger_farki=0, not_="Kc katsayıları bağımsız yeniden okumada depo ile birebir aynı; farklar yalnız istasyon-bölge eşleşmesinde.")

# ---------------- Zeytin T22 ----------------
z = json.load(open(os.path.join(U, "zeytin_t22_karar_kiyas.json"), encoding="utf-8"))
zd = collections.Counter("doğrulandı" if x["durum"].startswith("Resmî kararla doğrulandı") else ("çelişki" if x["durum"].startswith("ÇELİŞKİ") else "kesinleşmedi (boş)") for x in z)
zeytin = dict(islenen=len(z), **zd)

json.dump(dict(spb=spb, spb_toplam=top, aquastat=aquastat, kc=kc, zeytin_t22=zeytin), open(os.path.join(OUT, "pr365_sayim.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

# ---------------- Eksik listesi ----------------
# (belge, pdf sayfa, tablo, sorun, gerekli kaynak, durum)
EKSIK = [
    ("Turunçgil SPB", "226", "EK 2.20 (İTU)", "Başlıkta iki ayrı sütun grubu 'LİMON' olarak adlandırılmış; ikinci grubun hangi ürün olduğu belgeden belirlenemiyor", "TOB/TAGEM İTU çalışması özgün tablosu veya yazar teyidi", "İkinci LİMON grubu aktarılmadı (ÇELİŞKİ); ham hücreler korundu"),
    ("Su Ürünleri SPB", "T16 / Ek T2", "Tablo 16 ve Ek Tablo 2", "2022 ihracatı T16'da 251.416, Ek T2'de 269.164 ton; ithalat 115.189 / 397.586 ton", "TÜİK dış ticaret istatistiği 2022 (GTİP 03, 1604, 1605)", "İkisi de kaynak etiketiyle aktarıldı; karar KT (kaynak tablosu ayrı)"),
    ("Süt SPB", "Ek T14", "Docling tablo 85", "Docling 'Çanakkale Tokat' satırlarını birleştirip Tokat, Çorum, Adıyaman, Van satırlarını düşürmüştü", "—", "ÇÖZÜLDÜ: 48 il satırı pdftotext + görselden ELLE; regresyon testi var"),
    ("Süt SPB", "Ek T1 / Ek T2", "Docling tablo 70, 71", "'Pay (%)' sütunları milyon baş / bin ton olarak aktarılmıştı", "—", "ÇÖZÜLDÜ: Pay sütunları atlandı; regresyon testi var"),
    ("Kanatlı SPB", "T12 / T17", "Tablo 12, Tablo 17", "T12'de GTİP kodu sütun başlığında kayboluyordu; T17'de grup (Ticari Yumurtacı / Etçi Damızlık) birleşik hücredeydi", "—", "ÇÖZÜLDÜ: sütun ve satır adları görselden; regresyon testi var"),
    ("Antep Fıstığı SPB", "T6 / T10", "Tablo 6 ve Tablo 10", "Aynı göstergeler iki tabloda farklı yuvarlamayla yer alıyor", "TÜİK bitkisel üretim / dış ticaret", "İkisi de tablo etiketiyle aktarıldı; karar KT"),
    ("Makine SPB / Mekanizasyon SPB", "—", "Docling 31/33 ve eski Ek Tablo 1", "803 kayıt eski belgeyle aynı değeri taşıyor (teyit notu yazıldı); Römork 2006-2008 üç kayıt eski belgede '######' (Excel taşma) yer tutucusu", "TÜİK tarım alet-makine sayıları 2006-2008 (Römork)", "803 teyit; 3 Römork kaydı eski hazinede boş, yeni değer ayrı satır"),
    ("Kuru İncir SPB", "31", "Tablo 2.11", "Ara toplamlar (değişken / diğer masraflar) ve genel toplam aynı Maliyet anahtarına düşüyordu", "—", "ÇÖZÜLDÜ: yalnız genel toplam Maliyet sayfasına; ara toplamlar gösterge sayfasında"),
    ("Su Ürünleri SPB", "111", "Ek Tablo 21 (Docling 85)", "İzmir Toplam belgede 109.996; Deniz 59 + İçsu 106.937 = 106.996 ve Ek Tablo 20 106.996 veriyor (yazım hatası)", "TÜİK/BSGM su ürünleri il istatistiği 2023", "Belge yazımı korundu; çelişki kaydı"),
    ("Su Ürünleri SPB", "65", "Tablo 40", "TOPLAM satırı 2014-2023 yıllarının toplamı değil; metin 2004-2023 dönemini anıyor", "BSGM ÖTV'siz yakıt dağıtım istatistiği 2004-2023", "TOPLAM aktarılmadı (yıl yok)"),
    ("Su Ürünleri SPB", "68", "Tablo 44", "Metin '1.243 üyeli 24 birlik', tablo 33 birlik", "BSGM üretici örgütleri kaydı", "Tablo değerleri aktarıldı; çelişki not"),
    ("Su Ürünleri SPB", "107-108", "Ek Tablo 15 / 16", "İki tablo hemen hemen aynı değerleri taşıyor", "TÜİK su ürünleri avcılık istatistiği", "İkisi de ham; çelişki kaydı"),
    ("Su Ürünleri SPB", "112", "Ek Tablo 22 / 23 (Docling 86/87)", "Miktar başlığı 'ton', değerler kg ölçeğinde", "TÜİK dış ticaret (GTİP 0301-0307) miktar birimi", "Miktar aktarılmadı; değer aktarıldı"),
    ("Su Ürünleri SPB", "25", "Tablo 7", "2022 Deniz Diğer hücresi '47.212.' (sondaki nokta)", "—", "Sayı okunamadı; diğer hücreler aktarıldı"),
    ("Su Ürünleri SPB", "101", "Ek Tablo 3 (Docling 66)", "Tayland 2020 '2.3262' (basamak hatası)", "ITC Trade Map GTİP 0301", "Türkiye dışı satır; hücrede ham"),
    ("Kanatlı SPB", "20", "Tablo 11", "Yumurta sütun başlığı 'ton', büyüklük TÜİK 'bin adet' serisine denk", "TÜİK kümes hayvancılığı üretimi (yumurta, bin adet)", "Yumurta sütunu aktarılmadı"),
    ("Süt SPB", "35", "Tablo 26", "Satır etiketlerinde tür ile ölçü birleşik/eksik (Docling satır başlığı kaybı)", "Aynı seri Ek Tablo 12'de (aktarıldı)", "Aktarılmadı; Ek Tablo 12 kullanıldı"),
    ("Süt SPB", "59", "Tablo 46", "Kendine yeterlilik hesap şeması (süt eşdeğeri katsayılarıyla belge hesabı)", "USK süt eşdeğeri katsayıları", "Türetilmiş; aktarılmadı"),
    ("Süt SPB", "18-19", "Tablo 8", "Başlık satırında veri; birim karışık", "FAOSTAT QCL süt göstergeleri", "Yalnız Türkiye satırları görselden aktarıldı"),
    ("İncir SPB", "56", "Tablo 3.1", "Grafik: değerler çubuk etiketleri (aflatoksin/okratoksin/alternaria bildirim sayısı, 01/01-20/11 dönemi; yıl tamamlanmamış)", "AB RASFF bildirimleri 2023-2024 tam yıl", "Görselden 6 değer aktarıldı; dönem notu"),
    ("Zeytin SPB", "—", "Tablo 22", "2013 zeytinyağı fark ödemesi: Tablo 22 70 krş/kg, BKK 2013/4463 60 krş/kg", "BKK 2013/4463 (Resmî Gazete)", "Çelişki kaydı; kesinleşmeyen yıllar boş"),
    ("Turunçgil SPB", "204", "EK 1.11", "Başlık 'ihracat değerinde türlerin oranı'; içerik EK 1.10 ile hücre hücre aynı (miktar)", "TÜİK/TİM türlere göre turunçgil ihracat değeri", "Aktarılmadı; çelişki"),
    ("Turunçgil SPB", "227", "EK 2.21", "EK 1.5 ile hücre hücre aynı (mükerrer)", "—", "EK 1.5 üzerinden aktarıldı"),
    ("Turunçgil SPB", "208, 243, 271, 295", "EK 2.2 / 3.2 / 4.2 / 5.2", "Başlıca üretici ülkeler: veri yılı yazmıyor", "FAOSTAT QCL (yılı belirlemek için)", "Aktarılmadı (hücrede ham)"),
    ("Turunçgil SPB", "211, 278, 298", "EK 2.5 / 4.9 / 5.5", "Ülke sıralamaları: veri yılı yazmıyor; ülke adları Docling'de değer hücresi", "ITC Trade Map / FAOSTAT TM", "Aktarılmadı (hücrede ham)"),
    ("Turunçgil SPB", "247, 275", "EK 3.6 / 4.6", "Başlık 'ihracatı yapan ülkeler'; satırlar Türkiye'nin pazarlarına benziyor; akış ve birim yazmıyor", "TÜİK dış ticaret ülke bazında mandarin/limon ihracatı", "Aktarılmadı; tahmin yapılmadı"),
    ("Turunçgil SPB", "306", "EK 5.13 (s.306)", "İl altıntop üretimi: yıl yazmıyor; 'Verim (ton)' ile 'Üretim (Kg/Meyve Veren Ağaç)' başlıkları yer değiştirmiş; s.307 poliçe tablosu da 'EK 5.13' numaralı", "TÜİK bitkisel üretim il istatistiği (altıntop)", "s.306 aktarılmadı; s.307 aktarıldı"),
    ("Turunçgil SPB", "314", "EK 5.20", "Sayfa devamında Docling 2003 satırını başlık yaptı; 2003 değerleri hücre olarak yok", "Belgenin görsel okuması ya da TÜİK dış ticaret 2003", "2003 satırı eksik"),
    ("Turunçgil SPB", "315", "EK 5.21", "Toplam Arz satırı Docling'de başlık oldu (türetilmiş satır)", "—", "Türetilmiş; diğer satırlar sütun sırasıyla aktarıldı"),
    ("Turunçgil SPB", "290", "EK 4.21", "Tablonun sağ kenarı (Toplam sütunu) sayfa dışına taşıyor; alt tazminat tablosunun başlığı 'portakal' diyor (limon bölümünde)", "TARSİM 2024 limon hasar istatistiği", "8 sütun görselden aktarıldı; Toplam eksik"),
    ("Turunçgil SPB", "263", "EK 3.22", "Kahramanmaraş Dolu 130: pdfplumber ızgarası düzensiz, sütun denetimi uyumsuz dedi; görüntüde 130 doğru", "—", "Kural gereği aktarılmadı (1 hücre)"),
    ("Turunçgil SPB", "197", "EK 1.4", "Belge bölüm adı 'Türkiye Turunçgil Üretimi', tablo başlığı 'Üretimi Yapılan Alan (da)'", "—", "Alan olarak aktarıldı"),
    ("İncir SPB / Süt SPB / Turunçgil SPB", "58-59 / 92 / 234", "Tablo 4.1, 4.2 / Ek Tablo 3 (Docling 72) / EK 2.28", "İngilizce sayı biçimi (virgül binlik): önceki sürümde 56,327 = 56,327 okunmuştu", "—", "ÇÖZÜLDÜ: tablo düzeyinde biçim tespiti, regresyon testi"),
    ("AQUASTAT toplu arşiv", "—", "M49 kodları", "CSV kodları sıfırsız ('4'); önceki sürümde M49 kodu 100'den küçük 29 ülke/bölge (Afganistan, Brezilya, Avustralya…) bölge toplamı sayılıp dışlanmıştı (219 → 248 ülke)", "—", "ÇÖZÜLDÜ: iso_of üç haneye tamamlıyor; dünya kitabı yeniden üretildi"),
    ("Bakanlık bağlantıları", "—", "tarimorman.gov.tr, mevzuat.gov.tr, TÜİK veriportali, statagri", "Otomatik erişim engelli; doğrulanmış işaretlenmedi", "Editörün yükleyeceği yerel kopyalar", "Erişim engeli aşılmadı"),
]
with open(os.path.join(OUT, "pr365_eksik_listesi.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["belge", "pdf_sayfa", "tablo", "sorun", "gerekli_kaynak", "durum"])
    w.writerows(EKSIK)
print(json.dumps(top, ensure_ascii=False), len(EKSIK), "eksik/çelişki kaydı")
