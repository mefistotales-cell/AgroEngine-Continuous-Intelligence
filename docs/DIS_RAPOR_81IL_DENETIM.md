# Dış rapor denetimi: "81 İlde 2026 Tarımsal Maliyetlendirme" (11 Aralık 2026)

Editörün yapıştırdığı HTML rapor **veri olarak kabul edilmedi**. Yalnız kaynak listesi alındı ve her adres
motorun kendi kurallarıyla okundu: robots.txt kapısı, `AgroEngineResearch` kullanıcı adı, 2 MB sınırı.
Değer, belgede birebir yazıyorsa ve ürün 23 ürün listesindeyse `config/cost_open_sources.json` dosyasına girdi.
Raporun cümleleri ve rakamları hiçbir yere kopyalanmadı.

## Sonuç

| Durum | Adres sayısı |
|---|---|
| Okundu (DergiPark) | 5 |
| Bu oturumun ağ ayarı izin vermedi (robots.txt bile okunamadı; okunmuş sayılmadı) | 26 |
| TÜİK veri portalı (vekil engelli) | 4 |
| Atlandı: YouTube (birincil kanıt değil), hal fiyatları kullanım şartları sayfası ve GitHub deposu (maliyet yok) | 3 |

## Okunan belgelerde bulunanlar

| Belge | Raporun dediği | Belgenin dediği | Ne yapıldı |
|---|---|---|---|
| Yusufeli Butko zeytini, PDF (article-file/5431391) | 10.152,36 TL/da; amortisman 227,67 TL/da (80 yıl); 28,64 TL/kg | Aynı. Veri 2024 hasadı, 2025 anketi, 73 üretici | 5 değer eklendi (Artvin/Yusufeli, zeytin) |
| Aynı makalenin özet sayfası (jase/1826113) | 18,62 TL/kg | 18,62 ₺/kg ve farklı brüt kâr (89 070,95). PDF'teki hesap 10.152,36/354,38 = 28,64 | Çelişki doğrulandı. PDF değeri alındı, özet açık soruya yazıldı |
| Aynı makalenin tarihi | "Çevrimiçi Kas 2025 / Sayı Şub 2026" | PDF: Geliş 18.11.2025, Kabul 16.12.2025, Yayın 20.02.2026 | **Rapor yanlış.** 18.11.2025 gönderim tarihidir, çevrimiçi yayın değil |
| Sarmalık asma yaprağı (article-file/3977881) | 17.264 TL/da; amortisman 1.318 TL/da; 38,98–39,50 TL/kg; "Doğrulandı" | Değerler var, ama belge kendi içinde çelişiyor. Çizelge 1: 440 kg/da ve 39.23 TL/kg. Metin: 437 kg/da ve 36.77 TL/kg. Sabit toplam 4410.05, kalemlerin toplamı 4410.15. Erzincan'da **deneme bağı**, üretici anketi değil | Değer alınmadı: ürün 23 ürün listesinde yok, editör kararı gerekir. Açık soru yazıldı |
| Yozgat tarla bitkileri (tarekoder/1640889) | — | Zaten dosyada (70 değer) | Değişiklik yok |
| Ceyhan 2023, TAMSİS/TÜFİS (article-file/3410945) | TAMSİS kurum içi | TAMSİS bir bakanlık bilgi sistemi olarak anılıyor; maliyet değeri yok | Değer yok |

## Raporun kendi sorunları (editör için)

- "17 / 81" göstergesi ürün sayısını il sayısıyla karşılaştırıyor. Tabloda 20 satır var.
- Ürün tablosundaki "Doğrulandı" etiketleri belgeye bakılarak verilmemiş: asma yaprağı belgesi kendi içinde çelişiyor.
- Basın kaynakları ilk turda okunamadı. Editörün izniyle 20 site ağ ortamına eklendi ve ikinci tur yapıldı (aşağıda).
- 367 TL/da (2026) ve 442 TL/da (2027) destek katsayısı Resmî Gazete'den zaten `config/tarimsal_destekler.json` içinde. Bu değer gelirdir, maliyet değildir.
- %32,36 Tarım-GFE yıllık değişimi (Eylül 2026) **doğru**: üretimdeki TÜİK akışı `DF_TARIMSAL_GIRDI_FIYAT_ENDEKSI_DEGISIM_V2` (genel, yıllık) 2026-09 için 32,36 veriyor.

## İkinci tur: basın ve kurum kaynakları (editör izniyle, 11 Aralık 2026)

20 siteden 16 belge okundu. Okunamayanlar:
- 3 il tarım müdürlüğü PDF'i (Bilecik, Tekirdağ, Ardahan): TLS el sıkışması zaman aşımı. Bakanlık sitelerinde bilinen sorun.
- TBMM KİT tutanağı: izin verilmeyen başka bir siteye yönlendiriyor; izlenmedi.
- Ekonomim ve Mersin Hakimiyet: site 403 ile reddetti; aşılmaya çalışılmadı.
- BirGün (etiket sayfası, tek haber değil) ve Lexpera (ücretli hukuk veri tabanı) bilerek eklenmedi.

| Kalem | Raporun dediği | Belgenin dediği | Ne yapıldı |
|---|---|---|---|
| Gemlik yağlık zeytin (AgroNews, 2026-10-29) | 44.132 TL/da; 31.600 doğrudan; 58,14 TL/kg | Aynı. 7 kalemin toplamı 31.600 ediyor | 10 değer eklendi; ara toplam testle denetleniyor |
| Akçakoca fındık (TarımTR, 2026-08-28) | 36.410 TL/da; **242,35–242,73** TL/kg | 36 bin 410 TL/da; **yalnız 242,73**. 242,35 belgede yok | 2 değer eklendi. Raporun aralığı kaynaksız |
| Karacabey salçalık domates (AgroNews, 2026-08-19) | ~50.000 TL/da; "~5 TL/kg + 1,35 hasat" | "yaklaşık 50 bin TL", yılın ilk aylarında. Hasat ~1 TL/kg, nakliye 30–40 kuruş. 5 TL üretim maliyeti değil, fiyat | 1 değer eklendi. Raporun kg ifadesi yanlış |
| Konya şeker pancarı (TBMM soru önergesi, 2026-10-14) | 23.000 TL/da; sulama %28, gübre %20, kira %15 | Aynı; ayrıca akaryakıt %12. "Örnek maliyet çalışması" | 1 değer eklendi (tek örnek işletme) |
| Orta Anadolu pancar (GıdaTarım) | 18–19 bin TL/da | Bir **varsayım** olarak yazılmış ("varsayımı ile yapılan hesaplama") | Alınmadı |
| Şanlıurfa pamuk (Bigpara, 2026-10-30) | ~40 TL/kg; 2025'te 30 | Aynı (oda başkanının sözlü beyanı) | 2 değer eklendi |
| Mersin limon (Milliyet) | 21 TL/kg ara maliyet | Bahçe sonrası toplama, nakliye ve işlem toplamı | Alınmadı: üretim maliyeti değil |
| Çiğ süt (Gıda Bülteni, 2026-12-06) | USK 23,18, TÜSEDAD 29,34 (Eylül), 29,92 (Ekim) | Aynı. Haber ayrıca 5,62 TL/L fark da yazıyor (TÜSEDAD Ekim ile USK tavsiye fiyatı) | 23 ürün dışı; açık soruya yazıldı |
| UKON dana karkas (PDF) | 601,30–641,40 TL/kg, **6 ölçek**, "Doğrulandı" | Aralık aynı, ama **5 ölçek**. Şubat 2026 fiyatlarıyla Ekim 2026 için **öngörü** ("gerçekleşmesi beklenmektedir") | 23 ürün dışı; açık soru. Raporun "Doğrulandı" etiketi yanıltıcı |
| Anamur muz, Buharkent incir, TAB bal | ~42, ~130 (2025: 103), 325 TL/kg | Aynı (beyanlar) | 23 ürün dışı; açık soru |
| Mersin TAMSİS toplantısı, Güney Gazetesi | TAMSİS sonucu açıklanmadı | Toplantı ve açıklama çağrısı var; maliyet değeri yok | Değer yok |

# Dış belge denetimi: "Türkiye Bitkisel Üretim Envanteri ve Yetişme Koşulları" PDF (11 Aralık 2026)

Editörün yüklediği 7 sayfalık PDF'in kapağında "Kurum: TÜİK & T.C. Tarım ve Orman Bakanlığı" yazıyor.
Ancak belge **resmî yayın değildir**: 11 Aralık 2026'da başsız bir tarayıcıda (HeadlessChrome, Skia/PDF)
üretilmiş bir derlemedir. Kaynak olarak kaydedilmedi. Rakamları, üretim TÜİK il verisinin 2025 toplamlarıyla
karşılaştırıldı (`regional_statistics`, data dalı `c29ae13`). İklim ve toprak istekleri denetlenmedi; bunlar
`config/` içindeki eşik dosyalarının işidir.

| Kalem | PDF | TÜİK il toplamı (2025) | Sonuç |
|---|---|---|---|
| Buğday (durum dahil) | 17.950.000 t; 79 il; Konya %8,5, Şanlıurfa %8,0, Ankara %4,7 | 14.187.000 + 3.763.000 = 17.950.000; 79 il; payları aynı | Tutuyor |
| Arpa | 6.000.000 t (−%25,9) | 5.840.000 + 160.000; −%25,9 | Tutuyor |
| Dane mısır, silajlık mısır, nohut, pamuk (kütlü), yağlık ayçiçeği, çay, muz, fındık, armut, incir, Antep fıstığı, kivi, avokado, domates (sofralık + salçalık), patates, karpuz, kuru soğan, kapya ve dolmalık biber | Ton değerleri | Aynı | Tutuyor |
| Fındık il payları | Samsun %20,8, Sakarya %15,2, Giresun %15,0 | Aynı | Tutuyor |
| **Şeker pancarı değişimi** | −%2,0 | 22.413.967 → 20.801.254 = **−%7,2** | **Yanlış** |
| **Kırmızı mercimek** | ~230.000 t "(tahmin)" | **249.905 t** (kesin) | Eski tahmin; kesin değer var |
| Soya | ~149.000 t "(tahmin)" | 148.750 t (kesin) | Yaklaşık doğru; kesin değer var |
| **Üzüm değişimi** | −%24,5 (tahmin) | Sofralık + kurutmalık + şaraplık: **−%27,5** | Eski tahmin |
| **Portakal / mandalina / limon** | −%15,0 / +%7,1 / −%34,8 | **−%18,6 / +%5,8 / −%34,4** | Eski tahmin (2. tahmin, Ekim 2025) |
| Elma, kiraz, şeftali, ceviz, çilek değişimi | −%48,3, −%70,6, −%46,1, −%38,2, −%1,9 | Aynı (elmada Starking satırı) | Tutuyor |
| Muz illeri | Önce Mersin, sonra Antalya | Antalya %46,7, Mersin %45,4 | Sıra ters (küçük) |
| Kuru fasulye | ~247.000 t (tahmin) | Bu veri setinde kuru fasulye satırı yok | Denetlenemedi |
| Grup toplamları (121,03 Mt vb.), yeterlilik dereceleri | — | Denge tabloları veritabanında yok; TÜİK portalı engelli | Denetlenemedi |

**Sonuç:** Üretim rakamlarının çoğu TÜİK 2025 kesin verisiyle aynı. Bazı kalemlerde ise kesin veri varken Ekim 2025'teki
2. tahmin kullanılmış. Şeker pancarı değişim oranı da yanlış. Kapaktaki "Kurum: TÜİK & T.C. Tarım ve Orman
Bakanlığı" ifadesi yanıltıcı. Bu belge yayına ya da bilgi hazinesine kaynak olarak girmemelidir; motor zaten
TÜİK'in kendi il verisini kullanıyor.

# Editörün yüklediği CSV: "tuik_tarim_gfe_gubre_2020_2026.csv" (11 Aralık 2026)

12 sütun ve 73 ay (Ocak 2020 – Ocak 2026) içeren CSV, üretimdeki TÜİK akışıyla
(`DF_TARIMSAL_GIRDI_FIYAT_ENDEKSI_DEGISIM_V2`) karşılaştırıldı. Eşleşen seriler:
- genel: kod `2`
- gübre ve toprak geliştiriciler: `20_3`
- düz gübreler: `20_3_1`
- bileşik gübreler: `20_3_2`
- endeks: DEGISIM `1`; aylık değişim: `2`; yıllık değişim: `4`

**873 değerin hepsi aynı; fark 0.** CSV yeni bilgi getirmiyor: motor bu akışı zaten çekiyor ve veri Eylül 2026'ya kadar
gidiyor. Bu yüzden CSV depoya eklenmedi. Gübre endeksinin yıllık değişimi Eylül 2026'da %31,90.
