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
