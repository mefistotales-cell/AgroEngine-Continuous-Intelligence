# Sunucu ilkesi: toplama sunucuda, yayın GitHub'da

Editör kararı, 13 Aralık 2026: "GitHub üzerinden almasın, sunucudan alsın; yayın GitHub'dan olsun. Tüm motorları
sunucudan çalıştır."

## İş bölümü

| Ortam | Ne yapar | Ne yapmaz |
|---|---|---|
| Sunucu (`scripts/server/cycle.sh`, sürekli: bitince 15 dk sonra yeniden, en geç 4 saatte bir) | Kaynak okuma, açık veri toplama, MGM/AB piyasası, teknoloji taraması, kaynak keşfi, derin araştırma, hafıza, karşılaştırma, bilim, bilgi birikimi | Siteye ya da GitHub'a yazmaz; yalnız paket üretir |
| GitHub | Sunucu paketini hazineye (`data` dalı) işler (`server-sync.yml`), inceleme kuyruğu, taslak, sağlık kontrolü, yedek, testler | Sunucu ilkesi açıkken kaynak sorgulamaz |

Sitede otomatik yayın yine kapalıdır (`publish_enabled: false`). Her içerik editör onayından geçer.

**Yayın kapısı (16 Aralık 2026).** `main`'e birleştirme ve sunucu kurulumu ancak GitHub'da yayın çıktıktan, editör haberdar edilip onayladıktan sonra o etiketle yapılır. Yayından önce birleştirme ve kurulum yoktur. **İş akışına bağlı (21 Aralık 2026):** Server bootstrap `deploy` adımı `scripts/server/yayin_kapisi.py` geçmeden çalışmaz. Koşullar: `release` alanı bir kod yayını etiketi (`v…` veya `surum-…`; `archive-*`, `veri-*` veri yayınları kurulamaz); bu etiketle yayımlanmış GitHub yayını var (taslak ve ön sürüm değil); etiketin commit'i `main`'de; editör onayı olarak `confirm` alanına etiket adı aynen yazılmış. Sunucu `main`'in ucuna değil, etiketin commit'ine kurulur. Bir koşul tutmazsa ya da GitHub API'ye ulaşılamazsa sunucuya hiçbir şey gönderilmez (anahtarlar dahil).

**Kayıt atlanmaz.** Tarama, sınıflama, motor ataması ve motor devrinde her kayıt tek tek işlenir. Atlanan varsa raporda **Atlananlar** (neden ve sayı); yoksa `yok, 0`. İşlenen + atlanan = giren.

## Kodda nasıl uygulanır

- `app/toplama_paketi.py` `TOPLAMA_ILKESI = "sunucu"`. Sunucunun son 3 günde denediği her kaynak `sunucu`ya
  yönlenir. Başarısız olan kaynak da sunucuda kalır ve onarımı orada yapılır. Eski düzen `ilke="karma"` ile durur.
- `app/server_sync.py` yönlendirmeye `ilke` alanını yazar (`server-status.json` → `kaynak_yonlendirme.ilke`).
  Sunucunun okuduğu her haber adayını GitHub'ın işleme zincirine taşır.
- `app/source_intake.py` GitHub'da çalışırken `ilke: sunucu` görürse hiçbir kaynağı sorgulamaz. Kayıtta olup
  yönlendirmede görünmeyen kaynak da buna dahildir. Yalnız sunucunun adaylarını işler.
- **Acil yedek kaldırıldı (editör kararı, 21 Aralık 2026).** Proje tek sunucudan çalışır; GitHub yalnız geliştirme ve
  yayın yeridir. `server-status.json` 24 saatten eski, bozuk ya da okunamıyorsa da GitHub kaynak okumaz: o turda
  sunucudan aday gelmez, `::warning::` düşer ve kaynaklar raporda "sunucu_sonucu_bilinmiyor" sayılır. Gerekçe: 21 Aralık
  2026'da Server sync kesintisi yedeği tetikledi, GitHub 906 kaynağı okurken kaynak okuma işi 20 dakikalık sınırı aştı
  ve `data` yazımı durdu. Bedeli: sunucu ya da Server sync durduğunda o süre haber işlenmez; kesinti hızla
  giderilmelidir. Eski `AGROENGINE_YONLENDIRME=0` anahtarı artık GitHub'a okuma yaptırmaz.
- `scripts/server/cycle.sh` `periyot <ad> <saat> <komut>`: adım en çok belirtilen aralıkta bir çalışır. Damga yalnız
  başarıda yazılır.

## Motorlar: nerede çalışıyor

| İş akışı (GitHub) | Sunucu karşılığı | Durum |
|---|---|---|
| `source-intake.yml` (kaynak okuma) | `step source_intake` | Sunucuda; GitHub artık yalnız işler ve yayınlar |
| `open-data.yml` (USDA PSD, FAOSTAT, Eurostat) | `step acik_veri` (`app.open_data kuresel`) | **Yeni.** Sunucuda; günlük / haftalık / aylık |
| `acik-veri-yedek.yml` (USDA PSD dosyasının günlük kopyası) | `step acik_veri` kaynağın kendisini okuyamazsa kopyayı okur | GitHub'da: `apps.fas.usda.gov` sunucuya cevap vermiyor (23 Aralık 2026) |
| `agtech-research.yml` | `periyot agtech 24` | **Yeni.** Sunucuda, günde bir; çıktı `$OUT/agtech` |
| `source-discovery.yml` | `periyot kaynak_arama 168` | **Yeni.** Sunucuda, haftada bir; çıktı `$OUT/kaynak-arama` |
| — (V7 §26) | `step derin_arastirma` | **Yeni.** Sunucuda, günde bir |
| MGM, AB piyasası, TÜİK SDMX, hedef tazeleme, küresel keşif | `step uyari/piyasa/tuik_sdmx/...` | Zaten sunucuda |
| `server-sync.yml`, `health-check.yml`, `backup.yml`, `test.yml`, `main-guard.yml`, `*-smoke.yml`, `pilot-report.yml` | — | GitHub'da kalır: yayın, denetim, yedek |
| `iklim-arsiv-topla.yml`, `chirps-il.yml`, `agera5-*.yml`, `era5-land-*.yml`, `nasa-power-*.yml`, `faostat-toplu.yml`, `tuik-sdmx-*.yml` (toplu arşivler) | — | GitHub'da kalır. Büyük netCDF ve toplu indirmeler 4 GB RAM sunucuda ölçülmeden taşınmaz; ERA5/AgERA5 için CDS anahtarının sunucuda olması gerekir |
| NASA POWER ve FAOSTAT tazelemesi (23 Aralık 2026) | `veri_tazele` (haftada bir), `faostat` | Sunucu kendisi okur; kaynak cevap vermezse Release kopyası, o da olmazsa eldeki son iyi kopya kullanılır. Geciken veriyi motor bekçisi bildirir (`config/veri_takvimi.json`). |
| `pdf-tables.yml` (PyTorch'lu tablo çıkarma) | — | GitHub'da kalır. CPU torch kurulumu sunucu belleğini zorlar; ölçüm gerekli |
| `medas-monthly.yml`, `agrovoc.yml` | — | Ayda bir, küçük. Dondurma sonrası sunucuya alınabilir |

## Dondurma sonrası (14 Aralık 2026 13.50 TSİ'den sonra, editör onayıyla)

İş akışı dosyaları dondurma bitene kadar değişmez (AGENTS.md madde 10). Bu yüzden `open-data.yml`,
`agtech-research.yml` ve `source-discovery.yml` o zamana kadar GitHub'da da çalışır. İki ortamda çalışmaları
mükerrer kayıt üretmez: kayıtlar kimlikle ve ETag ile tekilleşir. Dondurma bitince:

1. Bu üç iş akışının toplama adımları kaldırılır ya da zamanlaması kapatılır; yalnız elle başlatma (`workflow_dispatch`)
   yedek olarak kalır.
2. Sunucudaki agtech ve kaynak keşfi çıktıları sunucu paketine eklenir (küçük özet, 400 KB sınırı). Böylece editör
   inceleme dosyalarını GitHub'dan görür.
3. İklim ve toplu arşiv işleri için sunucuda bellek ve süre ölçümü yapılır (`cycle.sh` adım başına süre/bellek kaydı,
   dondurma sonrası ilk işlerden 3. madde). Uygun olanlar taşınır.

## Sunucuya dağıtım

`cycle.sh` dondurma dışındadır. Değişiklik CI yeşil olunca ve editör onayıyla birleşir. Sunucuya dağıtım, sürmekte
olan döngü bittikten sonra yapılır.
