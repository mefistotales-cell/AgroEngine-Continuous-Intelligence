# Brief karşılaştırması

9 Aralık 2026. Dal `ai/codex/tarimsal-teknoloji`, PR #238. Brief'teki 17 bölüm, daldaki dosyalarla karşılaştırıldı. Durum bu turdaki kod ve kayıtlar içindir. Sayılar `python -m app.agtech_records` çıktısıdır. Hedef tutmayan sayım şişirilmedi.

Durum sözcükleri: **karşılandı** kural ve kayıt birlikte duruyor. **kısmi** iskelet veya aday var, hüküm ya da hedef eksik. **eksik** istenen kayıt bu depoda yok.

## Sayımlar

```json
{
  "teknoloji_kaydi": 20,
  "olculmus_alan": 2,
  "trl_bilinen": 3,
  "dogrulanmis_teknoloji_kaynagi": 5,
  "yeniden_okunmamis_alinti": 4,
  "bibliyografik_aday": 842,
  "openalex_doi": 1460,
  "mecra_kimligi": 694,
  "kesif_satiri": 108,
  "pilot_protokolu": 20,
  "proje_fisi": 10,
  "il_on_eleme_satiri": 1620,
  "hedef_kaynak": 300,
  "hedef_konu": 500,
  "hedef_kayit": 1000,
  "hedef_pilot": 20,
  "hedef_il": 81,
  "hedef_proje": 10,
  "publish_enabled": false
}
```

| Ne sayıldı | Adet | Nasıl okunur |
|---|---:|---|
| Şemalı teknoloji kaydı | 20 | Pilot protokolü. 3 kaydın kaynağı yeniden okundu (hayvancılık pilotları 13, 14, 15), 17 kaydınki okunmadı. |
| Ölçülmüş ekonomi alanı | 2 | Kayıt içindeki capex, opex, su, enerji, girdi, verim, geri ödeme. Akıllı yemlemede yem gideri düşüşü (tek sürü, ABD), sıcaklık stresinde süt verimi (30 çiftlik gözlemi, İtalya); ikisi de bağımsız saha, Türkiye ölçümü değil. |
| Bilinen TRL | 3 | Pilot 13, 14, 15: TRL 9, dayanak `datasets/agtech/kaynak_dogrulama.json`. Diğer 17 kayıt `bilinmiyor`. |
| Doğrulanmış teknoloji kaynağı | 5 | Tanım: kaynak sayfası yeniden okunmuş ve kayda işlenmiş; açılamayan adres sayılmaz. Hedef 300. |
| El kitabı alıntısı | 4 | `datasets/agtech/quoted_claims.json`. Yeniden okunmadı, ölçüm sayılmaz. |
| Bibliyografik aday | 842 | OpenAlex başlık elemesi. Yöntem doğrulanmadı. Hedef 500 doğrulanmış konu için bu adaylar yetmez. |
| OpenAlex DOI | 1460 | Örneklem. Tekrarlar DOI ile birleşmiş durumda. |
| Mecra kimliği | 694 | OpenAlex kaynak kimliği ve örnek DOI. Teknoloji performansı değil. |
| Keşif satırı | 108 | Kurum, dergi, fuar, patent adayı. Durum: editör eşleştirmesi gerekli. |
| Pilot protokolü | 20 | Hedef 20 protokol var. Ekonomik hesapların çoğu boş. |
| Proje fişi | 10 | Hedef 10 fiş var. Bütçe boş, uygunluk `bilinmiyor`. |
| İl ön eleme satırı | 1620 | 81 il x 20 pilot. Uygunluk hükmü yok. |

Birincil alan kaydı 19 alanda var. Yapay zekâ ve uydu, sulama ile değişken oranlı gübrelemenin ek alanı olarak geçiyor. Kaydı olmayan 14 alan: hassas tarım, tarım dronları, IoT, otonom traktörler, topraksız ve dikey tarım, biyolojik mücadele, yeni nesil gübreler, tarımsal biyoteknoloji, tohum ve bitki ıslahı, su geri kazanımı, hayvan takip sistemleri, hayvancılıkta erken hastalık tespiti, tarımsal lojistik, ürün izlenebilirliği.

## Kaynak doğrulama, 9 Aralık 2026 gece

`datasets/agtech/kaynak_dogrulama.json`. Hayvancılıkla ortak üç pilotun kaynağı açıldı (robots.txt izinli):

- 13 Akıllı yemleme: Chase ve Fortina (2023) derleme; kendi ölçümü yok, aktarılan çiftlik çalışmaları ağırlıkla ABD. Pilot metniyle tutuyor. Yatırım ve geri ödeme yok.
- 14 Robotik sağım: Gargiulo ve ark. (2020), Avustralya, 14 robotlu ve 100 konvansiyonel çiftlik, 2015–2018; kârlılık göstergeleri anlamlı farklı değil. Pilot metniyle kısmen: "130–360 inek" aralığı özette yok, tam metin açılmadı.
- 15 Sıcaklık stresi: Gottardo ve ark. (2005), Padova, 30 çiftlik gözlemi; fan + duşlamada süt verimi %5,0 yüksek. Pilot metniyle tutuyor; neden-sonuç kurulmaz.

Ölçüler ve TRL kayda yalnız bu dosyadan girer. Doğrulanamayan her ayrıntı satırın `dogrulanmadi` listesindedir.

## Bölümler

| # | Brief | Durum |
|---|---|---|
| 1 | Amaç | kısmi |
| 2 | 35 teknoloji alanı | kısmi |
| 3 | Türkiye kurumları | kısmi |
| 4 | Dünya kurumları | kısmi |
| 5 | Dergiler ve keşif dizinleri | kısmi |
| 6 | Haber ve sektör | kısmi |
| 7 | Patent ve açık kaynak | kısmi |
| 8 | TRL | kısmi |
| 9 | Teknoloji kayıt alanları | kısmi |
| 10 | Türkiye uyarlama motoru | kısmi |
| 11 | Ekonomi motoru | kısmi |
| 12 | 100 puan | karşılandı |
| 13 | 20 pilot | kısmi |
| 14 | Proje önerileri | kısmi |
| 15 | Sürekli izleme | kısmi |
| 16 | Mevcut motorlarla entegrasyon | karşılandı |
| 17 | Sayısal hedefler | eksik |

### 1. Amaç. Kısmi

Katman haber akışı kurmaz. Pilotlar problemi, deneme düzenini, ölçütü ve başarısızlık koşulunu yazar (`datasets/agtech/pilots.json`, `scripts/agtech_handbook.py`). Üretici kazancı ve çalışma koşulu çoğu kayıtta henüz ölçülmüş sayı değildir. Sürekli bilimsel ve ekonomik değerlendirme döngüsü iş akışında tam metin indirmeden bibliyografik aday üretir.

### 2. Teknoloji alanları. Kısmi

35 ad `docs/agtech/ALANLAR.md` ve `config/agtech.json` içindedir. 20 pilot kaydı 19 birincil alana bağlanır (`app/agtech_records.py`). Yukarıdaki 14 alanın kaydı yoktur. Boş alan için uydurma kart açılmadı.

### 3. Türkiye kurumları. Kısmi

TAGEM, TÜBİTAK, TÜBİTAK MAM, KOSGEB, TKDK, TİGEM, TÜİK, DSİ, TÜRKPATENT, TARMAKBİR, Çukurova Üniversitesi Ziraat Fakültesi, Mersin Teknopark, Tarım Kredi Kooperatifleri ve tarım teknolojisi girişimleri `datasets/agtech/source_discovery.json` içindedir. 108 satırın tamamının durumu `arama_sonucu_editör_eşleştirmesi_gerekli`. Araştırma, proje, yayın, veri ve teknoloji transferi bölümleri `bilinmiyor` (`institution_channels`). Üniversite prototipi, saha denemesi ve patent izleri boştur. Üç tez adayı ticari durumu `bilinmiyor` ile `ticarilesmemis_arastirma` izine yazıldı (`turkey_tracks`, `datasets/agtech/turkiye_okumalari.json`). Tarım makineleri araştırma merkezleri ve ziraat fakülteleri tek tek kataloglanmadı.

### 4. Dünya kurumları. Kısmi

Brief'teki FAO, CGIAR, CIMMYT, IRRI, ICARDA, CABI, Dünya Bankası, OECD, WIPO, ESA, NASA, Copernicus, USDA birimleri, adı geçen üniversiteler, AAFC, Wageningen, INRAE, Fraunhofer, DLG, Thünen, Teagasc, EIP-AGRI, CORDIS, Horizon Europe, Agroscope, CAAS, CAS, NARO, RDA, ICAR, IIT, Embrapa, INTA, INIA Uruguay, INIA Şili, CSIRO, GRDC, AgResearch, DairyNZ, ABARES, AATF, AGRA, KALRO, ARC Güney Afrika ve IITA keşif listesindedir. Her kurum için beş alt bölüm adresi ayrı kaynak olarak doğrulanmadı. Sayfalar editör eşleştirmesi bekler.

### 5. Dergiler. Kısmi

Brief'teki dergi ve dizin adları keşif listesindedir. OpenAlex örnekleminde 694 mecra kimliği ve 1460 DOI vardır (`datasets/agtech/openalex_venues.json`, `datasets/agtech/openalex_snapshot.json`). Crossref, DOAJ ve Semantic Scholar için salt okunur istemci `app/agtech_ip.py` içindedir ve robots kapısına bağlıdır. AGRIS kapalıdır. DergiPark, TR Dizin ve YÖK Tez otomatik taranmadı.

### 6. Haber ve sektör. Kısmi

Future Farming, AgFunderNews, Precision Farming Dealer, Farm Progress, Farmers Weekly, Farm Journal, The Robot Report, Successful Farming, Dairy Global, All About Feed, Agritechnica, World Ag Expo, EIMA ve EuroTier keşif listesindedir. `haber` kaynak türü bağımsız kanıt sayılmaz (`app/agtech_evidence.py`). Aynı haber adresi `collapse` ile birleşir. Bu turda haber kaydı toplanmadı.

### 7. Patent ve açık kaynak. Kısmi

Kayıt alanları: patent durumu, lisans, donanım bedeli, bakım, ticarileşme sınırı. Hepsi 20 kayıtta `bilinmiyor`. GitHub ve Zenodo salt okunur aranabilir. Google Patents, Espacenet, WIPO PATENTSCOPE, TÜRKPATENT, OSF ve Open Hardware Repository `config/agtech.json` içinde `kapali`. Anahtar depoya konmadı, sayfa taranmadı. Patent ailesi ve çalışma sürümü birleştirme `app/agtech_ip.py` içindedir. Depoda patent kaydı yoktur. Zenodo'ya yayın yok.

### 8. TRL. Kısmi

`trl_value` 1-9 tam sayı ve dayanak ister. Kanıt yoksa değer `bilinmiyor`. Pazar ürünü işareti, TRL 8 altı ve zayıf kaynak türünde hata verir (`market_guard`). 17 kaydın TRL'si `bilinmiyor`; pilot 13, 14, 15 TRL 9 (dayanaklı). Pazar ürünü işareti kapalı. Kağıt prototip ürün diye yazılmadı.

### 9. Kayıt alanları. Kısmi

Ad, ülke, geliştirici, tarih, problem, ilke, kullanım, tür, TRL, yatırım, işletme, işçilik, su, enerji, girdi, verim, kalite, geri ödeme, ölçek, iklim ve arazi, Türkiye uyumu, kanıt düzeyi, patent, lisans, kaynak, belirsizlik ve olumsuz sonuç şemada vardır. 20 kayıtta problem, kullanım, belirsizlik ve birincil kaynak pilot metninden gelir. Sayısal alanların 2 tanesi kaynaklıdır (pilot 13 ve 15, yurt dışı saha). Olumsuz sonuç yalnız robotik sağım kaydında, kaynak metnindeki "anlamlı fark bulunmadı" cümlesiyle durur. Dört el kitabı alıntısı ölçüm değildir.

### 10. Türkiye uyarlama motoru. Kısmi

`province_matrix` 81 il ve 20 pilot için 1620 satır üretir. Katmanlar: AgERA5 yıllık yağış ve sıcaklık, sulama pilotlarında ET0, SoilGrids varlık bayrağı, MEDAS son pozitif üretim yılı, 2001 sulama bayrağı, sıcaklık stresi pilotunda temmuz THI modeli. 2001 sulama güncel su hakkı değildir. SoilGrids ve AgERA5 model türevidir. Hayvan varlığı, küçük üretici ödeme gücü, yerli üretim, ithal bağımlılık, mevcut ekipman, servis ve eğitim, mevzuat ve ölçek finansı `bilinmiyor`. Uygunluk `ön eleme` veya `veri yetersiz` olur. Satır `uygun` yazılmaz. Sağım ve yemleme ekonomisi bu tabloda hesaplanmaz.

### 11. Ekonomi motoru. Kısmi

Ortak motor `app/economics.py` NBD, İVO, geri ödeme ve iskontolu geri ödemeyi hesaplar. `scenario` dekar başına yatırım ve tasarruf, yıllık net fayda, ROI, kredi taksiti ve başabaş ölçeğini ekler. `matrix` küçük, orta ve büyük ile kötümser, temel ve iyimser hücrelerini ister. Talep sınıfları ayrı durur; üretici beyanı ile bağımsız saha sonucu toplanamaz (`blend`). Eksik işçilik, su, enerji veya maliyet değişimi `bilinmiyor` kalır ve NBD'ye eklenmez. Güneşli sulama el kitabı 9 hücreyi model varsayımı olarak kurar (`scripts/agtech_handbook.py`). Bu hücreler bağımsız saha sonucu değildir. Başka pilot için kaynaklı TL hesabı yoktur.

### 12. Puan. Karşılandı

Ağırlıklar ekonomi 25, Türkiye uyumu 20, kanıt 15, olgunluk 10, çevre 10, erişim 10, yerli üretim 5, bakım 5. Toplam 100. Her puan kaynak ve gerekçe ister. Eksik boyutta toplam boş kalır (`app/agtech.py` `score`). TRL bilinmiyorsa olgunluk puanı üretilmez. Yatırım tavsiyesi `verilmez` (`investment_gate`). Tam puanlı teknoloji yoktur çünkü kanıt boyutları için kaynaklı puan girilmedi. Bu, kuralın boş puana izin vermemesidir.

### 13. Yirmi pilot. Kısmi

Yirmi protokolün hepsi dünya bulgusu, Türkiye deneme düzeni, ölçüt, ekonomi cümlesi, risk ve bir kaynak taşır (`datasets/agtech/pilots.json`). Ek okuma listesi ve Türkiye okuma adayları ayrı dosyalardadır. Sayısal ekonomi, güneşli sulama model varsayımı dışında yoktur. Altı karar sorusu proje fişlerine bağlandı, yirmi pilotun her birine ayrı kanıtlı cevap yazılmadı.

### 14. Proje önerileri. Kısmi

On fiş problem, düzen, malzeme, ekip, bakım, başarı ölçütü, risk, bütçe yöntemi ve incelenecek programı yazar (`datasets/agtech/projects.json`). `capex_TRY` boştur. Altı soruda yatırım maliyeti `kanıt gerekli` döner (`decision_sheet`). Finansman defteri beş programı listeler, uygunluk `bilinmiyor` (`datasets/agtech/funding_watch.json`, `docs/agtech/FINANSMAN.md`). Çağrı metni bu turda yeniden okunmadı.

### 15. Sürekli izleme. Kısmi

Diller: tr, en, de, fr, es, pt, zh, ja, ko (`datasets/agtech/language_watch.json`). Günlük, haftalık ve aylık rapor araştırma kuyruğu, patent, başarısız saha, maliyet değişimi ve finansman defterini ayırır (`app/agtech_watch.py`, `app/agtech_catalog.py`). Patent, başarısız saha ve maliyet değişimi listeleri boş şablonla durur. Finansman defteri pencere süzümü değildir. Başlık tekrarı yayın kuyruğunda düşülür. Patent ailesi, çalışma sürümü ve haber adresi `collapse` ile birleşir. Zamanlanmış iş (`.github/workflows/agtech-research.yml`) OpenAlex sorgusunu İngilizce çalıştırır, salt okur, yayınlamaz. Dokuz dil iş akışına bağlanmadı.

### 16. Entegrasyon. Karşılandı

Kayıtlar ortak bilgi hazinesine `knowledge.entry` ile gider. Ekonomi ortak `economics` modülündedir. Keşif planı `research_network.plan` kullanır. Kaynak adresi `valid_source`, dış çağrı `robots_gate` kapısındadır. `publish_enabled` false. Mevcut iş akışı dosyalarına dokunulmadı. Agtech iş akışı içerik yazma izni vermez ve ürünü artefakt olarak saklar. Sağım ve akıllı yemleme için ayrı ekonomi modülü açılmadı. İl ve OpenAlex testleri depodaki dosyalarla çalışır.

### 17. Hedefler. Eksik

300 doğrulanmış teknoloji kaynağı: 5. 500 doğrulanmış araştırma konusu: 842 başlık adayı var, yöntem incelemesi yok, hedef tutmadı. 1000 kaynaklı teknoloji kaydı: 20. 20 kapsamlı pilot: 20 protokol var, kapsamlı ekonomik hesap yok. 81 il uygunluk değerlendirmesi: ön eleme var, veri yeterliliği hüküm için yetmiyor. 10 düşük maliyetli yerli proje: 10 fiş var, bütçe ve yerli üretim kanıtı yok. Kalite, sayıyı doldurmak için düşürülmedi.
