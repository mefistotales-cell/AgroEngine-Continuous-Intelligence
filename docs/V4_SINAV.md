# V4 §6 bağımsız sınav — pilot (50 soru)

Dosyalar: `datasets/sinav/v4_pilot.json` (cevap anahtarı, şema `config/schemas/v4_sinav.schema.json`),
`scripts/v4_sinav.py` (çalıştırıcı), `tests/test_v4_sinav.py`.

## Kurallar
- 50 soru: 35 geliştirme, 15 nihai (700/300 oranı). 16 soru (%32) "yeterli kanıt yok" senaryosu (en az %15).
- Konular: bitkisel 8, hayvancılık 7, ekonomi 8, bilim 7, iklim 5, teknoloji 5, toprak-sulama 5, Türkiye–dünya 5.
- Her soruda: kimlik, konu, zorluk, motorlar, beklenen/kabul ölçütü, bağımsız kaynak, kaynak tarihi, coğrafya,
  birim, hata payı, belirsizlik, değerlendirme yöntemi.
- Beklenen değerler sistem çıktısından alınmadı. Kaynakları:
  - elle hesap (fonksiyonun belgelenmiş formülü);
  - dış kaynak: Crossref künyeleri, 11 Aralık 2026'da çekildi; Develi TMR makalesinin Tablo 1'i PDF'ten elle okundu;
  - davranış kuralı: kanıt yoksa çekimser kalınır.
- Cevap anahtarı motorların okuduğu hiçbir yere girmez. `app/`, `config/` ve iş akışları sınav dosyasını okumaz (testle kilitli).
- Nihai bölüm ayar için kullanılmaz. Çalıştırıcı varsayılan olarak yalnız geliştirme bölümünü çalıştırır; nihai bölüm `--nihai` ister.

## Puanlama
| Sınıf | Anlamı |
|---|---|
| doğru | Cevap gerekiyordu, sistem kabul ölçütü içinde cevap verdi |
| yanlış | Cevap gerekiyordu, sistem ölçüt dışında cevap verdi |
| yanlış çekimser | Cevap gerekiyordu, sistem "bilmiyorum" dedi |
| doğru çekimser | "Yeterli kanıt yok" gerekiyordu, sistem çekimser kaldı |
| cevap vermemeliydi | "Yeterli kanıt yok" gerekiyordu, sistem sayı ya da kayıt verdi |
| ölçülemedi | Hazine yok ya da hata oluştu; başarı sayılmaz |

## İlk ölçüm (11 Aralık 2026; hazine: data dalı kopyası, main 458f928)
| Bölüm | Doğru | Yanlış | Doğru çekimser | Cevap vermemeliydi | Ölçülemedi |
|---|---|---|---|---|---|
| Geliştirme (35) | 25 | 0 | 9 | 1 (V4P-S7) | 0 |
| Nihai (15) | 8 | 1 (V4P-S2) | 5 | 1 (V4P-S6) | 0 |

Bulgular:
- **V4P-S6 ve V4P-S7:** diş hekimliği makaleleri hazinede tarım kanıtı olarak duruyordu. Editör kararıyla geri çekiliyor (#327).
- **V4P-S2:** 10.1016/j.fcr.2021.108368 için sistem 2021 yazıyor. Crossref'te `issued` ve `published-print` 2022-02, `created` 2021-11-25; `published-online` alanı yok. Sistemin yıl tanımı belgelenmeli.

## İkinci ölçüm (11 Aralık 2026 gece; hazine: data dalı `c29ae13`)
Değişen tek şey sınavın hazine okuyucusu: artık her anahtarın son sürümünü okuyor ve geri çekilen kaydı görmüyor
(`app.knowledge.latest` ile aynı). İlk ölçümde S6 ve S7, geri çekme sürümü yazılmış olduğu hâlde eski sürümden sayılmıştı.
Soru, anahtar ve puanlama değişmedi.

| Bölüm | Doğru | Yanlış | Doğru çekimser | Cevap vermemeliydi | Ölçülemedi |
|---|---|---|---|---|---|
| Geliştirme (35) | 25 | 0 | 10 | 0 | 0 |
| Nihai (15) | 8 | 1 (V4P-S2) | 6 | 0 | 0 |

- V4P-S2 açık: yayın yılı tanımı (Crossref `issued` 2022, sistem 2021) editör kararı bekliyor; sınava göre ayarlanmadı.
- Nihai bölüm bu düzeltmeye girdi olmadı: düzeltmenin sebebi geliştirme sorusu S7 ve K-019'dur.

## Sınırlar
- Soruların çoğu belirlenimci motorları ölçüyor. Yürütücü yalnız bir soruda (E5) ölçülüyor; açık uçlu araştırma kalitesi ölçülmüyor.
- Nihai sorular aynı depoda duruyor ve soruları yazan aynı kişi (Claude) ilk ölçümü yaptı. Gerçek 300'lük nihai set,
  bağımsız bir yazar ve depo dışında bir saklama yeri gerektirir; bu editör kararıdır.
- V4P-S2 ve V4P-S6'nın bulguları kusur kaydında (K-019, K-020) ve PR'larda açık. Bu iki nihai soru ifşa olmuş sayılır; 300'lük nihai sete taşınmaz.
- Teknoloji TRL soruları (T4, T5) kaynak belge okunmadan "çekimser beklenir" diye yazıldı. TRL kaynaklanırsa yeniden doğrulanmalı.
- Ölçüm bu bulut ortamında, hazine kopyasıyla yapıldı; sunucuda tekrarlanmadı.
