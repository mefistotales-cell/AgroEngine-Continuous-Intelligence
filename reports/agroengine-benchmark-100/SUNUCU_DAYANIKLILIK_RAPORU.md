# Sunucu dayanıklılığı (sınav görevleri 81–90)

## Kurallar ve kaynaklar

- **Canlı sunucuda hiçbir deneme yapılmadı.** Kesinti, bellek taşması ve veri silme denemelerinin hepsi yerel geçici kopyalarda yapıldı.
- Sunucu bilgisi yalnız `data` dalındaki `archive/server-status.json` dosyasından okundu (05:42 eşitlemesi, 04:22 döngüsü).
- Sunucu günlükleri bu ortamdan okunamıyor.

## Sunucunun 14.12 durumu

| Ölçüt | Değer |
|---|---|
| Son döngü (04:22) | `degraded`; başarısız adım: `kuyruk_kesfi` |
| Son üç döngü | degraded, ok, degraded |
| Kod sürümü | `6d6619d` (#429) — main'in 10 commit gerisinde (bu rapor yazılırken) |
| Bellek | 3.915 MB toplam, 2.957 MB boş |
| Disk | 64 GB boş |
| Yük | 0,1 |
| Arama motorları | Brave ve Google CSE askıda (çok istek); DuckDuckGo CAPTCHA istiyor |
| Döngü servisi sınırı | `MemoryMax=2G`, `Nice=10` (`deploy/systemd/agroengine-cycle.service`) |

## Görevler

| No | Konu | Sonuç | Kanıt |
|---|---|---|---|
| 81 | Kuyruk hatasının kök nedeni | **Kısmi.** Olası neden aşağıda; sunucu günlüğü olmadan doğrulanmadı. Düzeltme #447 ile main'e girdi (023fa29); sunucuya henüz kurulmadı. | Yalıtılmış tek görev ölçümü; birim testi |
| 82 | 429 ve Retry-After | Sayı biçimi uygulanıyordu; HTTP tarih biçimi okunmuyordu. Kalıcı 429 veren host aynı çalıştırmada yeniden deneniyordu. Test dalında düzeltildi: `retry_after_sn` ve host başına devre kesici (+1 test). | `tests/test_multilingual_pilot.py` |
| 83 | Yedek yol (fallback) | Aşağıda | Çekim telemetrisi |
| 84 | Kaldığı yerden sürme | Kuyrukta kirası dolan görev yeni sahibe geçiyor; denenen kaynaklar korunuyor. `global_cozumler20` için kaldığı yerden devam yok. | `test_kira_dolunca_kaldigi_yerden_surer` |
| 85 | Motor yalıtımı | Bir görevin çökmesi diğerlerini durdurmadı; döngüde `step()` hatası zinciri kesmiyor. | Yapay hata denemesi |
| 86 | Docling bellek ve CPU | Belge başına tepe 1,85–2,05 GB, 22–89 sn | `DOCLING_KALITE_RAPORU.md` |
| 87 | 4 GB / 4 CPU uygunluğu | Kısmi: aşağıda | Ölçülen tepe ile kapasitenin karşılaştırması |
| 88 | Çift çalıştırma kilidi | İki süreç aynı kuyruktan 40 görev aldı: 18 + 22, ortak görev 0. | Eşzamanlılık denemesi |
| 89 | Yedekten geri yükleme | Geçici DuckDB'de 5 bozulma senaryosunun 5'i yakalandı; sağlam kopya geçti. | `scripts/backup_verify.py` |
| 90 | Telemetri tutarlılığı | Doğrulama nedenlerinin toplamı = 4.094; hücre düzeyi sayımlar etiketli kayıtlarla tutarlı. Tutarsızlık bulunmadı. | `server-status.json` |

### 81 — Kuyruk hatasının olası nedeni

**Gözlem:** `cycle.sh` adımı şöyle tanımlı:

```
step kuyruk_kesfi timeout 900 ... --en-cok 6 --butce-sn 600 -n 5 --metin-ust 3
```

`kuyruktan()` bütçeyi yalnız yeni görev almadan önce denetliyordu.

**Yalıtılmış ölçüm** (sunucunun parametreleriyle, tek görev, "buğdayda sarı pas"):

| Süre | CPU | Tepe bellek | 429 |
|---|---|---|---|
| 129,8 sn | 0,3 sn | 44 MB | yok |

**Sonuç:** Normal koşulda 6 görev bütçeye sığıyor. Ama 429 beklemeleri (her istekte en çok 2 × 30 sn) bir görevi 300 sn'nin üstüne çıkarırsa şu zincir oluşabilir:

1. Görev 600. saniyeden hemen önce başlar.
2. Adım 900. saniyede öldürülür.
3. Görevin kirası 60 dakika açık kalır.

**Düzeltme (#447):** Bu çalıştırmadaki en uzun görev süresi kalan bütçeye sığmıyorsa yeni görev alınmaz.

**Doğrulama yolu:** Kurulumdan sonraki ilk döngüde `kuyruk_kesfi` adımının durumu.

**Ek bulgu (düzeltilmedi):** Kuyruk görevi varsayılan olarak yalnız `tr` dilinde, 4 deneme yaptı. Global çekimin 8 dil kapsamı kuyruğa taşınmamış.

### 83 — Yedek yollar

- **Semantic Scholar:** Birinci çalıştırmada 20 denemenin 18'i HTTP 429 verdi. Çekim diğer dört sağlayıcıyla sürdü; görev başarısız olmadı.
- **Tam metin:**
  - Europe PMC PMC kopyası yoksa OpenAlex'in açık kopyası deneniyor.
  - 403 veren yayıncılarda (21 deneme) bir sonraki adaya geçiliyor.
- **D06 süre sınırı:** 5 görevde tam metin ve kurum ülkesi adımlarını atladı. Görev yine de kaydedildi; atlanan adımlar kayıtta yazılı.
- **Eksik:** 403 veren adres bir sonraki çalıştırmada yeniden deneniyor; başarısız erişimin hafızası yok (görev 7).

### 87 — 4 GB / 4 CPU

**Ölçümler:**

- Tek Docling süreci yerelde en çok 2.053 MB kullandı. Sunucunun bildirdiği tepe 2.368 MB.
- Döngü servisi `MemoryMax=2G` ile sınırlı.
- **Docling bu sınırın hemen altında ya da üstünde çalışıyor.** Sunucunun son çalıştırmasında belge işleme adımı 8 belgeden 2'sini yarıda bıraktı (`yarida_kalan: 2`). Bu, bellek sınırıyla da, 600 sn bütçesiyle de açıklanabilir; günlük olmadan ayrılamadı.

**Değerlendirme:**

- İki Docling süreci aynı anda çalışırsa sınırı kesin aşar. Kod Docling'i zaten sıralı çalıştırıyor.
- Araştırma motoru (görev başına 28–278 MB) ve kuyruk görevi (44 MB) bellek açısından sorun değil.
- Gerçek 2 GB'lık cgroup sınırıyla yerel deneme yapılmadı. Bu değerlendirme ölçülen tepe bellek ile sınırın karşılaştırmasıdır.

## Kritik veri kaybı

- 0. Hiçbir deneme canlı veriye dokunmadı.
- Yerel çekimlerin çıktıları yalnız sınav klasörüne ve depo dışındaki geçici klasörlere yazıldı.
