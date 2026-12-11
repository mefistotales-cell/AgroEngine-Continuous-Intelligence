# Akademik paket (V2 §19), 11 Aralık 2026

Bu belge AgroEngine'i bir araştırma altyapısı olarak tanıtır. Akademik başvuru, makale ya da ortaklık görüşmesi için başlangıç dosyasıdır.

**Dürüstlük notu.**
- Gerçekleşmiş bir üniversite iş birliği, kurum protokolü, hibe ya da proje desteği **yoktur**.
- Aşağıda adı geçen destek programları (TÜBİTAK 1507, TKDK) yalnız **başvurulabilecek aday** programlardır; hiçbirine başvuru yapılmadı.
- Saha denemesi yapılmadı; saha bölümündekiler tasarımdır.
- Sayılar 11 Aralık 2026 ölçümleridir. Kaynakları belirtilmiştir.

## 1. Vizyon
Türkiye tarımı için sürekli çalışan, kaynağı izlenebilir bir karar destek araştırma altyapısı. Altyapı şunları yapar:
- dünyadaki gelişmeyi Türkiye'deki durumla karşılaştırır;
- eksik bilgiyi kayıt altına alır;
- ürün maliyetini yalnız kaynaklı veriyle hesaplar.

Yeterli veri yoksa sonuç üretmez; neyin eksik olduğunu yazar.

## 2. Mimari
Mimari 11 katmandan oluşur (`docs/MOTOR_ENVANTERI.md`, #296):
1. kaynak keşfi
2. veri toplama
3. temizleme ve doğrulama
4. ortak bilgi hazinesi
5. uzman araştırma motorları
6. ortak orchestrator
7. yapay zekâ analiz katmanı
8. Türkiye uyarlaması
9. ekonomik hesap
10. raporlama
11. saha doğrulaması ve geri bildirim

Envanter koddan üretilir; 115 uygulama modülü bu katmanlara eşlenmiştir.

**Çalıştığı yerler.**
- GitHub Actions: kaynak alımı, sağlık denetimi, yedek, test.
- 4 GB bellekli sunucu: araştırma döngüsü, döngü arası medyan 2,7 saat.

Tek yazar kuralı geçerlidir: ajanlar `data` dalına yazmaz.

## 3. Teknolojiler
- **Dil ve depolama:** Python 3.11; DuckDB arşivleri; Parquet + manifest taşıma ve doğrulama (`app/hazine_store.py`, #297).
- **Arama:** SearXNG.
- **Belge işleme:** Scrapy/Trafilatura ile içerik alımı; Docling ile PDF tablosu.
- **Kavram eşleştirme:** AGROVOC (FAO).
- **İklim:** AgERA5, ERA5-Land, CHIRPS v3, NASA POWER (model türevi), MGM rapor değerleri.
- **Resmî istatistik:** TÜİK (MEDAS, SDMX Web Servisi).
- **Yapay zekâ:** ücretsiz katmanlar (Groq, OpenRouter) ve sıfır harcama denetimi. Ücretli yedek olarak DeepSeek, bakiye sınırıyla (#309). Claude yalnız son bağımsız denetimde, bütçeyle.

## 4. Bilgi hazineleri (ölçülmüş)
`data` dalı `ad448a7`, 10 Aralık:

| Arşiv | Satır |
|---|---|
| research | 650.510 |
| consistency | 326.353 |
| tuik | 178.542 |

- Parquet'e taşıma her üç arşivde 0 fark verdi (#297).
- Seçilmiş tablolar (`6c0de65`, 11 Aralık): bilgi kaydı 6.294, kaynak sürümü 4.073, hayvancılık kaydı 30.460, maliyet gözlemi 2.565, gösterge gözlemi 2.716.
- Kayıt üst veri kapsamı (1,16 milyon satır): kimlik %100, dönem %93,4, kaynak %18,8, lisans %2,6. Son ikisi zayıf noktadır.

## 5. Araştırma yöntemi
Tek bir soru 13 adımda yürütülür (`app/arastirma_yurutucu.py`, #299):
- çerçeve
- eşleştirme
- hazine taraması
- eksikler
- uzman motorlar
- kaynak izlenebilirliği (SHA-256)
- bilimsel kanıt
- Türkiye uyarlaması
- ekonomi
- alternatifler
- rapor
- belirsizlik
- hafıza adayları

**Kanıt kuralları.**
- Künye bulunması bulgunun doğrulandığı anlamına gelmez.
- Birbirine atıf yapan çalışmalar bağımsız sayılmaz.
- Yapay zekâ çıktısı kaynak verisinden ayrı saklanır.
- Model türevi iklim verisi ölçüm sayılmaz.

## 6. Ekonomik yöntem
Maliyet şöyle hesaplanır (`app/agroengine_hesap.py`): Σ(kaynaklı girdi fiyatı × kaynaklı kullanım miktarı), 7 kalem.

Kurallar:
- Eksik kalem sıfır sayılmaz.
- Yabancı maliyet Türkiye maliyeti yerine kullanılmaz.
- Tarihsel fiyat güncel sayılmaz.

Brüt marj ve başabaş yalnız üç şey birlikte varsa hesaplanır: tam maliyet, kg/da verim, TL/kg fiyat. Brüt gelir ayrı verilir ve marj değildir (#308).

## 7. Gerçek prototip sonuçları
Kaynak: `docs/PROTOTIPLER.md`, #300 ve #308. Üç prototipte de 13/13 adım tamamlandı.

| | Sonuç |
|---|---|
| A — Çukurova mısır | Brüt gelir Adana 12.774–16.690, Mersin 13.615–17.788 TL/da (TÜİK ulusal fiyat 14,45 TL/kg × MEDAS verimi). 7 maliyet kalemi eksik olduğu için marj yok. |
| B — Süt | Çiğ süt 25,83 TL/kg (2026-10). THI: aylık öğle yaklaşımında 81 ilin tepe medyanı 77,1; NASA günlük ortalama, 17 ova hücresi, medyan 79,6. Süt/yem paritesi farklı taban nedeniyle hesaplanmadı. |
| C — Çukurova narenciye | Fiyatlar var. Verim kg/ağaç olduğu ve ağaç/da kaynağı olmadığı için gelir yok. Çok yıllık kuruluş/işletme ayrımı editör kararı bekliyor. |

Ortak sonuç: üç soruda da maliyet azaltma önerisi **üretilmedi**. Eksik olanlar:
- girdi kullanım miktarı;
- yerel işlem fiyatı;
- tam metni okunmuş bilimsel bulgu.

## 8. Test ve başarım raporları (ölçülmüş)
- **Testler:** ana dal + açık PR'lar birlikte 1.343 test geçiyor (11 Aralık). Lint temiz.
- **Yapay zekâ görev testi** (`docs/YZ_KALITE.md`, #298):
  - 47/56 başarılı çağrı (%84);
  - desteksiz iddia 0/12;
  - iki ücretsiz model 7/7.
- **Sunucu:** 34 döngünün 33'ü "ok". Yük 0,09; boş bellek 3.037/3.915 MB.
- **Hazine taşıma:** yazma 3,4–7,5 sn, tepe bellek 442–554 MB, 153,6 MB → 12 MB Parquet.
- **Sistem paneli:** 15 gösterge (#305).

## 9. Sınırlılıklar
- **İklim verisi:**
  - AgERA5 il yıllığı il ağırlık merkezindeki tek hücredir; Mersin'de hücre Toroslara düşer.
  - NASA POWER 0,5° hücredir; Mersin kıyı istasyonu 1.332 m'lik hücreye düşer.
  - Tarım alanı ağırlıklı sıcaklık ve don serisi yoktur.
- **Fiyat:** TÜİK fiyatı Türkiye geneli aylık üretici fiyatıdır, il fiyatı değildir. Lisans alanı boş geldi, `kanit_gerekli`.
- **Bilimsel kanıt:** Kayıtların çoğunda bulgu metni okunmamıştır. 500 makalelik sınama Europe PMC erişim hatası (HTTP 503) nedeniyle yapılamadı.
- **Kaynak erişimi:** 168 kaynağın 119'u çalışıyor. `source-intake` son 10 çalışmanın 1'inde başarılı oldu (10–11 Aralık).
- **Pilot:** 30 günlük işletme pilotu başlamadı (`docs/PILOT_30_GUN.md`, #311).

## 10. Saha denemesi tasarımları (gerçekleşmemiş)
`datasets/agtech/projects.json` 10 düşük maliyetli pilot tasarımı içerir. Örnekler:
- yerel kalibrasyonlu nem istasyonu (Tarsus);
- yabancı ot haritalama kamerası (Adana);
- ahır içi sıcaklık-nem uyarısı (Adana);
- soğuk depo sıcaklık kaydedici (Mersin);
- parsel maliyet defteri (Tarsus).

Her tasarımda şunlar tanımlıdır: sorun, düzenek, malzeme listesi, bakım, başarı ölçütü, risk.

Yatırım tutarı (`capex_TRY`) **boştur**: fiyat kanıtı yok. "Destek" alanındaki TÜBİTAK 1507 ve TKDK yalnız aday programdır; başvuru yapılmadı. Bu tasarımlar uygulanmış sayılmaz.

## 11. Araştırma önerileri
Bilgi hazinesinde 88 eksik kayıtlı (`docs/BILGI_HAZINESI_EKSIKLERI.md`). Bunlardan öne çıkan, prototipleri koşulsuz sonuca götürecek araştırma konuları:
1. Çukurova mısır ve narenciyede girdi kullanım miktarları: üretici anketi ya da kaynaklı maliyet çizelgesi.
2. Narenciyede dekar başına ağaç sayısı ile kuruluş ve işletme maliyeti ayrımı.
3. Tarım alanı ağırlıklı günlük sıcaklık ve nem. ERA5-Land saatlik verisi 2015-01 ile 2022-08 arasında mevcut (#260); MGM istasyonuyla doğrulama gerekir.
4. Süt sığırında günlük THI ile verim ilişkisi. Türe ve ırka göre eşik yazımı uzman doğrulaması ister.
5. Bilimsel kayıtların tam metin incelemesi ve uzman etiketi.

Bunlar önerilen araştırma konularıdır; finansmanı ya da ortağı yoktur.
