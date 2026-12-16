# Üretim maliyeti keşfi

`app/cost_discovery.py`, 3 günde bir (`pdf-tables.yml`, Docling ile aynı iş), yapay zekâ kullanmadan:

1. **Keşif:** `config/cost_sources.json`'daki kurum arşiv sayfalarını okur (yalnızca izinli alan adları; robots.txt'e uyar), desene uyan PDF / CSV / XLSX / HTML bağlantılarını bulur.
2. **Doğrulama:** Dosya indirilir; PDF imzası ve boyut denetlenir; erişilemeyen kaynak ve belge raporda hata olarak görünür.
3. **Çıkarım:**
   - **USDA ERS** (CSV, uzun biçim): yalnızca ABD toplamı ve boyut ayrımı olmayan satırlar; birim ERS'in kendi `Units` sütunu.
   - **Genel tablo** (Docling): dönemler üst satırda, kalemler satırlarda. Birim yalnızca satırın kendi etiketinden, ilk sütun başlığından ya da tablo başlığından alınır; yoksa değer alınmaz. Başka satırın birimi taşınmaz.
   - **Kalemler:** gübre, mazot/akaryakıt, tohum, sulama, işçilik, enerji, yem, verim, satış fiyatı, kârlılık (net getiri), işletme ve toplam maliyet. **Destek tutarları** (`support`) ve **girdi pariteleri** (`parity`) ayrı türdür, maliyet sayılmaz.
   - **Ürün** belge adı/bağlantı metninden (AGROVOC adlarıyla) ya da ERS'in `Commodity` sütunundan; bulunamazsa `belirlenmedi`.
4. **Hazine:** `cost_observations` tablosu (`data` dalı). Her (kaynak, ürün, etiket, dönem, birim) için tek satır; durum `aday`; ilk ve son görülme.
5. **Editör:** "Maliyet verisi adayları" issue'su (etiket `maliyet-adaylari`). Onaylanan değer `config/knowledge_entries.json`'a `production_cost` kaydı olarak (kaynak, birim, para birimi, dönem) PR ile eklenir.
6. **Ekonomik ve bilimsel motorun ortak kullanımı:** Kaynak okumada `cost_discovery attach`, öneri kartlarına `economics_evidence` ekler: editör onaylı maliyetler, aday maliyetler (Türkiye önce), aynı ürünlerdeki bilimsel yayın künyeleri. Senaryo hesabında yalnızca onaylı, kaynaklı maliyet kullanılır.

**İlk kaynaklar:** TEPGE Durum-Tahmin raporları (ör. Pamuk: dünyada ekim ve üretim maliyetleri, birim pamuk maliyeti tabloları), USDA ERS Commodity Costs and Returns (buğday, mısır, pamuk, soya, pirinç, süt) ve maliyet tahminleri, AB agridata (FADN analizleri; panolar etkileşimli, yalnızca bağlantılı PDF'ler okunur), TZOB, Ulusal Süt Konseyi, TAGEM, TÜİK. Kurum sitesi yapısı nedeniyle okunamayan kaynak raporda görünür; değer uydurulmaz.

**Sonraki adım:** FAOSTAT üretici fiyatları (PP) ile dünya satış fiyatları, mevcut `faostat` motoruna eklenebilir.

**Keşif ve çıkarım ayrı çağrılır** (`--asama kesif` / `--asama belge`, 16 Aralık 2026). Keşif en çok `--butce-sn` sürer, gördüğü kaynağı `kesif-kuyruk.json` içine yazar ve sonraki keşifte onu yeniden taramaz. Belge aşaması bu kuyruktan en çok `--belge-ust` yeni belge okur; tamamlanan belge ilerlemesi arşivdeki `cost_doc_progress` ile durur. Aşama verilmezse eski tek koşu (iş akışı) değişmez. Sunucu stres görevi keşif ve belgeyi ayrı çalıştırır; belge Docling kilidini, keşif yalnız okuma kilidini ister.

**Hız ve süre:** Docling tek kez yüklenir; metinli resmi PDF'lerde OCR kapalıdır. Keşif adımı 50 dakikalık süre bütçesiyle çalışır (`COST_TIME_BUDGET_S`); bütçe dolarsa kalan belgeler raporda "süre bütçesi" olarak görünür ve sonraki çalışmada işlenir. TEPGE piyasa raporları yalnızca destek tutarı ve girdi paritesi içerdiği için maliyet keşfinden çıkarıldı (ilk denemede 70 dakikayı aştı); bu raporlar `pdf_sources` ile izlenmeye devam eder.

## Kaynak havuzu genişletmesi

| Kaynak | Nasıl okunur | Not |
|---|---|---|
| TEPGE ürün raporları (`Menu/37`) | 18 rapor; her çalışmada sıradaki 3 (`rotate`) | Arpa, patates, kayısı, kuru baklagil, soya, çay, turunçgiller… |
| 81 İl Tarım ve Orman Müdürlüğü | `{il}.tarimorman.gov.tr`; her çalışmada sıradaki 6 il (yaklaşık 40 günde 81 il) | Maliyet çalışmaları ve faaliyet raporları; erişilemeyen il raporda görünür |
| Tokat İl Müdürlüğü 2019 maliyetleri | Bilinen belge | Tarihsel örnek; güncel maliyet yerine kullanılmaz |
| TAMSİS / TÜMSİS | **İstek gönderilmez** | Sistem kullanıcı girişi istiyor (`tbs.tarim.gov.tr`). Raporda "giriş gerektiriyor" olarak atlanır; erişim hatası sayılmaz. Kamuya açık çıktıları il müdürlüğü ve TEPGE raporlarından izlenir. |
| DergiPark | Mevcut bilimsel motorun OpenAlex erişimiyle makale bulunur; makale sayfasındaki PDF Docling ile okunur | Gerçek veri testi: tarekoder 1640889 (Yozgat, 2023; buğday toplam maliyet 1.814,58 TL/da, birim maliyet 5,39 TL/kg) |
| istatistik.tarimorman.gov.tr | Arşiv sayfası | Maliyet/girdi/fiyat bağlantıları |
| TZYMB | Arşiv sayfası | Meslek birliği raporları |
| Kalkınma Kütüphanesi | Ön fizibilite PDF'leri (sırayla 2) | Yatırım varsayımıdır, işletme maliyeti değildir; yöntem alanında yazar |
| TZOB | HTML basın açıklaması adaptörü + bilinen iki açıklama | Hesaplama yöntemi açıklanmadığı için yöntem "açıklanmıyor" |

**Metin adaptörü (HTML):** Yalnızca "maliyet" geçen cümlelerdeki TL tutarları alınır ("13 lira 25 kuruş" → 13.25). Birim (kg, dekar, litre, ton) aynı cümlede yazmıyorsa değer alınmaz. Menü, alt bilgi ve betikler okunmaz. Yıl cümleden ya da sayfanın yayın tarihinden; ürün başlık ve cümleden.

**Ürün sütunlu tablolar (makaleler):** Ürünler sütunda, yıl tablo başlığında, birim satırda olan tablolar okunur. Ürün sözlüğünde olmayan sütun alınmaz; eşleme uydurulmaz. Sözlük maliyet kaynaklarındaki ürünlerle genişletildi (nohut, mercimek, kuru fasulye, kuru soğan, yaş çay, fındık, kayısı, şeker pancarı, yulaf); "çay" tek başına dere de demek olduğu için yalnızca "yaş çay", "çay ürün" gibi çok sözcüklü adlarla eşlenir. Etiketi birden çok girdiyi birlikte sayan satır ("Toprak hazırlığı (tohum, işçilik, akaryakıt)") tek bir girdiye yazılmaz, `composite_cost` olur.

**Her değerde saklanan:** kaynak bağlantısı, kurum, bölge (il kaynaklarında "il"), ürün, kalem, etiket, dönem ve veri yılı, değer, birim, hesaplama yöntemi, kaynaktaki yer, durum (`aday`). Eski `cost_observations` tablosuna `method`, `vintage`, `data_year` sütunları kayıpsız eklenir.

**Güncel ve tarihsel ayrımı:** Dönem türü her okumada yeniden hesaplanır (içinde bulunulan yıl ve bir önceki yıl `güncel`, daha eskisi `tarihsel`, yılı belli olmayan `belirsiz`). Öneri kartlarında `cost_candidates` yalnızca güncel adayları, `historical_candidates` tarihselleri taşır. Tarihsel değer güncel maliyet yerine kullanılmaz.

**Alt sayfa keşfi (`depth: 2`):** İl müdürlükleri, TZYMB, Kalkınma Kütüphanesi, istatistik ve USK için ana sayfadaki rapor/yayın/faaliyet/maliyet adlı en çok 6 alt sayfaya da bakılır. İzinli alandaki `http://` bağlantıları `https://` olarak okunur. Değer çıkmayan PDF için tablo başlıkları loga yazılır (tanı; değer üretmez).

**İlk gerçek veri sonucu (7 Aralık):** erişim 34/42 (%81), değerli belge 11/18 (%61). TZOB sertifika zinciri eksik olduğu için okunamadı (doğrulama kapatılmaz); TAGEM ve istatistik.tarimorman robots.txt ile kapalı (uyulur); TÜİK zaman aşımı; Tokat 2019 belgesi 404. Yozgat makalesi okundu ama değer çıkmadı: birim ayrı hücrede ve başlık ikinci satırdaydı (düzeltildi).

**İkinci gerçek veri sonucu:** erişim 39/46 (%85). Alt sayfa keşfi il faaliyet raporlarını buldu (Kars, Kastamonu, Kilis); bu raporlarda maliyet tablosu yok (bina, araç, envanter), değer çıkmaması doğru. Tanı kaydı Yozgat makalesinde ürünlerin satırda, kalem ve birimin sütun başlığında olduğunu gösterdi; bu "devrik tablo" biçimi eklendi. Tablo başlığında yıl olmadığı için dönem "belirtilmedi" yazılır, uydurulmaz.

**Etiket–değer tabloları (Ulusal Süt Konseyi):** Dönem ve ürün sütunu olmayan tablolarda birim satır etiketinde ("Maliyet (TL/lt)") ya da sütun başlığında ("Birim fiyat (TL/kg)") yazmalıdır; "TL", "TL/gün" gibi neye göre olduğu belirsiz birimler alınmaz. Bölge tablonun kendi başlığından okunur, okunamazsa "belirtilmedi". Dönem adresteki ay-yıldan ("OCAK-2026" → 2026-01). Rasyon tablosundaki "Mısır silajı" mısır fiyatı sayılmaz. Büyük harfli Türkçe etiketlerdeki "İ" hatası düzeltildi: "MALİYET", "GÜBRE GİDERİ" gibi etiketler önceden hiçbir kalemle eşleşmiyordu.

**Kontrollü yeniden deneme:** Geçici ağ hatası (bağlantı kopması, zaman aşımı, el sıkışma zaman aşımı, 429/5xx) 20 saniye sonra bir kez yeniden denenir. Kalıcı hatalar (sertifika, 404, robots.txt, izinli olmayan adres) yeniden denenmez. 8 Aralık çalışmasında TEPGE, Kilis, Kastamonu ve Tokat belgeleri geçici hatayla kaybolmuştu.

**Erişim ve çıkarım ayrı ölçülür:** Raporda her kaynak için `access` (denenen/başarılı istek: kaynak sayfası + belgeler) ve `extraction` (okunan belge / değer bulunan belge / değer sayısı); toplamda `access_rate` ve `extraction_rate`. Bir sayfanın açılması, içinden değer çıktığı anlamına gelmez; ikisi ayrı raporlanır.

**Ortak hazine:** Bilimsel motor (makale künyeleri, `knowledge_entries`) ve ekonomik motor (aday ve onaylı maliyetler) aynı `research.duckdb` üzerinden `economics_evidence`'ta birleşir. Ücretli servis yoktur; canlı siteye yazılmaz; pilot iş akışları değişmez.

**İlk main sonucu hazinede (8 Aralık, run 47985788524):** 23 belge okundu, 15'inde değer bulundu; 2.539 aday değer çıktı. `data` dalına "PDF tables and cost discovery 47985788524" commit'iyle yazıldı (6816f3c): `cost_observations` 2.528 satır (aynı anahtarlı tekrarlar birleşir), PDF doğrulamaları 5 satır. Değerlerin çoğu USDA ERS tarihsel serisi (2.243); Türkiye kaynaklarından TEPGE 26, USK 17, DergiPark 79, TEPGE ürün raporları 12. Keşif tek başına 52 dakika sürdü.

**İşler ayrıldı (`pdf-tables.yml`):** PDF tabloları (`extract`) ve maliyet keşfi (`cost-discovery`) ayrı işlerdir, her biri en çok 45 dakika; maliyet keşfinin süre bütçesi 35 dakikadır ve her 5 belgede ara kayıt yazılır. Elle çalıştırmada `job` girdisi `all`, `pdf` ya da `cost` seçer. `persist` işi biri başarısız ya da zaman aşımına uğrasa da elde edilen dosyayı hazineye yazar; dosya yoksa atlar. Eşzamanlılık grubu dal başınadır, PR çalışmaları main'i bekletmez.

**Çukurova önceliği:** Adana, Mersin ve Hatay il müdürlükleri her çalışmada okunur (`priority`); diğer iller sırayla. DergiPark sorgularına "Adana", "Çukurova" ve "Tarsus" eklendi.

**TEPGE Tarım Ürünleri Piyasaları raporları (Menu/27):** mısır, pamuk, soya, ayçiçeği, süt ve arpa raporları okunur ve her rapor için ürün bazında maliyet tablosu olup olmadığı kaydedilir (`table_presence`). "Maliyet tablosu yok" geçerli sonuçtur, hata sayılmaz, değer uydurulmaz; editör issue'sunda ayrı tabloda görünür.

**Birlik ve oda açıklamaları:** HTML adaptörü yalnız "maliyet" geçen cümledeki TL tutarını, cümlede birimi (dekar, kg, litre, ton) ve yılı varsa alır; birimsiz tutar alınmaz. Kalem, tutarın geçtiği cümle parçasından okunur ("dekar" içindeki "kar" artık kâr sayılmaz). Yöntem kaynaktan yazılır: "birlik/oda hesabı, resmî değil", durum aday. Adana Çiftçiler Birliği'nin 2026 buğday maliyet açıklaması, birliğin resmî sitesi doğrulanamadığı için Bloomberg HT haber aktarımından okunur (yöntem notunda yazılı). Adana ve Mersin ziraat odalarının resmî web adresleri doğrulanamadı; adres tahmin edilmez, editör adres verince aynı adaptörle eklenir.

**Fiyat ve endeks maliyet değildir:** FAOSTAT üretici (çiftçi satış) fiyatı `app/comparison/faostat.py` içinde ayrı `producer_prices` anahtarında, "fiyat" etiketiyle ve "FAO. <yıl>. FAOSTAT: Agricultural producer prices. Accessed on <tarih>. URL Licence: CC-BY-4.0" atfıyla tutulur. TÜİK Tarım-GFE yalnız endeks serisi olarak (`input_price_index`, birim "endeks") alınır; TL tutarı alınmaz, maliyet güncelleme çarpanıdır. Fiyat, verim, destek, parite, endeks ve net getiri maliyet ürün sayısına girmez.

**Editör akışı:** "Maliyet verisi adayları" issue'sunda Türkiye adayları (önce güncel) için kaynak bağlantısı, belgedeki satır, yöntem ve `config/knowledge_entries.json` biçiminde hazır `production_cost` JSON satırı bulunur. Satır yalnız para birimi birimden çıkarılabiliyor ve kayıt doğrulamasından geçiyorsa üretilir. Onaylamadan eklenmez.

