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

**Hız ve süre:** Docling tek kez yüklenir; metinli resmi PDF'lerde OCR kapalıdır. Keşif adımı 40 dakikalık süre bütçesiyle çalışır (`COST_TIME_BUDGET_S`); bütçe dolarsa kalan belgeler raporda "süre bütçesi" olarak görünür ve sonraki çalışmada (3 gün sonra) işlenir. TEPGE piyasa raporları yalnızca destek tutarı ve girdi paritesi içerdiği için maliyet keşfinden çıkarıldı (ilk denemede 70 dakikayı aştı); bu raporlar `pdf_sources` ile izlenmeye devam eder.
