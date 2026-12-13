# AgroEngine yetenek eksikleri

Bu çalışmada motorların yapamadığı ya da zayıf yaptığı işler, gözlenen kanıtla birlikte:

1. **Tam metin kapsamı düşük.** 20 görevde görev başına en fazla 2 tam metin okundu. Toplam 39 tam metin okundu; bunların bir kısmı
   özetle aynı cümleleri verdi ve tekrar olarak bir kez sayıldı. Docling yerine pdfplumber kullanıldı; tablolar okunmuyor.
   Gerekli: Docling ile tablo okuma (sunucuda, editör onayıyla).
2. **Erişilemeyen kaynaklar.** DergiPark (robots kısıtı) ve FAO AGRIS (bot engeli) zorlanmadı. Türkçe yayınların tam metni bu yüzden
   okunamıyor. Gerekli: izin başvurusu ya da resmî API.
3. **Patent veri tabanı yok.** EPO OPS ve Lens anahtar ister; patent fırsatlarının özgünlüğü doğrulanamıyor.
4. **Bulgu çıkarımı cümle düzeyinde.** Birim ve karşılaştırma içermeyen ama önemli bulgular (ör. R² değerleri, "etkisiz bulundu" türü
   nitel sonuçlar) "zayıf bulgu" ya da "etkisiz" sınıfına iniyor. Ders D08 bilinçli olarak sıkı tutuldu; kalite için sayı feda edildi.
5. **Nitel konularda ölçüt uyumsuz.** Görev 18 (araştırma sistemleri) ve 20 (buluş fırsatları) sayısal bulgu üreten konular değil;
   "tamamlandı" ölçütü (≥3 saha/meta bulgusu) bu görevler için uygun değil. Gerekli: görev türüne göre ölçüt (nitel görevlerde
   kurum ve politika kanıtı).
6. **Filtre sızıntısı.** Görev 20'de teknoloji tarihi makalesi ilgili sayıldı. Ders D09 ile düzeltildi; geniş terimli görevlerde
   dışlama listesi önceden yazılmalı.
7. **Kurum verisi yalnızca OpenAlex.** CGIAR (CGSpace), CORDIS, USDA NAL gibi kurum arşivleri sorgulanmadı.
8. **Türkiye uyarlaması bir yorumdur.** İklim ve toprak verisiyle uygunluk haritası üretilmiyor; bölge önerileri metin düzeyinde.
   Gerekli: iklim verisiyle eşleştirme (model; doğrulanmadan yayınlanmaz).
9. **Hetzner performansı ölçülmedi.** Tüm çalışma bu oturumun kapsayıcısında yapıldı; sunucuda ölçüm editör onayı ister.
10. **Ders kaydı yarı otomatik.** Ders adayları otomatik üretiliyor ama etkinleştirme editör onayıyla oluyor. Bu bilinçli bir
    tercihtir; otomatik öğrenmenin yanlış kural ekleme riski var.
