# Hedef ilerlemesi — 2026-12-08

Hedefe yalnızca 'doğrulandı' ve 'editör onaylı' benzersiz kayıtlar sayılır; aday ve künye ayrı raporlanır.

Durumlara göre kayıtlar: aday 8577, künye 83, doğrulandı 38, editör onaylı 23

## Doğrulama fabrikası

**A türü (sayısal resmî veri) — üç sayı ayrı:**
- A2 doğrulandı (bağımsız iki köken; Türkiye için pratikte USDA PSD): 36 — toleranslar %: varsayılan 1, usda.gov 5
- A1 kaynakla eşleşti ve tutarlı — hedef kapsam (81 il × 23 ürün (editör onaylı) × 2015–2025): hücre %25.5, 81 ilin %0.0'i, 23 ürünün %17.4'i tam kapsandı; kayıt sayısı (bilgi, hedef değil): 12747
- Aktarım tutarlılığı (aynı kökenli yayıncılar, ör. FAO–TÜİK; bağımsız köken yoksa; hiçbir hedefe sayılmaz): 310
- A1 editör incelemesinde (testten kalan / sıçrama işaretli; sayılmaz): sıçrama işaretli 489, tutarlılık testinden kaldı 1726
**B türü (yorumlu taslaklar; otomatik onay yok):** son 7 günde editör onaylı taslak 7 (haftalık kalite hedefi 10–20 sağlam taslak)

Doğrulandı (çapraz, eski ölçü; A2 ile aynı): 36
Editör onaylı: 23
Çukurova il istatistikleri (TÜİK MEDAS: alan, üretim, verim, ağaç): Adana 9222, Hatay 9276, Mersin 8850
TÜİK SDMX serileri (fiyat/ücret/endeks/süt; doğrulanmış sayıya katılmaz): auto 169335, dairy 86, input_price_index 5427, labor_wage 844, producer_price 2746
Çapraz doğrulamada çelişkili değer (bağımsız köken toleransın dışındaysa da; editör incelemesi): 186
Karşılaştırılamaz (tanım farkı; hasat alanı yok, ekilen alanla kıyaslanmadı; doğrulanmış sayılmaz): 125
Güncel maliyet verisi olan ürün: aday 9, editör onaylı 0; yalnız tarihsel verisi olan ürün: 0 (fiyat, verim, destek ve endeks maliyet sayılmaz)

| Hedef | Değer | Hedef (tarih) | Beklenen | Durum |
|---|---|---|---|---|
| A2 doğrulandı: bağımsız iki kökende tutan sayısal kayıt (Türkiye için pratikte USDA PSD; tolerans raporda) | 36 | 300 (2027-01-07) | 10 | yolunda |
| A1 kapsam: 81 il × 23 ürün (editör onaylı) × 2015–2025 hücrelerinin 'eşleşti ve tutarlı' yüzdesi (üretimi olan hücreler) | 25.5 | 100 (2027-01-07) | — | geride |
| A1 kapsam: 81 ilin tam kapsanan yüzdesi | 0.0 | 100 (2027-01-07) | — | geride |
| A1 kapsam: 23 ürünün tam kapsanan yüzdesi | 17.4 | 100 (2027-01-07) | — | geride |
| B: son 7 günde editörün onayladığı sağlam taslak (kalite hedefi 10–20/hafta; otomatik onay yok) | 7 | 10 (2027-01-07) | — | geride |
| Doğrulanmış benzersiz bilgi kaydı (eski bileşik ölçü: doğrulandı + editör onaylı; A1/A2 ayrımından önceki tanım) | 61 | 25000 (2027-03-07) | 278 | geride |
| Aktif veri kaynağı (son 7 günde okunan alan adı) | 116 | 150 (2027-01-07) | 5 | yolunda |
| Bilimsel yayın kaydı (künye) | 88 | 1000 (2027-03-07) | 11 | yolunda |
| Tarımsal teknoloji ve uygulama kaydı | 0 | 250 (2027-03-07) | 3 | geride |
| Türkiye–dünya karşılaştırması (kalıcı tablo, aşılmamış) | 81 | 100 (2027-03-07) | 1 | yolunda |
| Güncel maliyet verisi olan ürün | 9 | 25 (2027-03-07) | 0 | yolunda |
| Maliyet verisi olan il | 1 | 81 (2027-12-07) | 0 | yolunda |
| Göstergelerde kapsanan ülke/bölge | 8 | 30 (2027-03-07) | 0 | yolunda |
| Araştırma döngüsü başarı oranı (son 7 gün, sunucu) | 92.3 | 98 (2027-01-07) | — | geride |
| Kaynak gösterme (kanıt sözleşmesi uyumu) | 100.0 | 100 (2027-01-07) | — | yolunda |
| Sayısal verilerde dönem ve birim | 98.7 | 100 (2027-01-07) | — | geride |
| Mükerrer bilgi oranı | 0.54 | 2 (2027-01-07) | — | yolunda |
| Örneklem denetiminde doğruluk (editör kararı) | 100.0 | 98 (2027-01-07) | — | yolunda |
| Ekonomik fizibilite çalışması (hesaplanan, kaynaklı girdiler) | 1 | 25 (2027-06-07) | 0 | yolunda |

Ölçülmeyen hedefler:
- Uygulanabilir çözüm önerisi: Öneri kartları hazineye yazılmıyor; editör kararı (recommendation_outcome) birikince ölçülecek.
- Haftalık yedekleme başarısı: Sağlık kontrolü raporunda ölçülür (GitHub Releases); hazinede değil.
