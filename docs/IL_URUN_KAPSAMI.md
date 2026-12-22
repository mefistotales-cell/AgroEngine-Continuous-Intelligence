# 81 il × ürün üretim kapsamı

Bu belge AgroEngine'in il ve ürün düzeyindeki üretim verisini anlatır. Borsa ve hal fiyatları burada değildir: kod, veri ve belge 22 Aralık 2026'da editör kararıyla Çukurova Defteri deposuna taşındı (`tarimdapusula-brecete`, `yayin/veri/`). AgroEngine'e borsa ya da hal fiyatı toplayan kod eklenmez.

## Üretim verisi
- `datasets/official/medas_il.csv.gz`: 81 il, 2004–2025, 235 TÜİK ürün kodu.
  - Tahıllar ve diğer bitkisel ürünler: 96 kod.
  - Sebzeler: 58 kod.
  - Meyve, içecek ve baharat bitkileri: 81 kod.
  - Göstergeler: ekilen ve hasat edilen alan, üretim, verim, meyvelik alanı, ağaç sayısı.
- 10 Aralık 2026'da 99 kodluk bir TÜİK ürün listesiyle karşılaştırıldı; 96'sı burada var. Eksik 3 kod: `01.11.71.00` (Fasulye, Kuru), `01.19.10.10` (Fiğ (Yeşilot), üst kod) ve `01.19.31.06` (Fiğ Tohumu).
- Ad farkı tek koddadır: `01.28.30.00.12`. Burada "Yağrağı" yazımı var; bu MEDAS dışa aktarımının kendi yazımıdır, düzeltilmedi.
- Eksik olan veri: il bazında hayvan sayıları ve hayvansal üretim. Envanterde `hay-11` olarak açıktır. MEDAS bu ortamdan kapalı olduğu için editörün Excel indirmesi gerekiyor.

## Matris
`datasets/pazar/il_urun_uretim_matrisi.csv` 81 il × katalog ürünüdür ve 1.634 satır içerir. Her satırda TÜİK'in son yılı (2025) için üretim, ekilen alan ve meyvelik alanı vardır. TÜİK'in 0 yazdığı üretim `tuik_sifir_uretim` olur. Tabloda kaydı olmayan il-ürün satırı yazılmaz; sıfır üretim sayılmaz.

Matrisi maliyet kapsamı kullanır (`scripts/maliyet_kapsam.py`). 10 Aralık 2026'daki eski dosya (`il_urun_pazar_matrisi.csv`) borsa ve hal sütunları da taşıyordu. TÜİK sütunları yeni dosyada değer değer aynıdır; prototip ve pilot raporlarındaki eski SHA-256 (`356b01b2…`) o dosyaya aittir ve git geçmişinden okunabilir.

`datasets/pazar/il_urun_kapsami.json` il başına üretimi olan TÜİK ürün kodu sayısını ve aşağıdaki aday listesini taşır.

## Fiyat
AgroEngine'in kullandığı tek ürün fiyatı TÜİK'in Türkiye geneli aylık üretici fiyatıdır (`datasets/pazar/tuik_uretici_fiyat_aylik.csv`, `docs/TUIK_SDMX.md`). Bu il fiyatı ya da işlem fiyatı değildir.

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
python scripts/il_urun_kapsami.py
```
Betik ağa çıkmaz.
