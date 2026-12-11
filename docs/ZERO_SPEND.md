# Kesin sıfır API harcaması

## Sağlayıcı kararları (editör, 7 Aralık 2026)
| Sağlayıcı | Durum |
|---|---|
| Groq | Ana ücretsiz motor. Model döndürme: günlük kotası dolan ya da isteği büyük bulan model atlanır, aynı hesaptaki sıradaki model denenir; dakikalık çıktı sınırına uyulur. |
| OpenRouter | Ücretsiz modeller model bazında denenir; geçersiz JSON veren model atlanır. |
| Claude | Yalnızca bağımsız son denetçi; **maliyet izni şartıyla** (`CLAUDE_REVIEW=1` girilmedikçe çağrılmaz), günlük bütçe içinde. |
| Gemini | Geçici olarak devre dışı (ücretsiz kota dolu, HTTP 429). `MODEL_ORDER` ile yeniden eklenebilir. |
| SambaNova | Geçici olarak devre dışı (ödeme yöntemi istiyor, HTTP 402); ücretlendirilebilir sayılır. |
| Ollama | Sunucu kapasitesi ve erişim doğrulanana kadar kapalı. |
| DeepSeek | **Ücretli, ön ödemeli** (editör 11 Aralık 2026: 12 USD yüklendi, pilot dönemi için). Ücretsizlerden sonra, Claude'dan önce. Yalnız `PAID_PROVIDERS=deepseek` ile açılır; bakiye tabanı ve günlük sınırla. |

## Görev başarısı testi (7 Aralık 2026, `scripts/provider_eval.py`)
4/4 (Türkçe yazım, uzun metin, bilimsel seçim, sayı koruma; JSON %100): Groq `openai/gpt-oss-120b` (~0,9 sn), Groq `openai/gpt-oss-20b` (~0,6 sn), OpenRouter `nvidia/nemotron-3.5-super-vl:free` (~19 sn), Gemini `gemini-3.6-flash` (~46 sn; yeni Gemini modellerinde kota dolu). Bu modeller sıralamada öne alınır (`GROQ_PREFERRED`, `OPENROUTER_PREFERRED`).

## Kodda (varsayılan AÇIK)
- `ZERO_SPEND` girilmezse sıfır harcama kipi açıktır. Ücretlendirilebilir sağlayıcılar (Claude, Ollama bulut) `MODEL_ORDER` ya da `MODEL_PROVIDER` ile istense bile **hiç çağrılmaz** (`app/model_router.py`, `BILLABLE`).
- OpenRouter: otomatik seçim yalnızca fiyatı 0 olan modeli alır; `OPENROUTER_MODEL` elle girilirse ":free" ile bitmesi zorunludur, aksi hâlde istek gönderilmez.
- **Claude yönetici rolündedir:** yazma, sınıflandırma, olay eşleştirme ve bilimsel ilgi denetimini yalnızca ücretsiz modeller yapar. Claude yalnızca **en sondaki bağımsız denetimi** yapar (`review_order`), günlük bütçe içinde (varsayılan 10 çağrı; `MODEL_DAILY_LIMITS=claude=N`). Bütçe dolarsa son denetim yazandan farklı ücretsiz modele düşer. Tamamen kapatmak: `CLAUDE_REVIEW=0`.
- Claude'u yazma sırasına da almak için `ZERO_SPEND=0` girilir; bu bilinçli bir karardır.

## Denetim
- `scripts/spend_audit.py` + `health-check.yml` (`spend` işi): data dalındaki arşivde `model_usage` tablosunu okur. `ZERO_SPEND_SINCE` (varsayılan 2026-12-08) sonrasında Ollama bulut çağrısı ya da günlük son denetim bütçesini aşan Claude çağrısı (başarısız deneme dahil) işi kırmızı yapar. OpenRouter'da ":free" ile bitmeyen model adı uyarıdır.
- Öncesindeki Claude çağrıları raporda geçmiş olarak gösterilir.

## Hesap tarafında (kod bunu göremez, editör doğrular)
Ücretsiz katmanlar ancak hesapta ödeme yöntemi yoksa kesin sıfırdır:
- **Groq:** ücretsiz plan; ödeme yöntemi eklenmemiş olmalı.
- **Gemini:** AI Studio anahtarı, faturalandırması kapalı bir projede olmalı.
- **SambaNova:** ücretsiz katman; ödeme yöntemi yok.
- **OpenRouter:** kredi satın alınmamış olmalı (bakiye 0 ise ücretli model zaten çalışmaz).
- **Anthropic (Claude):** yalnızca son denetimde, günlük bütçeyle; harcama bu bütçeyle sınırlıdır. Tamamen sıfır için `CLAUDE_REVIEW=0` ya da `ANTHROPIC_API_KEY` sırrı silinir.

## DeepSeek (11 Aralık 2026, pilot dönemi)

Editör, pilot döneminde kullanılmak üzere DeepSeek hesabına 12 USD yükledi. Kullanım biçimi:

**Sıra (piramit).**
1. Groq
2. Mistral
3. OpenRouter (ücretsiz modeller)
4. **DeepSeek** (`deepseek-chat`, JSON kipi)
5. Claude: yalnız son denetim

DeepSeek, ücretsizler kota ya da hata verince devreye girer. Amaç, #251'deki gibi kuyrukta bekleyen işlerin sağlayıcı yokluğundan takılmamasıdır. Yazma, olay eşleştirme ve bilimsel ilgi denetimi aynı sırayı kullanır. Son bağımsız denetim sırasında da yazandan farklı sağlayıcı olarak yer alabilir.

**İzin.** Sıfır harcama kipi açık kalır. DeepSeek yalnız şu iki koşulla çağrılır:
- depo değişkeni `PAID_PROVIDERS=deepseek` tanımlı;
- `DEEPSEEK_API_KEY` sırrı iş akışına verilmiş.

Claude bu listeyle yazmaya alınmaz.

**Harcama sınırları (kodda).**
- Bakiye tabanı: her çalışmada ilk çağrıdan önce hesap bakiyesi okunur (`/user/balance`). Bakiye `DEEPSEEK_MIN_BALANCE_USD`'nin (varsayılan 2 USD) altındaysa ya da okunamıyorsa hiç istek gönderilmez. 12 USD'nin en çok ~10 USD'si harcanır. Fiyat tablosu koda yazılmadı: harcama bakiyeden izlenir.
- Günlük sınır: 60 çağrı (`MODEL_DAILY_LIMITS=deepseek=N` ile değişir).
- Denetim: `scripts/spend_audit.py` DeepSeek çağrısını günlük sınır içinde "bütçeli ücretli çağrı" sayar. Sınırı aşan her çağrı ihlaldir (health-check kırmızı). Ollama ve SambaNova çağrısı yine ihlaldir.

**Doğrulanmamış.** Bu oturumun ağı `api.deepseek.com`'a erişemiyor; bakiye ve sohbet uç noktaları canlı denenmedi. Bakiye okunamazsa sistem kapalı kalır (istek gitmez). İlk gerçek çalışmanın `model_usage` kaydı ve iş akışı günlüğü ile doğrulanacak.

**İş akışı bağlantısı.** `source-intake.yml` ve `provider-check.yml` env bloklarına `DEEPSEEK_API_KEY` ve `PAID_PROVIDERS` eklenmesi gerekir. İş akışları 14 Aralık 2026 13.50 TSİ'ye kadar dondurulmuş olduğu için bu ayrı bir PR'dadır ve dondurma sonrasında birleştirilir.

## Sağlayıcı devre kesici (11 Aralık 2026, V3 §13)

"Aynı başarısız isteği kontrolsüz tekrarlama" kuralı için `app/model_router.py` `cooling()`:

- **Hesap düzeyi engel:** Kayıttaki son hata yalnız HTTP 402 içeriyorsa (ödeme/kredi), sağlayıcı arada başarılı çağrı olmadıkça `MODEL_BREAKER_H` (varsayılan 24) saat hiç çağrılmaz. Bekleme bitince tek deneme yapılır; yine 402 gelirse bekleme yenilenir.
- **Günlük ücretsiz kota:** OpenRouter `free-models-per-day` hatasında sağlayıcı UTC gece yarısına kadar atlanır. Bu hata artık dakikalık hız sınırı sayılmaz, 65 sn bekleyip yeniden deneme yapılmaz.
- **Kalıcılık:** Bekleme `model_usage` geçmişinden okunur (data dalında kalıcı); yeni tablo yoktur. Başarılı bir çağrı beklemeyi hemen kaldırır.
- **Model döndürme (`app/model_draft._rotate`):** Bir çalışmada iki ardışık HTTP 402 ya da bir günlük hesap kotası görülürse sağlayıcının kalan modelleri denenmez.
- **Groq 413:** "HTTP 413 Request too large" (dakikalık token sınırı) alındığında, çıktı payı düşürülemiyorsa model atlanmadan önce girdi metni kısaltılır (`SHRINK_STEPS`). 11 Aralık'ta gpt-oss-120b bu hatayla düşüp küçük bağlamlı allam-2-7b'ye kaymıştı.
- **Gerçek kayıt sınaması (data dalı d5c1b3e, 11 Aralık 09:52 UTC):**
  - Mistral 12 Aralık 09:51 UTC'ye kadar beklemede.
  - OpenRouter 12 Aralık 00:00 UTC'ye kadar beklemede.
  - Groq beklemede değil (son çağrılar başarılı).
## DeepSeek ilk sırada (editör kararı, 11 Aralık 2026)

- **Varsayılan sıra:** `deepseek → groq → openrouter → claude`. Mistral, hesap bütün modellerde HTTP 402 verdiği için varsayılan sıradan çıkarıldı; `MODEL_ORDER` ile eklenebilir.
- **Çağrı koşulları:** DeepSeek yalnız `PAID_PROVIDERS=deepseek` ve anahtar birlikte varsa çağrılır. Biri yoksa sıra Groq ile başlar.
- **Harcama sınırları:**
  - Bakiye 2 USD tabanının altındaysa ya da okunamıyorsa istek gönderilmez.
  - Günde en çok 60 çağrı yapılır; sınır dolunca ücretsizlere geçilir.
- **Ne zaman devreye girer:** Anahtarın iş akışlarına geçmesi #310 ile, dondurma bittikten sonra (14 Aralık 13.50 TSİ) yapılır. O zamana kadar davranış değişmez.
