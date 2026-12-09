# Maliyet kaynak kataloğu (81 il, ürün bazında üretim maliyeti)

Editör kararı (8 Aralık 2026): Türkiye ekonomik veri bankasında önce resmî ve kurumsal kaynaklar çıkarılır; kaynaksız maliyet tahmini yazılmaz. Katalog `config/cost_source_catalog.json` dosyasındadır, şeması vardır ve **değer içermez**. Bir test, katalogda TL tutarı bulunmadığını denetler.

## Kaynak türleri ve bugünkü durum

| Tür | Kaynak | İl kırılımı | Erişim | Motorda |
|---|---|---|---|---|
| Resmî | TEPGE ürün, piyasa ve durum-tahmin raporları | Yok (ulusal) | Açık | Var |
| Resmî | İl müdürlüklerinin "Ürün Maliyet Çizelgesi" | **Var (81 il)** | **Kamuya açık değil** (il müdürlüğünde; TAMSİS/TÜMSİS giriş istiyor) | İstek gönderilmez |
| Resmî | İl müdürlüklerinin faaliyet raporları ve brifingleri | Var | Açık; maliyet tablosu doğrulanmadı | Sırayla taranıyor |
| Resmî | Bakanlığın ürün maliyeti belirleme çalışmaları (ör. narenciye: Mersin, Adana, Antalya, Hatay; ayçiçeği) | Bölge | Haber açık, sonuç tablosu bulunamadı | Yok |
| Birlik / kooperatif | Adana Çiftçiler Birliği (buğday), Marmarabirlik (zeytin) | İl/bölge | Basın aktarımı | Adana var, Marmarabirlik yok |
| Kurumsal | Ticaret borsaları (bülten, sektör raporu, rekolte) | İl | Açık; esas olarak fiyat ve rekolte | Yok (birincil maliyet kaynağı değil) |
| Meslek kuruluşu | Ziraat odaları, TZOB | İl/ilçe | Basın açıklaması, yöntem çoğunlukla yok | TZOB var |
| Akademik | DergiPark maliyet makaleleri | Makalenin ili | Açık; dönem eski olabilir | Var |

## Bulgu: 81 il kapsamının önündeki engel

İl bazında ürün maliyetinin asıl resmî kaynağı, il müdürlüklerinin üreticilerle doldurduğu "Ürün Maliyet Çizelgesi"dir. Bir hakemli çalışma, Yozgat Merkez için 2023 çizelgelerini il müdürlüğünden temin ettiğini yazıyor. Bu çizelgelerin kamuya açık yayımlandığı doğrulanamadı. Bakanlık sistemi giriş istediği için ajan bu sisteme istek göndermez.

Açık kaynaklarla 81 il kapsamına ulaşılamaz. Bu kaynak için editör ya da kurum yoluyla resmî bir talep gerekir: bilgi edinme başvurusu ya da Bakanlık iş birliği. Başvuru taslağı: `docs/BILGI_EDINME_MALIYET.md` (9 Aralık 2026; gönderme kararı editörde).

## Ara kaynaklar (resmî talep gelene kadar)

Editör kararı (8 Aralık 2026): il müdürlüğü maliyet çizelgeleri için resmî bilgi edinme talebi ayrıca yürütülür. O gelene kadar kamuya açık maliyet hesapları **ara kaynak** etiketiyle (`role: "ara kaynak"`) kullanılır:
- TEPGE maliyet analizleri;
- TZOB ve ziraat odalarının yayımladığı maliyet hesapları;
- çiftçi birlikleri ve kooperatiflerin açıklamaları;
- hakemli makaleler.

**Ara kaynak resmî il çizelgesinin yerine geçmez.** Raporda ayrı gösterilir ve "maliyet verisi olan il" kapsamına sayılmaz. Asıl kaynak gelince aynı il ve ürün için ara kaynak bağlam olarak kalır.

## Kurallar

- Fiyat, destek tutarı, kredi limiti ve endeks maliyet sayılmaz.
- Basın aktarımı "resmî değil" etiketiyle aday kalır. Birincil yayın bulunursa adres onunla değiştirilir.
- Doğrulanmayan adres yazılmaz (`address_verified: false`, `url: null`).
- TEPGE'nin maliyet ve fiyat analizleri çoğunlukla kendi çalışmasıdır (editör notu). Üretim ve verimdeki "TÜİK kökeni" varsayımı maliyete uygulanmaz.

Açık ara kaynaklardan alınmış gerçek değerler ve AgroEngine hesabı iskeleti: `docs/COST_OPEN_SOURCES.md` (`config/cost_open_sources.json`, `config/agroengine_hesap.json`).
