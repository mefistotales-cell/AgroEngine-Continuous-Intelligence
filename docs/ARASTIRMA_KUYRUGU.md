# Araştırma görev kuyruğu (V7 CLC Aşama 2)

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
- **Ekonomik önem:** konu ekonomi, maliyet, fiyat ya da pazar içeriyorsa +10.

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

## Eksikler

- Kuyruğu sürekli besleyen ve görevi gerçekten yürüten zamanlayıcı yok. Bu iş Aşama 8 ve 10'a kalıyor ve dondurma bitene kadar iş akışı eklenmiyor.
- Görev kapanışı henüz `knowledge.gap_closure` ile otomatik bağlı değil. Doğrulama kanıtı elle veriliyor.
- `ENVANTER_BAGI` eşleşmesi yürütücünün neden metinlerine dayanıyor. Metin değişirse bağ düşer; `test_envanter_bagi_eslemesi` bunu yakalar.
