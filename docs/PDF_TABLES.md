# PDF tablo çıkarımı (Docling)

Resmi PDF raporlarındaki tablolar Docling ile, yapay zekâ modeli çağrılmadan çıkarılır (`app/pdf_tables.py`). İş akışı `pdf-tables.yml` 3 günde bir ve elle çalışır; Docling ağır olduğu için 4 saatlik döngüye girmez (`requirements-pdf.txt`, CPU torch).

- Kaynaklar: `config/pdf_sources.json` (şema: `config/schemas/pdf_sources.schema.json`). Her kayıt PDF adresi, gösterge, ürün, bölge, birim, aranan satır sözcükleri ve birim sözcüklerini tanımlar.
- Arama: Dönemler üst satırda ve gösterge satırda (ör. "Verim/Yield (kg/da)" × "2023/24") ya da ters yerleşim. Birim tabloda açıkça yazmıyorsa değer alınmaz. Yıldızlı dönem (ör. "2024/25*") `tahmini` işaretlenir. Sayı dönüştürülmez; ham hücre metni kayda yazılır.
- Sonuç (`pdf-tables.json`):
  - **doğrulandı**: `config/indicator_observations.json`'daki elle girilmiş gözlemle aynı kaynak, dönem ve değer.
  - **uyuşmuyor**: Elle girilmiş gözlem var ama değer farklı.
  - **aday**: Elle girilmiş gözlem yok. Editör PDF'te doğrulayıp PR ile eklemeden karşılaştırmaya girmez.
  - **pdf'te bulunamadı**: Elle girilmiş gözlem PDF tablolarında bulunamadı.
- Denetim issue'su ("PDF tablo denetimi", etiket `pdf-tablo-denetimi`): uyuşmayan, aday, bulunamayan değer ya da okunamayan rapor varsa açılır/güncellenir; hepsi doğrulanınca kapanır. Yalnızca `main` çalışmalarında yazılır.

## Hazineye kayıt ve gösterge eksiklerine işleme
- `persist` işi (yalnızca `main`): çıkan değerler `data` dalındaki `indicator_verifications` tablosuna yazılır; (kaynak, gösterge, ürün, bölge, dönem, değer) başına tek satır, durum ve son denetim zamanıyla. Gözlemler (`indicator_observations`) değişmez.
- Kaynak okuma (`pdf_tables annotate`): gösterge eksiklerindeki ulusal Türkiye değerlerine `pdf_check` eklenir. PDF'te aynı kaynak ve dönemde aynı değer varsa `doğrulandı`; farklı değer varsa `uyuşmuyor` olur ve eksik `weak_evidence` sayılır (öneri üretilmez).
- Gösterge arşivinde aynı kaynak ve dönem için birden çok değer varsa (kaynağın geriye dönük düzeltmesi) `value_revisions` eklenir; değerler değiştirilmez, editör kontrol eder.
