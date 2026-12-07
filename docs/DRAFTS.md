# V9 E — Makale taslağı

`app/comparison/draft.py`, hazır öneri kartlarından (`recommendations.json`) yazı brifi, editörün incelediği alıntılar varsa da model taslağı üretir. Yayın yoktur.

    python -m app.comparison.draft pilot-output --reviewed klasör/

## Brif (`drafts/<eksik-id>.json` → `brief`)
- **Kategori:** Uygulama eksiği → Dünyadan, gösterge farkı → Sorunlar, veri boşluğu → Araştırma.
- **Bölümler:** Dünyada ne oluyor, Türkiye'de durum, Fark ve nedenleri, Türkiye için öneriler, Riskler ve karşı görüşler, Kaynaklar.
- **SEO arama ifadesi:** Türkçe ürün + konu veya gösterge + "Türkiye" (ör. "buğday verim Türkiye"). Başlıkta ana sözcük (ürün) geçmek zorunda.
- **İzinli olgular:** Eksik başlığı ve gösterge değerleri, kaynaklarıyla birlikte.
- **Öneri ve riskler:** Öneri kartından aktarılır, "taslak öneri" etiketiyle.

## Model taslağı kapıları
1. Yalnızca "taslak_öneri" durumundaki kartlardan brif üretilir. Zayıf kanıtlı ya da hedefsiz kartlardan brif çıkmaz.
2. Editörün incelediği alıntılar `--reviewed` klasöründe `<eksik-id>.json` olarak bulunmalı: `{"review_status": "reviewed", "sources": [{"url", "excerpt"}]}`. RSS başlığı yeterli değildir.
3. Alıntılar, eksiğin kanıtlarından en az iki yayıncıyı kapsamalıdır.
4. Model anahtarı (`ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL`) tanımlı değilse taslak "blocked" olur, brif yine üretilir.
5. Model çıktısı denetlenir. Brifteki bütün bölümler ve en az bir kaynak atfı (`[1]`) olmalı. Taslaktaki her sayı brifte veya alıntılarda geçmeli. SEO başlığı ana sözcüğü içermeli. Bunlardan biri tutmazsa taslak "rejected" olur ve sorunlar listelenir.
6. Geçen taslak `editor_review` durumundadır. Siteye ancak editör onayıyla, mevcut yayın sözleşmesi (`yayin/YAYIN.md`) üzerinden eklenir.

## Model sağlayıcısı: Claude veya Gemini
Taslak modeli GitHub Secrets/Variables ile seçilir; kod değişmez.
- Claude: secret `ANTHROPIC_API_KEY`, variable `ANTHROPIC_MODEL`.
- Gemini: secret `GEMINI_API_KEY` (Google AI Studio), variable `GEMINI_MODEL` isteğe bağlı: girilmezse model listesinden önizleme olmayan en yeni "flash" model otomatik seçilir.
- Yalnızca biri tanımlıysa o kullanılır; ikisi de tanımlıysa Claude. `MODEL_PROVIDER` variable'ı (`claude` / `gemini`) seçimi zorlar.
- İki sağlayıcıya aynı talimat gider; çıktı aynı denetimlerden (bölümler, atıf, kaynaksız sayı, SEO) geçer ve editör onayında durur. Ağ ya da kota hatası iş akışını düşürmez, taslağı "blocked" yapar.
- Groq: secret `GROQ_API_KEY` (console.groq.com), variable `GROQ_MODEL` isteğe bağlı: girilmezse etkin metin modelleri arasından bağlam penceresi en geniş olan seçilir.
- OpenRouter: secret `OPENROUTER_API_KEY`, variable `OPENROUTER_MODEL` isteğe bağlı (girilmezse `openrouter/auto`; ücret hesaba göre değişebilir).
- Ollama: secret `OLLAMA_API_KEY` (ollama.com hesabı), variable `OLLAMA_HOST` isteğe bağlı (varsayılan Ollama bulut; kendi sunucunuz için https adresi), `OLLAMA_MODEL` isteğe bağlı. GitHub Actions kişisel bilgisayardaki yerel Ollama'ya erişemez.
- Öncelik (ücretsizler önce): Groq, Gemini, OpenRouter, SambaNova, Claude (bütçeli yedek). Ollama varsayılan sırada değil; `MODEL_ORDER` ya da `MODEL_PROVIDER` (`claude` / `gemini` / `groq` / `sambanova` / `openrouter` / `ollama`) ile seçilebilir.

## Model yönlendirici (`app/model_router.py`)
LiteLLM'in kota ve model yönetimi işini bağımlılıksız yapar:
- Anahtarı tanımlı sağlayıcılar sırayla denenir (varsayılan: Claude, Gemini, Groq, OpenRouter, Ollama; `MODEL_ORDER` değiştirir, `MODEL_PROVIDER` başa alır).
- Hata, zaman aşımı, kota (HTTP 429) ya da geçersiz JSON olursa sıradaki sağlayıcıya geçilir. Hepsi başarısızsa taslak "blocked" olur ve her sağlayıcının hatası kayda yazılır.
- Günlük kota: `MODEL_DAILY_LIMITS` (ör. `gemini=40,groq=200`). Kullanım `model_usage` tablosunda tutulur; `drafts-report.json` içinde sağlayıcı başına başarılı/başarısız çağrı sayısı görünür.
## Taslakların sunulması
Denetimden geçen her taslak `taslak-inceleme` etiketli bir issue olarak açılır (`app/comparison/draft_issues.py`). Yayın yapılmaz. Aynı kanıt ve brifle ikinci issue açılmaz, açık issue'nun metni değiştirilmez; editör issue'yu kapatırsa aynı taslak yeniden açılmaz. Kanıt ya da brif değişirse eski issue kapanır, yeni taslak yeni issue olarak gelir.
- SambaNova: secret `SAMBANOVA_API_KEY` (cloud.sambanova.ai), variable `SAMBANOVA_MODEL` isteğe bağlı (girilmezse en geniş bağlamlı metin modeli).
- Varsayılan sıra: Claude, Gemini, Groq, SambaNova, OpenRouter, Ollama.

## Ücretsiz öncelikli sıra (7 Aralık 2026)
Varsayılan sıra: Groq → Gemini → OpenRouter (ücretsiz model) → SambaNova → Claude → Ollama. Claude (ücretli) yalnızca ücretsizler başarısız olursa ve günlük bütçe içinde çağrılır; varsayılan bütçe günde 10 çağrı (`MODEL_DAILY_LIMITS=claude=N` ile değiştirilir). Bağımsız denetim her zaman yazandan farklı sağlayıcıyla yapılır.

## Görsel adayları (`app/image_check.py`)
Taslak zincirinden sonra her taslak için Openverse'te ürün/konu terimiyle arama yapılır. Her aday ayrıntı uç noktasından yeniden okunur ve şu kurallarla denetlenir: yalnızca cc0, pdm, by, by-sa (NC ve ND reddedilir); arama ve ayrıntı lisansı aynı; lisans bağlantısı creativecommons.org; by/by-sa için yazar ve atıf metni; `mature` işaretli değil; başlık ya da etiketlerde konu terimi (bağlam). Kişi içerebilecek görseller ve düşük çözünürlük not olarak işaretlenir. Uygun adaylar taslak issue'sunda "Görsel adayları" bölümünde atıf metniyle listelenir. Her görsel "temsili görsel — haberdeki olayı göstermez" etiketi taşır. İndirme ve yayın yoktur; kullanım editör onayına bağlıdır.

## Editör geri bildirimi (`app/comparison/editor_feedback.py`)
Taslak issue'larındaki (`taslak-inceleme`) yorumlar her çalışmada yalnızca okunur. Yorumun ilk satırı karardır: `onay`, `düzelt: <ne değişmeli>`, `ret: <neden>`. Yalnızca depo sahibi, üyesi ya da katkıcısının yorumu sayılır; botlar ve dış kişiler yok sayılır; bir issue'da son onay/ret kararı geçerlidir, düzeltmelerin hepsi tutulur. Kararlar kalıcı hafızaya `recommendation_outcome` (onay/ret) ve `editor_correction` (düzeltme) olarak `origin=editor` ile yazılır ve sonraki taslaklarda `prior_knowledge` içinde modele verilir. Onay yayın anlamına gelmez; hiçbir şey yayımlanmaz ve issue'ya yazılmaz.
