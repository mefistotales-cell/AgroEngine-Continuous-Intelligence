# Türkiye 250 kaynak bilgi ağı: envanter (Aşama 1)

Bu dosya `scripts/turkiye_250_sayim.py` ile üretilir; elle düzenlenmez. Hedef listesi `config/turkiye_250.json`.
Sunucu durumu: data dalı `archive/server-status.json`, 20261222T074130Z.

Hedef **250**, talimatta adı geçen **246** kurum, kanalı olan **114**, kayıtlı ama sunucuda okunamayan **9**, kanalı olmayan **123**. Kalan 4 kurum resmî listelerden doğrulanarak seçilecek.

| Kategori | Hedef | Listede | Kanalda | Sunucuda okunamadı | Eksik |
|---|---|---|---|---|---|
| Merkezi kamu kurumları | 25 | 25 | 13 | 4 | 8 |
| Tarımsal araştırma enstitüleri | 30 | 26 | 0 | 0 | 26 |
| Üniversiteler | 35 | 35 | 35 | 0 | 0 |
| Bilimsel dergiler | 30 | 30 | 30 | 0 | 0 |
| Ticaret borsaları | 35 | 35 | 5 | 0 | 30 |
| İl tarım müdürlükleri | 25 | 25 | 0 | 0 | 25 |
| Kalkınma ajansları | 15 | 15 | 7 | 3 | 5 |
| Üretici birlikleri ve kooperatifler | 15 | 15 | 5 | 1 | 9 |
| Tarım teknolojisi kuruluşları | 10 | 10 | 2 | 1 | 7 |
| Meslek kuruluşları | 10 | 10 | 5 | 0 | 5 |
| Tarımsal haber ve ekonomi kaynakları | 20 | 20 | 12 | 0 | 8 |
| **Toplam** | 250 | 246 | 114 | 9 | 123 |

## Merkezi kamu kurumları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Tarım ve Orman Bakanlığı | kanalda | Tarım ve Orman Bakanlığı |
| TÜİK | kanalda | TÜİK, tuik_sdmx |
| TAGEM | kanalda | TAGEM |
| TEPGE | eksik | - |
| DSİ | kanalda | DSİ |
| MGM | kanalda | mgm, mgm_zirai |
| TMO | kanalda | TMO |
| TİGEM | sunucuda okunamadı | TİGEM |
| TKDK | kanalda | TKDK |
| TÜBİTAK | sunucuda okunamadı | TÜBİTAK |
| KOSGEB | eksik | - |
| Et ve Süt Kurumu | eksik | - |
| TCMB | kanalda | TCMB |
| TARSİM | eksik | - |
| TÜRİB | sunucuda okunamadı | TÜRİB |
| Ticaret Bakanlığı | kanalda | Ticaret Bakanlığı |
| Sanayi ve Teknoloji Bakanlığı | eksik | - |
| Enerji ve Tabii Kaynaklar Bakanlığı | eksik | - |
| EPDK | eksik | - |
| EPİAŞ | kanalda | EPİAŞ |
| Strateji ve Bütçe Başkanlığı | kanalda | SBB |
| Resmî Gazete | kanalda | Resmî Gazete |
| TÜRKPATENT | kanalda | TÜRKPATENT |
| Orman Genel Müdürlüğü | eksik | - |
| YÖK | sunucuda okunamadı | YÖK |

## Tarımsal araştırma enstitüleri

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Alata Bahçe Kültürleri | eksik | - |
| Doğu Akdeniz Tarımsal Araştırma | eksik | - |
| Batı Akdeniz Tarımsal Araştırma | eksik | - |
| Eğirdir Meyvecilik Araştırma | eksik | - |
| Atatürk Bahçe Kültürleri | eksik | - |
| Bahri Dağdaş Uluslararası Tarımsal Araştırma | eksik | - |
| Tarla Bitkileri Merkez Araştırma | eksik | - |
| Trakya Tarımsal Araştırma | eksik | - |
| Ege Tarımsal Araştırma | eksik | - |
| Karadeniz Tarımsal Araştırma | eksik | - |
| GAP Tarımsal Araştırma | eksik | - |
| Doğu Anadolu Tarımsal Araştırma | eksik | - |
| Toprak, Gübre ve Su Kaynakları | eksik | - |
| Zeytincilik Araştırma | eksik | - |
| İncir Araştırma | eksik | - |
| Kayısı Araştırma | eksik | - |
| Fındık Araştırma | eksik | - |
| Antepfıstığı Araştırma | eksik | - |
| Pamuk Araştırma | eksik | - |
| Mısır Araştırma | eksik | - |
| Bağcılık araştırma merkezleri | eksik | - |
| Arıcılık Araştırma | eksik | - |
| Zirai mücadele araştırma merkezleri | eksik | - |
| Veteriner kontrol enstitüleri | eksik | - |
| Hayvancılık araştırma merkezleri | eksik | - |
| Su ürünleri araştırma merkezleri | eksik | - |

## Üniversiteler

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Çukurova Üniversitesi | kanalda | Çukurova Üniversitesi |
| Ankara Üniversitesi | kanalda | Ankara Üniversitesi |
| Ege Üniversitesi | kanalda | Ege Üniversitesi |
| Akdeniz Üniversitesi | kanalda | Akdeniz Üniversitesi |
| Atatürk Üniversitesi | kanalda | Atatürk Üniversitesi |
| Selçuk Üniversitesi | kanalda | Selçuk Üniversitesi |
| Bursa Uludağ Üniversitesi | kanalda | Bursa Uludağ Üniversitesi |
| Ondokuz Mayıs Üniversitesi | kanalda | Ondokuz Mayıs Üniversitesi |
| Harran Üniversitesi | kanalda | Harran Üniversitesi |
| Tekirdağ Namık Kemal Üniversitesi | kanalda | Tekirdağ Namık Kemal Üniversitesi |
| Aydın Adnan Menderes Üniversitesi | kanalda | Aydın Adnan Menderes Üniversitesi |
| Tokat Gaziosmanpaşa Üniversitesi | kanalda | Tokat Gaziosmanpaşa Üniversitesi |
| Erciyes Üniversitesi | kanalda | Erciyes Üniversitesi |
| Dicle Üniversitesi | kanalda | Dicle Üniversitesi |
| Isparta Uygulamalı Bilimler Üniversitesi | kanalda | Isparta Uygulamalı Bilimler Üniversitesi |
| Kahramanmaraş Sütçü İmam Üniversitesi | kanalda | Kahramanmaraş Sütçü İmam Üniversitesi |
| Hatay Mustafa Kemal Üniversitesi | kanalda | Hatay Mustafa Kemal Üniversitesi |
| Niğde Ömer Halisdemir Üniversitesi | kanalda | Niğde Ömer Halisdemir Üniversitesi |
| Mersin Üniversitesi | kanalda | Mersin Üniversitesi |
| Eskişehir Osmangazi Üniversitesi | kanalda | Eskişehir Osmangazi Üniversitesi |
| Van Yüzüncü Yıl Üniversitesi | kanalda | Van Yüzüncü Yıl Üniversitesi |
| Bingöl Üniversitesi | kanalda | Bingöl Üniversitesi |
| Siirt Üniversitesi | kanalda | Siirt Üniversitesi |
| Kırşehir Ahi Evran Üniversitesi | kanalda | Kırşehir Ahi Evran Üniversitesi |
| Bolu Abant İzzet Baysal Üniversitesi | kanalda | Bolu Abant İzzet Baysal Üniversitesi |
| Çanakkale Onsekiz Mart Üniversitesi | kanalda | Çanakkale Onsekiz Mart Üniversitesi |
| Uşak Üniversitesi | kanalda | Uşak Üniversitesi |
| Yozgat Bozok Üniversitesi | kanalda | Yozgat Bozok Üniversitesi |
| Kafkas Üniversitesi | kanalda | Kafkas Üniversitesi |
| Burdur Mehmet Akif Ersoy Üniversitesi | kanalda | Burdur Mehmet Akif Ersoy Üniversitesi |
| Aksaray Üniversitesi | kanalda | Aksaray Üniversitesi |
| Kastamonu Üniversitesi | kanalda | Kastamonu Üniversitesi |
| Recep Tayyip Erdoğan Üniversitesi | kanalda | Recep Tayyip Erdoğan Üniversitesi |
| Ordu Üniversitesi | kanalda | Ordu Üniversitesi |
| Giresun Üniversitesi | kanalda | Giresun Üniversitesi |

## Bilimsel dergiler

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Turkish Journal of Agriculture and Forestry | kanalda | Turkish Journal of Agriculture and Forestry |
| Turkish Journal of Veterinary and Animal Sciences | kanalda | Turkish Journal of Veterinary and Animal Sciences |
| Anadolu Tarım Bilimleri Dergisi | kanalda | Anadolu Tarım Bilimleri Dergisi |
| Tarım Bilimleri Dergisi | kanalda | Tarım Bilimleri Dergisi |
| Çukurova Tarım ve Gıda Bilimleri Dergisi | kanalda | Çukurova Tarım ve Gıda Bilimleri Dergisi |
| Ege Üniversitesi Ziraat Fakültesi Dergisi | kanalda | Ege Üniversitesi Ziraat Fakültesi Dergisi |
| Harran Tarım ve Gıda Bilimleri Dergisi | kanalda | Harran Tarım ve Gıda Bilimleri Dergisi |
| Mediterranean Agricultural Sciences | kanalda | Mediterranean Agricultural Sciences |
| Türkiye Tarımsal Araştırmalar Dergisi | kanalda | Türkiye Tarımsal Araştırmalar Dergisi |
| Bahçe | kanalda | Bahçe |
| Bitki Koruma Bülteni | kanalda | Bitki Koruma Bülteni |
| Toprak Su Dergisi | kanalda | Toprak Su Dergisi |
| Tarım Ekonomisi Dergisi | kanalda | Tarım Ekonomisi Dergisi |
| Hayvansal Üretim | kanalda | Hayvansal Üretim |
| Kafkas Üniversitesi Veteriner Fakültesi Dergisi | kanalda | Kafkas Üniversitesi Veteriner Fakültesi Dergisi |
| Ankara Üniversitesi Veteriner Fakültesi Dergisi | kanalda | Ankara Üniversitesi Veteriner Fakültesi Dergisi |
| Yüzüncü Yıl Üniversitesi Tarım Bilimleri Dergisi | kanalda | Yüzüncü Yıl Üniversitesi Tarım Bilimleri Dergisi |
| Gıda | kanalda | Gıda |
| Akademik Gıda | kanalda | Akademik Gıda |
| Türk Tarım ve Doğa Bilimleri Dergisi | kanalda | Türk Tarım ve Doğa Bilimleri Dergisi |
| Journal of Agricultural Faculty of Gaziosmanpasa University | kanalda | Journal of Agricultural Faculty of Gaziosmanpasa University |
| Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi | kanalda | Mustafa Kemal Üniversitesi Tarım Bilimleri Dergisi |
| Tekirdağ Ziraat Fakültesi Dergisi | kanalda | Tekirdağ Ziraat Fakültesi Dergisi |
| Selcuk Journal of Agricultural and Food Sciences | kanalda | Selcuk Journal of Agricultural and Food Sciences |
| Bursa Uludağ Üniversitesi Ziraat Fakültesi Dergisi | kanalda | Bursa Uludağ Üniversitesi Ziraat Fakültesi Dergisi |
| Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi | kanalda | Kahramanmaraş Sütçü İmam Üniversitesi Tarım ve Doğa Dergisi |
| Turkish Journal of Agriculture - Food Science and Technology | kanalda | Turkish Journal of Agriculture - Food Science and Technology |
| Turkish Journal of Fisheries and Aquatic Sciences | kanalda | Turkish Journal of Fisheries and Aquatic Sciences |
| Ege Journal of Fisheries and Aquatic Sciences | kanalda | Ege Journal of Fisheries and Aquatic Sciences |
| Uludağ Arıcılık Dergisi | kanalda | Uludağ Arıcılık Dergisi |

## Ticaret borsaları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Adana Ticaret Borsası | eksik | - |
| Gaziantep Ticaret Borsası | eksik | - |
| Polatlı Ticaret Borsası | eksik | - |
| Konya Ticaret Borsası | eksik | - |
| Mersin Ticaret Borsası | eksik | - |
| Tarsus Ticaret Borsası | eksik | - |
| Şanlıurfa Ticaret Borsası | eksik | - |
| Diyarbakır Ticaret Borsası | kanalda | Diyarbakır Ticaret Borsası |
| Kızıltepe Ticaret Borsası | eksik | - |
| Hatay Ticaret Borsası | eksik | - |
| Osmaniye Ticaret Borsası | eksik | - |
| Kahramanmaraş Ticaret Borsası | eksik | - |
| İzmir Ticaret Borsası | kanalda | İzmir Ticaret Borsası |
| Aydın Ticaret Borsası | eksik | - |
| Manisa Ticaret Borsası | eksik | - |
| Balıkesir Ticaret Borsası | eksik | - |
| Bursa Ticaret Borsası | eksik | - |
| Bandırma Ticaret Borsası | eksik | - |
| Edirne Ticaret Borsası | eksik | - |
| Tekirdağ Ticaret Borsası | eksik | - |
| Kırklareli Ticaret Borsası | eksik | - |
| Eskişehir Ticaret Borsası | eksik | - |
| Afyonkarahisar Ticaret Borsası | eksik | - |
| Kayseri Ticaret Borsası | kanalda | Kayseri Ticaret Borsası |
| Sivas Ticaret Borsası | kanalda | Sivas Ticaret Borsası |
| Yozgat Ticaret Borsası | eksik | - |
| Çorum Ticaret Borsası | eksik | - |
| Tokat Ticaret Borsası | eksik | - |
| Samsun Ticaret Borsası | kanalda | Samsun Ticaret Borsası |
| Nusaybin Ticaret Borsası | eksik | - |
| Karaman Ticaret Borsası | eksik | - |
| Aksaray Ticaret Borsası | eksik | - |
| Niğde Ticaret Borsası | eksik | - |
| Erzurum Ticaret Borsası | eksik | - |
| Antalya Ticaret Borsası | eksik | - |

## İl tarım müdürlükleri

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Adana İl Tarım ve Orman Müdürlüğü | eksik | - |
| Mersin İl Tarım ve Orman Müdürlüğü | eksik | - |
| Hatay İl Tarım ve Orman Müdürlüğü | eksik | - |
| Osmaniye İl Tarım ve Orman Müdürlüğü | eksik | - |
| Antalya İl Tarım ve Orman Müdürlüğü | eksik | - |
| Konya İl Tarım ve Orman Müdürlüğü | eksik | - |
| Şanlıurfa İl Tarım ve Orman Müdürlüğü | eksik | - |
| Diyarbakır İl Tarım ve Orman Müdürlüğü | eksik | - |
| Gaziantep İl Tarım ve Orman Müdürlüğü | eksik | - |
| Mardin İl Tarım ve Orman Müdürlüğü | eksik | - |
| İzmir İl Tarım ve Orman Müdürlüğü | eksik | - |
| Aydın İl Tarım ve Orman Müdürlüğü | eksik | - |
| Manisa İl Tarım ve Orman Müdürlüğü | eksik | - |
| Balıkesir İl Tarım ve Orman Müdürlüğü | eksik | - |
| Bursa İl Tarım ve Orman Müdürlüğü | eksik | - |
| Tekirdağ İl Tarım ve Orman Müdürlüğü | eksik | - |
| Edirne İl Tarım ve Orman Müdürlüğü | eksik | - |
| Samsun İl Tarım ve Orman Müdürlüğü | eksik | - |
| Tokat İl Tarım ve Orman Müdürlüğü | eksik | - |
| Amasya İl Tarım ve Orman Müdürlüğü | eksik | - |
| Kayseri İl Tarım ve Orman Müdürlüğü | eksik | - |
| Niğde İl Tarım ve Orman Müdürlüğü | eksik | - |
| Aksaray İl Tarım ve Orman Müdürlüğü | eksik | - |
| Erzurum İl Tarım ve Orman Müdürlüğü | eksik | - |
| Kahramanmaraş İl Tarım ve Orman Müdürlüğü | eksik | - |

## Kalkınma ajansları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Çukurova Kalkınma Ajansı | sunucuda okunamadı | Çukurova Kalkınma Ajansı |
| Doğu Akdeniz Kalkınma Ajansı | kanalda | Doğu Akdeniz Kalkınma Ajansı |
| Karacadağ Kalkınma Ajansı | kanalda | Karacadağ Kalkınma Ajansı |
| İpekyolu Kalkınma Ajansı | kanalda | İpekyolu Kalkınma Ajansı |
| Mevlana Kalkınma Ajansı | eksik | - |
| Ahiler Kalkınma Ajansı | kanalda | Ahiler Kalkınma Ajansı |
| Orta Anadolu Kalkınma Ajansı | eksik | - |
| Batı Akdeniz Kalkınma Ajansı | kanalda | Batı Akdeniz Kalkınma Ajansı |
| Güney Ege Kalkınma Ajansı | sunucuda okunamadı | Güney Ege Kalkınma Ajansı |
| Zafer Kalkınma Ajansı | kanalda | Zafer Kalkınma Ajansı |
| İzmir Kalkınma Ajansı | kanalda | İzmir Kalkınma Ajansı |
| Trakya Kalkınma Ajansı | eksik | - |
| Güney Marmara Kalkınma Ajansı | sunucuda okunamadı | Güney Marmara Kalkınma Ajansı |
| Orta Karadeniz Kalkınma Ajansı | eksik | - |
| Kuzeydoğu Anadolu Kalkınma Ajansı | eksik | - |

## Üretici birlikleri ve kooperatifler

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Türkiye Tarım Kredi Kooperatifleri | eksik | - |
| Ulusal Süt Konseyi | kanalda | Ulusal Süt Konseyi |
| TÜSEDAD | sunucuda okunamadı | TÜSEDAD |
| SETBİR | kanalda | SETBİR |
| TÜRKİYEM-BİR | eksik | - |
| BESD-BİR | eksik | - |
| YUM-BİR | kanalda | YUM-BİR |
| Türkiye Damızlık Sığır Yetiştiricileri Merkez Birliği | kanalda | Türkiye Damızlık Sığır Yetiştiricileri Merkez Birliği |
| Türkiye Damızlık Koyun Keçi Yetiştiricileri Merkez Birliği | eksik | - |
| Türkiye Arı Yetiştiricileri Merkez Birliği | kanalda | Türkiye Arı Yetiştiricileri Merkez Birliği |
| ÇUKOBİRLİK | eksik | - |
| TARİŞ | eksik | - |
| TRAKYABİRLİK | eksik | - |
| MARMARABİRLİK | eksik | - |
| FİSKOBİRLİK | eksik | - |

## Tarım teknolojisi kuruluşları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| TARMAKBİR | sunucuda okunamadı | TARMAKBİR |
| TÜBİTAK MAM | kanalda | TÜBİTAK MAM |
| TÜBİTAK BİLGEM | eksik | - |
| TÜBİTAK TEYDEB | eksik | - |
| Çukurova Teknokent | eksik | - |
| Mersin Teknopark | eksik | - |
| ODTÜ Teknokent | eksik | - |
| İTÜ ARI Teknokent | kanalda | İTÜ ARI Teknokent |
| Konya Teknokent | eksik | - |
| Ege Teknopark | eksik | - |

## Meslek kuruluşları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Türkiye Ziraat Odaları Birliği | kanalda | Türkiye Ziraat Odaları Birliği |
| Ziraat Mühendisleri Odası | kanalda | Ziraat Mühendisleri Odası |
| Türk Veteriner Hekimleri Birliği | kanalda | Türk Veteriner Hekimleri Birliği |
| Gıda Mühendisleri Odası | eksik | - |
| Türkiye Odalar ve Borsalar Birliği | eksik | - |
| Türkiye İhracatçılar Meclisi | eksik | - |
| TÜRKTOB | eksik | - |
| TSÜAB | kanalda | TSÜAB |
| BİSAB | eksik | - |
| Akdeniz İhracatçı Birlikleri | kanalda | Akdeniz İhracatçı Birlikleri |

## Tarımsal haber ve ekonomi kaynakları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Tarım Dünyası | kanalda | Tarım Dünyası |
| Tarımdan Haber | kanalda | Tarımdan Haber |
| TarımTürk | kanalda | TarımTürk – Genel, TarımTürk – Bitkisel üretim, TarımTürk – Ekonomi, TarımTürk – Hayvancılık |
| Agro TV | kanalda | Agro TV |
| Gıda Tarım | kanalda | Gıda Tarım |
| Tarım Pusulası | eksik | - |
| Tarımziraat | eksik | - |
| Bloomberg HT | kanalda | Bloomberg HT Tarım |
| Ekonomim | kanalda | Ekonomi Gazetesi – Tarım süzgeci |
| Dünya Gazetesi | eksik | - |
| Anadolu Ajansı | kanalda | Anadolu Ajansı Ekonomi – Tarım süzgeci |
| TRT Haber | kanalda | TRT Haber |
| NTV | kanalda | NTV |
| CNBC-e | kanalda | CNBC-e |
| İhlas Haber Ajansı | eksik | - |
| Demirören Haber Ajansı | kanalda | Demirören Haber Ajansı |
| Yeni Adana | eksik | - |
| Mersin yerel basını (seçilecek) | eksik | - |
| Konya yerel basını (seçilecek) | eksik | - |
| Şanlıurfa yerel basını (seçilecek) | eksik | - |

## Hedef listesi dışındaki Türkiye kayıtları

Kayıtta Türkiye bölgesinde olup hedef listesinde karşılığı olmayanlar (sayıma girmez, silinmez):

- Anadolu Ege Tarımsal Araştırma Enstitüsü Dergisi
- Bandırma Ticaret Borsası
- Beyaz Et Sanayicileri ve Damızlıkçıları Birliği (BESD-BİR)
- DergiPark ağırlıklı Türkçe tarım makaleleri (OpenAlex)
- Et ve Süt Kurumu (ESK)
- Etlik Veteriner Mikrobiyoloji Dergisi
- Livestock Studies (eski adı Lalahan Hayvancılık Araştırma Enstitüsü Dergisi)
- MTA
- Meyve Bilimi (MAREM)
- OpenAlex Türkiye tarım makaleleri
- SGK
- Sağlık Bakanlığı Seyahat Sağlığı
- Strateji ve Bütçe Başkanlığı Faaliyet Raporları (sp.gov.tr — TOB/TAGEM)
- TAGEM · Alata Bahçe Kültürleri Araştırma Enstitüsü
- TAGEM · Atatürk Bahçe Kültürleri Merkez Araştırma Enstitüsü (Yalova)
- TAGEM · Doğu Akdeniz Geçit Kuşağı Tarımsal Araştırma Enstitüsü (DAGTEM)
- TAGEM · Ege Tarımsal Araştırma Enstitüsü (ETAE)
- TAGEM · Gıda ve Yem Kontrol Merkez Araştırma Enstitüsü (Bursa)
- TAGEM · Karadeniz Tarımsal Araştırma Enstitüsü (KTAE)
- TAGEM · Koyunculuk Araştırma Enstitüsü
- TAGEM · Su Ürünleri Merkez Araştırma Enstitüsü (SUMAE)
- TAGEM · Zirai Mücadele Merkez Araştırma Enstitüsü (ZMMAE)
- TEPGE ürün raporları (Durum ve Tahmin)
- Tarım Ekonomisi Araştırmaları Dergisi (TEPGE)
- Yeşil Ekonomi
- Yumurta Üreticileri Merkez Birliği (YUM-BİR)

## Ek hedef: il ve ilçe ziraat odaları

250'ye girmez. Liste `config/ziraat_odalari.json` (TZOB 'Ziraat Odaları İletişim Bilgileri'; yalnız il ve ilçe).

Hedef **754** oda, kanalı olan **0**, kanalı olmayan **754**.

| İl | Oda | Kanalda | Eksik |
|---|---|---|---|
| Adana | 14 | 0 | 14 |
| Adıyaman | 9 | 0 | 9 |
| Afyonkarahisar | 16 | 0 | 16 |
| Aksaray | 5 | 0 | 5 |
| Amasya | 6 | 0 | 6 |
| Ankara | 16 | 0 | 16 |
| Antalya | 11 | 0 | 11 |
| Ardahan | 2 | 0 | 2 |
| Artvin | 6 | 0 | 6 |
| Aydın | 16 | 0 | 16 |
| Ağrı | 8 | 0 | 8 |
| Balıkesir | 17 | 0 | 17 |
| Bartın | 3 | 0 | 3 |
| Batman | 4 | 0 | 4 |
| Bayburt | 1 | 0 | 1 |
| Bilecik | 6 | 0 | 6 |
| Bingöl | 1 | 0 | 1 |
| Bitlis | 6 | 0 | 6 |
| Bolu | 8 | 0 | 8 |
| Burdur | 8 | 0 | 8 |
| Bursa | 14 | 0 | 14 |
| Çanakkale | 10 | 0 | 10 |
| Çankırı | 9 | 0 | 9 |
| Çorum | 13 | 0 | 13 |
| Denizli | 16 | 0 | 16 |
| Diyarbakır | 10 | 0 | 10 |
| Düzce | 8 | 0 | 8 |
| Edirne | 8 | 0 | 8 |
| Elazığ | 6 | 0 | 6 |
| Erzincan | 6 | 0 | 6 |
| Erzurum | 16 | 0 | 16 |
| Eskişehir | 13 | 0 | 13 |
| Gaziantep | 9 | 0 | 9 |
| Giresun | 15 | 0 | 15 |
| Gümüşhane | 4 | 0 | 4 |
| Hakkari | 3 | 0 | 3 |
| Hatay | 13 | 0 | 13 |
| Isparta | 8 | 0 | 8 |
| İstanbul | 9 | 0 | 9 |
| İzmir | 20 | 0 | 20 |
| Iğdır | 4 | 0 | 4 |
| Kahramanmaraş | 10 | 0 | 10 |
| Karabük | 6 | 0 | 6 |
| Karaman | 5 | 0 | 5 |
| Kars | 8 | 0 | 8 |
| Kastamonu | 13 | 0 | 13 |
| Kayseri | 13 | 0 | 13 |
| Kilis | 4 | 0 | 4 |
| Kocaeli | 7 | 0 | 7 |
| Konya | 25 | 0 | 25 |
| Kütahya | 13 | 0 | 13 |
| Kırklareli | 7 | 0 | 7 |
| Kırıkkale | 5 | 0 | 5 |
| Kırşehir | 7 | 0 | 7 |
| Malatya | 11 | 0 | 11 |
| Manisa | 16 | 0 | 16 |
| Mardin | 8 | 0 | 8 |
| Mersin | 8 | 0 | 8 |
| Muğla | 11 | 0 | 11 |
| Muş | 5 | 0 | 5 |
| Nevşehir | 8 | 0 | 8 |
| Niğde | 6 | 0 | 6 |
| Ordu | 18 | 0 | 18 |
| Osmaniye | 5 | 0 | 5 |
| Rize | 11 | 0 | 11 |
| Sakarya | 14 | 0 | 14 |
| Samsun | 15 | 0 | 15 |
| Siirt | 5 | 0 | 5 |
| Sinop | 6 | 0 | 6 |
| Sivas | 16 | 0 | 16 |
| Şanlıurfa | 11 | 0 | 11 |
| Şırnak | 4 | 0 | 4 |
| Tekirdağ | 8 | 0 | 8 |
| Tokat | 11 | 0 | 11 |
| Trabzon | 17 | 0 | 17 |
| Tunceli | 3 | 0 | 3 |
| Uşak | 6 | 0 | 6 |
| Van | 10 | 0 | 10 |
| Yalova | 1 | 0 | 1 |
| Yozgat | 14 | 0 | 14 |
| Zonguldak | 6 | 0 | 6 |
