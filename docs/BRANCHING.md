# Dal kuralları

Tek gerçek kaynak `main`'dir. Kalıcı olarak yalnızca iki dal tutulur:

| Dal | Amaç |
|---|---|
| `main` | Tüm kod, yapılandırma ve iş akışları |
| `data` | Araştırma hafızası arşivi (`archive/research.duckdb`; A1 sonuçları `archive/consistency.duckdb`). `source-intake` ve `server-sync` yazar; kod içermesi beklenmez. Her iki veritabanı dosyası 90.000.000 baytın altında kalır. |

Kurallar:
1. Her iş `main`'den açılan kısa ömürlü bir dalda yapılır, küçük bir PR ile `main`'e gelir. Yapay zekâ ajanları `ai/<ajan>/<görev>` adlı kendi dallarında çalışır (`AGENTS.md`).
2. PR birleşince dal silinir. Depo ayarında **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalıdır.
3. Uzun ömürlü özellik veya pilot dalı açılmaz. Deneme ve pilot iş akışları `main` üzerinde çalışır:
   - İlgili dosyalar değişirse PR'da kendiliğinden çalışır.
   - Haftalık zamanlanmış çalışır (Pazartesi gecesi, Türkiye saati).
   - Elle çalıştırmak için GitHub → **Actions → iş akışı → Run workflow** kullanılır.
4. Birleştirilmiş bir dal yanlışlıkla kalırsa silinir; içeriği PR geçmişinde durur ve PR sayfasından **Restore branch** ile geri getirilebilir.
5. Eski bir daldan yeni iş başlatılmaz; her zaman güncel `main` temel alınır.

## Yumuşak koruma (ücretsiz plan)

GitHub ücretsiz planında özel depoda ruleset ve dal koruması açılamaz. Bu yüzden `.github/workflows/main-guard.yml` (`scripts/main_guard.py`) engellemez ama uyarır. `koruma-uyarisi` etiketli bir issue açar ya da açık olana yorum ekler. Uyarı durumları:
- `main` dalına PR olmadan değişiklik yüklenmesi
- `lint`, `tests` veya `intake` kontrolü başarısız ya da eksikken PR birleştirilmesi
- `main` veya `data` dalına force push yapılması
- `main` veya `data` dalının silinmesi

**Koruma denetimi: iptal olmaz; her push ve korunan dal silme ayrı denetlenir.** Her olay ve commit kendi eşzamanlılık grubunda çalışır (`main-guard-<olay>-<sha>`); PR dallarının silinmesi denetimi tetiklemez, yalnız `main` veya `data` silinirse denetlenir. Aynı türden uyarı için issue açılmadan hemen önce etiketle yeniden aranır; iki paralel denetim çift issue açmaz.

Depo GitHub Pro'ya geçerse ya da herkese açık yapılırsa aşağıdaki ruleset'ler içe aktarılarak gerçek engelleme açılır.

## Depo koruma kuralları (GitHub ruleset)

Kurallar `.github/rulesets/` altında JSON olarak tutulur. GitHub'da bir kez içe aktarılır:
**Settings → Rules → Rulesets → New ruleset → Import a ruleset** ile önce `main-protection.json`, sonra `data-protection.json` seçilir ve kaydedilir.

| Dosya | Kural |
|---|---|
| `main-protection.json` | `main`'e doğrudan yükleme yok (PR zorunlu, yalnızca squash); `lint`, `tests` ve `intake` kontrolleri geçmeden birleştirme yok; force push ve silme engelli |
| `data-protection.json` | `data` dalında force push ve silme engelli; `source-intake` iş akışının normal yazması serbest |

Ek ayar: **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalı.

## Yayın kapısı (editör, 16 Aralık 2026)

`main`'e birleştirme ve sunucuya kurulum ancak bir GitHub yayını (release) çıktıktan sonra yapılır. Sıra: yayın yayımlanır, editör bilgilendirilir, editör onaylar, sunucu o yayın etiketine eşitlenir ve ancak ondan sonra kurulur. Yayından önce birleştirme ve kurulum yoktur. İş akışı dosyalarının çalışma mantığı bu notla değişmez; kapı editör onayındadır.

## Kayıt atlanmaz (editör, 16 Aralık 2026)

Tarama, sınıflama, motor ataması ve motorların birbirine devrinde görev, kayıt ya da adım atlanmaz. Her biri tek tek işlenir. İşlenemeyen olursa raporun **Atlananlar** bölümünde nedeni ve sayısı yazılır; hiç yoksa `yok, 0`. İşlenen + atlanan = giren. Sayım tutmazsa rapor başarılı sayılmaz.

## Pilot geçmişi

`feature/live-pilot` dalındaki 64 özgün commit'in içeriği `main`'dedir (PR #4 ile; fark yalnızca sabitlenmiş Actions sürümleri). Dal 6 Aralık 2026'da silindi. Commit geçmişi `archive/live-pilot-2026-12-06` etiketinde ("Pilot geçmişi arşivi" sürümü) korunuyor.
