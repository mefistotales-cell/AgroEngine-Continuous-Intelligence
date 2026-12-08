# Kapsamı değiştiren 6 yaygın sıçrama grubu: kaynak dosyası

Hazırlayan: Claude · İsteyen: editör (8 Aralık 2026, "hepsini önce kaynak al") · Durum: **kaynak toplandı; 9 Aralık 2026'da editör 15 kaydı kabul etti (aşağıda), kalanlar editörde**.

Kurallar `docs/NEDEN_PLANI.md` ve `docs/NEDEN_ARASTIRMASI.md` ile aynıdır:
- Yapay zekâ neden yazmaz. Bu dosya yalnız kaynağın ne söylediğini ve hangi ile, yıla, ürüne dokunduğunu yazar.
- Haber G1 sayılır, tek birincil belge G2. "Açıklandı" yalnız G3 (iki bağımsız birincil kaynak) ya da G4 (editör onayı) ile olur. Bu dosyada G3 yoktur.
- Kaynağı olmayan il için yazılan tek şey "kaynak bulunamadı"dır.
- #170'e karar satırı yazılmadı. Karar biçimi `doğru: grup:<kimlik>` ya da tek anahtardır; kararı editör verir.

## Yöntem

- İl listeleri TÜİK MEDAS 81 il dosyalarından yeniden hesaplandı (editörün 8 Aralık'ta yüklediği iki zip; tahıl üretim, ekilen alan, hasat alanı ve verim dosyaları). Eşikler `config/consistency_checks.json` içindeki `jump.limits` ile aynıdır.
- Medyan oranlar #170 ile aynı çıktı: 2,42 / 0,44 / 0,27 / 4,06 / 5,54 / 7,25. Bu, listelerin issue'daki gruplarla aynı olduğunu gösterir.
- Mercimekte 13 il çıktı. Fark Kırklareli'den geliyor (yeşil mercimek 4 → 0 ton); motor sıfır değeri oran dışı bırakıyor olabilir, issue 12 il gösteriyor.
- **Ulusal sağlama:** 81 il toplamı TÜİK bitkisel üretim bülteniyle karşılaştırıldı. Bu, aktarım tutarlılığıdır (aynı köken). Il değerinin gerçek olduğunu tek başına göstermez.

## Özet

| # | Grup | İl | Açılan hücre (KARAR_LISTESI) | Ulusal sağlama | İl düzeyinde kaynaklı il | Kaynak bulunamayan il |
|---|---|---|---|---|---|---|
| 1 | `yaygin:2022:barley:crop_yield:Kg_Dekar:artış` | 14 | 11 | tutuyor (arpa üretimi +%47,8) | 3 doğrudan, 8 bölge düzeyinde | 3 |
| 2 | `yaygin:2025:barley:crop_yield:Kg_Dekar:düşüş` | 16 | 9 | tutuyor (−%25,9) | 7 doğrudan, 5 bölge düzeyinde | 4 |
| 3 | `yaygin:2025:lentil:crop_production:Ton:düşüş` | 12 (+1) | 4 | **birebir** (kırmızı −%38,3, yeşil −%58,1) | 5 doğrudan, 4 bölge düzeyinde | 4 |
| 4 | `yaygin:2023:sugar_beet:crop_production:Ton:artış` | 10 | 4 | ilk bültenle tutmuyor, revize değerle tutuyor | 3 (aday) | 7 |
| 5–6 | `yaygin:2022:sunflower:harvested_area / crop_production:artış` | 12 / 11 | 1 / 0 tek başına; birlikte ~11 | tutuyor (alan +%10,9, üretim +%6,1, yağlık) | 3 | 9 |

Bütün kaynaklar G1 ya da G2 düzeyindedir; hiçbir grup "açıklandı" değildir.

---

## 1. Arpa verimi 2022, artış (14 il, medyan ×2,42)

**İller (2021 → 2022, kg/da):**
- Giresun 51 → 281
- Kars 46 → 157
- Kırıkkale 84 → 248
- Konya (biralık) 137 → 391
- Artvin 60 → 171
- Niğde (biralık) 119 → 324
- Denizli 109 → 267
- Eskişehir (biralık) 175 → 418
- Elazığ (biralık) 171 → 383
- Kırşehir (biralık) 150 → 324
- Malatya 100 → 214
- Bayburt 134 → 283
- Afyonkarahisar (biralık) 204 → 421
- Ankara (biralık) 157 → 323

**Ulusal sağlama:**
- MEDAS 81 il toplamı: arpa üretimi 5,75 milyon ton (2021) → 8,5 milyon ton (2022).
- TÜİK *Bitkisel Üretim İstatistikleri, 2022* bülteni de arpa üretimini %47,8 artışla 8,5 milyon ton veriyor (bültenin yeniden yayımı: https://www.alomaliye.com/2022/12/30/bitkisel-uretim-istatistikleri-2022/). Köken TÜİK.
- 2021 bülteni arpa üretiminin %30,7 düştüğünü yazıyor (https://www.alomaliye.com/2021/12/30/2021-bitkisel-uretim-istatistikleri/amp/).

**Kaynaklar (2021 tabanı):**
- **G2, Bakanlık BÜGEM Buğday Bülteni, 31 Ağustos 2021:** Nisan–mayıs kuraklığının bitki gelişimini bozduğunu ve İç, Doğu ve Güneydoğu Anadolu'daki kuru tarım alanlarında verim kaybı olduğunu söylüyor. Ürün buğday olduğu için arpa için yalnız bağlamdır. **Adres 9 Aralık 2026 denetiminde 404 verdi**; içerik arama dizinindeki metinden okunmuştu, yeniden açılamadığı için bu satır kanıt sayılmaz. (eski adres: https://www.tarimorman.gov.tr/BUGEM/Belgeler/Bültenler/AĞUSTOS%202021/Buğday%20Ağustos%20Bülteni%2031.08.2021.pdf)
- **G1, Türkiye Gazetesi (2021):** İç Anadolu'da ilkbahar yağışı yetersizliğinin hububatta kuraklık yarattığını yazıyor. İl olarak Yozgat, Kırıkkale, Kayseri, Sivas, Nevşehir, Konya ve Kırşehir'i adıyla sayıyor. https://www.turkiyegazetesi.com.tr/ekonomi/790872.aspx
- **G1, Cumhuriyet:** Konya Ovası'nda kuraklığın hububatta yaklaşık 1 milyon ton kayba yol açtığını yazıyor. https://www.cumhuriyet.com.tr/haber/konya-ovasinin-urun-kaybi-1-milyon-ton-1858873

**İl eşleşmesi:**
- Adıyla geçen: Kırıkkale, Konya, Kırşehir.
- Yalnız bölge düzeyinde (İç/Doğu Anadolu): Niğde, Eskişehir, Ankara, Afyonkarahisar, Elazığ, Malatya, Kars, Bayburt.
- **Kaynak bulunamadı:** Giresun, Artvin (Karadeniz), Denizli (Ege).

**Not:** Grup bir yükselişi değil, düşük bir 2021 tabanını gösteriyor. Kaynaklar 2021 düşüşünü anlatıyor; 2022'nin kendisi için il kaynağı yok. Veri/tanım değişikliği adaylığı açık kalıyor.

## 2. Arpa verimi 2025, düşüş (16 il, medyan ×0,44)

**İller (2024 → 2025, kg/da):**
- Kilis 207 → 48
- Mardin 263 → 81
- Ankara (biralık) 475 → 156
- Kayseri (biralık) 737 → 276
- Konya (biralık) 526 → 215
- Adıyaman (biralık) 694 → 285
- Gaziantep 253 → 109
- Şanlıurfa 274 → 119
- Yozgat (biralık) 641 → 284
- Şırnak 270 → 120
- Hakkari 219 → 100
- Düzce 214 → 101
- Batman 356 → 170
- Muş 209 → 102
- Karaman (biralık) 457 → 226
- Giresun 263 → 131

**Ulusal sağlama:**
- MEDAS 81 il toplamı: 8,1 → 6,0 milyon ton.
- TÜİK *Bitkisel Üretim İstatistikleri, 2025* bülteni de arpa üretimini %25,9 düşüşle 6 milyon ton veriyor (https://sabah.com.tr/ekonomi/tuik-acikladi-bitkisel-uretim-azaldi-7491357).

**Kaynaklar:**
- **G1, TBMM yazılı soru önergesi (Gaziantep milletvekili, 13 Mayıs 2025):** 2025'te Güneydoğu Anadolu'da şiddetli kuraklık olduğunu yazıyor. İl olarak Gaziantep, Kilis, Şanlıurfa, Adıyaman, Diyarbakır, Batman, Şırnak ve Mardin'i sayıyor. Önerge bir iddiadır, ölçüm değildir. https://files.hudapar.org/media/Soru%20Önergeleri/Güneydoğu%20Anadolu%20Bölgesi'nde%20yaşanan%20kuraklıktan%20etkilenen%20çiftçilerin%20mağduriyetinin%20giderilmesine%20ilişkin.pdf
- **G1, Habertürk:** Gaziantep, Kilis, Diyarbakır, Mardin ve Adıyaman'da yağış yetersizliğinin arpa, buğday ve mercimeği etkilediğini yazıyor. https://www.haberturk.com/sanliurfa-da-ekinleri-kuraklik-vurdu-3784341
- **G1, TZOB açıklaması (Haziran 2025):** Bu dosyanın ilk sürümü açıklamayı genel sanmıştı; **metin il il sayı veriyor** (düzeltme: Zeynep, 9 Aralık 2026). Bu dosyadaki gruplar için:
  - Kilis: arpada ortalama %84, kırmızı mercimekte ortalama %77 rekolte kaybı beklentisi (Merkez, Musabeyli, Elbeyli, Polateli).
  - Mardin: arpada %50, mercimekte %55 kuraklık zararı.
  - Konya: arpa verimi dekarda 250–300 kg yerine 50–150 kg.
  - Karaman ve Kayseri için de arpa kaybı veriyor; Kırıkkale ve Kırşehir'de kuraklık ve dondan, Aksaray'da nisan donundan söz ediyor.
  - Sayılar haziran ayındaki tahmin ve oda bildirimidir, ölçüm değildir.
  - Aydınlık sayfası 9 Aralık'ta bu çalışmadan açılmadı; aynı açıklamanın tam metni başka yayınlarda okundu. https://www.aydinlik.com.tr/haber/tzob-baskani-semsi-bayraktar-kurakliktan-zarar-goren-ciftcilerimiz-yardim-kapsamina-alinmalidir-533579 · kopya: https://www.halk54.com/kurakliktan-zarar-goren-ciftcilerimiz-yardim-kapsamina-alinmalidir · https://www.sebingundem.com/haber/tzob-baskani-bayraktar-kuraklik-tarimi-vurdu-ciftciler-yardim-kapsamina-alinmali-18187.html
- **G1, Habertürk:** Yozgat'ta zirai don ve yetersiz yağışın kıraç alanlarda verim kaybına yol açtığını yazıyor. https://www.haberturk.com/18-yilin-en-dusugu-barajlar-kuruyor-3803014
- **Bağlam, G1 Dünya:** 2025'in şubat–nisan zirai donuyla başladığını ve kuraklıkla sürdüğünü yazıyor. https://www.dunya.com/sektorler/tarim/tarimin-en-zor-yilinda-14-temel-urunde-zarar-var-haberi-809454

**İl eşleşmesi:**
- Adıyla geçen: Kilis, Mardin, Gaziantep, Şanlıurfa, Şırnak, Adıyaman, Batman, Yozgat.
- Bölge düzeyinde (İç Anadolu kuraklık/don): Ankara, Kayseri, Konya, Karaman.
- **Kaynak bulunamadı:** Hakkari, Düzce, Muş, Giresun.

**Not:** MGM'nin 2025 yıllık iklim raporu (`docs/NEDEN_PLANI.md` kataloğunda, G2) il düzeyinde yağış sağlaması için bir sonraki adım. Bu turda okunmadı.

## 3. Mercimek üretimi 2025, düşüş (12 il + Kırklareli, medyan ×0,27)

**İller (2024 → 2025, ton):**
- Yozgat (kırmızı) 429 → 26
- Şırnak (kırmızı) 5.372 → 654
- Ankara (kırmızı) 1.182 → 228
- Niğde (yeşil) 14 → 3
- Kilis (kırmızı) 4.399 → 1.014
- Gaziantep (kırmızı) 7.292 → 1.931
- Mardin (kırmızı) 20.282 → 5.687
- Kırşehir (kırmızı) 103 → 29
- Nevşehir (kırmızı) 69 → 21
- Çankırı (yeşil) 1.558 → 481
- Sivas (kırmızı) 34 → 11
- Adıyaman (kırmızı) 2.956 → 962
- (Kırklareli yeşil 4 → 0)

**Ulusal sağlama (birebir):**
- MEDAS 81 il toplamı: kırmızı 405.000 → 249.905 ton (−%38,3); yeşil 71.000 → 29.715 ton (−%58,1).
- TÜİK 2025 bülteni aynı oranları veriyor: kırmızı −%38,3, yeşil −%58,1 (https://www.bloomberght.com/bitkisel-uretimdeki-sert-kaybin-bilancosu-netlesiyor-3764818).

**Kaynaklar:** Grup 2'deki önerge, Habertürk ve TZOB kaynaklarının hepsi mercimeği de adıyla anıyor.
- **G1, Dünya:** kırmızı mercimekteki düşüşü, Güneydoğu'da kuru tarımla yetişmesine ve kuraklığa bağlıyor (yukarıdaki adres).

**İl eşleşmesi:**
- Adıyla geçen: Şırnak, Kilis, Gaziantep, Mardin, Adıyaman.
- Bölge düzeyinde: Yozgat, Ankara, Kırşehir, Nevşehir.
- **Kaynak bulunamadı:** Niğde, Çankırı, Sivas, Kırklareli.
  - Bu illerdeki değerlerin hepsi çok küçük (yüzlerce ton ve altı). Küçük tabanda oran büyür.

## 4. Şeker pancarı üretimi 2023, artış (10 il, medyan ×4,06)

**İller (2022 → 2023, ton):**
- Çanakkale 541 → 30.222
- Düzce 202 → 2.304
- Balıkesir 5.217 → 50.724
- Bursa 19.492 → 162.160
- Iğdır 2.106 → 9.509
- Sinop 3.312 → 11.923
- Edirne 28.208 → 94.336
- Şanlıurfa 15.221 → 50.672
- Diyarbakır 23.673 → 72.191
- Tekirdağ 16.346 → 49.394

**Ulusal sağlama — dikkat:**
- MEDAS 81 il toplamı 2023'te 25.250.213 ton.
- TÜİK'in Aralık 2023 bülteni ise 23,5 milyon ton (+%22,1) vermişti (https://www.bloomberght.com/tuik-2023-bitkisel-uretim-istatistiklerini-yayinladi-2344846).
- Sonraki kaynaklar 2023 için 25 milyon 250 bin ton diyor:
  - TZOB, TÜİK'in 2024 ikinci tahminiyle birlikte (https://www.dha.com.tr/ekonomi/tzob-baskani-bayraktar-2024-yilinda-seker-pancari-uretimi-yuzde-8-9-oraninda-azaldi-2527781);
  - TÜİK 2024 bülteni, 2024'ü %8,9 düşüşle 23 milyon ton veriyor; bu da yaklaşık 25,25 milyon tonluk bir 2023 tabanına uyuyor (https://www.sondakika.com/guncel/haber-2024-bitkisel-uretim-verileri-aciklandi-18201007/).
- Sonuç: MEDAS'taki 2023 değerleri **revize edilmiş** değerler. İl sıçramalarının bir kısmı revizyondan gelebilir. **Veri/tanım değişikliği bu grupta birinci aday.**

**Kaynaklar:**
- **G1, AA haberi (politikam.com, 21 Şubat 2024):** Türkşeker Susurluk Şeker Fabrikası'nın 68. kampanyasını (21 Ekim 2023'te başlayan, yani 2023 hasadı) anlatıyor. Fabrikanın Balıkesir, Bursa, Çanakkale, Manisa ve İzmir'de üretimi artırmaya yönelik çalıştığını yazıyor. Haberdeki "geçen sezon işlenen pancar" sayısında yazım hatası var gibi görünüyor; o sayı kullanılmadı. https://www.politikam.com/susurluk-seker-fabrikasi-uretimde-rekora-kosuyor
- **Bağlam, G1 Ekonomi Gazetesi:** 2023'ün şeker pancarında en geniş alana ekim yapılan yıl olduğunu söyleyen kooperatif başkanının açıklaması (Kayseri; bu gruptaki illerden değil). https://www.ekonomigazetesi.com/sektor-haberleri/tarim/2023-donemi-seker-pancarinda-en-fazla-ekimin-yapildigi-yil-oldu-23053

**İl eşleşmesi:**
- Aday: Balıkesir, Bursa, Çanakkale. Kaynak "üretimi artırma çalışması" diyor; ölçek vermiyor. Çanakkale'deki ×56 için yeterli değil.
- **Kaynak bulunamadı:** Düzce, Iğdır, Sinop, Edirne, Şanlıurfa, Diyarbakır, Tekirdağ.

## 5–6. Ayçiçeği (yağlık) 2022, alan ve üretim artışı (12 / 11 il)

**Alan (2021 → 2022, dekar):**
- Isparta 25 → 1.695
- Erzincan 755 → 6.000
- Manisa 700 → 5.235
- Karabük 300 → 2.000
- Erzurum 1.000 → 6.405
- Sivas 14.000 → 83.337
- Muş 6.850 → 35.173
- Denizli 5.725 → 26.453
- Uşak 5.670 → 20.200
- Burdur 618 → 2.088
- Nevşehir 3.530 → 11.750
- Yozgat 28.700 → 92.634

Üretim grubunda Nevşehir yok, diğer 11 il aynı.

**Ulusal sağlama:**
- MEDAS 81 il toplamı (yalnız yağlık): alan 8,11 → 8,99 milyon dekar, üretim 2,215 → 2,35 milyon ton.
- TÜİK 2022 bülteni ayçiçeği üretimini %5,6 artışla yaklaşık 2,6 milyon ton veriyor (çerezlik dahil). Toplamda küçük artış var; sıçrama küçük üretici illerde.

**Kaynaklar:**
- **G1, posta.com.tr, 29 Temmuz 2022:** Yozgat İl Tarım ve Orman Müdürü'ne göre yağlık ayçiçeği ekim alanı 28.700 dekardan yaklaşık 130.000 dekara çıktı. Habere göre Bakanlık ve İl Özel İdaresi %75 hibe tohum desteği verdi. **Önceki yıl değeri MEDAS'la birebir aynı (28.700 dekar).** 2022'de MEDAS hasat alanı 92.634 dekar; haber ekim alanı veriyor, iki ölçü farklı. https://www.posta.com.tr/gundem/yaglik-ayciceginde-yuksek-rekolte-bekleniyor-2544520
- **G1, memurlar.net, 15 Mart 2022:** Resmî Gazete'de yayımlanan bir kararla yağlık ayçiçeği desteğine 4 ilde 7 havza eklendiğini yazıyor; bunlar arasında Karabük-Eskipazar ve Sivas-Hafik de var. Aynı haber, savaştan sonra ayçiçeği fiyatının yaklaşık üç katına çıktığını aktarıyor. Kararın Resmî Gazete tarihi ve sayısı bulunursa bu G2 olur. https://www.memurlar.net/haber/1019382/uretim-artacak-ithalat-50-azalacak.html
- **G1, finans.mynet.com:** Sivas'ta 2022'de ayçiçeğinin (yağlık ve çerezlik birlikte) önceki yılların çok üstünde bir alana ekildiğini yazıyor. Ölçü birimi metinde dönüm ve hektar arasında karışık, sayı kullanılmadı. https://finans.mynet.com/haber/detay/ekonomi/aycicek-yaginda-yeni-hamle-rekolte-artisi-indirim-getirecek/448940/

**İl eşleşmesi:**
- Kaynaklı: Yozgat (il müdürü, sayı tutuyor), Karabük (destek kapsamına alındı), Sivas (destek kapsamı ve il haberi).
- **Kaynak bulunamadı:** Isparta (25 dekarlık taban), Erzincan, Manisa, Erzurum, Muş, Denizli, Uşak, Burdur, Nevşehir.
  - Erzincan için bulunan haber 2023–2024 dönemini anlatıyor; 2022 için kullanılmadı.

**Not:** KARAR_LISTESI'ne göre iki grup birlikte karara bağlanırsa yaklaşık 11 hücre açılıyor; tek başına biri 0–1 hücre açıyor.

---

## Editör kararları (9 Aralık 2026)

Editör #170'e 15 kayıt için `doğru:` yazdı (tek anahtar; grup kararı yok). Dayanak, Zeynep'in il il önerisinin A kademesi: il adıyla, ürünüyle ve yönüyle kaynak var.
- **Arpa verimi 2022:** Konya, Kırıkkale, Kırşehir. Kaynak 2021'in düşük tabanını anlatıyor; 2022 değeri ilin kendi medyanına yakın. Dolaylı kanıt.
- **Arpa verimi 2025:** Karaman, Kayseri, Kilis, Konya, Mardin, Şanlıurfa.
- **Mercimek üretimi 2025:** Kilis, Mardin.
- **Ayçiçeği 2022, alan ve üretim:** Sivas, Yozgat.

Eşitleme sonucu (9 Aralık, server-sync): 15 karar okundu; sıçrama işaretli 13.177 → 13.162; hücre kapsamı 13.282 → 13.290 (%92,1); hücrelerinin ≥%90'ı kapsanan il 61 → 63. Eşitleme ve hedef raporu aynı sayıyı veriyor.

Bekleyenler: B kademesi (yalnız genel ya da iddia düzeyinde kaynak: TBMM önergesi; Gaziantep mercimekte büyüklük uyuşmuyor; Karabük ayçiçeği) ve kaynaksız C kademesi (şeker pancarının 10 ilinin hepsi dahil).

## Editöre sorular (öneri değil, seçenek)

1. **Grup kararı mı, il kararı mı?** Hiçbir grupta bütün iller kaynaklı değil. Karar biçimi tek anahtara da izin veriyor; kaynaklı iller tek tek `doğru:` alabilir, kalanlar bekler. Grup bütün olarak kabul edilirse kaynaksız iller de sayılır.
2. **Şeker pancarı 2023:** il değerleri revize edilmiş bir ulusal toplama ait. Revizyonun il dağılımı için TÜİK'e yöntem sorusu gönderilmez (plan kuralı). İl tarım müdürlüğü ya da fabrika (Susurluk, Alpullu, Ağrı/Iğdır bölgesi) kaynağı ayrıca aranabilir.
3. **Bir sonraki tur:** MGM 2025 iklim raporu ile il yağış sağlaması (grup 2–3), Resmî Gazete'de ayçiçeği havza kararının kendisi (G2).

Bu dosyadaki sayıların hepsi ya MEDAS dosyasından okundu ya da yanındaki adreste geçiyor.
