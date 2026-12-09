# Kayıt tanımı (aşamalı bilgi hazinesi ölçümleri için)

Karar: Mustafa, 9 Aralık 2026. Bu belge "kayıt" sözcüğünün neyi kapsadığını tanımlar. Sayım kodu bu tanıma uyarlandı (bölüm 8).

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

## 2. Tekillik anahtarı, mükerrer ve çelişkili kayıt

**Anahtar:** kaynak + il + ürün/tür + dönem + gösterge. **Değer ve birim anahtarın parçası değildir.**

- **Aynı anahtar, aynı değer:** ikinci ve sonraki satırlar **mükerrerdir**, sayılmaz.
- **Aynı anahtar, farklı değer** (karar 9 Aralık 2026): iki satır da saklanır, **"çelişkili"** işaretlenir, **tek kayıt** sayılır ve çelişki raporda listelenir (denetim raporunda `conflicts`, hedef raporunda örnekler). Çelişki yalnız sayısal kayıtlarda aranır; haber, yayın ve teknoloji kaydında değer olmadığı için tekrar salt mükerrerdir.
- **Kaynak** adres olarak gelirse kayıtlı alan adıdır (`www.fao.org` ve `data.fao.org` aynı kaynak, `fao.org`); ad olarak gelirse normalize addır. Aynı sayıyı iki ayrı kaynak yayımlıyorsa (ör. FAOSTAT ve TÜİK) iki kayıttır.

**Mükerrer oranı** = mükerrer satır ÷ gelen bütün satırlar (karar 9 Aralık 2026). Bütün kayıt tablolarında yeni anahtarla hesaplanır: `knowledge_entries` (haber, yayın, teknoloji), `indicator_verifications`, `indicator_observations`, `cost_observations`, `regional_statistics` (TÜİK MEDAS; ürün kimliği ürün kodudur), `open_data_records`. Anahtar tablo içinde değerlendirilir. Hedef: %1'in altı (`config/targets.json` içinde `percent_max` değer ≤ hedef olduğu için 0,99; ölçüm iki ondalığa yuvarlanır). `duplicate_rate` adı korunur; eski ölçü (yalnız `knowledge_entries`, tür + içerik özeti) süreklilik için `duplicate_rate_eski_yontem` adıyla durur.

## 3. Kayıt sayılmayanlar

- **Türetilmiş ya da tahmini değerler:** AgroEngine hesabı sonuçları, endekslenmiş fiyatlar ve benzeri hesap ürünleri. Bunlar "türetilmiş / tahmin" etiketiyle ayrı tutulur, yalnız iç analizde kalır ve sitede görünmez (bkz. `docs/COST_OPEN_SOURCES.md`, editör kararı 2026-12-09).
- **Üst veri ve kaynak adresleri:** kaynağın kendisi, ana sayfası, haber akışı ya da envanter satırı kayıt değildir. Envanterdeki 34 kaynak, 34 kayıt demek değildir.
- **Değeri olmayan satırlar.**
- **Motor çıktısı ve editör kararı bilgi kayıtları:** `source_reliability`, `institutional_gap`, `recommendation_outcome`, `editor_correction` türleri (ve `origin = system` kayıtlar) ölçüm değildir; mükerrer sayımına girmez.
- **Haber başlıkları ve arama sonuçları:** Madde 10 sayımında bunlar zaten "sinyal" olarak ayrı tutulur ve 5.000 hedefine sayılmaz (`docs/OLCUM_MADDE10.md`, bölüm 6).

## 4. İklim

- İklim kaydı **il × yıl × gösterge** düzeyinde sayılır; aylık tabloda **il × ay × gösterge**. Anahtara **kaynak** da girer: (kaynak, il, "iklim", dönem, gösterge). Dönem yıl ya da yıl-ay yazılır.
- Ölçülmüş günlük değerlerin toplulaştırması (don günü, ortalamalar, toplamlar) **kayıttır**. Sabit eşikli türetilmiş göstergeler (`gdd_taban10`, `tmax_ge35_gun`) tabloda durur ama **kayıt sayılmaz**. Değeri boş hücre kayıt değildir.
- Günlük satırlar ham dosyada kalır ve sayılmaz.
- Her iklim kaydı **kaynak türünü** taşır (`kaynak_turu`): `istasyon_olcumu` (MGM) ile `model_yeniden_analiz_turevi` (NASA POWER, ERA5/AgERA5) ayrı tutulur. İki tür aynı olayı gösterse de bağımsızlık değerlendirmesi farklıdır. Kaynak anahtarda olduğu için NASA POWER eklenirse aynı il × yıl × gösterge iki kaynakta iki kayıt olur.
- Kod: `app/iklim_katmani.py`, `kayit_anahtarlari`. Sayı: yıllık 10.692, aylık 128.304 (AgERA5, 12 gösterge).

### İklim ve katı G3

İklim verisi katı G3 için **ikinci kaynak (K1) değildir**: sıcaklık, don günü ve yağış, üretimden farklı bir büyüklüğü ölçer. İklimin rolü **nedensellik kanıtı** tarafındadır. Örneğin "Malatya'da Nisan 2025'te şu kadar don günü oldu" gibi ölçülmüş bir değer, bir grubun "açıklandı" sayılması için G3'e ek olarak aranan nedensellik kanıtını destekler.

G3'ün ikinci kaynağı üretimin kendisini ölçmelidir: TARSİM hasar kayıtları, il müdürlüklerinin hasar tespitleri, TMO ve birliklerin alım verileri gibi. İklim kayıtları bu yüzden iklim katmanının kendi sayımına girer, G3 sayısına girmez.

## 5. Bilim ve teknoloji

Bilim ve teknoloji tarafında bir **kayıt**, tek bir yayın ya da teknoloji künyesidir. Sayılması için:

- kalıcı bir bağlantısı olmalı: DOI ya da değişmeyen bir adres;
- künye alanları tam olmalı.

**Kalıcı bağlantı** (kod: `app/kayit.py`, `persistent_link`): DOI (`10.xxxx/...`, `doi` alanında ya da kaynak adresinde) ya da kararlı adres. Kararlı adres: https, kök olmayan yol, arama ya da liste sayfası değil (`/search`, `/arama`, `/browse`, `/rss`, `/feed`), `q`, `search`, `session`, `token` gibi parametre yok.

**Tam künye** (karar 9 Aralık 2026):

- Yayın (`research`): başlık, yıl (dört hane) ve atıf. Atıf, `citation` alanı ya da `authors` ile `venue` (ya da `journal`) birlikte doluysa tamdır.
- Teknoloji (`technology`): ad, açıklama, ülkeler ve aşama.

Kalıcı bağlantısı olmayan ya da künyesi eksik kayıt **"eksik künye"** olarak raporlanır ve sayılmaz; eksik alan adları nedenleriyle birlikte yazılır. Aynı anahtarın tekrarı mükerrerdir, ne sayılır ne eksik künye yazılır. Sayılan kayıtlar `scientific_publications` ve `technology_records` metrikleridir; eksikler `scientific_publications_eksik_kunye`, `technology_records_eksik_kunye` ve `eksik_kunye_nedenleri` alanlarındadır.

Künye, yayının bulgusunun doğru olduğunu göstermez; yalnızca yayının var olduğunu ve izlenebildiğini gösterir.

## 6. İl adları

İl adları depodaki mevcut yazımla kullanılır: MEDAS (`datasets/official/medas_il.csv.gz`) ve zirai don (`config/zirai_don_2025.json`) kayıtlarındaki yazım, Türkçe harfler dahil (ör. Hakkari, Kırıkkale, Şanlıurfa, Diyarbakır). Böylece iklim kayıtları sıçramalar ve don adaylarıyla il, yıl ve ay anahtarından kendiliğinden bağlanır.

## 7. İzlenebilirlik

Bir kayıt, ham dosyasına kadar izlenebiliyorsa (yol ya da adres ve varsa SHA-256) izlenebilir sayılır. İzlenebilirlik = izlenebilir kayıt sayısı / sayılan kayıt sayısı. Hedef: %100. Ham dosyası depoda olmayan ya da erişilemeyen kayıt "izlenemedi" diye ayrı yazılır; izlenebilir sayılmaz.

## 8. Depodaki mevcut sayımlarla farklar (9 Aralık 2026: düzeltildi)

Bu bölümde ilk yazımda saptanan farklar ve durumları yer alır. Düzeltmeler `app/target_progress.py`, `app/kayit.py` ve `app/iklim_katmani.py` içindedir; sınamalar `tests/test_kayit_tanimi.py` dosyasındadır.

| # | Fark | Durum |
|---|---|---|
| 1 | Madde 10 mükerrer anahtarı kaynağı içermiyor, değeri içeriyordu | **Düzeltildi.** `audit_duplicates` sayısal kayıtta anahtar olarak kaynak + il + ürün/tür + dönem + gösterge kullanır. Aynı anahtarda farklı değer "çelişkili" işaretlenir, tek kayıt sayılır, denetim raporunda listelenir. Haber, yayın ve arama sonucundaki eski anahtarlar (başlık, adres, içerik özeti) değişmedi. Sonuç: FAOSTAT'ın TÜİK'ten aktardığı sayılar (canlı arşivde 406 gösterge gözlemi) artık TÜİK kaydının mükerreri sayılmaz; ayrı kaynak oldukları için ayrı kayıttır. `docs/OLCUM_MADDE10.md` içindeki 9 Aralık sabahı sayıları eski anahtarla ölçülmüştü. |
| 2 | `duplicate_rate` yalnız `knowledge_entries` tablosunu ölçüyordu | **Düzeltildi.** Bütün kayıt tablolarında yeni anahtarla, mükerrer ÷ gelen satır. Eski ölçü `duplicate_rate_eski_yontem` adıyla durur. |
| 3 | `indicator_observations` kimliği gözlemin tamamının özeti (değer dahil) | **Depolama kimliği değişmedi** (sürümleme için gerekli: değer değişince yeni satır olur). Ölçüm ve mükerrer oranı artık yeni anahtarı kullanır; değer farkı çelişki olarak görünür. |
| 4 | Yayın ve teknoloji sayıları kalıcı bağlantı ve tam künye aramıyordu | **Düzeltildi.** Yalnız kalıcı bağlantılı ve tam künyeli kayıt sayılır; kalanı "eksik künye" (bölüm 5). |
| 5 | İklim sayımında kaynak yoktu | **Düzeltildi.** Kaynak anahtarın başında. Ölçülmüş günlük değerlerin toplulaştırması kayıttır; `gdd_taban10` ve `tmax_ge35_gun` kayıt değildir. |
| 6 | `duplicate_rate` hedefi %2, talimat %1'in altı | **Düzeltildi.** `config/targets.json`: 0,99. `VISION_AND_TARGETS.md` içindeki özgün %2 ifadesine dokunulmadı. |
| 7 | Hayvancılık için 500 kayıtlık hedef yoktu | **Düzeltildi.** `livestock_records`, 500, 7 Mart 2027. Talimatın metni depoda olmadığı için tarih 7 Mart 2027 kilometre taşından alındı (hedefin notunda yazılı). Teknoloji 250 (7 Mart 2027) ve fizibilite çalışması 25 (7 Haziran 2027) hedefleri zaten vardı. |
| 8 | İzlenebilirlik (%100) | **Açık.** `contract_compliance` ("Kaynak gösterme") hedefi var; ham dosyaya kadar izi (yol/adres + SHA-256) ölçmüyor. Bu PR'ın kapsamı dışında. |

## 9. İlgili belgeler

- `docs/KAYNAK_ENVANTERI.md`: 34 kaynağın envanteri (kaynak id'leri buradan alınır).
- `docs/OLCUM_MADDE10.md`: aday kayıtların dört denetimi ve ilkelerle güncellenen sayım.
- `docs/IKLIM_KATMANI.md`: iklim katmanı ve kayıt sayımı.
- `docs/TARGET_TRACKING.md`: hedef takibi metrikleri.
- `docs/COST_OPEN_SOURCES.md`: AgroEngine hesabı "türetilmiş / tahmin", iç analiz kararı.
