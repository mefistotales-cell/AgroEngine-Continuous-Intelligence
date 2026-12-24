# Sistemin amacı

Editör yönü, 24 Aralık 2026. Bütün motorlar, yapay zekâ adımları ve yazılar bu amaca hizmet eder.

> **Durum, 24 Aralık 2026 (editör kararı):** Hipotez, senaryo ve deneme işleri yeni sürümde çalışmaz; döngü araştırma, çözüm ve yazı düzeniyle sürer.
> Aşağıda bu işleri anlatan bölümler kodda duran ama kapalı olan düzeni anlatır (`scripts/server/cycle.sh`, `HIPOTEZ=0`).

**Bulunanlardan yeni olanı bulmak, tarımın 5, 10 ve 20 yıl sonra nereye evrileceğini senaryolarla kurmak ve bulunanın sahada uygulanmasını sağlamak.**

- Denenmişi bulup anlatmak amaç değildir. Hazır araştırma malzemedir: yeni fikrin hangi parçasının kanıtlı olduğunu gösterir.
- Zincir: dünyanın gidişi → doğacak ihtiyaç → hipotez → deneme → sonuç → yeni hipotez. Tutmayan sonuç da ilerlemedir.
- Aşağıdaki eski bir yön bu amaçla çelişirse bu amaç geçerlidir. Değişmeyenler: fikir bulgu diye sunulmaz, kaynaksız sayı yazılmaz, yayın ve saha
  denemesi editör kararıyla başlar.

## Yola çıktığımız soru (22 Aralık 2026)

**Türkiye tarım ve hayvancılıkta dünyanın neresinde, neden ilerisinde değil ve ne yapılırsa ilerler?**

- Çiftçi neden kazanamıyor, halk neden pahalı yiyor, kazanç zincirin hangi halkasında toplanıyor?
- Neden ithal ediyoruz? Tarım ve hayvancılık neden gelişmiyor? Bilgi neden dağınık?
- Her sorunun nedeni, çözümü ve denenebilir projesi yazılır. Çiftçi bilinçlenir, yetkiliye ne istendiği açıkça söylenir.

**Kapsam (editör yönü, 22 Aralık 2026): dünya geneli ve bütün Türkiye.** Araştırma tek bir ülkeye ya da yöreye bağlanmaz. Çözüm dünyanın
her yerinde aranır; Türkiye'nin hangi bölgesinde nasıl işe yarayacağı yazılır. Hiçbir bölgeye sıralamada öncelik verilmez.
Yazıda ülke ya da bölge karşılaştırması yapılmaz; uygulanabilirlik anlatılır: nerede, kim, nasıl.

**Ezber değil, araştırma (editör yönü, 22 Aralık 2026).** İnsan genel cevabı herhangi bir yapay zekâya sorup alabilir; bunun için bu sisteme gerek
yoktur. Yapay zekâ burada kendi sorusunu sorar, cevabı için motorlardan araştırma ve veri ister (`app/talep_masasi.py`), gelen sonuçtan yeni neden ve
yeni çözüm çıkarır. Değer, sistemin topladığı kaynaklı bulguların bir araya gelmesindedir. Konu listesi kapalı değildir.

## Uzun vadeli hedef: başvuru kurumu

Editör yönü, 22 Aralık 2026. AgroEngine üniversitelerin, bankaların, kamunun ve çiftçinin başvurduğu, kaynak gösterebildiği
bağımsız bir tarım bilgi kurumu olacak.

- Ölçü toplanan kayıt sayısı değil, **güvenle kaynak gösterilebilen bilgi sayısıdır**.
- Kaynak gösterilen veri seti kökenini, yöntemini, sınırını, lisansını ve sürümünü taşır; çelişki gizlenmez, düzeltme yeni sürümle
  yapılır.
- Uzman onayı ve DOI olmayan set "taslak" kalır. İlk set: `datasets/atif/misir-cukurova/`.
- Temel bilgi çiftçiye ve araştırmacıya ücretsizdir.

## Ne değildir

- Fiyat ya da maliyet rakamı toplamak amaç değildir. Maliyet her yıl değişir; kaydedilir ama hedef, zorunlu soru ya da engel
  olmaz. Yüksek girdi fiyatı çözülecek bir sorundur.
- "Dünyada böyle, Türkiye'de böyle değil" demek yetmez; neden böyle olduğu ve ne yapılacağı yazılır.

## Ana iş: hipotez

Editör yönü, 23 Aralık 2026: "Ana işimiz hipotez olmalı; her şeyden, eskiden yeniden, defalarca hipotez yaratmalıyız."

Yapay zekâ hazinedeki eski ve yeni bulgulardan, sistemin sonuçlarından ve önceki hipotezlerden yeni hipotez kurar. Motor hipotezin hangi halkasının
kanıtsız olduğunu bulur ve onu araştırır. Yayınlar sınar; sonuç yeni hipotezin malzemesidir (`app/hipotez_motoru.py`). Hipotez kanıt değildir: hazineye
bilgi olarak girmez, neden-sonuç diye yayımlanmaz. Desteklenenin uygulaması araştırma havuzunda kendi yayınlarıyla yeniden sınanır.

## Çalışma döngüsü

1. **Araştır:** motorlar `config/sorunlar.json` sorunlarını arar (`arastirma_kuyrugu`, `cozum_kesfi`).
2. **Öğren:** bulunan her bilgi kaynağıyla tek yerde, bilgi hazinesinde birikir (`knowledge`, `hafiza`).
3. **Üret:** yapay zekâ neden, çözüm ve projeyi çözümler (`cozum_uretici`); bundan sorun, neden, çözüm ve öneri sırasıyla akan bir yazı çıkar (`makale`,
   `yazi_masasi`). Makale soru sormaz, konuları bağlar, uygulanabilirliği araştırır (`uygulanabilirlik`) ve çözümün Türkiye'de uygulanması
   hâlinde ne olacağını, nasıl gelişeceğini anlatır; kaynak ya da kanıt yokluğundan söz etmez.
4. **Eksiğini gör:** bilmediği noktayı yeni araştırma görevi yapar, motorlar yeniden çalışır.
5. **Tamamla:** cevap gelince yazıyı yeniler; ertesi ay önceki çözümün üstüne koyarak ilerler.

## Bulunanlardan yeni olanı bulmak (editör yönü, 24 Aralık 2026)

> "Bizim amacımız yeni şeyler bulmak bulunanlardan. Kanıt sunmak doğru ama yeni şeyler bulmak olmalı. Deneme yanılma yapmak, sahada uygulatmak
> ve sonuç alabilmek; başarılı ya da başarısız."

1. **Hipotez:** parçaları yayınla desteklenen, birleşimi ölçülmemiş yeni fikir (`hipotez_motoru`).
2. **Deneme:** fikri Çukurova'da yan yana iki parselde sınayacak plan (`deneme_masasi`, `saha_denemesi`). Hangi parçanın kanıtlı, hangisinin bizim
   fikrimiz olduğu ayrı yazılır. Hazır araştırma yazılarından önce gelir. Denemeyi başlatmak editörün kararıdır.
3. **Sonuç:** sahada tutan ya da tutmayan sonuç kaydedilir (`config/saha_denemeleri.json`) ve yeni hipotezin malzemesi olur. Tutmayan sonuç silinmez:
   tek şey değiştirilip yeniden denenir. Ölçülmemiş sonuç yazılmaz.

## Yarını kurmak (editör yönü, 24 Aralık 2026)

> "Senaryolar yazmalı; 5, 10, 20 yıl ilerisinde oluşabilecek sorunlara çözümler bulmalı. Dünyanın nereye gideceğini, neye evrileceğini senaryolarla,
> denemelerle. Sistemin ana amacı bu olmalı, denenmişleri bulmak değil; uygulanmasını sağlamak."

1. **Senaryo ve ihtiyaç:** `gelecek_motoru` elli gidişi (kuraklık, işçi bulunamaması, hücre temelli et, gübre hammaddesinin kıtlaşması gibi) otuz dört tarım
   alanı, altmış altı iş ve üç ufukla (5, 10, 20 yıl) karşılaştırır; binlerce senaryo üretir. Her senaryo hangi kurumun hangi açığı yaşadığını, sistemin ne yapacağını, kendi fikrimizi ve bugün denenecek işi yazar. Senaryo
   olasılıktır; tahmin ya da bulgu diye sunulmaz, rakam taşımaz.
2. **Birleşim eleği:** `birlesim_elegi` her döngüde yüz milyon ürün × iş × iş × sorun birleşimini yapay zekâsız tarar; parçaları ölçülmüş, birlikte
   denendiği görülmeyen birleşimi hipotez motoruna verir.
3. **Uygulama:** senaryonun ihtiyacı ve eleğin birleşimi hipotez olur, hipotez deneme planına, plan sahaya iner. Geçmişte tutan iş değişen koşulda
   tutmayabilir; tutmayan sonucun geri yazılması öğrenmenin kendisidir.
4. **Biriken hafıza** (`app/ogrenme_defteri.py`; editör, 24 Aralık 2026: "Yeni iş, birikmiş hafızadan başlar"):
   - Yeni iş taramadan değil defterden başlar: bu konuda ne denendi, ne tuttu, ne neden tutmadı. Tarama ancak hafızada olmayan ya da eskimiş kanıt içindir.
   - Her deneme aynı biçimde yazılır: hipotez, koşul, kaynak, sonuç, neden. Tutmayan da yazılır.
   - Kayıtlar sorun, ürün, il, iklim, kaynak ve önceki kayıtla bağlıdır; "kurak yılda buğdayda ne denedik" tek sorgudur.
   - Yeni hipotez, aynı yerde tutanla tutmayanın farkından kurulur.
   - Defter silinmez, üzerine yazılmaz. Yeni sonuç eklenir, eskisinin geçerli olup olmadığı işaretlenir.
   - Öğrenme her döngüde ölçülür (`hafiza_sinavi`): ilgili sonucu olan yeni işlerin kaçı ona dayandı?

## Hibrit otonom ve az masraf

- Arama, süzgeç ve hafıza yapay zekâsız ve ücretsiz çalışır. Yapay zekâ yalnız yeni bulgu varken çağrılır; aynı girdiyle
  ikinci kez çağrılmaz, bütçe ve günlük sınır `model_router` içindedir.
- Yazı kod süzgecinden ve yazandan farklı modelin denetiminden geçer. Son karar editöründür; otomatik yayın kapalıdır.

## Dürüstlük kuralları

- Kaynaksız sayı yazılmaz. Araştırmaya dayanmayan çözüm yazıda olasılık kipiyle geçer; hangileri olduğu editörün doğrulama
  notunda tek tek yazılır.
- Kişi ya da şirket adı vererek suçlama yazılmaz.
