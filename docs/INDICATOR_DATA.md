# Gösterge verisi

İki kaynak var. Değerler hiçbir zaman dönüştürülmez; her biri kendi birimiyle saklanır. Birim, dönem, yöntem ya da ürün farklıysa karşılaştırma yapılmaz.

## 1. FAOSTAT (otomatik, `app/comparison/faostat.py`)
- Kaynak okuma iş akışında çalışır. Türkiye'yi İspanya, İtalya, Yunanistan, Fransa, ABD ve Mısır ile karşılaştırır; ilk üçü Çukurova'ya iklimce yakın Akdeniz ülkeleridir.
- Ürünler: buğday, mısır, kütlü pamuk, portakal, domates, yer fıstığı, karpuz verimi ve inek başına süt verimi. Dönem: 2022 ve 2023.
- Bütün ülkeler aynı kaynaktan, aynı yöntemle geldiği için karşılaştırılabilir. Ama tek yayıncı (FAO) olduğu için bu eksiklerden öneri üretilmez ("kanıt yetersiz"). Öneri için Türkiye değeri ulusal bir kaynakla (TÜİK, Bakanlık) doğrulanmalıdır. Bu bilinçli bir kısıttır.
- Önce FAOSTAT API'si denenir. Erişilemezse FAOSTAT toplu indirme dosyası (normalize CSV) kullanılır. İkisi de olmazsa `status: unavailable` raporlanır ve her denemenin hatası yazılır; boş veriyle "eksik yok" sonucu çıkmaz.

## Çapraz doğrulama
Bir gösterge eksiği FAOSTAT çiftinden çıktığında, aynı gösterge, ürün ve dönem için başka yayıncıdan (TEPGE, TÜİK) bir Türkiye gözlemi varsa kanıta eklenir (`turkey_corroboration`). Böylece kanıt iki yayıncıya dayanır ve öneri üretilebilir. Birimler farklı olabilir (FAOSTAT kg/ha, TEPGE kg/da); sayısal tutarlılığı editör doğrular, sistem dönüştürmez.

## 2. Elle doğrulanmış gözlemler (`config/indicator_observations.json`)
- Her gözlemde kaynak adresi ve kaynaktaki yeri (`source_record`) bulunur. Şema: `config/schemas/indicator_observations.schema.json`.
- İlk kayıtlar:
  - AB-27 süt verimi, 2023: 7.791 kg/inek (Eurostat).
  - Türkiye buğday verimi, 2022/23: 298 kg/da; 2023/24: 322 kg/da (TEPGE).
  - Türkiye mısır verimi, 2022/23: 932 kg/da (TEPGE).
- `known_data_gaps`: Kaynaklı bilinen veri boşlukları. Örnek: TÜİK 2020'den beri sağılan inek sayısını yayımlamıyor, bu yüzden resmi inek başına süt verimi hesaplanamıyor. Bu kayıt, eksik raporuna "veri boşluğu" olarak girer.

## Ürün başına tek eksik
Aynı gösterge ve ürün için farklı ülke ve dönem karşılaştırmaları tek eksikte toplanır (`comparisons` listesi). Başlık ve pilot hedefi en güncel dönemdeki referans ülkeye göre kurulur. Referans, önce Akdeniz ülkeleri (İspanya, İtalya, Yunanistan) arasından ve Türkiye'ye en yakın olan seçilir; böylece hedef ulaşılabilir kalır.

## Eklenemeyen ulusal veriler (6 Aralık 2026)
- Domates: TEPGE raporundaki ton/ha tablosu dünya verisi, Türkiye değil.
- Portakal: TEPGE verimi ağaç başına kg; FAOSTAT hektar başına, farklı ölçü.
- Pamuk: TEPGE raporlarında doğrudan verim yok (yalnızca üretim ve alan); türetme yapılmadı.
Bu ürünlerde öneri için TÜİK il/ürün tablolarından doğrudan verim gerekir.

## Tutarlılık ve köken denetimi (6 Aralık 2026)
- **Birim ve dönem:** `config/consistency_rules.json` içinde kesin birim çevrimleri (ör. kg/da → kg/ha ×10) ve ürün bazında pazarlama yılı → hasat yılı kuralı (buğday, mısır, pamuk, arpa, çeltik: başlangıç yılı) var. Ulusal değer FAOSTAT birimine çevrilir ve %5 tolerans içindeyse "tutarlı" sayılır. Çevrim tanımlı değilse (ör. ağaç başına kg) "denetlenemedi" denir; tutarlılık varsayılmaz.
- **Köken:** `config/source_provenance.json`. FAOSTAT ülke verilerini ulusal istatistik kurumlarından derler (Türkiye için TÜİK). TEPGE de TÜİK verisini kullanır. Bu yüzden FAOSTAT ve TEPGE Türkiye değeri için bağımsız kaynak değildir; ikincisi yalnızca aktarımın doğru olduğunu gösterir. Gösterge eksiklerinde güven "orta"yı geçmez.
- **Öneri koşulu:** Gösterge eksiğinden öneri için Türkiye değerinin ikinci kaynakla "tutarlı" çıkması gerekir. "Tutarsız" ya da "denetlenemedi" ise kanıt zayıftır.
- **Pilot hedefi:** `config/pilot_targets.json` içinde ürüne ve koşula özel, kaynaklı hedef payı girilir. Girilmemişse %25 kuralı "varsayılan" etiketiyle kullanılır ve kartta eksik bilgi olarak görünür.
