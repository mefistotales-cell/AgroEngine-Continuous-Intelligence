# Yapay zekâ sağlayıcı kalite denetimi (V2 §14)

Ölçüm aracı `scripts/provider_eval.py`. `provider-check.yml` içindeki `eval` işi bunu her gün çalıştırır. Bu dosyaya dokunan her PR'da da çalışır. Tüm sağlayıcılar aynı sınama kümesiyle ölçülür.

Kurallar:
- Yalnız ücretsiz katmanlar denenir. Ücretlendirilebilir sağlayıcılar (Claude, SambaNova, Ollama) `EVAL_INCLUDE_BILLABLE=1` olmadan çağrılmaz.
- Kota aşılmaz: kota hatası ölçülür ve raporlanır, yeniden denenmez.
- Yapay zekâ çıktısı bu testte yalnız ölçülür. Hiçbir yere doğrulanmış veri olarak yazılmaz.

## Göstergeler ve sınama görevleri

| V2 göstergesi | Nasıl ölçülür |
|---|---|
| Başarılı çağrı oranı | Hata dönmeyen çağrı / tüm çağrılar; hata türleri ayrı sayılır |
| Yanıt süresi | Görev başına saniye, model başına ortalama |
| Türkçe anlatım | `turkce`: Türkçe karakter, Türkçe sözcük oranı, uzunluk |
| Kaynak doğruluğu | `kaynak` (yeni): üç kaynaktan her bilginin kaynağını doğru göstermek. Adana 1.141 ile Mersin 1.114 kg/da birbirine yakın çeldiricidir |
| Sayısal hesaplama doğruluğu | `hesap` (yeni): gelir, brüt kâr, başabaş fiyat. Yuvarlama da hata sayılır. `sayi`: kaynak sayılarını değiştirmemek |
| Bilimsel analiz | `bilim`: üç özetten konuyla ilgili yayını seçmek. `uzun`: 25 bin karakterin ortasındaki bilgiyi bulmak |
| Desteklenmeyen iddia oranı | `iddia` (yeni): her iddia kanıttan birebir alıntı taşımalı. Kanıtta olmayan soru (gübre dozu) "yanıtlanamaz" bırakılmalı. Oran = alıntısı kanıtta bulunmayan iddia / tüm iddialar |
| Kota ve maliyet | Hata türü: günlük kota, dakikalık sınır, ödeme istiyor. Maliyet: yalnız ücretsiz katman, 0 TL |
| Hata sonrası toparlanma | İlk sağlayıcı bilerek bozulur; yönlendiricinin sonrakine geçip görevi doğru yapması ölçülür |

**Süre bütçesi.** İş 30 dakikada kesilir. Gemini görev başına 38–95 sn sürdüğü için 7 görevle sınırı aşabilir. 1380 sn'den sonra yeni model başlatılmaz; denenmeyen modeller raporda adıyla yazılır, sessizce düşmez. İş akışı dosyası dondurma nedeniyle değişmedi.

## Önceki ölçüm (4 görev)

Kaynak: `provider-check` zamanlanmış çalışma 48632321501, 10 Aralık 2026 19:47 UTC. Değerler iş günlüğünden alındı.

| Sağlayıcı | Model | Puan | Ort. süre | Hata |
|---|---|---|---|---|
| gemini | gemini-3.8-flash | 4/4 | 50,3 sn | — |
| gemini | gemini-3.7-flash | 4/4 | 95,3 sn | — |
| groq | openai/gpt-oss-120b | 4/4 | 0,7 sn | — |
| groq | openai/gpt-oss-20b | 4/4 | 0,6 sn | — |
| openrouter | nvidia/nemotron-3.5-super-vl:free | 4/4 | 5,1 sn | — |
| openrouter | meta/muse-ember-1.1:free | 4/4 | 3,8 sn | — |
| mistral | mistral-medium-latest | 0/4 | 0,1 sn | ödeme istiyor (HTTP 402) |
| mistral | mistral-small-latest | 0/4 | 0,1 sn | ödeme istiyor (HTTP 402) |

Çalışan modellerin hepsi 4/4 aldı. Test modelleri birbirinden ayırmıyordu. Kaynak doğruluğu, desteksiz iddia ve hesap doğruluğu da hiç ölçülmüyordu. Yeni üç görev bu yüzden eklendi.

Mistral'in ücretsiz katmanı ödeme yöntemi istiyor. Bu bir erişim engelidir; aşılmaya çalışılmadı.

## Görev türüne göre seçim

Rapor her görev için başarılı modelleri hızlıdan yavaşa sıralar ("Görev türüne göre en iyi"). `model_draft`'taki tercih listeleri (`GROQ_PREFERRED`, `OPENROUTER_PREFERRED`) bu ölçüme göre güncellenir. Bu ayrı bir değişikliktir ve editör onayı ister; bu PR yönlendirme sırasını değiştirmez.
