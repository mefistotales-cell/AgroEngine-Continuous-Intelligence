# Doğrulama kuyruğu: tablo çıkarma ölçümü (14 Aralık 2026)

Ölçülen kod: `app/tob_belge.py::sayisal_kayitlar`, önce main 023fa29 (ayrıştırıcı sürümü 1), sonra bu dal (sürüm 2).
Ortam: geliştirme ortamı (bulut oturumu). Docling 2.158.0 (docling-core 2.110.0, torch 2.15.0 CPU) ayrı bir sanal ortamda kuruldu. Ana sisteme kurulmadı.
Docling çıktısı her belge için bir kez alındı. Önce ve sonra ölçümü aynı Docling tablolarıyla yapıldı; fark yalnız çıkarma kodundan gelir.
Belgeler açık erişimlidir ve yalnız bilgi çıkarımı için okundu. Belge ve tam çıktı depoya konmadı.

## 1. Son döngünün 5 belgesi

| Belge | Tablo | Docling sn | Sayısal kayıt (önce → sonra) | Etiket+birimli | Kuyruk satırı | İncelenecek tablo | İstatistik satırı (sonra) |
|---|---|---|---|---|---|---|---|
| AJB AC7C18418339 (academicjournals.org) | 0 | 27,8 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 |
| bjas 5301 (agriacad.eu) | 2 | 31,1 | 62 → 62 | 0 → 20 | 63 → 43 | 2 → 2 | 3 |
| pensoft 205677 (aiep.pensoft.net) | 6 | 64,2 | 118 → 118 | 14 → 104 | 108 → 18 | 6 → 6 | 0 |
| agrolife 641 (agrolifejournal.usamv.ro) | 3 | 25,3 | 4 → 4 | 0 → 0 | 6 → 6 | 3 → 3 | 0 |
| TURJAF 1808 (agrifoodscience.com) | 3 | 164,0 | 1521 → 1270 | 157 → 0 | 1364 → 1270 | 3 → 3 | 55 |
| **Toplam** | 14 | 312,4 | 1705 → 1454 | 171 → 124 | 1541 → 1337 | 14 → 14 | 58 |

Eski koddaki kuyruk değerleri sunucu raporuyla tutarlıdır: bjas 63 ve pensoft 108, sunucudakiyle aynıdır. TURJAF'ta sunucu 1542 satır yazmıştı, bu ölçümde 1364 çıktı. Fark Docling sürümünden ya da sunucu ayarlarından gelebilir; ölçülmedi.

**TURJAF neden düzelmedi?** Docling bu belgenin üç tablosunu da bozuk okuyor: sütunlar kaymış, veri hücrelerinin %17–19'u birden çok sayının birleşimi ("12.4 105.3 10.1", "812 356"). Talimattaki kök nedenler (GN kodu, çok katlı başlık) bu tabloda var. Ama hücre hizası güvenilir olmadığı için etiket ve birim atamak yanlış eşleşme üretir. Eski kodun bu belgede atadığı 157 birim doğrulanamaz. Örneğin "FW DR" (azalma oranı, %) sütununa "g" birimi verilmişti.

Bu yüzden yapı denetimi eklendi. Veri hücrelerinin %5'inden fazlası birleşikse tablo "tablo yapısı şüpheli (birleşik hücre)" olarak kuyruğa gider ve birim atanmaz. Sayısal kayıt 1521'den 1270'e düştü; düşüşün iki nedeni var:
- "812 356" gibi birleşik hücreler artık 812356 diye okunmuyor. `pdf_tables.number` boşlukları sildiği için eski kod bunları tek sayı sayıyordu.
- Sıra numarası sütunu (N) artık veri sayılmıyor.

Bu belgede kuyruğun azalması için yapı tanıma gerekir: pdfplumber ya da Docling'in başka bir tablo modu ile karşılaştırma. O karşılaştırma ölçülmedi.

## 2. Bağımsız denetim seti (5 belge)

Seçim: `datasets/bilim/tob_kunyeler.jsonl.gz` içinden 2015 ve sonrası, CC lisanslı, PDF'i dergipark.org.tr'de olan 696 künyeden rastgele (tohum 14) seçildi. Altıncı belge 429 (çok istek) döndürdü. Hız sınırına uyuldu ve o belge alınmadı.

| Belge (DergiPark dosya no) | Tablo | Docling sn | Sayısal kayıt | Etiket+birimli | Kuyruk satırı | İncelenecek tablo | İstatistik |
|---|---|---|---|---|---|---|---|
| 410655 | 3 | 28,1 | 0 → 0 | 0 → 0 | 3 → 3 | 3 → 3 | 0 |
| 331137 | 6 | 49,2 | 456 → 451 | 34 → 0 | 423 → 452 | 6 → 6 | 80 |
| 2952206 | 1 | 8,9 | 7 → 7 | 6 → 6 | 1 → 1 | 1 → 1 | 0 |
| 2926008 | 9 | 55,2 | 484 → 483 | 342 → 252 | 143 → 232 | 8 → 9 | 13 |
| 3154617 | 5 | 18,6 | 63 → 61 | 62 → 60 | 2 → 3 | 2 → 3 | 0 |

Bu sette kuyruk 572'den 691'e yükseldi ve birimli kayıt 444'ten 318'e indi. Nedeni, eski kodun buradaki birimlerinin büyük kısmının yanlış olmasıdır (bkz. §3). Yeni kod bunları birimsiz bırakıp doğrulamaya gönderir.

## 3. Elle doğruluk denetimi

Yöntem: her belgede birim atanmış hücreler (tablo, birim, birimin alındığı başlık ya da etiket) gruplarına ayrıldı. Her grup, PDF'teki tablo metniyle ya da Docling başlığıyla tek tek karşılaştırıldı. pensoft Tablo 1 ve 6 ile bjas Tablo 2, pdfplumber ile PDF metninden ayrıca okundu.

| | Önce (sürüm 1) | Sonra (sürüm 2) |
|---|---|---|
| Birim atanan hücre (TURJAF hariç 9 belge) | 458 | 442 |
| Denetlenen grup (belge, tablo, birim, kaynak başlık) | 63 | 50 |
| **Yanlış birim atanan hücre** | **342** | **0** |
| Doğru birim atanan hücre | 116 | 442 |
| Doğru etiket+birim oranı (birim atananlar içinde) | %25,3 | %100 |
| TURJAF (bozuk tablo; doğrulanamaz) | 157 | 0 |

Eski koddaki yanlış birimler şunlardır:
- "2018 Yılı" ve "2019": 72 hücre. Parantez içindeki yıl birim sayıldı.
- "DAS-191", "DAS-203", "DAS-212": 143 hücre. Ekimden sonraki gün, birim değil.
- "I+II+III": 39 hücre. Tekrar numarası.
- "P": 27 hücre ("Sig.(P)").
- "Kontrol": 11 hücre ("LC (Kontrol)").
- "Berger-Parker": 34 hücre. İndeks adı.
- "kg": 14 hücre. Doğrusu "USD kg-1 feed/fish"; köşeli parantez okunmuyordu.
- "ppm" ve "cm": 2 hücre. Birleşik hücreden 12345 gibi yanlış değerler okunmuştu.

Yeni koddaki 0 değeri yalnız bu 10 belgenin denetiminden çıkar. Bütün belgeler için yanlış birim oranı ölçülmedi.

Bu denetimde yakalanıp düzeltilen yeni kod hataları:
- Tablo ortasındaki ara başlık ("Proximate composition [%]") görülmüyordu; 28 hücre g·kg⁻¹ alıyordu.
- Parantez içi ölçü yüksekliği "(2 m)" birim sayılıyordu.
- Tanımlayıcı sütundaki metin etiketlere başlık ekleniyordu.

Hepsi düzeltildi ve test edildi.

## 4. Bilinen sınırlar

- "30.20 ± 0.48" ve "5.12 ± 0.11 a" gibi ortalama±hata hücreleri okunmaz. `pdf_tables.number` bunları sayı saymaz; eski kodda da böyleydi. pensoft Tablo 2–5 ve agrolife tablolarının çoğu bu yüzden kayıt vermez. Bu hücreleri okumak ayrı bir iştir ve ayrı ölçülmelidir.
- "Kcal/100 g" gibi kap dışında yazılmış birimler alınmaz (agrolife Tablo 3). Kuyruğa giderler.
- İşaretli değerler ("+12.29") okunmaz.
- Tablo başlığından birim alma (ders D21, aday) kapalıdır. Etkisi bu ölçümde ayrıca denenmedi.
- Eski kayıtların ön taraması (5.813 satır) sunucudaki erişim hafızasıyla hesaplanır. Bu ortamda o dosya yok; ölçülmedi. Sunucuda bir sonraki `tob_belge` döngüsünde rapora `dogrulama_on_tarama` olarak girer.
- Bellek: 5 belgeyi sırayla işleyen Docling sürecinin tepe kullanımı 2654 MB, bağımsız sette 2408 MB oldu. Bu, sunucudaki 2 GB servis sınırının üstündedir. Ölçüm geliştirme ortamındadır; sunucu ayarları (OCR kapalı, model yolu) farklı olabilir. Sunucu son döngüde TURJAF'ı işlemişti. Yeniden işleme açılmadan önce sunucuda tek belgelik partiyle bellek ölçülmelidir.

## 5. Ortalama ± hata ve önemlilik harfi (ayrıştırıcı sürümü 3)

Sürüm 3 iki yeni hücre biçimini okur:
- **Ortalama ± hata:** "30.20 ± 0.48", "5.12±0.11 a", "39 ± 0.24 a,b". Değer ortalamadır; hata `sapma` alanına ayrı yazılır. Hatanın SD mi SE mi olduğu başlıkta yazar ve tahmin edilmez.
- **Önemlilik harfi ya da yıldızı:** "612,5 bc", "7.1*". Harf `onem` alanına yazılır. Yalnız a–h harfleri tanınır; "5 kg" sayı değildir.

Başlık ve ara başlık denetimi de aynı ayrıştırıcıyı kullanır. İlk denemede ± hücreli veri satırları başlık sanılmış ve sütun başlığına karışmıştı ("FO / 81.67 ± 2.20 / …"). Bu ölçümde yakalandı, düzeltildi ve test edildi.

Aynı Docling tablolarıyla, sürüm 2'ye karşı ölçüldü:

| Belge | Sayısal kayıt (s2 → s3) | Etiket+birimli | Kuyruk satırı |
|---|---|---|---|
| pensoft 205677 | 118 → 467 | 104 → 125 | 18 → 342 |
| agrolife 641 | 4 → 92 | 0 → 68 | 6 → 24 |
| DergiPark 410655 | 0 → 135 | 0 → 15 | 3 → 120 |
| DergiPark 2926008 | 483 → 600 | 252 → 291 | 232 → 310 |
| Diğer 6 belge | değişmedi | değişmedi | değişmedi |
| **Toplam (10 belge)** | 2.456 → 3.145 | 442 → 585 | 2.028 → 2.565 |

Elle denetim: yeni birim atanan 143 hücre, 27 grupta. Her grup Docling başlığı ve satır etiketiyle karşılaştırıldı.
- Yanlış birim: 0.
- Sürüm 2'de birim ya da etiket atanmış hiçbir hücrenin ataması değişmedi.

Kuyruk yükseldi, çünkü daha önce hiç okunmayan hücreler artık okunuyor. Bunların çoğunun birimi belgede yalnız tablo başlığında yazıyor; örneğin pensoft Tablo 3–5'te "% of total fatty acids". Bu hücreler ancak D21 (aday, kapalı) açılırsa birim alabilir.

Genel yeterlilik puanı (52/100) bu ölçümle değişmez.
