# Öncelikli geliştirme planı

Editörün 14.12 yönlendirmesi: yeni özellik eklemeden önce dört iş tamamlanacak — sistemin bütünleşik çalışması, bilimsel güvenilirlik ve süreklilik.

Bu plan yalnız mevcut modüllerdeki hataları ele alır. Yeni motor yoktur. Her madde ayrı dalda yürütülmeli ve regresyon testi içermeli.

## A. Bütünleşik çalışma ve süreklilik (önce)

1. **Sunucu kodunu main ile eşitle.**
   - Sunucu `6d6619d`'de; main `023fa29` (+11 commit: #434–#447).
   - Kurulum "Server bootstrap → deploy" ile yapılıyor; editörün "kur" onayı gerekir.
   - Kurulumdan sonra ilk döngüde doğrulanacaklar: `kuyruk_kesfi` adımı (#447), `tob_belge` yarıda kalan belge sayısı, bellek tepesi.
2. **Başarısız erişim hafızası.** 403 ve 401 veren adres, belirli bir süre yeniden istenmez. Hafızanın tam metin kaydına yanında tutulur. Test: ikinci çalıştırmada aynı adrese istek gitmemesi.
3. **Test dalındaki düzeltmelerin ayrı PR'larla main'e alınması.** Her biri ayrı PR olacak:
   - 429 devre kesici ve Retry-After,
   - birim deseni,
   - HTML temizliği,
   - başlıktan çalışma türü.
4. **Docling bellek sınırı.** Sunucuda belge başına tepe bellek `tob_belge` raporuna yazılıyor. Sınırın aşıldığı belgede (`yarida_kalan`) neden kaydedilmeli: bellek mi, süre mi. `MemoryMax=2G` değeri ancak ölçümden sonra değiştirilmeli.

## B. Bilimsel güvenilirlik

5. **Ön baskı ve dergi sürümü eşlemesi.** Başlık benzerliği ile yapılır; ön baskı ayrı sınıfta tutulur. Bulgu iki kez sayılmaz (D18-aday).
6. **Ülke görevlerinde ülke süzgeci.** OpenAlex kurum ülkesi süzgeci kullanılır. Ölçüt: hedef ülke bağının %50'yi geçmesi (D20-aday).
7. **"Birim yok" kuyruğu.**
   - Tablo başlığını birim aramasına ekle.
   - İstatistik ve yıl sütunlarını ayır (D21-aday).
   - Önce 100 kayıtlık etiketli örneklem, sonra değişiklik.
8. **Kontrol grubu denetimi.** Bulgu için açık kontrol grubu ya da referans koşulu aranır. Şimdilik bulgu sınıfını daraltmadan ayrı bir alan olarak eklenmeli.
9. **Kuyruk görevlerinin dil kapsamı.** Kuyruk yalnız `tr` diliyle çalışıyor; en azından `en` eklenmeli. Etkisi kuyruk görevi süresiyle birlikte ölçülmeli: bütçe.

## C. Ölçüm

10. **Bağımsız uzman etiketi.** Bütün kesinlik ve duyarlılık değerleri yapay zekâ etiketine dayanıyor. Bir ziraat mühendisinin 100 cümlelik örneklemi etiketlemesi, öğrenme kazancının gerçek ölçüsünü verir.
11. **Duyarlılık ölçümü.** Bulgu sınıfına girmeyen cümlelerden de rastgele örneklem etiketlenmeli.

## Yapılmayacaklar

Bunlar şimdilik yapılmayacak:

- yeni kaynak sağlayıcı,
- yeni motor,
- şekilden veri çıkarma,
- ücretli API anahtarı.

Semantic Scholar'ın anahtarsız kotası yetersiz. Bu, devre kesiciyle yönetilir; ücretli anahtar istenmez.
