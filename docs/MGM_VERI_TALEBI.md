# MGM veri talebi

Kontrol: 2026-12-09. Bu belge talep listesi ve dilekçe taslağıdır. **Gönderilmedi.** e-Devlet'e, KEP'e veya posta kutusuna hiçbir yazı çıkmadı.

Ham kural: `config/iklim_ham_veri.json` içinde `mgm.ham_yeniden_dagitim_izni` false. İzin yazıyla açılmadan ham dosya depoya girmez. İzin yoksa depoya yalnız türetilmiş özet girebilir. Yükleyici `app/mgm_istasyon.py` satırlı dosyayı bu bayrak kapalıyken reddeder. Envanter durumu: talep aşamasında.

## Başvuru yolu (okunan sayfalar)

Günlük gözlem için iki kapı yazıyor. İkisi de bu çalışmada kullanılmadı.

1. e-Devlet MEVBİS: https://www.turkiye.gov.tr/mevbis-meteorolojik-veri-bilgi-satis-sunum-sistemi (sayfa 2026-12-09'da açıldı). Hizmet standardı, e-Devlet başvurusunda belge istenmediğini yazar: https://www.mgm.gov.tr/FILES/kurumsal/kamuhizmet/meteorolojikveri.pdf
2. Evrak: aynı PDF, dilekçe veya yazı, ücretsiz siparişte resmî onay yazısı, ücretli siparişte ödeme dekontu ister. Süre: ödeme dekontundan itibaren en geç 7 iş günü. İlk başvuru yeri Meteorolojik Veri İşlem Dairesi Başkanlığı. Adres: Kütükçü Alibey Caddesi No:4, 06120 Kalaba, Keçiören, Ankara. KEP, ücretli ürün sayfasında `meteorolojigenelmudurlugu@hs01.kep.tr` diye duruyor: https://mgm.gov.tr/site/urunler.aspx?u=tum

İklim projeksiyonu kılavuzu ayrı bir iştir (model, RCP, 2015–2098). Gözlem talebinin yerine geçmez: https://www.mgm.gov.tr/iklim/iklim-degisikligi.aspx?s=veriTalebi

## Ücret ve muafiyet

Sayısal fiyat listesi ücretli ürün sayfasında yok. Sayfa, ücreti Halkbank Keçiören Şubesi hesabına yatırmayı yazar. IBAN, sayfada: TR59 0001 2009 3840 0004 0001 21. Pazarlama: pazarlama@mgm.gov.tr, (312) 302 2111.

2026 iklim istatistikleri metaverisi (27 Ocak 2026): özel sektör bilgi edinme veya dilekçeyle ücreti karşılığı; kamu kuruluşları ile üniversite ve öğrenciler resmî belgeyle belli bir kotaya kadar ücretsiz, kota aşımında ücretli. Kotanın kaç birim olduğu metinde yok. https://www.mgm.gov.tr/FILES/resmi-istatistikler/2026_%C4%B0klim_Metaveri.pdf

Muafiyet usulü kamu kurum ve kuruluşları içindir: https://www.mgm.gov.tr/FILES/kurumsal/mevzuat/muafiyet.pdf

- Madde 4(f)(1): yer, deniz ve yüksek atmosfer gözlemlerinden günlük, aylık ve yıllık parametre bilgileri muafiyet listesinde. Metin yıl sınırı yazmıyor. Saatlik parametre aynı maddenin (d) bendinde 5 yıl.
- Madde 6: muafiyetle alınan veri ve ürün, MGM'nin yazılı izni olmadan üçüncü kişi ve kurumlarla paylaşılamaz; kaynak belirtilmeden kullanılamaz.

Üniversite kotası ile kamu kurumu muafiyeti aynı cümle değildir. Dilekçe ikisini de sorar. Sayı uydurulmadı.

## İstenen veri

İstasyon listesi: numara, ad, il, ilçe, koordinat, rakım, açılış, kapanış, tür (klasik veya otomatik). Boş alan tahmin edilmeyecek.

Günlük, 2015–2025, her değer için kalite işareti ve eksik veri kodu:

- en yüksek, en düşük ve ortalama sıcaklık
- toplam yağış
- bağıl nem
- rüzgâr hızı
- güneşlenme süresi veya güneş radyasyonu (ET₀ için)
- çim (yer) minimum sıcaklığı (don doğrulaması için en gerekli olan)
- varsa A sınıfı açık yüzey buharlaşması

Aşama, maliyeti sınırlamak için:

1. Çukurova pilotu: Adana, Mersin, Hatay ve Osmaniye'deki bütün istasyonlar. Özellikle Tarsus (17978; numara editör listesinden), Ceyhan ve Kozan. Ceyhan ve Kozan numarası bu depoda doğrulanmadı, dilekçede ilçe adıyla istenir.
2. Malatya, Nisan 2025 don olayını doğrulamak için.
3. 81 ilde, tarım alanında duran, il merkezindeki kent istasyonu olmayan birer istasyon.

## Açık kaynak taraması: kap buharlaşması ve çim minimumu (9 Aralık 2026 gece)

Editör paketi `AgroEngine_Buharlasma_Cim_Minimum_Arastirma.zip` (23 kaynak adayı, ham veri yok) denetlendi:

- NOAA GHCN-Daily: depodaki `ghcnd-inventory.txt` taraması (#231 paketi) Türkiye'nin 59 istasyonunda EVAP, MNPN, MXPN, MDEV, DAEV satırı bulmadı. Yalnız sıcaklık, yağış ve kar. NOAA'dan kap buharlaşması yolu kapalı.
- Bağımsız kap ölçümü: PeerJ 17685 (Kahramanmaraş Sütçü İmam Üniversitesi kampüsü, 37°35′36″K 36°49′20″D, 508 m): yazarların kendi PLC denetimli A sınıfı kabı, Temmuz–Ekim 2020 ve 2021, 123 gün. Gerçek Kp (FAO-56 ET₀ / Epan) sezon ortalaması 2020'de 0,60, 2021'de 0,65. Ek 1 ve 2 günlük iklim, ET₀ ve Epan tablosudur. MGM'den bağımsız tek açık günlük kap serisi adayıdır; ekler editörce indirilirse AgERA5 ET₀ (Kahramanmaraş hücresi) ile eşleşmiş günlerde karşılaştırılabilir. Ek dosya lisansı doğrulanmadı.
- PeerJ 11571 (GAP, 2008–2017): veri MGM kökenli, ekte yalnız şekiller var; sayısal kap verisi yok.
- Çim minimumu: açık günlük seri bulunmadı. "Frost Calendar of Turkey" (81 istasyon, 1978–2012, 10 cm çim minimumu) yalnız ilk/son eşik tarihleri verir; lisansı doğrulanmadı. Bu tarihler 10 Aralık'ta depoya alındı (`datasets/iklim/don_takvimi_karaoglu2014.csv`, `app/don_takvimi.py`); yıllık seri yerine geçmez. MGM ürün kataloğu topraküstü minimumu ücretli/izinli ürün olarak listeler.
- Sonuç: kap buharlaşması ve çim minimumu için tek yol MGM. Dilekçeye eklenmesi önerilenler: çim minimumu sensör yüksekliği, cihaz/kap değişiklik kayıtları, gözlem saati, kışın ölçüm yapılmayan günlerin kodu; mümkünse 1981–2025.

## Dilekçe taslağı

Aşağıdaki köşeli parantezler doldurulmadan gönderilmez.

```
T.C.
METEOROLOJİ GENEL MÜDÜRLÜĞÜ
Meteorolojik Veri İşlem Dairesi Başkanlığı

Konu: Günlük meteoroloji verisi talebi (araştırma)

[Kurumun adı]
[Adres]

Meteoroloji Genel Müdürlüğünüzden, araştırma amacıyla, aşağıda sınırları çizilen günlük istasyon verisini talep ediyorum. Başvuru, e-Devlet üzerindeki MEVBİS kapısı (https://www.turkiye.gov.tr/mevbis-meteorolojik-veri-bilgi-satis-sunum-sistemi) ve kurumunuzun hizmet standardı (meteorolojikveri.pdf) izlenerek yapılır. Bu yazı taslaktır; henüz gönderilmemiştir.

1. İstasyon listesi
İstasyon numarası, adı, ili, ilçesi, koordinatı, rakımı, açılış ve kapanış tarihi, türü (klasik veya otomatik).

2. Günlük veri, 1 Ocak 2015 – 31 Aralık 2025
Her değerin yanında kalite işareti ve eksik veri kodu olmak üzere:
en yüksek sıcaklık, en düşük sıcaklık, ortalama sıcaklık, toplam yağış, bağıl nem, rüzgâr hızı, güneşlenme süresi veya güneş radyasyonu, çim (yer) minimum sıcaklığı, varsa A sınıfı açık yüzey buharlaşması.

3. Kapsam, üç aşama
a) Adana, Mersin, Hatay ve Osmaniye'deki bütün istasyonlar. Tarsus (17978), Ceyhan ve Kozan özellikle.
b) Malatya (Nisan 2025 don olayının doğrulanması).
c) 81 ilin her birinde, tarım alanında duran bir istasyon. İl merkezindeki kent istasyonu tercih edilmesin.

4. Kullanım şartı
Lütfen yazılı olarak bildiriniz:
- Ham verinin kamu yazılım deposunda paylaşılmasına izin var mıdır?
- İl özeti gibi türetilmiş istatistiklerin yayımlanmasına izin var mıdır?
- Bu talep için ücret nedir? Üniversite ve araştırma muafiyeti veya kotası bu talebe uygulanır mı, kota ne kadardır?
- Muafiyet usulü Madde 6'daki üçüncü kişilerle paylaşmama şartı, türetilmiş il özetini de kapsar mı?

İzin verilmezse ham veri depoya konmayacak, yalnız izin verilen türetilmiş özet kullanılacaktır. Verinin MGM'den alındığı her kullanımda belirtilecektir.

Gereğini arz ederim.

[Tarih]
[Ad, unvan, imza]
[E-posta] [telefon]
```
