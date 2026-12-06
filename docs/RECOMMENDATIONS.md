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
