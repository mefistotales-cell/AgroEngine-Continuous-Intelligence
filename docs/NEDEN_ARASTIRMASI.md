# Neden araştırması

Sıçrama gruplarının kaynaklı açıklaması. Plan ve bağlayıcı kararlar: `docs/NEDEN_PLANI.md` (bölüm 9). Sıralama girdisi: `docs/neden/55_yaygin_gruplar_siralama.csv` (55 grup). Bu belge yapılan dilimi anlatır. Yapay zekâ neden yazmaz. Kaynak yoksa cümle "neden bilinmiyor" olur. `publish_enabled` kapalı kalır.

## N1 — kaynak kataloğu

`config/cause_sources.json` planın 3. bölümündeki kaynakları tutar. Şema: `config/schemas/cause_sources.schema.json`. Doğrulama: `app/cause_sources.py`.

Her satırda kimlik, ad, https adres (yoksa `null`), kategori (`iklim`, `ekonomi`, `bilimsel`, `veri_tanim`), biçim, yıl kapsamı, il düzeyi, lisans notu, yayıncı, köken, güven tavanı ve kullanım vardır. Katalog alıntı, neden cümlesi ve ölçüm taşımaz. Lisans şartı bu dilimde okunmadı; alan `doğrulanmadı`dır. Okununca değer `okundu: ` ile başlar.

Güven tavanı, o kaydın yalnız başına çıkabileceği en yüksek düzeydir. Başarılan güven değildir.

| Durum | Tavan |
|---|---|
| Hesap yok, kullanılmaz, adres yok, gönderilmez | G0 |
| Haber, ikincil kaynak veya belirli belge olmayan kapı | G1 |
| Tek birincil belge | G2 |

"Açıklandı" G3 (iki köken-bağımsız birincil kaynak), G4 (editör onayı) ya da aşağıdaki resmî kaynak yoluyla olur. G3 bu dilimde üretilmez. `origins_differ` iki köken kimliğinin ayrı olup olmadığına bakar; alıntı ve eşleşme yokken True, neden kuruldu demek değildir. `dogrulanmadi` köken çifte girmez. `same_origin_as` ile bağlanan kökler ayrı sayılmaz.

**Katı G3 (9 Aralık 2026, talimat madde 3, seçenek b).** Her kanıt iki alan taşır: `kanit_sinifi` ve `nedensellik`.
- **K1:** Aynı ölçünün bağımsız sayısal kanıtı.
- **K2:** Olay ya da idari kanıt (don raporu, Karar, revizyon notu).
- **K3:** Başkasının sayısını yeniden yayımlayan kaynak.
- **G2:** Tek birincil alıntı yıl, ürün ve ölçüyü **tek başına** tam karşılar ve değişimi destekler. Aynı adresteki alıntılar birleştirilmez.
- **G3:** En az iki K1, farklı kökenden. Verinin kendi kökeni (TÜİK), öngörü ve haber bağımsız teyit sayılmaz. K2 ve K3 bağımsızlık eklemez.
- **Açıklandı:** G3 ya da G4'e ek olarak, `nedensellik` işaretli bir alıntının ürünü anması gerekir. Böyle bir alıntı yoksa cümle "Değişim kaynakta var. … Neden-sonuç kanıtı yok: kanıt yetersiz." olur; "Aday neden" yazılmaz.
- **Grup çıktısı:** Her grup için `k1` (bağımsız kökenler), `k2`, `nedensellik` ve `g3` ("G3" ya da "kanıt yetersiz") ayrı ayrı yazılır.
- **Eksik etiketi:** Nedensellik alıntısı var ama sayısal destek G2'ye ulaşmıyorsa grup "nedensellik kanıtı var, sayısal destek yok" etiketini alır. Bu bir hüküm değildir; editöre neyin eksik olduğunu gösterir. Bu partide 2025 kayısı bu etiketi taşıyor.
- **Sınıf belgeye verilir, yayımcıya değil:** Bakanlık bülteni TÜİK sayısını aktarıyorsa K3 sayılır. Kendi ölçümünü veriyorsa (ör. il müdürlüğünün yerinde hasar tespiti) o belge ayrıca sınıflandırılır: K1 olur ve köken ölçen birimdir.
- **Bu partide sonuç:** Bakanlık bültenleri TÜİK sayısını aktardığı için K3 sayıldı; TMO alıntıları da dergide yeniden yayımlandığı için K3. Katı kural sonucu 2025 arpa verimi ile 2025 mercimek G2'den G1'e indi, çünkü yıl ile ölçü ayrı alıntılardaydı. Hiçbir grupta G3 yok.

**Resmî kaynak yolu (22 Aralık 2026, editör kararı: "resmî kaynaklar kanıt sayılsın").** G3 bir neden için fazla sıkıydı: Türkiye üretimini TÜİK'ten bağımsız ölçen ikinci kurum yok denecek kadar az. Artık nedeni resmî bir belge açıkça yazıyorsa grup "açıklandı" sayılır. Koşulların hepsi kodda denetlenir (`cause_evidence.resmi_neden`):
- **Yayımcı:** Resmî Gazete, Tarım ve Orman Bakanlığı, TEPGE, TMO, MGM, TÜİK, USDA FAS ya da FAO. Haber, dergi, birlik ve şirket metni bu yola girmez.
- **Olay ve etki aynı alıntıda** geçer ("don nedeniyle … hasar"); etkinin yönü grubun yönüyle aynıdır.
- **Ürün ve yıl** alıntıda ya da aynı belgenin başlığında veya ek listesinde yazar (`ekler` alanı; o da birebir alıntıdır). Belge "geçen yılki" diyorsa yıl, başlıktaki pazarlama yılından okunur.
- **Öngörü** nedeni kanıtlamaz. Belgedeki öngörü sayısı kanıta alınmaz.
- **Ürün hasarı ekim alanını açıklamaz.** Alan grubu için alıntıda alan sözcüğü aranır.

Bu yol güven düzeyini yükseltmez (grup G1 kalır). Kayıt `dayanak: resmî kaynak` taşır ve cümle "Resmî kaynakla açıklandı; değişimin ne kadarının bu nedenden geldiği ölçülmedi." diye biter. "İki bağımsız ölçümle doğrulandı" demek için G3 gerekir; o kural değişmedi. USDA FAS sayılarının öngörü sayılması kararı da (9 Aralık 2026) geçerlidir; yalnız belgenin neden cümlesi kullanılır.

Köken notları (ihtiyat, `config/source_provenance.json` ile aynı çizgi):

- Bakanlık bitkisel üretim bülteni, TEPGE ürün raporu ve FAOSTAT Türkiye üretim sayısı: köken `tuik`.
- TMO söyleşisi: köken `tmo` (yayıncı dergi).
- MGM yayınları: `mgm`. NASA POWER: `nasa`.
- Open-Meteo: `open-meteo`, `ecmwf` ile bağlı, kullanılmaz.
- Şûra belgesi, GTB raporu, DergiPark kapısı ve EDO: tablo veya makale kökeni okunmadı (`dogrulanmadi`).

İklim özeti (sonraki toplama) yalnız `mgm` ve `nasa` satırlarındadır. Copernicus CDS hesabı açılmaz; `cds.climate.copernicus.eu` yoklanmaz. `data.tuik.gov.tr` ve `veriportali.tuik.gov.tr` katalogda adres olarak durmaz. TÜİK yöntem sorusu gönderilmez.

Veri/tanım değişikliği her grupta aday olarak kalır (`data_definition_always_candidate`). Katalog bunu bir kural olarak kilitler; henüz bir gruba neden diye yazmaz.

## Erişim sınaması

CI ve testler ağa çıkmaz. Erişim, elle çalıştırılır:

```bash
python -m app.cause_sources validate
python -m app.cause_sources check-access --timeout 20
python -m app.cause_sources check-access --id nasa-power
```

Komut robots.txt kapısından geçer, TLS doğrulamasını kapatmaz, gövdenin ilk 512 baytından fazlasını okumaz ve gövdeyi yazmaz. Ulaşılamayan adres komutu düşürmez; satır `erişilemedi` olur. `probe: false` olan satıra (hesap yok, kullanılmaz, adres yok, gönderilmez) istek gitmez. Sonuçlar: `erişildi`, `erişilemedi`, `robots yasak`, `giriş veya yasak`, `yönlendi`, `http`, `yoklanmaz`.

`access_note` alanındaki 2026-12-08 kayıtları plan taramasının notudur. Bu komut çalışmadan o not yenilenmez.

## N2 — grup betimlemesi

`app/cause_groups.py` sıralama dosyasındaki 55 grubu kümesiyle birlikte okur. Üyelik, sonraki yılın düzeyi, önceki yılın ters sıçraması ve ulusal yön hazineden hesaplanır. Hepsi `gözlem` etiketlidir.

- Kalıcı kayma (sonraki yıl sıçramanın yarısından az geri geldi): `veri_tanim_adayı`.
- Geri dönüş (yarıdan fazla geri geldi): `olay_adayı`.
- Sonraki yıl yoksa `ölçülemedi`. Bu, kalıcı kayma diye yazılmaz.
- Çukurova: Adana, Mersin, Hatay. Üyelik okunamadıysa sayı uydurulmaz.

Tablo `cause.duckdb` dosyasındadır, 5 MB sınırındadır ve `research.duckdb` içine yazılmaz. server-sync bu adımı çağırmaz.

```bash
python -m app.cause_groups build --archive ARCHIVE --out cause.duckdb
```

## N3 — ilk parti kanıt

`config/cause_evidence.json` on grubu tutar: 2025 kiraz, kayısı, şeftali; 2010 yonca ve korunga; 2025 ve 2022 arpa verimi; 2025 mercimek; 2020 bezelye (yemlik) hasat alanı; 2022 ayçiçeği.

Alıntılar 8 Aralık 2026’da indirilen metinde birebir bulundu. Kod, adres ulaşılırsa alıntıyı yeniden arar. Ulaşılmazsa kayıt `erişilemedi` olur ve CI düşmez. Alıntı metinde yoksa `reddedildi`.

Bu partide hiçbir grup G3 değil; "açıklandı" yazılmaz. Şeftali ve mercimek bülten cümlesiyle, 2025 arpa verimi TMO öngörüsüyle adaydır. Kiraz, kayısı, yonca ve korunga için bulunan cümle grubun ürününü ya da ölçüsünü tam karşılamaz: açıklama "Neden bilinmiyor.", aday ayrıca durur. 2022 arpa verimi, 2020 bezelye hasat alanı ve 2022 ayçiçeği için bu taramada kaynak cümlesi yok: "Neden bilinmiyor." Veri/tanım değişikliği on grupta da adaydır.

```bash
python -m app.cause_evidence validate
python -m app.cause_evidence reverify
```

## Düzenli çalışma (22 Aralık 2026)

`app/neden_motoru.py`, sunucu döngüsünde haftada bir çalışır (`periyot neden_motoru 168`). Grupları betimler, kanıtı değerlendirir, ikisini de `$STATE/neden/cause.duckdb` dosyasına yazar. Hafızaya yalnız `açıklandı` olan grup girer: ya güveni G3/G4 olacak ve neden-sonuç alıntısı bulunacak ya da nedeni resmî bir belge yazacak. Kanıtı sonradan yetersiz kalan açıklama silinmez, geri çekilir. `reverify` döngüde çalışmaz.

22 Aralık 2026 koşusu: 55 grubun 54'ünün illeri bulundu; sonraki yıl 28 grupta değişim kalıcı, 9 grupta geri döndü, 2 grupta karışık, 16 grupta ölçülemedi. Kanıtı olan 10 grubun 7'si G1, 3'ü G0. **Hafızaya giren açıklama: 0.**

Aynı gün resmî kaynak yolu ve 10 yeni kanıt eklendi: kanıtı olan grup 21, **hafızaya giren açıklama 15.** 2025 zirai donu: kiraz, vişne, kayısı, şeftali, nektarin, erik, armut, ayva, badem, ceviz, elma, üzüm (Karar 10396). 2025 arpa verimi: kurak hava (USDA, FAO). 2008 arpa: kuraklık (Karar 2008/13881). 2014 ceviz: don ve kuraklık (USDA).

Açıklanmayan altı grup: 2025 mercimek (düşüş belli, nedeni yazan resmî belge bulunamadı), 2010 yonca ve korunga, 2022 arpa ve ayçiçeği, 2020 yemlik bezelye. 2025 zerdali Karar 10396 listesinde yok; kayısıyla aynı sayılmadı. 2022 ayçiçeği için USDA cümlesi öngörü olduğu için alınmadı. Kalan 34 grup için kanıt aranmadı.

## Resmî belge okuyucu (22 Aralık 2026)

`app/resmi_kanit.py`, sunucu döngüsünde haftada bir, neden motorundan hemen önce çalışır (`periyot resmi_kanit 168`; neden motoru da haftada bire alındı). Elle girilen kanıtla açıklanmayan 40 grup için Bakanlık taramasının bulduğu PDF'lerden adı ürüne, yılı olaya uyanları okur (her koşuda en çok 8 belge). Resmî kaynak kuralını geçen cümleyi sayfasıyla `$STATE/neden/resmi-kanit.json` dosyasına yazar; neden motoru bunu elle girilen kanıta ekler.

Cümleyi kimse gözle okumadığı için süzgeç daha sıkıdır: neden bağı açık yazılacak, yıl yalnız olay yılı olacak; beklenti, başka ülke ve hem artışı hem azalışı anlatan cümle alınmaz. Yapay zekâ kullanılmaz. robots.txt yasağı aşılmaz; okunan belgeye 180 gün, okunamayana 14 gün sonra yeniden bakılır.

Bakanlık sitesi geliştirme ortamından bağlantıyı kestiği için gerçek bir TEPGE raporuyla denenmedi. İlk sonuç sunucudaki ilk haftalık koşudan sonra `resmi-kanit.json` raporunda görülür. Yanlış alınan bir alıntı görülürse süzgeç sınavına (`tests/test_resmi_kanit.py`) eklenir.

## Bu dilimde olmayanlar

İklim özeti indirmesi, aday arama, `neden-incelemesi` issue'su ve `neden-arastirmasi` iş akışı yok. `#170` değişmez.
