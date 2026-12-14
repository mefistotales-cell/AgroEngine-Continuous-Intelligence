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

## Aşama 3: dönüşüm katmanı (`config/agroengine_donusumler.json`)

Motor artık kaynaklı dönüşümlerle çalışır; hepsi kaynak adresi, tarih ve belgeden birebir alıntı taşır, resmî değildir, kapsama sayılmaz, `publish_enabled` false.

- **Saf besin ↔ ticari gübre.** Üre %46 N (en.wikipedia Urea), DAP 18-46-0 (tr.wikipedia). Saf N maliyeti = ürün TL/kg ÷ N oranı. Saf P2O5 için aralık: düşük uç DAP'taki azot saf azot fiyatıyla kredilendikten sonra, yüksek uç kredisiz. Yalnız aynı yıl ve bölgedeki fiyatlar birleştirilir. Kaynağı okunabilen başka gübre (CAN, AN, AS) tanımlı değildir: ilgili siteler robots.txt ile kapalı ya da sunucumuzun kullanıcı kimliğini reddediyor, engel aşılmadı.
- **İşçilik saat → gün.** Günlük çalışma süresi 8 saat (İHA, 1 Ekim 2026, Adana-Mersin-Hatay 2026 tarifesi). 2020-2021 için ayrı kaynak yok; bu not sonuca düşülür. Saat miktarı gün ücretine bağlanır (erkek ve kadın iki aday, aralık verir); miktarın dönemi yazılı değilse (Adana 61,5 saat/da) bileşen yine eksik sayılır.
- **Sulama.** Sulama başına ya da dekar başına kWh için kaynaklı değer bulunamadı; dönüşüm tanımlı değildir, bileşen boşluk olarak raporlanır (uydurma yok).
- **Endeksleme.** Fiyat yılı miktarın dönemi dışındaysa TÜİK Tarım-GFE yıllık değişimleriyle (Aralık→Aralık, 2020=100, TÜİK SDMX; 2020→2025; gübre ve tohum kendi alt endeksiyle, diğerleri genel endeksle) çarpılır. 11 Aralık 2026'ya kadar yalnız 2020→2021 adımı vardı ve o da eski 2015=100 bülteninden alınmıştı (genel %45,61, gübre %152,42); editör kararıyla yerine aynı yılın 2020=100 değerleri (genel %64,39, gübre %197,81) geçti. Endeksleme varsayılan olarak kapalıdır. Sonuç "endekslenmiş" etiketlidir, özgün fiyat, yıl ve tarih korunur. Endeks yoksa bileşen eksik sayılır (örn. Hatay 2016 miktarları için 2021→2016 endeksi yok).
- **Aday fiyatlar.** Aynı anahtarda birden çok fiyat varsa sessiz seçim yapılmaz, aralık verilir (Adana kira: 800 TL/da 2020, 1000 TL/da 2021).
- **Toplam.** Eksik bileşen varsa tam toplam yoktur; eşleşen bileşenlerin `partial_total_range` değeri ve bileşen bazında `gaps` (neden) verilir. Aday fiyatlar farklıysa toplam tek sayı değil `total_range` olur.
- **Hata vermez.** Eksik ya da geçersiz girdi, birim uyuşmazlığı, boş yapılandırma, sıfır ya da sonsuz değer ve sıfıra bölme bileşene açık bir neden yazar; en üst düzeyde beklenmeyen hata `error` alanına düşer.
- **Genel.** Ürün ve il yapılandırmadan gelir (23 ürün: `config/agrovoc_concepts.json`); ürüne özel kod yoktur. `python -m app.agroengine_hesap gaps [--province Adana]` tüm ürünler için bileşen bazında boşluk raporu verir.

Çalışılmış örnek (Adana pamuk, 2020-2021 dönemi miktarları): gübre ve kira bileşenleri kapanır, diğer beş bileşen için neden yazılır; sonuç kısmi toplamdır.

## Editör kararı 2026-12-09: iç analiz, endeksleme varsayılan kapalı

- AgroEngine hesabı yalnız iç analizdir ve sitede hiçbir zaman görünmez. Her sonuç "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)" etiketini, formülü (`dekar başına maliyet = Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı)`) ve kullanılan kaynakların listesini (adres, yayıncı, tarih) taşır. `internal_only` true, `site_visible` ve `publish_enabled` false.
- Tarım-GFE endekslemesi varsayılan olarak KAPALIDIR (`config/agroengine_donusumler.json` içinde `indexing_enabled: false`; şema true'ya izin vermez). Yalnız açıkça `indexing=True` ya da CLI'da `--index` ile tek çalıştırma için açılır. Açıldığında endeksli değerler "tahmin (endekslenmiş)" etiketiyle kaynaklı değerlerden ayrı gösterilir. Kapalıyken yıl uyuşmazlığı olan bileşen "endeksleme kapalı (varsayılan)" nedeniyle eksik sayılır.
- Fiyat tazeleme ya da endeks güncelleme için zamanlanmış iş akışı eklenmedi ve eklenmeyecek; mevcut iş akışlarına dokunulmadı.
- Sınama: site, yayın ya da kapsam modülleri ve iş akışları `agroengine_hesap` okumaz; fiyat tazeleme/endeks güncelleme iş akışı dosyası yoktur.

- **Eksik kalem açıklaması (Mustafa, 2026-12-09 12:40):** Motor hesaplayamazsa boşluğu gizlemez. Her eksik kalem için düz Türkçe açıklama verir (`gaps[].explanation`, toplu liste `explanations`), ör. "İlaç: kaynaklı fiyat bulunamadı", "İşçilik: miktarın dönemi belgede yok", "Mazot: 2016 miktarı ile 2021 fiyatının yılı farklı; endeksleme kapalı (varsayılan)". Toplam kısmi ya da yoksa tepede bir cümle bulunur (`headline`), ör. "Tam maliyet hesaplanamadı: 7 kalemden 3'ü eksik". Kısmi toplam bu cümle olmadan verilmez; sınaması vardır.
- **Etiket:** Endeksli fiyatlar ve hesaplanan (türetilmiş) maliyetler "türetilmiş / tahmin" etiketlidir; kaynaklı özgün fiyat ve tarihi `original_prices` alanında ve adayın `orig` alanında yanındadır.

## Bilinen sorun (düzeltildi)

"6 bin 140 lira" artık 6.140 TL/ton okunuyor ve kâr payı olan 4,28 TL `net_return` sayılıyor, toplam maliyet değil (`app/cost_discovery.py`, ayrıntı `docs/COST_DOC_VERIFICATION.md`). Düzeltme sonrası sunucuda yeni çalışma görülene kadar bu belgedeki değerler elle doğrulanmış hâliyle kalır.
