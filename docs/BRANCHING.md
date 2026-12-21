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

## Yumuşak koruma (ikinci savunma hattı)

Depo herkese açıktır; GitHub ruleset'leri açılabilir. `data` için ruleset 16 Aralık 2026'dan beri etkindir. Main koruma kural kümesi etkin ("Protect main", ruleset 29840283, 17 Aralık 2026 19.06 UTC). Doğrudan push, force push ve dal silme engellenmiştir. Zorunlu CI durum kontrolleri henüz etkin olmadığından B02 tamamlanmamıştır. Kontrolleri geçmemiş bir PR'ın birleştirilmesini şu an yalnız bu uyarı görür (güvenilirlik denetimi B02, 17 Aralık 2026). Eski "ücretsiz planda açılamaz" varsayımı geçersizdir. Asıl engel ruleset'tir. `.github/workflows/main-guard.yml` (`scripts/main_guard.py`) engellemez; olaydan sonra uyarır ve ruleset kapanır ya da atlanırsa iz bırakır. `koruma-uyarisi` etiketli bir issue açar ya da açık olana yorum ekler. Uyarı durumları:
- `main` dalına PR olmadan değişiklik yüklenmesi
- `lint`, `tests`, `intake` veya `gate` kontrolü başarısız, eksik ya da bitmemişken PR birleştirilmesi
  - Aynı adlı kontroller (B11): her ad, ait olduğu iş akışı koşusuna göre ayrı değerlendirilir; aynı koşunun yeniden denemesinde son deneme geçerlidir, ama başka bir koşudaki başarılı kontrol başarısızı örtemez. Bir ad, o adı taşıyan bütün koşular başarılıysa geçer.
- `main` veya `data` dalına force push yapılması
- `main` veya `data` dalının silinmesi

**Koruma denetimi: iptal olmaz; her push ve korunan dal silme ayrı denetlenir.** Her olay ve commit kendi eşzamanlılık grubunda çalışır (`main-guard-<olay>-<sha>`); PR dallarının silinmesi denetimi tetiklemez, yalnız `main` veya `data` silinirse denetlenir. Aynı türden uyarı için issue açılmadan hemen önce etiketle yeniden aranır; iki paralel denetim çift issue açmaz.

Depo herkese açık olduğu için aşağıdaki ruleset'ler içe aktarılarak gerçek engelleme açılır. `data` açık. Main koruma kural kümesi etkin ("Protect main", ruleset 29840283, 17 Aralık 2026 19.06 UTC). Doğrudan push, force push ve dal silme engellenmiştir. Zorunlu CI durum kontrolleri henüz etkin olmadığından B02 tamamlanmamıştır.

**Şablon ile etkin kural arasındaki farklar** (`main-protection.json` ↔ "Protect main", salt okunur API ile 17 Aralık 2026 20.05 UTC'de okundu):

| Konu | `main-protection.json` (şablon) | Etkin "Protect main" |
|---|---|---|
| Birleştirme yöntemleri | Yalnız `squash` | `merge`, `squash`, `rebase` |
| Zorunlu CI kontrolleri (`required_status_checks`) | `lint`, `tests`, `intake`, `gate` (her biri `integration_id` 15368) | **Yok** (B02 açık) |

Ortak olanlar: PR zorunlu (onay sayısı 0), force push ve dal silme engelli, atlatma yetkilisi yok.

## Depo koruma kuralları (GitHub ruleset)

Kurallar `.github/rulesets/` altında JSON olarak tutulur. GitHub'da bir kez içe aktarılır:
**Settings → Rules → Rulesets → New ruleset → Import a ruleset** ile önce `main-protection.json`, sonra `data-protection.json` seçilir ve kaydedilir.

| Dosya | Kural |
|---|---|
| `main-protection.json` | `main`'e doğrudan yükleme yok (PR zorunlu, yalnızca squash); `lint`, `tests`, `intake` ve `gate` kontrolleri geçmeden birleştirme yok (her biri yalnız GitHub Actions'tan, `integration_id` 15368); force push ve silme engelli |
| `data-protection.json` | `data` dalında force push ve silme engelli; `source-intake` iş akışının normal yazması serbest |

Zorunlu kontrol adları (`lint`, `tests`, `intake`, `gate`) bütün iş akışlarında yalnız bir işe aittir; başka iş akışındaki işler farklı `name:` taşır (`pr-vps-test.yml`: `vps-betik-denetimi`, `vps-deneme`; `server-bootstrap.yml`: `bootstrap-betik-denetimi`, `bootstrap-adim`). `tests/test_repo_rules.py` bunu denetler.

Ek ayar: **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalı.

## Yayın kapısı (editör, 16 Aralık 2026)

`main`'e birleştirme ve sunucuya kurulum ancak bir GitHub yayını (release) çıktıktan sonra yapılır. Sıra: yayın yayımlanır, editör bilgilendirilir, editör onaylar, sunucu o yayın etiketine eşitlenir ve ancak ondan sonra kurulur. Yayından önce birleştirme ve kurulum yoktur. İş akışı dosyalarının çalışma mantığı bu notla değişmez; kapı editör onayındadır. **İş akışına bağlı (21 Aralık 2026):** Server bootstrap `deploy` adımı `scripts/server/yayin_kapisi.py` geçmeden çalışmaz. Koşullar: `release` alanı bir kod yayını etiketi (`v…` veya `surum-…`; `archive-*`, `veri-*` veri yayınları kurulamaz); bu etiketle yayımlanmış GitHub yayını var (taslak ve ön sürüm değil); etiketin commit'i `main`'de; editör onayı olarak `confirm` alanına etiket adı aynen yazılmış. Sunucu `main`'in ucuna değil, etiketin commit'ine kurulur. Bir koşul tutmazsa ya da GitHub API'ye ulaşılamazsa sunucuya hiçbir şey gönderilmez (anahtarlar dahil).

## Kayıt atlanmaz (editör, 16 Aralık 2026)

Tarama, sınıflama, motor ataması ve motorların birbirine devrinde görev, kayıt ya da adım atlanmaz. Her biri tek tek işlenir. İşlenemeyen olursa raporun **Atlananlar** bölümünde nedeni ve sayısı yazılır; hiç yoksa `yok, 0`. İşlenen + atlanan = giren. Sayım tutmazsa rapor başarılı sayılmaz.

## Pilot geçmişi

`feature/live-pilot` dalındaki 64 özgün commit'in içeriği `main`'dedir (PR #4 ile; fark yalnızca sabitlenmiş Actions sürümleri). Dal 6 Aralık 2026'da silindi. Commit geçmişi `archive/live-pilot-2026-12-06` etiketinde ("Pilot geçmişi arşivi" sürümü) korunuyor.
