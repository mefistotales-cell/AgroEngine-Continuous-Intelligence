# Bekleyen analiz kuyruğu (hibrit çalışma)

Yapay zekâ çalışmadığında sistem durmaz: kaynak okuma, eşleştirme, gösterge ve eksik tespiti modelsiz sürer. Model
isteyen analizler `app/analysis_queue.py` ile `research.duckdb` içindeki `analysis_queue` tablosunda izlenir; tablo
`data` dalında kalıcıdır.

## Kuyruğa giren analizler
| Tür (`kind`) | Konu (`subject`) | Adım | Tamamlandı sayılır |
|---|---|---|---|
| `event_pair` | iki haberin adres özeti | `comparison.events` | Model aynı/farklı olay kararını verdi |
| `science` | eksik kimliği | `comparison.science` | Model arama sorgusu ve model ilgi denetimi yapıldı (ya da denetlenecek yayın çıkmadı) |
| `draft` | eksik kimliği | `comparison.draft` | Taslak denetimden geçti ve bağımsız denetim yapıldı |

## Durumlar
- `pending`: Tamamlanamadı. Hata türü (`error_kind`): `ai` (kota, sağlayıcı), `network`, `quality` (model çıktısı denetimden geçmedi), `time` (süre bütçesi). Her çalışmada önce bunlar denenir, en eskisi önce.
- `done`: Sonuç saklanır. Girdi anahtarı (`input_key`) değişmedikçe model, OpenAlex ve Crossref yeniden çağrılmaz; saklanan sonuç kullanılır. Bu, 4 saatte bir aynı taslakların yeniden yazdırılmasını (kota israfı) da önler.
- `needs_editor`: Model çıktısı üst üste 6 kez denetimden geçmedi. Kota ve kesinti bu sayıya girmez. Aynı girdiyle model yeniden çağrılmaz; editör kanıtı ya da brifi düzeltince (yeni girdi anahtarı) görev sıfırdan başlar.
- `obsolete`: Konu artık yok (eksik kapandı, haber akıştan düştü). Satır silinmez.

## Yeniden deneme beklemesi (11 Aralık 2026, V3 §13)
Kota, sağlayıcı (`ai`) ya da ağ (`network`) hatası alan bekleyen görev, bekleme süresi dolmadan yeniden denenmez.
- **Kural:** ilk hatadan sonraki çalışma yeniden dener. Sonraki her hatada bekleme 2^(deneme−1) saattir: 2, 4, 8, 16 saat, en çok 24 saat (`BACKOFF_MAX_H`).
- **Bekleme sırasında:** görev değişmez (deneme sayısı artmaz). Kuyruğun önüne geçmez, böylece sıradaki görevlerin süresini tüketmez. Taslak "kuyrukta (bekleme)" notuyla editöre görünür.
- **Kapsam dışı:**
  - kalite (`quality`) hataları: `needs_editor` sınırıyla yönetilir;
  - süre bütçesi (`time`): model çağrısı değildir.
- **Girdi değişince:** editör düzeltmesi gibi bir değişiklikte bekleme yoktur.
- **Neden:** 11 Aralık'ta beş taslak 7–23 kez denenmişti. Her çalışmada aynı başarısız sağlayıcı zinciri yeniden harcanıyordu.
- **Gerçek veri sınaması** (data dalı, 11 Aralık 10.00 UTC): yapay zekâ hatasındaki görev (7 deneme) 17,9 saat bekler. Süre bütçesi yüzünden hiç denenemeyen dört görev sıranın önüne geçer.
- **Bilinen sınır:** `attempts` süre bütçesi işaretlerini de sayar. Bu yüzden çok kez "süre" almış bir görev ilk yapay zekâ hatasında doğrudan 24 saat bekler. Şema değişmesin diye ayrı sayaç eklenmedi. Bilim ve olay eşleştirme toplu çağrı yapar; bu kural şimdilik yalnız taslaklarda uygulanır.

Taslak yazılıp yalnızca bağımsız denetim kesinti yüzünden yapılamadıysa yazılan taslak saklanır; sonraki çalışmada yalnızca denetim denenir. Tek sağlayıcı tanımlıysa (denetçi yok) bu kesinti sayılmaz.

## Kesinti sayılmayan durum
Hiç sağlayıcı tanımlı değilse (anahtarsız sunucu döngüsü, PR kontrolü) görev açılmaz, var olan bekleyen görevlere dokunulmaz. Kuyruk anahtarlı `main` çalışmalarında tamamlanır.

## Görünürlük
- Her adım `analysis-queue.json` yazar (çalışma çıktısında); `run_ledger` satırına `analysis_queue` (bekleyen, editör bekleyen, bu çalışmada kuyruğa alınan ve kuyruktan tamamlanan) eklenir.
- `persist-memory` işi `data` dalına `archive/analysis-queue.json` özetini yazar.
- `scripts/health_check.py` bu özeti okur: 48 saatten uzun süredir bekleyen ya da editör bekleyen analiz varsa "Sistem sağlığı uyarısı" issue'su açılır; kuyruk boşalınca kendiliğinden kapanır.
