# V9 C — Eksik tespiti

`app/comparison/gaps.py` her kaynak okuma çalışmasından sonra `gaps-report.json` üretir. Bu dosya kanıt listesidir, hüküm değildir; yayın yoktur.

| Tür | Ne zaman | Güven |
|---|---|---|
| `practice_absent` | Teknoloji, makine, politika, girdi, yem, finans, bilim veya üretim konusundaki bir dünya gelişmesi için aynı konu ve üründe Türkiye karşılığı bulunamadı | En çok **orta** (2+ farklı yayıncı), yoksa **düşük**. Bulunamamak yokluğun kanıtı değildir (`absence_signal_only`). |
| `indicator_behind` | Aynı birim, dönem, yöntem ve üründe karşılaştırılabilir göstergede Türkiye en az %10 geride (yönü `higher`/`lower` olan göstergeler) | Dünya ve Türkiye kaynakları farklı alan adlarındaysa **yüksek**, değilse **orta** |
| `data_missing` | Bir gösterge için dünya gözlemi var, Türkiye gözlemi yok | **orta**; kontrol edilecek Türkiye kaynakları listelenir |

Kurallar:
- Fiyat ve piyasa haberleri `practice_absent` üretmez; yönü `context` olan göstergeler hüküm üretmez.
- Karşılaştırılamaz gözlem (birim, dönem, yöntem veya ürün farkı) hiçbir zaman eksik üretmez.
- Üretici grubu (küçük/orta/büyük) kaynakta açıkça yazmıyorsa `belirlenmedi` olarak kalır, tahmin edilmez.
- Çukurova ürünleri (narenciye, pamuk, mısır, buğday, yer fıstığı, karpuz, domates, biber, patates, muz, avokado, zeytin, üzüm, soya, ayçiçeği) `cukurova_priority` ile öne alınır.
- `merge()` tekil eksik kaydı tutar: Yeni kanıt eklenir, güven yalnızca yükselir, kapatılmış eksik yeniden açılmaz.
- Tek alan adına dayanan eksik `weak_evidence` olarak işaretlenir.
