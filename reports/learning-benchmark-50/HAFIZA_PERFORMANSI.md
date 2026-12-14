# Hafıza ve geçmiş deneyim (A bölümü, görev 1–10)

Kaynak: önceki 60 araştırma — `reports/pilot-20` (20, ana dal; maliyet ve ekonomi odaklı), `pilot-science-20` (20, `ai/claude/pilot-science-20` dalı), `pilot-global-solutions-20` (20, bu dalın tabanı). Kayıtlar yalnız okundu.

## 1. Ortak bilimsel bilgiler (görev 1)

- pilot-science-20 öne çıkanları: 3-NOP ile %28–32 metan azalması (meta-analiz, 10.3168/jds.2021-21398); halofitlerle EC'de %82,9–88,3 azalma (10.3389/fmicb.2025.1565399); soya aşılamasıyla %33,2 tane verimi artışı (10.3390/agriculture16161783); arı tozlaşmasıyla meyve tutumunda %60 artış (10.1038/s41598-020-59995-0).
- pilot-global-solutions-20: 128 bulgu, 64'ü saha ya da meta-analiz düzeyinde; 10 görev tamamlandı, 10 görev kısmi.
- Birden fazla araştırmada tekrar eden ortak tema: mikrobiyal aşılama (PGPR/AMF) → kök ve verim artışı. Kanıt: pilot-science-20 görev 01, 02, 03 ve sınav görevi 24.
- Önceki araştırmalar arasında ortak DOI 8 (toplam 2158 tekil DOI).

## 2. Hata sınıfları (görev 2)

| Sınıf | Örnek | Kayıt |
|---|---|---|
| Erişim | Semantic Scholar HTTP 429 (57 deneme); Europe PMC 406 ve zaman aşımı (pilot-science-20) | D04 |
| Konu dışı yayın | tıp, turizm, yangın (5 görev) | D01 |
| Arka plan cümlesi | dünya nüfusu, pazar büyüklüğü | D02 |
| DOI = kanıt sanılması | puanlar yüksek çıktı | D03 |
| Tam metin ayrıştırma | satır numaralı PDF | D05 |
| Süre | tek süreç 60 dakikaya sığmadı | D06 |
| Birimsiz sayı | "0,6 ETc" bulgu sayıldı | D08 |
| Geniş terim | teknoloji tarihi makalesi | D09 |
| Bağlam | gönderme zamirli bulgu kaçtı | D10 (aday) |
| Desen | "hasta " terimi "hastalık" kelimesini yakaladı | D11 |
| Süreç (yeni) | dersler tek betikte; D06 kodda yok | D18, D19 adayı |

## 3. D01–D11 gerçekten uygulanıyor mu? (görev 3)

| Ders | Kayıt durumu | Uygulama | Kanıt |
|---|---|---|---|
| D01 | etkin | uygulanıyor (yalnız global_cozumler20 yolu) | gc.ayar() ortak_dislama=13 terim; dislama_eslesmesi('Tumor growth in patients')='tumor' |
| D02 | etkin | uygulanıyor | cumle_sinifi(Globally, agriculture accounts for 70% of freshwat...)='arka plan' |
| D03 | etkin | kısmen: rapor metni 'DOI kanıt sayılmaz' der, kanıt düzeyi profili (calisma_turu) var; kod denetimi yok | global_cozumler20 docstring + denetle() kaynak_turu='hakemli yayın varsayılmaz; DOI'li yayın' |
| D04 | etkin | kısmen: global_cozumler20.get() Accept json+xml+pdf ve ebi 90 sn; ortak istemci app.multilingual_pilot._ham_get hâlâ 'Accept: application/json', 30 sn (düzeltme ai/claude/epmc-accept dalında, birleşmedi) | gc.KABUL=application/json, application/xml;q=0.9,...; mp._ham_get Accept application/json=True |
| D05 | etkin | kısmen: tam_metin() önce Europe PMC JATS XML, yoksa açık PDF; Docling yolu yok | global_cozumler20.tam_metin kaynak sırası |
| D06 | etkin | uygulanmıyor: görev başına 300 sn üst sınırı kodda yok; pilot-global-solutions-20'de görev 02 370 sn, görev 14 287 sn sürdü | grep gorev_basina_ust_sn: eşleşme yok |
| D07 | aday | uygulanmıyor (aday; doğru: editör onayı yok) | durum=aday |
| D08 | etkin | uygulanıyor | birimsiz cümle sınıfı='zayıf bulgu' |
| D09 | etkin | uygulanıyor (görev 20'ye özel; yeniden denetim ek_tur içinde) | dersleri_uygula görev 20 dislama + ek_tur D09 yorumu |
| D10 | aday | uygulanmıyor (aday; doğru) | durum=aday |
| D11 | etkin | uygulanıyor | desen(['hasta ']): 'bitki hastalıkları' eşleşmesi=False, 'hasta yakını' eşleşmesi=True |

Motorlarda ders modülünün içe aktarılması: {"cozum_kesfi": false, "multilingual_pilot": false, "derin_arastirma": false, "arastirma_yurutucu": false, "comparison/science": false}. Modül belgesindeki "cozum_kesfi, comparison.science, comparison.science_fulltext kullanır" ifadesi doğru değil.

## 4. Başarısız kaynaklar (görev 4)

- Europe PMC bu sınavda iki istemciyle yeniden denendi (MOTOR_PERFORMANSI.json).
- Semantic Scholar 429 hatası ve robots retleri yeniden denenmedi. Kurallar aynı; ret atlatılmaz.

## 5. Europe PMC düzeltmesinin katkısı (görev 5)

| Europe PMC | A: eski istemci (Accept: json, 30 sn) | B: yeni istemci (D04: json+xml+pdf, 90 sn) |
|---|---|---|
| Arama (10 sınav sorgusu) | 8/10 başarılı, ort. 17,1 sn | 10/10 başarılı, ort. 10,1 sn |
| Tam metin (aynı PMC kimlikleri) | 0/12 okundu | 12/12 okundu, ort. 24,5 sn |
| Hatalar | {"erisilemedi: bağlantı: TimeoutError": 1, "erisilemedi: HTTP 406: kaynak isteği reddetti": 11} | {} |

Önceki 60 araştırmada:
- pilot-science-20 tam metin: 54 denemede 19 okundu (%35), Europe PMC'den 0.
- pilot-global-solutions-20 (D04 istemcisi): 60 denemede 39 okundu (%65); bunların 25'i Europe PMC'den.
- İki çalışmanın konuları farklı; bu fark tek başına D04'e bağlanamaz.

## 6. En verimli diller (görev 6)

İlgili sonuç sayısı (önceki iki bilimsel araştırma, tüm görevler): {"en": 1706, "pt": 572, "es": 563, "tr": 450, "fr": 347, "de": 176, "ja": 138, "zh": 70}.

Konu bazında (40 görev):
- İngilizce 36 görevde birinci.
- Portekizce 3 görevde birinci: biyolojik mücadele, atık biyoteknolojisi, alternatif yem bitkileri.
- Türkçe 1 görevde birinci (hayvan hastalıklarında erken teşhis). Türkçe ayrıca stres hafızası, buğday verim sınırı, sensör ağları, yağmur suyu hasadı, topraksız tarım, raf ömrü, mikroplastik, araştırma sistemleri ve erken uyarı görevlerinde ikinci.
- İspanyolca ve Portekizce çoğu bitki-toprak görevinde ikinci ya da üçüncü.
- Japonca yalnız zirai don ve agrivoltaik görevlerinde ilk üçe girdi; Çince hiçbir görevde ilk üçte değil.

Tablo: ilk üç dil, görev başına ilgili sonuç sayısı.

- 01-toprak-mikrobiyomu: en 24, es 19, pt 17
- 02-biyolojik-gubreler: en 21, pt 19, es 16
- 03-kurakliga-dayanikli-bitkiler: en 30, es 16, pt 14
- 04-tuzlu-topraklar: en 20, es 20, pt 17
- 05-stres-hafizasi: en 29, tr 15, de 10
- 06-biyolojik-mucadele: pt 25, es 23, en 22
- 07-yeni-nesil-islah: en 30, pt 19, tr 14
- 08-kok-goruntuleme: en 23, pt 7, fr 5
- 09-rumen-mikrobiyomu: en 30, es 13, pt 7
- 10-metan-azaltimi: en 21, es 20, pt 20
- 11-hayvan-hastalik-erken-teshis: tr 16, en 15, pt 13
- 12-irk-genetik-dayaniklilik: en 21, es 10, pt 7
- 13-hayvan-davranisi-yapay-zeka: en 15, fr 14, es 9
- 14-sera-teknolojileri: en 26, es 13, fr 11
- 15-dijital-ikiz: en 25, es 18, pt 14
- 16-otonom-sensor-aglari: en 30, tr 20, es 20
- 17-atik-biyoteknoloji: pt 20, en 18, es 16
- 18-ari-sagligi-tozlasma: en 22, fr 20, es 20
- 19-yerel-gen-kaynaklari: en 20, pt 19, es 16
- 20-gelecegin-tarim-teknolojileri: en 20, es 9, pt 9
- 01-su-kitligi-cozumleri: en 29, es 25, pt 25
- 02-narenciye-hastaliklari: en 107, es 20, pt 13
- 03-bugday-verim-siniri: en 28, tr 15, fr 11
- 04-misir-sicaklik-stresi: en 78, fr 16, pt 16
- 05-robotik-yabanci-ot: en 97, pt 12, tr 9
- 06-zirai-don-teknolojileri: en 63, ja 12, tr 5
- 07-sut-sigiri-sicak-stres: en 25, pt 25, es 22
- 08-buzagi-sagligi: en 24, pt 22, tr 16
- 09-sut-kalitesi-sensor: en 24, pt 14, tr 12
- 10-alternatif-yem-bitkileri: pt 22, en 21, tr 17
- 11-mera-rehabilitasyonu: en 69, pt 24, es 20
- 12-aritilmis-su: en 23, fr 23, pt 23
- 13-agrivoltaik: en 26, de 11, ja 7
- 14-yagmur-suyu-hasadi: en 79, tr 24, es 12
- 15-topraksiz-tarim: en 108, tr 16, pt 15
- 16-raf-omru: en 97, tr 15, es 12
- 17-mikroplastik: en 126, tr 15, es 12
- 18-arastirma-sistemleri: en 68, tr 17, pt 15
- 19-erken-uyari-platformlari: en 103, tr 21, es 20
- 20-bulus-firsatlari: en 49, pt 12, tr 6


## 7. Yeniden indirmeden kullanım (görev 7)

- Görev 31–39 için önceki 23 araştırmanın kayıtlarından 333 ölçülmüş etki cümlesi okundu; 0 ağ isteği yapıldı.
- Bu cümleler bugünkü derslerle yeniden sınıflandı: yalnız 81 tanesi "bulgu" olarak kaldı. Pilot-science-20'nin "ölçülmüş etki" sınıfı, bugünkü tanımdan çok daha geniş.

## 8. Çelişkili bulgular (görev 8)

- Aynı yayında hem etkili hem etkisiz bulgu: 2 (10.1016/j.fcr.2025.109877 agrivoltaik; 10.1016/j.jhazmat.2025.137505 mikroplastik). İkisi de silinmedi; raporlarda yan yana duruyor.

## 9. Cevaplanmamış sorular (öncelik sırası, görev 9)

1. Görev 27: büyükbaş bağırsak mikrobiyomu ↔ bağışıklık. Birimli bulgu 0; aday yayınlar insan tıbbı ağırlıklı.
2. Görev 28: refahın görüntü ve ses analiziyle ölçümü. Bağımsız saha doğrulaması yok.
3. Görev 39: yerel gen kaynakları ↔ gelecek iklim. Nicel karşılaştırma yapılamadı.
4. pilot-global-solutions-20'nin kısmi 10 görevi: narenciye, robotik yabancı ot, zirai don, mera, topraksız tarım, raf ömrü, mikroplastik, araştırma sistemleri, erken uyarı, buluş fırsatları.
5. Görev 25: biyokömürün 5 yılı aşan etkileri.

## 10. Önceki bilginin yeni araştırmada kullanım oranı (görev 10)

- Yeni araştırmalar (21–30): motor arama öncesi hafızaya bakmıyor; oran 0/10.
- Sentez görevleri (31–39): elle 9/9.
- Sistemin kendi davranışı olarak hafıza kullanımı yok.
