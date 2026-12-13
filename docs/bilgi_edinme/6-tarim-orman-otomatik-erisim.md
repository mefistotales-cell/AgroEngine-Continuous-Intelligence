# Bilgi edinme başvurusu taslağı: T.C. Tarım ve Orman Bakanlığı (web sitesine otomatik erişim koşulları)

Durum: **taslak, gönderilmedi.** Gönderim yalnız editörün açık onayıyla (talimat: bilgi edinme taslakları editör onayı olmadan gönderilmez).

- **Kurum (CİMER'de seçilecek):** T.C. Tarım ve Orman Bakanlığı. Birim: Bilgi İşlem Dairesi Başkanlığı ve Basın ve Halkla İlişkiler Müşavirliği.
- **Başvuru türü:** Bilgi edinme
- **Başvuru metni:** 3.000 karakterin altında tutuldu (testle denetlenir). CİMER sınırı resmî kaynaktan doğrulanmadı; gönderimden önce CİMER ekranında kontrol edilmeli.
- **Ek:** yok. Ek dosya kuralı resmî kaynaktan doğrulanmadı; bu metin ek gerektirmez. Kişisel bilgiler CİMER formunun kendi alanlarına girilir, metne yazılmaz.

## Neden (13 Aralık 2026 sunucu keşfi, `server-status.json` → `kaynak_kesfi`)

| Adres | Bulunan | Sonuç |
|---|---|---|
| `https://tarimorman.gov.tr/robots.txt` | Ajanımıza uygulanan kural: `Disallow: /`; site haritası `https://tarimorman.gov.tr/sitemap.xml` | Ana sayfa, `/Haberler`, `/Duyurular` açılmadı (engel aşılmaz) |
| `https://arastirma.tarimorman.gov.tr/` (TAGEM, TEPGE) | Yalnız `/_layouts/`, `/_vti_bin/`, `/_catalogs/` kapalı | İzinli; TEPGE okunuyor, TAGEM'in `/tagem` adresi 404 (gerçek adres keşifle aranıyor) |
| `<il>.tarimorman.gov.tr` (25 il müdürlüğü) | Her alt alanın robots dosyası ayrıca denetleniyor | Sonuç sunucu keşfinde |

Bakanlığın kendi duyurularına izinli tek yol şu an ikincil haberler (AA ve diğer akışlar). Bu yol Bakanlık duyurusunu birinci elden göstermez.

## Başvuru metni (CİMER başvuru alanına aynen)

<!-- METIN-BASI -->
4982 sayılı Bilgi Edinme Hakkı Kanunu kapsamında, Bakanlığınızın "tarimorman.gov.tr" internet sitesine ilişkin aşağıdaki bilgi ve belgelerin tarafıma verilmesini talep ederim.

1) Sitenin robots.txt dosyası tüm otomatik erişimi ("Disallow: /") kapatmaktadır. Bakanlık haber ve duyurularının (başlık, yayın tarihi, bağlantı) otomatik olarak izlenmesine izin verilen bir yol (RSS akışı, API, açık veri hizmeti ya da belirli bir yol için izin) bulunup bulunmadığı; bulunuyorsa adresini ve kullanım koşullarını (istek sıklığı, kimlik bildirimi) gösteren mevcut belge.
2) Böyle bir yol yoksa, kamuya açık haber ve duyuru sayfalarının düşük sıklıkta (günde birkaç istek) ve kimliği açıkça bildiren bir yazılımla okunması için izin başvurusunun hangi birime ve hangi usulle yapılacağı bilgisi.
3) İl Tarım ve Orman Müdürlüklerinin alt alan adlarındaki ("il adı.tarimorman.gov.tr") sitelere otomatik erişim için ayrı koşul olup olmadığına dair mevcut belge.

Talebim tarım haberlerinin kaynağından doğru aktarılması amacıyladır; kişisel veri, tam metin arşivi ya da kapalı bölümlere erişim talep etmemekteyim. Talebim yeni bir çalışma veya analiz gerektirmemekte olup yalnızca mevcut bilgi ve belgelerin paylaşılmasına ilişkindir. Bilgi mevcut hâliyle başka bir birimde bulunuyorsa başvurumun o birime iletilmesini rica ederim. Belgelerin bir kısmı verilemiyorsa verilebilen kısmın verilmesini, verilemeyen kısım için gerekçenin bildirilmesini rica ederim. Erişim için 4982 sayılı Kanun'un 10. maddesi uyarınca bir ücret gerekiyorsa tutarın önceden bildirilmesini, cevabın aynı Kanun'un 11. maddesindeki sürede verilmesini rica ederim. Cevabın elektronik ortamda (e-posta ya da CİMER üzerinden) verilmesini talep ederim.
<!-- METIN-SONU -->

## Cevap gelirse

- RSS, API ya da açık veri adresi bildirilirse: kayda (`config/global_sources.json`) bu adres eklenir; robots kuralı yine uygulanır.
- Yazılı izin gelirse: izin belgesi depoya eklenir. Robots istisnası yalnız o belgeye dayanarak, belgede yazan yol ve sıklıkla ve editör onayıyla tanımlanır.
- Hiçbir durumda robots kuralı belge olmadan gevşetilmez.
