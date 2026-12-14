# Nihai rapor

## Özet

20 görevin hepsi tarandı ve hepsi için 11 soruluk, yorumlu rapor yazıldı. **10 görev "tamamlandı", 10 görev "kısmi".** Kısmi görevler
başarılı gösterilmedi. Her birinin nedeni (saha ya da meta-analiz düzeyinde 3'ten az birimli bulgu) raporunda ve aşağıdaki tabloda yazılı.

- Tamamlandı: 01 Su kıtlığı, 03 Buğday, 04 Mısır sıcak stresi (ikinci turla), 07 Süt sığırı sıcak stres, 08 Buzağı, 09 Süt kalitesi sensörleri, 10 Yem bitkileri, 12 Arıtılmış su, 13 Agrivoltaik, 14 Yağmur suyu hasadı.
- Kısmi: 02 Narenciye, 05 Robotik yabancı ot, 06 Zirai don, 11 Mera, 15 Topraksız tarım, 16 Raf ömrü, 17 Mikroplastik, 18 Araştırma sistemleri, 19 Erken uyarı, 20 Buluş fırsatları.
  - 18 ve 20 nitel konulardır. "Tamamlandı" ölçütü bu görevler için uygun değil; bu bir ölçüt eksiğidir.
  - 15, 16 ve 17'de çok sayıda birimli bulgu var. Ancak bu bulgular laboratuvar, sera ya da depo denemelerinden geliyor; saha kanıtı az.

## Gerçek sayılar ve dürüstlük notları

- Ham aday 5.010, konuya uygun (ilgi denetiminden geçen) 1.459. Dışlanan yayınlar raporlarda sayıyla gösteriliyor.
- Bulgu 128: özetten 98, tam metinden 30. Birim, karşılaştırma ve soruyla ilişki içermeyen cümleler bulgu sayılmadı:
  zayıf bulgu 349, soruyla ilişkisiz 619, nitel 469 ve arka plan 33 cümle elendi. Bulgu sayısı otomatik sınıflamadır. Her bulgu
  doğrulama adayıdır; bilgi hazinesine yazılmadı.
- Saha ya da meta-analiz düzeyindeki bulgu sayısı 64.
- Tam metin okunan 39 yayın. Görev başına en fazla 2 tam metin okundu; bunun nedeni hız ve süre sınırı.
- Önceki 40 araştırmayla ortak DOI sayısı 4 (toplam 1.381 ilgili DOI içinde). Görevler arasında ortak DOI sayısı 3. Aynı yayın görev
  içinde iki kez sayılmadı.
- Üretici iddiası işaretli kayıt 0. Bu kapı geçti ama boş geçti: üretici sitesi taranmadı, yalnızca bilimsel yayın tarandı.
- Görev başına süre 99–223 sn. Tepe RAM 223,8 MB. Ölçüm bu oturumun kapsayıcısında yapıldı, Hetzner sunucusunda yapılmadı.
- Patent veri tabanları sorgulanmadı. 17 fırsat adayı var, ama doğrulanmış buluş fırsatı sayısı 0.

## Hatalar ve düzeltmeler (sistemin bu çalışmada öğrendikleri)

1. **D08 (etkin):** Birimi olmayan sayılı cümleler bulgu sayılıyordu. Bulgu sayısı 63'ten 49'a düştü; ikinci turla 128'e çıktı.
2. **D09 (etkin):** Görev 20'de teknoloji tarihi makalesi (Heron'un buhar türbini) ilgili sayıldı. Göreve özel dışlama eklendi.
   Dışlama listesi değiştiğinde eldeki adaylar da yeniden denetleniyor. Test eklendi.
3. **D10 (aday, editör onayı bekliyor):** Kore don denemesinde ana sonuç cümlesi ("These modifications reduced floral injury to
   17,8%…") konu terimi içermediği için "soruyla ilişkisiz" sayıldı. Rapora elle okunarak eklendi ve kaynağı gösterildi.
4. **Kişisel veri:** İki tam metin cümlesinde yazar e-postası vardı. Bunlar maskelendi ve kod artık e-postaları otomatik maskeliyor.
   İlk maske deseni "mAP@0.5" gibi metrikleri de sildi. Desen düzeltildi, test eklendi; görev 05'te üç cümlede metrik adı kayboldu
   ve bu cümlelerde işaretli. Not: Önceki ara commit'te (WIP) bu iki e-posta git geçmişinde duruyor. Force push yasak olduğu için
   geçmiş yeniden yazılmadı; birleştirmede squash önerilir.
5. **Bu çalıştırmanın ders adayları** (`DERS_ADAYLARI.json`): kaynak erişim hatası 21, tam metin okunamadı 12, zayıf kapsam 5,
   başlıkta tarım bağlamı yok 2.

## Sınırlar

- Türkiye uyarlaması kesin değildir. Bölge önerileri iklim ve üretim deseni yorumudur, saha denemesi gerektirir.
- DergiPark (robots kısıtı) ve AGRIS (bot engeli) zorlanmadı. Türkçe yayınların tam metni okunamadı; yalnızca künye ve özet kullanıldı.
- Maliyet motoru çalıştırılmadı (talimat gereği).
- #432 koduna dokunulmadı. Bu çalışma ayrı betiklerle yapıldı; motor kodu değişmedi.


## Kalite kapıları

| Kalite kapısı | Sonuç | Ayrıntı |
|---|---|---|
| Konu dışı yayın (ilgili listede dışlama terimi) | geçti | 0 başlık |
| DOI kanıt sayılmadı (kanıt = bulgu sınıfı cümle) | geçti | 128 bulgu |
| Özet ve tam metin ayrı sayıldı | geçti | özet 98, tam metin 30 |
| Soruyla ilişkisiz ve arka plan cümleleri bulgu sayılmadı | geçti | elenen cümle: zayıf bulgu 349, soruyla ilişkisiz 619, nitel 469, etkisiz/başarısız 32, arka plan 33 |
| Bulgularda birim kaydı | geçti | 128/128 bulguda birim |
| Başarısız/etkisiz sonuçlar raporlandı | geçti | 116 cümle |
| Aynı yayın görev içinde tekrar sayılmadı | geçti | 0 yinelenen DOI |
| Üretici iddiası işaretlendi | geçti | 0 kayıt |
| Türkiye uyarlaması öneri olarak etiketlendi | geçti | rapor 9. bölüm başlığı |

## Hedef ve gerçekleşen

| Hedef | Hedef değer | Gerçekleşen |
|---|---|---|
| Araştırma raporu | 20 | 20 |
| Taranan yayın adayı (ham) | 3000 | 5010 |
| Konuya uygun yayın (ilgi denetiminden geçen) | 500 | 1459 |
| İzinli tam metin | 30 | 39 |
| Doğrulanabilir bulgu (bulgu sınıfı, DOI/bağlantılı) | 100 | 128 |
| Gerçek saha uygulaması (saha/meta-analiz düzeyi bulgu) | 40 | 64 |
| Yeni teknoloji keşfi | 30 | 36 |
| Yeni güvenilir kaynak adayı | 20 | 40 |
| Ar-Ge proje önerisi | 15 | 17 |
| Bilimsel araştırma boşluğu | 20 | 60 |
