# Kesin sıfır API harcaması

## Kodda (varsayılan AÇIK)
- `ZERO_SPEND` girilmezse sıfır harcama kipi açıktır. Ücretlendirilebilir sağlayıcılar (Claude, Ollama bulut) `MODEL_ORDER` ya da `MODEL_PROVIDER` ile istense bile **hiç çağrılmaz** (`app/model_router.py`, `BILLABLE`).
- OpenRouter: otomatik seçim yalnızca fiyatı 0 olan modeli alır; `OPENROUTER_MODEL` elle girilirse ":free" ile bitmesi zorunludur, aksi hâlde istek gönderilmez.
- Claude'u bütçeli yedek olarak yeniden açmak için depo değişkeni `ZERO_SPEND=0` girilir (günlük varsayılan bütçe 10 çağrı). Bu bilinçli bir karardır.

## Denetim
- `scripts/spend_audit.py` + `health-check.yml` (`spend` işi): data dalındaki arşivde `model_usage` tablosunu okur. `ZERO_SPEND_SINCE` (varsayılan 2026-12-08) sonrasında ücretlendirilebilir sağlayıcıya yapılan her çağrı (başarısız deneme dahil) işi kırmızı yapar. OpenRouter'da ":free" ile bitmeyen model adı uyarıdır.
- Öncesindeki Claude çağrıları raporda geçmiş olarak gösterilir.

## Hesap tarafında (kod bunu göremez, editör doğrular)
Ücretsiz katmanlar ancak hesapta ödeme yöntemi yoksa kesin sıfırdır:
- **Groq:** ücretsiz plan; ödeme yöntemi eklenmemiş olmalı.
- **Gemini:** AI Studio anahtarı, faturalandırması kapalı bir projede olmalı.
- **SambaNova:** ücretsiz katman; ödeme yöntemi yok.
- **OpenRouter:** kredi satın alınmamış olmalı (bakiye 0 ise ücretli model zaten çalışmaz).
- **Anthropic (Claude):** sıfır harcama kipinde çağrılmaz; tamamen kapatmak için `ANTHROPIC_API_KEY` sırrı silinebilir.
