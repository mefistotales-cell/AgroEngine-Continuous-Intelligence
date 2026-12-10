# Yem bilgi hazinesi: kaynak erişimi ve lisans (10 Aralık 2026)

Bu belge yem verisinin hangi yoldan ve hangi koşulla alınacağını yazar. Erişim engeli aşılmaz, toplu indirme yapılmaz. Lisansı yeniden yayına izin vermeyen değerler depoya konmaz.

## DergiPark (Türkiye makaleleri)

Kaynak: `https://dergipark.org.tr/robots.txt` ve `https://dergipark.org.tr/llms.txt` (10 Aralık 2026'da okundu).

| Yol | Durum | Nasıl kullanılır |
|---|---|---|
| Arama JSON API'si (`/tr/search/api/article?q=…`) | Kullanıcı adına tekil sorgular için açık | Araştırma sorusuna bağlı hedefli sorgu ("narenciye posası" gibi). İstekler sırayla, en çok iki saniyede bir. 429 yanıtında `Retry-After` kadar beklenir. |
| Makale sayfası ve tek PDF | Tekil okuma | Yalnız araştırma sorusunun gerektirdiği makale okunur. Değer, sayfa ve tablo numarasıyla alınır; PDF depoya konmaz, bağlantısı saklanır. |
| Toplu tarama, toplu PDF indirme, arşivleme | Yasak | Yapılmaz. |
| `/api/`, dışa aktarma, özet ve atıf uçları | Yasak (giriş gerekir ya da `Disallow`) | Kullanılmaz. |
| Crossref ve OpenAlex | Açık API | DergiPark makalelerinin DOI'li künyesi, yazarları ve açık erişim bağlantısı toplu keşif için buradan alınır (bilim motoru zaten kullanıyor). |

Toplu veri gerekiyorsa yol, TÜBİTAK ULAKBİM ile veri paylaşım anlaşmasıdır. Bu editör kararıdır.

## INRAE-CIRAD-AFZ (feedtables.com) ve Feedipedia

- Telif INRAE, CIRAD ve AFZ'ye aittir; Feedipedia'da FAO da sahiptir. Araştırma ve ticari olmayan sınırlı dağıtım için alıntı serbesttir, kaynak gösterilir. Yeniden yayın, çeviri ve ticari kullanım için AFZ izni gerekir.
- Depo ve `data` dalı herkese açıktır. Bu yüzden bu tablolardaki 8.916 değer depoya da hazineye de konmadı. `datasets/hayvancilik/yem_dis_kaynak_dizini.csv` yalnız yem adını, kaynak sayfasını, parametre listesini, enerji sistemini ve lisansı tutar; sayısal değer içermez.
- Robots kuralı `Crawl-delay: 10`. Okuma yapılacaksa sayfalar arasında en az 11 saniye beklenir.

### AFZ izin talebi (taslak, gönderilmedi)

> Konu: AgroEngine araştırma projesinde INRAE-CIRAD-AFZ yem tablolarının kullanımı için izin talebi
>
> AgroEngine, Türkiye tarımı için ticari olmayan, açık kaynaklı bir araştırma sistemidir. Türkiye'deki yem hammaddelerinin besin değeri ve besin başına maliyetini hesaplamak için INRAE-CIRAD-AFZ Feed Tables (feedtables.com) ve Feedipedia'daki değerleri kullanmak istiyoruz.
>
> Talep: yaklaşık 200 yemin ana bileşen, mineral ve ruminant değerlerinin (INRA 2018, INRA 2007, CVB, NRC, GfE sistemleri; sistemler birbirine çevrilmeden) herkese açık GitHub deposunda, her değerde kaynak gösterilerek saklanması ve araştırma çıktılarında kullanılması. Ticari kullanım yoktur.
>
> Yanıtınıza göre değerleri yayımlayacak ya da yalnız künye ve bağlantıyla sınırlı kalacağız.

Gönderim ve muhatap editör kararıdır.
