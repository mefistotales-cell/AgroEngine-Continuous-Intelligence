# D08 doğrulaması: yeni ve ayrı örneklem

Öğrenme sınavı 50'nin önerisi: "D08'i (bulgu = sayı + karşılaştırma + birim) gevşetmeden önce yeni ve ayrı bir örneklemde ölç." Bu klasör o ölçümdür. Tarih: 14 Aralık 2026. Ders kaydı (config/arastirma_dersleri.json) değiştirilmedi.

## Yöntem

- **Görevler:** 61–68 (config/ders_dogrulama_d08.json). Sekiz yeni konu: varroa mücadelesi, mastitis önleme, mısırda aflatoksin, buğdayda çinko biyofortifikasyonu, pamukta feromonla çiftleşmeyi engelleme, koyunda iç parazit, domateste fertigasyon, baklagil örtü bitkisi.
  - Bu konular ders geliştirme çalışmalarından (pilot-science-20, pilot-global-solutions-20) ve öğrenme sınavı 50'den ayrıdır.
- **Çekme:** scripts/ders_olcumu.py cek ile 8 dil, 760 aday.
- **Ölçüm kümesi:** D08'in karar verdiği cümlelerin tamamı (99 cümle; örneklem alınmadı).
  - Bu cümlelerde sayı, karşılaştırma sözcüğü ve konu terimi var, etkisiz kalıbı yok.
  - Bu kümede D08 yalnız birim şartıyla karar verir.
- **Etiket:** Claude (dil modeli), 14 Aralık 2026; kural kararları görülmeden. Uzman değerlendirmesi değildir. Sınır durumlar: yalnız p değeri olan karşılaştırma bulgu sayıldı (sınav etiketiyle tutarlı); başka ürün (pirinç, şeker kamışı, patates) ya da sorulmayan çıktı (çimlenme, fitat, C vitamini) bulgu sayılmadı.
- **Kurallar:** K1 = D08 kapalı; K2 = bugünkü etkin dersler (D08 açık); K2 + D12 = kat/oran/P değeri birim sayılır (aday ders).

## Sonuç

| Kural | Doğru pozitif | Yanlış pozitif | Yanlış negatif | Kesinlik | Duyarlılık | F1 | İlgili yayınlarda bulgu cümlesi |
|---|---|---|---|---|---|---|---|
| K1 (D08 kapalı) | 35 | 64 | 0 | %35,4 | %100,0 | 0.522 | 81 |
| K2 (D08 açık) | 28 | 40 | 7 | %41,2 | %80,0 | 0.544 | 61 |
| K2 + D12 | 30 | 44 | 5 | %40,5 | %85,7 | 0.55 | 64 |

Olumlu cümle sayısı: 35/99.

## Yorum

- **D08 bir ödünleşimdir, saf zarar değildir.** Bu örneklemde:
  - 24 yanlış pozitifi ayıkladı; bunlar yasa, bölge farkı, ölçüm yöntemi ve öneri cümleleri.
  - 7 doğru bulguyu da eledi. Bunlar yalnız p değeri olan karşılaştırmalar ("p < 0.0001"), birim listesinde olmayan ppb ve "% damage" gibi yazımlar.
  - Kesinlik +5,8 puan arttı, duyarlılık −20 puan düştü, F1 az farkla iyileşti.
  - Öğrenme sınavı 50'de duyarlılık kaybı görülmüş, kesinlik kazancı görülmemişti (12 olumlu cümle). Bu ölçüm daha büyük: 35 olumlu cümle.
- **D12 kazancı küçük** (F1 +0,006). p değeri birim sayılınca klinik karşılaştırmalar da bulgu olur (mastitisli ve sağlıklı hayvan bağışıklık hücresi: soruyla ilgisiz). Etkinleştirme önerilmez.
- **Kesinlik iki grupta da düşük (%35–41).** Ana hata D08 değil, cümlenin sorudaki ürün ve çıktıyla eşleşmemesi. Örnekler: pirinçte aflatoksin, şeker kamışında fertigasyon, çinko yerine fitat ya da verim. Bu, D10/D17 türü bağlam derslerinin alanıdır.
- **Ders adayı D20 (kalıcılaştırılmadı):** birim listesine ppb, "akar/koloni" gibi sayım birimleri ve boşluklu "t ha -1" yazımı eklenebilir. Ayrı örneklemde ölçülmeden etkinleştirilmemeli.

## Karar önerisi (editör)

D08 kaldırılmasın ve gevşetilmesin; D12 etkinleştirilmesin. D08 yalnız global_cozumler20'de uygulanmaya devam etsin. Başka motorlara bağlanmaması doğru: bulguyu kaçırmanın maliyeti orada daha yüksek.

## Sınırlar

- **Uzman değerlendirmesi yok.**
- Tek etiketleyici, 99 cümle; istatistiksel güç sınırlı.
- Örneklem ve etiketler etiket_orneklemi.json içinde. Özet metni depoya yazılmadı.
- Çekme önbelleği depo dışında.
