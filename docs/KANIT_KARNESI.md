# Kanıt karnesi

Editörün sorusu (22 Aralık 2026): motor sürekli çalışıyor mu değil, **düzenli olarak yeni, doğru, kaynaklı ve bağımsız biçimde doğrulanabilir tarımsal bilgi üretiyor mu?** Bu belge her ölçüt için nasıl ölçüldüğünü ve bugünkü cevabı yazar.

| Ölçüt | Nasıl ölçülür | Durum (22 Aralık 2026) |
|---|---|---|
| Yeni | Hafızada ilk kez yazılan kendi bulgusu (`hafiza_raporu`, `bulgu`) | 3 bulgu. Türkiye il verisiyle yapılmış yeni ölçümler; "ilkbahar yağışı tahıla yarar" bilgisi dünyada zaten biliniyor |
| Doğru | Başka iklim verisi ve başka yöntem (`bulgu_dogrulama`); sonucu çıkmadan dondurulan tahmin (`ongoru_defteri`) | 3 bulgunun 3'ü sınavdan geçti. İlk dondurulmuş tahmin TÜİK'in 2026 il tablosunu bekliyor |
| Kaynaklı | Kaynak dosyasının özeti ve TÜİK sayıları kayıtla karşılaştırılır | 3 bulgunun 3'ü |
| Bağımsız doğrulanabilir | `python3 scripts/bagimsiz_dogrula.py`: sistemin kodunu kullanmaz, yalnız standart Python ister | Üç bulgunun sayıları bire bir aynı çıktı |
| Düzenli | Haftalık doğrulanmış bulgu sayısı | **Kanıtlanmadı.** 14–20 Aralık haftasında 0, 22 Aralık'ta 3 |

## Bilinen zayıflıklar

- **Etki küçük.** Yağış bilgisi, yalnız önceki yıllarla yapılan verim tahmininin hatasını yüzde 1–3 azaltıyor (şansla açıklanamaz, p en çok 0,005). Buğdayda ülke genelindeki yön son 10 yılın yalnız 5'inde doğru.
- **Bulgu üretimi veriye bağlı.** Keşif motoru 448 ilişkiyi sınıyor ve 2025 verisi gelmeden hiçbiri eşiği geçmiyordu. TÜİK il verisi yılda bir yenilendiği için aynı veriden her hafta yeni bulgu çıkmaz. Düzenli üretim için yeni veri ve yeni soru gerekir.
- **Verim verisi tek kurumun.** Bütün sınavlarda TÜİK'indir.

## Öngörü defteri

`datasets/ongoru/2026-ilkbahar-yagisi.json`, 22 Aralık 2026'da donduruldu. Arpada 42, buğdayda 50, çavdarda 26 il için verimin ilin kendi eğiliminden ne kadar sapacağını yazar. Özeti `tests/test_ongoru_defteri.py` içinde sabittir; dosya değişirse test kırmızı olur.

- **Ölçüt önceden yazıldı:** tahmin edilen il sırası ile gerçekleşen il sırasının ilişkisi. Yağış yerine geçmiş 22 yılın yağışı konarak yapılan hesapların en iyi onda birinde olmalı.
- **Beklenti:** aynı ölçüt geçmiş 11 yılın 2'sinde tuttu, 10'unda ilişki artı yöndeydi. Tek yılın tutmaması bulguyu çürütmez, tutması tek başına kanıtlamaz.
- **Yanlış geçme oranı:** ilişki olmayan 300 yapay dünyada yüzde 9; gerçek verinin verim yılları karıştırılınca yüzde 7. Eşik yüzde 10.
- **Önceden bilinen:** TÜİK'in ülke geneli 2026 tahmini yayımlanmıştı. Hesapta kullanılmadı; ölçüt de ülke genelindeki artıştan etkilenmez.
- **Puanlama:** 2026 il tablosu arşive girince döngü kendisi puanlar (`periyot ongoru_defteri`). Bu tablo TÜİK'in servisinde yok, portaldan elle indirilir.
