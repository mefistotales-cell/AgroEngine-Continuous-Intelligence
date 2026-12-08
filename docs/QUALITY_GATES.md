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
- FAO ile ulusal kaynak (TÜİK, Bakanlık/TEPGE) uyuşması, grupta başka köken yoksa **aktarım tutarlılığı**dır (doğrulanmış sayısına girmez). FAO ulusal veriyi yeniden yayımladığı için buna "bağımsız ölçüm" denmez. Türkiye için bağımsız köken pratikte USDA PSD'dir (tolerans %5). Aynı kökenliler uyuşsa bile USDA toleransın dışındaysa kayıt **çelişkili**dir; nedeni (köken çifti, sapma, tolerans) yazılır.
- USDA verimi hasat alanı verimidir. FAOSTAT QCL element 5412 de üretim / hasat alanıdır; ikisi kıyaslanır. Alan türü yazılmayan verim (TEPGE "üretim / alan") bu gruba girmez. USDA hasat edilen alan, hazinede hasat alanı serisi yoksa TÜİK ekilen alanıyla kıyaslanmaz (`karşılaştırılamaz (tanım farkı)`). TÜİK SDMX'te bitkisel hasat alanı serisi yoktur. 81 il MEDAS tahıl hasat alanı gelince kıyas o seri iledir (`medas_harvest`). PSD dosyasında tahmin işareti yoktur (Month son güncelleme ayıdır).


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
  - Aynı grubun aynı illerle ve çakışan yıllarla yeni sürümü, eskisinin değerlerinin yerine geçer; yılları çakışmayan dosyalar (ör. 2004–2006 ve 2007–2009) birlikte kalır.
- **Değerler:** Boş hücre alınmaz. Sıfır alınır (o yıl üretim yok).
- **Ürün anahtarları:** Yalnız tam adla atanır; silaj, yeşilot ve hasıl ayrı ürünlerdir.

## TÜİK: projenin birinci resmî kaynağı (karar, 8 Aralık 2026)

Erişilebilen bütün TÜİK yolları kullanılır. Hepsinde yalnız sayı ve atıf saklanır, yayın yoktur:
1. **SDMX veri servisi** (`app/tuik_sdmx.py`, sunucuda, kullanıcının API anahtarıyla).
   - Yapılandırmadaki akışlar: girdi fiyat endeksi, tarım işçisi ücretleri, üretici fiyatları, süt.
   - Ayrıca tarımla ilgili bütün erişilebilir akışlar her döngüde otomatik bulunur (`discover`, en çok 40).
   - İstekler arası en az 12,5 sn beklenir. Değişmeyen akış yeniden ayrıştırılmaz. Son 72 saatte değişen akış pakette taşınır.
   - Hazinede `tuik_observations` tablosuna yazılır. Bunlar fiyat, ücret ve endeks serileridir; doğrulanmış sayıya katılmaz.
2. **Veri portalı istatistiksel tabloları** (`app/official_tables.py import`; bitkisel üretim, Türkiye geneli).
   - Serviste olmayan tablolar editör tarafından portaldan indirilir.
   - FAO ile çapraz doğrulamaya girer ("aktarım tutarlılığı").
3. **MEDAS il tabloları** (`import-medas`; Adana, Hatay, Mersin).
   - Editör ayda bir indirir; `medas-monthly.yml` hatırlatma issue'su açar.
   - MEDAS'a otomatik bağlanılmaz, çünkü robots.txt 503 döndürüyor; bu, RFC 9309'a göre "tümü yasak" demektir.

Eski sayfa okuyucusu (`app/comparison/tuik.py`) kaldırıldı. Portal sayfaları tablo içermiyor; portalın oturum isteyen iç arayüzü kullanılmaz.

