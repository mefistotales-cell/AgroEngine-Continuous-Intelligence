# AgroEngine — Continuous Intelligence

## İlke

**Bilgiden gerçeğe, gerçekten çözüme.**

AgroEngine; dünya genelindeki bilgileri sürekli araştıran, doğrulayan, sınıflandıran, ilişkilendiren ve kalıcı hafızasında yöneten bağımsız bir tarımsal araştırma ve karar destek sistemidir.

Temel amacı bilgi biriktirmek değil, güvenilir bilgiden toplumsal, bilimsel ve ekonomik fayda üretmektir.

Bilgi kirliliğini azaltmayı, sorunların kök nedenlerine ulaşmayı, farklı bilimsel disiplinleri bir araya getirmeyi ve kanıta dayalı, ekonomik açıdan uygulanabilir çözümler geliştirmeyi hedefler.

Her araştırma sonraki araştırmaları besler. Her çözüm sorgulanır. Her hata yeni bir öğrenme fırsatı olarak değerlendirilir.

Sistem; bilimsel makaleler, ekonomik analizler, araştırma raporları, çözüm önerileri, yatırım projeleri ve karar destek modelleri üretir.

Hiçbir yapay zekâ modeli mutlak doğruluk kaynağı değildir. Bilimsel kanıt, eleştirel düşünce, şeffaflık, insan denetimi ve gerçek uygulama sonuçları sistemin temelidir.

AgroEngine'in nihai başarısı, sahip olduğu bilginin büyüklüğüyle değil, çözüme katkı sağladığı gerçek sorunlarla ölçülür.

Mimari ve yetenekler: [docs/MIMARI.md](docs/MIMARI.md)

Çukurova Defteri için bağımsız tarım ve hayvancılık araştırma ve karar destek sistemi. Dünyadaki tarım kaynaklarını sürekli tarar, bulguları Türkiye ile karşılaştırır, maliyet ve bilimsel kanıtı ortak bir bilgi hazinesinde biriktirir ve editör onayına taslak hazırlar. **Haber değil, karar destek.** Otomatik yayın kapalıdır (`publish_enabled` hiçbir yerde `true` olmaz).

Uzun vadeli yön: [`VISION_AND_TARGETS.md`](VISION_AND_TARGETS.md) · teknik plan: [`MASTER_INFRASTRUCTURE_ROADMAP.md`](MASTER_INFRASTRUCTURE_ROADMAP.md) · yol haritası: [`ROADMAP.md`](ROADMAP.md) · modüller: [`MODULES.md`](MODULES.md) · ajan kuralları: [`AGENTS.md`](AGENTS.md)

## Nasıl çalışır

| Katman | Nerede | Ne yapar |
|---|---|---|
| Araştırma döngüsü | Sunucu, 4 saatte bir (`scripts/server/cycle.sh`, systemd) | Kaynak okuma, hafıza, karşılaştırma, eksikler, bilim, öneri, bilgi birikimi; SearXNG ile Türkiye karşılığı arama; GitHub zamanlayıcı bekçisi. Yazma yetkisi yoktur. |
| Hazine ve eşitleme | GitHub Actions (`server-sync.yml`, 2 saatte bir) | Sunucu paketini okur; tek bilgi hazinesine (`data` dalı, `archive/research.duckdb`) yazar; karşılaştırma tablosu, çapraz doğrulama, fizibilite, örneklem denetimi ve hedef ölçümü. |
| Taslak ve inceleme | GitHub Actions (`source-intake.yml`) | Yapay zekâ gerektiren analizler kuyrukta (`analysis_queue`); ücretsiz modeller (Groq, Mistral, OpenRouter) uzmanlığa göre; model yoksa sistem durmaz, iş kuyrukta bekler. Taslaklar `taslak-inceleme` issue'su olarak editöre gelir. |
| Belge ve maliyet | GitHub Actions (`pdf-tables.yml`, 3 günde bir) | Docling ile PDF tabloları; TEPGE, il müdürlükleri, DergiPark, USK, USDA ERS maliyet keşfi (aday). |
| Sağlık ve yedek | `health-check.yml`, `backup.yml` | Kesinti uyarısı; haftalık şifreli yedek ve geri yükleme denemesi. |

**Kanıt sözleşmesi** (`docs/EVIDENCE_CONTRACT.md`): her kayıt kaynaklıdır ve durumu ayrı tutulur. Durumlar **zayıftan güçlüye**:

1. **varsayım**: editörün kaynaklı ama ölçülmemiş kabulü (ör. senaryo oranı).
2. **aday**: kaynaktan otomatik çıkarılmış, henüz doğrulanmamış değer.
3. **künye**: yayımlanmış bilimsel çalışmanın kaydı; çalışmanın varlığı belli, bulgusu bu sistemce doğrulanmamış.
4. **doğrulandı**: iki farklı yayıncıda uyuşma (`app/cross_verify.py`) ya da PDF tablosuyla eşleşme.
5. **editör onaylı**: editörün açık kararı.

Hedeflere yalnızca 4 ve 5 sayılır (`docs/TARGET_TRACKING.md`).

## Durum (Aralık 2026)

- V10 çalışan sistem aşaması; **14 Aralık 2026 pilot kabulü** (`docs/PILOT.md`, `docs/PILOT_IMPACT.md`).
- Günlük hedef ölçümü: `data` dalında `archive/TARGET_PROGRESS.md`.
- Haftalık editör örneklem denetimi: `ornekleme-denetimi` etiketli issue.

## Geliştirme

- Her görev ayrı dalda (`ai/<ajan>/<görev>`), yalnızca PR ile; `lint`, `tests`, `intake` yeşil olmadan birleştirme yok (`AGENTS.md`, `docs/BRANCHING.md`).
- Testler: `pip install -r requirements.txt` ardından `python -m pytest -q`; tüm testler yerelde de çalışır, CI aynı testleri koşar.
- Gizli anahtarlar depoya konmaz; GitHub Secrets kullanılır. Ücretli servis editör onayı olmadan açılmaz (`docs/ZERO_SPEND.md`).

## Site

Canlı yayın deposu `mefistotales-cell/tarimdapusula-brecete` bağımsızdır; bu depo ona ve Cloudflare'a yazmaz. Yayın yalnızca editör eliyle yapılır (`docs/PUBLISH_BRIDGE.md`).

## Lisans

Tüm hakları saklıdır (`LICENSE`): depo incelenmek üzere açıktır, izinsiz kullanılamaz. Hazinedeki üçüncü taraf veriler kendi kaynaklarının koşullarına tabidir; kaynak gösterme biçimi `LICENSE` içindeki "Kaynak gösterme" bölümündedir (FAOSTAT: CC BY 4.0).

Eski sürüm belgeleri (V7): [`docs/archive/`](docs/archive/).
