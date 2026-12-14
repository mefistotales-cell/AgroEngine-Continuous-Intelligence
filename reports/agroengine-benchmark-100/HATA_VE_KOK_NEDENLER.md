# Hatalar ve kök nedenler

**Durum** sütunundaki ifadeler:

- **Test dalında düzeltildi:** düzeltme `ai/research/agroengine-benchmark-100` dalında, regresyon testiyle birlikte. Ana dala birleştirmek editörün kararı.
- **Main'de:** düzeltme birleşti, ama sunucuya kurulmadı.

| # | Hata | Etki | Kök neden | Durum |
|---|---|---|---|---|
| 1 | Sunucuda `kuyruk_kesfi` adımı başarısız (04:22) | Döngü `degraded`; kuyruk görevi kirası açık kalabilir | Bütçe yalnız görev öncesinde denetleniyor: 600 sn bütçe, 900 sn zaman aşımı, 429 beklemeleri. Olası neden; günlükle doğrulanmadı. | **Main'de** (#447, 023fa29); sunucuya kurulmadı |
| 2 | Kalıcı 429 veren host aynı çalıştırmada yeniden deneniyor; HTTP tarih biçimindeki Retry-After okunmuyor | Semantic Scholar 20 denemenin 18'inde 429; her denemede yaklaşık 60 sn bekleme | İstemcide host düzeyinde durum tutulmuyordu | Test dalında düzeltildi (devre kesici, `retry_after_sn`) |
| 3 | Unicode eksi, önde yüzde ve ppb birim sayılmıyor | Gerçek bulgular D08 ile eleniyor | BIRIM düzenli ifadesi yalnız ASCII biçimleri tanıyordu | Test dalında düzeltildi |
| 4 | Özetlerde HTML varlık ve etiket kalıntısı | 32 bulgunun 4'ü bozuk; kodlanmış eksili birim tanınmıyor | Crossref/JATS özetleri iki kez kodlanmış geliyor; cümle bölücü ham metni kullanıyor | Test dalında düzeltildi (`duz_metin`) |
| 5 | Başlığı derleme olan yayın "saha denemesi" sayılıyor | Kanıt düzeyi şişiyor (19 derlemeden 8'i yanlış türde) | Tür desenleri öncelik sırasıyla aranıyor; özette geçen "field" sözcüğü derleme desenini geçiyor | Test dalında düzeltildi (önce başlık) |
| 6 | Ön baskı ve dergi sürümü ayrı yayın sayılıyor | Bulgu iki kez sayılıyor; kural ihlali ("ön baskıları ayrı tut") | Tekilleştirme yalnız DOI ile yapılıyor; SSRN DOI'si farklı | **Açık**: plan madde 3 |
| 7 | Ülke görevlerinde ilgili yayınlar hedef ülkeden değil | Ülke karşılaştırması zayıf (NL 1/18, IL 0/49) | Çekim ülke süzgeci ya da ülke kurum filtresi içermiyor | **Açık**: plan madde 4 |
| 8 | Başarısız erişim hafızası yok | 403 veren adresler her çalıştırmada yeniden isteniyor (görev 7) | Hafıza yalnız okunmuş tam metni tutuyor | **Açık**: plan madde 2 |
| 9 | "Birim yok" doğrulama kuyruğu şişkin (sunucuda 4.094 kaydın %79'u) | Editör kuyruğu gereksiz büyük | Birim aramasına tablo başlığı katılmıyor; istatistik ve yıl sütunları da doğrulamaya gidiyor | **Açık**: plan madde 5 |
| 10 | Docling, döngü servisinin bellek sınırının sınırında | Belge işleme yarıda kalabilir (sunucuda 8 belgeden 2'si yarıda kaldı) | Tepe RSS yaklaşık 2 GB, `MemoryMax=2G` | **Açık**: ölçüm gerekli |
| 11 | Europe PMC için "ilgili" telemetrisi yok | Kaynak performansı eksik ölçülüyor | `epmc_ekle` denemeye ilgi sayısını yazmıyor | **Açık** (küçük) |
| 12 | Kuyruk görevi yalnız `tr` dilinde arıyor | Kuyruk keşfinin kapsamı dar | `cozum_kesfi` varsayılan dil listesi | **Açık**: plan madde 6 |
| 13 | Motor, kaynak ve dil seçiminde hafızayı kullanmıyor (görev 8) | Verimsiz diller (de, zh) her görevde sorgulanıyor | Dil listesi sabit | **Açık** |
| 14 | Biçimi farklı eski raporlar hafızadan okunamıyor (`pilot-science-20`) | 793 aday hafızaya girmiyor | Kayıt biçimi farklı ve #432 açık | **Açık** |

**Kritik veri kaybı: 0.** Yetkisiz erişim ya da yayın: 0. Hiçbir erişim engeli (robots, 403, CAPTCHA) aşılmaya çalışılmadı.
