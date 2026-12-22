# Ekonomik analiz motoru (`app/economics.py`)

"Çiftçiye ne kazandırabilir?" sorusunu ve isteğe bağlı `economics` alanını kaynaklı girdilerle hesaplar; hesabın olmaması öneriyi eksik yapmaz. Bağımlılıksızdır (Python standart kütüphanesi), 4 GB sunucuda rahat çalışır.

## Hesaplar
- Yıllık net fayda = verim artışı × fiyat + maliyet tasarrufu − ek işletme gideri
- Net bugünkü değer (NBD/NPV), iç verim oranı (İVO/IRR, ikiye bölme), basit ve iskontolu geri ödeme
- Monte Carlo (üçgen dağılım, 5.000 çalışma, sabit tohum → tekrarlanabilir): NBD P10/P50/P90, NBD'nin pozitif olduğu senaryo payı
- Tek değişkenli duyarlılık: hangi girdi sonucu en çok değiştiriyor

## Girdi kuralları
Her parametre `value`, `kind` ("ölçülmüş" ya da "varsayım") ve `source` (https) taşır; `low`/`high` verilirse belirsizliğe girer. Para birimi TRY/USD/EUR, birim zorunlu. Kaynaksız girdi reddedilir. Çıktılar "hesaplanan" olarak işaretlenir; Monte Carlo sonucu "varsayım aralıklarına dayalı, gerçek olasılık değildir" notu taşır.

## Kullanım
`config/scenario_assumptions.json` içinde eksik kimliği altında `"economics": {...}` girilir:

```json
{"<eksik-id>": {"economics": {"name": "Damla sulama, mısır", "currency": "TRY", "unit": "da", "period": "2026",
  "params": {"capex": {"value": 0, "kind": "ölçülmüş", "source": "https://..."},
             "years": {"value": 10, "kind": "varsayım", "source": "https://..."},
             "discount_rate": {"value": 0.25, "kind": "varsayım", "source": "https://..."},
             "yield_gain": {"value": 0, "low": 0, "high": 0, "kind": "varsayım", "source": "https://..."},
             "price": {"value": 0, "kind": "ölçülmüş", "source": "https://..."}}}}}
```
Değerler kaynaklardan girilir; örnekteki sıfırlar yer tutucudur.

## İlk vaka: mısırda damla sulama (eksik `6eb8f8b6d6911011`)
Çukurova'da çiftçi ölçeğinde karık yerine yüzey damla sulama, hibesiz. Girdiler `config/scenario_assumptions.json` içinde, her biri kaynak ve not taşır. Hesaplanan sonuç (2026 girdileriyle): yıllık net fayda ≈ 1.754 TL/da, NBD ≈ −7.565 TL/da; Monte Carlo'da NBD'nin pozitif olduğu senaryo yok. En etkili girdi kurulum maliyeti. Yorum: hibe (%50'ye kadar) ve su/işçilik tasarrufu kaynaklı girilmeden damla sulama tek başına çiftçiye kazanç göstermiyor; Adana'da düşük benimsemenin olası açıklamalarından biri. Kurulum maliyeti ve fiyat birincil kaynakla (bayi teklifi, Adana TB bülteni) doğrulanmalı.
