# Türkiye 250 kaynak bilgi ağı: envanter (Aşama 1)

Bu dosya `scripts/turkiye_250_sayim.py` ile üretilir; elle düzenlenmez. Hedef listesi `config/turkiye_250.json`.
Sunucu durumu: data dalı `archive/server-status.json`, 20261213T090545Z.

Hedef **250**, talimatta adı geçen **246** kurum, kanalı olan **107**, kayıtlı ama sunucuda okunamayan **4**, kanalı olmayan **135**. Kalan 4 kurum resmî listelerden doğrulanarak seçilecek.

| Kategori | Hedef | Listede | Kanalda | Sunucuda okunamadı | Eksik |
|---|---|---|---|---|---|
| Merkezi kamu kurumları | 25 | 25 | 11 | 4 | 10 |
| Tarımsal araştırma enstitüleri | 30 | 26 | 0 | 0 | 26 |
| Üniversiteler | 35 | 35 | 35 | 0 | 0 |
| Bilimsel dergiler | 30 | 30 | 29 | 0 | 1 |
| Ticaret borsaları | 35 | 35 | 6 | 0 | 29 |
| İl tarım müdürlükleri | 25 | 25 | 0 | 0 | 25 |
| Kalkınma ajansları | 15 | 15 | 6 | 0 | 9 |
| Üretici birlikleri ve kooperatifler | 15 | 15 | 4 | 0 | 11 |
| Tarım teknolojisi kuruluşları | 10 | 10 | 1 | 0 | 9 |
| Meslek kuruluşları | 10 | 10 | 3 | 0 | 7 |
| Tarımsal haber ve ekonomi kaynakları | 20 | 20 | 12 | 0 | 8 |
| **Toplam** | 250 | 246 | 107 | 4 | 135 |

## Merkezi kamu kurumları

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Tarım ve Orman Bakanlığı | sunucuda okunamadı | Tarım ve Orman Bakanlığı |
| TÜİK | kanalda | TÜİK, tuik_sdmx |
| TAGEM | sunucuda okunamadı | TAGEM |
| TEPGE | eksik | - |
| DSİ | sunucuda okunamadı | DSİ |
| MGM | kanalda | mgm, mgm_zirai |
| TMO | sunucuda okunamadı | TMO |
| TİGEM | kanalda | TİGEM |
| TKDK | kanalda | TKDK |
| TÜBİTAK | kanalda | TÜBİTAK |
| KOSGEB | eksik | - |
| Et ve Süt Kurumu | eksik | - |
| TCMB | kanalda | TCMB |
| TARSİM | eksik | - |
| TÜRİB | kanalda | TÜRİB |
| Ticaret Bakanlığı | kanalda | Ticaret Bakanlığı |
| Sanayi ve Teknoloji Bakanlığı | eksik | - |
| Enerji ve Tabii Kaynaklar Bakanlığı | eksik | - |
| EPDK | eksik | - |
| EPİAŞ | eksik | - |
| Strateji ve Bütçe Başkanlığı | kanalda | SBB |
| Resmî Gazete | eksik | - |
| TÜRKPATENT | kanalda | TÜRKPATENT |
| Orman Genel Müdürlüğü | eksik | - |
| YÖK | kanalda | YÖK |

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
| Toprak Su Dergisi | eksik | - |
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
| Adana Ticaret Borsası | kanalda | adanatb |
| Gaziantep Ticaret Borsası | kanalda | gtb |
| Polatlı Ticaret Borsası | kanalda | ptb |
| Konya Ticaret Borsası | eksik | - |
| Mersin Ticaret Borsası | kanalda | mtb |
| Tarsus Ticaret Borsası | eksik | - |
| Şanlıurfa Ticaret Borsası | eksik | - |
| Diyarbakır Ticaret Borsası | eksik | - |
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
| Kayseri Ticaret Borsası | eksik | - |
| Sivas Ticaret Borsası | eksik | - |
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
| Çukurova Kalkınma Ajansı | kanalda | Çukurova Kalkınma Ajansı |
| Doğu Akdeniz Kalkınma Ajansı | eksik | - |
| Karacadağ Kalkınma Ajansı | kanalda | Karacadağ Kalkınma Ajansı |
| İpekyolu Kalkınma Ajansı | eksik | - |
| Mevlana Kalkınma Ajansı | eksik | - |
| Ahiler Kalkınma Ajansı | eksik | - |
| Orta Anadolu Kalkınma Ajansı | eksik | - |
| Batı Akdeniz Kalkınma Ajansı | eksik | - |
| Güney Ege Kalkınma Ajansı | kanalda | Güney Ege Kalkınma Ajansı |
| Zafer Kalkınma Ajansı | kanalda | Zafer Kalkınma Ajansı |
| İzmir Kalkınma Ajansı | kanalda | İzmir Kalkınma Ajansı |
| Trakya Kalkınma Ajansı | eksik | - |
| Güney Marmara Kalkınma Ajansı | kanalda | Güney Marmara Kalkınma Ajansı |
| Orta Karadeniz Kalkınma Ajansı | eksik | - |
| Kuzeydoğu Anadolu Kalkınma Ajansı | eksik | - |

## Üretici birlikleri ve kooperatifler

| Kurum | Durum | Kayıt / kanal |
|---|---|---|
| Türkiye Tarım Kredi Kooperatifleri | eksik | - |
| Ulusal Süt Konseyi | kanalda | Ulusal Süt Konseyi |
| TÜSEDAD | kanalda | TÜSEDAD |
| SETBİR | kanalda | SETBİR |
| TÜRKİYEM-BİR | eksik | - |
| BESD-BİR | eksik | - |
| YUM-BİR | eksik | - |
| Türkiye Damızlık Sığır Yetiştiricileri Merkez Birliği | eksik | - |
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
| TARMAKBİR | kanalda | TARMAKBİR |
| TÜBİTAK MAM | eksik | - |
| TÜBİTAK BİLGEM | eksik | - |
| TÜBİTAK TEYDEB | eksik | - |
| Çukurova Teknokent | eksik | - |
| Mersin Teknopark | eksik | - |
| ODTÜ Teknokent | eksik | - |
| İTÜ ARI Teknokent | eksik | - |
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
| TSÜAB | eksik | - |
| BİSAB | eksik | - |
| Akdeniz İhracatçı Birlikleri | eksik | - |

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

- DergiPark ağırlıklı Türkçe tarım makaleleri (OpenAlex)
- MTA
- OpenAlex Türkiye tarım makaleleri
- SGK
