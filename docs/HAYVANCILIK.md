# Hayvancılık araştırma katmanı

Birinci dilim. Tarih: 9 Aralık 2026. Yayın kapalı.

Bu katman bir depo değildir. Soru alt soruya ayrılır, alt soru kayda bağlanır, kayıt kökenine göre sayılır. Aynı köken ikinci kez bağımsız kanıt olmaz. Çelişki gizlenmez. Ölçüm, tahmin, model ve hesap aynı cümlede eşitlenmez. Eksik yer "kanıt gerekli" diye yazılır.

## Dört arşiv

| Arşiv | Bu dilimde | Erişilmeyen |
|---|---|---|
| FAOSTAT | Toplu dosya. QCL üretim ve hayvan, üretici fiyatı, ticaret, emisyon toplamı, emisyon yoğunluğu. Türkiye, Hollanda, İrlanda, Yeni Zelanda, Brezilya, ABD, Almanya, Fransa. Yıl 2000 ve sonrası. | `fenixservices.fao.org` zaman aşımı. Kapı, erişilemeyen robots.txt için tümünü yasak sayar. API kullanılmadı. `faostatservices` API yolu 404. |
| TÜİK | Yok. | Veri portalı JavaScript kabuğu verdi, tablo gelmedi. Site haritasında bülten adresi yok. biruni.tuik.gov.tr robots.txt 503, istek atılmadı. SDMX anahtarı yok, anahtarsız istek 401. |
| Ulusal Süt Konseyi | Tavsiye fiyat tablosu, parite tablosu, yem fiyatı grafikleri, maliyet PDF arşivi. | Lisans sayfası bulunamadı. Bazı eski PDF adresleri açılmadı. Bölge sütunları metin katmanında karışan PDF'lerde tek değer yoksa kayıt yazılmadı. |
| TÜRKİYEM-BİR | Yem Magazin sayı 105 (kapak: Nisan 2026). Ana sayfa 403. Dosya merkezindeki PDF 200. | 2019 raporunun fiyat tablosu sütunları ayrılmadı. Lisans sayfası yok. |

Ayrıntılı erişim listesi `datasets/hayvancilik/erisim.json`.

FAOSTAT lisansı CC BY 4.0. Atıf: FAO, FAOSTAT, erişim 9 Aralık 2026, https://www.fao.org/faostat . Toplu dosya adresi manifestte. USK ve TÜRKİYEM-BİR lisansı doğrulanamadı. Ham zip ve PDF depoya konmadı. Depoda türetilmiş satır ve manifest var: adres, yayın tarihi, erişim tarihi, SHA-256, eksik alan.

## Kayıt

Her sayıda şu alanlar durur: kaynak adresi, yayın tarihi (yoksa boş), erişim tarihi, ülke, il, tür, kalem, gösterge, dönem, değer, birim, kanıt düzeyi, ölçüm türü, lisans, köken, yöntem, kısa alıntı, bayrak.

Ölçüm türü: `olcum`, `tahmin`, `model`, `hesap`, `dis_kurum`, `seri_kirilmasi`. FAOSTAT bayrak anlamı toplu dosyanın `Flags.csv` listesinden alındı. A resmi, E tahmin, I atama, F öngörü, X dış kurum, B seri kırılması. M ve L boş değerdir, yazılmaz. Ticaret notunda "Estimated" geçiyorsa satır tahmindir.

Kanıt düzeyi: K1 birincil resmi ölçüm (bu dilimde TÜİK'in kendi dosyası yok), K2 kurumun kendi fiyatı, tavsiyesi ya da tahmini, K3 yeniden yayımlama, K4 model. Reklam kanıt değildir. Yem Magazin kapağındaki ilan satıra girmedi.

Köken: FAOSTAT'ta Türkiye ve bayrak A ise köken TÜİK'tir. Hollanda'nın resmi bayrağı Hollanda'nın ulusal istatistiğidir, TÜİK değildir. FAO tahmini ayrı köktür. Emisyon FAO TIER 1 ile UNFCCC ayrı köktür ve ikisi de modeldir. USK'nın TÜİK diye andığı üretim sayfası bu dilimde sayıya çevrilmedi. Dergideki il tablosunun kaynak satırı Gıda ve Kontrol Genel Müdürlüğü ise köken odur.

## Akıl

`python -m app.hayvancilik rapor` iki pilotu çalıştırır.

Belirsizlik: iki ayrı ölçüm kökeni ve çelişki yoksa yüksek. Tek ölçüm kökeni ya da kapsamı yazılı hesap orta. Yalnız tahmin ya da model düşük. Bağımsız kökenler aynı anahtarda ayrı sayı yazıyorsa çelişkili. Kayıt yoksa kanıt yetersiz. Aynı kökenin iki sayısı bağımsız çelişki sayılmaz, raporda ayrıca durur.

Kök neden beş başlıktır: Türkiye'de durum, dünyadan örnek, bilimsel kanıt, ekonomik etki, uygulanabilir seçenek. Boş başlık atlanmaz.

Altı karar sorusu da durur. Bu dilimde hiçbiri cevaplandı yazılmaz. Maliyet düzeyi, "Türkiye'de neden uygulanmıyor" sorusunun cevabı değildir. Sayısal başarısızlık ihtimali yazılmaz.

FAOSTAT USD üretici fiyatı maliyet değildir. SAGP katsayısı bu dört arşivde yoktur, çevrilmez. Kur ve endeks de kayıtsız uygulanmaz. FAOSTAT üretici fiyat endeksi varsa yalnız aynı endeks içinde kullanılır ve tüketici enflasyonu diye adlandırılmaz.

Litre maliyeti, belgedeki yem gideri, diğer gider, düşülen gelir ve günlük süt birlikteyse yeniden hesaplanır. Sonuç kaynak değeri değiştirmez. Aynı belge ikinci köken değildir. Aralık olan fiyat orta noktaya çekilmez.

Besin başına maliyet kuru madde, enerji ya da protein kaydı ister. Bu dilimde o kayıt yok. Motor "kanıt gerekli" der.

Metin yem formülü ya da veteriner tedavisi değildir.

## İki pilot

İkisi de `kismi`, belirsizlik `orta`. Gerçek kayıt var. Nedeni ayıran çalışma ve hakemli kanıt yok. Bu yüzden `tamam` yazılmaz. Farklı ülkelerin resmi fiyatları birbirini doğrulamış sayılmaz.

Süt maliyeti pilotu USK'nın litre maliyetini, pariteyi ve tavsiye fiyatı kullanır. Kapsam belgede ne yazıyorsa odur: çoğu tabloda Holstein, günlük süt, 10 baş ve üzeri, desteklerin dahil olup olmadığı. Bu, Türkiye'nin ölçülmüş ortalama maliyeti değildir.

Yem pilotu USK süt yemi fiyatını ve dergideki karma yem üretimini kullanır. "Nasıl düşürülür" için kaynaklı seçenek yoktur. Motor seçenek uydurmaz.

## Sayım, 9 Aralık 2026

Türetilmiş kayıt 30.460. Köken: FAOSTAT üzerinden TÜİK 2.656, diğer ülkelerin resmi aktarımı ayrı ayrı, FAO tahmini 3.217, FAO modeli 4.343, FAO Tier 1 emisyon 1.728, UNFCCC 799, dış kurum bayrağı 441, USK 1.199, Gıda ve Kontrol aktarımı 892. Ayrıntı `datasets/hayvancilik/manifest.json`.

USK: 42 tavsiye fiyat dilimi, 138 parite, 86 litre maliyeti. Aralık olan fiyat yazılmadı. Gıda ve Kontrol tablosundan 81 il satırı. Bölge toplamı il diye yazılmadı.

Sınıflanan konu 392. Hedef 500. Nitelikli kaynak hedefi 300. Bu dilimde işlenen arşiv 4, TÜİK'in kendi tablosu alınamadı.

## #238 ile sınır

#238 tarımsal teknoloji katmanı ve 20 teknoloji pilotudur. Ortak olanlar akıllı yemleme (13), robotik sağım (14) ve süt sığırında sıcak stres (15). Onların kartı, TRL ve puanı orada durur. Bu katman o motoru kopyalamaz. Buradaki iki pilot süt maliyeti ve yem maliyetidir. İkisi de istatistik ve hesap sorusudur, teknoloji puanı değildir.

Ortak üç pilotun kaynağı 9 Aralık gecesi yeniden okundu (`datasets/agtech/kaynak_dogrulama.json`): akıllı yemleme derlemesi ABD ağırlıklı, robotik sağımda Avustralya'da kârlılık farkı yok, sıcaklık stresinde Padova'da fan + duşlama ile süt verimi %5,0 yüksek (gözlem). Hiçbiri Türkiye ölçümü değildir. Sıcaklık stresi maruziyeti için 81 il aylık THI yaklaşımı `datasets/iklim/thi_il_aylik.csv.gz` içindedir; il süt sığırı sayısı (TÜİK) olmadan maruz kalan hayvan hesaplanmaz.

## Taksonomi ve sonraki dilimler

`config/hayvancilik_taksonomi.json` 22 alanı, 19 sorunu ve 20 pilotu sınıflar. Konu sayısı 392. Proje hedefi 500 konu, 300 nitelikli kaynak, 20 pilottur. Sonraki dilimler `ROADMAP.md` içindedir. Robotik sağım ve sıcak stres pilotlarının durumu `agtech_238` olarak işaretlidir.

Hazine sayacı (`app/kayit.py`) bu dosyayı okumaz. Bu satırlar `research.duckdb` içine yazılmadı. İş akışı dosyasına dokunulmadı.

## Yem besin değerleri (10 Aralık 2026)

`datasets/hayvancilik/yem_besin_degerleri.csv`: 381 yem × parametre satırı, üç DergiPark makalesinden birebir.

| Kaynak | Ne var | Lisans |
|---|---|---|
| Sırakaya ve Küçük 2019, doi:10.34108/eujhs.460877, Tablo 1 | Kayseri Develi, tek süt işletmesi, Kasım 2014–Nisan 2015; 14 hammadde, 302 örnek. KM, HP, HY, HK, ADF, NDF, ADL, ADICP, NDICP ölçüm; NFC, DDM, DMI, TDN, ME, NEL, NEM, NEG, NEL3x NRC 2001 hesabı. 251 satır. | PDF'te yazılı değil |
| Şengül ve Ak 2025, doi:10.30910/turkjans.1583364, Tablo 1 | Bursa 2023 kuzu denemesi: yoğun yem karması ve yonca kuru otu, % KM; ME TSE 1991 hesabı. 22 satır. | PDF'te yazılı değil |
| Meşe ve Gülümser 2021, doi:10.17097/ataunizfd.849226, Çizelge 3–4 | Bilecik, 18 silajlık mısır çeşidi, 2019–2020: HP, ADF, NDF. 108 satır. | CC BY-NC 4.0 |

- Paket kullanıcıdan geldi. Örnek satırlar kaynak tablolarla karşılaştırıldı: Kaynak 1'den arpa, ATK, mısır silajı ve yonca için KM ve HP; Kaynak 2'den HP ve ME; Kaynak 3'ten ADA-523 ve Dragma için ADF, ADA-523 için HP. Hepsi aynı çıktı.
- Kaynak 3'te iki çeşidin "ortalama" sütunu yıl değerleriyle tutmuyor (ADA-523 ADF 36,21; yıllar 31,33 ve 35,92). Bu yüzden dosyaya yalnız yıl değerleri alındı.
- PDF'ler depoya konmadı. Lisansı yazmayan makaleler için yeniden yayın editör kararıdır.
- `temel` sütunu: yas, km ya da belirtilmemis. Kaynak 1 ve 3 temel yazmıyor; bu satırlarla protein ve enerji maliyeti hesaplanmaz.
- Enerji sistemleri birbirine çevrilmez (NRC 2001 Mcal/kg, TSE 1991 kcal/kg KM).

`python -m app.yem_besin uret`, `yem_besin_basina_maliyet.csv` dosyasını USK 2026-09 yem fiyatı ve `besin_maliyeti` ile üretir. Bu bir örnek hesaptır: fiyat Türkiye ortalaması, besin değeri ise tek işletme ya da tek denemeden. Yonca kuru otu (kaynak 2) için sonuç 1,51 TL/MJ ME ve 75,62 TL/kg HP. Süt yemi için kaynaklı besin değeri yok, satırı `kanit_gerekli`. Reçete ya da rasyon önerisi yok.

Sırada: Feedipedia, INRAE ve CVB tabloları (bu oturumun ağ ayarı engelliyor), mineral, nişasta ve sindirilebilirlik ölçümleri, süt yemi analizleri.
