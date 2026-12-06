# V9 D — Öneri kartları

`app/comparison/recommend.py`, `gaps-report.json` içindeki açık eksiklerden `recommendations.json` üretir. Her kart bir **taslaktır**; editör kanıtlarla tamamlar ve onaylar. Yayın yoktur.

Kart alanları: ne yapılmalı (`what`), kim yapmalı (`who`), maliyet aralığı ve beklenen fayda (düşük/orta/yüksek), riskler ve karşı görüşler, pilot (ürün, bölge, katılımcı, süre, başarı ölçütü), kanıt bağlantıları.

Kurallar:
- **Zayıf kanıt:** Tek alan adına dayanan eksikten öneri üretilmez. Kart "öneri için kanıt yetersiz" durumunu alır ve gereken kanıtı yazar.
- **Sayılar:** Maliyet ve fayda yalnızca editörün verdiği kaynaklı varsayımlarla hesaplanır: `{"cost", "share", "reduction": {"low", "mid", "high"}, "source": "https://..."}` → `policy.scenario`. Varsayım yoksa bu alanlar `belirlenmedi` kalır. Kaynaksız varsayım reddedilir.
- **Sorumlular ve eylem:** Konu ya da gösterge bazlı şablondan önerilir; editör somutlaştırır.
- **Pilot:** Çukurova ürünlerinde bölge "Çukurova (Adana, Mersin, Hatay, Osmaniye)" olarak önerilir. Katılımcı sayısı tahmin edilmez.
- **Risk listesi:** Her kartta aynı beş soru yer alır: iklim ve ölçek uyumu, küçük üreticinin erişimi, bakım ve altyapı, kazanan-kaybeden dağılımı, başka ülkelerdeki başarısızlık nedenleri.
