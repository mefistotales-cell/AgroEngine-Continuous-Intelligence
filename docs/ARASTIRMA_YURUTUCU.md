# Araştırma yürütücüsü (V2 §15)

`app/arastirma_yurutucu.py`, ortak orchestrator'ın araştırma kısmıdır. `master_orchestrator` yayına giden editoryal adım çizelgesidir ve değişmedi. Yürütücü bir araştırma sorusunu 13 adımda işler. Sonucu `grafa_isle` ile o çizelgeye işleyebilir.

Bu yeni bir motor değildir:
- Mevcut motorların depodaki çıktılarını (`datasets/`) ve `agroengine_hesap`'ı salt okur.
- Ortak hazineyi (DuckDB arşivi) isteğe bağlı olarak salt okunur tarar.
- Hazineye yazmaz (tek yazar kuralı).
- Yayın ve site bayrağı kapalıdır; hiçbir iş akışına bağlı değildir.

```
python -m app.arastirma_yurutucu SORU.json --out KLASOR [--hazine research.duckdb tuik.duckdb]
```

## Adımlar

| # | Adım | Ne yapar | Kural |
|---|---|---|---|
| 1 | Çerçeve | Soru, ürün (katalog anahtarı), il, motor listesi | Katalogda olmayan ürün ya da bilinmeyen motor → adım başarısız, bağımlı adımlar atlanır |
| 2 | Eşleştirme | Ürün → MEDAS/pazar alt ürünleri, Türkçe ad, don adı; il → plaka | Narenciye = portakal, mandalina, limon, greyfurt |
| 3 | Hazine | Tablo başına ürün terimi geçen ve ürün ∧ il geçen satır sayısı | Metin eşleşmesidir, ilgiyi kanıtlamaz |
| 4 | Eksikler | Konu × ürün × il eksik listesi; çalışmayan motor da eksik sayılır | — |
| 5 | Motorlar | iklim, don, toprak, su, üretim, ekonomi, pazar, bilim, teknoloji, hayvancılık, yem | Biri düşerse diğerleri sürer; adım "kismi" olur |
| 6 | Kaynaklar | Her kaynağın türü, adresi, SHA-256'sı; izlenebilir / özet yok / izlenemez | Ağdan yeniden indirmez |
| 7 | Bilim | Eşleşen kayıtlar, kanıt düzeyi, bulgu metni okunmuş mu | Künye ≠ bulgu; bağımsızlık denetlenmedi diye yazılır |
| 8 | Türkiye | `research_synthesis.turkey_screen` | "supported" yalnız verinin varlığıdır, uygunluk puanı değildir |
| 9 | Ekonomi | Brüt marj, başabaş fiyat, verim −%10 duyarlılığı | Tam maliyet + kg/da verim + TL/kg işlem fiyatı yoksa üretilmez |
| 10 | Alternatif | Sorudaki alternatifler için kayıt ve okunmuş bulgu | Okunmuş bulgu yoksa karşılaştırma yapılmaz |
| 11 | Rapor | Kaynaklı Markdown ve SVG grafik | — |
| 12 | Belirsizlik | Uyarılar, saha kanıtı ihtiyaçları, çalışmayan motorlar | — |
| 13 | Hafıza | Resmî istatistik bulgularından hafıza adayları | Hazineye yazılmaz; yapay zekâ açıklaması ve türetilmiş maliyet aday değildir |

Her çalışma `kayit.json` yazar:
- görev kimliği (`<id>-<UTC zaman>-<soru özeti>`);
- adım başına durum, süre, motorlar, kaynaklar ve hata;
- motor başına süre, kaynak ve eksik sayısı.

`grafa_isle` sonucu çizelgeye işler. Koşul tutmazsa adım "done" değil "blocked" olur. Örnek: bulgu metni okunmamış kayıtlar "evidence" adımını tamamlamaz.

## Gerçek veriyle deneme: Prototip A sorusu (11 Aralık 2026)

Soru: "Adana ve Mersin koşullarında mısır üretim maliyeti, verim korunarak bilimsel yöntemler ve yeni teknolojilerle nasıl azaltılabilir?"

Hazine: `data` dalı `ad448a7` kopyasındaki `research` ve `tuik` arşivleri. Bu makinede ölçüldü.

| Ölçüm | Değer |
|---|---|
| Adımlar | 13/13 tamam |
| Toplam süre | 2,9 sn |
| En yavaş motor | üretim (MEDAS, 533 bin satır) 1,1 sn |
| Kaynak | 14; 14'ü izlenebilir (adres + SHA-256) |
| Eksik | 20 (ekonomi 14, iklim 2, su 2, pazar 1, teknoloji 1) |
| Ekonomi | Adana ve Mersin'de hesaplanmadı: 7 maliyet kaleminin 7'si eksik; TL/kg birimi doğrulanmış işlem fiyatı yok |
| Bilim | 10 eşleşen kayıt (B2 4, B3 6). 10'unda bulgu metni okunmamış → kanıt değerlendirmesi yapılamaz |
| Alternatifler | Damla sulama: 3 kayıt, okunmuş bulgu yok → karşılaştırma yapılmadı |

**Deneme sırasında bulunan ve düzeltilen hatalar.**
- *İklim temsili.* AgERA5 il yıllık tablosu il ağırlık merkezindeki tek 0,1° hücredir.
  - Adana'nın hücresi (37,4 K, 35,6 D) Kozan–Feke tarafındadır. Tek hücre yağışı 1.120 mm; tarım alanı ağırlıklı CHIRPS normali 751 mm (+%49).
  - Mersin'in hücresi (36,7 K, 33,8 D) Toroslardadır: ortalama 10,4 °C ve yılda 113 don günü. Kıyı tarımını temsil etmez.
  - Rapor artık tek hücre değerlerini bu açıklamayla, tarım alanı ağırlıklı yağış normalinin yanında veriyor. Yağış farkı %30'u aşarsa uyarı yazılıyor.
  - Tarım alanı ağırlıklı sıcaklık ve don serisinin yokluğu her il için eksik olarak raporlanıyor. Bu, §9 iklim işinin girdisidir.
- *Bilim eşleşmesi.* İlk sürüm arama sorgusu metnine de bakıyordu ve 28 kayıt sayıyordu. Sorgu metninde "maize" geçen ilgisiz makaleler de sayılıyordu. Artık yalnız yayın başlığına bakılıyor: 10 kayıt.
- *Çizelgeye işleme.* İlk sürüm okunmamış künyelerle "evidence" adımını "done" yapıyordu. Artık "blocked".
