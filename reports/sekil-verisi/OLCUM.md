# Grafikten veri okuma (app/sekil_verisi.py): ölçüm

Tarih: 14 Aralık 2026.

## Kapsam

**Okunanlar:** vektörel olarak çizilmiş üç grafik türü.
- Çubuk grafikleri: tek ve gruplu; sıfırdan başlamayan (kırpılmış) eksenli olanlar dahil.
- İşaretçili nokta grafikleri.
- İşaretçisiz çizgi grafikleri.

Y ekseni tik etiketlerinden doğrusal ölçek kurulur (R² ≥ 0,9995). Değer, ölçekten okunur.

**Okunmayanlar (bilinçli sınır):**
- Resim olarak gömülü (raster) grafikler: "raster: okunamadı" diye raporlanır, tahmin üretilmez.
- Logaritmik ya da kırık eksen.
- Ekseni olmayıp değeri döndürülmüş veri etiketiyle yazılmış çubuklar. Binlik/ondalık ayırıcı belirsiz olduğu için okunmaz.
- Yığılmış çubuk parçaları.

**Güvenlik:**
- En az 3 etiketi bir tik ya da ızgara çizgisine kenetlenmeyen sayı sütunu eksen sayılmaz. Böylece tablodaki yıl sütunu grafik sanılmaz.
- Okunan her değer "şekilden okunmuştur, doğrulanmadı" uyarısı taşır. Bu değerler bilgi hazinesine yazılmaz.

## Sonuçlar

Değerleri bilinen yapay grafikler `yapay_grafik_uret.py` ile üretildi (matplotlib, yalnız ölçüm için; depo bağımlılığı değil). Doğru sayılma ölçütü: gerçek değere göre %1 içinde.

| Küme | Kullanım | Grafik | Değer | %1 içinde | Okunamadı | Yanlış değer |
|---|---|---|---|---|---|---|
| Geliştirme 1 (tek stil) | Hatalar burada düzeltildi | 24 | 161 | 161 | 0 | 0 |
| Geliştirme 2 (5 stil, hata çubuğu, ızgara, kırpılmış eksen) | İlk ölçümde 106/132 (yanlış 0); hatalar düzeltildi | 23 | 132 | 132 | 0 | 0 |
| **Bağımsız sınav (yeni tohum, kod değiştirilmeden)** | Yalnız ölçüm | 45 | 247 | **244** | 3 | **0** |

**9 gerçek DergiPark makalesi** (Docling ölçümündeki PDF'ler):
- Yanlış okunan değer ve tablo karışması yok.
- 17 şekil kaydının 14'ü raster olarak işaretlendi.
- 1 vektörel çizgi grafiği okundu (CUSUMSQ, 11 nokta). Görselle karşılaştırıldı.
- 2 grafik "eksen doğrusal değil" diye bırakıldı: biri üstteki CUSUM grafiği (etiket karakterleri bölünmüş), biri başlıksız bir grafik.
- Pamuk sektörü grafiği (döndürülmüş veri etiketli çubuklar) okunmadı.

## Sınırlar

- Yapay grafikler matplotlib ile üretildi; Excel ve R çıktılarında başarı daha düşük olabilir.
- Gerçek makale örneklemi küçüktür ve çoğu şekil rasterdir. Raster grafikler için görsel model gerekir; 2 GB sunucuda çalıştırılmadı.
- Araştırma motoru (`scripts/global_cozumler20.py` `tam_metin`) açık PDF'lerde `sekiller` özetini kayda yazar. Değerler doğrulanmamıştır.
