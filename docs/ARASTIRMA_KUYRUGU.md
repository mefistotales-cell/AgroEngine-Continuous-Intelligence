# Araştırma görev kuyruğu ve deneyim belleği (V7 CLC Aşama 2–3)

`app/arastirma_kuyrugu.py`, bilgi eksikliklerini tekil, öncelikli ve kilitli araştırma görevlerine çevirir. Yeni bir eksik motoru değildir. Görevler iki mevcut kaynaktan gelir:

| Kaynak | Görev kimliği | İçerik |
|---|---|---|
| `knowledge.queue()`, yani `config/bilgi_hazinesi_eksikleri.json` | `eks-<eksik kimliği>` | 93 genel eksik (P0–P3) |
| `arastirma_yurutucu` kaydı, 4. adım | `arg-<özet(konu, ürün, il, neden)>` | Soru × ürün × il eksikleri |

Depolama ayrı bir SQLite dosyasındadır ve iş durumunu tutar. Kuyruk ortak hazineye (`research.duckdb`) yazmaz; tek yazar kuralı korunur. Ağ, yapay zekâ ya da yayın kullanılmaz.

```
python -m app.arastirma_kuyrugu uret --db KUYRUK.sqlite --kayit CIKTI/*/kayit.json
python -m app.arastirma_kuyrugu durum --db KUYRUK.sqlite
```

## Görev alanları (V7 §5)

Her görev şu alanları taşır:

- konu, ürün, kapsam (il ya da Türkiye)
- eksik, gerekçe, öncelik ve puan bileşenleri
- önerilen ve denenmiş kaynaklar
- talep ve talep edenler
- başarı ölçütü, sonuç ve doğrulama
- envanter bağı

Görev geçmişi `gorev_gecmisi` tablosunda tutulur. Bu tabloya yalnız ekleme yapılır.

## Öncelik puanı

Puan dört bileşenin toplamıdır. Bileşenler görevde saklanır:

- **Envanter önceliği:** P0 40, P1 30, P2 20, P3 10.
- **Veri eksikliği:** başlanmadı 10, kısmi 5.
- **Talep:** aynı eksiği bildiren her ek soru için +5, en çok 20.
- **Sorun odağı (editör yönü, 22 Aralık 2026):** çiftçi sorunu (`config/sorunlar.json`, "neden ve çözüm" görevi) +40. Yalnız maliyet ya da fiyat rakamı arayan görev -20: silinmez, sona kalır.

V7'nin saydığı "üreticiye fayda, güncellik, bilimsel belirsizlik ve Türkiye önemi" etkenleri henüz ölçülmüyor. Bunlar için kaynaklı bir gösterge yok; uydurma ağırlık konmadı.

## Envanter bağı

Yürütücü eksiği genel bir envanter eksiğine karşılık geliyorsa (`ENVANTER_BAGI`), görev o eksiğin kimliğini taşır. Ayrıca envanter görevinin talebini artırır. Böylece genel eksikler, gerçek araştırmaların onlara ne kadar ihtiyaç duyduğuna göre sıralanır. Örnekler:

| Yürütücü eksiği | Envanter eksiği |
|---|---|
| Maliyet kataloğunda olmayan ürün | eko-01 |
| Kalem kullanım miktarı | eko-02 |
| Kira ya da işçilik fiyatı | eko-03 |
| Girdi fiyatı yok ya da yılı farklı | eko-09 |
| DSİ sulama ücreti | su-06 |
| Borsa fiyatı | paz-01 |
| Yem enerji değeri | yem-01 |
| Günlük THI | ikl-11 |
| Don ile ekim takvimi | ikl-07 |
| Teknoloji pilotu | tek-07 |

Bir bağ yoksa uydurulmaz. Örneğin "MEDAS'ta kayıt yok" (erişim engelli kaynak) ya da "uzman motor yok" eksikleri bağsız kalır.

## Durumlar (V7 §16) ve kurallar

- `pending → researching → processing → verifying → validated → completed`. Bunlara ek olarak `conflict`, `blocked`, `retry` ve `archived` durumları vardır. İzin verilmeyen geçiş hata verir.
- `al` bir görevi süreli kilitle (kira, varsayılan 60 dk) tek sahibe verir. Kira dolarsa sahip düşmüş sayılır ve başka bir işçi görevi devralır. Denenmiş kaynaklar korunur, yani yeniden başlatmada görev kaldığı yerden sürer.
- `retry` deneme sayısını artırır. Görev 2^(n−1) saat (en çok 168 saat) beklemeden yeniden verilmez. 5. başarısızlıkta görev `blocked` olur ve editör kararı bekler.
- `validated` ya da `completed` durumuna geçiş için doğrulama kanıtı gerekir.
- `conflict` görevin sonucu silinmez ve görev kendiliğinden yeniden alınmaz.
- Görevler silinmez; yalnız `archived` durumuna alınır.

## Gerçek veriyle ilk çalışma (13 Aralık 2026)

Girdi: envanter ile pilot 2'deki 7 sorunun `kayit.json` dosyaları.

| Ölçüm | Sonuç |
|---|---|
| Yeni görev | 172 (envanter 93, araştırma 79) |
| Aynı eksiği bildiren ek soru | 13 |
| Envanter talep artışı | 28 |
| İkinci çalıştırma | 0 yeni, 185 aynı |
| Envanter bağı kurulan görev | 57 / 79 |

Envanter bağı kurulan görevlerin dağılımı: ekonomi 29/29, pazar 7/7, su 6/6, don 6/6, yem 7/8, THI 1/1, teknoloji 1/1.

En çok talep alan envanter eksikleri:

| Eksik | Talep |
|---|---|
| tek-07 | 8 |
| su-06 | 5 |
| paz-01 | 5 |
| ikl-07 | 4 |
| eko-01, eko-02, eko-03, ikl-11 | 3 |

Sıranın başında eko-01, eko-02 ve eko-03 var (puan 65): girdi miktarı, bölgesel maliyet, kira ve işçilik.

## Deneyim belleği (Aşama 3)

Her yürütücü koşusu `kosular` tablosuna kalıcı olarak yazılır. Kaynak başına sonuçlar `deneyim` tablosuna gider:

| Sonuç | Ne zaman yazılır |
|---|---|
| `veri_yok` | Motor kaynağa baktı, eksik bilgi orada yok. Koşu kaydından gelir. |
| `hata` | Motor çalışırken hata verdi. |
| `basarisiz` | `retry` ile biten görev denemesinde bu kaynak kullanıldı. |
| `basarili` | Görev bu kaynakla doğrulandı ya da tamamlandı. |

- **Olay kimliği:** Olay, kaynağın içerik sürümüdür. Dosyanın SHA-256'sı kullanılır; dosya yoksa kaynak kaydının kendi özeti kullanılır. Aynı veriyle tekrarlanan koşu aynı gözlemi yeniden saymaz.
- **Eksik ailesi:** Görevin kendisi, bağlı olduğu envanter eksiği ve o eksiğe bağlı diğer görevler.
- **Plan:** `al` görevi bir planla verir; `python -m app.arastirma_kuyrugu plan` da aynı planı gösterir. Bir kaynak aynı eksik ailesinde en az 2 ayrı olayda sonuç vermemiş ve hiç başarılı olmamışsa `kacinilacak` olur ve önerilen kaynaklardan düşer. Kaynak sonradan bir görevde doğrulanırsa kaçınma kalkar.
- **Motoru olmayan konular:** "Uzman motor yok" eksikleri kaynak sayılmaz. Planda `motor_yok` olarak işaretlenir; bu eksikler yeni yöntem ister.

### Gerçek veriyle çalıştırma

Girdi: pilotlardan 20 koşu (7 soru, yürütücünün 4 ayrı sürümü).

| Ölçüm | İlk sayım | Olay = kaynak sürümü |
|---|---|---|
| Kaydedilen `veri_yok` gözlemi | 1019 | 304 |
| 2 ve daha fazla ayrı olayda tekrarlayan kaynak | 10 (12–20 "olay") | 0 |

İlk sayımda her koşu ayrı olay sayılıyordu, bu yüzden aynı veriyle tekrarlanan koşular "başarısızlık" gibi görünüyordu. Sayım kaynak sürümüne bağlanınca tekrar kalmadı. Yani gerçek veride henüz kaçınılacak kaynak yok. Kaçınma ancak veri değiştikten sonra ya da görev denemeleri başarısız olduğunda devreye girecek.

## Bilgi sürümleme (V7 §9)

`knowledge.surumler()`, V7 §9 alanlarını mevcut `knowledge_entries` tablosundan türetir. Şema ve ortak hazine değişmez.

- **Kimlik:** `knowledge_id` = tür:anahtar. `version_id` ve `content_hash` içerik özetidir.
- **Zincir:** `previous_version_id` önceki sürümün özetidir. `valid_from` / `valid_until` sürümün yazıldığı ve yerine geçildiği gündür.
- **Durum:** gecerli, yerine_gecildi ya da geri_cekildi.
- **`next_review_at`:** Yalnız güncel sürümde, türe göre gözden geçirme aralığıyla hesaplanır. Aralıklar `GOZDEN_GECIRME_GUN`'da: fiyat 30 gün, maliyet 365 gün, araştırma 730 gün. Bunlar editöryal varsayılandır, ölçüm değildir.
- **`gozden_gecirilecekler(db, gün)`:** Gözden geçirme günü gelmiş kayıtları listeler.
- **`confidence_score`:** Yalnız kayıt kendisi taşıyorsa doldurulur; uydurulmaz.
- **Sürüm kuralı:** Aynı içerik yeni sürüm açmaz, değişen içerik açar (test).

## Keşif kaydı (Aşama 4)

`kesif` ve `kesif_adaylari` tabloları, `kesif_kaydet` ve `cozum_kesfi.kuyruktan` için bkz. `docs/COZUM_KESFI.md`.

## Eksikler

- Kuyruğu sürekli besleyen ve görevi gerçekten yürüten zamanlayıcı yok. Bu iş Aşama 8 ve 10'a kalıyor ve dondurma bitene kadar iş akışı eklenmiyor.
- Görev kapanışı henüz `knowledge.gap_closure` ile otomatik bağlı değil. Doğrulama kanıtı elle veriliyor.
- Yürütücünün kendisi henüz deneyimi okumuyor. Plan kuyruktan alınan görevde kullanılıyor; yürütücü raporuna "bu eksik daha önce şu kaynaklarda arandı" bilgisinin eklenmesi sonraki adım.
- `veri_yok` gözlemi motor düzeyindedir: motorun baktığı her kaynak, motorun eksiği için "yok" sayılır. Kaynak içinde hangi tabloya bakıldığı ayrıştırılmıyor.
- `next_review_at` aralıkları tür bazında varsayılandır. Kaynak bazında güncelleme sıklığı (örneğin TÜİK takvimi) henüz kullanılmıyor.
- `ENVANTER_BAGI` eşleşmesi yürütücünün neden metinlerine dayanıyor. Metin değişirse bağ düşer; `test_envanter_bagi_eslemesi` bunu yakalar.

## Gündem alanı etiketi (14 Aralık 2026)

Her görev tam olarak bir etiket taşır: `tarim_teknolojisi`, `hayvancilik_yem`, `uretim_maliyetleri`, `patent_arge`, `iklim_su_toprak`, `diger` ya da `belirsiz`.

- Alan, görevin konusundan (`kuyruk_konulari`) ya da eksik metnindeki anahtar kelimelerden bulunur.
- `diger`: alan bulunamadı ama konu `diger_konulari` listesinde açıkça bildirilmiş (bilim, pazar, politika, çeşit). Ağırlığı yoktur.
- `belirsiz`: ikisi de yok. Alan tahmin edilmez; sayımda ayrı satırdır.
- Sayım: `python -m app.arastirma_kuyrugu durum --db KUYRUK.sqlite` çıktısında `gundem_alani`. Sunucu testi raporlarında saatlik "Gündem alanı dağılımı" bölümü ve `GUNDEM_ALANI.csv`.
- Ağırlık (%25/%25/%25/%15/%10) yalnız eşit puanlı görevler arasında sıra belirler (#473); bu ölçüm, o etkinin gerçek dağılımda ne kadar göründüğünü gösterir. Ölçüm sunucuya dağıtımdan sonra anlamlıdır.

