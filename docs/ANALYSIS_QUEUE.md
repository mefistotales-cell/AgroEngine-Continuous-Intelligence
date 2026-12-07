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

Taslak yazılıp yalnızca bağımsız denetim kesinti yüzünden yapılamadıysa yazılan taslak saklanır; sonraki çalışmada yalnızca denetim denenir. Tek sağlayıcı tanımlıysa (denetçi yok) bu kesinti sayılmaz.

## Kesinti sayılmayan durum
Hiç sağlayıcı tanımlı değilse (anahtarsız sunucu döngüsü, PR kontrolü) görev açılmaz, var olan bekleyen görevlere dokunulmaz. Kuyruk anahtarlı `main` çalışmalarında tamamlanır.

## Görünürlük
- Her adım `analysis-queue.json` yazar (çalışma çıktısında); `run_ledger` satırına `analysis_queue` (bekleyen, editör bekleyen, bu çalışmada kuyruğa alınan ve kuyruktan tamamlanan) eklenir.
- `persist-memory` işi `data` dalına `archive/analysis-queue.json` özetini yazar.
- `scripts/health_check.py` bu özeti okur: 48 saatten uzun süredir bekleyen ya da editör bekleyen analiz varsa "Sistem sağlığı uyarısı" issue'su açılır; kuyruk boşalınca kendiliğinden kapanır.
