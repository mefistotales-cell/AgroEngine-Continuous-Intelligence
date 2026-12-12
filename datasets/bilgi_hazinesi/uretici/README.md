# Bilgi hazinesi üreticisi (Türkiye ve Dünya şablonları)

Bu klasör, editörün yüklediği kaynak belgelerden (TOB/TEPGE SPB raporları, FAOSTAT toplu dosyaları, makaleler, TÜİK tabloları) Türkiye ve Dünya bilgi hazinesi şablonlarını dolduran ayrıştırıcı ve üretici kodu içerir.

## İçerik
- `turkiye_hazine_doldur.py`: Türkiye şablonunu doldurur. Veri bloklarını `ek2.py` üzerinden yükler.
- `tutarlilik_denetim.py`: Sayfalardaki yinelenen anahtarları ve çelişkileri denetler.
- `*_veri_yap.py`, `*_ayikla.py`: Kaynak belgelerden tabloları ayıklar ve yan JSON dosyalarını yazar.
- `*_blok.txt`, `*_blok_yaz.py`: Ayıklanan değerleri hazine satırına çeviren bloklardır.
- `dunya_doldur.py` ve `dunya_belge.py`: Dünya şablonunu FAOSTAT toplu dosyalarından (QCL, PP, TCL, RFN, QV, FS, ASTI) ve belge tablolarından doldurur.
- `dunya_denge.py`: FAOSTAT FBS, SUA ve gıda dışı bilanço (CB) verilerini tüm ülkeler için ayrı bir gıda dengesi dosyasına yazar.
- `DUNYA_SABLONU_DURUM.md`: Dünya şablonunda hangi veri seti ve belgenin girildiğini, hangisinin neden girilmediğini gösterir.
- `BILGI_HAZINESI_EKSIK_TALIMATI.md`: Bilgi hazinesi eksiklerini kapatma talimatı.
- `*.json`: 1,1 MB'tan küçük ayıklanmış ara veriler.

## Bilerek dışarıda bırakılanlar
- **Üretilmiş xlsx çıktıları.** Türkiye çıktısı yaklaşık 63 MB, Dünya çıktısı yaklaşık 147 MB'tır. Dünya çıktısı 90 MB sınırını aşar; ikisi de üretilmiş ikili dosyadır.
- **`ek2.py` (yaklaşık 17 MB).** Ayıklanmış değerleri satır satır gömen üretilmiş veri modülüdür. Bloklar (`*_blok.txt`) ve ayıklayıcılar buradadır, ama `ek2.py`'nin tamamı buradaki bloklardan otomatik yeniden kurulamaz. Bu yüzden `turkiye_hazine_doldur.py` bu dalda tek başına uçtan uca çalışmaz.
- **Ham yüklemeler ve büyük ara dosyalar.** Bunlar: FAOSTAT zip'leri, PDF'ler, `medas_rar1.json` (28 MB) ile `fao_fbs*.json`, `fao_sua.json`, `fao_tcl.json`, `fao_pp.json`, `fao_qi.json` gibi 1,1 MB'tan büyük ara dosyalar.

## Kurallar
- Hücrede yalnızca kaynakta yazan değer bulunur; boş hücre "bilinmiyor" demektir. 2026 dışındaki her değerin notunda "DİKKAT: X değeri, 2026 değil." yazar.
- Projeksiyonlar ve modeller alınmaz. FAO verisinde I bayraklı değerler alınmaz. E bayraklı miktarlar da alınmaz; FAO'dan türetilmiş endeks, oran ve denge tablolarında E kabul edilir.
- Çelişkiler "Veri çelişki" sayfasında KZ/KT/KK kararlarıyla kaydedilir.
- Kod `python3 -I` ile ve yollar argüman olarak verilerek çalıştırılır. Ağ erişimi yoktur. Yayın kapalıdır.
