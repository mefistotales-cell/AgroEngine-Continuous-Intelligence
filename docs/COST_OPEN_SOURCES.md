# Açık ara kaynaklardan maliyet değerleri ve AgroEngine hesabı

Editör kararı (8 Aralık 2026): il müdürlüğü maliyet çizelgeleri için resmî bilgi edinme talebi yürürken kamuya açık maliyet hesapları **ara kaynak** olarak kullanılır (`docs/COST_SOURCE_CATALOG.md`). Bu belge o ara kaynaklardan gerçekten alınmış değerleri ve ayrı bir "AgroEngine hesabı" iskeletini anlatır.

## Aşama 1: `config/cost_open_sources.json`

- Yalnız belgede **literal yazan** üretim maliyeti değerleri. Hesaplanmaz, tahmin edilmez, dönüştürülmez. Birim belgede yazdığı gibi kalır (`TL/da`, `TL/kg`, `TL/ton`, `TL/dönüm`, `TL/acre`, `TL/işletme`). Dönüm ve acre dekara çevrilmedi; nedeni değerin `unit_note` alanında.
- Her değerde: kaynak adresi, yayıncı, yayın tarihi, dönem, il (ve ilçe), ürün, birim, kalem, yöntem, belgeden **birebir alıntı** (`quote`) ve alıntıdaki yazılış (`value_text`). Test, `value_text`'in alıntıda geçtiğini ve sayıya doğru çevrildiğini denetler.
- Rol her zaman `ara kaynak`, `official: false`. Basın aktarımları (`press_report: true`) ayrıca "resmî değil" etiketlidir. Birincil yayın bulunursa adres onunla değiştirilir.
- Resmî il çizelgesinin yerine geçmez. `cost_observations` tablosuna yazılmaz, `app/target_progress.py` ölçümüne girmez, "maliyet verisi olan il" kapsamına sayılmaz (test denetler).
- Belge içi toplam tutarsızlıkları (Yozgat buğday sabit masraflar, Yozgat soğan değişken masraflar, Kadirli 2021 toplamı, ZMO Hatay ara toplamı, Mersin limon dört ilçe) düzeltilmez. `known_inconsistencies` içinde açıklanır; test, uyuşmayan her toplamın açıklanmış olmasını ister, açıklanmamış uyuşmazlık testi kırar.
- Belirsiz olan atlanır, `open_questions` listesine yazılır (ör. birimsiz Adana 2026 net maliyeti, bölgesiz haberler, alt sınır ya da yaklaşık sözler). Editör kararıyla dışarıda: kuru fasulye ve şeftali (23 ürün listesinde yok), birimsiz basın sözleri.
- Maliyet değeri olmayan 21 TEPGE belgesi `documents_without_cost_values` altında listelenir (destek tutarı, fiyat ve piyasa verisi maliyet sayılmaz).
- Okuma kuralları: robots.txt kapısı (`app/robots_gate.py`), dürüst UA, bekleme; TAMSİS/TÜMSİS ve giriş isteyen kaynaklara istek yok. TZOB'un eksik gönderdiği ara sertifika, depodaki paketle tamamlandı (`app/tls.py`), doğrulama kapatılmadı. `arastirma.tarimorman.gov.tr` sunucudan erişilemediği için TEPGE PDF'leri Mustafa'nın bilgisayarından indirildi (görev dosyaları, robots.txt izinli); PDF'ler depoya konmadı.

Denetim ve rapor:

    python -m app.cost_open_sources check
    python -m app.cost_open_sources report

## Aşama 2: `config/agroengine_hesap.json` (iskelet)

"AgroEngine hesabı (resmî değil)": dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı), bileşenler gübre, mazot, ilaç, tohum, işçilik, sulama, kira.

- Her fiyat ve miktar kendi kaynağını ve belgeden birebir alıntıyı taşır; kaynaksız bileşen sayılmaz.
- Birim cebiri: fiyat `TL/<u>`, miktar `<u>/da` (ya da `<u>/ha`; hektar dekara ÷10, tek izinli dönüşüm). Uyuşmayan birim hata verir.
- Bir bileşende fiyat ya da miktar eksikse toplam **hesaplanmaz**, eksik bileşenler listelenir (`python -m app.agroengine_hesap missing --province Adana --crop pamuk`).
- Çıktı resmî ve ara kaynak değerlerinden ayrıdır, kapsama sayılmaz.
- Kullanım miktarları `config/agroengine_hesap.json` içinde (Adana: Bolat 2023, 2020-2021; Hatay: Semerci ve Çelik 2019, 2016 sezonu). Her miktarın bir `key` alanı vardır (ör. `mazot:lt`); fiyat yalnız aynı anahtarla eşleşir.
- Girdi fiyatları `config/agroengine_girdi_fiyatlari.json` içinde (şema `config/schemas/agroengine_girdi_fiyatlari.schema.json`): belge, bölge, yıl, tarih, birim, birebir alıntı. Resmî değildir; TÜİK ücret istatistiği basın aktarımı olarak etiketlidir. Bulunanlar: TZOB 26 Kasım 2021 DAP ve üre ton fiyatı; TZOB 2021 mazot litre fiyatı (yıl başı ve sonu); TZOB'un aktardığı tarımsal sulama elektriği (86 kuruş/kWh, Aralık 2021); TİGEM 2021 tahıl tohumluk fiyatları; TÜİK 2020 ve 2021 mevsimlik tarım işçisi günlük ücreti (Adana, Mersin; Hatay yalnız en düşük kadın ücreti); pamuk maliyet tablolarındaki tarla kirası kalemleri.
- Eşleşme kuralları: anahtar aynı, birim uyumlu (tek izinli dönüşümler ton→kg, kuruş→TL, hektar→dekar), fiyat yılı miktarın dönemi içinde, bölge aynı ya da ülke geneli (not düşülür). Aksi hâlde bileşen eksik sayılır ve neden `issues` içinde yazılır; yılları karıştırarak toplam verilmez. Bir bileşende birden çok fiyat eşleşirse seçilmez.
- Sonuç: Adana ve Hatay pamuk için çalışılmış örnek **yok**. Nedenler: tarım ilacı ve pamuk tohumu için kaynaklı fiyat bulunamadı; Adana gübre miktarı saf besin (N, P) kg'ı iken kaynaklı fiyat ticari DAP ve üre ton fiyatı; işçilik miktarı saat, fiyat gün (saat uzunluğu yazılı değil); sulama miktarı sulama sayısı, fiyat kWh; Hatay miktarları 2016, mazot ve elektrik fiyatları 2021 (dönem uyuşmuyor, açıkça işaretlenir). EPDK sitesi robots.txt yerine HTML döndürdüğü için (kural: tümü yasak) tarife tablosu doğrudan okunmadı, TZOB'un aktardığı değer alındı. TÜİK bülten sayfası betikle çiziliyor, metin alınamadı; ücretler basın aktarımı.

## Bilinen sorun (ayrı PR)

`app/cost_discovery.py` bu PR'da değiştirilmedi. Actions çıktısını doğrularken iki ayrıştırma hatası görüldü: "6 bin 140 lira" 140 TL/ton okunuyor (TZOB mısır 2023; doğrusu 6.140 TL/ton) ve kâr payı olan 4,28 TL toplam maliyet olarak alınıyor. Bu PR'daki değerler elle doğrulanıp düzeltilmiş hâliyle yazıldı.
