# Kayıt tanımı (aşamalı bilgi hazinesi ölçümleri için)

Karar: Mustafa, 9 Aralık 2026. Bu belge yalnızca "kayıt" sözcüğünün neyi kapsadığını tanımlar; kod, sayım betiği ya da yapılandırma değiştirmez.

Kapsam: aşamalı bilgi hazinesi genişletme talimatının (9 Aralık 2026) sayımları. Talimatın metni depoda ayrı bir dosya olarak yoktur; ilgili kaynak listesi `config/source_inventory.json` ve `docs/KAYNAK_ENVANTERI.md` içindedir. Talimatta adı geçen ölçümler: iklim, hayvancılık (en az 500 kayıt), teknoloji (en az 250 kayıt), izlenebilirlik (%100) ve mükerrer oranı (%1'in altında).

## 1. Kayıt nedir

Bir **kayıt**, `config/source_inventory.json` içindeki tek bir kaynaktan gelen tek bir ölçümdür.

Her kayıt şu alanları taşır:

| Alan | Açıklama |
|---|---|
| il (ya da ülke) | Ölçümün coğrafyası. İl adları 6. bölümdeki yazımla. |
| ürün/tür ya da konu | Ölçümün neye ait olduğu (ör. pamuk, süt sığırı, don günü). |
| dönem | Yıl, ya da yıl + ay. |
| gösterge | Ölçülen büyüklük (ör. üretim, sıcaklık ortalaması). |
| değer | Kaynakta yazan sayı ya da bilgi. |
| birim | Değerin birimi. |
| kaynak id | `config/source_inventory.json` içindeki `id` (ör. `copernicus-agera5`, `tuik`). |
| erişim tarihi | Kaynağın okunduğu gün. |
| ham dosya izi | Ham dosyanın depodaki yolu ya da adresi; varsa SHA-256 değeri. |

Alanları eksik olan satır kayıt sayılmaz; eksik alan tahminle doldurulmaz.

## 2. Tekillik anahtarı ve mükerrer

**Anahtar:** kaynak + il + ürün/tür + dönem + gösterge.

Aynı anahtarı taşıyan ikinci ve sonraki satırlar **mükerrerdir** ve sayılmaz. Aynı anahtarda farklı değerler varsa ne yapılacağı bu kararda yazılı değildir; editör kararı gerekir.

Mükerrer oranı hedefi %1'in altıdır. Oranın paydasının (tekilleştirmeden önceki bütün satırlar mı, tekil kayıtlar mı) nasıl alınacağı bu kararda yazılı değildir.

## 3. Kayıt sayılmayanlar

- **Türetilmiş ya da tahmini değerler:** AgroEngine hesabı sonuçları, endekslenmiş fiyatlar ve benzeri hesap ürünleri. Bunlar "türetilmiş / tahmin" etiketiyle ayrı tutulur, yalnız iç analizde kalır ve sitede görünmez (bkz. `docs/COST_OPEN_SOURCES.md`, editör kararı 2026-12-09).
- **Üst veri ve kaynak adresleri:** kaynağın kendisi, ana sayfası, haber akışı ya da envanter satırı kayıt değildir. Envanterdeki 34 kaynak, 34 kayıt demek değildir.
- **Değeri olmayan satırlar.**
- **Haber başlıkları ve arama sonuçları:** Madde 10 sayımında bunlar zaten "sinyal" olarak ayrı tutulur ve 5.000 hedefine sayılmaz (`docs/OLCUM_MADDE10.md`, bölüm 6).

## 4. İklim

- İklim kaydı **il × yıl × gösterge** düzeyinde sayılır; aylık tabloda **il × ay × gösterge**.
- Günlük satırlar ham dosyada kalır ve sayılmaz.
- Her iklim kaydı **kaynak türünü** taşır (`kaynak_turu`): `istasyon_olcumu` (MGM) ile `model_yeniden_analiz_turevi` (NASA POWER, ERA5/AgERA5) ayrı tutulur. İki tür aynı olayı gösterse de bağımsızlık değerlendirmesi farklıdır.

### İklim ve katı G3

İklim verisi katı G3 için **ikinci kaynak (K1) değildir**: sıcaklık, don günü ve yağış, üretimden farklı bir büyüklüğü ölçer. İklimin rolü **nedensellik kanıtı** tarafındadır. Örneğin "Malatya'da Nisan 2025'te şu kadar don günü oldu" gibi ölçülmüş bir değer, bir grubun "açıklandı" sayılması için G3'e ek olarak aranan nedensellik kanıtını destekler.

G3'ün ikinci kaynağı üretimin kendisini ölçmelidir: TARSİM hasar kayıtları, il müdürlüklerinin hasar tespitleri, TMO ve birliklerin alım verileri gibi. İklim kayıtları bu yüzden iklim katmanının kendi sayımına girer, G3 sayısına girmez.

## 5. Bilim ve teknoloji

Bilim ve teknoloji tarafında bir **kayıt**, tek bir yayın ya da teknoloji künyesidir. Sayılması için:

- kalıcı bir bağlantısı olmalı: DOI ya da değişmeyen bir adres;
- künye alanları tam olmalı.

"Tam künye"nin hangi alanları kapsadığı bu kararda tek tek sayılmadı. Depodaki `app/knowledge.py` içindeki zorunlu alanlar şunlardır: `research` için başlık, konu, bulgu, konum ve tasarım; `technology` için ad, açıklama, ülkeler ve aşama. `knowledge_entries` şeması `research` için başlık doğrulamasını (`title_verified`) zorunlu tutar; `sources` alanı zorunlu değildir, doluysa https bağlantısı olmalıdır. Yani depodaki şema kalıcı bağlantıyı her künye için zorunlu kılmaz.

Künye, yayının bulgusunun doğru olduğunu göstermez; yalnızca yayının var olduğunu ve izlenebildiğini gösterir.

## 6. İl adları

İl adları depodaki mevcut yazımla kullanılır: MEDAS (`datasets/official/medas_il.csv.gz`) ve zirai don (`config/zirai_don_2025.json`) kayıtlarındaki yazım, Türkçe harfler dahil (ör. Hakkari, Kırıkkale, Şanlıurfa, Diyarbakır). Böylece iklim kayıtları sıçramalar ve don adaylarıyla il, yıl ve ay anahtarından kendiliğinden bağlanır.

## 7. İzlenebilirlik

Bir kayıt, ham dosyasına kadar izlenebiliyorsa (yol ya da adres ve varsa SHA-256) izlenebilir sayılır. İzlenebilirlik = izlenebilir kayıt sayısı / sayılan kayıt sayısı. Hedef: %100. Ham dosyası depoda olmayan ya da erişilemeyen kayıt "izlenemedi" diye ayrı yazılır; izlenebilir sayılmaz.

## 8. Depodaki mevcut sayımlarla farklar

Bu belge kodu değiştirmez. Aşağıdaki farklar, sayım kodu bu tanıma uyarlanırken ele alınmalıdır; uyarlama ayrı bir PR ve editör kararı ister.

1. **Mükerrer anahtarı, Madde 10 denetimi** (`app/target_progress.py`, `audit_duplicates`; `docs/OLCUM_MADDE10.md`, bölüm 2): sayısal kayıtlarda anahtar ölçü, konu, bölge, dönem, **değer ve birim**; maliyette ürün, etiket, bölge, dönem, değer ve birimdir. **Kaynak anahtarda yoktur**, değer ise vardır. Sonuç: aynı ölçüyü aynı değerle veren iki ayrı kaynak Madde 10'da tek kayıt sayılır; bu tanımda kaynak farklı olduğu için iki kayıttır. Aynı kaynaktan aynı anahtarda farklı değer gelirse Madde 10 ikisini ayrı sayar; bu tanımda mükerrerdir (çelişki olarak işaretlenir).
2. **Mükerrer oranı metriği** (`app/target_progress.py`, `duplicate_rate`): yalnızca `knowledge_entries` tablosunda tür ve içerik özetine göre hesaplanır (doğrulama ve inceleme alanları hariç). Bu tanımın anahtarıyla (kaynak + il + ürün/tür + dönem + gösterge) aynı değildir.
3. **Gösterge gözlemleri** (`docs/INDICATORS.md`): `indicator_observations` kimliği gözlemin tamamının özetidir; değer, kaynak, dönem ya da yöntem değişirse yeni satır olur. Bu tanımda değer anahtarın parçası değildir.
4. **Bilimsel yayın ve teknoloji sayıları** (`app/target_progress.py`, `scientific_publications`, `technology_records`): `knowledge_entries` içinde `research` ve `technology` türündeki satırları sayar. Kalıcı bağlantı ve tam künye şartı aranmaz. Bu tanıma göre kalıcı bağlantısı olmayan künyeler sayılmamalıdır.
5. **İklim katmanı** (`ai/grok/iklim-katmani` dalı, #219, henüz `main`'de değil; `docs/IKLIM_KATMANI.md` ve `datasets/iklim/agera5_manifest.json` içindeki `kayit_kurali`): il × yıl × gösterge ve aylık düzey uyumludur; günlük satırlar sayılmaz. İki fark var:
   - İklim sayımı **kaynağı** anahtara yazmaz. Şimdilik tek kaynak (AgERA5) olduğu için sayı değişmez; NASA POWER eklenirse aynı il × yıl × gösterge iki kaynakta iki kayıt olur mu, karar gerekir.
   - İklim katmanı sabit eşikli türetilmiş göstergeleri (`gdd_taban10`, `tmax_ge35_gun`) tabloda tutar ama saymaz. Bu, 3. bölümdeki "türetilmiş değerler sayılmaz" kuralıyla uyumludur. Ancak günlük değerlerden toplanan don günü, yaz günü ve ortalama gibi göstergeler sayılıyor; bunların da "türetilmiş" sayılıp sayılmayacağı bu kararda açıkça yazılmadı. Editör netleştirmeli.
6. **İzlenebilirlik ve mükerrer hedefi:** Hedef takibinde (`config/targets.json`) `contract_compliance` "Kaynak gösterme (kanıt sözleşmesi uyumu)" adıyla %100 hedeflidir; ham dosyaya kadar izi (yol/adres + SHA-256) ölçüp ölçmediği bu belgede incelenmedi. Aynı dosyada `duplicate_rate` ("Mükerrer bilgi oranı") hedefi 7 Ocak 2027 için en çok %2'dir; aşamalı talimattaki %1'in altı hedefinden gevşektir.
7. **Katman hedefleri:** `config/targets.json` içinde hayvancılık için 500 kayıtlık ayrı bir hedef yoktur; teknoloji için `technology_records` 7 Mart 2027 hedefi 250'dir.

## 9. İlgili belgeler

- `docs/KAYNAK_ENVANTERI.md`: 34 kaynağın envanteri (kaynak id'leri buradan alınır).
- `docs/OLCUM_MADDE10.md`: aday kayıtların dört denetimi ve ilkelerle güncellenen sayım.
- `docs/TARGET_TRACKING.md`: hedef takibi metrikleri.
- `docs/COST_OPEN_SOURCES.md`: AgroEngine hesabı "türetilmiş / tahmin", iç analiz kararı.
