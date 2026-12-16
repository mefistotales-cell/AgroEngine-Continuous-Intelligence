# PC, GitHub ve depo hazinesi sınıflaması

Bu klasör Mustafa'nın Windows bilgisayarından (İndirilenler, Masaüstü, ana dizindeki AgroEngine klasörleri), sahibin GitHub depolarından ve main üzerindeki hazine dosya listelerinden gelen kayıtların sınıf ve motor dağılımını tutar. Ham veri burada yok. Ham dosyalar, temiz CSV'ler ve kayıt düzeyindeki manifest kutuda duruyor (`/workspace/agroengine/pc_import/`).

## Kural

Her kayıt tek tek işlendi, hiçbir kayıt atlanmadı. Her kayda `config/hazine_sinif.json` (main 23c939f) içinden bir sınıf ve beş motordan biri verildi. Boş alan yok; bilinmeyen alana neden kodu yazıldı. Konu dışı kayıtlar silinmedi, `durum=arsiv` ve `arsiv_nedeni` ile işaretlendi. Kişisel, şirket, finansal ve hukuki dosyalar bilerek dışarıda bırakıldı ve yalnız sayı olarak raporlandı. İşlenen + atlanan = giren.

## Sayılar

- Toplam işlenen kayıt: 11.706.236
- Kullanılan sınıf sayısı: 20 (sözleşmede 25)
- Motor dağılımı:
  - Ekonomik veri (app.economics): 5.309.570
  - Bölgesel ürün takvimleri (app.ekim_dikim): 4.097.317
  - Hayvancılık araştırması (app.hayvancilik): 2.279.945
  - Ortak muhakeme motoru (app.arastirma_yurutucu): 17.005
  - Agtech araştırma (app.agtech): 2.399

FAOSTAT dosyalarında bir satır (alan, kalem ve öğe serisi) bir kayıttır; yıl hücreleri o kaydın değerleridir. TÜİK MEDAS pivot ve xls tablolarında her değer hücresi ayrı kayıttır.

## Dosyalar

- `kaynak_mutabakat.csv`: kaynak başına giren, işlenen, atlanan.
- `sinif_motor_dagilimi.csv`: sınıf, motor ve kaynak başına kayıt sayıları.
- `motor_devir.json`: sınıfların üretici ve tüketici motorları, kayıt sayılarıyla.
- `dosya_manifest_pc.csv`: kutuya kopyalanan her dosyanın sha256 değeri, işlem türü ve kayıt sayısı.
- `github_mutabakat.csv`: depo ve kayıt türü başına sayılar.
- `atlananlar.csv`: aşağıdaki liste.

## Atlananlar

Kayıt düzeyinde atlanan: yok, 0. Dosya düzeyinde kopyalanmayan ya da bilerek dışarıda bırakılanlar:

| Kaynak | Neden | Sayı | Açıklama |
|---|---|---|---|
| PC | bos_dosya | 1 | 0 bayt |
| PC | 100MiB_kopya_siniri_ustu | 5 | kopya aracı 100 MiB sınırı; zip içerik listesi PC üzerinde okundu, kayıtları işlenmedi |
| PC | kopya_ayni_sha256 | 20 | aynı sha256 asıl dosya işlendi |
| PC | kod_kopyasi | 9 | depo kodunun eski kopyası |
| PC | gizli_finansal | 3 | bilinçli hariç (yalnız sayı) |
| PC | agroengine_verisi_degil_belirsiz | 4 | sahibin onayı gerekli |
| PC | belirsiz_dilekce | 1 | kişisel olabilir, sahibin onayı gerekli |
| PC | belirsiz_icerik | 8 | tarımla ilgisi belirsiz, sahibin onayı gerekli |
| PC | kopya_ayni_ad | 3 | Ders İçerikleri (1-3).pdf, asıl kopyalandı; sha256 karşılaştırılmadı |
| GitHub | bilincli_haric_depo | 120 | konkordato-takip ve fis-defteri içerikleri (hukuki/finansal); gemini-Api-key klonlanmadı |

Bunlara ek olarak İndirilenler'deki 942 dosya ve Belgeler klasöründeki 48 dosya kişisel, şirket, finansal ya da hukuki olduğu için açılmadı ve kopyalanmadı. 159 dosya tarımla ilgisiz (kurulum dosyası, oyun aracı, görsel), 54 dosya yazılım arşivi, 122 dosya Office kilit dosyası olarak arşiv listesine yazıldı. Adları kutuda, `_meta/envanter_pc_downloads.tsv` içinde.

## Bilinen konular

- Ham MGM ölçümleri (7.703 kayıt) yalnız kutuda; izin olmadan depoya konmaz.
- `app.agroengine_orchestrator.dag()` main üzerinde `dongu` döndürüyor: `ekim_takvimi` bölgesel ürün takvimlerinden ekonomik veriye, `bolgesel_istatistik` ekonomik veriden bölgesel ürün takvimlerine devrediliyor. Sözleşmeye dokunulmadı.
- research.duckdb kutuda yok. Hazine tablo kayıtları sunucuda ve ZEY-106 kapsamında; burada yalnız `hazine_duzen.tara` dosya listeleri sayıldı (563 kayıt, 10 karantina).
- İkinci sunucu: depo sırlarında yalnız `SERVER_HOST` adı var (AgroEngine ve ayasiz-erken-uyari). Belgelerde tek sunucu (Hetzner) geçiyor. Durum: beklemede, adres bilinmiyor.
