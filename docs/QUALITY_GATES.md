# Kalite kapıları (v8)

Her push ve PR'da `Core tests` iş akışı çalışır:

| Kapı | Ne yapar | Nerede |
|---|---|---|
| Ruff | Sözdizimi hataları ve pyflakes kuralları; mevcut borç (`F401`, `F403`, `F405`) geçici olarak hariç | `ruff.toml` |
| Testler | Tüm pytest testleri | `tests/` |
| Şema doğrulaması | `config/*.json` dosyaları `config/schemas/` şemalarına uymalı; etkin kaynakta RSS veya site haritası adresi zorunlu; `publish_enabled` yapılandırmayla açılamaz | `tests/test_config_schemas.py` |
| Test kapsamı | `app/` kapsam oranı %72 alt sınırının altına düşemez (6 Aralık 2026 ölçümü: %73) | `.github/workflows/test.yml` (`--cov-fail-under`) |
| Sabit sürümler | Tüm GitHub Actions adımları commit SHA'sına sabitli; geliştirme araçları `requirements-dev.txt` içinde sabit sürümlü | `.github/workflows/`, `requirements-dev.txt` |

Kurallar:
- Hariç tutulan ruff kuralları temizlendikçe `ignore` listesinden çıkarılır, listeye yeni kural eklenmez.
- Kapsam alt sınırı yalnızca yükseltilir.
- Yeni yapılandırma dosyası eklenirse şeması ve `CONFIGS` listesine kaydı aynı PR'da gelir.
- Action sürümü yükseltilirken yeni SHA ve sürüm yorumu birlikte güncellenir.

## Zamanlama güvencesi (7 Aralık 2026)
GitHub'ın ücretsiz zamanlayıcısı deneme haftasının ilk gecesinde bir kaynak okumasını atladı, birini 2,5 saat geciktirdi; sağlık denetimi hiç tetiklenmedi.
- Kaynak okuma her saat tetiklenir; `gate` işi `data` dalının son güncellemesine bakar, 3,5 saatten yeniyse okumayı atlar. Atlanan tetikleme en geç bir saatte telafi edilir; model kotası 4 saatlik düzende kalır.
- Sağlık denetimi her saat ve her kaynak okuma çalışması bitince (`workflow_run`) çalışır.

## Altın değerlendirme seti (`config/golden_set.json`, `scripts/golden_eval.py`)
Elle etiketlenmiş sabit örneklerle üç denetim ölçülür: konu sınıflandırma, tarım süzgeci (genel haber akışları), taslak denetimi (bölüm, atıf, kaynaksız ve hesaplanan sayı, DOI, SEO, "yeterli kanıt yok" notu). Model çağrılmaz, sonuç belirlenimcidir. Doğruluk bölüm eşiğinin altına düşerse test kırmızı olur (regresyon). Etiketler ilk sürümde Claude taslağıdır; editör yeni örnek ve düzeltme ekledikçe `label_by` güncellenir. Çalıştırma: `python scripts/golden_eval.py`.

## Çapraz doğrulamada dönem eşlemesi (8 Aralık 2026)

- TEPGE gibi kaynaklar pazarlama yılı ("2022/23"), FAO ve TÜİK hasat yılı ("2022") yazar. Yalnız **yıllık hasat ürünlerinde** (`config/cross_verify.json` → `harvest_year_crops`: buğday, mısır, arpa, pirinç, yulaf, çavdar, pamuk, ayçiçeği, soya, yerfıstığı, şeker pancarı, nohut, mercimek, kuru fasulye) ardışık iki yıllık "YYYY/YY", "YYYY/YYYY" ya da "YYYY-YY" dönemi ilk yıla (hasat yılı) eşlenir: "2023/24" → "2023".
- Eşlenmeyenler: çok yıllı aralık ("2019-2023"), ardışık olmayan yıllar, ay ya da çeyrek içeren dönem, belirsiz biçim ve izinli listede olmayan ürünler (ör. süt). Bunlar olduğu gibi kalır ve başka dönemle eşleşmez.
- Eşleme değeri değiştirmez. %1 tolerans ve "farklı yayıncı" kuralı aynıdır; tolerans dışı değer çelişkili olur.
- FAO ile ulusal kaynak (TÜİK, Bakanlık/TEPGE) uyuşması **aktarım tutarlılığı** olarak etiketlenir (`evidence_kind`). FAO ulusal veriyi yeniden yayımladığı için buna "bağımsız ölçüm" denmez.
- TÜİK toplayıcısı (`app/comparison/tuik.py`) yalnız `data.tuik.gov.tr`'den okur. robots.txt okunamazsa istek göndermez. Kaynak sayfa, tablo yeri, birim ve dönem olmayan değeri almaz. Ekilen alanla verim hesaplamaz.

## TÜİK erişimi ve resmî alternatifler (8 Aralık 2026)

- **TÜİK kapalı:** Sunucudan yapılan salt okur denemede `data.tuik.gov.tr` adresi `veriportali.tuik.gov.tr`'ye yönlendi.
  - robots.txt herkese izin veriyor.
  - Portal sayfaları tablo içermiyor; veri sonradan, ayrı servislerden yükleniyor.
  - Resmî SDMX servisi (`nsiws.tuik.gov.tr`) ve portal arayüzü oturum istiyor (401).
  - Hesap olmadan veri alınmaz ve giriş isteyen servisler denenmez. Toplayıcı `config/cross_verify.json` → `tuik.enabled: false` ile kapalı; istek göndermiyor.
- **İzinli resmî alternatifler:**
  - TEPGE Tarım Ürünleri Piyasaları raporlarındaki TÜİK kaynaklı verim tabloları (`config/pdf_sources.json`, `arastirma.tarimorman.gov.tr`).
  - FAOSTAT (2019–2024).
  - İkisinin uyuşması aktarım tutarlılığıdır, bağımsız ölçüm değil.
- **PDF değerlerinin çapraz doğrulamaya girmesi:** PDF'ten kaynak ve tablo yeriyle okunan değer, elle girilmiş gözlemle eşleşmese de (`aday`) ikinci yayıncıyla karşılaştırılır. Tahmin olarak işaretli dönem ("t", "*") karşılaştırılmaz.
- **Değişiklik kontrolü:** Rapor dosyaları koşullu istek ve SHA-256 ile denetlenir. Değişmeyen dosya yeniden işlenmez (`app/source_files.py`, `source_files` tablosu).

## TÜİK istatistiksel tabloları (editör indirir)

- **Kaynak:** TÜİK veri portalındaki Excel tabloları editör tarafından indirilir. `python -m app.official_tables import <dosyalar>` ile `config/official_tables.json`'a aktarılır ve PR ile gelir.
- **Saklanan:** Ham dosya depoya konmaz; yalnız sayı, atıf, tablo yeri ve dosya özeti saklanır.
- **Değişiklik kontrolü:** Aynı dosya yeniden verilirse hiçbir şey değişmez. Aynı tablonun (aynı sayfa kodu) yeni sürümü eskisinin yerine geçer.
- **Tablonun kaynak notu:** Not (ör. "Kaynak: Tarım ve Orman Bakanlığı") yöntem alanına yazılır.
- **Geçici değerler:** "*" geçici yıllar karşılaştırmaya girmez. "(r)" revize değerler alınır.
- **Verim:** Ekilen alanla verim hesaplanmaz, çünkü FAO hasat alanını kullanır. Karşılaştırma üretim miktarı üzerinden yapılır: FAOSTAT Türkiye üretimi (`crop_production`, ton).
- **Kanıt türü:** FAO Türkiye verisini ulusal kaynaktan aldığı için uyuşma **aktarım tutarlılığıdır**, bağımsız ölçüm değildir.

## TÜİK MEDAS il tabloları

- **Otomatik bağlantı yok:** 8 Aralık 2026'da sunucudan denendi; `biruni.tuik.gov.tr/robots.txt` 503 döndürdü. RFC 9309'a göre bu "tümü yasak" demektir. Uygulama ayrıca form ve oturumla çalışan etkileşimli bir arayüz. Bu yüzden MEDAS'a otomatik bağlanılmaz; editör sorguyu Excel olarak indirir.
- **Yeniden değerlendirme:** robots.txt açılır ve izin verirse otomatik bağlantı yeniden değerlendirilir.
- **İçe aktarma:** `python -m app.official_tables import-medas <dosyalar>` ile yapılır.
  - Aynı dosya yeniden verilirse hiçbir şey değişmez.
  - Aynı grubun aynı illerle yeni sürümü, eskisinin değerlerinin yerine geçer.
- **Değerler:** Boş hücre alınmaz. Sıfır alınır (o yıl üretim yok).
- **Ürün anahtarları:** Yalnız tam adla atanır; silaj, yeşilot ve hasıl ayrı ürünlerdir.

