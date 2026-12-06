# Dal kuralları

Tek gerçek kaynak `main`'dir. Kalıcı olarak yalnızca iki dal tutulur:

| Dal | Amaç |
|---|---|
| `main` | Tüm kod, yapılandırma ve iş akışları |
| `data` | Araştırma hafızası arşivi (`archive/research.duckdb`). Yalnızca `source-intake` iş akışı yazar; kod içermesi beklenmez. |

Kurallar:
1. Her iş `main`'den açılan kısa ömürlü bir dalda yapılır (`feature/...`), küçük bir PR ile `main`'e gelir.
2. PR birleşince dal silinir. Depo ayarında **Settings → General → Pull Requests → "Automatically delete head branches"** açık olmalıdır.
3. Uzun ömürlü özellik veya pilot dalı açılmaz. Deneme ve pilot iş akışları `main` üzerinde çalışır:
   - İlgili dosyalar değişirse PR'da kendiliğinden çalışır.
   - Elle çalıştırmak için GitHub → **Actions → iş akışı → Run workflow** kullanılır.
4. Birleştirilmiş bir dal yanlışlıkla kalırsa silinir; içeriği PR geçmişinde durur ve PR sayfasından **Restore branch** ile geri getirilebilir.
5. Eski bir daldan yeni iş başlatılmaz; her zaman güncel `main` temel alınır.
