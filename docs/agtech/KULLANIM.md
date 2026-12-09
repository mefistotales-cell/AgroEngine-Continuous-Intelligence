# Tarımsal teknoloji araştırması

ZIP içindeki HAZIR_RAPORLAR klasörü telefondan doğrudan okunabilir. Proje kökünde Python 3.11 veya 3.12 ile aşağıdaki komutlar çalışır.

```bash
python -m pip install -r requirements.txt
python -m app.agtech cikti --db cikti/teknoloji.duckdb
python -m app.agtech_catalog datasets/agtech/openalex_snapshot.json cikti --day 2026-12-09
python -m scripts.agtech_handbook cikti
python -m app.agtech cikti --economic-case cikti/ekonomi_girdileri.json
```

Yerel kopya üzerinden yapılan bu işlemlerde dış servise ihtiyaç yoktur. Taze literatür için tarihli ayrı bir dosya üretin. OpenAlex katalog üstverisi CC0'dır. Eserin kendisi ve yayıncı sitesinin koşulları ayrıca değerlendirilir. Günlük iş izin ve kota engelinde durur; başarısız sorgular çıktıya yazılır. https://help.openalex.org/data/licenses/

```bash
python -m app.agtech_discovery cikti/yeni.json --since 2026-11-10
python -m app.agtech_catalog cikti/yeni.json cikti/guncel
```

## Çıktıların yorumu

- Kaynak kataloğunda mecra kimliği ve örnek DOI eşleşmesi doğrulanabilir. Kurum, fuar, şirket, patent ve tez platformları için arama sonuçları ayrı bir keşif listesindedir. Her kurumun araştırma, proje, yayın, veri ve teknoloji transferi sayfaları kendi adresi, lisansı ve robots durumu belirlendikten sonra etkinleştirilir. Yayıncı sitesini otomatik taramak için izin verilmiş sayılmaz.
- Bilimsel yayın kuyruğunda DOI, başlık, yayın günü, mecra ve eldeki kurum bilgisi bulunur. Aynı başlığa veya DOI’ye sahip eserler ayıklanır. Farklı makalelerin aynı deneyden geldiği doğrulanırsa study_group, patent ailesi doğrulanırsa patent_family kullanılır. Bilinmeyen hak durumu serbest ticari kullanım anlamına gelmez.
- 81 il tablosu ürünün son pozitif üretim yılı ile iklim ve toprak veri varlığını gösterir. 2001 sulama kaydı güncel su mevcudiyeti değildir. Temmuz THI tek hücreden türetilmiş model değeridir. Ahır ölçümü, güncel su hakkı, parsel yapısı, işletme finansmanı, servis mesafesi ve teknik izinler için yerel belge gerekir. Her ürün eşleşmesi örnek ürünle sınırlıdır.
- Üretici beyanını, tedarikçi teklifini, ölçümü ve hakemli saha karşılaştırmasını ayrı tutun. Haber, patent ve fuar tanıtımı tek başına saha etkinliği veya ticari olgunluk puanı oluşturmaz. TRL 1-3 fikir, 4-5 prototip, 6-7 saha, 8-9 operasyonel aşamadır. Belge yetersizse TRL ve ölçü `bilinmiyor` yazılır.
- Ekonomik motorda yatırım başlangıçta, işletme faydaları yıl sonunda gerçekleşir. ROI yıllık net fayda / başlangıç yatırımıdır. NBD iskonto edilmiş proje akışları toplamıdır. Eşit yıllık kredi taksiti ayrı raporlanır; proje iskonto oranına faizi tekrar eklemeyin. Başabaş ölçeği için yıllıklaştırılmış sabit maliyeti birim katkı marjına bölün. Analiz farklı dönem, kur veya KDV tabanlarını otomatik uyumlaştırmaz.
- Puan ağırlıkları ekonomi 25, Türkiye uyumu 20, kanıt 15, olgunluk 10, çevre 10, erişim 10, yerlilik 5, bakım 5. Her puan bir kaynak ve gerekçe ister. Eksik boyut varken motor nihai toplamı boş bırakır.
- Günlük iş son 30 gündeki bilimsel yayınları arar. Günlük, haftalık ve aylık dosyalar örneklemdeki yayın tarihine göre hazırlanır. Patent mevzuatı, çağrı, maliyet, başarısız deneme ve kurum alt sayfaları editörün inceleme gündemindedir. Dokuz dilde başlangıç araması dosyalanmıştır. Bilimsel API'nin çalışan sorguları İngilizce terimlere dayanır.
- GitHub Actions dosyası editör birleştirdikten sonra ana dalda zamanlanabilir. Belge, sahada denenmiş yatırım projesi veya hibe uygunluk kararı olarak yayımlanmaz. Bilgi hazinesine aktarım açıkça seçilen DuckDB dosyasına yapılır.

## Bu turda eklenen kapılar

Kayıt şeması `app/agtech_records.py` içindedir. Ölçü alanları ya kaynaklı bir sayıdır ya da `bilinmiyor`. TRL 1-9 için dayanak ve kaynak birlikte gelir; kanıt yoksa değer `bilinmiyor` olur. TRL 8'in altındaki kayıt ve laboratuvar, haber, model, patent veya şirket beyanı pazar ürünü olarak yazılamaz.

Ekonomi çağrısı talep sınıfı ister: `üretici beyanı`, `bağımsız saha sonucu` veya `model varsayımı`. Üç ölçek (küçük, orta, büyük) ve üç senaryo (kötümser, temel, iyimser) `matrix` ile kurulur. Farklı sınıfların NBD'si toplanmaz. İşçilik, su ve enerji tasarrufu kaynaklıysa ayrıca yazılır; net bugünkü değere kendiliğinden eklenmez. Çıktıda yatırım tavsiyesi `verilmez` kalır.

İl tablosu AgERA5 yağış ve sıcaklık, sulama pilotlarında ET0, SoilGrids varlık bayrağı, MEDAS son pozitif üretim yılı, 2001 sulama bayrağı ve sıcaklık stresi pilotunda temmuz THI modelini kullanır. Küçük üretici ödeme gücü, yerli üretim, ithal bağımlılık, ekipman uyumu, servis, mevzuat ve işletme finansı veri yokken `bilinmiyor` kalır. Satır `uygun` diye işaretlenmez.

Patent ve açık kaynak taraması `config/agtech.json` ile sınırlıdır. GitHub, Zenodo, Crossref, DOAJ ve Semantic Scholar robots kapısından salt okunur çağrılır. Google Patents, Espacenet, WIPO PATENTSCOPE, TÜRKPATENT, OSF, Open Hardware Repository ve AGRIS bu turda kapalıdır. Zenodo'ya kayıt gönderilmez. `publish_enabled` yapılandırmada `false` kalır.

Günlük, haftalık ve aylık dosyaya dokuz dil sorgusu, patent, başarısız saha, maliyet değişimi ve finansman defteri eklenir. Finansman uygunluğu `bilinmiyor`dur. Zamanlanmış iş akışı OpenAlex sorgusunu İngilizce çalıştırır; dokuz dil listesi dosyadadır, iş akışı dokuz dile genişletilmedi.

Sayım: `python -m app.agtech_records`. Karşılaştırma notu: `docs/agtech/BRIEF_KARSILASTIRMA.md`.
