# Bilgi edinme başvurusu taslağı: TÜBİTAK ULAKBİM (DergiPark ve TR Dizin)

Durum: **taslak, gönderilmedi.** Gönderim yalnız editörün açık onayıyla (V7 Türkiye talimatı: "Kullanıcı onayı olmadan başvuru gönderme").

- **Kurum (CİMER'de seçilecek):** Türkiye Bilimsel ve Teknolojik Araştırma Kurumu (TÜBİTAK). Birim: ULAKBİM.
- **Başvuru türü:** Bilgi edinme
- **Başvuru metni:** 1733 karakter (3.000 altında tutuldu; sınır resmî kaynaktan doğrulanmadı, gönderimden önce CİMER ekranında kontrol edilmeli)
- **Ek:** yok. Ek dosya kuralı resmî kaynaktan doğrulanmadı; bu metin ek gerektirmez. Kişisel bilgiler CİMER formunun kendi alanlarına girilir, metne yazılmaz.

## Neden (13 Aralık 2026 ölçümü)

| Hizmet | Bulunan | Sonuç |
|---|---|---|
| DergiPark OAI-PMH | `https://dergipark.org.tr/api/public/oai/?verb=Identify` 200 döndürüyor | robots.txt `User-agent: *` için `Disallow: /api/`: kullanılmadı |
| TR Dizin arama | `https://search.trdizin.gov.tr/robots.txt` robots dosyası yerine HTML (uygulama sayfası) döndürüyor | Robots kapımız (`app/robots_gate.py`) HTML'i "yasak" sayar: kullanılmadı |
| TR Dizin kurumsal site | `https://trdizin.gov.tr/robots.txt`: `Allow: /`; site haritasında 11 bilgi sayfası | API, toplu indirme ya da dizinlenen dergi listesi yok |

Şu anki izinli yol: DergiPark ve Türkiye makalelerinin künyeleri OpenAlex'ten (`app/api_kanallari.py`: `openalex_tr`, `openalex_turkce`). Bu yol DergiPark'ın tamamını ve TR Dizin kapsamını ayırt edemez.

## Başvuru metni (CİMER başvuru alanına aynen)

<!-- METIN-BASI -->
4982 sayılı Bilgi Edinme Hakkı Kanunu kapsamında, TÜBİTAK ULAKBİM tarafından işletilen DergiPark ve TR Dizin hizmetlerine ilişkin aşağıdaki bilgi ve belgelerin tarafıma verilmesini talep ederim.

1) TR Dizin'de dizinlenen dergilerin güncel listesinin (dergi adı, ISSN/e-ISSN, konu alanı, dizine giriş yılı) mevcut hâliyle (Excel, CSV ya da PDF; biçim fark etmez) verilmesi.
2) DergiPark'ın "https://dergipark.org.tr/api/public/oai/" adresindeki OAI-PMH hizmetinin üçüncü kişilerin otomatik meta veri derlemesine açık olup olmadığı, açıksa kullanım koşullarını (istek sınırı, kimlik bildirimi) gösteren mevcut belge. Sitenin robots.txt dosyası "/api/" yolunu kapattığı için bu hizmeti kullanmadım.
3) TR Dizin yayın ve atıf verilerine otomatik erişim için kamuya açık bir arayüz (API) ya da toplu veri hizmeti bulunup bulunmadığı, bulunuyorsa kullanım koşullarını gösteren mevcut belge. "search.trdizin.gov.tr/robots.txt" adresi robots dosyası yerine bir web sayfası döndürdüğünden otomatik erişim koşulları bu adresten anlaşılamamaktadır.

Talebim tarım bilimleri alanındaki makalelerin künye bilgilerinin (başlık, yazar, dergi, yayın tarihi, DOI) izlenmesi amacıyladır; tam metin ya da kişisel veri talep etmemekteyim. Talebim yeni bir çalışma veya analiz gerektirmemekte olup yalnızca mevcut bilgi ve belgelerin paylaşılmasına ilişkindir. Belgelerin bir kısmı verilemiyorsa verilebilen kısmın verilmesini, verilemeyen kısım için gerekçenin bildirilmesini rica ederim. Erişim için 4982 sayılı Kanun'un 10. maddesi uyarınca bir ücret gerekiyorsa tutarın önceden bildirilmesini, cevabın aynı Kanun'un 11. maddesindeki sürede verilmesini rica ederim. Cevabın elektronik ortamda (e-posta ya da CİMER üzerinden) verilmesini talep ederim.
<!-- METIN-SONU -->

## Cevap gelirse

- Dergi listesi gelirse: ISSN'ler OpenAlex sorgusuna süzgeç olarak eklenir (`primary_location.source.issn`), böylece "TR Dizin dergileri" ayrı kanal olur.
- OAI-PMH izni yazılı gelirse: izin belgesi depoya eklenir, robots istisnası yalnız o belgeye dayanarak ve editör onayıyla tanımlanır.
- Hiçbir durumda robots kuralı belge olmadan gevşetilmez.
