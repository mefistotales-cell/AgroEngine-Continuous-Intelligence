# Bilimsel doğruluk (sınav görevleri 21–30)

**Bağımsız uzman etiketi yoktur.** Kesinlik ve duyarlılık değerleri yapay zekâ etiketlerine dayanır; kesin doğruluk ölçüsü değildir. Etiketleme örneklemleri, kural geliştirme örneklemlerinden ayrı tutuldu.

## 1. Önceki örneklemlerin güncel kodla yeniden ölçümü

### Görev 21: Sınav 50 örneklemi (709 aday)

Güncel kod: D01 motorlara bağlı, D06, hafıza, birim düzeltmesi.

| Kural seti | Konu dışı oranı | Yayın kesinliği | Bulgu duyarlılığı |
|---|---|---|---|
| K0 (öğrenme kapalı) | %43,0 | %24,0 | %100 |
| K1 (kalite katmanı) | %13,2 | %66,7 | %33,3 |
| K2 (etkin dersler) | %13,2 | %66,7 | %16,7 |

Değişmedi: birim düzeltmesi bu örneklemde fark yaratmadı. D08'in elediği 2 doğru bulgu ("g/unidad", "P<0,05") kural kararından kaynaklanıyor.

### Görev 22: Bağımsız D08 örneklemi (860 aday, 99 cümle, 35 olumlu)

| D08 durumu | Kesinlik | Duyarlılık | F1 |
|---|---|---|---|
| Kapalı | %35,4 | %100 | 0,522 |
| Açık | %41,2 | %80,0 | 0,544 |
| Açık + birim düzeltmesi | %41,4 | %82,9 | 0,552 |

Kesinlik az arttı, ama doğru bulguların %17'si hâlâ eleniyor (görev 17). Bunlar yalnız p değeri, "fold" ve "g/unidad" içeren cümleler.

## 2. Yeni sınav örneklemi (görev 41–60, birinci çalıştırma)

Bulgu sınıfına giren 32 cümlenin her biri tek tek değerlendirildi (`YENI_BILIMSEL_BULGULAR.json`).

| Ölçüt | Değer |
|---|---|
| Bulgu adayı | 32 (hedef ≥150: **karşılanmadı**) |
| Konuyla ilgili ölçülmüş bulgu (gevşek kesinlik) | 24 / 32 = **0,75** |
| Soruyu ülke koşuluyla birlikte tam yanıtlayan (katı kesinlik) | 16 / 32 = **0,50** |
| Yanlış pozitif örnekleri | Yöntem cümlesi (1); etki büyüklüğü olmayan doz cümlesi (2); betimsel emisyon karşılaştırması (2); hava etkisi (1); koşullu maliyet eşiği (1); belirsiz oran (1) |
| Ülke sorusunda başka ülkenin bulgusu | 8 (İsrail sorusunda 6, Avustralya sorusunda 2) |
| Aynı çalışmanın iki kez sayılması | 2 cümle (SSRN ön baskısı ve dergi sürümü) |
| DOI'siz | 3 |
| Ön baskı ya da hakemsiz | 4 |

**Duyarlılık bu örneklemde ölçülmedi.** Bulgu sınıfına girmeyen 500'ü aşkın cümle etiketlenmedi.

## 3. Doğruluk denetimleri

| Görev | Denetim | Sonuç |
|---|---|---|
| 24 | Sayı ve kaynak uyumu | 32/32 bulguda çıkarılan birimli sayılar cümlede birebir var; cümleler özetten doğrudan alıntı. 9 alıntı uzunluk sınırında kesik. |
| 25 | Ondalık ve yüzde | **Yeni hata:** HTML varlıkları (`&amp;nbsp;`, `&amp;#8722;`) ve `<p>` etiketleri 4 bulguyu bozuyor; eksi işareti kodlanmış birimler tanınmıyor. Test dalında düzeltildi (`cozum_kesfi.duz_metin`, +1 test). Binlik ayırıcılı sayılar hâlâ bölünüyor. |
| 26 | Birim ve koşul | Unicode eksi ("t ha−1"), önde yüzde ("%12,5") ve ppb tanınmıyordu; düzeltildi, test var. **Yeni hata:** başlığı derleme olan 19 yayının 8'i yanlış çalışma türüne atanmış, ikisi "saha denemesi" (kanıt düzeyi 2) olarak. Test dalında düzeltildi (+1 test). |
| 27 | Kontrol grubu | 32 bulgunun 13'ünde açık kontrol grubu var; 19'unda karşılaştırma yalnız göreli ya da belirsiz. Kural kontrol grubunun varlığını denetlemiyor. |
| 28 | Korelasyon ve nedensellik | Bulgular arasında korelasyon dili 0, nedensel fiil 1. Sistem korelasyonel cümleyi ayrı sınıflamıyor; örneklem bu ayrımı sınamaya yetmedi. Hipotez raporunda her iddia "etki" ve "ilişki" olarak ayrı etiketlendi. |
| 29 | Çelişkiler | "Etkisiz/başarısız" 3 cümle silinmeden korundu. Koruyucu tarımın yağışa göre ters yönlü etkisi aynı kaynakta iki cümle olarak tutuldu. Ön baskı ve dergi sürümü ayrılmadı (kural ihlali, düzeltilmedi). |
| 30 | Yetersiz kanıt | 20 görevin 8'inde ölçülmüş bulgu yok; "yetersiz kanıt" yazıldı, değer tahmin edilmedi. |

## 4. Kaynaksız kesin iddia

0. Bütün raporlardaki her nicel ifade DOI'ye ya da açıkça "DOI yok" notlu kayda bağlı.
