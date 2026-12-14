# Nihai rapor — öğrenme sınavı 50

Tarih: 13 Aralık 2026. Süre: 60 dakikalık sınav. Maliyet hesabı yapılmadı, ücretli servis kullanılmadı ve canlı sitede yayın yapılmadı. Ana sistem ayarlarına ve config/arastirma_dersleri.json dosyasına dokunulmadı; ölçüm ayrı dalda ve ayrı betikle yapıldı.

## Hüküm

**Onaylı öğrenme kayıtları (D01–D11) yeni konularda ölçülebilir bir iyileşme sağlamadı.** Bulgu duyarlılığında da zarar verdi. Gerçek iyileşme iki yerden geldi:

- ders kaydından önce eklenen kalite katmanı;
- Europe PMC istemci düzeltmesi.

Bu iki iyileşme de dar: yalnız bir betikte uygulanıyor. Genelleme iddiası yapılmıyor.

## Hedef tablosu

| Hedef | İstenen | Ölçülen | Durum |
|---|---|---|---|
| Konu dışı yayın (A→B, göreli azalma) | ≥ %50 | %13,2 → %13,2 (%0) | karşılanmadı |
| Bulgu doğruluğu (A→B) | ≥ +10 puan | %66,7 → %66,7 (+0 puan); duyarlılık −16,7 puan | karşılanmadı |
| Tekrarlı işlem | ≥ %30 azalma | motor hafızaya bakmıyor; elle yeniden kullanım 9 görev | sistem için karşılanmadı |
| Araştırma süresi | ≥ %20 hızlanma | A ve B aynı veriyi kullandı; süre farkı ölçülemedi | ölçülemedi |
| Tam metin erişimi | artış | eski istemci 0/12, yeni istemci 12/12 | karşılandı (tek betikte) |
| Önceki bilginin kaynaklı yeniden kullanımı | var | 333 cümle, DOI ile; bugün 81'i bulgu | karşılandı (elle) |
| Test edilebilir hipotez | ≥ 10 | 12 | karşılandı |
| Yeni konulara aktarım | var | D01 ve D04 evet; D08 olumsuz; D02 etkisiz | kısmi |
| Kaynaksız kesin iddia | 0 | 0 | karşılandı |

Ek referans: ders öncesi kural (K0) ile B karşılaştırıldığında konu dışı oran %43,0 → %13,2 (göreli %69), bulgu kesinliği +42.7 puan. Bu kazanç kalite katmanından geliyor, ders kaydından değil.

## Görev durumu

- **Tamamlandı (32):** 2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 14, 16, 19, 20, 21, 23, 24, 25, 29, 33, 35, 37, 38, 40, 41, 42, 43, 44, 47, 48, 49, 50
- **Kısmi (18):** 1, 4, 6, 15, 17, 18, 22, 26, 27, 28, 30, 31, 32, 34, 36, 39, 45, 46
- **Tamamlanamadı (0):** yok

Gerekçeler GOREV_SONUCLARI.md içinde.

## Yöntemin sınırları

- Örneklem küçük: 79 yayın, 50 cümle, 12 olumlu bulgu. Farklar istatistiksel olarak güçlü değil.
- Etiketleri Claude koydu, kural kararlarını görmeden. **Uzman değerlendirmesi yok.**
- Europe PMC'de A her zaman B'den önce çalıştı. B sunucu önbelleğinden yararlanmış olabilir; bu yüzden süre karşılaştırması güvenilir değil.
- Ölçüm bulut kapsayıcısında yapıldı, sunucuda değil. Semantic Scholar ve robots retleri yeniden denenmedi.

## Öneriler (editör kararı gerekir)

1. epmc-accept dalındaki D04 düzeltmesini app/multilingual_pilot için birleştirmek.
2. Ortak ders modülünü öteki motorlara bağlamak. Gerekirse belgedeki "kullanılıyor" iddiasını düzeltmek.
3. D08'i gevşetmek (D12 adayı). Önce yeni ve ayrı bir örneklemde ölçmek.
4. D06'yı uygulamak ya da "aday" durumuna çekmek.
5. Motorun aramadan önce önceki raporlara bakmasını sağlamak; tekrarlı işlem hedefi için bu şart.
