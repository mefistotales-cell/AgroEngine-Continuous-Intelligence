# Üç prototip (V2 §16), 11 Aralık 2026

Üç araştırma sorusu `config/arastirma_sorulari.json`'da tanımlı. Her biri `app/arastirma_yurutucu` ile çalıştı. Çıktılar `datasets/arastirma/<id>/` klasöründe:
- `rapor.md`;
- `kayit.json` (görev kimliği, adım ve motor günlüğü);
- `hafiza_adaylari.json`;
- grafik (`yagis.svg`).

Hazine taraması `data` dalı `ad448a7` kopyasındaki `research` ve `tuik` arşivleriyle yapıldı. Hazineye hiçbir şey yazılmadı.

Bunlar araştırma prototipidir. Saha denemesi, öneri ya da yayın değildir. Veri eksik olan yerde sonuç **koşulludur**: hesap üretilmedi ve neyin eksik olduğu yazıldı.

## Özet (ölçülen)

| | A — Çukurova mısır | B — Süt ekonomisi | C — Çukurova narenciye |
|---|---|---|---|
| Kapsam | Adana, Mersin | Türkiye düzeyi | Adana, Mersin |
| Motorlar | iklim, don, toprak, su, üretim, ekonomi, pazar, bilim, teknoloji | yem, hayvancılık, THI, bilim, teknoloji | iklim, don, toprak, su, üretim, ekonomi, pazar, bilim, teknoloji |
| Adımlar | 13/13 | 13/13 | 13/13 |
| Süre | 2,9 sn | 1,1 sn | 2,9 sn |
| İzlenebilir kaynak (adres + SHA-256) | 14/14 | 5/5 | 13/23 (10 maliyet kaynağının özeti yok) |
| Eksik | 20 | 12 | 21 |
| Ekonomi | Hesaplanmadı: 7 kalemden 7'si eksik | Çalıştırılmadı: maliyet motoru il ister; süt maliyet kalemi kataloğu yok | Adana kısmi (4 kalem eksik, kısmi toplam 227–283 TL/da); Mersin 7/7 eksik |
| Bilimsel kayıt | 5 (bulgu okunmamış) | 17 (bulgu okunmamış) | 1 (bulgu okunmamış) |
| Alternatif karşılaştırması | Yapılmadı (okunmuş bulgu yok) | Yapılmadı | Yapılmadı |

**Ortak sonuç.** Üç soruda da brüt marj, başabaş ve maliyet azaltma önerisi **üretilmedi**. Üç şey eksik:
- kaynaklı girdi kullanım miktarları;
- kg/da birimi doğrulanmış yerel işlem fiyatı;
- tam metni okunmuş bilimsel bulgu.

Yürütücü bu eksikleri ve gereken saha kanıtını raporda sıralıyor.

## Prototip A — Çukurova mısır
- **Üretim (TÜİK MEDAS 2025, son yıl geçici olabilir).**
  - Adana 1.031.473 ton, 1.155 kg/da; son 10 yıl 717.802–1.086.606 ton.
  - Mersin 144.216 ton, 1.231 kg/da.
- **İklim.**
  - Adana: il ağırlık merkezi hücresinin yağışı (1.120 mm) tarım alanı normalinden (751 mm) %49 fazla.
  - Mersin: hücre Toroslarda (10,4 °C, 113 don günü).
  - Bu yüzden tarım alanı için yalnız CHIRPS tarım ağırlıklı yağış ve AgERA5 tarım ağırlıklı ET₀ kullanılabilir. Tarım ağırlıklı sıcaklık/don serisi eksik; bu §9'un girdisidir.
- **Don.** Rehber ekim günü, 1978–2012'de bazı yıllarda son dondan önce kalıyor.
- **Ekonomi.** Adana ve Mersin mısırında 7 maliyet kaleminin hiçbirinde kaynaklı kullanım miktarı yok.
  - Borsa fiyatı var (Adana Ticaret Borsası, 9 Aralık 2026), ama birimi bültende "kanit_gerekli". Bu yüzden kg fiyatı varsayılmadı.

## Prototip B — Süt ekonomisi
- **THI (aylık öğle yaklaşımı, 2025, 81 il).**
  - Yılın en yüksek aylık değeri: en düşük 63,5, medyan 77,1, en yüksek 85,4 (Adana, Ağustos).
  - Eşik ve stres sınıfı verilmedi: türe ve ırka göre değişir ve kaynaksız eşik yazılmaz.
- **Hayvancılık (Türkiye).**
  - Çiğ süt tavsiye fiyatı 22,22 TL/L (2026, güncel). FAO 2024 sağılan inek 6.225.000, verim 3.380 kg/baş.
  - 2014, 2017 ve 2020 tarihli maliyet kalemleri rapordaki tabloda "tarihsel" etiketli; güncel değer olarak kullanılmadı.
- **Yem.** Kuru madde başına maliyet 8 senaryoda var. Enerji ve protein başına maliyet yalnız 1 senaryoda (yonca kuru otu) hesaplanabildi; 7'sinde besin değeri kaydı yok.
- **Uyarı.** Besin değeri tek başına güvenli rasyon için yeterli değildir. Hayvan sağlığı önerisi uzman doğrulaması ister.
- **Motoru olmayan konular.**
  - İl düzeyi süt üretimi ve hayvan sayısı (TÜİK indirmesi bekleniyor);
  - veteriner/sağlık maliyeti;
  - çiğ süt fiyat serisi.

## Prototip C — Çukurova narenciye
- **Üretim (MEDAS 2025).**
  - Adana 1.931.403 ton, Mersin 1.023.122 ton (portakal, mandalina, limon, greyfurt toplamı).
  - Adana'da 2023'te 3,11 milyon ton (limon 921 bin, mandalina 1,32 milyon). Yaprak kodlar denetlendi; çift sayım yok.
  - Verim kg/ağaç olarak yayımlanıyor. kg/da'ya çevrilmedi: dağınık ağaçlar alan dışında kalır.
- **Su.** Rehber ETc: Adana 741 mm, Mersin 897 mm. DSİ sulama oranı 2024: Adana 0,98, Mersin 0,76.
- **Ekonomi.** Narenciye çok yıllıktır.
  - Kuruluş ve yıllık işletme maliyeti ayrılmadı; "tohum" kalemi kuruluşa aittir.
  - Bu ayrım editör kararı bekliyor. Maliyet eksikleri bu ayrım yapılmadan yorumlanmamalı.
- **Pazar.** Borsa bültenlerinde Adana ve Mersin için işlem görmüş narenciye fiyatı yok. Hal bülteni kapsamında da yok.
- **Motoru olmayan konular.** Depolama kapasitesi ve maliyeti, ihracat ve pazarlama kanalı, çok yıllık kuruluş maliyeti.

## Prototipleri koşulsuz sonuca götürecek veriler
1. Girdi kullanım miktarları: üretici anketi ya da kaynaklı maliyet çizelgesi. Mısır ve narenciye, Adana ve Mersin.
2. Kg birimli yerel işlem fiyatı: borsa bülteninde birimi açık olan fiyat; narenciye için hal fiyatı.
3. Bilimsel kayıtların tam metin incelemesi ve uzman etiketi (§7).
4. Tarım alanı ağırlıklı günlük sıcaklık ve nem: don günü, sıcak gün, günlük THI (§9).
5. İl düzeyi hayvan sayısı ve süt üretimi (TÜİK; kullanıcı indiriyor).
6. Editör kararları: çok yıllık kuruluş/işletme ayrımı; kuru tarımda sulama "uygulanmaz".
