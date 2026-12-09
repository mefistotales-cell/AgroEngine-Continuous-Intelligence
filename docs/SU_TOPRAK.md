# Su ve toprak katmanı

Devir talimatı d.5: iklim katmanının devamı. Su ve toprak göstergeleri iklimle aynı kayıt tanımıyla sayılır (`docs/KAYIT_TANIMI.md`). Bu katman **nedensellik kanıtıdır**: üretimi ölçmez, katı G3 adayı ya da ikinci kaynak (K1) değildir (`config/su_toprak.json` `kanit_rolu`, şema bunu kilitler).

## Durum (9 Aralık 2026)

Veri depoda (`datasets/su_toprak/`), çekim Grok, 9 Aralık 2026 14.10–14.31 TSİ (TÜİK tabloları editör tarafından tarayıcıdan); içe alma ve denetim `app/su_toprak.py`.

| Kaynak | Satır | Kayıt | Not |
|---|---|---|---|
| SoilGrids v2.0 (1000 m) | 3.888 (81 il × 8 özellik × 3 derinlik × 2 yöntem) | 1.944 | 108 boş tek hücre (Bitlis, Isparta, Karabük tüm katmanlarda; Antalya, Osmaniye bazılarında); il ortalamasında boş yok |
| AQUASTAT (Türkiye, 1961–2023) | 6.151 (160 gösterge) | 2.418 | E 2.280 ve I 1.451 satır sayılmadı; 2 boş değer |
| TÜİK Su ve Atıksu, il (4 tablo, 48 gösterge; 2020, 2022, 2024) | 11.664 (81 il × 48 × 3 yıl) | 12.708 (il ve Türkiye geneli birlikte) | Türkiye toplamı 144 satır düştü; tek yıllık 2024 dosyaları tüm yıllar dosyasıyla değiştirildi (2024 değerlerinin 3.888'i de aynı) |
| TÜİK belediye su ve atıksu göstergeleri, yalnız Türkiye geneli (1994–2024) | 1.083 | (yukarıda) | il kırılımı yok; il alanı `Türkiye` |
| TÜİK 2001 Genel Tarım Sayımı sulama tabloları 2.8 ve 2.9 (il, XLS) | 1.863 (81 il × 23) | 1.695 | "-" olan 168 hücre boş; yıl aşağıda |
| DSİ tablo 3.1 İllere göre işletmedeki taşkın koruma tesisleri (2013–2023) | 1.782 (81 il × 11 yıl × 2) | 1.781 | Su Kaynakları İstatistikleri 2023 bülteni (12.12.2024) içine gömülü Excel; il toplamı her yıl Türkiye satırına eşit (içe alma denetler) |
| **Toplam** | **26.431** | **20.546** | mükerrer 0, çelişkili 0, sorunlu satır 0 |

- Sayılan AQUASTAT kayıtları: A (resmî) 1.223, X (dış kurum) 1.195.
- Ham SoilGrids haritaları (24 katman, 3,9 GB) ve tam il sınırı dosyası depoda değil; listeleri ve SHA-256'ları `ek/ham_dosyalar_sha256.csv.gz`. 24 katmanın SHA-256'sı ISRIC'in kendi checksum dosyalarıyla uyuştu (çekim notu).
- Çekim notu ve kaynak ayrıntısı: `datasets/su_toprak/KAYNAKLAR.md`; çekim betiği: `datasets/su_toprak/ek/isle.py` (ağ kullanmaz, ham dosyalar gerekir).

### İçe almada yapılan düzeltmeler

- **Sulama tablolarının yılı: 2001.** Dosyada yıl yok. Türkiye satırı FAO'nun "TURKEY – Agricultural Census 2001 – Explanatory Notes" belgesindeki sayılarla birebir: 3.022.127 işletme, 1.295.676 sulama yapan işletme, 3.505.749 ha (dosyada 35.057.488 dekar). Sayımın referans dönemi Ekim 2000 – Eylül 2001. İçe alma bu üç sayıyı her çalıştırmada denetler; uyuşmazsa durur.
- Sulama XLS'lerinde "Afyon" adı MEDAS yazımı "Afyonkarahisar"a eşlendi (`SULAMA_IL_ESKI_AD`); "-" boş değer olarak kaldı. 2.8 ve 2.9'daki ortak üç sütun 81 ilde birebir aynı.
- **TÜİK değerleri ham CSV'lerden birebir alındı** (yalnız ondalık virgül noktaya çevrildi). Çekim betiğinin (`ek/tuik_isle.py`) çıktısıyla karşılaştırıldı: 3.888 değerin hepsi aynı. Gösterge adında tek fark: betik "Belediye Nitelik Su" boyutunun "Toplam" etiketini atıyordu (2 gösterge); burada etiket kalır. Ham dosya listesinde TÜİK dosya adlarındaki tırnaksız virgül düzeltildi; dört dosyanın SHA-256'sı ham dosyalarla uyuşuyor.
- **AQUASTAT değerleri ham dosyadan birebir alındı.** Çekim betiği değerleri 6 ondalığa yuvarlamıştı (1.102 değer değişmişti, en büyük göreli fark %0,02). Şimdi 6.151 değerin hepsi ham dosyayla aynı (sınandı).
- Kaynak kimlikleri envanterdeki kimliklere çevrildi: `isric-soilgrids-v2.0-1000m` → `soilgrids` (ürün adı manifestte), `fao-aquastat` → `aquastat`; AQUASTAT türü `kurumsal_derleme`.
- SoilGrids boş yılı `sabit`; AQUASTAT boş il alanı `Türkiye`.
- AQUASTAT'ta birimi boş ve açıklaması "No Measure" olan 8 gösterge (226 satır; ör. HDI, yağışlı/sulu verim oranı) `birimsiz` yazıldı.

## Editör kararları

- **AQUASTAT:** ticari kullanım olmayacak; CC BY-NC-SA 4.0 ile kullanılabilir. Türetilip yayımlanan her şey aynı lisansı ve FAO atfını taşır (9 Aralık 2026, 14.06).
- **Yöntem:** tek hücre ve il ortalaması yan yana tutulur (9 Aralık 2026, 14.08).
- **AQUASTAT işaretleri:** FAO'nun E (kendi tahmini) ve I (kendi doldurduğu) satırları tabloda kalır, kayıt sayılmaz (9 Aralık 2026, 14.27; `config/su_toprak.json` `sayilmayan_semboller`).
- **İl sınırı lisansı:** geoBoundaries TUR ADM1, CC BY-SA 2.0 (API `boundaryLicense`), kaynak OpenStreetMap (ODbL). `config/il_merkezleri.json`'daki "CC-BY 4.0 ya da ODbL" notu bu dosya için doğru değil; o not ayrıca düzeltilecek.

## Dosya düzeni (`datasets/su_toprak/`)

- Özet tablolar `.csv.gz`, uzun biçim; her satır bir il × dönem × gösterge × yöntem değeri.
- `manifest.json`: `dosyalar` listesi; her dosya için `dosya`, `kaynak_id`, `erisim_tarihi`, `lisans`, `robots`, `sha256`.
- Ham raster, GeoTIFF, zip ve büyük il sınırı dosyaları depoya girmez; SHA-256'ları manifestte durur.

Sütunlar: `il`, `yil`, `ay` (aylık veride), `gosterge`, `deger`, `birim`, `kaynak_id`, `kaynak_turu`, `yontem`, `erisim_tarihi`, `ham_dosya`, `sha256`, `lisans`.

- `il`: MEDAS yazımı (`datasets/official/medas_il.csv.gz`); ülke düzeyi veride `Türkiye`.
- `yil`: dört hane; zamana bağlı olmayan toprak haritasında `sabit`. Toprak derinliği gösterge adına girer (ör. `kil_0_5cm_yuzde`).
- `yontem`: `tek_hucre`, `il_ortalamasi` ya da `resmi_tablo` (TÜİK, AQUASTAT tabloları).
- `kaynak_turu` ve `lisans` kaynağın `config/su_toprak.json` kaydıyla aynı olmalı.
- Değer yoksa `deger` boş kalır; tahminle doldurulmaz.

## Sayım

Anahtar: (kaynak, il, `su_toprak`, dönem, gösterge).

- Boş değer ve sorunlu satır kayıt değildir; sorunlu satırlar nedenleriyle raporlanır.
- Aynı anahtar, aynı yöntem, aynı değer: mükerrer. Aynı anahtar, aynı yöntem, farklı değer: çelişkili (iki satır kalır, tek kayıt sayılır, raporda listelenir).
- **Öneri (editör onayı bekliyor):** aynı anahtarın tek hücre ve il ortalaması okumaları aynı ölçünün iki okumasıdır; **tek kayıt** sayılır, yöntem başına sayı ayrıca raporlanır. İkisini ayrı kayıt saymak kayıt sayısını yapay olarak ikiye katlar.
- AQUASTAT'ın Türkiye serileri TÜİK kökenlidir; TÜİK ile bağımsız kaynak sayılmaz.

## Komut

```bash
python -m app.su_toprak denetle                 # datasets/su_toprak/
python -m app.su_toprak denetle <dizin>         # başka dizin
python -m app.su_toprak ice-al <paket> [hedef]  # çekim paketini (ham/, cikti/) depo biçimine çevirir; değerlere dokunmaz
```

Çıkış kodu: 0 geçti ya da veri yok, 1 sorun var. Rapor JSON: gelen satır, sorunlu satır, boş değer, kayıt, mükerrer oranı, çelişkili kayıtlar, yöntem ve kaynak başına sayı, il kapsamı, manifest sorunları, okunamayan dosyalar.

## Açık işler

- TÜİK il tablolarında varsayılan görünümün bütün boyut kırılımlarını içerdiği doğrulanmadı.
- DSİ: `dsi.gov.tr` ve `istatistik.tarimorman.gov.tr` robots.txt otomatik erişimi kapatıyor; `cdniys.tarimorman.gov.tr` robots.txt okunamadı. Taranmaz; dosyaları editör elle indirir. Sulama il tabloları (il bazında sulama oranı, işletmeye açılan DSİ sulamaları, göletler, baraj doluluk) henüz yok. DSİ verisinin kullanım şartı (lisans) okunmadı.
- İl ortalaması CC BY-SA 2.0 sınırlarla hesaplandı. Ortalama değerlerin "benzer paylaşım" koşuluna girip girmediği doğrulanmadı; editör kararı.
- AgERA5 için il ortalaması (iklim katmanı) ayrı PR; il sınırı dosyası (geoBoundaries) gerekir, lisansı doğrulanmadı.
- Kayıtların `app/kayit.py` ve hedef raporuna (`app/target_progress.py`) bağlanması, veri girdikten sonra.
