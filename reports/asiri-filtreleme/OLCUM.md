# Aşırı filtreleme düzeltmesi: ölçüm

Tarih: 14 Aralık 2026. Ölçüm aracı: `scripts/ders_olcumu.py olc`. Tüm kural setleri aynı adaylara uygulandı.

Etiketleri yapay zekâ verdi (kural kararlarını görmeden); kesin değildir. Örneklemler küçüktür.

## Kümeler

| Küme | Görevler | Aday | Etiketli yayın (ilgili) | Etiketli cümle (bulgu) | Kullanım |
|---|---|---|---|---|---|
| Geliştirme | sınav 100, 41–60 | 1474 | 100 (44) | 60 (12) | Hata kök nedenleri yalnız bu kümede incelendi |
| Doğrulama | sınav 50, 21–30 | 709 | 79 (45) | 50 (12) | Geliştirme sırasında incelenmedi; bağımsız sınav |

## Kök nedenler (geliştirme kümesi)

**Yayın:** 12 yanlış negatif.
- 9'u "çözüm terimi yok": konu ve tarım terimi var, ama görevin dar çözüm listesindeki bir terim yok. Çoğu derleme ya da Portekizce yayın.
- 3'ü tarım bağlamı yok ("belirsiz").

**Cümle:** 12 gerçek bulgunun 11'i kaçırılıyordu.

| Neden | Sayı | Örnek |
|---|---|---|
| Nicel değişim karşılaştırma sayılmıyor | 6 | "CA increasing yields by around 50%", "enhanced shoot fresh weight by 11%" |
| Cümlede görev terimi yok (yayın ilgili) | 5 | — |
| Geçmiş zamanlı sonuç arka plan sayılıyor | 1 | "accounted for 28% of the RFI variance" |
| İkincil etkisizlik bulguyu siliyor | 1 | "reduced N input by up to 49.6% … with no significant impact on yield" |

## Düzeltmeler

1. `app/arastirma_dersleri.py`:
   - `DEGISIM` kalıbı ve `karsilastirmali()`: nicel değişim karşılaştırmalı sonuçtur. Kalıp 8 dilin bir kısmını kapsar: en, es, pt, fr, de, tr.
   - `etkisiz()`: nicel değişim bildiren cümledeki ikincil "anlamlı etki yok" kaydı cümleyi etkisiz yapmaz.
   - Arka plan kalıbı: "accounts for" (şimdiki zaman, genel pay) arka plandır; "accounted for" (çalışmanın sonucu) değildir. "responsible for" yalnız "is/are responsible for" biçiminde.
2. `scripts/global_cozumler20.py` `denetle`: başlığında konu terimi olan tarım yayını, çözüm terimi taşımasa da dışlanmaz. Eşleşme kaydına `baslikta_konu` yazılır.
3. D10 (aday): cümle ilgisinin yayından devralınması koda bağlandı, ama yalnız ders kaydında `etkin` olursa uygulanır. **Ders etkinleştirilmedi; editör onayı bekliyor.** Ölçüm için `ders_olcumu.py` K3 kural setini ekler.

## Sonuçlar

K2 bugünkü etkin dersler, K3 ise K2 + D10.

### Bağımsız doğrulama kümesi (sınav 50)

| Kural seti | Yayın P | Yayın R | Yayın F1 | Cümle P | Cümle R | Cümle F1 |
|---|---|---|---|---|---|---|
| K0 (ders yok) | 0,570 | 1,000 | 0,726 | 0,240 | 1,000 | 0,387 |
| K2 main (023fa29) | 0,868 | 0,733 | 0,795 | 0,667 | 0,167 | 0,267 |
| **K2 bu dal** | 0,745 | **0,911** | **0,820** | 0,750 | 0,250 | 0,375 |
| K3 bu dal (D10 aday) | 0,745 | 0,911 | 0,820 | 0,778 | 0,583 | **0,667** |

### Geliştirme kümesi (sınav 100)

| Kural seti | Yayın P | Yayın R | Yayın F1 | Cümle P | Cümle R | Cümle F1 |
|---|---|---|---|---|---|---|
| K0 | 0,440 | 1,000 | 0,611 | 0,200 | 1,000 | 0,333 |
| K2 main | 0,711 | 0,727 | 0,719 | 0,333 | 0,083 | 0,133 |
| **K2 bu dal** | 0,651 | **0,932** | **0,767** | 0,700 | 0,583 | 0,636 |
| K3 bu dal | 0,651 | 0,932 | 0,767 | 0,688 | 0,917 | 0,786 |

### Seçilen bulgu cümlesi sayısı (bütün adaylarda)

| Küme | main | bu dal K2 | K3 |
|---|---|---|---|
| Geliştirme | 32 | 64 | 99 |
| Doğrulama | 23 | 41 | 78 |

## Bedel

Yayın kesinliği düştü:
- Doğrulama kümesinde 0,868'den 0,745'e (yanlış pozitif 5'ten 14'e).
- Geliştirme kümesinde 0,711'den 0,651'e.

Dersler kapalı (K0) duruma göre konu dışı oranındaki göreli azalma hâlâ hedefin (≥%30) üzerinde: doğrulamada %41, geliştirmede %38.

## Sınırlar

- Etiketler yapay zekâdır ve uzman doğrulaması gerekir.
- Örneklem küçüktür (12 bulgu cümlesi); güven aralıkları geniştir.
- Doğrulama kümesinin görevleri farklıdır (sınav 50), ama aynı motor ve aynı sağlayıcılardan çekilmiştir.
