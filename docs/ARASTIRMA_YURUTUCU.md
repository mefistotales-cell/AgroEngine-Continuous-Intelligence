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

## Bilgi hazinesi entegrasyonu ve pilot (13 Aralık 2026)

Üç prototip soru, PR #365'in SPB ve AQUASTAT hazineleriyle (`--hazine spb.duckdb aquastat.duckdb`) çalıştırıldı. Pilot dört kusur gösterdi; dördü de düzeltildi:

| Kusur | Etki | Düzeltme |
|---|---|---|
| Su motoru rehberde `mısır` arıyordu; rehber anahtarı `mısır (dane)` / `mısır (silajlık)` | Adana (628 mm) ve Mersin (850 mm) için yanlış "ETc yok" eksiği | `REHBER_AD`: çeşitler ayrı raporlanır, ilki birincil |
| Hayvansal ürünlerde Türkçe arama terimi yoktu (`dairy`) | Süt SPB'nin kayıtları hazinede bulunmadı (0) | `HAZINE_TERIM` (süt, sığır, koyun, keçi, tavuk…) |
| Hazine taraması satırı yapı olarak metne çeviriyordu (sütun adları dahil) ve alt dizgi arıyordu | 'süt' her SPB kaydındaki 'sütun' notunu eşleştirdi (20.132/20.132) | Yalnız değerler; tam sözcük (`\pL` sınırı) |
| Motorlar SPB ve AQUASTAT'ı okumuyordu | Hazine yalnız sayılıyordu | Aşağıdaki salt okunur bağlar |

Salt okunur bağlar (hazineye yazılmaz, mimari ve 13 adım değişmedi):
- **Üretim:** SPB "Üretim verim" ve ağaç varlığı il kayıtları. Her kayıt belge, tablo ve PDF sayfasıyla gelir; aynı anahtar için yalnız en son yıl verilir.
- **Ekonomi:** SPB bitkisel maliyet, ürün ve girdi fiyatı, destek (Türkiye ve il). AgroEngine maliyet hesabına konmaz.
- **Hayvancılık:** SPB hayvan performansı, hayvancılık maliyeti, varlık, fiyat ve destek kayıtları.
- **Su:** FAO AQUASTAT Türkiye seçili göstergeleri. En son resmî (A) kayıt ve en son kayıt ayrı verilir. Resmî olmayan son değer resmîden %25'ten fazla saparsa "seri kırılması" uyarısı yazılır. Örnek: sulamaya hazır alan 2022 resmî 3.564 bin ha, 2023 tahmin 1.958 bin ha.
- **Çok yıllık ürünlerde verim:** Narenciyede verim ağaç başına. SPB il alanı ve ağaç sayısını veriyor, ama alan meyve vermeyen ağaçları da kapsıyor. Bu yüzden kg/da'ya çevirme yapılmaz; eksik "kaynak yok" yerine "editör kararı bekliyor" olarak yazılır.

Pilot sonrası eksik sayıları: mısır 20 → 18, süt 12, narenciye 21. Narenciyede 50 il düzeyi SPB kaydı ve 13 Türkiye maliyet/fiyat kaydı rapora girdi.

### Pilot 2: SPB ürünlerine genişletme (13 Aralık 2026)

Yeni motor ya da modül eklenmedi; dört yeni soru (`config/arastirma_sorulari.json`, d–g) mevcut motorlarla çalışır.
- **İncir, Antep fıstığı, su ürünleri** maliyet kataloğunda yok: `HAZINE_URUN` ile yalnız bilgi hazinesinden araştırılır. Ekonomi motoru maliyet hesabı yapmaz, bunu eksik olarak yazar. Katalog (`agrovoc_concepts.json`, AGROVOC'tan üretilir) değişmedi.
- **TÜİK madde fiyatları** madde koduyla bağlandı: incir (Figs), Antep fıstığı (Pistachios), yumurta (kanatlı, TL/adet), alabalık, levrek, çipura.
- **Yem motoru** yalnız geviş getirenlere uygulanır. Senaryolar mısır silajı, yonca, süt yemi ve saman; kanatlıya uygulanması pilotta bulunan bir alaka hatasıydı.
- **Su ürünleri** (`aquaculture`) yetiştiriciliktir; avcılık kayıtları ayrılır (308 → 106 SPB kaydı).
- **Hafıza adımı** yalnız SPB kaydı olan il/ürünü de işler. Bu, #365 + #366 birlikte testinde bulunan gizli bir KeyError'dı.

Yedi sorunun hepsinde 13 adım tamamlandı. "Kullanılan veri / eksik veri" tablosu:

| Soru | Veri veren motor | SPB kaydı | AQUASTAT | Ekonomi | Eksik | Hafıza adayı |
|---|---|---|---|---|---|---|
| a Çukurova mısır | 9/9 | 0 | evet | 0/2 hesaplandı | 18 | 2 |
| b Süt | 6/6 | 91 | — | ulusal fiyat | 12 | 0 |
| c Çukurova narenciye | 8/9 | 63 | evet | 0/2 | 21 | 52 |
| d Ege incir | 8/9 | 9 | evet | 0/2 | 15 | 4 |
| e Antep fıstığı | 8/9 | 22 | evet | 0/2 | 15 | 6 |
| f Kanatlı | 5/6 | 46 | — | ulusal fiyat | 6 | 0 |
| g Su ürünleri | 4/4 | 106 | — | ulusal fiyat | 5 | 0 |

Eksik türleri, yedi soruda toplam ve bilgi hazinesini büyütme önceliği sırasıyla:

| Eksik türü | Adet | Ne gerekiyor |
|---|---|---|
| Uzman motoru olmayan konu | 18 | Soruda adı geçen konu (depolama, aflatoksin, sözleşmeli üretim…) için veri |
| Maliyet kalemi miktarı | 14 | İl × ürün gübre, mazot, ilaç, tohum ve işçilik kullanım miktarı |
| Maliyet kalemi fiyatı | 8 | Kaynaklı il girdi fiyatı |
| DSİ ürün/birlik sulama ücreti | 8 | Sulama birliği tarifeleri |
| Teknoloji pilotu | 7 | Eşleşen saha/proje tasarımı |
| Yem besin değeri | 7 | Enerji ve protein kaydı |
| Don–ekim takvimi | 6 | Çok yıllık ürünlerde çiçeklenme takvimi |
| MEDAS il kaydı | 4 | İncir ve Antep fıstığı il üretimi (MEDAS il dosyasında yok; SPB'de var) |
| Maliyet kataloğu | 4 | İncir ve Antep fıstığı maliyet kalemleri |
| Maliyet miktar/fiyat yılı uyuşmuyor | 3 | Aynı yıla ait miktar ve fiyat |

Hiçbir soruda brüt marj üretilmedi. Engel her soruda aynıydı: tam maliyet kalemleri ve kg/da verim yoktu. Fiyat olarak TÜİK'in Türkiye geneli üretici fiyatı kullanılır; borsa ve hal fiyatı bu depoda tutulmaz (22 Aralık 2026, Çukurova Defteri deposuna taşındı).
