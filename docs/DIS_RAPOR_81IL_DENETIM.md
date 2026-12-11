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
- Basın aktarımı değerlerin çoğu (Gemlik, Akçakoca, Karacabey, Lalapaşa, UKON, USK/TÜSEDAD, TAB vb.) bu oturumda okunamadı.
  Bu yüzden **doğrulanmadı**; dosyaya girmedi. Bu sitelere erişim izni verilirse aynı yöntemle okunabilir.
- 367 TL/da (2026) ve 442 TL/da (2027) destek katsayısı Resmî Gazete'den zaten `config/tarimsal_destekler.json` içinde. Bu değer gelirdir, maliyet değildir.
- %32,36 Tarım-GFE değeri TÜİK portalı engelli olduğu için doğrulanamadı.
