# AGROVOC kavram sınıflandırması

AGROVOC, FAO'nun çok dilli tarım sözlüğüdür (CC BY 4.0). Yapay zekâ kullanmadan ürün ve hayvan adlarını dillere göre eşleştirmeye yarar.

- `scripts/agrovoc_build.py`: Her ürün anahtarı için AGROVOC Skosmos REST API'sinde İngilizce tercihli adı tam eşleşen kavramı bulur ve tr, en, es, pt, fr, de, it dillerindeki tercihli ve diğer adlarını `config/agrovoc_concepts.json`'a yazar. Bulunamayan ürün `not_found` listesine girer, tahmin edilmez.
- `.github/workflows/agrovoc.yml`: Ayda bir (ve elle) dosyayı yeniden üretip depodakiyle karşılaştırır; fark varsa uyarı verir. Depoya yazmaz; güncelleme PR ile yapılır.
- `app/comparison/match.py`: Elle yazılmış adlar korunur, AGROVOC adları eklenir. Parantezli, rakamlı, 3 harften kısa adlar ve başlıkta başka anlama gelen adlar (`AGROVOC_EXCLUDE`: ör. fr "avocat" = avukat, es "papa", tr "bal", "ekin", it "latte") alınmaz. Karşılaştırma raporundaki her satırda `agrovoc` alanı ürünlerin AGROVOC kimliklerini verir (ör. buğday `c_8373`).
- İlk çekim (7 Aralık 2026): 23 ürünün 23'ü bulundu, 229 ad.
