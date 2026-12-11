# 81 il × ürün × pazar kapsamı (10 Aralık 2026)

Kaynak paket: `il-urun-kapsami.zip` (Çukurova Defteri deposunun içerik kapsamı ve TÜİK MEDAS ürün listesi). Paketin kendisi depoya konmadı; dosyalarının SHA-256'ları `datasets/pazar/il_urun_kapsami.json` içinde.

## Üretim: paketin "EKSİK" dediği tablolar AgroEngine'de zaten var
- `datasets/official/medas_il.csv.gz`: 81 il, 2004–2025, 235 TÜİK ürün kodu.
  - Tahıllar ve diğer bitkisel ürünler: 96 kod.
  - Sebzeler: 58 kod.
  - Meyve, içecek ve baharat bitkileri: 81 kod.
  - Göstergeler: ekilen ve hasat edilen alan, üretim, verim, meyvelik alanı, ağaç sayısı.
- Paketin 99 TÜİK kodundan 96'sı burada var. Pakette olup burada olmayan 3 kod: `01.11.71.00` (Fasulye, Kuru), `01.19.10.10` (Fiğ (Yeşilot), üst kod) ve `01.19.31.06` (Fiğ Tohumu).
- Ad farkı tek koddadır: `01.28.30.00.12`. Burada "Yağrağı" yazımı var; bu MEDAS dışa aktarımının kendi yazımıdır, düzeltilmedi.
- Eksik olan veri: il bazında hayvan sayıları ve hayvansal üretim. Envanterde `hay-11` olarak açıldı. MEDAS bu ortamdan kapalı olduğu için editörün Excel indirmesi gerekiyor.

## Borsa ve kurum fiyatları: yalnız birincil kaynaktan
`datasets/pazar/borsa_fiyatlari.csv` (46 kayıt). Kaynaklar:
- Adana TB, 9 Aralık 2026 günlük işlem PDF'i.
- Gaziantep TB, 10 Aralık 2026 salon satış sayfası.
- Polatlı TB, 2 ve 10 Aralık 2026; sayfanın kendi JSON servisi.
- ESK, Aralık 2026 karkas geri alım listesi.

Robots.txt bu sayfalara izin veriyor. Ulusal Süt Konseyi robots.txt'si ClaudeBot'u yasakladığı için kullanılmadı; çiğ süt fiyatı zaten hayvancılık hazinesinde var.

Kurallar:
- **Birim.** Kaynakta ne yazıyorsa o kullanılır.
  - ESK: `TL/kg karkas`, KDV hariç.
  - Adana: yalnız "TL" yazıyor; miktar birimi yok.
  - Polatlı: yalnız "Kg" yazıyor; para birimi yok.
  - Gaziantep: hiçbiri yazmıyor.

  Eksik kısım `kanit_gerekli` olarak kalır; `birim` alanı ancak iki parça da kaynakta yazıyorsa dolar.
- **İşlem yoksa fiyat yok.** "İşlem gerçekleşmemiştir" satırı `islem_yok` olur ve fiyat alanları boş kalır, sıfır yazılmaz. Polatlı servisindeki üst toplam satırları (HUBUBAT, BUĞDAY, ARPA…; fiyatı 0, miktarı > 0) ürün fiyatı olmadığı için alınmaz.
- **Fiyat sınıfları ayrı tutulur:** salon satış, serbest piyasa, TÜRİB ortalaması, TMO alım ve sözleşmeli geri alım. Sonuncusu ESK'nin besi sözleşmesi fiyatıdır, piyasa fiyatı değildir.
- **Ürün sınıfı ayrı tutulur.**
  - Buğday kepeği ve çiğit yan üründür; aşurelik paketli buğday işlenmiş üründür. Bunlar buğday ya da pamuk sayılmaz.
  - Lif pamuk (`Roll.`) ile kütlü pamuk ayrı tutulur.
  - Haldeki taze mısır, tane mısırla birleştirilmez.
- Kaynak sayfaların kendisi depoya konmaz ("Tüm hakları saklıdır"). Yalnız değer, adres, tarih ve SHA-256 saklanır.

Paketin 54 borsa satırının doğrulama sonucu:
- 13 satır değer değer aynı.
- 1 satır (USK) hazinede zaten var; yeni kayıt açılmadı.
- 40 satır doğrulanamadı:
  - Gaziantep ve Konya sayfaları artık başka bir tarihi gösteriyor.
  - Mersin TB yanıt vermedi.
  - ESK'nin gösterilen adresinde bu kalem yok.

  Konya sütunu ayrıca alınmadı: sayfa başlığı birimi "Kr." diye veriyor, ama aynı sayfadaki Polatlı değerleri TL/kg düzeyinde. Birim çelişkili.

Ortak hazine: `knowledge.from_market()` her satırı bir `market_price` kaydı olarak ekler. Kayıt kimliği kurum + tarih + fiyat sınıfı + bültendeki ad ile belirlenir. Değişmeyen satır yeni sürüm üretmez; aynı dosyayı iki kez yüklemek mükerrer kayıt oluşturmaz.

## Hal: kapsam var, fiyat yok
`datasets/pazar/hal_urun_kapsami.csv` 354 satırdır: Mersin 196, Antalya 82, Adana 76.
- Ölçü birimi ürün adından alınır: adet 27, bağ 20. Diğer satırlar paketin sütun başlığına göre kg sayılır, ama bu kaynakta doğrulanmadı.
- Paketin "TL/kg" sütununda adet ve bağ fiyatları da bulunduğu için ve bültenlerin tarihi ile kaynak adresi olmadığı için fiyat **alınmadı**.
- Katalog eşleşmesi ad tabanından yapılan yaklaşık bir eşleşmedir.

## Matris
`datasets/pazar/il_urun_pazar_matrisi.csv` 81 il × katalog ürünüdür ve 1.634 satır içerir. Her satırda şunlar var:
- TÜİK 2025 üretimi ve alanı;
- borsa fiyat kaydı ve işlem olmayan kayıt sayısı;
- hal bülteninde geçip geçmediği.

Üretim durumu ayrı yazılır: `tuik_sifir_uretim` (TÜİK 0 yazmış) ile `tuik_tablosunda_yok` birbirinden ayrılır.

## Çukurova Defteri içerik kapsamı ayrı
`il_urun_kapsami.json` → `cukurova_defteri_icerik_kapsami`. Bu bölüm yayın sitesinin yazı kapsamıdır: yazıda hiç geçmeyen 26 il ve hayvansal konu sayfa sayıları. AgroEngine'in veri kapsamı değildir.

## AGROVOC
`scripts/agrovoc_build.py` 9 ürünü (nohut, mercimek, kuru fasulye, soğan, çay, fındık, kayısı, şeker pancarı, yulaf) AGROVOC'ta buldu. Kimlikler `il_urun_kapsami.json` → `agrovoc_aday_kavramlar` içinde duruyor.

`config/agrovoc_concepts.json`'a **eklenmedi**. Maliyet motoru (`agroengine_hesap.crop_keys`) ürün kapsamını bu dosyadan okuyor; ekleme motoru 23 üründen 32'ye genişletirdi. Bunun için editör kararı gerekiyor.

Bunların AGROVOC adlarındaki belirsiz sözcükler `match.AGROVOC_EXCLUDE` listesine eklendi:
- fr "thé" → "the";
- "Ceci";
- "Linse"/"lentille" (mercek);
- "damasco" (Şam).

Not: elle yazılmış ad listesinde (`match.PRODUCTS`) "lentille" ve "linse" zaten var. Bu listeye dokunulmadı; editör kararına bırakıldı.

## Yeniden üretim
```
python scripts/il_urun_kapsami.py --paket <il-urun-kapsami klasörü> --sayfa <indirilen sayfalar> --erisim 2026-12-10
```
Ağ erişimi yalnız sayfaları indirmek için gerekir; betik ağa çıkmaz.
