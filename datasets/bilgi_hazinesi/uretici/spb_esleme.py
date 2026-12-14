"""SPB tablo -> standart hazine sayfası eşleme yapılandırması (yalnız veri).
Anahtar: (belge, tablo). Alanlar:
  s: hedef sayfa; f: sabit/şablon alanlar ({R} satır etiketi, {C} sütun başlığı, {D} yıl olmayan eksen etiketi, {T} tablo başlığı);
  v: değerin yazılacağı alan; kural: [(eksen 'R'|'C'|'D', regex, {alan: değer, '_v': değer alanı, '_atla': neden})] ilk eşleşen uygulanır;
  il: 'R' ise satır etiketi il adıdır; alt: İlçe/alt bölge şablonu; dunya: 'R'|'C' ise yalnız Türkiye satırı/sütunu aktarılır;
  yil: tablo tek yıllıksa yıl; bas: sütun/satır başlığı düzeltmeleri (yalnız sayfa görüntüsüyle doğrulanmış olanlar);
  gorsel: sayfa görüntüsüyle yapılan kontrolün notu; atla: tablo bütünüyle aktarılmaz (neden).
Değerler hiçbir zaman hesaplanmaz; 'Değişim/Pay' gibi türetilmiş sütunlar atlanır."""
import json, os
ILLER = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "iller.json"), encoding="utf-8")))
TURETILMIS = (r"(?i)değişim|değ\.|^pay|pay \(%\)|payı|oran", {"_atla": "türetilmiş sütun (değişim/pay/oran; belge hesabı, aktarılmadı)"})
DEG = ("C", r"(?i)bir önceki yıla göre|değişim|değ\.", {"_atla": "türetilmiş sütun (değişim oranı)"})
PAY = ("C", r"(?i)pay", {"_atla": "türetilmiş sütun (pay)"})
GEN = "SPB sektör göstergesi (ek)"
HV, UV, TC, UF, GF, DP, HP, MV, HM, BM = ("Hayvan varlığı (ek)", "Üretim verim", "Ticaret", "Ürün fiyat", "Girdi fiyat", "Destek politika",
                                         "Hayvan performans", "Makine varlığı", "Hayvancılık maliyet", "Bitkisel maliyet")
OECD = "OECD-FAO Tarımsal Görünüm 2022-2031 kaynaklı piyasa dengesi tablosu; son yıllar Görünüm tahmini içerir ve yıl bazında ayrılamıyor"
CFG = {}
ELLE = {}
def c(b, t, **k):
    CFG[(b, t)] = k

# ===================== SÜT =====================
c("sut", "Tablo 2", s=HV, dunya="R", f=dict(Tür="Süt ineği [TOB Süt SPB T2; FAO]", Birim="bin baş"), v="Sayı", kural=[PAY])
c("sut", "Tablo 3", atla="AB ülkeleri tablosu (Türkiye satırı yok)")
c("sut", "Tablo 6", s=UV, dunya="R", f=dict(Ürün="Süt (toplam) [TOB Süt SPB T6; FAO]", Üretim_birimi="bin ton"), v="Üretim")
c("sut", "Tablo 7", s=UV, dunya="R", f=dict(Ürün="İnek sütü [TOB Süt SPB T7; FAO]", Üretim_birimi="bin ton"), v="Üretim", kural=[PAY])
c("sut", "Tablo 8", atla="başlık satırında veri var (Docling başlık/gövde ayrımı hatalı); yıllar ters sıralı; hücre sayfasında ham olarak duruyor")
for _t in ("Tablo 15", "Tablo 16", "Tablo 17", "Tablo 18"):
    c("sut", _t, atla=OECD)
c("sut", "Tablo 20", s=GEN, yil=2021, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Süt sığırı işletmeleri, ölçek: {R} baş", Gösterge="{C}"), v="Değer",
  kural=[PAY, ("C", r"İşletme", {"Birim": "adet"}), ("C", r"Hayvan", {"Birim": "baş"})])
c("sut", "Tablo 21", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Büyükbaş ve küçükbaş karma yem üretimi", Gösterge="{C}", Birim="ton"), v="Değer")
c("sut", "Tablo 22", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Karma yem üretimi ve hammadde ithalatı", Gösterge="{C}"), v="Değer",
  kural=[("C", r"\(%\)|oran|pay", {"_atla": "türetilmiş sütun (oran)"}), ("C", r"\(ton\)", {"Birim": "ton"}), ("C", r"^$", {"_atla": "başlıksız sütun"})])
c("sut", "Tablo 23", s=GF, f=dict(Girdi="Süt yemi (karma yem, yıllık ortalama)", Para_birimi="TL", Birim="TL/kg", Fiyat_tarihi="yıllık ortalama"), v="Fiyat",
  kural=[("R", r"Değişim", {"_atla": "türetilmiş satır (değişim %)"})],
  gorsel="s.32 görüntüsü: yıl hücresi Fiyat ve Değişim satırlarını kapsayan dikey birleşik hücre; değerler satırlarla birebir.")
c("sut", "Tablo 24", s=HM, f=dict(Tür="Sığır (süt)", Üretim_sistemi="1 litre çiğ süt maliyeti (USK hesaplaması), ay: {R}", Para_birimi="TL (1 litre çiğ süt başına)"), v="Toplam_maliyet",
  gorsel="s.33 görüntüsü: bazı değerler birden çok ayı kapsayan dikey birleşik hücrede tek yazılmış (dönem maliyeti); Docling aynı değeri kapsanan her aya yazdı, bu görüntüyle uyumlu. '-' hücreleri boş (değer yok).",
  not_="")
c("sut", "Tablo 25", s=HV, f=dict(Tür="{C} [TOB Süt SPB T25; TÜİK]", Birim="bin baş"), v="Sayı")
c("sut", "Tablo 26", atla="satır etiketlerinde tür ile ölçü birleşik/eksik (Docling satır başlığı kaybı); aynı seri Ek Tablo 12'de 1991-2022 için var ve o aktarıldı; iki tablo karşılaştırması raporda")
c("sut", "Tablo 27", s=UF, f=dict(Ürün="Çiğ süt", Kalite="%3,6 yağ, %3,2 protein (tablo dipnotu; yıldızlı değerlerde sınıf/hizmet bedeli farkı)", Pazar="Tavsiye fiyatı (USK), dönem: {R}", Para_birimi="TL", Birim="TL/litre"),
  v="Fiyat", gorsel="PDF s.37 görüntüsünden elle okundu (ELLE); yıldızlar dipnot işaretidir: * %3,6 yağ %3,2 protein tavsiye fiyatı, ** %3,5 yağ %3,1 protein, *** 1,44 TL müstahsil fiyatı + 0,09 TL soğutma/hizmet bedeli, **** 25 Ocak 2020 tarihli 31019 sayılı RG sınıflandırması: A 2,90, B 2,85, C 2,80 TL/lt.")
c("sut", "Tablo 28", s=DP, f=dict(Ürün="Hayvancılık", Program="{R}", Para_birimi="TL", Birim="bin TL (toplam ödeme)"), v="Tutar",
  kural=[("R", r"(?i)^toplam|genel toplam", {"Program": "{R} (tablodaki toplam)"})])
c("sut", "Tablo 29", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="{R}", Konu="Süt toplama merkezi sayısı", Gösterge="{C}", Birim="adet"), v="Değer",
  not_="Tabloda yıl yazmıyor; belge 2024 yayını.")
c("sut", "Tablo 30", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Coğrafi işaretli süt ürünü sayısı: {R}", Gösterge="{C}", Birim="adet"), v="Değer",
  not_="Tabloda yıl yazmıyor.")
c("sut", "Tablo 31", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Coğrafi işaretli süt ürünleri, işaret türü: {R}", Gösterge="{C}", Birim="adet"), v="Değer",
  not_="Tabloda yıl yazmıyor.")
c("sut", "Tablo 32", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="{R}", Konu="Süt işleme tesisi sayısı", Gösterge="{C}", Birim="adet"), v="Değer",
  not_="Tabloda yıl yazmıyor.")
c("sut", "Tablo 33", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="İşyeri (girişim) sayısı: {D}", Gösterge="Gıda ve içecek sanayi", Birim="adet"), v="Değer", kural=[DEG])
c("sut", "Tablo 34", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Çalışan sayısı: {D}", Gösterge="Gıda ve içecek sanayi", Birim="kişi"), v="Değer", kural=[DEG])
c("sut", "Tablo 35", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Sanayi üretim değeri: {D}", Gösterge="Gıda ve içecek sanayi", Birim="milyon TL"), v="Değer", kural=[DEG])
c("sut", "Tablo 36", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="{C}", Gösterge="İnek sütü ve sanayiye aktarılan süt"), v="Değer",
  kural=[("C", r"oran", {"_atla": "türetilmiş sütun (oran)"}), ("C", r"bin ton", {"Birim": "bin ton"})])
c("sut", "Tablo 37", s=UV, f=dict(Ürün="{D} [TOB Süt SPB T37]", Üretim_birimi="bin ton"), v="Üretim", kural=[DEG])
for _t, _a in (("Tablo 38", "İhracat"), ("Tablo 39", "İthalat")):
    c("sut", _t, s=TC, f=dict(Ürün="Süt ve süt ürünleri (toplam)", Akış=_a, Partner_ülke="Dünya"), v=None,
      kural=[("C", r"Miktar", {"_v": "Miktar", "Birim": "kg"}), ("C", r"TL", {"_v": "Değer", "Para_birimi": "TL"}),
             ("C", r"Dolar", {"_v": "Değer", "Para_birimi": "ABD doları"}), ("C", r"Euro", {"_v": "Değer", "Para_birimi": "avro"})])
c("sut", "Tablo 40", atla="satır/sütun başlıkları iç içe (İhracat/İthalat × Miktar/Değer TL/$); Docling yalnız 30 hücrede yıl buldu; ham olarak hücre sayfasında")
for _t, _u in (("Tablo 41", "Peynir"), ("Tablo 42", "Tereyağı"), ("Tablo 43", "Yağsız süt tozu"), ("Tablo 44", "Yağlı süt tozu"), ("Tablo 45", "Yoğurt ve ayran")):
    c("sut", _t, s=TC, f=dict(Ürün=_u, Partner_ülke="Dünya"), v=None,
      kural=[("C", r"(?i)ihracat miktar", {"Akış": "İhracat", "_v": "Miktar", "Birim": "ton"}), ("C", r"(?i)ithalat miktar", {"Akış": "İthalat", "_v": "Miktar", "Birim": "ton"}),
             ("C", r"(?i)ihracat \(bin tl\)", {"Akış": "İhracat", "_v": "Değer", "Para_birimi": "bin TL"}), ("C", r"(?i)ithalat \(bin tl\)", {"Akış": "İthalat", "_v": "Değer", "Para_birimi": "bin TL"}),
             ("C", r"(?i)ihracat \(bin dolar\)", {"Akış": "İhracat", "_v": "Değer", "Para_birimi": "bin ABD doları"}), ("C", r"(?i)ithalat \(bin dolar\)", {"Akış": "İthalat", "_v": "Değer", "Para_birimi": "bin ABD doları"})])
c("sut", "Tablo 46", atla="başlık satırında veri var; tablo bir hesap şemasıdır (süt eşdeğeri katsayılarıyla belge hesabı); ham olarak hücre sayfasında")
c("sut", "Tablo 47", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kişi başı tüketim: {D}", Gösterge="Süt ürünleri", Birim="kg/kişi"), v="Değer")
c("sut", "Docling tablo 70", s=HV, dunya="R", f=dict(Tür="Sığır, koyun, keçi, manda toplamı [TOB Süt SPB Ek T1]", Birim="milyon baş"), v="Sayı", kural=[PAY])
c("sut", "Docling tablo 71", s=UV, dunya="R", f=dict(Ürün="Süt (toplam) [TOB Süt SPB Ek T2]", Üretim_birimi="bin ton"), v="Üretim", kural=[PAY])
c("sut", "Docling tablo 72", s=HP, dunya="R", yil=2022, f=dict(Tür="Sağmal hayvan (tür ayrımı yok)", Birim="kg/baş (belgede 'baş/kg' yazıyor)", Dönem="2022"), v="Süt_miktarı",
  not_="Ek Tablo 3 başlığındaki birim 'baş/kg' yazıyor; değerler hayvan başına süt verimi olduğundan kg/baş anlamındadır (birim belgedeki gibi notta).")
for _t in ("Docling tablo 74", "Docling tablo 75", "Docling tablo 76"):
    c("sut", _t, atla="dünya ihracat ülke tablosu (Türkiye satırı yok)")
c("sut", "Docling tablo 79", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Karma yem üretimi: {C}", Gösterge="Büyükbaş ve küçükbaş yemleri", Birim="ton"), v="Değer", kural=[DEG])
c("sut", "Docling tablo 80", s=HV, f=dict(Tür="{C} [TOB Süt SPB Ek T11]", Birim="baş"), v="Sayı")
c("sut", "Docling tablo 81", s=HV, bas={"Sağılan hayvan sayısı (bin": "Sağılan hayvan sayısı (bin baş)", "baş) Süt üretim (bin ton)": "Süt üretim (bin ton)"},
  f=dict(), v=None, gorsel="s.96-97 görüntüsü: üst başlık türü (Koyun/Keçi/Sığır/Manda), alt başlık 'Sağılan hayvan sayısı (bin baş) | Süt üretim (bin ton) | Verim (kg/baş)'; Docling alt başlık metnini hücreler arasında kaydırmıştı, düzeltme görüntüye göre.",
  kural=[("C", r"Sağılan", {"Tür": "{C} [TOB Süt SPB Ek T12]", "Birim": "bin baş", "_v": "Sayı"}),
         ("C", r"Süt üretim", {"_s": UV, "Ürün": "{C0} sütü [TOB Süt SPB Ek T12]", "Üretim_birimi": "bin ton", "_v": "Üretim"}),
         ("C", r"Verim", {"_s": HP, "Tür": "{C0} (sağılan)", "Birim": "kg/baş", "Dönem": "yıllık", "_v": "Süt_miktarı"})])
c("sut", "Docling tablo 83", s=HV, il="R", yil=2019, f=dict(İlçe_veya_alt_bölge="İl geneli", Tür="Sağılan inek: {C} [TOB Süt SPB Ek T13]", Birim="baş"), v="Sayı")
_SUT14 = """Konya | 1.046.354 | 230.933 | 9.600 | 1.286.887
İzmir | 1.049.704 | 89.672 | 11.462 | 1.150.838
Erzurum | 193.047 | 728.238 | 16.562 | 937.847
Diyarbakır | 203.980 | 412.476 | 56.624 | 673.080
Balıkesir | 563.660 | 92.713 | 15.357 | 671.730
Kars | 150.455 | 410.205 | 16.884 | 577.544
Aydın | 479.384 | 54.965 | 16.649 | 550.999
Afyonkarahisar | 410.390 | 92.714 | 10.449 | 513.553
Sivas | 232.890 | 218.043 | 1.018 | 451.952
Aksaray | 390.609 | 52.073 | 429 | 443.111
Ardahan | 25.840 | 385.366 | 9.658 | 420.864
Denizli | 392.535 | 25.567 | 2.014 | 420.116
Kastamonu | 282.617 | 95.033 | 9.722 | 387.372
Ankara | 173.853 | 182.577 | 24.815 | 381.245
Samsun | 144.733 | 196.380 | 29.722 | 370.835
Burdur | 340.504 | 27.518 | 462 | 368.484
Kayseri | 206.791 | 147.507 | 7.866 | 362.163
Muğla | 306.394 | 45.573 | 6.376 | 358.343
Muş | 87.644 | 196.371 | 51.218 | 335.233
Ağrı | 25.278 | 241.738 | 57.904 | 324.920
Niğde | 298.277 | 23.036 | 266 | 321.579
Çanakkale | 296.700 | 17.863 | 6.396 | 320.960
Tokat | 131.372 | 157.751 | 22.019 | 311.142
Çorum | 198.474 | 97.625 | 5.620 | 301.719
Bursa | 243.449 | 51.971 | 3.055 | 298.475
Yozgat | 200.421 | 79.868 | 7.821 | 288.110
Şanlıurfa | 56.846 | 182.004 | 46.612 | 285.463
K. Maraş | 167.207 | 112.950 | 2.335 | 282.492
Adana | 170.087 | 98.993 | 12.697 | 281.777
Manisa | 202.446 | 57.178 | 8.018 | 267.642
Kütahya | 190.729 | 58.268 | 5.701 | 254.697
Edirne | 202.604 | 47.947 | 541 | 251.091
Uşak | 198.890 | 35.367 | 703 | 234.959
Elazığ | 128.526 | 92.449 | 8.617 | 229.591
Gaziantep | 139.882 | 78.702 | 3.176 | 221.760
Antalya | 146.010 | 64.951 | 6.954 | 217.915
Tekirdağ | 206.657 | 10.285 | 634 | 217.576
Malatya | 112.511 | 93.722 | 4.848 | 211.080
Eskişehir | 142.122 | 53.424 | 4.642 | 200.188
Sakarya | 106.463 | 86.695 | 5.247 | 198.405
Kırklareli | 174.553 | 22.031 | 1.084 | 197.668
Isparta | 156.780 | 25.130 | 10.982 | 192.892
Çankırı | 101.529 | 84.723 | 5.551 | 191.803
Trabzon | 46.471 | 141.917 | 1.344 | 189.731
Adıyaman | 103.452 | 74.017 | 8.449 | 185.918
Van | 65.069 | 90.868 | 19.543 | 175.480
Mersin | 99.237 | 71.112 | 2.432 | 172.781
Türkiye | 12.544.507 | 7.473.837 | 764.031 | 20.782.374"""
ELLE[("sut", "Docling tablo 85")] = dict(sayfa=98, gorsel="PDF s.98 pdftotext düzen satırlarından kuruldu: Docling Çanakkale ve Tokat satırlarını tek satırda birleştirmiş ('Çanakkale Tokat' = Çanakkale değerleri), Tokat, Çorum, Adıyaman ve Van satırlarını düşürmüştü. Docling'in okuduğu 172 hücrenin tamamı pdftotext ile aynı; 48 il satırı + Türkiye.", satirlar=[
    (_p[0], _h, _v) for _l in _SUT14.splitlines() for _p in [_l.split(" | ")]
    for _h, _v in zip(("Sığır Sütü (Kültür)", "Sığır Sütü (Kültür Melezi)", "Sığır Sütü (Yerli)", "Toplam Sığır Sütü"), _p[1:])])
c("sut", "Docling tablo 85", s=UV, il="R", yil=2019, il_kontrol=True, bas={"K. Maraş": "Kahramanmaraş"}, f=dict(İlçe_veya_alt_bölge="İl geneli", Ürün="{C} [TOB Süt SPB Ek T14]", Üretim_birimi=None), v="Üretim",
  not_="Birim tablo başlığında ve sütunlarda yazmıyor; birim alanı boş bırakıldı (tahmin edilmedi).", gorsel="s.97 görüntüsü: başlıkta birim yok, kaynak satırı 'Kaynak: TÜİK, 2023'. " + ELLE[("sut", "Docling tablo 85")]["gorsel"])
c("sut", "Docling tablo 86", atla="GTİP kod listesi (sayılar kod, ölçüm değil)")
c("sut", "Docling tablo 88", atla="model seçim (projeksiyon) tablosu")

# ===== Görsel incelemeyle elle okunan tablolar (Docling ızgarası yapıyı bozmuş) =====
# (satır etiketi 'Yıl / dönem', sütun başlığı, belgedeki yazım). spb_hucre bu dizinin pdftotext değer dizisinin sıralı alt dizisi olduğunu denetler.
ELLE[("sut", "Tablo 27")] = dict(sayfa=37, gorsel="PDF s.37 (belge s.36) görüntüsünden okundu: yıl hücreleri dönemleri kapsayan dikey birleşik hücre; Docling yıl etiketlerini birleşik hücrenin ortasındaki satıra yazmış ve 2022'nin iki değerini tek hücrede birleştirmişti.", satirlar=[
    ("2011 / 1 Ocak – 31 Mart", "Çiğ Süt Tavsiye Fiyatı", "0,735"), ("2011 / 1 Nisan-31 Ağustos", "Çiğ Süt Tavsiye Fiyatı", "0,64"),
    ("2011 / 1 Eylül-14 Ekim", "Çiğ Süt Tavsiye Fiyatı", "0,74"), ("2011 / 15 Ekim-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "0,90"),
    ("2012 / 1 Ocak-31 Mart", "Çiğ Süt Tavsiye Fiyatı", "0,80"), ("2012 / 1 Nisan-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "0,90"),
    ("2013 / 1 Ocak-30 Haziran", "Çiğ Süt Tavsiye Fiyatı", "0,90"), ("2013 / 1 Temmuz-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,00"),
    ("2014 / 1-31 Ocak", "Çiğ Süt Tavsiye Fiyatı", "1,00"), ("2014 / 1 Şubat-30 Haziran", "Çiğ Süt Tavsiye Fiyatı", "1,05"),
    ("2014 / 1 Temmuz-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,15"), ("2015 / 1 Ocak -31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,15"),
    ("2016 / 1 Ocak-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,15"), ("2017 / 1 Ocak-31 Temmuz", "Çiğ Süt Tavsiye Fiyatı", "1,21**"),
    ("2017 / 1 Ağustos-30 Eylül", "Çiğ Süt Tavsiye Fiyatı", "1,30*"), ("2017 / 1 Ekim-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,40*"),
    ("2018 / 1-31 Ocak", "Çiğ Süt Tavsiye Fiyatı", "1,40"), ("2018 / 1 Şubat-31 Temmuz", "Çiğ Süt Tavsiye Fiyatı", "1,53***"),
    ("2018 / 1 Ağustos-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "1,70"), ("2019 / 1 Ocak-30 Nisan", "Çiğ Süt Tavsiye Fiyatı", "1,70"),
    ("2019 / 1 Mayıs-14 Kasım", "Çiğ Süt Tavsiye Fiyatı", "2,00"), ("2019 / 15 Kasım-31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "2,30"),
    ("2020* / 1 Ocak - 31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "2,30"), ("2021* / 1 Ocak - 30 Nisan", "Çiğ Süt Tavsiye Fiyatı", "2,80*"),
    ("2021* / 1 Mayıs – 30 Haziran", "Çiğ Süt Tavsiye Fiyatı", "2,80 – 2,90****"), ("2021* / 1 Temmuz – 30 Eylül", "Çiğ Süt Tavsiye Fiyatı", "3,20**"),
    ("2021* / 1 Ekim – 7 Aralık", "Çiğ Süt Tavsiye Fiyatı", "3,20*"), ("2021* / 8 Aralık - 31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "4,70*"),
    ("2022 / 1 Ocak - 31 Mart", "Çiğ Süt Tavsiye Fiyatı", "4,70*"), ("2022 / 1 Nisan - 14 Mayıs", "Çiğ Süt Tavsiye Fiyatı", "5,70**"),
    ("2022 / 15 Mayıs - 14 Ekim", "Çiğ Süt Tavsiye Fiyatı", "7,50**"), ("2022 / 15 Ekim - 31 Aralık", "Çiğ Süt Tavsiye Fiyatı", "8,50*"),
    ("2023 / 1 Ocak - 31 Temmuz", "Çiğ Süt Tavsiye Fiyatı", "8,50*"), ("2023 / 1 Ağustos -", "Çiğ Süt Tavsiye Fiyatı", "11,50*"),
])

# ===================== KANATLI =====================
for _t in ("Tablo 1", "Tablo 8", "Tablo 9"):
    c("kanatli", _t, atla="dünya toplam/ülke tablosu (Türkiye satırı/sütunu yok ya da dünya toplamı)")
c("kanatli", "Tablo 2", s=UV, dunya="C", f=dict(Ürün="Tavuk eti [TOB Kanatlı SPB T2]", Üretim_birimi="bin ton"), v="Üretim")
c("kanatli", "Tablo 3", s=UV, dunya="C", f=dict(Ürün="Tavuk yumurtası [TOB Kanatlı SPB T3]", Üretim_birimi="bin ton"), v="Üretim")
for _t, _u, _a in (("Tablo 4", "Tavuk eti", "İhracat"), ("Tablo 5", "Tavuk eti", "İthalat"), ("Tablo 6", "Tavuk yumurtası (kabuklu)", "İhracat"), ("Tablo 7", "Tavuk yumurtası (kabuklu)", "İthalat")):
    c("kanatli", _t, s=TC, dunya="R", f=dict(Ürün=_u, Akış=_a, Partner_ülke="Dünya", Birim="bin ton"), v="Miktar")
c("kanatli", "Tablo 10", atla="Docling yıl ile ilk değeri birleştirmiş ve sütunları kaydırmış; pdftotext onarımı başlık sayısı uyuşmadığından yapılamadı — ELLE ile görselden")
c("kanatli", "Tablo 11", atla="Docling yıl ile ilk değeri birleştirmiş ve sütunları kaydırmış — ELLE ile görselden")
c("kanatli", "Tablo 12", s=TC, sutun_adi={1: "0207 / İhracat Miktarı (ton)", 2: "0407 / İhracat Miktarı (ton)", 3: "0408 / İhracat Miktarı (ton)",
                                        4: "0207 / İhracat Değeri (bin dolar)", 5: "0407 / İhracat Değeri (bin dolar)", 6: "0408 / İhracat Değeri (bin dolar)"},
  f=dict(Ürün="GTİP {C0}", HS_kodu="{C0}", Partner_ülke="Dünya", Akış="İhracat"), v=None,
  kural=[("C", r"Miktar", {"_v": "Miktar", "Birim": "ton"}), ("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"})],
  not_="GTİP 0207 kanatlı etleri, 0407 kabuklu yumurta, 0408 kabuksuz yumurta/yumurta sarısı.")
CFG[("kanatli", "Tablo 12")]["kural"].insert(0, ("R", r"YIL/GTİP", {"_atla": "başlık satırı (GTİP kodları; ölçüm değil)"}))
c("kanatli", "Tablo 13", s=TC, f=dict(Ürün="Tavuk eti", Akış="İhracat", Partner_ülke="{R}", Birim="ton"), v="Miktar",
  kural=[("R", r"(?i)^toplam|genel toplam", {"Partner_ülke": "Dünya (tablodaki toplam)"})])
c("kanatli", "Tablo 14", s=TC, f=dict(Ürün="Tavuk yumurtası", Akış="İhracat", Partner_ülke="{R}", Birim="ton"), v="Miktar",
  kural=[("R", r"(?i)^toplam|genel toplam", {"Partner_ülke": "Dünya (tablodaki toplam)"})])
c("kanatli", "Tablo 15", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Tavuk eti arz ve kullanımı: {D}", Gösterge="Kanatlı arz-kullanım", Birim="bin ton"), v="Değer")
c("kanatli", "Tablo 16", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kişi başı tüketim: {D}", Gösterge="Kanatlı eti", Birim="kg/kişi"), v="Değer",
  kural=[("C", r"^$", {"_atla": "başlıksız sütun"})])
c("kanatli", "Tablo 17", s=GEN, satir_adi={(25, 4): "Ticari Yumurtacı / İşletme Sayısı", (25, 5): "Ticari Yumurtacı / Kümes Sayısı", (25, 6): "Ticari Yumurtacı / Kapasite",
                                         (25, 7): "Etçi Damızlık / İşletme Sayısı", (26, 1): "Etçi Damızlık / Kümes Sayısı", (26, 2): "Etçi Damızlık / Kapasite"},
  gorsel="PDF s.25-26 pdftotext düzen satırlarıyla kontrol: grup adı (Ticari Yumurtacı, Etçi Damızlık) dikey birleşik hücrede; Docling bazı satırlarda grup adını kaybetmişti (ör. Ticari Yumurtacı Kapasite 2017 = 122.496.016, Etçi Damızlık Kapasite 2017 = 19.789.902). Tablo sayfa sonunda bölünüyor.",
  f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kanatlı işletme ve kümes: {D}", Gösterge="Kanatlı sektör yapısı", Birim="adet (kapasite satırlarında belgedeki birim)"), v="Değer")
c("kanatli", "Tablo 18", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="{R}", Konu="Kanatlı kesimhane sayısı: {C}", Gösterge="Kanatlı kesimhaneleri", Birim="adet"), v="Değer",
  not_="Tabloda yıl yazmıyor.")
c("kanatli", "Tablo 19", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Organik hayvancılık: {C}", Gösterge="Organik hayvancılık", Birim="adet/baş"), v="Değer")
c("kanatli", "Tablo 20", s=GEN, il="R", yil=2022, il_kontrol=True, f=dict(İlçe_veya_alt_bölge="İl geneli", Konu="Organik kanatlı: {C}", Gösterge="Organik kanatlı üretimi"), v="Değer",
cok_kural=True,
  kural=[("R", r"^Pay", {"_atla": "türetilmiş satır (pay %)"}),
         ("R", r"^Kanatlı Toplamı$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye geneli (tablodaki iller toplamı)"}),
         ("R", r"^Hayvancılık Toplamı$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye geneli (tablodaki toplam)", "Konu": "Organik hayvancılık toplamı (tüm türler): {C}"}),
         ("C", r"\(Ton\)", {"Birim": "ton"}), ("C", r"\(Adet\)", {"Birim": "adet"}), ("C", r"Sayısı", {"Birim": "adet"})])
c("kanatli", "Tablo 21", atla="başlık/satır yapısı karmaşık (tek yıl, iç içe satır başlıkları); hücre sayfasında ham olarak")
c("kanatli", "Tablo 22", s=HM, yil=2023, yil_gerekli=False, f=dict(Tür="Broiler (etlik piliç)", Üretim_sistemi="42 günlük maliyet hesabı, kalem: {R}", Para_birimi="% (toplam maliyet içindeki pay)"), v="Toplam_maliyet",
  not_="Değer TL değil, maliyet kalemi payıdır (%). Tabloda yıl yok; kaynak BESD-BİR 2023.")
c("kanatli", "Tablo 23", atla="Docling ızgarası sütun kaydırmış; ELLE ile görselden")
c("kanatli", "Tablo 24", s=GF, f=dict(Girdi="{R}", Para_birimi="TL", Birim="TL/ton", Fiyat_tarihi="yıllık ortalama"), v="Fiyat")
c("kanatli", "Tablo 25", s=UF, f=dict(Ürün="Tavuk eti", Pazar="{R}", Para_birimi="TL", Birim="TL/kg"), v="Fiyat")
c("kanatli", "Tablo 26", s=UF, f=dict(Ürün="Yumurta", Pazar="{R}", Para_birimi="kuruş", Birim="kuruş/adet"), v="Fiyat",
  kural=[("R", r"Maliyet", {"_s": HM, "Tür": "Yumurta tavuğu", "Üretim_sistemi": "yumurta maliyeti (kuruş/adet)", "Para_birimi": "kuruş", "_v": "Toplam_maliyet"})])
c("kanatli", "Tablo 27", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Ürün/yem paritesi: {D}", Gösterge="Kanatlı yem paritesi", Birim="oran (kg yem / kg ürün; belgede TL/kg)"), v="Değer")
c("kanatli", "Tablo 28", s=DP, yil=None, yil_gerekli=False, f=dict(Ürün="Kanatlı", Program="TCZB ve TKK kredisi: {R} — {C}", Uygunluk="{C}"), v="Tutar",
  kural=[("C", r"LİMİT", {"Birim": "TL (kredi üst limiti)"}), ("C", r"İNDİRİM", {"Birim": "% faiz indirimi"})], not_="Tabloda yıl yazmıyor.")
c("kanatli", "Tablo 29", atla="sorun-çözüm metin tablosu (sayılar madde numarası)")
for _t in ("Docling tablo 47", "Docling tablo 48", "Docling tablo 49", "Docling tablo 50"):
    c("kanatli", _t, atla="sorun-çözüm metin tablosu (sayılar madde numarası)")

# ===================== İNCİR =====================
c("incir", "Tablo 2.1", atla="dünya toplamı (Türkiye ayrı değil)")
c("incir", "Tablo 2.2", s=UV, dunya="R", f=dict(Ürün="İncir [TOB İncir SPB T2.2; FAO]", Üretim_birimi="ton"), v="Üretim")
c("incir", "Tablo 2.3", s=TC, dunya="R", yil=2022, f=dict(Ürün="Kuru incir", Akış="İhracat", Partner_ülke="Dünya"), v=None,
  kural=[("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"}), ("C", r"Miktar", {"_v": "Miktar", "Birim": "ton"})])
c("incir", "Tablo 2.4", atla="dünya ithalat ülke tablosu (Türkiye satırı yok)")
c("incir", "Tablo 2.5", s=UV, il="R", yil=2023, f=dict(İlçe_veya_alt_bölge="İl geneli", Ürün="İncir [TOB İncir SPB T2.5; TÜİK]"), v=None,
  kural=[("C", r"Alan", {"_v": "Alan", "Alan_birimi": "da"}), ("C", r"Üretim", {"_v": "Üretim", "Üretim_birimi": "ton"})])
c("incir", "Tablo 2.6", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="İncir ağaç sayısı: {C}", Gösterge="İncir ağaç varlığı", Birim="adet"), v="Değer",
  gorsel="PDF s.15 tablosu: Docling sütunları kaydırmıştı; değerler pdftotext satırlarından, iki sütun (meyve veren / vermeyen yaşta ağaç).")
c("incir", "Tablo 2.7", s=GEN, il="R", yil=2023, f=dict(İlçe_veya_alt_bölge="İl geneli", Konu="İncir ağaç sayısı: {C}", Gösterge="İncir ağaç varlığı", Birim="adet"), v="Değer")
c("incir", "Tablo 2.8", atla="rekolte TAHMİNİ sütunu içerir ve Docling yıl/değer birleştirmiş — ELLE ile görselden (yalnız gerçekleşen ihracat)")
c("incir", "Tablo 2.9", atla="iki sezon × miktar/değer, tarih damgalı kesit; başlık çok katmanlı — ELLE ile görselden")
c("incir", "Tablo 2.10", s=UF, f=dict(Ürün="İncir (ihraç fiyatı)", Pazar="{C}", Para_birimi="ABD doları", Birim="$/ton"), v="Fiyat")
c("incir", "Tablo 2.11", s=BM, yil=2024, yil_gerekli=False, f=dict(Ürün="Kuru incir", Sulu_kuru=None, Para_birimi="TL", Alan_birimi="da"), v=None,
  kural=[("C", r"%", {"_atla": "türetilmiş sütun (pay %)"}), ("R", r"(?i)verim", {"_v": "Verim", "Alan_birimi": "kg/da (verim)"}), ("R", r"(?i)maliyet", {"_v": "Toplam_maliyet", "Para_birimi": "TL/kg (birim maliyet)"}),
         ("R", r"(?i)üretim masrafları toplamı", {"_v": "Toplam_maliyet"}), ("R", r".", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Kuru incir maliyet kalemi: {R}", "Gösterge": "Kuru incir üretim maliyeti", "Birim": "TL/da", "_v": "Değer"})],
  not_="Tabloda yıl yazmıyor; belge 2024 yayını (yıl alanı belge yılı). Kalem kalemleri ve ara toplamlar (değişken masraflar (1), diğer masraflar (2)) 'SPB sektör göstergesi (ek)' sayfasında; Maliyet sayfasına yalnız Üretim Masrafları Toplamı (3=1+2) yazılır (aynı anahtara üç toplam düşmesin).")
c("incir", "Tablo 2.12", s=GEN, yil=2024, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Lisanslı depo: {R}", Gösterge="{C}", Birim="{C}"), v="Değer")
c("incir", "Tablo 3.1", atla="grafik (sayılar çubuk etiketleri); ELLE ile görselden")
c("incir", "Tablo 4.1", s=UV, f=dict(Ürün="Kuru incir [TOB İncir SPB T4.1]", Üretim_birimi="ton"), v="Üretim")
c("incir", "Tablo 4.2", s=UV, f=dict(Ürün="Taze incir [TOB İncir SPB T4.2]", Üretim_birimi="ton"), v="Üretim")
for _t in ("Docling tablo 27", "Docling tablo 29", "Docling tablo 30", "Docling tablo 32"):
    c("incir", _t, atla="sorun-çözüm metin tablosu (sayılar madde numarası)")

# ===================== MAKİNE =====================
for _t in ("Tablo 1", "Tablo 2", "Tablo 3", "Tablo 4"):
    c("makine", _t, s=GEN, dunya="R", yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="{T}", Gösterge="{C}"), v="Değer",
      not_="Tabloda yıl sütunu yok; Türkiye satırı TÜİK kaynaklı (tablo dipnotu).")
for _t in ("Tablo 5", "Tablo 6", "Tablo 7", "Tablo 8"):
    c("makine", _t, atla="dünya ülke ticaret tablosu (Türkiye satırı yok)")
c("makine", "Tablo 9", s=GEN, yil=2022, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Traktör ve ekipman dış ticaretinde grup payı: {R}", Gösterge="{C}", Birim="%"), v="Değer")
for _t, _u, _a in (("Tablo 10", "Traktör", "İhracat"), ("Tablo 11", "Traktör", "İthalat"), ("Tablo 12", "Tarım makinesi ekipmanı", "İhracat"), ("Tablo 13", "Tarım makinesi ekipmanı", "İthalat")):
    c("makine", _t, s=TC, f=dict(Ürün=_u, Akış=_a, Partner_ülke="{R}", Para_birimi="bin ABD doları"), v="Değer",
      kural=[("R", r"(?i)^toplam", {"Partner_ülke": "Dünya (tablodaki toplam)"})])
c("makine", "Tablo 14", s=MV, yil=2022, f=dict(Makine_türü="Traktör", Yaş_grubu="{R}"), v="Adet", kural=[("C", r"Oran", {"_atla": "türetilmiş sütun (oran)"})],
  not_="Tabloda yıl yok; kaynak TARMAKBİR (2022).")
c("makine", "Tablo 15", s=MV, yil=2022, f=dict(Makine_türü="Traktör (25 yaş ve üstü)", Yaş_grubu="{R}"), v="Adet", kural=[("C", r"Oran", {"_atla": "türetilmiş sütun (oran)"})],
  not_="Tabloda yıl yok; kaynak TARMAKBİR (2022).")
c("makine", "Tablo 16", atla="araştırma öncelik metin tablosu")
c("makine", "Tablo 17", atla="başlık satırında veri var (çok yıllı hibe toplamı; Docling başlık/gövde ayrımı hatalı) — ELLE ile görselden")
c("makine", "Tablo 18", s=DP, yil=2023, f=dict(Ürün="Tarım makinesi", Program="KKYDP hibe: {R}"), v="Tutar",
  kural=[("C", r"Proje", {"Birim": "proje sayısı"}), ("C", r"Hibe", {"Birim": "milyon TL", "Para_birimi": "TL"})])
c("makine", "Docling tablo 31", s=MV, f=dict(Makine_türü="{R}"), v="Adet")
c("makine", "Docling tablo 33", s=MV, f=dict(Makine_türü="{R}"), v="Adet")
c("makine", "Docling tablo 35", atla="çok katmanlı başlık (aks × güç sınıfı) ve yıl sütunu veri gibi okunmuş — ELLE/onarım gerekli")
c("makine", "Docling tablo 36", s=MV, f=dict(Makine_türü="Biçerdöver", Yaş_grubu="{C1}"), v="Adet", kural=[("C", r"^Toplam$", {"Yaş_grubu": "Toplam"})])
c("makine", "Docling tablo 37", atla="küresel endüstri büyüklüğü (Türkiye değil)")
c("makine", "Docling tablo 38", atla="bölgesel traktör pazarı (Türkiye değil)")
c("makine", "Docling tablo 39", atla="dünya dış ticaret toplamı (Türkiye değil)")
c("makine", "Docling tablo 40", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Traktör imalatı", Gösterge="Türkiye traktör imalatı", Birim="adet"), v="Değer",
  yan_yana=[2, 4])
c("makine", "Docling tablo 41", s=TC, f=dict(Ürün="Tarım makineleri", Partner_ülke="Dünya", Para_birimi="bin ABD doları"), v="Değer",
  kural=[("C", r"İhracat", {"Akış": "İhracat"}), ("C", r"İthalat", {"Akış": "İthalat"}), ("C", r"Denge", {"_atla": "türetilmiş sütun (denge = ihracat − ithalat)"})])
c("makine", "Docling tablo 42", s=TC, f=dict(Ürün="Traktör", Akış="İhracat", Partner_ülke="Dünya"), v=None,
  kural=[("C", r"Adet", {"_v": "Miktar", "Birim": "adet"}), ("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"})], yan_yana=[3])
c("makine", "Docling tablo 43", s=TC, f=dict(Ürün="Traktör", Akış="İthalat", Partner_ülke="Dünya"), v=None,
  kural=[("C", r"Adet", {"_v": "Miktar", "Birim": "adet"}), ("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"})], yan_yana=[3])
c("makine", "Docling tablo 44", s=TC, f=dict(Ürün="Tarım makinesi ekipmanı", Akış="İhracat", Partner_ülke="Dünya", Para_birimi="bin ABD doları"), v="Değer",
  yan_yana=[2])
c("makine", "Docling tablo 45", s=TC, f=dict(Ürün="Tarım makinesi ekipmanı", Akış="İthalat", Partner_ülke="Dünya", Para_birimi="bin ABD doları"), v="Değer",
  yan_yana=[2])
c("makine", "Docling tablo 46", atla="Docling yıl ile değeri birleştirmiş (yan yana sütunlar) — ELLE/onarım gerekli")
c("makine", "Docling tablo 47", s=MV, f=dict(Makine_türü="Traktör ({C})"), v="Adet", yan_yana=[3, 6])
c("makine", "Docling tablo 48", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Tarım makineleri sektöründe firma sayısı", Gösterge="Tarım makineleri sanayi", Birim="adet"), v="Değer")
c("makine", "Docling tablo 49", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Tarım makineleri sektöründe istihdam", Gösterge="Tarım makineleri sanayi", Birim="kişi"), v="Değer")
c("makine", "Docling tablo 50", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Makine sanayisinde yerli patent ve faydalı model: {D}", Gösterge="Patent", Birim="adet"), v="Değer")
c("makine", "Docling tablo 51", s=MV, f=dict(Makine_türü="Biçerdöver"), v=None, kural=[("C", r"Biçerdöver", {"_v": "Adet"}), ("C", r".", {"_atla": "projeksiyon girdi değişkeni (alan/kur); ilgili sayfalarda TÜİK'ten var"})],
  not_="Ek Tablo 18 projeksiyon girdisidir ama değerleri gerçekleşmiş TÜİK serisidir (2001-2022).")
c("makine", "Docling tablo 52", s=MV, f=dict(Makine_türü="Traktör"), v=None,
  kural=[("C", r"Varlığı", {"_v": "Adet"}), ("C", r"Üretim", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Traktör üretimi", "Gösterge": "Traktör", "Birim": "adet", "_v": "Değer"}),
         ("C", r"İhracat", {"_s": TC, "Ürün": "Traktör", "Akış": "İhracat", "Partner_ülke": "Dünya", "Birim": "adet", "_v": "Miktar"}),
         ("C", r"İthalat", {"_s": TC, "Ürün": "Traktör", "Akış": "İthalat", "Partner_ülke": "Dünya", "Birim": "adet", "_v": "Miktar"}),
         ("C", r".", {"_atla": "projeksiyon girdi değişkeni (alan/kur); ilgili sayfalarda TÜİK'ten var"})],
  not_="Ek Tablo 19 projeksiyon girdisidir ama değerleri gerçekleşmiş seridir (2001-2022).")

# ===================== ANTEP FISTIĞI =====================
c("antep", "Tablo 1", atla="istatistiki sınıflandırma kod tablosu")
c("antep", "Tablo 2", atla="dünya toplamı (Türkiye ayrı değil)")
c("antep", "Tablo 3", s=UV, dunya="C", f=dict(Ürün="Antep fıstığı [TOB Antep Fıstığı SPB T3; FAO]", Üretim_birimi="bin ton"), v="Üretim",
  gorsel="PDF s.15: Docling yılı son sütuna kaydırmıştı; değerler pdftotext satırlarından, başlık sırası pdftotext başlık satırıyla aynı.")
c("antep", "Tablo 4", s=UV, dunya="C", f=dict(Ürün="Antep fıstığı [TOB Antep Fıstığı SPB T4; TÜİK]", Alan_birimi="bin ha"), v="Alan",
  gorsel="PDF s.16: Docling sütunları kaydırmıştı; değerler pdftotext satırlarından; Türkiye sütunu TÜİK kaynaklı (yıldız dipnotu).")
for _t, _a, _o in (("Tablo 5", "İhracat", "m"), ("Tablo 6", "İhracat", "d"), ("Tablo 7", "İthalat", "m"), ("Tablo 8", "İthalat", "d")):
    c("antep", _t, s=TC, dunya="R", f=dict(Ürün=f"Antep fıstığı [TOB Antep Fıstığı SPB {_t.replace('Tablo ', 'T')}; ülke karşılaştırması]", Akış=_a, Partner_ülke="Dünya", **({"Birim": "bin ton"} if _o == "m" else {"Para_birimi": "milyon ABD doları"})), v="Miktar" if _o == "m" else "Değer")
c("antep", "Tablo 9", s=GEN, sutun_adi={1: "Meyve veren ağaç (bin adet)", 2: "Meyve vermeyen ağaç (bin adet)", 3: "Üretim miktarı (bin ton)", 4: "Bir önceki yıla göre üretimdeki değişim (%)"},
  f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Antep fıstığı: {C}", Gösterge="Antep fıstığı ağaç ve üretim"), v="Değer",
  kural=[("C", r"değişim", {"_atla": "türetilmiş sütun (değişim %)"}), ("C", r"Üretim", {"_s": UV, "Ürün": "Antep fıstığı [TOB Antep Fıstığı SPB T9; TÜİK]", "Üretim_birimi": "bin ton", "_v": "Üretim"}),
         ("C", r"ağaç", {"Birim": "bin adet"})],
  gorsel="PDF s.20 görüntüsü: sütunlar Yıl | Meyve veren | Meyve vermeyen | Üretim miktarı (bin ton) | Değişim (%); Docling 3. sütun başlığını değişim sütununa kaydırmıştı, düzeltme görüntüye göre.")
c("antep", "Tablo 10", s=TC, f=dict(Ürün="Antep fıstığı [TOB Antep Fıstığı SPB T10]", Partner_ülke="Dünya"), v=None,
  kural=[("C", r"İhracat Miktar", {"Akış": "İhracat", "_v": "Miktar", "Birim": "ton"}), ("C", r"İhracat Değer", {"Akış": "İhracat", "_v": "Değer", "Para_birimi": "milyon ABD doları"}),
         ("C", r"İthalat Miktar", {"Akış": "İthalat", "_v": "Miktar", "Birim": "ton"}), ("C", r"İthalat Değer", {"Akış": "İthalat", "_v": "Değer", "Para_birimi": "milyon ABD doları"})],
  gorsel="PDF s.21 görüntüsü: Docling sütunları kaydırmıştı; değerler pdftotext satırlarından. 2005* ve 2010** yılları farklı GTİP kapsamıdır (dipnot: 2005 kabuklu+kabuksuz, 2010 taze/kurutulmuş).")
for _t, _a, _o in (("Tablo 11", "İhracat", "m"), ("Tablo 12", "İhracat", "d"), ("Tablo 13", "İthalat", "m"), ("Tablo 14", "İthalat", "d")):
    _b = {"Tablo 11": {"Birim": "ton"}, "Tablo 12": {"Para_birimi": "milyon ABD doları"}, "Tablo 13": {"Birim": "kg"}, "Tablo 14": {"Para_birimi": "bin ABD doları"}}[_t]
    c("antep", _t, s=TC, f=dict(Ürün="Antep fıstığı", Akış=_a, Partner_ülke="{R}", **_b), v="Miktar" if _o == "m" else "Değer",
      kural=[("R", r"(?i)^toplam", {"Partner_ülke": "Dünya (tablodaki toplam)"})])
c("antep", "Tablo 15", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kişi başı antep fıstığı tüketimi", Gösterge="Tüketim", Birim="kg/kişi"), v="Değer",
  kural=[("R", r"önceki", {"_atla": "türetilmiş satır (değişim %)"})])
c("antep", "Tablo 16", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Antep fıstığı kendine yeterlilik oranı", Gösterge="Kendine yeterlilik", Birim="%"), v="Değer",
  not_="Oran belgede yazılı değerdir (belge hesabı); burada yeniden hesaplanmadı.")
c("antep", "Tablo 17", s=UV, il="R", yil=2024, il_kontrol=True, f=dict(İlçe_veya_alt_bölge=None, Ürün="Antep fıstığı [TOB Antep Fıstığı SPB T17; TÜİK]"), v=None,
  kural=[("C", r"Alan", {"_v": "Alan", "Alan_birimi": "da"}), ("C", r"Verim", {"_v": "Verim", "Verim_birimi": "kg/da"}), ("C", r"Üretim", {"_v": "Üretim", "Üretim_birimi": "ton"})])
c("antep", "Tablo 18", s=UF, yan_yana=3, sutun_adi={1: "Fiyat ($)", 2: "Fiyat (TL)"}, f=dict(Ürün="Antep fıstığı", Pazar="Tüketici fiyatı (TÜİK)"), v="Fiyat",
  kural=[("C", r"\$", {"Para_birimi": "ABD doları", "Birim": "$/kg"}), ("C", r"TL", {"Para_birimi": "TL", "Birim": "TL/kg"})],
  gorsel="PDF s.27 görüntüsü: tablo yan yana iki yarı (2003-2012 | 2014-2023), her yarıda Yıl | Fiyat ($) | Fiyat (TL). 2013 satırı sayfa sonunda bölünmüş: PDF s.28'in ilk satırında (sol yarı) 5,91 $ ve 11,23 TL; Docling bu devam satırının sütun başlığını boş bırakmıştı, sütun adları sol yarının başlığından (s.28 grafiğinde 2013 = 5.9 $/kg ile uyumlu).")
c("antep", "Tablo 19", s=GEN, yil=2024, f=dict(İlçe_veya_alt_bölge="Şanlıurfa", Konu="Antep fıstığı üretim maliyeti kalemi: {R}", Gösterge="Üretim maliyeti (Şanlıurfa)", Birim="TL/da"), v="Değer",
  kural=[("R", r"(?i)verim", {"Birim": "kg/da"}), ("R", r"(?i)ürün maliyeti", {"Birim": "TL/kg"}), ("C", r"^$", {"_atla": "başlıksız sütun (pay)"})])
c("antep", "Tablo 20", s=DP, yil=None, yil_gerekli=False, f=dict(Ürün="Meyve/antep fıstığı", Program="TCZB ve TKK kredisi: {R} — {C}", Uygunluk="{C}"), v="Tutar",
  kural=[("C", r"Limit", {"Birim": "TL (kredi üst limiti)"}), ("C", r"İndirim", {"Birim": "% faiz/kâr payı indirimi"})], not_="Tabloda yıl yazmıyor.")
c("antep", "Tablo 22", atla="sorun-eylem metin tablosu")

# ===================== ELLE: sayfa görüntüsüyle satır satır karşılaştırılarak okunan tablolar =====================
def _yil_tablo(metin, basliklar):
    """Görüntüden doğrulanan 'Yıl d1 d2 ...' satırlarını (satır etiketi, sütun başlığı, belgedeki yazım) üçlülerine çevirir."""
    out = []
    for l in metin.strip().splitlines():
        p = l.split()
        assert len(p) == len(basliklar) + 1, l
        out += [(p[0], h, v) for h, v in zip(basliklar, p[1:])]
    return out

ELLE[("kanatli", "Tablo 10")] = dict(sayfa=19, gorsel="PDF s.19 (belge s.10) görüntüsüyle satır satır karşılaştırıldı: Docling 'Yıl' hücresini ilk değerle birleştirmişti; değerler sayfa görüntüsündeki gibidir.", satirlar=_yil_tablo("""
2000 64.709 193.459 3.682 1.497 1.104 264.451
2005 60.276 257.221 3.697 1.067 656 322.917
2010 70.934 163.985 2.942 716 397 238.974
2011 78.957 158.917 2.563 680 382 241.499
2012 84.677 169.034 2.761 676 357 257.505
2013 88.721 177.433 2.925 755 368 270.202
2014 93.751 199.976 2.990 912 400 298.029
2015 98.597 213.658 2.828 851 398 316.332
2016 108.689 220.322 3.183 933 414 333.541
2017 121.556 221.245 3.872 978 492 348.144
2018 124.055 229.507 4.043 1.080 533 359.218
2019 120.725 221.842 4.541 1.157 520 348.785
2020 121.303 258.046 4.798 1.374 560 386.081
2021 121.001 270.393 4.704 1.478 540 398.115
2022 109.806 251.290 3.670 1.386 432 366.584
""", ["Yumurta Tavuğu", "Et Tavuğu", "Hindi", "Kaz", "Ördek ve Beç Tavuğu", "Toplam"]))
ELLE[("kanatli", "Tablo 11")] = dict(sayfa=20, gorsel="PDF s.20 (belge s.11) görüntüsüyle satır satır karşılaştırıldı. 'Tavuk Yumurtası (ton)' başlığı belgede böyle yazıyor; değerin büyüklüğü (2022: 19.808.539) TÜİK'in 'bin adet' serisine karşılık geliyor — birim çelişkisi, bu sütun standart sayfalara aktarılmadı.", satirlar=_yil_tablo("""
2010 843.898 1.444.059 3.657 31.965 11.840.397
2011 963.245 1.613.309 4.044 36.331 12.954.686
2012 1.047.783 1.723.919 4.764 41.931 14.910.773
2013 1.060.674 1.758.361 4.575 39.628 16.496.751
2014 1.109.745 1.894.668 5.175 48.663 17.145.388
2015 1.118.718 1.909.276 5.360 52.723 16.727.509
2016 1.101.570 1.879.019 4.664 46.502 18.097.605
2017 1.228.445 2.136.733 5.219 52.363 19.281.196
2018 1.228.533 2.156.669 6.780 69.536 19.643.711
2019 1.207.088 2.138.449 6.186 59.639 19.898.126
2020 1.200.708 2.136.263 6.063 58.211 19.788.064
2021 1.243.407 2.245.770 5.170 51.301 19.297.590
2022 1.347.726 2.417.996 5.593 53.647 19.808.539
""", ["Kesilen tavuk sayısı (bin adet)", "Tavuk eti (ton)", "Kesilen hindi sayısı (bin adet)", "Hindi eti (ton)", "Tavuk Yumurtası (ton)"]))
ELLE[("kanatli", "Tablo 23")] = dict(sayfa=31, gorsel="PDF s.31-32 (belge s.22-23) görüntüsüyle satır satır karşılaştırıldı; mısır sütunları binlik ayırıcısız (4310 = 4.310 bin ton), soya ithalatı binlik noktalı (1.756 = 1.756 bin ton) — ikisi de 'bin ton'.", satirlar=_yil_tablo("""
2010 4310 436 90,8 87 1.756 4,70
2011 4200 373 91,8 102 1.298 7,30
2012 4600 800 85,2 122 1.195 9,27
2013 5900 1546 79,2 180 1.074 14,35
2014 5950 1422 80,7 150 2.008 6,95
2015 6400 1485 81,2 161 2.255 6,66
2016 6400 531 92,3 165 2.175 7,05
2017 5900 2052 74,2 140 2.341 5,64
2018 5700 2119 72,9 140 2.660 5,00
2019 6000 3588 62,6 150 2.637 5,38
2020 6500 2062 75,9 155 2.946 5,01
2021 6750 2098 76,3 182 2.631 6,47
2022 8500 2978 74,1 155 2.981 4,94
""", ["Mısır Üretimi", "Mısır İthalatı", "Mısır Kendine Yeterlik %", "Soya Üretimi", "Soya İthalatı", "Soya Kendine Yeterlik %"]))

c("kanatli", "Tablo 10", s=HV, f=dict(Tür="{C} [TOB Kanatlı SPB T10; TÜİK]", Birim="bin adet"), v="Sayı", gorsel=ELLE[("kanatli", "Tablo 10")]["gorsel"])
c("kanatli", "Tablo 11", s=HP, f=dict(), v="Değer", gorsel=ELLE[("kanatli", "Tablo 11")]["gorsel"],
  kural=[("C", r"Yumurta", {"_atla": "birim çelişkisi: başlık 'ton', büyüklük TÜİK 'bin adet' serisine denk (eksik listesinde)"}),
         ("C", r"Kesilen tavuk", {"_s": HV, "Tür": "Kesilen tavuk [TOB Kanatlı SPB T11; TÜİK]", "Birim": "bin adet", "_v": "Sayı"}),
         ("C", r"Kesilen hindi", {"_s": HV, "Tür": "Kesilen hindi [TOB Kanatlı SPB T11; TÜİK]", "Birim": "bin adet", "_v": "Sayı"}),
         ("C", r"Tavuk eti", {"_s": UV, "Ürün": "Tavuk eti [TOB Kanatlı SPB T11; TÜİK]", "Üretim_birimi": "ton", "_v": "Üretim"}),
         ("C", r"Hindi eti", {"_s": UV, "Ürün": "Hindi eti [TOB Kanatlı SPB T11; TÜİK]", "Üretim_birimi": "ton", "_v": "Üretim"})])
c("kanatli", "Tablo 23", s=UV, f=dict(), v="Üretim", gorsel=ELLE[("kanatli", "Tablo 23")]["gorsel"],
  kural=[("C", r"Yeterlik", {"_atla": "türetilmiş sütun (kendine yeterlik = üretim/(üretim+ithalat))"}),
         ("C", r"Mısır Üretimi", {"Ürün": "Mısır (dane) [TOB Kanatlı SPB T23; TÜİK]", "Üretim_birimi": "bin ton"}),
         ("C", r"Soya Üretimi", {"Ürün": "Soya fasulyesi [TOB Kanatlı SPB T23; TÜİK]", "Üretim_birimi": "bin ton"}),
         ("C", r"Mısır İthalatı", {"_s": TC, "Ürün": "Mısır (GTİP 100590000019)", "Akış": "İthalat", "Partner_ülke": "Dünya", "Birim": "bin ton", "_v": "Miktar"}),
         ("C", r"Soya İthalatı", {"_s": TC, "Ürün": "Soya fasulyesi (GTİP 120190000000)", "Akış": "İthalat", "Partner_ülke": "Dünya", "Birim": "bin ton", "_v": "Miktar"})])

def _parcali(metin):
    """Yan yana 'Yıl Değer Yıl Değer ...' satırlarını, belgedeki okuma sırasıyla (satır satır) üçlülere çevirir."""
    out = []
    for l in metin.strip().splitlines():
        p = l.split()
        assert len(p) % 2 == 0, l
        out += [(p[i], "Adet", p[i + 1]) for i in range(0, len(p), 2)]
    return out

ELLE[("makine", "Docling tablo 46")] = dict(sayfa=86, kaynak="TARMAKBİR (2022)", gorsel="PDF s.86 (belge s.74) Ek Tablo 1 görüntüsüyle satır satır karşılaştırıldı: beş yan yana 'Yıllar | Adet' parçası; Docling ilk parçada yılı değerle birleştirmişti.", satirlar=_parcali("""
1960 476 1973 37.778 1986 28.098 1999 22.964 2012 50.320
1961 668 1974 29.722 1987 25.837 2000 29.365 2013 52.285
1962 1.017 1975 51.630 1988 28.770 2001 11.457 2014 59.458
1963 7.982 1976 77.307 1989 18.261 2002 6.810 2015 66.788
1964 7.006 1977 71.684 1990 29.110 2003 16.636 2016 70.205
1965 6.419 1978 32.243 1991 21.725 2004 29.583 2017 72.949
1966 8.969 1979 15.383 1992 23.846 2005 34.996 2018 48.044
1967 13.976 1980 20.500 1993 31.589 2006 39.706 2019 25.839
1968 15.118 1981 25.817 1994 24.951 2007 34.399 2020 48.268
1969 13.412 1982 33.338 1995 43.706 2008 27.022 2021 64.070
1970 7.518 1983 35.349 1996 49.297 2009 13.758 2022 66.943
1971 15.687 1984 42.454 1997 54.731 2010 36.072
1972 22.893 1985 31.574 1998 53.922 2011 60.466
"""))
c("makine", "Docling tablo 46", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Traktör pazarı (yurt içi satış)", Gösterge="Türkiye traktör pazarı", Birim="adet"), v="Değer",
  gorsel=ELLE[("makine", "Docling tablo 46")]["gorsel"], not_="Birincil kaynak TARMAKBİR (2022); TARMAKBİR'e doğrudan erişim engelli, değer yalnız SPB'den.")

ELLE[("makine", "Docling tablo 35")] = dict(sayfa=81, kaynak="TOB (2022); TÜİK (2022)", gorsel="PDF s.81 (belge s.69) Ek Tablo 2 (Türkiye'de Traktör Varlığı 1988-2022) görüntüsüyle satır satır karşılaştırıldı: üç katmanlı başlık (Tek akslı / İki akslı / Paletli × beygir gücü sınıfı). Dipnot: 'Veriler 2002 yılından itibaren yeniden düzenlenmiştir' — 2002 öncesi '50+' sınıfı, sonrası '51-70' ve '70 +' sınıfları; '-' hücreleri boştur.", satirlar=_yil_tablo("""
1988 654.636 623 1.311 2.655 16.741 62.230 351.210 219.545 - - 321
1989 672.845 1.169 1.326 3.623 17.704 64.494 358.620 225.556 - - 353
1990 692.454 1.234 1.570 3.175 17.841 66.696 364.052 237.579 - - 307
1991 704.373 968 2.334 3.200 20.194 66.288 366.159 244.910 - - 320
1992 725.933 951 2.432 3.352 20.595 68.540 373.162 256.601 - - 300
1993 746.283 1.047 2.714 3.321 20.539 69.239 379.835 269.253 - - 335
1994 757.505 1.033 2.946 2.770 19.499 68.945 384.160 277.850 - - 302
1995 776.863 1.022 3.445 2.841 19.960 72.535 389.023 287.616 - - 421
1996 807.303 1.075 4.620 2.960 19.838 75.116 401.360 301.935 - - 399
1997 874.995 2.370 4.501 2.631 19.967 78.240 424.128 342.709 - - 449
1998 902.513 1.449 5.826 3.271 20.371 78.796 434.018 358.456 - - 326
1999 924.471 1.323 6.783 3.439 20.311 78.094 437.928 376.092 - - 501
2000 941.835 2.049 7.882 3.776 20.409 77.364 446.541 383.424 - - 390
2001 948.416 2.048 8.727 4.243 19.955 74.533 450.452 388.098 - - 360
2002 970.083 2.994 15.689 4.149 19.962 75.359 449.139 - 356.943 45.668 180
2003 997.620 3.098 10.896 4.104 21.155 78.621 459.383 - 368.549 51.668 146
2004 1.009.065 3.220 11.784 3.904 21.075 77.747 458.677 - 376.108 56.349 201
2005 1.022.365 2.848 13.321 3.495 20.264 77.205 460.336 - 382.448 62.237 211
2006 1.037.383 3.094 11.743 3.480 19.716 76.340 465.926 - 390.904 65.972 208
2007 1.056.128 3.852 13.156 4.352 19.260 76.514 469.201 - 399.528 70.029 236
2008 1.070.746 4.096 13.675 6.027 19.635 76.670 471.817 - 401.791 76.817 218
2009 1.073.538 4.403 16.422 4.853 20.494 76.507 465.237 - 404.032 81.386 204
2010 1.096.683 5.235 20.176 5.344 19.997 72.411 471.531 - 414.977 86.813 199
2011 1.125.001 8.212 27.283 5.578 21.244 72.668 476.010 - 422.389 91.411 206
2012 1.178.253 9.450 36.188 5.696 20.704 71.989 488.877 - 438.623 106.522 204
2013 1.213.560 10.889 42.476 5.937 20.153 71.165 493.462 - 451.292 118.000 186
2014 1.243.300 14.383 51.492 6.247 20.906 69.223 493.914 - 461.399 125.536 200
2015 1.260.358 14.856 54.604 6.252 21.181 68.074 491.828 - 468.060 135.297 206
2016 1.273.531 15.736 57.131 6.448 21.274 66.825 489.621 - 475.665 140.699 132
2017 1.306.736 16.589 59.061 6.432 20.527 65.866 492.343 - 493.660 152.133 125
2018 1.332.149 17.129 60.707 6.554 20.886 66.104 493.144 - 505.087 162.425 113
2019 1.354.912 17.512 62.178 6.589 20.513 65.496 495.375 - 513.035 174.105 109
2020 1.442.909 19.416 73.782 6.969 20.944 68.157 517.899 - 544.909 190.677 156
2021 1.481.461 20.517 79.658 6.853 20.841 68.730 523.718 - 555.536 205.488 120
2022 1.526.769 20.008 84.568 6.384 20.212 68.045 532.393 - 570.629 224.408 122
""", ["Toplam", "Tek akslı / 1-5 BG", "Tek akslı / 5+ BG", "İki akslı / 1-10 BG", "İki akslı / 11-24 BG", "İki akslı / 25-34 BG",
      "İki akslı / 35-50 BG", "İki akslı / 50+ BG", "İki akslı / 51-70 BG", "İki akslı / 70 + BG", "Paletli (tırtıllı)"]))
c("makine", "Docling tablo 35", s=MV, f=dict(Makine_türü="Traktör: {C}"), v="Adet", gorsel=ELLE[("makine", "Docling tablo 35")]["gorsel"],
  kural=[("C", r"^Toplam$", {"Makine_türü": "Traktör (toplam)"})])

ELLE[("makine", "Docling tablo 48")] = dict(sayfa=86, kaynak="2012-2021: TÜİK Yıllık Sanayi ve Hizmet İstatistikleri (2022); 2022: TOBB (2022)", gorsel="PDF s.86 (belge s.74) Ek Tablo 3 görüntüsüyle karşılaştırıldı: 2012-2021 değerleri dipnot 1 (TÜİK), 2022 değeri dipnot 2 (TOBB) kaynaklı ayrı satırda — iki seri farklı kaynaktan.", satirlar=[
    (str(y), "Firma sayısı (kaynak: TÜİK YSHİ)", v) for y, v in zip(range(2012, 2022), "989 1.069 1.190 1.314 1.434 1.458 1.507 1.491 1.595 1.847".split())] + [("2022", "Firma sayısı (kaynak: TOBB)", "1.290")])
ELLE[("makine", "Docling tablo 49")] = dict(sayfa=87, kaynak="2012-2021: TÜİK Yıllık Sanayi ve Hizmet İstatistikleri (2022); 2022: TOBB (2022)", gorsel="PDF s.87 Ek Tablo 4 pdftotext satırlarıyla karşılaştırıldı: 2012-2021 dipnot 1 (TÜİK), 2022 dipnot 2 (TOBB) ayrı satırda — farklı kaynak, seri kırılması.", satirlar=[
    (str(y), "İstihdam (kaynak: TÜİK YSHİ)", v) for y, v in zip(range(2012, 2022), "17.055 17.226 19.090 21.308 22.293 22.767 23.134 19.957 21.859 26.164".split())] + [("2022", "İstihdam (kaynak: TOBB)", "43.126")])
c("makine", "Docling tablo 48", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Tarım makineleri ve teknolojileri sektöründe firma sayısı", Gösterge="{C}", Birim="adet"), v="Değer", gorsel=ELLE[("makine", "Docling tablo 48")]["gorsel"])
c("makine", "Docling tablo 49", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Tarım makineleri sektöründe istihdam", Gösterge="{C}", Birim="kişi"), v="Değer", gorsel=ELLE[("makine", "Docling tablo 49")]["gorsel"])

def _blok(bloklar, yillar):
    """[(blok adı, [(satır adı, 'd1 d2 ...'), ...]), ...] -> (blok / satır, yıl, değer) üçlüleri (belgedeki okuma sırası)."""
    out = []
    for ad, satirlar in bloklar:
        for sa, deg in satirlar:
            d = deg.split()
            assert len(d) == len(yillar), (ad, sa)
            out += [(f"{ad} / {sa}", str(y), v) for y, v in zip(yillar, d)]
    return out

ELLE[("sut", "Tablo 40")] = dict(sayfa=51, gorsel="PDF s.51-52 (belge s.50-51) görüntüsüyle satır satır karşılaştırıldı: iç içe başlık (İhracat/İthalat × ürün bloğu × Miktar/Değer TL/Değer $); birimler başlıkta: miktar ton, değer 1000 TL ve 1000 $. Paket süt ithalatı tabloda yok.", satirlar=_blok([
    ("İhracat / Paket süt (401.10-401.20)", [("Miktar", "10.091 11.363 8.878 13.460 33.485 39.429 26.628 21.028 13.432 13.042"),
                                         ("Değer (TL)", "15.070 19.808 19.068 28.806 78.119 120.461 83.215 83.077 73.237 155.906"),
                                         ("Değer ($)", "7.882 8.960 6.865 9.525 21.752 24.665 14.708 11.852 8.329 9.360")]),
    ("İhracat / Krema (401.40-401.50)", [("Miktar", "6.915 7.146 4.847 2.680 3.084 6.080 7.550 3.210 3.462 4.000"),
                                      ("Değer (TL)", "29.901 39.820 31.142 21.834 26.357 52.479 61.190 57.249 67.563 179.871"),
                                      ("Değer ($)", "15.622 18.146 11.474 7.148 7.178 10.865 10.785 8.210 7.500 10.544")]),
    ("İhracat / Yoğunlaştırılmış süt (402.91-402.99)", [("Miktar", "868 877 1.302 2.124 4.232 4.600 4.081 2.014 1.561 2.273"),
                                                     ("Değer (TL)", "6.421 7.013 10.240 12.933 18.370 21.120 25.515 29.368 34.965 91.297"),
                                                     ("Değer ($)", "3.384 3.186 3.722 4.283 5.008 4.425 4.483 4.134 3.792 5.435")]),
    ("İthalat / Krema (401.40-401.50)", [("Miktar", "1.058 1.224 1.293 1.356 1.632 1.952 1.881 1.246 887 1.107"),
                                      ("Değer (TL)", "5.960 8.709 9.434 10.428 17.095 27.973 30.437 24.466 21.781 64.666"),
                                      ("Değer ($)", "3.091 4.009 3.438 3.458 4.677 5.934 5.363 3.573 2.528 3.795")]),
    ("İthalat / Yoğunlaştırılmış süt (402.91-402.99)", [("Miktar", "50 325 159 216 106 88 47 134 55 149"),
                                                     ("Değer (TL)", "249 420 796 1.356 673 801 456 3.432 972 6.594"),
                                                     ("Değer ($)", "131 192 287 463 182 168 81 488 109 372")]),
], range(2013, 2023)))
c("sut", "Tablo 40", s=TC, f=dict(Akış="{R0}", Partner_ülke="Dünya"), v=None, gorsel=ELLE[("sut", "Tablo 40")]["gorsel"], urun_orta=True,
  kural=[("R", r"Miktar$", {"_v": "Miktar", "Birim": "ton"}), ("R", r"Değer \(TL\)$", {"_v": "Değer", "Para_birimi": "bin TL"}),
         ("R", r"Değer \(\$\)$", {"_v": "Değer", "Para_birimi": "bin ABD doları"})])

ELLE[("sut", "Tablo 8")] = dict(sayfa=19, ek="Türkiye satırları", gorsel="PDF s.19 (belge s.18) görüntüsünden Türkiye satırları okundu (diğer ülkeler ham Docling hücreleri olarak hücre sayfasında). 'Sanayiye aktarılan süt miktarı' satırının birimi tabloda yazmıyor (boş bırakıldı); 2022 yüzde hücresi boş, 2022 kendine yeterlilik '-'.", satirlar=[
    ("Türkiye / Sanayiye aktarılan süt miktarı", "2022", "9.751"), ("Türkiye / Sanayiye aktarılan süt miktarı", "2021", "10.051"),
    ("Türkiye / Sanayiye aktarılan süt miktarı", "2020", "9.841"), ("Türkiye / Sanayiye aktarılan süt miktarı", "2019", "9.506"),
    ("Türkiye / Sanayiye aktarılan süt miktarı (%)", "2021", "47,0"), ("Türkiye / Sanayiye aktarılan süt miktarı (%)", "2020", "45,2"),
    ("Türkiye / Sanayiye aktarılan süt miktarı (%)", "2019", "45,7"),
    ("Türkiye / Kendi kendine yeterlilik (%)", "2021", "104,2"), ("Türkiye / Kendi kendine yeterlilik (%)", "2020", "102,5"), ("Türkiye / Kendi kendine yeterlilik (%)", "2019", "103,8")])
c("sut", "Tablo 8 [görsel: Türkiye satırları]", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="İnek sütü: {R1}", Gösterge="Süt sanayi göstergesi (CLAL)"), v="Değer",
  gorsel=ELLE[("sut", "Tablo 8")]["gorsel"], kural=[("R", r"%", {"Birim": "%"})])
c("sut", "Tablo 8", atla="Türkiye dışı ülkeler (Türkiye satırları ayrı görsel okumayla aktarıldı: 'Tablo 8 [görsel: Türkiye satırları]')")
for _t in ("Tablo 1", "Tablo 4", "Tablo 5", "Tablo 9", "Tablo 10", "Tablo 11", "Tablo 12", "Tablo 13", "Tablo 14", "Docling tablo 73", "Docling tablo 77", "Docling tablo 78"):
    c("sut", _t, atla="dünya/bölge toplamı tablosu (Türkiye satırı yok); Dünya hazinesindeki FAOSTAT serileri birincil kaynak")
c("sut", "Tablo 19", atla="seçilmiş ülkeler çiğ süt fiyatı (Türkiye sütunu yok)")

ELLE[("makine", "Tablo 17")] = dict(sayfa=43, gorsel="PDF s.42-43 pdftotext satırlarıyla okundu (Docling ilk veri satırını başlık saymıştı). Tutar birimi tabloda yazmıyor; önceki paragraf 'reel olarak … milyon TL' diyor. Dönem 2006-2023 toplamıdır (tek yıl değil). Makine Ekipman satırında 'Proje Sayısı' metne göre alınan makine-ekipman adedidir. '-' hücreleri boştur.", satirlar=[
    ("KKYDP (%50)", "Proje Sayısı", "16.616"), ("KKYDP (%50)", "Verilen Hibe", "30.320,33"), ("KKYDP (%50)", "İstihdam Sayısı", "119.964"), ("KKYDP (%50)", "Yatırım Tutarı", "65.521,22"),
    ("Makine Ekipman (%50)", "Proje Sayısı", "298.979"), ("Makine Ekipman (%50)", "Verilen Hibe", "11.022,48"),
    ("Uzman Eller Projesi (%100)", "Proje Sayısı", "2.256"), ("Uzman Eller Projesi (%100)", "Verilen Hibe", "449,28"), ("Uzman Eller Projesi (%100)", "İstihdam Sayısı", "2.256"), ("Uzman Eller Projesi (%100)", "Yatırım Tutarı", "544,82"),
    ("Genç Çiftçi Projesi (2016-2018)", "Proje Sayısı", "47.775"), ("Genç Çiftçi Projesi (2016-2018)", "Verilen Hibe", "8.601,80"), ("Genç Çiftçi Projesi (2016-2018)", "İstihdam Sayısı", "47.775")])
c("makine", "Tablo 17", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kırsal kalkınma hibe destekleri 2006-2023 toplamı: {R}", Gösterge="{C}"), v="Değer",
  gorsel=ELLE[("makine", "Tablo 17")]["gorsel"],
  kural=[("C", r"Hibe|Yatırım", {"Birim": "milyon TL (reel; birim metinden)"}), ("C", r"İstihdam", {"Birim": "kişi"}), ("C", r"Proje", {"Birim": "adet"})])

# incir Tablo 2.9: PDF s.19 pdftotext satırları sayfa görüntüsüyle (24 satır × 8 sütun) karşılaştırıldı
INCIR29 = [('FRANSA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '2.034'), ('FRANSA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '11.019'), ('FRANSA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '2.407'), ('FRANSA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '16.888'), ('FRANSA', 'Miktar değişim %', '18'), ('FRANSA', 'Değer değişim %', '53'), ('FRANSA', 'Miktar pay %', '14'), ('FRANSA', 'Değer pay %', '15'), ('ALMANYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '2.237'), ('ALMANYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '12.539'), ('ALMANYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '2.146'), ('ALMANYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '16.279'), ('ALMANYA', 'Miktar değişim %', '-4'), ('ALMANYA', 'Değer değişim %', '30'), ('ALMANYA', 'Miktar pay %', '12'), ('ALMANYA', 'Değer pay %', '15'), ('İTALYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '1.977'), ('İTALYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '10.872'), ('İTALYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '1.573'), ('İTALYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '11.660'), ('İTALYA', 'Miktar değişim %', '-20'), ('İTALYA', 'Değer değişim %', '7'), ('İTALYA', 'Miktar pay %', '9'), ('İTALYA', 'Değer pay %', '11'), ('ABD', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '2.273'), ('ABD', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '8.019'), ('ABD', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '1.729'), ('ABD', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '10.413'), ('ABD', 'Miktar değişim %', '-24'), ('ABD', 'Değer değişim %', '30'), ('ABD', 'Miktar pay %', '10'), ('ABD', 'Değer pay %', '9'), ('İSVİÇRE', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '632'), ('İSVİÇRE', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '4.238'), ('İSVİÇRE', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '790'), ('İSVİÇRE', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '6.534'), ('İSVİÇRE', 'Miktar değişim %', '25'), ('İSVİÇRE', 'Değer değişim %', '54'), ('İSVİÇRE', 'Miktar pay %', '5'), ('İSVİÇRE', 'Değer pay %', '6'), ('KANADA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '407'), ('KANADA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '2.131'), ('KANADA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '546'), ('KANADA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '3.328'), ('KANADA', 'Miktar değişim %', '34'), ('KANADA', 'Değer değişim %', '56'), ('KANADA', 'Miktar pay %', '3'), ('KANADA', 'Değer pay %', '3'), ('AVUSTRALYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '328'), ('AVUSTRALYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.743'), ('AVUSTRALYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '468'), ('AVUSTRALYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '3.144'), ('AVUSTRALYA', 'Miktar değişim %', '43'), ('AVUSTRALYA', 'Değer değişim %', '80'), ('AVUSTRALYA', 'Miktar pay %', '3'), ('AVUSTRALYA', 'Değer pay %', '3'), ('HOLLANDA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '403'), ('HOLLANDA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '2.351'), ('HOLLANDA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '315'), ('HOLLANDA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '2.471'), ('HOLLANDA', 'Miktar değişim %', '-22'), ('HOLLANDA', 'Değer değişim %', '5'), ('HOLLANDA', 'Miktar pay %', '2'), ('HOLLANDA', 'Değer pay %', '2'), ('İSPANYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '470'), ('İSPANYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.455'), ('İSPANYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '445'), ('İSPANYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '2.037'), ('İSPANYA', 'Miktar değişim %', '-5'), ('İSPANYA', 'Değer değişim %', '40'), ('İSPANYA', 'Miktar pay %', '3'), ('İSPANYA', 'Değer pay %', '2'), ('İNGİLTERE', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '164'), ('İNGİLTERE', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '788'), ('İNGİLTERE', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '293'), ('İNGİLTERE', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.880'), ('İNGİLTERE', 'Miktar değişim %', '78'), ('İNGİLTERE', 'Değer değişim %', '139'), ('İNGİLTERE', 'Miktar pay %', '2'), ('İNGİLTERE', 'Değer pay %', '2'), ('POLONYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '398'), ('POLONYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '2.228'), ('POLONYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '240'), ('POLONYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.807'), ('POLONYA', 'Miktar değişim %', '-40'), ('POLONYA', 'Değer değişim %', '-19'), ('POLONYA', 'Miktar pay %', '1'), ('POLONYA', 'Değer pay %', '2'), ('KAZAKİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '423'), ('KAZAKİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.039'), ('KAZAKİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '493'), ('KAZAKİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.788'), ('KAZAKİSTAN', 'Miktar değişim %', '17'), ('KAZAKİSTAN', 'Değer değişim %', '72'), ('KAZAKİSTAN', 'Miktar pay %', '3'), ('KAZAKİSTAN', 'Değer pay %', '2'), ('BİRLEŞİK ARAP EMİR.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '274'), ('BİRLEŞİK ARAP EMİR.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.679'), ('BİRLEŞİK ARAP EMİR.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '198'), ('BİRLEŞİK ARAP EMİR.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.647'), ('BİRLEŞİK ARAP EMİR.', 'Miktar değişim %', '-28'), ('BİRLEŞİK ARAP EMİR.', 'Değer değişim %', '-2'), ('BİRLEŞİK ARAP EMİR.', 'Miktar pay %', '1'), ('BİRLEŞİK ARAP EMİR.', 'Değer pay %', '1'), ('BELÇİKA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '191'), ('BELÇİKA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.022'), ('BELÇİKA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '223'), ('BELÇİKA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.563'), ('BELÇİKA', 'Miktar değişim %', '17'), ('BELÇİKA', 'Değer değişim %', '53'), ('BELÇİKA', 'Miktar pay %', '1'), ('BELÇİKA', 'Değer pay %', '1'), ('ÇİN HALK CUM.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '446'), ('ÇİN HALK CUM.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.664'), ('ÇİN HALK CUM.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '283'), ('ÇİN HALK CUM.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.461'), ('ÇİN HALK CUM.', 'Miktar değişim %', '-37'), ('ÇİN HALK CUM.', 'Değer değişim %', '-12'), ('ÇİN HALK CUM.', 'Miktar pay %', '2'), ('ÇİN HALK CUM.', 'Değer pay %', '1'), ('SLOVAKYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '1.684'), ('SLOVAKYA', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '4.113'), ('SLOVAKYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '582'), ('SLOVAKYA', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.425'), ('SLOVAKYA', 'Miktar değişim %', '-65'), ('SLOVAKYA', 'Değer değişim %', '-65'), ('SLOVAKYA', 'Miktar pay %', '3'), ('SLOVAKYA', 'Değer pay %', '1'), ('GÜNEY KORE CUM.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '193'), ('GÜNEY KORE CUM.', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.436'), ('GÜNEY KORE CUM.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '152'), ('GÜNEY KORE CUM.', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.387'), ('GÜNEY KORE CUM.', 'Miktar değişim %', '-21'), ('GÜNEY KORE CUM.', 'Değer değişim %', '-3'), ('GÜNEY KORE CUM.', 'Miktar pay %', '1'), ('GÜNEY KORE CUM.', 'Değer pay %', '1'), ('SIRBİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '360'), ('SIRBİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '1.132'), ('SIRBİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '282'), ('SIRBİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.263'), ('SIRBİSTAN', 'Miktar değişim %', '-22'), ('SIRBİSTAN', 'Değer değişim %', '12'), ('SIRBİSTAN', 'Miktar pay %', '2'), ('SIRBİSTAN', 'Değer pay %', '1'), ('PORTEKİZ', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '114'), ('PORTEKİZ', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '535'), ('PORTEKİZ', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '191'), ('PORTEKİZ', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.251'), ('PORTEKİZ', 'Miktar değişim %', '68'), ('PORTEKİZ', 'Değer değişim %', '134'), ('PORTEKİZ', 'Miktar pay %', '1'), ('PORTEKİZ', 'Değer pay %', '1'), ('MACARİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '201'), ('MACARİSTAN', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '933'), ('MACARİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '204'), ('MACARİSTAN', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '1.207'), ('MACARİSTAN', 'Miktar değişim %', '2'), ('MACARİSTAN', 'Değer değişim %', '29'), ('MACARİSTAN', 'Miktar pay %', '1'), ('MACARİSTAN', 'Değer pay %', '1'), ('İLK 20 ÜLKE TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '15.207'), ('İLK 20 ÜLKE TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '70.936'), ('İLK 20 ÜLKE TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '13.559'), ('İLK 20 ÜLKE TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '89.432'), ('İLK 20 ÜLKE TOPLAM', 'Miktar değişim %', '-11'), ('İLK 20 ÜLKE TOPLAM', 'Değer değişim %', '26'), ('İLK 20 ÜLKE TOPLAM', 'Miktar pay %', '79'), ('İLK 20 ÜLKE TOPLAM', 'Değer pay %', '81'), ('DİĞER TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '4.828'), ('DİĞER TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '18.386'), ('DİĞER TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '3.708'), ('DİĞER TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '20.632'), ('DİĞER TOPLAM', 'Miktar değişim %', '-23'), ('DİĞER TOPLAM', 'Değer değişim %', '12'), ('DİĞER TOPLAM', 'Miktar pay %', '21'), ('DİĞER TOPLAM', 'Değer pay %', '19'), ('GENEL TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '20.035'), ('GENEL TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '89.322'), ('GENEL TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '17.267'), ('GENEL TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '110.064'), ('GENEL TOPLAM', 'Miktar değişim %', '-14'), ('GENEL TOPLAM', 'Değer değişim %', '23'), ('GENEL TOPLAM', 'Miktar pay %', '100'), ('GENEL TOPLAM', 'Değer pay %', '100'), ('AVRUPA ÜLKELERİ - TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Miktar (ton)', '11.114'), ('AVRUPA ÜLKELERİ - TOPLAM', '2023 Ürünü (06.10.2023-02.12.2023, ilk 58 gün) / Değer (1000 $)', '58.005'), ('AVRUPA ÜLKELERİ - TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Miktar (ton)', '10.419'), ('AVRUPA ÜLKELERİ - TOPLAM', '2024 Ürünü (25.09.2024-21.11.2024, ilk 58 gün) / Değer (1000 $)', '72.649'), ('AVRUPA ÜLKELERİ - TOPLAM', 'Miktar değişim %', '-6'), ('AVRUPA ÜLKELERİ - TOPLAM', 'Değer değişim %', '25'), ('AVRUPA ÜLKELERİ - TOPLAM', 'Miktar pay %', '60'), ('AVRUPA ÜLKELERİ - TOPLAM', 'Değer pay %', '66')]
ELLE[("incir", "Tablo 2.9")] = dict(sayfa=19, gorsel="PDF s.19 (belge s.11) görüntüsüyle 24 satır × 8 sütun karşılaştırıldı: iki sezonun ilk 58 günü (2023 ürünü 06.10-02.12.2023; 2024 ürünü 25.09-21.11.2024), miktar ton, değer 1000 $; değişim ve pay sütunları belge hesabıdır.", satirlar=INCIR29)
c("incir", "Tablo 2.9", s=TC, f=dict(Ürün="Kuru incir ({C0})", Akış="İhracat", Partner_ülke="{R}"), v=None, gorsel=ELLE[("incir", "Tablo 2.9")]["gorsel"], cok_kural=True,
  kural=[("C", r"değişim|pay", {"_atla": "türetilmiş sütun (değişim/pay %)"}),
         ("R", r"^İLK 20|^DİĞER|^AVRUPA", {"_atla": "ara toplam satırı (ülke grubu toplamı; belge hesabı)"}),
         ("R", r"^GENEL TOPLAM$", {"Partner_ülke": "Dünya (tablodaki genel toplam)"}),
         ("C", r"Miktar", {"_v": "Miktar", "Birim": "ton"}), ("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"})],
  not_="Sezonun yalnız ilk 58 günü; yıllık toplam değildir.")
ELLE[("incir", "Tablo 2.8")] = dict(sayfa=18, gorsel="PDF s.18 (belge s.10) görüntüsüyle karşılaştırıldı: sezon (Eylül-Ağustos ihracat sezonu) bazında; 'Rekolte Tahmini' sütunu tahmindir ve aktarılmaz; 2023/24 ihracat değerleri yıldızlı: '10/08/2024 tarihi itibariyle' (sezon tamamlanmamış).", satirlar=[
    (s_, h_, v_) for s_, a_, b_, d_ in (("2014/15", "69.731", "55.798", "243.669"), ("2015/16", "74.505", "67.448", "231.480"), ("2016/17", "72.000", "62.614", "229.135"),
                                       ("2017/18", "78.200", "64.734", "278.059"), ("2018/19", "80.000", "59.980", "228.792"), ("2019/20", "89.000", "69.792", "241.866"),
                                       ("2020/21", "85.500", "72.019", "256.471"), ("2021/22", "75.000", "70.647", "258.141"), ("2022/23", "91.000", "73.388", "259.936"),
                                       ("2023/24", "92.000", "60.655*", "276.984*"), ("2024/25", "78.832", None, None))
    for h_, v_ in (("Rekolte Tahmini (ton)", a_), ("İhracat (ton)", b_), ("İhracat Değer (Bin Dolar)", d_)) if v_])
c("incir", "Tablo 2.8", s=TC, f=dict(Ürün="Kuru incir (sezon {R})", Akış="İhracat", Partner_ülke="Dünya"), v=None, gorsel=ELLE[("incir", "Tablo 2.8")]["gorsel"],
  kural=[("C", r"Rekolte", {"_atla": "rekolte TAHMİNİ (kural: tahmin girilmez)"}), ("C", r"İhracat \(ton\)", {"_v": "Miktar", "Birim": "ton"}),
         ("C", r"Değer", {"_v": "Değer", "Para_birimi": "bin ABD doları"})],
  not_="Yıl alanı sezonun ilk yılıdır (ör. 2014/15 -> 2014).")

ELLE[("incir", "Tablo 3.1")] = dict(sayfa=56, gorsel="PDF s.56 (belge s.48) çubuk grafiği görüntüden okundu (çubuk etiketleri; renk göstergesi: açık mavi 01/01/2023-20/11/2023, koyu 01/01/2024-20/11/2024). Grafiğin altındaki 'yeni mahsulden alınan aflatoksin 44 / okratoksin 26' bildirimlerinin dönemi belirtilmediği için aktarılmadı.", satirlar=[
    ("Kuru incir aflatoksin", "2024 (01/01-20/11)", "98"), ("Kuru incir okratoksin", "2024 (01/01-20/11)", "32"),
    ("Kuru incir aflatoksin", "2023 (01/01-20/11)", "24"), ("Kuru incir okratoksin", "2023 (01/01-20/11)", "12"),
    ("Kuru incir alternaria", "2023 (01/01-20/11)", "1"), ("Kuru incir alternaria", "2024 (01/01-20/11)", "0")])
c("incir", "Tablo 3.1", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="AB RASFF geri bildirim sayısı (Türkiye kökenli kuru incir): {R}", Gösterge="RASFF bildirimi", Birim="adet", Ay="01/01-20/11 dönemi"), v="Değer",
  gorsel=ELLE[("incir", "Tablo 3.1")]["gorsel"])

ELLE[("kanatli", "Tablo 21")] = dict(sayfa=29, gorsel="PDF s.29 (belge s.20) pdftotext düzen çıktısıyla okundu: iki satır grubu (ETLİK PİLİÇ, YUMURTA TAVUKÇULUĞU) × üç gösterge, tek sütun 2022.", satirlar=[
    ("Etlik piliç / İşletme Sayısı", "2022", "1.431"), ("Etlik piliç / Hayvan Sayısı (adet)", "2022", "271.840.434"), ("Etlik piliç / Üretilen Et Miktarı (kg.)", "2022", "592.547.675"),
    ("Yumurta tavukçuluğu / İşletme Sayısı", "2022", "5"), ("Yumurta tavukçuluğu / Hayvan Sayısı (adet)", "2022", "603.417"), ("Yumurta tavukçuluğu / Üretilen Yumurta Miktarı (adet)", "2022", "89.379.051")])
c("kanatli", "Tablo 21", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="İyi Tarım Uygulamaları (İTU) sertifikalı kanatlı üretimi: {R}", Gösterge="İTU hayvansal üretim"), v="Değer",
  gorsel=ELLE[("kanatli", "Tablo 21")]["gorsel"], kural=[("R", r"kg", {"Birim": "kg"}), ("R", r"İşletme", {"Birim": "adet (işletme)"}), ("R", r"adet", {"Birim": "adet"})])

ELLE[("antep", "Tablo 7")] = dict(sayfa=18, gorsel="PDF s.18 pdftotext düzen satırlarıyla okundu: Docling hücreleri sayı kümesi tutmasına rağmen yanlış yıl sütunlarına düşmüştü (ör. Çin 2015 belgede 82, Docling 124). Türkiye satırı yok; ham dünya verisi.", satirlar=_yil_tablo("""
Çin 56 154 82 124 138 138 179 123 143 49 82
Almanya 25 34 32 33 43 42 45 49 59 51 45
Hindistan 4 5 11 10 14 16 17 19 28 22 29
İtalya 13 11 11 12 14 16 18 20 25 24 27
Vietnam 0 0 0 0 0 2 4 5 8 17 22
BAE 13 19 18 14 12 13 13 13 14 18 21
Belçika 5 9 8 9 13 10 11 14 14 25 11
Diğer 126 131 125 120 120 122 145 131 150 162 194
Dünya 242 363 287 322 354 359 432 374 441 370 431
""", [str(y) for y in (2005, 2010, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023)]))
_A20 = "Meyve yetiştiriciliği ve bağcılık"
ELLE[("antep", "Tablo 20")] = dict(sayfa=30, kaynak="Anonim 2024/a (Resmî Gazete, Cumhurbaşkanı Kararı 8038-8039)", gorsel="PDF s.30 görüntüsünden okundu: Docling satır etiketlerini kaydırmıştı. 'Kredi Üst Limiti' 40.000.000 TL tüm satırlara yayılan birleşik hücredir (konu için tek limit); '–' hücreleri boştur. Uygulama dönemi metinde 1/1/2024-31/12/2026.", satirlar=[
    (f"{_A20} (temel indirim)", "Yatırım kredisi indirim oranı (%)", "75"), (f"{_A20} (temel indirim)", "İşletme kredisi indirim oranı (%)", "75"),
    ("Planlı üretim", "Yatırım kredisi indirim oranı (%)", "20"), ("Planlı üretim", "İşletme kredisi indirim oranı (%)", "20"),
    ("Sözleşmeli üretim", "İşletme kredisi indirim oranı (%)", "15"),
    ("Yurt içi sertifikalı tohum, fide, fidan kullanımı", "Yatırım kredisi indirim oranı (%)", "10"), ("Yurt içi sertifikalı tohum, fide, fidan kullanımı", "İşletme kredisi indirim oranı (%)", "10"),
    ("Basınçlı sulama sistemi kullanımı", "İşletme kredisi indirim oranı (%)", "10"),
    (_A20, "Kredi üst limiti (TL)", "40.000.000"),
    ("Organik tarım/iyi tarım/biyolojik mücadele/biyoteknik uygulamaları", "İşletme kredisi indirim oranı (%)", "5"),
    ("Kadın çiftçi/girişimci ve/veya genç (≤40 yaş) çiftçi/girişimci", "Yatırım kredisi indirim oranı (%)", "15"), ("Kadın çiftçi/girişimci ve/veya genç (≤40 yaş) çiftçi/girişimci", "İşletme kredisi indirim oranı (%)", "15"),
    ("Uygulanabilecek en yüksek indirim oranı", "Yatırım kredisi indirim oranı (%)", "100"), ("Uygulanabilecek en yüksek indirim oranı", "İşletme kredisi indirim oranı (%)", "100")])
c("antep", "Tablo 20", s=DP, yil=2024, f=dict(Ürün="Meyve yetiştiriciliği ve bağcılık (antep fıstığı dahil)", Program="TCZB ve TKK faiz/kâr payı indirimli kredi (2024-2026): {R} — {C}", Uygunluk="{C}"), v="Tutar",
  gorsel=ELLE[("antep", "Tablo 20")]["gorsel"], kural=[("C", r"(?i)limit", {"Birim": "TL (kredi üst limiti)"}), ("C", r"(?i)indirim", {"Birim": "% faiz/kâr payı indirimi"})])

_EK1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spb_makine_ek1_pdfplumber.json")
for _t, _s in (("Docling tablo 31", 77), ("Docling tablo 33", 79)):
    ELLE[("makine", _t)] = dict(sayfa=_s, json=_EK1, gorsel="Ek Tablo 1 (alet-ekipman varlığı) pdfplumber çizgili ızgara okumasıyla kuruldu (Docling çok satırlı etiketlerde satır kaydırmış ve hücre içinde ikiye bölünmüş 7 haneli sayıları okuyamamıştı); hücre doğrulaması kayıtta: Docling ile uyum / görüntü / pdftotext belirteci.")
    c("makine", _t, s=MV, f=dict(Makine_türü="{R}"), v="Adet", gorsel=ELLE[("makine", _t)]["gorsel"])

# yalnız-küme hücreleri olan tablolarda satır hizası pdftotext düzen çıktısıyla tek tek kontrol edildi
CFG[("makine", "Docling tablo 36")]["gorsel"] = "PDF s.82 pdftotext düzen satırlarıyla kontrol: 2016 satırı Toplam 16.247, 0-5: 3.985, 6-10: 3.790, 20+: 4.659 doğru sütunlarda; 11-19 hücresi belgede '3 813' (boşluklu) yazıldığından Docling okumamış — aktarılmadı (eksik listesinde)."
CFG[("incir", "Tablo 2.11")]["gorsel"] = "PDF s.31 pdftotext düzen satırlarıyla kontrol: 'Üretim Masrafları Toplamı (3=1+2)' 12.883,73 TL/da ve %100,00 aynı satırda (dikey ortalama nedeniyle iki satıra bölünmüş)."

# ===================== SU ÜRÜNLERİ (TAGEM Su Ürünleri SPB 2024) =====================
SU = "suurun2"
_TCK = [("C", r"(?i)ihracat", {"Akış": "İhracat"}), ("C", r"(?i)ithalat", {"Akış": "İthalat"}),
        ("C", r"Miktar", {"_v": "Miktar", "Birim": "ton"}), ("C", r"\(\$\)", {"_v": "Değer", "Para_birimi": "ABD doları"}),
        ("C", r"bin \$", {"_v": "Değer", "Para_birimi": "bin ABD doları"}), ("C", r"₺|\(TL\)", {"_v": "Değer", "Para_birimi": "TL"})]
c(SU, "Tablo 1", atla="dünya toplam üretim tablosu (Türkiye satırı yok)")
c(SU, "Tablo 2", s=UV, dunya="R", yil=2022, f=dict(Ürün="Su ürünleri {C} [TAGEM Su Ürünleri SPB T2]", Üretim_birimi="milyon ton"), v="Üretim")
c(SU, "Tablo 3", atla="Ek Tablo 2 ile aynı değerler (Türkiye satırı 269.164 ton); tabloda yıl yazmıyor, Türkiye değeri Ek Tablo 2'den (2022) aktarıldı")
c(SU, "Tablo 5", s=UV, f=dict(Ürün="Su ürünleri {C} [TAGEM Su Ürünleri SPB T5]", Üretim_birimi="ton"), v="Üretim")
c(SU, "Tablo 6", s=UV, f={}, v=None, kural=[
    ("C", r"Miktar", {"Ürün": "Su ürünleri {C0} [TAGEM Su Ürünleri SPB T6]", "Üretim_birimi": "ton", "_v": "Üretim"}),
    ("C", r"Değer", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Su ürünleri üretim değeri: {C0}", "Gösterge": "Üretim değeri", "Birim": "TL", "_v": "Değer"})])
c(SU, "Tablo 7", s=UV, f=dict(Ürün="Su ürünleri avcılığı: {C} [TAGEM Su Ürünleri SPB T7]", Üretim_birimi="ton"), v="Üretim",
  gorsel="PDF s.25 pdftotext düzen satırıyla kontrol: 2022 satırı (yalnız sayı kümesi uyuşan 6 hücre) 254.535 | 47.212. | 301.747 | 31.811 | 1.445 | 33.256 | 335.003 — Docling hücreleri doğru sütunlarda; 'Deniz Diğer' hücresi belgede '47.212.' (sondaki nokta yazım hatası) olduğu için sayı okunamadı.")
for _t in ("Tablo 8", "Tablo 9", "Tablo 10", "Tablo 12"):
    c(SU, _t, s=UV, f=dict(Ürün="{C} (avcılık) [TAGEM Su Ürünleri SPB " + _t.replace("Tablo ", "T") + "]", Üretim_birimi="ton"), v="Üretim")
c(SU, "Tablo 11", atla="denizlere göre üretim payı (%) tablosu: belge hesabı (türetilmiş); miktarlar Ek Tablo 15-17'de")
c(SU, "Tablo 13", s=UV, f=dict(Ürün="Su ürünleri yetiştiriciliği: {C0} [TAGEM Su Ürünleri SPB T13]", Üretim_birimi="ton"), v="Üretim", kural=[PAY])
c(SU, "Tablo 14", s=UV, f=dict(Ürün="{C} (yetiştiricilik) [TAGEM Su Ürünleri SPB T14]", Üretim_birimi="ton"), v="Üretim")
c(SU, "Tablo 15", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Balıklandırma (sazan)", Gösterge="{C}"), v="Değer",
  kural=[("C", r"Balık Miktarı", {"Birim": "adet (balık)"}), ("C", r"İl Sayısı", {"Birim": "adet (il)"}), ("C", r"Kaynak Sayısı", {"Birim": "adet (su kaynağı)"})])
c(SU, "Tablo 16", s=TC, f=dict(Ürün="Su ürünleri (toplam) [TAGEM Su Ürünleri SPB T16]", Partner_ülke="Dünya"), v=None, cok_kural=True, kural=_TCK)
c(SU, "Tablo 17", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Su ürünleri üretimi, dış ticareti ve tüketimi", Gösterge="{C}", Birim="ton"), v="Değer",
  kural=[("C", r"Kişi Başına", {"Birim": "kg/kişi"})])
c(SU, "Tablo 19", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Ruhsatlı balıkçı gemisi sayısı", Gösterge="{C}", Birim="adet"), v="Değer")
c(SU, "Tablo 20", s=GEN, yil=2023, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Balıkçı gemilerinin boy dağılımı: {R}", Gösterge="{C}", Birim="adet"), v="Değer")
c(SU, "Tablo 21", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Deniz avcılığı ve balıkçı gemisi", Gösterge="{C}"), v="Değer",
  kural=[("C", r"Ortalama", {"_atla": "türetilmiş sütun (gemi başına ortalama av; belge hesabı)"}), ("C", r"\(ton\)", {"Birim": "ton"}), ("C", r"\(adet\)", {"Birim": "adet"})])
c(SU, "Tablo 22", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Su ürünleri yetiştiricilik tesisleri: {C0}", Gösterge="{C1}"), v="Değer",
  kural=[("C", r"Sayı", {"Birim": "adet"}), ("C", r"Kapasite", {"Birim": "ton (kapasite)"})])
c(SU, "Tablo 23", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Yetiştiricilik işletmeleri kapasite grubu (ton): {R}", Gösterge="{C}"), v="Değer",
  kural=[("C", r"Tesis", {"Birim": "adet"}), ("C", r"Kapasite", {"Birim": "ton/yıl"})], not_="Tabloda veri yılı yazmıyor; başlıktaki '(BSGM, 2024)' kaynak atfıdır, veri yılı değildir.")
c(SU, "Tablo 24", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Denizlerde balıkçılık faaliyetleri giderleri: {R}", Gösterge="Gider", Birim="TL"), v="Değer")
for _t, _u in (("Tablo 25", "Balık yağı"), ("Tablo 26", "Balık yemi"), ("Tablo 27", "Alabalık yumurtası")):
    c(SU, _t, s=TC, f=dict(Ürün=_u, Partner_ülke="Dünya"), v=None, cok_kural=True, kural=_TCK)
c(SU, "Tablo 28", s=UF, f=dict(Ürün="{R}", Pazar="Üretici fiyatı (TÜİK)", Para_birimi="TL", Birim="TL (miktar birimi tabloda yazmıyor)"), v="Fiyat",
  not_="Başlık yalnız '(TL)' diyor; kg başına olduğu tabloda yazmadığından birim tahmin edilmedi.")
c(SU, "Tablo 29", s=DP, yil=2024, bas={"Gemileri İzleme Sistemi Bulunması Kooperatif Ortağı/Birlik Üyesi": "Kooperatif Ortağı/Birlik Üyesi",
                                      "Av Araçlarının Markalanmış Olması/Balıkçı": "Av Araçlarının Markalanmış Olması/Balıkçı Gemileri İzleme Sistemi Bulunması"},
  f=dict(Ürün="Su ürünleri", Program="TCZB ve TKK faiz/kâr payı indirimli kredi (2024-2026): {R} — {C}", Uygunluk="{C}"), v="Tutar",
  kural=[("C", r"Limit", {"Birim": "TL (kredi üst limiti)"}), ("C", r"İndirim", {"Birim": "% faiz/kâr payı indirimi"})],
  gorsel="PDF s.47 pdftotext düzen satırlarıyla kontrol: iki satıra bölünmüş etiketler ('Av Araçlarının Markalanmış Olması/Balıkçı Gemileri İzleme Sistemi Bulunması' ve 'Kooperatif Ortağı/Birlik Üyesi' ayrı kalemler) düzeltildi; '-' hücresi boştur; 40.000.000 TL üst limiti yalnız sektör satırında.",
  not_="Uygulama dönemi başlıkta 2024-2026; Yıl alanı dönemin ilk yılıdır.")
ELLE[(SU, "Tablo 30")] = dict(sayfa=48, gorsel="PDF s.48 (belge s.37) görüntüsüyle karşılaştırıldı: yıl hücresi her yılın üç satırını (Yurt İçinden Yeni / Yurt İçinden Eski / İthal Edilen) kapsayan dikey birleşik hücre; Docling yılı yalnız orta satıra yazmıştı. Boş hücreler değer yok; 2020 İthal Ağ belgede '1159326' (binlik ayırıcısız) yazıyor.", satirlar=[
    (f"{y} / {k}", h, v) for y, blok in (
        (2018, ("31.808.424 40.974.569 66.116.330 20.013.926 2.522.788 161.436.037", "3.841.534 11.789.230 1.743.805 4.521.545 79.500 21.975.614", "7.815.000 24.000.000 905.000 11.791.852 11.979 44.523.831")),
        (2019, ("14.489.734 68.959.736 80.501.519 28.474.584 3.868.895 196.294.468", "4.138.486 15.960.657 2.765.491 1.852.419 850.000 25.567.053", "4.215.750 _ 212.545 9.309.000 _ 13.737.295")),
        (2020, ("29.901.293 76.742.107 128.379.482 35.840.762 6.206.007 277.069.651", "20.639.321 70.786.466 6.389.849 14.449.926 2.279.000 114.544.562", "13.706.000 1.834.000 1159326 26.484.500 130.000 43.313.826")),
        (2021, ("59.546.788 122.060.334 155.245.699 78.120.377 21.975.836 436.949.034", "20.639.321 71.370.657 4.610.615 6.748.149 646.389 104.015.131", "17.600.000 _ 1.500.000 17.091.333 4.020.000 40.211.333")),
        (2022, ("37.599.365 121.681.340 304.962.766 70.878.054 9.935.997 545.057.522", "14.047.281 33.873.816 9.442.946 15.787.689 328.600 73.480.332", "16.178.000 _ _ 18.524.817 _ 34.702.817")),
        (2023, ("88.157.066 340.199.910 478.251.454 258.780.782 165.873.554 1.331.262.766", "12.067.145 69.540.052 11.132.519 15.112.344 328.600 108.180.660", "99.452.900 _ 382.913 44.516.000 _ 144.351.813")))
    for k, dz in zip(("Yurt İçinden Yeni", "Yurt İçinden Eski", "İthal Edilen"), blok)
    for h, v in zip(("Motor", "Gemi", "Ağ", "Teknik Donanım", "Diğer", "Genel Toplam"), dz.split()) if v != "_"])
c(SU, "Tablo 30", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Balıkçılık sabit sermaye yatırımları ({R1})", Gösterge="{C}", Birim="TL"), v="Değer",
  gorsel=ELLE[(SU, "Tablo 30")]["gorsel"])
c(SU, "Tablo 32", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Kotaya bağlı tür: {C0}", Gösterge="{C1}", Birim="ton"), v="Değer")
c(SU, "Tablo 33", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Su ürünleri avcılık denetimleri: {C0}", Gösterge="Kurum: {C1}", Birim="adet"), v="Değer",
  not_="Dipnot: * TOB: Tarım ve Orman Bakanlığı; ** SGK: Sahil Güvenlik Komutanlığı.")
_T34 = """2014 TOB 566 9.503 8 1.634.707
2014 SGK 133 _ _ 5.554.173
2014 Toplam 699 9.503 8 7.188.880
2015 TOB 515 4.187 12 2.240.057
2015 SGK 372 3.585 _ 4.603.630
2015 Toplam 887 7.772 12 6.843.687
2016 TOB 327 2.231 22 2.562.044
2016 SGK 426 237 _ 4.555.555
2016 Toplam 753 2.468 22 7.117.599
2017 TOB 1.562 2.088 54 4.412.461
2017 SGK 86 186 4 5.691.793
2017 Toplam 1.648 2.274 58 10.104.254
2018 TOB 739 2.099 56 5.780.640
2018 SGK 89 255 _ 12.434.762
2018 Toplam 828 2.354 56 18.215.402
2019 TOB 800 2.039 48 7.883.306
2019 SGK 155 586 _ 20.777.091
2019 Toplam 955 2.625 48 28.660.397
2020 TOB 694 2.642 76 9.839.546
2020 SGK 438 2.427 126 13.814.410
2020 Toplam 1.132 5.609 202 23.653.956
2021 TOB 794 1.616 53 10.300.103
2021 SGK 267 4.098 99 17.296.953
2021 Toplam 1.061 5.714 152 27.597.056
2022 TOB 371 1.863 72 16.190.804
2022 SGK 109 6.196 97 20.929.402
2022 Toplam 480 8.059 169 37.120.206
2023 TOB 327 1.188 22 37.742.937
2023 SGK 266 2.375 56 36.269.184
2023 Toplam 593 3.563 78 74.012.121"""
ELLE[(SU, "Tablo 34")] = dict(sayfa=61, kaynak="Tablo altı kaynak satırı: BSGM, SGK", gorsel="PDF s.61 (belge s.50) pdftotext düzen satırlarıyla okundu: yıl hücresi Kurum (TOB / SGK / Toplam) satırlarını kapsayan dikey birleşik hücre; Docling yılı yalnız ilk satıra yazmıştı. Boş hücreler değer yok.", satirlar=[
    (f"{p[0]} / {p[1]}", h, v) for l in _T34.splitlines() for p in [l.split()]
    for h, v in zip(("El Konulan Ürün (ton)", "El Konulan Av Aracı", "El Konulan Gemi", "İdari Para Cezası (₺)"), p[2:]) if v != "_"])
c(SU, "Tablo 34", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Su ürünleri kontrolleri — kurum: {R1}", Gösterge="{C}"), v="Değer",
  kural=[("C", r"\(ton\)", {"Birim": "ton"}), ("C", r"₺", {"Birim": "TL"}), ("C", r".", {"Birim": "adet"})], gorsel=ELLE[(SU, "Tablo 34")]["gorsel"],
  not_="TOB: Tarım ve Orman Bakanlığı; SGK: Sahil Güvenlik Komutanlığı (tablo dipnotu).")
c(SU, "Tablo 35", s=DP, yan_yana=[0], f={}, v=None, kural=[
    ("C", r"Miktar", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Su ürünleri yetiştiricilik desteklemeleri", "Gösterge": "{C}", "Birim": "kg", "_v": "Değer"}),
    ("C", r"Tutar", {"Ürün": "Su ürünleri yetiştiriciliği", "Program": "Su ürünleri yetiştiricilik desteği: {C}", "Para_birimi": "TL", "Birim": "TL (ödenen toplam)", "_v": "Tutar"})],
  not_="Tutarlar ödendiği yılın cari TL'sidir (belge: enflasyon ve kur dikkate alınmadan). TOPLAM satırı (yıl yok) aktarılmadı.")
c(SU, "Tablo 36", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Avcılıktan çıkarılan (geri alınan) balıkçı gemisi, boy grubu: {R}", Gösterge="Geri alınan gemi sayısı", Birim="adet"), v="Değer",
  not_="TOPLAM sütunu (dönem toplamı, yıl yok) aktarılmadı.")
c(SU, "Tablo 37", s=DP, yan_yana=[0], f={}, v=None, kural=[
    ("C", r"Faydalanan", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Küçük ölçekli balıkçılık desteği", "Gösterge": "{C}", "Birim": "adet (gemi)", "_v": "Değer"}),
    ("C", r"Tutar", {"Ürün": "Su ürünleri avcılığı", "Program": "Küçük ölçekli balıkçılığın desteklenmesi tebliği: {C1}", "Para_birimi": "TL", "Birim": "TL (toplam destekleme)", "_v": "Tutar"})])
c(SU, "Tablo 38", s=DP, il="R", yil_gerekli=False, f={}, v=None, kural=[
    ("R", r"^TOPLAM$", {"_il": "Türkiye"}),
    ("C", r"Faydalanan", {"_s": GEN, "İlçe_veya_alt_bölge": "{R}", "Konu": "Afetten zarar gören küçük ölçekli balıkçılar (Bartın, Kastamonu, Sinop)", "Gösterge": "{C}", "Birim": "adet (gemi)", "_v": "Değer"}),
    ("C", r"Tutar", {"İlçe_veya_alt_bölge": "{R}", "Ürün": "Su ürünleri avcılığı", "Program": "Afetten zarar gören küçük ölçekli balıkçıların desteklenmesi tebliği: {C1}", "Para_birimi": "TL", "Birim": "TL (toplam destekleme)", "_v": "Tutar"})],
  cok_kural=True, not_="Tabloda ve başlıkta afet yılı/ödeme yılı yazmıyor; Yıl boş bırakıldı.")
ELLE[(SU, "Tablo 39")] = dict(sayfa=64, gorsel="PDF s.64 pdftotext düzen satırlarıyla okundu: 'DENİZ' ve 'İÇSU' dikey birleşik grup hücreleri; Docling 'İÇSU' grubunu Kahramanmaraş satır etiketine katmıştı.", satirlar=[
    (il, g, v) for g, rows in (("Deniz", (("Adana", "2.550.000"), ("Hatay", "7.030.000"), ("TOPLAM", "9.580.000"))),
                               ("İçsu", (("Adana", "136.000"), ("Adıyaman", "343.000"), ("Elazığ", "613.000"), ("Kahramanmaraş", "80.750"), ("Malatya", "379.750"),
                                         ("Osmaniye", "8.500"), ("Şanlıurfa", "183.500"), ("TOPLAM", "1.744.500"))),
                               ("Deniz ve içsu", (("GENEL TOPLAM", "11.324.500"),))) for il, v in rows])
c(SU, "Tablo 39", s=DP, il="R", yil=2023, f=dict(İlçe_veya_alt_bölge="İl geneli", Ürün="Su ürünleri avcılığı", Program="2023 depremleri: zarar gören balıkçı gemilerine destek ({C} avcılığı)", Para_birimi="TL", Birim="TL (ödenen)"),
  v="Tutar", kural=[("R", r"TOPLAM", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Deprem bölgesi illeri toplamı ({R})"})], gorsel=ELLE[(SU, "Tablo 39")]["gorsel"])
c(SU, "Tablo 40", s=DP, yan_yana=[0], f={}, v=None, kural=[
    ("C", r"Tutarı", {"Ürün": "Su ürünleri avcılığı", "Program": "Balıkçı gemilerine ÖTV'siz yakıt (alınmayan ÖTV)", "Para_birimi": "TL", "Birim": "TL", "_v": "Tutar"}),
    ("C", r"Gemisi", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "ÖTV'siz yakıt desteği", "Gösterge": "{C}", "Birim": "adet (defter)", "_v": "Değer"}),
    ("C", r"Yakıt", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "ÖTV'siz yakıt desteği", "Gösterge": "{C}", "Birim": "ton", "_v": "Değer"})],
  not_="Tablo kaynağı başlıkta: UAB, 2024. TOPLAM satırı (93.579 gemi; 1.665.446 ton; 3.045.365.280 TL) tablodaki 2014-2023 yıllarının toplamı değildir; metin bunun 2004-2023 toplamı olduğunu söylüyor — aktarılmadı.")
c(SU, "Tablo 41", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="ÖTV'siz yakıt desteği, boy grubu: {R}", Gösterge="{C}"), v="Değer",
  kural=[PAY, ("C", r"Gemisi", {"Birim": "adet (defter)"}), ("C", r"ton", {"Birim": "ton"}), ("C", r"₺", {"Birim": "TL"})],
  not_="Tabloda yıl yazmıyor (TOPLAM satırı Tablo 40'ın 2023 satırıyla aynı: 3.270 gemi, 78.687 ton, 489.560.320 TL); Yıl alanı tahmin edilmedi.")
c(SU, "Tablo 42", s=DP, f=dict(Ürün="Balon balığı (istilacı tür) avcılığı", Program="Balon balığı avcılığı desteği (birim tutar {R1} TL/adet)", Para_birimi="TL", Birim="TL (ödenen toplam)"), v="Tutar")
_T43 = (("Su ürünleri yetiştiriciliği", """2012 1 190.536 524.600 15
2013 4 511.559 1.155.358 18
2014 3 610.783 2.142.232 15
2015 9 2.857.442 7.866.540 59
2016 4 1.852.011 3.944.840 28
2018 4 3.128.173 5.723.929 17
2019 1 479.110 802.506 11
2020 18 7.630.172 15.667.054 35
2021 22 12.975.960 23.760.710 33
2022 24 27.738.162 35.825.043 25
2023 8 33.677.361 68.569.168 146
TOPLAM 98 91.651.269 165.981.980 402"""), ("Su ürünleri işleme ve pazarlama", """2012 1 1.391.752 3.382.292 15
2013 5 4.674.124 12.096.797 64
2014 4 5.802.805 13.557.995 71
2015 4 5.501.197 15.079.714 54
2016 5 5.131.535 12.958.986 178
2018 2 757.892 1.971.045 10
2019 1 765.593 4.543.662 65
2020 4 6.577.467 21.424.696 -
2021 21 38.927.738 66.316.772 21
2022 8 6.031.594 10.600.417 30
2023 23 59.481.710 98.301.264 60
TOPLAM 78 135.043.407 260.233.640 568"""))
ELLE[(SU, "Tablo 43")] = dict(sayfa=67, gorsel="PDF s.67 pdftotext düzen satırlarıyla okundu: GKG (konu) sütunu iki dikey birleşik hücre (Su Ürünleri Yetiştiriciliği; Su Ürünleri İşleme ve Pazarlama); Docling GKG etiketini satırlara bağlayamamıştı. 2017 satırı belgede yok; 2020 işleme-pazarlama istihdam hücresi '-'.", satirlar=[
    (f"{p[0]} / {g}", h, v) for g, m in _T43 for l in m.splitlines() for p in [l.split()]
    for h, v in zip(("Desteklemeden Faydalanan Kişi/Tesis Sayısı", "Ödenen Destekleme Tutarı (TL)", "Toplam Proje Tutarı (TL)", "Sağlanan İstihdam"), p[1:])])
c(SU, "Tablo 43", s=DP, f={}, v=None, kural=[
    ("R", r"^TOPLAM", {"_atla": "tablodaki dönem toplamı (yıl yok)"}),
    ("C", r"Ödenen", {"Ürün": "{R1}", "Program": "Kırsal kalkınma yatırımlarının desteklenmesi (hibe): ödenen destekleme", "Para_birimi": "TL", "Birim": "TL", "_v": "Tutar"}),
    ("C", r"Kişi/Tesis", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Kırsal kalkınma yatırımları desteği: {R1}", "Gösterge": "{C}", "Birim": "adet (kişi/tesis)", "_v": "Değer"}),
    ("C", r"Proje", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Kırsal kalkınma yatırımları desteği: {R1}", "Gösterge": "{C}", "Birim": "TL", "_v": "Değer"}),
    ("C", r"İstihdam", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": "Kırsal kalkınma yatırımları desteği: {R1}", "Gösterge": "{C}", "Birim": "kişi", "_v": "Değer"})],
  gorsel=ELLE[(SU, "Tablo 43")]["gorsel"])
ELLE[(SU, "Tablo 44")] = dict(sayfa=68, kaynak="Tablo altı kaynak satırı: (TRGM, 2024)", gorsel="PDF s.68 (belge s.57) pdftotext düzen satırlarıyla okundu: iki bölümlü, üç katmanlı başlık (Kooperatifler: birim / bölge birliği / merkez birliği; Üretici birlikleri: birlik / merkez birliği). Not: metin '1.243 üyeli 24 üretici birliği' derken tablo 'Birlik sayısı 33, Üye sayısı 1.243' veriyor (24, merkez birliklerine üye birlik toplamı) — değerler tablodaki gibi.", satirlar=[
    ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Birim kooperatifler", "Sayısı", "594"), ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Birim kooperatifler", "Ortak sayısı", "31.029"),
    ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Kooperatif bölge birlikleri", "Sayısı", "17"), ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Kooperatif bölge birlikleri", "Ortak koop. sayısı", "232"),
    ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Kooperatif bölge birlikleri", "Ortak sayısı", "14.304"),
    ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Koop. merkez birlikleri", "Sayısı", "1"), ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Koop. merkez birlikleri", "Ortak birlik sayısı", "17"),
    ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Koop. merkez birlikleri", "Ortak koop. sayısı", "199"), ("Su ürünleri kooperatifleri (1163 ve 3476 sayılı Kanunlar) / Koop. merkez birlikleri", "Ortak sayısı", "11.403"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici birlikleri", "Birlik sayısı", "33"), ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici birlikleri", "Üye sayısı", "1.243"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Su Ürünleri Yetiştiricileri", "Sayısı", "1"), ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Su Ürünleri Yetiştiricileri", "Üye birlik sayısı", "17"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Su Ürünleri Yetiştiricileri", "Üye çiftçi sayısı", "898"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Deniz Ürünleri Avcıları", "Sayısı", "1"), ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Deniz Ürünleri Avcıları", "Üye birlik sayısı", "7"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birliği: Deniz Ürünleri Avcıları", "Üye çiftçi sayısı", "155"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birlikleri TOPLAM", "Sayısı", "2"), ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birlikleri TOPLAM", "Üye birlik sayısı", "24"),
    ("Su ürünleri üretici birlikleri (5200 sayılı Kanun) / Üretici merkez birlikleri TOPLAM", "Üye çiftçi sayısı", "1.153")])
c(SU, "Tablo 44", s=GEN, yil=None, yil_gerekli=False, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Su ürünleri üretici örgütleri: {R}", Gösterge="{C}", Birim="adet"), v="Değer",
  gorsel=ELLE[(SU, "Tablo 44")]["gorsel"], not_="Tabloda veri yılı yazmıyor; kaynak (TRGM, 2024).")
c(SU, "Tablo 46", atla="metin tablosu (sorun alanı / çözüm önerisi / eylem planı; sayılar sıra numarası)")
for _i in range(54, 64):
    c(SU, f"Docling tablo {_i}", atla="metin tablosu (sorun alanı / çözüm önerisi / eylem planı; sayılar sıra numarası)")
c(SU, "Docling tablo 64", s=UV, dunya="R", yil=2022, f=dict(Ürün="Su ürünleri {C} [TAGEM Su Ürünleri SPB Ek T1]", Üretim_birimi="ton"), v="Üretim")
c(SU, "Docling tablo 65", s=TC, dunya="R", yil=2022, f=dict(Ürün="Su ürünleri (toplam) [TAGEM Su Ürünleri SPB Ek T2; ülke karşılaştırması]", Partner_ülke="Dünya"), v=None, cok_kural=True, kural=_TCK,
  not_="ÇELİŞKİ (belge içi): aynı belgenin Tablo 16'sı 2022 için ihracat 251.416 ton, ithalat 115.189 ton veriyor; bu tablo 269.164 / 397.586 ton. Kaynak tanımları farklı (ülke karşılaştırması / ulusal seri); ikisi de tablo etiketiyle ayrı tutuldu (karar KT).")
_TOPC = ("C", r"^TOPLAM$", {"İlçe_veya_alt_bölge": "Türkiye toplamı (tablodaki)"})
_SUEK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spb_suurun_ek_pdfplumber.json")
for _i, (_g, _ad) in enumerate((("0301", "canlı balıklar"), ("0302", "balıklar (taze/soğutulmuş)"), ("0303", "balıklar (dondurulmuş)"), ("0304", "balık filetoları ve diğer balık etleri"),
                                 ("0305", "balıklar (kurutulmuş/tuzlanmış/salamura/tütsülenmiş)"), ("0306", "kabuklu hayvanlar"), ("0307", "yumuşakçalar"), ("0308", "suda yaşayan diğer omurgasızlar"))):
    _t = f"Docling tablo {66 + _i}"
    ELLE[(SU, _t)] = dict(sayfa=101 + _i // 3, json=_SUEK, gorsel=f"Ek Tablo {3 + _i} pdfplumber çizgili ızgara okumasıyla kuruldu: yan yana 'İhracat yapan ülkeler | 2020-2023 | İthalat yapan ülkeler | 2020-2023' iki yarı; Docling sağ yarıdaki ülke adlarını almamış, değerleri sol yarının ülkesine yazmıştı. Her hücre Docling değeriyle karşılaştırıldı (iki_okuma_uyumlu). Değer birimi başlıkta 1000 USD.")
    c(SU, _t, s=TC, dunya="R", f=dict(Ürün=f"GTİP {_g} {_ad}", HS_kodu=_g, Partner_ülke="Dünya", Para_birimi="bin ABD doları"), v="Değer",
      kural=[("C", r"İhracat", {"Akış": "İhracat"}), ("C", r"İthalat", {"Akış": "İthalat"})], gorsel=ELLE[(SU, _t)]["gorsel"])
for _t, _sf, _u, _e in (("Docling tablo 74", 103, "{R} (deniz balıkları avcılığı)", "Ek Tablo 11 (PDF s.103-104)"), ("Docling tablo 76", 105, "{R} (diğer deniz ürünleri avcılığı)", "Ek Tablo 12 (PDF s.105)"),
                        ("Docling tablo 77", 105, "{R} (içsu ürünleri avcılığı)", "Ek Tablo 13 (PDF s.105)"), ("Docling tablo 78", 106, "{R} (yetiştiricilik)", "Ek Tablo 14 (PDF s.106)")):
    ELLE[(SU, _t)] = dict(sayfa=_sf, json=_SUEK, gorsel=f"{_e} pdfplumber çizgili ızgara okumasıyla kuruldu ve her hücre Docling ile karşılaştırıldı: Docling s.104 alt satırlarında (Zargana, Zurna, Diğer, TOPLAM) ve s.105 Yayın/Yılan satırlarında değerleri kaydırmış; Ek Tablo 14'te DENİZ/İÇSU grup satırları Docling'de kaybolmuştu (aynı tür iki grupta). Uyuşmayan hücreler pdftotext düzen satırlarıyla tek tek kontrol edildi. '-' hücreleri değer yok; yıldızlar tablo dipnotudur.")
    c(SU, _t, s=UV, f=dict(Ürün=_u + " [TAGEM Su Ürünleri SPB " + _e.split(" (")[0] + "]", Üretim_birimi="ton"), v="Üretim", gorsel=ELLE[(SU, _t)]["gorsel"])
for _t, _ad, _src in (("Docling tablo 79", "Toplam deniz balıkları avcılığı (Ek T15 başlığı: 'Denizlere göre toplam deniz balıkları avcılık miktarı')", "Ek T15"),
                      ("Docling tablo 80", "Deniz balıkları avcılığı (Ek T16)", "Ek T16"), ("Docling tablo 81", "Diğer deniz ürünleri avcılığı (Ek T17)", "Ek T17")):
    c(SU, _t, s=UV, f=dict(İlçe_veya_alt_bölge="{C}", Ürün=_ad + " [TAGEM Su Ürünleri SPB]", Üretim_birimi="ton"), v="Üretim", kural=[_TOPC])
c(SU, "Docling tablo 82", s=UV, f=dict(İlçe_veya_alt_bölge="Bölge: {C}", Ürün="İçsu ürünleri avcılığı [TAGEM Su Ürünleri SPB Ek T18]", Üretim_birimi="ton"), v="Üretim", kural=[_TOPC])
c(SU, "Docling tablo 83", s=UV, f=dict(İlçe_veya_alt_bölge="Bölge: {C}", Ürün="Su ürünleri yetiştiriciliği [TAGEM Su Ürünleri SPB Ek T19]", Üretim_birimi="ton"), v="Üretim", kural=[_TOPC])
for _t, _sf, _e, _u in (("Docling tablo 84", 110, "Ek Tablo 20", "{C} [TAGEM Su Ürünleri SPB Ek T20]"), ("Docling tablo 85", 111, "Ek Tablo 21", "Yetiştiricilik: {C} [TAGEM Su Ürünleri SPB Ek T21]")):
    ELLE[(SU, _t)] = dict(sayfa=_sf, json=_SUEK, kaynak="Tablo altı kaynak satırı: TÜİK&BSGM", gorsel=f"{_e} (PDF s.{_sf}) pdfplumber çizgili ızgara okumasıyla kuruldu: yan yana iki il yarısı; Docling sağ yarıdaki illere sol yarının il adını yazmıştı. Her hücre Docling değeriyle karşılaştırıldı." + (
        " Sayfa görüntüsü: son satır 'TOPLAM' birleşik hücre — 156.758 (İçsu), 399.529 (Deniz), 556.287 (Toplam); 156.758 + 399.529 = 556.287 ve Ek Tablo 20 yetiştiricilik toplamı 556.287 ile aynı. İzmir satırı belgede 59 | 106.937 | 109.996: toplam hücresi 106.996 olmalıydı (59 + 106.937; Ek Tablo 20 İzmir yetiştiricilik 106.996) — belge yazım hatası, değer belgedeki gibi bırakıldı ve çelişki olarak raporlandı." if _sf == 111 else ""))
    c(SU, _t, s=UV, il="R", il_kontrol=True, yil=2023, f=dict(İlçe_veya_alt_bölge="İl geneli", Ürün=_u, Üretim_birimi="ton"), v="Üretim",
      kural=[("R", r"^TOPLAM$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye toplamı (tablodaki)"})], gorsel=ELLE[(SU, _t)]["gorsel"])
_BIRC = ("C", r"Miktar", {"_atla": "birim çelişkisi: başlık 'Miktar (ton)' ama değerler kg büyüklüğünde (ör. Rusya ihracatı 61.726.614; Türkiye'nin toplam ihracatı Ek Tablo 2'de 269.164 ton) — aktarılmadı, hücre sayfasında"})
for _t, _ak, _ters in (("Docling tablo 86", "İhracat", "İTHALAT"), ("Docling tablo 87", "İthalat", "İHRACAT")):
    c(SU, _t, s=TC, yil=2023, f=dict(Ürün="Su ürünleri (toplam)", Partner_ülke="{R}"), v=None, cok_kural=True,
      kural=[_BIRC, ("C", _ters, {"_atla": f"bu tablo en çok {_ak.lower()} yapılan ülkeler listesi; öteki akış sütunu iki ek tabloda aynı değerlerle tekrarlandığından (mükerrer) yalnız hücre sayfasında"})] + _TCK,
      not_="Değer ($) ve Değer (TL) sütunları aktarıldı; miktar sütunları birim çelişkisi nedeniyle aktarılmadı.")

# ===================== TURUNÇGİL (TAGEM Turunçgil SPB; 316 sayfa) =====================
TG = "turuncgil"
def _tg(ek):
    return f"[TAGEM Turunçgil SPB {ek}]"
_IND = ("C", r"(?i)indeks|index|endeks", {"_atla": "türetilmiş sütun (indeks; belge hesabı)"})
_FOB = ("C", r"(?i)fiyat[ıi]? \(fob\)|\(fob\)|fiyat farkı", {"_atla": "türetilmiş sütun (birim değer = değer/miktar; belge hesabı)"})
_YUZ = ("C", r"(?i)%|payı", {"_atla": "türetilmiş sütun (pay %)"})
_DUNYA_TOP = "dünya toplamı/ortalaması tablosu (Türkiye satırı yok); değerler hücre sayfasında"
for _t in ("EK 1.1", "EK 1.2", "EK 1.3", "EK 2.1", "EK 2.4", "EK 2.6", "EK 3.1", "EK 3.4", "EK 3.5", "EK 3.7", "EK 3.8",
           "EK 4.1", "EK 4.4", "EK 4.5", "EK 4.7", "EK 4.8", "EK 5.1", "EK 5.4", "EK 5.6"):
    c(TG, _t, atla=_DUNYA_TOP)
c(TG, "Tablo 1", atla="proje listesi (sayısal gösterge değil; yalnız proje tarihleri)")
c(TG, "Docling tablo 17", atla="proje listesi (sayısal gösterge değil; yalnız proje tarihleri)")
for _t in ("EK 2.2", "EK 3.2", "EK 4.2", "EK 5.2"):
    c(TG, _t, atla="başlıca üretici ülkeler tablosu: tabloda ve başlıkta veri yılı yazmıyor; Türkiye satırı yıl olmadan standart sayfaya girilemez (hücre sayfasında duruyor; eksik listesinde)")
for _t in ("EK 2.5", "EK 4.9", "EK 5.5"):
    c(TG, _t, atla="ülke sıralaması tablosu: veri yılı yazmıyor ve ülke adları Docling'de satır etiketi değil, değer hücresi olarak okundu (hücre sayfasında; eksik listesinde)")
for _t in ("EK 3.9", "EK 5.7"):
    c(TG, _t, atla="ithalatçı ülkeler sıralaması (2022): Türkiye satırı yok; ülke adları Docling'de değer hücresi")
for _t in ("EK 3.6", "EK 4.6"):
    c(TG, _t, atla="başlık 'ihracatı yapan ülkeler' diyor fakat satırlar (Rusya Fed., Irak, Ukrayna…) Türkiye'nin pazarlarına benziyor; akış yönü ve birim tabloda yazmıyor — tahminle girilmedi (eksik listesinde)")
c(TG, "Ek 2.35", atla="rekabet gücü endeksi (türetilmiş gösterge; belge hesabı)")
c(TG, "EK 2.30", atla="Washington ile diğer portakal ihracat birim fiyat farkı (türetilmiş; belge hesabı)")
c(TG, "EK 1.11", atla="ÇELİŞKİ: başlık 'Türkiye Toplam İhracat Değerinde Türlerin Oranı' fakat içerik EK 1.10 ile hücre hücre aynı (miktar, ton); değer payları belgede yok — aktarılmadı")
c(TG, "EK 2.21", atla="EK 1.5 ile hücre hücre aynı tablo (mükerrer); EK 1.5 üzerinden aktarıldı")
# --- Türkiye üretim
c(TG, "EK 1.4", s=UV, f=dict(Ürün="{C} " + _tg("EK 1.4"), Alan_birimi="da"), v="Alan",
  kural=[_IND, ("C", r"^Toplam$", {"Ürün": "Turunçgil (toplam) " + _tg("EK 1.4")})],
  not_="Tablo başlığı (pdftotext): 'Yıllar İtibariyle Türkiye Turunçgil Üretimi Yapılan Alan (da)' — değerler üretim değil alan.")
_URS = lambda u, ek: [_IND,
    ("C", r"(?i)verim", {"_v": "Verim", "Verim_birimi": "kg/meyve veren ağaç"}),
    ("C", r"(?i)yaşta", {"_s": GEN, "İlçe_veya_alt_bölge": "Türkiye geneli", "Konu": f"{u} ağaç varlığı {_tg(ek)}", "Gösterge": "{C1}", "Birim": "adet", "_v": "Değer"}),
    ("C", r"(?i)alan", {"_v": "Alan", "Alan_birimi": "da"}),
    ("C", r"(?i)üretim miktarı", {"_v": "Üretim", "Üretim_birimi": "ton"})]
for _t, _u, _yy in (("EK 2.11", "Portakal", None), ("EK 2.13", "Portakal (Washington novel)", None), ("EK 2.15", "Portakal (Yafa)", None),
                    ("EK 2.16", "Portakal (Yafa)", None), ("EK 2.17", "Portakal (diğer)", None), ("EK 3.10", "Mandarin", None),
                    ("EK 3.13", "Mandarin (Satsuma)", [0]), ("EK 3.14", "Mandarin (King)", [0]), ("EK 3.15", "Mandarin (Klemantin)", [0]),
                    ("EK 3.16", "Mandarin (diğer)", [0]), ("EK 4.14", "Limon", [0]), ("EK 5.12", "Altıntop", [0])):
    c(TG, _t, s=UV, yan_yana=_yy, f=dict(Ürün=f"{_u} {_tg(_t)}"), v=None, kural=_URS(_u, _t))
CFG[(TG, "EK 2.16")]["not_"] = "Belge başlığı 'illere göre' diyor; tablo yıllık Türkiye serisidir (satırlar yıl)."
_ILS = lambda u, ek: [_YUZ, _IND,
    ("C", r"(?i)verim", {"_v": "Verim", "Verim_birimi": "kg/meyve veren ağaç"}),
    ("C", r"(?i)yaşta", {"_s": GEN, "İlçe_veya_alt_bölge": "İl geneli", "Konu": f"{u} ağaç varlığı {_tg(ek)}", "Gösterge": "{C1}", "Birim": "adet", "_v": "Değer"}),
    ("C", r"(?i)alan", {"_v": "Alan", "Alan_birimi": "da"}),
    ("C", r"(?i)üretim", {"_v": "Üretim", "Üretim_birimi": "ton"}),
    ("R", r"(?i)^toplam$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye toplamı (tablodaki)"})]
for _t, _u in (("EK 2.12", "Portakal"), ("EK 2.14", "Portakal (Washington novel)"), ("EK 2.18", "Portakal (diğer)"),
               ("EK 3.11", "Mandarin"), ("EK 4.15", "Limon")):
    c(TG, _t, s=UV, il="R", il_kontrol=True, yil=2023, cok_kural=True, f=dict(Ürün=f"{_u} {_tg(_t)}", İlçe_veya_alt_bölge="İl geneli"), v=None, kural=_ILS(_u, _t),
      not_="Yıl tablo üst başlığından: '(2023)'. Bölge satırları (Akdeniz/Ege…) il olmadığından aktarılmadı.")
CFG[(TG, "EK 2.14")]["not_"] += " Bu tabloda Alan ve ağaç sütunlarının başlığında birim yazmıyor; birim aynı belgenin EK 2.12 tablosundaki (da, adet) başlıktan."
c(TG, "EK 3.12", s=UV, f=dict(Ürün="Mandarin ({C}) " + _tg("EK 3.12"), Üretim_birimi="ton"), v="Üretim")
c(TG, "EK 5.13", s=GEN, il="R", il_kontrol=True, f=dict(İlçe_veya_alt_bölge="İl geneli", Konu="TARSİM altıntop sigortası " + _tg("EK 5.13 (s.307)"), Gösterge="Kesilen toplam poliçe sayısı", Birim="adet"), v="Değer",
  cok_kural=True, kural=[("R", r"(?i)^toplam$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye toplamı (tablodaki)"}), ("C", r"(?i)^(?!.*poliçe)", {"_atla": "s.306 il üretimi: tabloda yıl yazmıyor ve başlıkta 'Verim (ton)' ile 'Üretim (Kg/Meyve Veren Ağaç)' yer değiştirmiş (eksik listesinde)"})], not_="Belgede iki ayrı tablo aynı 'EK 5.13' numarasını taşıyor: s.306 il üretimi (yıl yazmıyor; başlıkta 'Verim (ton)' ile 'Üretim (Kg/Meyve Veren Ağaç)' yer değiştirmiş — aktarılmadı, eksik listesinde), s.307 il poliçe sayıları (aktarıldı).")
# --- organik / İTU
c(TG, "EK 2.19", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="Organik turunçgil üretimi " + _tg("EK 2.19"), Gösterge="{C}"), v="Değer",
  kural=[("C", r"\(adet\)", {"Birim": "adet"}), ("C", r"\(ha\)", {"Birim": "ha"}), ("C", r"\(ton\)", {"Birim": "ton"})])
c(TG, "EK 2.20", s=GEN, yan_yana=[0], sutun_adi={7: "LİMON (2. grup) / İşletme Sayısı", 8: "LİMON (2. grup) / Üretim Alanı (ha)", 9: "LİMON (2. grup) / Üretim Miktarı (ton)"}, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="İyi tarım uygulamaları (İTU) ile turunçgil üretimi " + _tg("EK 2.20"), Gösterge="{C}"), v="Değer",
  kural=[("C", r"2\. grup", {"_atla": "ÇELİŞKİ: belgede iki sütun grubu da 'LİMON' başlıklı (s.226); ikinci grubun ürünü belgede yazmıyor — tahminle girilmedi (eksik listesinde)"}),
         ("C", r"(?i)işletme sayısı", {"Birim": "adet"}), ("C", r"\(ha\)", {"Birim": "ha"}), ("C", r"\(ton\)", {"Birim": "ton"})])
# --- TARSİM
_TRK = [("C", r"(?i)poliçe", {"Birim": "adet"}), ("C", r"(?i)\(da\)|alan", {"Birim": "da"}), ("C", r"(?i)\(TL\)|tazminat", {"Birim": "TL"}),
        ("C", r"(?i)işletme", {"Birim": "adet (işletme)"})]
c(TG, "EK 1.5", s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu="TARSİM turunçgil sigortası: {C0} " + _tg("EK 1.5"), Gösterge="{C1}"), v="Değer", kural=_TRK)
for _t, _k, _b in (("EK 1.6", "Zarar gören turunçgil üretim alanı", "da"), ("EK 1", "Turunçgil üretiminde ödenen tazminat", "TL"),
                   ("EK 1.8", "Zarar gören turunçgil işletme sayısı", "adet (işletme)")):
    c(TG, _t, s=GEN, yan_yana=[0], f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu=f"TARSİM: {_k} — tür: {{C1}} " + _tg("EK 1.7" if _t == "EK 1" else _t), Gösterge=_k, Birim=_b), v="Değer",
      kural=[("C", r"Toplam$", {"Konu": f"TARSİM: {_k} — turunçgil toplamı " + _tg("EK 1.7" if _t == "EK 1" else _t)})])
CFG[(TG, "EK 1")]["not_"] = "Belgede 'EK 1.7' numaralı tablo; Docling başlığı 'EK 1' + '7. Turunçgil…' olarak böldü."
for _t, _u, _g, _b in (("EK 2.22", "Portakal", "Kesilen toplam poliçe sayısı", "adet"), ("EK 2.23", "Portakal", "Sigortalanan üretim alanı", "da"),
                       ("Ek 3.17", "Mandarin", "Kesilen toplam poliçe sayısı", "adet"), ("EK 3.18", "Mandarin", "Toplam sigortalanan alan", "da"),
                       ("EK 4.16", "Limon", "Kesilen toplam poliçe sayısı", "adet"), ("EK 4.17", "Limon", "Toplam sigortalanan alan", "da"),
                       ("EK 5.14", "Altıntop", "Toplam sigortalanan alan", "da")):
    c(TG, _t, s=GEN, il="R", il_kontrol=True, f=dict(İlçe_veya_alt_bölge="İl geneli", Konu=f"TARSİM {_u.lower()} sigortası {_tg(_t)}", Gösterge=_g, Birim=_b), v="Değer",
      kural=[DEG, ("R", r"(?i)^toplam$", {"_il": "Türkiye", "İlçe_veya_alt_bölge": "Türkiye toplamı (tablodaki)"})])
for _t, _u, _g, _b, _yy in (("EK 2.24", "Portakal", "Zarar gören alan", "da", None), ("EK 2.25", "Portakal", "Ödenen tazminat", "TL", None),
                            ("EK 2.26", "Portakal", "Zarar gören işletme sayısı", "adet (işletme)", [0]),
                            ("EK 3.19", "Mandarin", "Zarar gören alan", "da", [0]), ("EK 3.20", "Mandarin", "Ödenen tazminat", "TL", [0]),
                            ("EK 3.21", "Mandarin", "Zarar gören işletme sayısı", "adet (işletme)", [0]),
                            ("EK 4.18", "Limon", "Zarar gören alan", "da", None), ("EK 4.19", "Limon", "Ödenen tazminat", "TL", None),
                            ("EK 4.20", "Limon", "Zarar gören işletme sayısı", "adet (işletme)", None),
                            ("EK 5.15", "Altıntop", "Zarar gören alan", "da", [0]), ("EK 5.16", "Altıntop", "Ödenen tazminat", "TL", None),
                            ("EK 5.17", "Altıntop", "Zarar gören işletme sayısı", "adet (işletme)", [0])):
    c(TG, _t, s=GEN, yan_yana=_yy, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu=f"TARSİM {_u.lower()}: şok türü {{C1}} {_tg(_t)}", Gösterge=_g, Birim=_b), v="Değer",
      kural=[("C", r"(?i)ödenen tazminat \(tl\)$|toplam$", {"Konu": f"TARSİM {_u.lower()}: tüm şoklar {_tg(_t)}"})])
for _t, _u, _g, _b in (("EK 2.27", "Portakal", "Zarar gören üretim alanı", "da"), ("Docling tablo 63", "Portakal", "Ödenen tazminat", "TL"),
                       ("EK 3.22", "Mandarin", "Zarar gören üretim alanı", "da"), ("Docling tablo 94", "Mandarin", "Ödenen tazminat", "TL"),
                       ("EK 4.21", "Limon", "Zarar gören üretim alanı", "da"), ("Docling tablo 122", "Limon", "Ödenen tazminat", "TL")):
    _ek = _t if _t.startswith("EK") else {"Docling tablo 63": "EK 2.27", "Docling tablo 94": "EK 3.22", "Docling tablo 122": "EK 4.21"}[_t] + " (alt tablo: tazminat)"
    c(TG, _t, s=GEN, il="R", il_kontrol=True, yil=2024, f=dict(İlçe_veya_alt_bölge="İl geneli", Konu=f"TARSİM {_u.lower()}: şok türü {{C1}} {_tg(_ek)}", Gösterge=_g, Birim=_b), v="Değer",
      kural=[("C", r"Toplam$", {"Konu": f"TARSİM {_u.lower()}: tüm şoklar {_tg(_ek)}"})])
CFG[(TG, "Docling tablo 122")]["not_"] = "Alt tablonun belgedeki başlığı 'portakal üreten işletmelere … ödenen tazminat' diyor; tablo limon bölümünde (EK 4.21) — başlık belge hatası olabilir (eksik listesinde)."
c(TG, "EK 5.18", s=GEN, il="R", il_kontrol=True, yil=2024, bas={"TARSİM' kayıtlı zarar gören altıntop üretim alanının illere göre dağılımı ve illere göre ödenen tazminat, 2024 / ": ""},
  f=dict(İlçe_veya_alt_bölge="İl geneli", Konu="TARSİM altıntop: şok türü {C0} " + _tg("EK 5.18")), v="Değer",
  cok_kural=True, kural=[("C", r"^Toplam /", {"Konu": "TARSİM altıntop: tüm şoklar " + _tg("EK 5.18")}),
         ("C", r"(?i)zarar gören sigortalı alan", {"Gösterge": "Zarar gören sigortalı alan", "Birim": "da"}),
         ("C", r"(?i)ödenen tazminat", {"Gösterge": "Ödenen tazminat", "Birim": "TL"})])
# --- Türkiye dış ticaret
_TTR = lambda u, ak: [_IND, _FOB, _YUZ,
    ("C", r"(?i)miktar[^/]*$", {"_v": "Miktar", "Birim": "ton"}), ("C", r"(?i)değer[^/]*$", {"_v": "Değer", "Para_birimi": "bin ABD doları"})]
for _t, _u, _ak, _yy in (("EK 1.9", "Turunçgil (toplam)", "İhracat", None), ("EK 1.12", "Turunçgil (toplam)", "İthalat", None),
                         ("EK 2.28", "Portakal", "İhracat", None), ("EK 3.23", "Mandarin", "İhracat", None),
                         ("EK 3.25", "Mandarin (Satsuma)", "İhracat", [0]), ("EK 3.26", "Mandarin (diğer)", "İhracat", [0]),
                         ("EK 4.22", "Limon", "İhracat", [0]), ("EK 4.23", "Limon", "İthalat", [0]),
                         ("EK 5.19", "Altıntop", "İhracat", [0]), ("EK 5.20", "Altıntop", "İthalat", [0])):
    c(TG, _t, s=TC, yan_yana=_yy, f=dict(Ürün=f"{_u} {_tg(_t)}", Akış=_ak, Partner_ülke="Dünya"), v=None, kural=_TTR(_u, _ak))
CFG[(TG, "EK 5.20")]["kural"] = [("C", r"^[\d.,]+$", {"_atla": "s.314 devam sayfası: Docling ilk veri satırını (2003) sütun başlığı yaptı; bu sütunlar başlıksız (eksik listesinde)"})] + CFG[(TG, "EK 5.20")]["kural"]
CFG[(TG, "EK 4.23")]["not_"] = CFG[(TG, "EK 5.20")]["not_"] = "Belgede ithalat tablosunun son sütun başlığı 'İhracat Fiyatı (fob)' yazıyor (türetilmiş; aktarılmadı)."
for _t, _ak, _ol in (("EK 1.10", "İhracat", "ton"), ("EK 1.13", "İthalat", "ton")):
    c(TG, _t, s=TC, f=dict(Ürün="{C0} " + _tg(_t), Akış=_ak, Partner_ülke="Dünya", Birim=_ol), v="Miktar", kural=[_YUZ])
for _t, _ak in (("EK 2.29", "İhracat"), ("EK 3.24", "İhracat")):
    c(TG, _t, s=TC, f=dict(Ürün="{C0} " + _tg(_t), Akış=_ak, Partner_ülke="Dünya", Birim="ton"), v="Miktar",
      kural=[_YUZ, ("C", r"(?i)^toplam", {"Ürün": ("Portakal" if _t == "EK 2.29" else "Mandarin") + " (toplam) " + _tg(_t)})],
      bas={"Washington novel İhracat": "Portakal (Washington novel) / İhracat", "Diğer Portakallar İhracat": "Portakal (diğer) / İhracat",
           "Satsuma / ": "Mandarin (Satsuma) / ", "Diğer Mandarinler / ": "Mandarin (diğer) / "})
c(TG, "EK 2.31", s=TC, f=dict(Ürün="Portakal ({C}) " + _tg("EK 2.31"), Akış="İhracat", Partner_ülke="Dünya", Para_birimi="ABD doları"), v="Değer",
  kural=[("C", r"^Toplam$", {"Ürün": "Portakal (toplam) " + _tg("EK 2.31")})], not_="Birim tablo üst başlığından: 'Çeşitlerine göre Türkiye toplam ihracat değeri ($)'.")
c(TG, "EK 2.32", s=TC, sutun_adi={1: "Portakal (Washington novel) / İthalat Miktarı (ton)", 2: "Portakal (Washington novel) / İthalat Değeri (000 $)",
                                  3: "Portakal (diğer) / İthalat Miktarı (ton)", 4: "Portakal (diğer) / İthalat Değeri (000 $)",
                                  5: "Portakal (toplam) / İthalat Miktarı (ton)", 6: "Portakal (toplam) / İthalat Değeri (000 $)",
                                  7: "Portakal (toplam) / Miktar İndeksi", 8: "Portakal (toplam) / Değer İndeksi"},
  f=dict(Ürün="{C0} " + _tg("EK 2.32"), Akış="İthalat", Partner_ülke="Dünya"), v=None, kural=_TTR("", ""),
  gorsel="PDF s.238 pdftotext düzen satırlarıyla kontrol: çok katmanlı başlık (çeşit × Miktar/Değer) Docling'de tek katmana inmişti; sütun sırası (1-8) pdftotext başlık sırasıyla eşlendi, 2000 satırı 50|18|0|0|50|18|100|100 ve 2023 satırı birebir aynı.")
c(TG, "EK 3.27", s=TC, f=dict(Ürün="Mandarin ({C0}) " + _tg("EK 3.27"), Akış="İthalat", Partner_ülke="Dünya"), v=None, kural=_TTR("", ""))
# --- dünya ülke tabloları: yalnız Türkiye
for _t, _u, _ak in (("EK 2.7", "Portakal suyu", "İhracat"), ("EK 2.8", "Portakal suyu", "İthalat"), ("EK 2.9", "Konsantre portakal suyu", "İhracat"),
                    ("EK 2.10", "Konsantre portakal suyu", "İthalat"), ("EK 4.10", "Limon suyu", "İhracat"), ("EK 4.11", "Limon suyu", "İthalat"),
                    ("EK 4.12", "Konsantre limon suyu", "İhracat"), ("EK 4.13", "Konsantre limon suyu", "İthalat"),
                    ("EK 5.8", "Altıntop suyu", "İhracat"), ("EK 5.9", "Altıntop suyu", "İthalat"), ("EK 5.10", "Konsantre altıntop suyu", "İhracat"),
                    ("EK 5.11", "Konsantre altıntop suyu", "İthalat")):
    c(TG, _t, s=TC, dunya="R", f=dict(Ürün=f"{_u} {_tg(_t)}", Akış=_ak, Partner_ülke="Dünya", Birim="ton"), v="Miktar",
      kural=[("C", r"(?i)değişim", {"_atla": "türetilmiş sütun (değişim %)"})],
      not_="'*' hücreleri veri yok (boş bırakıldı); sayılar belgede noktalı ondalıkla yazılmış (ör. 3195.8 = 3.195,8 ton).")
for _t, _u in (("EK 2.3", "Portakal"), ("EK 3.3", "Mandarin"), ("EK 4.3", "Limon"), ("EK 5.3", "Altıntop")):
    c(TG, _t, s=UF, dunya="C", yan_yana=[0] if _t == "EK 2.3" else None, bas={"Portakal üretici fiyatları ($/ton) / ": ""},
      f=dict(Ürün=f"{_u} {_tg(_t)}", Pazar="Üretici fiyatı (ülkeler karşılaştırması)", Para_birimi="ABD doları", Birim="$/ton"), v="Fiyat")
# --- arz-kullanım dengesi
for _t, _u in (("EK 2.33", "Portakal"), ("EK 3.28", "Mandarin"), ("EK 4.24", "Limon"), ("EK 5.21", "Altıntop")):
    c(TG, _t, s=GEN, f=dict(İlçe_veya_alt_bölge="Türkiye geneli", Konu=f"{_u} arz-kullanım dengesi {_tg(_t)}", Gösterge="{R}", Birim="ton"), v="Değer",
      kural=[("R", r"(?i)yeterlilik", {"_atla": "türetilmiş satır (yeterlilik derecesi %; belge hesabı)"}),
             ("R", r"(?i)kişibaşı|kişi başı", {"_atla": "türetilmiş satır (kişi başı tüketim; belge hesabı)"})])
# --- çiftçi eline geçen fiyat
c(TG, "EK 2.34", s=UF, yan_yana=[0], f=dict(Ürün="{C1} " + _tg("EK 2.34"), Pazar="Çiftçi eline geçen fiyat (Türkiye)", Para_birimi="TL", Birim="TL/kg"), v="Fiyat")
ELLE[(TG, "EK 4.21")] = dict(sayfa=290, gorsel="PDF s.290 görüntüsü ve pdftotext düzen satırlarıyla okundu: Adana satırında Yangın hücresi boş; Docling sonraki dört değeri (16,40 / 22,89 / 2.102,19 / 37,64) birer sütun sola kaydırmıştı (pdfplumber sütun denetimi de uyumsuz buldu). Tablonun sağ kenarı (Toplam sütunu) sayfa dışına taşıyor, okunamadı.", satirlar=[
    (_il, _h, _v) for _il, _dz in (("Adana", "12,40 6.374,72 409,82 16,40 _ 22,89 2.102,19 37,64"), ("Antalya", "0 137,77 47,08 68,37 316,00 0 27,84 0"),
                                   ("Hatay", "0 90,74 3,83 0 6,53 0 23,67 0"), ("Mersin", "0 1.343,59 767,01 29,50 103,43 0 902,44 4,32"),
                                   ("Muğla", "0 303,03 0 0 0 0 94,84 0"))
    for _h, _v in zip(("Deprem", "Dolu", "Fırtına", "Sel ve Su Baskını", "Yangın", "Heyelan", "Sıcak Hava", "Taşıt Çarpması"), _dz.split()) if _v != "_"])
CFG[(TG, "EK 4.21")]["gorsel"] = ELLE[(TG, "EK 4.21")]["gorsel"]
CFG[(TG, "EK 1.12")]["gorsel"] = ("PDF s.205 pdftotext düzen satırlarıyla kontrol: 2012 sonrası indeks hücreleri belgede boşlukla bölünmüş ('64 643'), bu yüzden satır doğrulaması küme düzeyinde kaldı; "
    "miktar ve değer sütunları pdftotext satırlarıyla ve pdfplumber sütun denetimiyle birebir (2012: 47.332 | 19.326; 2023: 90.715 | 52.219). İndeks ve fob fiyat sütunları aktarılmadı.")
CFG[(TG, "EK 5.21")]["sutun_adi"] = {i: str(2012 + i) for i in range(1, 11)}
CFG[(TG, "EK 5.21")]["gorsel"] = ("PDF s.314-315 pdftotext düzen satırlarıyla kontrol: tablo sayfa sonunda bölünmüş; Docling s.315'te 'Toplam Arz' satırının değerlerini sütun başlığı yaptı. "
    "Sütun sırası her iki sayfada 2013…2022 (s.314 başlığı); s.315 satırları bu sırayla eşlendi (ör. Yurtiçi Kullanım 2013 = 45.581, 2022 = 94.341). Toplam Arz satırı (türetilmiş: kullanılabilir üretim + ithalat) hücre olarak okunamadı.")
