# Gösterge verisi

İki kaynak var. Değerler hiçbir zaman dönüştürülmez; her biri kendi birimiyle saklanır. Birim, dönem, yöntem ya da ürün farklıysa karşılaştırma yapılmaz.

## 1. FAOSTAT (otomatik, `app/comparison/faostat.py`)
- Kaynak okuma iş akışında çalışır. Türkiye'yi İspanya, İtalya, Yunanistan, Fransa, ABD ve Mısır ile karşılaştırır; ilk üçü Çukurova'ya iklimce yakın Akdeniz ülkeleridir.
- Ürünler: buğday, mısır, kütlü pamuk, portakal, domates, yer fıstığı, karpuz verimi ve inek başına süt verimi. Dönem: 2022 ve 2023.
- Bütün ülkeler aynı kaynaktan, aynı yöntemle geldiği için karşılaştırılabilir. Ama tek yayıncı (FAO) olduğu için bu eksiklerden öneri üretilmez ("kanıt yetersiz"). Öneri için Türkiye değeri ulusal bir kaynakla (TÜİK, Bakanlık) doğrulanmalıdır. Bu bilinçli bir kısıttır.
- Erişilemezse `status: unavailable` raporlanır; boş veriyle "eksik yok" sonucu çıkmaz.

## 2. Elle doğrulanmış gözlemler (`config/indicator_observations.json`)
- Her gözlemde kaynak adresi ve kaynaktaki yeri (`source_record`) bulunur. Şema: `config/schemas/indicator_observations.schema.json`.
- İlk kayıtlar:
  - AB-27 süt verimi, 2023: 7.791 kg/inek (Eurostat).
  - Türkiye buğday verimi, 2023/24: 322 kg/da (TEPGE).
- `known_data_gaps`: Kaynaklı bilinen veri boşlukları. Örnek: TÜİK 2020'den beri sağılan inek sayısını yayımlamıyor, bu yüzden resmi inek başına süt verimi hesaplanamıyor. Bu kayıt, eksik raporuna "veri boşluğu" olarak girer.
