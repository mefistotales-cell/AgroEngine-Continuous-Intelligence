# İzin başvurusu taslağı: T.C. Tarım ve Orman Bakanlığı (bilgi amaçlı otomatik erişim ya da resmî veri kanalı)

Durum: **taslak, gönderilmedi.** Başvuruyu yalnız editör gönderir. Kişisel bilgiler yer tutucudur (`[AD SOYAD]` gibi); doldurma işi editöre aittir.

- **Kurum:** T.C. Tarım ve Orman Bakanlığı. İlgili birimler: Bilgi İşlem Dairesi Başkanlığı ve Tarımsal Araştırmalar ve Politikalar Genel Müdürlüğü (TAGEM).
- **Kanal:** CİMER ya da 4982 sayılı Bilgi Edinme Hakkı Kanunu kapsamında yazılı başvuru. İki kanal birlikte kullanılmaz; editör birini seçer.
- **İlgili taslak:** `docs/bilgi_edinme/6-tarim-orman-otomatik-erisim.md`. O taslak bilgi edinme sorusudur (izin yolu var mı?). Bu belge doğrudan izin ya da veri paylaşım kanalı talebidir.

## Gerekçe (ölçülmüş durum)

| Kanal | Durum | Kanıt |
|---|---|---|
| www.tarimorman.gov.tr | `robots.txt`: `Disallow: /`; okunmuyor, yasak aşılmıyor | Sunucu okuması, 13 Ara 2026 (`server-status.json` → `kaynak_kesfi`, `tob_erisim`) |
| DSİ (www.dsi.gov.tr) | `robots.txt` ile tümüyle kapalı | Sunucu okuması, 13 Ara 2026 |
| Bakanlık alt alan adları (arastirma., il müdürlükleri, kutuphane., bulten., akademi., istatistik., vetkontrol.) | Kendi `robots.txt` dosyalarıyla ölçülüyor | `app.tob_envanter`, sunucu |
| Bilimsel yayınlar | OpenAlex üzerinden künye listesi (açık erişimli olanlarda tam metinden yalnız bilgi çıkarımı) | `config/tob_openalex.json`, `datasets/bilim/tob_kunyeler.jsonl.gz` |

Bakanlığın duyuru, istatistik ve rapor sayfaları ana alan adında olduğu için bu bilgiye birinci elden ulaşılamıyor. Talep, bu bilginin izinli bir yoldan alınmasıdır.

## Başvuru metni

<!-- METIN-BASI -->
Sayın İlgili,

[KURUM/PROJE ADI] olarak tarım alanında kaynaklı ve doğrulanabilir bilgi derleyen, ticari olmayan bir araştırma çalışması yürütmekteyiz. Çalışmamızda Bakanlığınızın kamuya açık haber, duyuru, rapor ve istatistik sayfalarını yalnız bilgi amacıyla (bulgu, sayı, yöntem ve kaynak künyesi) kullanmak istiyoruz. İçerik yeniden yayımlanmamakta ve dağıtılmamaktadır; kullanılan her bilginin yanında Bakanlığınızın ilgili sayfasının bağlantısı kaynak olarak verilmektedir. Ticari kullanım yoktur.

"tarimorman.gov.tr" sitesinin robots.txt dosyası tüm otomatik erişimi kapattığı için bu sayfalara erişmiyoruz. Aşağıdaki seçeneklerden birinin değerlendirilmesini rica ederiz:

1) "AgroEngineResearch" adını açıkça bildiren yazılımımıza, yalnız haber, duyuru, rapor ve istatistik sayfaları için, Bakanlığınızın belirleyeceği sıklıkta (örneğin günde birkaç istek) sınırlı erişim izni verilmesi.
2) Bu bilgilerin paylaşıldığı resmî bir kanal varsa (açık veri portalı, API, RSS akışı ya da toplu dosya) adresinin ve kullanım koşullarının bildirilmesi.
3) İzin için başka bir usul ya da birim söz konusuysa bunun bildirilmesi.

Erişim süresince Bakanlığınızın belirleyeceği istek sıklığına ve koşullara uyulacak; kişisel veri, kapalı bölüm ya da giriş gerektiren içerik talep edilmemektedir. Bilgi mevcut hâliyle başka bir birimde bulunuyorsa başvurumuzun o birime iletilmesini rica ederiz. Cevabın elektronik ortamda verilmesini talep ederiz.

Saygılarımızla,
[AD SOYAD]
[KURUM/PROJE ADI]
[İLETİŞİM BİLGİSİ]
<!-- METIN-SONU -->

## Cevap gelirse

- **Resmî kanal bildirilirse** (açık veri, API, RSS, toplu dosya): kanal kayda eklenir. Robots kuralı yine uygulanır.
- **Yazılı izin gelirse:** izin belgesi depoya eklenir. Robots istisnası yalnız o belgeye dayanarak, belgede yazan yol ve sıklıkla, editör onayıyla tanımlanır.
- **Ret ya da cevap yoksa:** ana site okunmaz. Bilgi açık kanallardan toplanmaya devam eder: OpenAlex yayınları, Bakanlık alt alan adları, TÜİK ve Resmî Gazete.
- Hiçbir durumda robots kuralı belge olmadan gevşetilmez.
