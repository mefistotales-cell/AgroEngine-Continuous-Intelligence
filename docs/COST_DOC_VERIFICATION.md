# Maliyet değerlerinin belgeyle elle karşılaştırılması (2026-12-09)

Kaynak çıktı: PDF tables / cost discovery çalışması 48254668554 (9 Aralık 2026, `cost-discovery.json` yapıtı). Her satır belgedeki sayfayla karşılaştırıldı. "Eşleşme" sayı ve birim birlikte doğruysa "evet"tir.

## USK Ocak 2026 çiğ süt maliyeti (https://ulusalsutkonseyi.org.tr/wp-content/uploads/OCAK-2026-MALIYET.pdf, tek sayfa)

Belgede dört bölge tablosu (Marmara, Ege, İç Anadolu, Akdeniz) ve altta "BÖLGELER / MALİYET(TL/LT)" özeti vardır. Girdi fiyatları 27 Ocak 2026 tarihlidir.

| # | Çıktıdaki değer | Çıktıdaki birim | Belgedeki değer ve sütun | Belge / sayfa | Eşleşme |
|---|---|---|---|---|---|
| 1 | KARMA YEM 16,34 | TL/kg | 16,34, "BİRİM FİYAT (TL/kg)" | USK Ocak 2026, s. 1 | evet |
| 2 | MISIR SİLAJI 4,48 | TL/kg | 4,48, "BİRİM FİYAT (TL/kg)" | USK Ocak 2026, s. 1 | evet |
| 3 | YONCA 14,12 | TL/kg | 14,12, "BİRİM FİYAT (TL/kg)" | USK Ocak 2026, s. 1 | evet |
| 4 | SAMAN 6,38 | TL/kg | 6,38, "BİRİM FİYAT (TL/kg)" | USK Ocak 2026, s. 1 | evet |
| 5 | 1- YEM (KABA-KESİF) GİDERİ +%3 FİRE 298,25 | TL/kg | 298,25, GİDERLER tablosu "TL" sütunu (günlük, TL/gün) | USK Ocak 2026, s. 1 | **hayır (birim)**: sayı doğru, birim TL/kg değil |
| 6 | 2- DİĞER GİDERLER 172,55 | TL/kg | 172,55, "TL" sütunu | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 7 | TOPLAM 470,79 | TL/kg | 470,79, gider toplamı "TL" sütunu | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 8 | BUZAĞI GELİRİ 70 | TL/kg | 70, GELİRLER "TL" sütunu | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 9 | GÜBRE GELİRİ 0 | TL/kg | 0,00 | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 10 | GELİR TOPLAM 70 | TL/kg | 70,00 | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 11 | FARK 400,79 | TL/kg | 400,79 | USK Ocak 2026, s. 1 | **hayır (birim)** |
| 12 | MALİYET 20,04 | TL/kg | 20,04, litre başına maliyet (TL/LT) | USK Ocak 2026, s. 1 | **hayır (birim)**: TL/LT olmalı |
| 13 | Marmara 20,04 | TL/LT | MARMARA 20,04 | USK Ocak 2026, s. 1, bölge özeti | evet |
| 14 | Ege 20,04 | TL/LT | EGE 20,04 | USK Ocak 2026, s. 1, bölge özeti | evet |
| 15 | İç Anadolu 20,04 | TL/LT | İÇ ANADOLU 20,04 | USK Ocak 2026, s. 1, bölge özeti | evet |
| 16 | Akdeniz 20,04 | TL/LT | AKDENİZ 20,04 | USK Ocak 2026, s. 1, bölge özeti | evet |
| 17 | Türkiye Ortalaması 20,04 | TL/LT | TÜRKİYE ORTALAMASI 20,04 | USK Ocak 2026, s. 1, bölge özeti | evet |

USK Ocak 2026: 17 değerin 17'sinde sayı belgede aynen var. 9 değerde (5–12) birim yanlış: çıktı hepsine üstteki rasyon tablosunun "BİRİM FİYAT (TL/kg)" başlığını vermiş. 5 bölgesel TL/LT satırı (13–17) doğru.

## USK Şubat 2026 (https://ulusalsutkonseyi.org.tr/wp-content/uploads/SUBAT-2026-MALIYET.pdf, tek sayfa)

| # | Çıktıdaki değer | Belgedeki değer | Belge / sayfa | Eşleşme |
|---|---|---|---|---|
| 18 | Marmara, Ege, İç Anadolu, Akdeniz, Türkiye Ortalaması: 5 satır, her biri 20,45 TL/LT | 20,45 (beş satır) | USK Şubat 2026, s. 1, bölge özeti | evet (5/5) |

## TZOB (iki basın açıklaması, HTML sayfa; sayfa numarası yok)

| # | Çıktıdaki değer | Belgedeki ifade | Belge | Eşleşme |
|---|---|---|---|---|
| 19 | Buğday üretim maliyeti 10,87 TL/kg (2024) | "2024 yılı 1 kilogram buğday üretim maliyeti 10 lira 87 kuruş" | TZOB, https://www.tzob.org.tr/bugdayda-hasada-sayili-gunler-kaldi/ | evet |
| 20 | Aynı değer, ikinci kayıt 10,87 TL/kg | aynı cümle | aynı | evet (mükerrer kayıt) |
| 21 | Mısır maliyeti 140 TL/ton | "ton başına 6 bin 140 lira" | TZOB, https://www.tzob.org.tr/misirda-hasat-basladi/ | **hayır**: "6 bin 140" ifadesindeki 140 alınmış; doğrusu 6.140 TL/ton |

## İl müdürlüğü PDF'i

Karşılaştırılamadı. Tokat İl Müdürlüğü 2019 maliyet PDF'i ve Adana Tarımsal Yatırım Rehberi robots.txt ile kapalı (9 Aralık 2026 denetimi); engel aşılmadı. Bu yüzden il müdürlüğü belgesinden değer doğrulanmadı.

## Özet

- Kontrol edilen değer: 21 satır (USK Ocak 17, USK Şubat bölgesel 5 satır tek satırda, TZOB 3). En az 10 değer şartı karşılandı.
- Sayı eşleşmesi: 20/21 doğru; TZOB mısır 140 yerine 6.140.
- Birim hatası: USK Ocak 2026'daki 8 gider/gelir/maliyet satırı TL/kg olarak etiketlenmiş.
- **Düzeltildi (ayrı PR, `ai/grok/maliyet-okuyucu-devam`):** `app/cost_discovery.py` ayrıştırıcısı düzeltildi; aşağıdaki "Düzeltilen kalemler" tablosundaki her madde için `tests/test_cost_discovery.py` içinde belgedeki metinle regresyon testi var. Sunucu tarafında (Actions) yeni çalışma sonucu doğrulanınca bu belge güncellenecek.

## Düzeltilen kalemler

| Madde | Eski çıktı | Yeni çıktı | Test |
|---|---|---|---|
| 21: TZOB mısır, "ton başına 6 bin 140 lira" | 140 TL/ton, kalem `price` | **6140 TL/ton, `total_cost`** (genel "X bin Y", "X milyon Y bin Z" biçimleri) | `test_tzob_misir_6_bin_140_lira_is_6140_total_cost`, `test_x_bin_y_forms_and_kurus` |
| 5–11: USK gider/gelir tablosu (298,25; 172,55; 470,79; 70; 0,00; 70,00; 400,79) | TL/kg, kalem `feed` | **TL/gün, kalem `daily_account`** (belgede yalnız "TL"; birim tablodaki "TL/gün" rasyon sütunundan türetilir, yoksa değer alınmaz; maliyet özetine girmez) | `test_usk_expense_rows_get_their_own_units_not_header_units` |
| 12: USK "MALİYET 20,04" | TL/kg, kalem `feed` | **TL/lt, `total_cost`** (tabloda litre geçmiyorsa alınmaz) | aynı test |
| Adana Çiftçiler Birliği: "yüzde 35 kârına denk gelen 4,28 TL" | 4,28 TL/kg `total_cost` | **4,28 `net_return`** (maliyet sayılmaz); 16,50 `price` | `test_profit_share_4_28_is_not_total_cost` |
| 1–4 rasyon birim fiyatları (16,34; 4,48; 14,12; 6,38) | TL/kg `feed` | değişmedi (doğruydu) | aynı test |
