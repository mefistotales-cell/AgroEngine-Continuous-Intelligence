# Dal kuralları

Tek gerçek kaynak `main`'dir. Kalıcı olarak yalnızca iki dal tutulur:

| Dal | Amaç |
|---|---|
| `main` | Tüm kod, yapılandırma ve iş akışları |
| `data` | Araştırma hafızası arşivi (`archive/research.duckdb`). Yalnızca `source-intake` iş akışı yazar; kod içermesi beklenmez. |

Kurallar:
1. Her iş `main`'den açılan kısa ömürlü bir dalda yapılır, küçük bir PR ile `main`'e gelir. Yapay zekâ ajanları `ai/<ajan>/<görev>` adlı kendi dallarında çalışır (`AGENTS.md`).
2. PR birleşince dal silinir. Depo ayarında **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalıdır.
3. Uzun ömürlü özellik veya pilot dalı açılmaz. Deneme ve pilot iş akışları `main` üzerinde çalışır:
   - İlgili dosyalar değişirse PR'da kendiliğinden çalışır.
   - Haftalık zamanlanmış çalışır (Pazartesi gecesi, Türkiye saati).
   - Elle çalıştırmak için GitHub → **Actions → iş akışı → Run workflow** kullanılır.
4. Birleştirilmiş bir dal yanlışlıkla kalırsa silinir; içeriği PR geçmişinde durur ve PR sayfasından **Restore branch** ile geri getirilebilir.
5. Eski bir daldan yeni iş başlatılmaz; her zaman güncel `main` temel alınır.

## Depo koruma kuralları (GitHub ruleset)

Kurallar `.github/rulesets/` altında JSON olarak tutulur. GitHub'da bir kez içe aktarılır:
**Settings → Rules → Rulesets → New ruleset → Import a ruleset** ile önce `main-protection.json`, sonra `data-protection.json` seçilir ve kaydedilir.

| Dosya | Kural |
|---|---|
| `main-protection.json` | `main`'e doğrudan yükleme yok (PR zorunlu, yalnızca squash); `lint`, `tests` ve `intake` kontrolleri geçmeden birleştirme yok; force push ve silme engelli |
| `data-protection.json` | `data` dalında force push ve silme engelli; `source-intake` iş akışının normal yazması serbest |

Ek ayar: **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalı.

## Pilot geçmişi

`feature/live-pilot` dalındaki 64 özgün commit'in içeriği `main`'dedir (PR #4 ile; fark yalnızca sabitlenmiş Actions sürümleri). Dal silinmeden önce geçmişi korumak için GitHub'da **Releases → Draft a new release → Choose a tag** ile `archive/live-pilot-2026-12-06` etiketi `feature/live-pilot` dalının son commit'ine oluşturulur. Etiket kaldıkça commit'lerin tamamı erişilebilir.
