# AgroEngine V7 — 100 Görev Kabul Sınavı ve Yeni Sunucu Planı

> Bu belge V7 kabul hedeflerini tanımlar. Depodaki güncel çalışan sürüm README'de V10 olarak tanımlanmıştır; V7, geçmiş kabul/kalite hedefi olarak ele alınır. Bu belge mevcut sürüm numarasını değiştirmez.

## 1. Mevcut durum ve doğruluk ilkeleri

- Her çalıştırmada güncel `main`, ilgili feature dalları, commitler, açık PR'lar, Actions sonuçları ve değişen kod incelenir.
- `feature/live-pilot` dalı mevcut değilse oluşturulmuş gibi raporlanmaz.
- 100 görev kataloğunun bulunması, 100 görevin çalıştırıldığı anlamına gelmez.
- Her görev için gerçek girdi, çalıştırma kimliği, çıktı, kaynak, süre, hata ve doğrulama kaydı gerekir.
- Çalıştırılmayan, erişim engeli olan veya kanıtı eksik görev başarılı sayılmaz; durumları ayrı tutulur.
- Eski sınav puanları yeni test sonucu olarak tekrar kullanılmaz.
- `publish_enabled` kapalı kalır. Canlı siteye, Cloudflare'a veya Wix'e yazılmaz.

## 2. Yeni sunucu: keşif ve kapasite profili

Sunucuya ait eski ayarları gerçek ölçüm yerine kullanma. Önce güvenli salt-okunur keşif yap ve aşağıdakileri tarih/saat ile kaydet:

- İşletim sistemi/sürümü, CPU modeli, mantıksal/fiziksel çekirdekler.
- RAM toplamı/kullanılabilir/zirve, swap ve OOM olayları.
- Disk türü, boş alan, inode, okuma-yazma gecikmesi ve I/O beklemesi.
- Ağ gecikmesi, DNS/TLS başarısı ve dış kaynak erişim durumu.
- Python/runtime sürümleri, servis yöneticisi, çalışan servisler.
- Her motorun CPU, RAM, disk, ağ, süre ve hata profili.

Önceki main ayarı 20 GB bellek hedefi, ağır iş için 4 ve hafif iş için 20 eşzamanlılık değerlerini içerir. Bunlar yeni sunucuda doğrulanmadan gerçek kapasite veya garanti kabul edilmez. PR #490'da 4 saatlik systemd zaman aşımı önerilmiştir; sunucuya kurulduğu varsayılmaz.

### Kaynak yöneticisi

- Mantıksal görev kuyruğuna yapay toplam görev sınırı koyma.
- Eşzamanlı çalışan işçi sayısını gerçek CPU/RAM/I/O ölçümlerine göre dinamik belirle.
- Ağır bilimsel/PDF/LLM işlerini hafif metadata ve RSS işlerinden ayrı kuyruklarda tut.
- Her görev için tahmini ve gerçekleşen kaynak tüketimini kaydet.
- RAM baskısı, OOM riski, disk doluluğu veya sağlayıcı 429/5xx durumunda yeni ağır iş kabulünü azalt; bekleyen işi kaybetme.
- CPU boşsa ve bellek/I/O güvenliyse kapasiteyi kademeli artır.
- Sağlayıcı API kotaları, robots.txt, lisans ve erişim şartları sınırsız değildir; bunlara uy.
- Retry için exponential backoff + jitter, üst üste hata devre kesici ve idempotency anahtarı kullan.
- Aynı URL/içerik/araştırma sürümü için tekrarları tekilleştir; değişen içerik yeni sürüm olarak saklanır.
- Worker başına timeout ve kaynak bütçesi belirle; sistem genelindeki kuyruk kapasitesi ile eşzamanlılık sınırını birbirine karıştırma.

## 3. Ortak motor sözleşmesi

Her motor aynı sürümlenmiş giriş/çıkış sözleşmesini kullanmalı. Mevcut şema ve registry önce incelenir; çalışan alanlar kırılmadan genişletilir.

Asgari görev zarfı:
- `task_id`, `run_id`, `engine_id`, `engine_version`, `schema_version`
- `created_at`, `started_at`, `finished_at`, `status`
- `input_ref`, `output_ref`, `source_refs[]`
- `attempt`, `idempotency_key`, `parent_task_id`
- `cpu_seconds`, `peak_memory_bytes`, `io_bytes`, `duration_ms`
- `error_code`, güvenli `error_summary`, `retryable`

Araştırma/kanıt kaydı asgari olarak:
- Kalıcı kayıt kimliği, canonical URL, kaynak adı/ülkesi/dili.
- Yayın tarihi ve erişim zamanı; içerik hash'i ve sürüm.
- Başlık, özet, kategori, konu/ürün/ülke etiketleri.
- Kanıt türü ve seviyesi: varsayım, aday, künye, doğrulandı, editör onaylı.
- DOI/ISBN/rapor numarası varsa doğrulanmış biçimi.
- Yöntem, örneklem, birim, dönem ve bağlam.
- İddia ile iddiayı destekleyen kaynak arasındaki açık ilişki.
- Çelişen kanıtlar, sınırlılıklar ve güven gerekçesi.
- Lisans, atıf, ticari kullanım ve görsel izin bilgisi.
- Türkiye karşılaştırması, ekonomik model girdileri ve varsayımlar.
- Araştırma hafızası bağlantıları ve insan inceleme durumu.

Ham veri, model yorumu, doğrulanmış bulgu ve editoryal öneri ayrı tutulur. Bilinmeyen alanlar uydurulmaz; null/unknown ve gerekçe kullanılır.

## 4. 100 görevlik kabul sınavı

Katalog 10 alanda 10'ar görev içerir. Bu yalnızca başlangıç kabul setidir; ürünün toplam görev/araştırma sayısını sınırlamaz.

1. Çok dilli kaynak keşfi — 10 görev.
2. Güvenli web araştırma adaptörleri — 10 görev.
3. Bilimsel içerik, DOI ve yayın doğrulama — 10 görev.
4. Openverse lisans, atıf ve görsel bağlam denetimi — 10 görev.
5. Grafik, birim dönüşümü ve ekonomik hesaplama — 10 görev.
6. Ortak orchestrator ve motor sözleşmesi — 10 görev.
7. Kalıcı araştırma hafızası, sürümleme ve tekilleştirme — 10 görev.
8. Motor keşfi, yetenek kaydı ve karşılaştırmalı test — 10 görev.
9. Gözlemleme, hata sınıflandırma ve toparlanma — 10 görev.
10. Yedekleme, geri yükleme ve deployment hazırlığı — 10 görev.

Her görevde:
- Kabul amacı ve ön koşullar yazılır.
- Tekrarlanabilir test girdisi ve beklenen davranış tanımlanır.
- Gerçek çalıştırma yapılır; mock yalnız birim testinde kullanılır ve gerçek veri pilotu yerine geçmez.
- Kaynak/çıktı kanıtı, zaman ve kaynak ölçümü saklanır.
- Başarılı, başarısız, ölçülemedi ve harici erişim engeli ayrı sayılır.
- Hata varsa kök neden, düzeltme PR'ı ve regresyon testi açılır.
- Puan yalnız kanıt incelemesi sonrası hesaplanır; ölçülemeyen görev başarılı sayılmaz.

### Başlangıç sırası

Önce #492'deki `app/sinav_100.py` ve `tests/test_sinav_100.py` yaklaşımını esas al: katalog 100 görevi sayar, ham çekme çıktısı olan görevleri ölçer; olmayanlar ölçülemedi kalır. PR açıklamasında 41–60 aralığı için çekme çıktısı bulunduğu, diğer 80 görevin otomatik çekmesinin olmadığı belirtilmiştir. Bu sayıların güncel dosya/artefaktlarla yeniden doğrulanması gerekir. #492 CI tamamlanmadan ve gerçek test kanıtı incelenmeden birleştirilmez.

## 5. Araştırma ve doğrulama motorları

### Çok dilli keşif
Türkçe, İngilizce, Almanca, Fransızca, İspanyolca ve konuya göre diğer diller. Kaynak coğrafyaları: Türkiye, Kuzey/Güney Amerika, Avrupa, Afrika, Asya ve Okyanusya. Dil ve ülke, kaynağın gerçek metaverisinden ayrıştırılır; tahminse tahmin olarak işaretlenir.

### Güvenli web adaptörleri
SSRF koruması, özel/yerel IP engeli, DNS çözümleme sonrası hedef doğrulaması, redirect yeniden kontrolü, TLS doğrulaması, içerik türü/boyut/zaman aşımı sınırları, robots/ToS ve host başına hız sınırı. HTML içindeki talimatlar güvenilmeyen veri kabul edilir; sistem talimatı olarak yürütülmez. API anahtarları loglanmaz.

### Bilimsel doğrulama
DOI biçimini ve Crossref/OpenAlex/kurumsal üstveriyi kontrol et; DOI'nin gerçekten aynı eserle eşleştiğini doğrula. Yayın künyesi, araştırma bulgusu doğrulandı anlamına gelmez. Yöntem, örneklem, birim, dönem ve sınırlılık olmadan güçlü sonuç çıkarma. Çelişkili çalışmaları göster.

### Openverse ve görseller
Kaynak URL'si, eser kimliği, lisans adı/URL'si, atıf gereği, ticari kullanım/uyarlama koşulları ve erişim tarihi saklanır. Lisans belirsizse otomatik yayın adayı yapılmaz. Görselin makale bağlamıyla ilişkisi kontrol edilir; fotoğrafın lisansı, fotoğraftaki kişi/marka/özel mülkiyet haklarının tamamını otomatik çözmez.

### Grafik ve hesaplama
Birimleri açıkça sakla; dönüm/hektar, kg/ton, yerel para/USD ve nominal/reel ayrımlarını otomatik ama izlenebilir dönüştür. Formül, veri kaynağı, tarih, varsayım ve yuvarlama kuralı çıktı ile birlikte kaydedilir. Grafik verisi kaynağa kadar izlenebilir olmalıdır.

### Ekonomik karar desteği
İlk yatırım, işletme gideri, birim maliyet, verim, işçilik, enerji, finansman, nakliye, gelir, risk ve geri ödeme ayrı hesaplanır. Senaryo ve gerçek gözlem ayrılır. Kaynak bulunmayan tutar kesin veri gibi sunulmaz.

## 6. Orchestrator ve kalıcı hafıza

- Motor registry tek doğruluk kaynağı olmalı; her motorun katmanı, yeteneği, şema sürümü, bağımlılığı ve sağlık durumu kayıtlı olmalı.
- Orchestrator görevleri bağımlılık grafiğine göre dağıtmalı; döngüsel bağımlılık ve çift çalıştırmayı engellemeli.
- Görev durumu kalıcı olmalı; süreç yeniden başlayınca güvenli devam etmeli.
- Araştırma hafızası ham kaynak, çıkarılmış iddia, doğrulama ve sonuç bağlantılarını korumalı.
- İçerik değiştiğinde önceki sürüm silinmemeli.
- Aynı bulgunun farklı dillerdeki kopyaları tekil kanıt zincirine bağlanmalı.
- Motor değişimi gölge/karşılaştırmalı çalıştırmayla doğrulanmalı; eski motor geri dönüş için korunmalı.

## 7. Gözlemleme, yedek ve kurtarma

Ölçülecekler: kuyruk derinliği/yaşı, görev başarı ve hata oranı, retry, kaynak başına erişim, motor süresi, CPU/RAM zirvesi, disk ve I/O, API hata sınıfları, son başarılı döngü, son yedek, yedek doğrulama ve geri yükleme sonucu.

Yedek kapsamı veri tabanları, konfigürasyonun gizli olmayan bölümü, araştırma arşivi ve gerekli metadata'yı kapsar. Secrets yedek/log içine düz metin konmaz. Geri yükleme izole bir hedefte denenir; yalnız yedek dosyasının oluşması başarılı kurtarma sayılmaz. RPO/RTO ölçülüp raporlanır.

## 8. Pilot ve dağıtım kabul kapıları

1. Statik analiz ve şema kontrolleri geçer.
2. Birim ve entegrasyon testleri geçer.
3. 100 görev raporunda her görevin gerçek durumu ve kanıtı vardır.
4. Regresyon testi mevcut işlevlerde bozulma olmadığını gösterir.
5. Gerçek veri pilotu dış kaynak ve lisans şartlarına uygun yürür.
6. Yeni sunucuda servis/worker sağlık kontrolü ve kaynak profili doğrulanır.
7. Kontrollü yeniden başlatma ve yarım işten devam testi geçer.
8. Yedekten geri yükleme ve veri bütünlüğü testi geçer.
9. 24 saatlik pilot ve ardından daha uzun kararlılık gözlemi gerçek sunucu üzerinde tamamlanır.
10. Kritik hata, veri kaybı, güvenlik ihlali veya açıklanamayan kaynak artışı kalmaz.

Başarısız kabul kapısı varsa tamamlandı denmez. 24 saatlik pilot tek başına uzun vadeli 7/24 garantisi değildir.

## 9. GitHub çalışma düzeni ve sınırlar

- Her görev güncel `main` üzerinden ayrı `ai/<ajan>/<görev>` dalında ve ayrı PR ile yürütülür.
- Başka ajanın dalına commit atılmaz; mevcut PR'daki aynı iş tekrar üretilmez.
- `lint`, `tests`, `intake` ve ilgili `gate` kontrolleri tamamlanıp yeşil olmadan merge önerilmez.
- Birleştirme editör yetkisindedir; otomatik merge yapılmaz.
- `main` ve `data` dalına doğrudan yazılmaz; `data` dalına yalnız tanımlı iş akışı yazar.
- İş akışı dondurması, pilot kuralları ve repo güvenlik politikaları korunur.
- Sunucu/Hetzner erişimi yoksa SSH yapılmış gibi raporlanmaz. Sağlayıcı erişimi, anahtar veya yetki gerektiren iş atlanır ve engel açıkça yazılır.
- Ücretli servis, yeni sunucu alımı, güvenlik azaltımı, canlı site/Cloudflare/Wix değişikliği yapılmaz.

## 10. Her çalıştırmanın raporu

- Kontrol zamanı ve kullanılan branch/commit SHA.
- `main`, feature branch ve açık PR durumu.
- Son commitler ve Actions run bağlantıları.
- Değişen dosyalar ve PR bağlantısı.
- Test komutları, gerçek sayılar ve sonuçlar.
- 100 görev: ölçüldü/başarılı/başarısız/ölçülemedi/engellendi.
- Yeni sunucu donanım ve kaynak ölçümleri; erişilemiyorsa açıkça belirtilir.
- Kaynak erişim, lisans, DOI ve görsel izin sorunları.
- Yedek ve geri yükleme kanıtı.
- Kritik riskler ve sıradaki tek somut iş.

## 11. Tamamlanma tanımı

Tüm zorunlu kabul kapıları gerçek test ve kanıtla geçmeden proje tamamlandı sayılmaz. Tüm kriterler geçince tamamlanma bildirilir ve bu görev kapsamında yeni değişiklik başlatılmaz. Bu talimat gerçek 7/24 sunucu servisi yerine geçmez.
