# V9 D — Öneri kartları

`app/comparison/recommend.py`, `gaps-report.json` içindeki açık eksiklerden `recommendations.json` üretir. Her kart bir **taslaktır**; editör kanıtlarla tamamlar ve onaylar. Yayın yoktur.

Çalıştırma:

    python -m app.comparison.recommend pilot-output --assumptions config/scenario_assumptions.json

Girdi dosyası (`gaps-report.json`) yoksa ya da bozuksa komut hata verir; boş rapor üretmez.

## Editör varsayımları (`config/scenario_assumptions.json`)

Anahtar, eksik kimliğidir (`gaps-report.json` → `id`). Şema: `config/schemas/scenario_assumptions.schema.json`.

    {"assumptions": {"<eksik-id>": {
      "scenario": {"cost": 1000, "share": 40, "reduction": {"low": 5, "mid": 10, "high": 20},
                   "currency": "TRY", "unit": "da", "period": "2026", "source": "https://..."},
      "target": {"metric": "hasat kaybı", "baseline": 12, "target": 9, "unit": "%", "source": "https://..."},
      "independence": {"confirmed": true, "note": "İki kaynak ayrı ölçüm kurumlarından; aynı ajans haberi değil"}
    }}}

## Kurallar

1. **Bağımsızlık:** Farklı alan adı, kaynakların bağımsız olduğunu kanıtlamaz. Alt alan adları tek yayıncı sayılır (`news.x.com` = `x.com`; `tarimorman.gov.tr` ile `tuik.gov.tr` ise ayrı yayıncıdır). Editör `independence.confirmed` ile gerekçesini yazmadan güven "yüksek" olmaz, en çok "orta" kalır.
2. **Kaynak doğrulaması:** Kaynak adresi `https` olmalı ve gerçek bir alan adı içermeli. Kullanıcı adı veya şifre, standart dışı port, IP adresi, `localhost` ve boşluk içeren adresler reddedilir.
3. **Para birimi ve dönem:** Senaryoda `currency` (TRY/USD/EUR), `unit` ve `period` (YYYY, YYYY-QN veya YYYY-AA) zorunludur. Sonuçlar bu birim ve dönemle raporlanır (ör. `TRY/da`, `2026`).
4. **Konuya özel riskler:** İki genel soruya ek olarak konuya (teknoloji, makine, politika, girdi, yem, finans, bilim, üretim) ve göstergeye özel sorular eklenir.
5. **Sayısal hedef:**
   - Gösterge eksiklerinde hedef kuralla hesaplanır: Türkiye–dünya farkının %25'i kapanır (ör. 300 → 400 kg/da).
   - Diğer eksiklerde hedef editörden (`target`) gelir. Hedef yoksa kart "sayısal hedef eksik" durumunu alır.
6. **Zayıf kanıt:** Tek yayıncıya dayanan eksikten öneri üretilmez.
7. **Sayı uydurulmaz:** Varsayım yoksa maliyet, fayda ve katılımcı sayısı `belirlenmedi` kalır.

## Karar destek: altı soru (`app/comparison/decision.py`)

Her kart `decision_support` alanında altı soruyu sırayla cevaplar:

| Soru | Cevap kaynağı | Kanıt yoksa |
|---|---|---|
| Türkiye'de neden uygulanmıyor? | `why_not` {text, source} | Doğrulanacak engel hipotezleri (konuya ve göstergeye göre) ve gereken kaynak türü |
| Çiftçiye ne kazandırabilir? | `scenario` → düşük/orta/yüksek, birim ve dönemle | "kanıt gerekli: senaryo varsayımı" |
| Hangi sorunu, hangi nedeni çözüyor? | `problem` {text, source}; gösterge farkında eksik kaydının kendisi | "kanıt gerekli" |
| _(isteğe bağlı, soru değildir)_ Ekonomik hesap | `investment` {capex, opex, currency, unit, period, source} + basit geri ödeme (orta senaryo, iskontosuz); `economics` alanı | alan hiç yazılmaz, öneri eksik sayılmaz |
| Hangi kurumlar sorumluluk almalı? | Konu veya gösterge şablonu | Şablon olarak işaretlenir; kurum yetkisi resmi kaynakla doğrulanmalıdır |
| Türkiye'nin hangi bölgesinde, nasıl denenebilir? | Çukurova bölgesi + sayısal hedef | Eksik olan bilgi yazılır (hedef ya da bölge) |
| Başarısız olma ihtimali nedir? | Kanıt durumundan belirsizlik düzeyi (düşük/orta/yüksek) ve gerekçeleri; isteğe bağlı `failure_note` | Sayısal olasılık hiçbir zaman uydurulmaz |

Makale taslağı da bu altı soruyu ayrı bölümler halinde işler. Kanıtı olmayan bir sorunun bölümünde "Bu soru için yeterli kanıt yok" yazılır ve gereken kanıt belirtilir.

## Koşula özel pilot hedefleri (Aralık 2026)
`config/pilot_targets.json` her ürün için birden çok koşul tutar (ör. Çukurova sulu / kuru buğday, ana ürün / ikinci ürün mısır). İlk giriş birincil hedeftir; kart `by_condition` altında tüm koşulların hedefini gösterir. Her girişte gerekçe ve kaynak zorunludur. Pay, Türkiye–referans ülke farkının pilotta kapatılması beklenen kısmıdır. Değerler Claude'un kaynaklara dayalı önerisidir; editör `review_status` değerini "onaylandı" yapana kadar kartta "editör onayı bekliyor" yazar.
