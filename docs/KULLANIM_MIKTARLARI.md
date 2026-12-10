# Kaynaklı kullanım miktarları ve gerçek veri sınaması (10 Aralık 2026)

Maliyet motoru (`app/agroengine_hesap.py`) değiştirilmedi. Yeni bir motor ya da veri tabanı kurulmadı. Miktarlar mevcut `config/agroengine_hesap.json` dosyasına (`sources`, `quantities`) eklendi.

## Ne eklendi

- 12 açık erişim çalışmadan 77 kaynaklı miktar. Künyeler Crossref'ten doğrulandı.
- Her miktar şunları taşır:
  - kaynak kimliği;
  - makale metninden otomatik alınmış alıntı satırı (değer yazılışı alıntıda geçmek zorunda);
  - birim ve dönem;
  - örneklem notu: anket, deneme alanı ya da çalışmanın kabulü.
- Lisans: yalnız sayılar ve kısa alıntı saklanır. Tam metin depoya konmadı.
- Aynı ürün ve ilde yalnız bir çalışma tutulur. Motor aynı ürün ve ildeki miktarları topladığı için ikinci çalışma çift sayım olurdu. Bunu `tests/test_kullanim_miktarlari.py` denetler.
  - Mersin portakal: İTU uygulamayan işletmelerin sütunu alındı.
  - Mersin mandarin ve limon: eklenmedi.
- Sulama: çalışmada hem sulama suyu (m³) hem elektrik (kWh) yazılıysa yalnız elektrik alındı. Diğeri notta yazılı.

## Bilinçli olarak eşleştirilmeyenler

- **Saf besin olduğu yazmayan azot, fosfor ve potasyum.** Anahtar `gübre:*_belirsiz`. Saf besin fiyatıyla çarpılmaz.
  - Enerji çalışmalarında 60,60 MJ/kg N katsayısı saf besin anlamına gelebilir. Ancak bu bir çıkarımdır; editör doğrulaması gerekir.
- **"Yakıt" ya da "yakıt + yağ".** Anahtar `mazot:yakit_lt` ya da `mazot:yakit_yag_lt`. Mazot fiyatıyla eşleştirilmez.
- **Patates ilacı.** Etkili madde gramı (`ilaç:g_etkili_madde`) olarak kayıtlı. Ticari ilaç miktarı değildir.
- **Çeltik elektriği.** Makalede "KW/da" yazıyor. Mevcut Hatay pamuk kaydındaki gibi `sulama:elektrik_kw` anahtarıyla kayıtlı; kWh olup olmadığı belirsiz.

## Gerçek veri sonucu

Hiçbir ürün-il çiftinde tam maliyet çıkmıyor. Motor eksik bileşende toplam yazmıyor ve her eksiğin gerekçesini veriyor. Bu beklenen davranıştır.

| İl | Ürün | Eşleşen | Eksik (neden) | Kısmi TL/da |
|---|---|---|---|---|
| Adana | cotton | gübre, ilaç, kira, tohum | mazot(miktar yok), işçilik(belirsiz/bölge), sulama(fiyat yok) | 1622–2002 |
| Hatay | cotton | kira | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(fiyat yok), sulama(fiyat yok) | 300–300 |
| Diyarbakır | cotton | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge), sulama(dönem), kira(bölge) | - |
| Adana | peanut | - | gübre(dönem), mazot(fiyat yok), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge/dönem), sulama(fiyat yok), kira(bölge) | - |
| Adana | pepper | işçilik | gübre(dönem/fiyat yok), mazot(fiyat yok), ilaç(fiyat yok), tohum(fiyat yok), sulama(fiyat yok), kira(bölge) | 1794–2083 |
| Adana | soy | - | gübre(fiyat yok), mazot(miktar yok), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge/dönem), sulama(fiyat yok), kira(bölge) | - |
| Adana | citrus | işçilik, mazot, sulama | gübre(fiyat yok), ilaç(fiyat yok), tohum(miktar yok), kira(bölge) | 227–283 |
| Mersin | citrus | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(miktar yok), işçilik(bölge/dönem), sulama(dönem), kira(bölge) | - |
| Karaman | maize | - | gübre(dönem), mazot(dönem), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge), sulama(fiyat yok), kira(bölge) | - |
| Aydın | olive | sulama | gübre(fiyat yok), mazot(miktar yok), ilaç(miktar yok), tohum(miktar yok), işçilik(bölge), kira(bölge) | 5–5 |
| İzmir | potato | - | gübre(fiyat yok), mazot(miktar yok), ilaç(fiyat yok), tohum(fiyat yok), işçilik(bölge), sulama(fiyat yok), kira(bölge) | - |
| Çanakkale | rice | - | gübre(fiyat yok), mazot(dönem), ilaç(fiyat yok), tohum(fiyat yok), işçilik(miktar yok), sulama(fiyat yok), kira(bölge) | - |
| Kahramanmaraş | wheat | - | gübre(fiyat yok), mazot(fiyat yok), ilaç(fiyat yok), tohum(belirsiz), işçilik(bölge), sulama(miktar yok), kira(bölge) | - |
| Kırklareli | çerezlik kabak | - | gübre(fiyat yok), mazot(belirsiz), ilaç(miktar yok), tohum(fiyat yok), işçilik(bölge), sulama(miktar yok), kira(bölge) | - |

### Engeller (sıklık sırasıyla)

1. **Kaynaklı fiyat yok.** Ürüne özgü tohum fiyatı ve ilaç kg/lt fiyatı yok. Sulama suyu m³ ya da defa fiyatı yok. Saf besin dışında ticari gübre fiyatı yalnız DAP ve üre için var.
2. **Bölge.** İşçilik ve kira fiyatları yalnız Adana, Hatay ve Mersin için var. Diğer illerde eşleşmez; Türkiye geneli işçilik fiyatı yok.
3. **Dönem.** Fiyatlar 2020–2021 yıllarına ait; miktarların çoğu 2013–2019. Endeksleme varsayılan olarak kapalı (editör kararı 2026-12-09).
4. **Miktar yok.** Bazı çalışmalar bazı kalemleri yazmıyor (soyada ilaç ve mazot, zeytinde mazot ve ilaç, buğdayda sulama). Çok yıllık bitkilerde tohum kalemi yok.

## Kaynak bulunamayan ürünler

| Ürün | Durum |
|---|---|
| Avokado, muz, arpa, patlıcan | Türkiye adresli açık erişim girdi kullanımı çalışması bulunmadı. |
| Karpuz | Açık erişim çalışma var, ancak ijabe.org ortamın ağ izninde değil. |
| Üzüm | Bulunan çalışma (Denizli) yalnız TL maliyet veriyor. |
| Nar | Çalışmalar Springer'da ve ücretli; erişim engeli aşılmadı. |
| Kabak | Yalnız çerezlik kabak çalışması bulundu (Kırklareli). Ürün AgroEngine kataloğunda yok; `crop_key` "cerezlik_kabak". Kataloğa girmesi editör kararıdır. |
| Hayvancılık ürünleri (6) | Yedi bileşen bu ürünlere uygulanmaz. |

## Ağ ve erişim

| Kaynak | Durum |
|---|---|
| TEPGE ürün maliyet raporları (arastirma.tarimorman.gov.tr) | Sunucu bağlantıyı TLS el sıkışmasında kesiyor. |
| avesis.cu.edu.tr | Dosya abis-files.cu.edu.tr hostuna yönleniyor; o host izinli değil. |
| MDPI | PDF'ler mdpi-res.com hostunda; o host izinli değil. |

Bu hostlar için bir erişim yolu aranmadı.
