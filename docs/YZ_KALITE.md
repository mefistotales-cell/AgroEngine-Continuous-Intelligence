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

## Yeni ölçüm: 7 görev (PR #298, ilk çalışma)

Kaynak: `provider-check` `eval` işi 149769261164, 11 Aralık 2026. Değerler iş günlüğünden alındı.

| Sağlayıcı | Model | Puan | Ort. süre | Not |
|---|---|---|---|---|
| openrouter | nvidia/nemotron-3.5-super-vl:free | 7/7 | 3,4 sn | — |
| openrouter | meta/muse-ember-1.1:free | 7/7 | 5,6 sn | — |
| openrouter | nvidia/nemotron-3.5-lightning:free | 7/7 | 15,4 sn | — |
| gemini | gemini-3.6-flash | 7/7 | 8,6 sn | — |
| groq | openai/gpt-oss-120b | 6/7 | 0,8 sn | hesap: dakikalık sınır |
| groq | openai/gpt-oss-20b | 5/7 | 0,5 sn | kaynak ve iddia görevleri hatalı |
| gemini | gemini-3.8-flash | 2/7 | 11,4 sn | günlük kota |
| gemini | gemini-3.7-flash | 1/7 | 5,8 sn | günlük kota |
| groq | qwen/qwen3.8-27b | 1/7 | 0,1 sn | istek büyük |
| mistral | 3 model | 0/7 | — | ödeme istiyor (HTTP 402) |

Diğer göstergeler:
- Desteksiz iddia oranı: 0/10 iddia (%0). Alıntı veren modellerin alıntılarının hepsi kanıtta birebir bulundu.
- Otomatik geçiş çalışıyor.

**Ölçümde bulunan ve düzeltilen hata.** 84 çağrının 32'si "diğer" hata sayıldı.

Sebep:
- `model_draft`, bir görevde hata alan modeli (geçersiz JSON, istek büyük, kota) o çalışma için "tükendi" işaretliyor.
- Değerlendirmede aynı modelin kalan görevleri bu yüzden hiç denenmeden başarısız sayılıyordu.
- Örnek: qwen tek bir "istek büyük" hatasından sonra 6 görevi kaybetti.

Düzeltme:
- İşaret artık her görevden önce sıfırlanıyor; her görev bağımsız ölçülüyor.
- Günlük kota ya da ödeme hatasından sonra aynı modele yeni istek atılmıyor (kota zorlanmaz). Bu görevler "istek atılmadı" diye ayrıca sayılıyor ve çağrı oranına girmiyor.
- "Diğer" hataların örnekleri artık rapora yazılıyor; anahtar biçimli dizeler gizleniyor.

Yukarıdaki tablo düzeltmeden önceki ölçümdür. Düzeltilmiş ölçüm aşağıda.

## Düzeltilmiş ölçüm: 7 görev (PR #298, ikinci çalışma, 11 Aralık 2026 05.51 UTC)

GitHub Actions `eval` işi 149774163619. Değerler ölçülmüştür; yalnız ücretsiz katmanlar denendi.

| Sağlayıcı | Model | Puan | JSON | Ort. süre | Hata |
|---|---|---|---|---|---|
| openrouter | nvidia/nemotron-3.5-super-vl:free | 7/7 | %100 | 3,0 sn | — |
| openrouter | meta/muse-ember-1.1:free | 7/7 | %100 | 3,3 sn | — |
| groq | openai/gpt-oss-120b | 6/7 | %86 | 0,9 sn | dakikalık sınır (hesap) |
| groq | openai/gpt-oss-20b | 6/7 | %100 | 0,5 sn | desteksiz iddia görevi ⚠️ (geçerli JSON, görev hatalı) |
| groq | qwen/qwen3.8-27b | 6/7 | %86 | 0,5 sn | istek büyük (uzun metin) |
| openrouter | nvidia/nemotron-3.5-lightning:free | 6/7 | %86 | 6,7 sn | günlük kota (hesap) |
| gemini | gemini-3.8-flash / 3.6-flash / 3.7-flash | 3/7, 3/7, 2/7 | %28–43 | 1,2–10,8 sn | günlük kota |
| mistral | medium / small / magistral | 0/7 | — | — | ödeme istiyor (HTTP 402); kalan görevlere istek atılmadı |

**Önceki ölçümle karşılaştırma.**
- Başarılı çağrı: önceki 43/84 (%51), şimdi 47/56 (%84).
  - Düzelmenin nedeni "tükendi" işaretinin her görevden önce sıfırlanmasıdır.
  - Çağrı sayısı düştü, çünkü ödeme ya da günlük kota hatasından sonra aynı modele yeni istek atılmıyor.
- Hata türleri: günlük kota 4, ödeme istiyor 3, dakikalık sınır 1, istek büyük 1. "Diğer" hata kalmadı (önceki ölçümde 32'ydi).
- Desteksiz iddia: 0/12 (%0); önceki ölçümde 0/10.
- 7/7 alan modeller: OpenRouter `nemotron-3.5-super-vl:free` ve `muse-ember-1.1:free`. Groq modellerinin üçü 6/7 aldı.

**Görev türüne göre en hızlı başarılı modeller.**
- Türkçe, bilim ve sayı koruma: Groq `gpt-oss-20b`.
- Kaynak, desteksiz iddia ve hesap: Groq `qwen3.8-27b`. Ancak bu model uzun metinde "istek büyük" hatası veriyor.

**Öneri (editör kararı).** Tercih listelerinin değiştirilmesi henüz yapılmadı. Önerilen sıra:
- Yazma ve uzun metin: Groq `gpt-oss-20b`, `gpt-oss-120b`, sonra OpenRouter `nemotron-3.5-super-vl:free`.
- Hesap ve kaynak denetimi: Groq `qwen3.8-27b`, sonra OpenRouter `muse-ember-1.1:free`.

Mistral hesabı ödeme istiyor. Ücretsiz plan durumu hesapta doğrulanmalı. DeepSeek bu ölçüme girmedi: ücretli, `EVAL_INCLUDE_BILLABLE=1` olmadan çağrılmaz.
