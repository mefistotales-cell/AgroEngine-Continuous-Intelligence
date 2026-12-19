# AgroEngine – Güvenilirlik ve Hatasız Çalışma Denetimi

- **Tarih:** 17 Aralık 2026, yaklaşık 18.40–19.10 UTC
- **Kapsam:** `mefistotales-cell/AgroEngine-Continuous-Intelligence`; `main` = `0a27921`, `data` = `e32b802` ve sonrası (ölçüm sırasında `data`'ya yeni commit geldi)
- **Yöntem:** Salt okunur inceleme. Kullanılanlar: GitHub REST API (dallar, kurallar, PR'lar, koşular, günlükler, issue'lar), depo kodu, `data` dalındaki arşivin scratchpad'e indirilmiş salt okunur kopyası ve `git archive` ile çıkarılmış ayrı bir kod kopyasında test koşusu.
- **Yapılmayanlar:** Depoda dosya değişikliği, commit, push, PR veya issue işlemi, iş akışı başlatma, sunucuya erişim, üretim verisine yazma. Sunucuya SSH erişimim yok. Sunucu bilgisi yalnızca sunucunun `data` dalına yazdığı `archive/server-status.json` dosyasından okundu (dışa aktarım zamanı 14.22 UTC).
- **Sınıflar:** KRİTİK / YÜKSEK / ORTA / DÜŞÜK. Kanıtlanmamış konular **ŞÜPHE** veya **DOĞRULANAMADI** diye işaretlendi. Test edilmemiş hiçbir konuya PASS verilmedi.

---

## 1. Yönetici özeti

**Genel durum:** Sistemde çok sayıda iyi tasarlanmış koruma var: eylemler SHA ile sabitlenmiş, yedek şifreli ve geri yükleme testi yapılıyor, arşiv değişimi atomik, AI taslakları programatik olarak denetleniyor, yayın kodu yok. Buna karşın **değişiklik güvenliği ve üretime dağıtım hattında engelleyici kontrol yok**. Mevcut korumaların çoğu olaydan sonra uyaran "yumuşak" korumalar ya da her ajanın kendi kodunda uyduğu kurallar.

**En önemli 6 bulgu:**

1. **KRİTİK – Kimlik v3 çalışması kalıcı bir yerde değil (B01).** `kayit_kimligi_v3.py`, D1–D3/K1/Y1 testleri, r5–r7 raporları ve bellek ölçümü hiçbir uzak dalda yok. Bu konteynerde `/var/tmp` boş, önceki scratchpad de yok. Devir notundaki bütün v3 kanıtları **bu oturumdan doğrulanamıyor** ve önceki konteyner geri alınırsa kaybolur.
2. **KRİTİK – Üretim sunucusuna birleşmemiş daldan dağıtım yapılabiliyor ve yapıldı (B04).** 15 Aralık 15.50 UTC'de `ai/grok/sunucu-ayar-20g` dalındaki `2ec895a`, `deploy` adımıyla root olarak üretime kuruldu. PR #488 bundan 19 dakika sonra birleştirildi. `server-bootstrap.yml` dal kısıtı koymuyor.
3. **KRİTİK – `main` korumasız (B02).** `main` için ne dal koruması ne kural kümesi var (API 404, kurallar `[]`). `data` için 16 Aralık'ta etkin bir kural kümesi açılmış. Yani ücretsiz planda kural kümesi açılabiliyor; `main_guard.py`'deki "açılamıyor" varsayımı artık geçerli değil. İssue #245'te 40 birleştirme "zorunlu kontrol eksik/bitmemiş" diye kayıtlı.
4. **YÜKSEK – Arşiv sınırda ve depo 11,3 GB (B03).** `research.duckdb` 79.966.208 bayt: sıkıştırma eşiğinin (80.000.000) 34 KB altında, iş akışı sınırının (90.000.000) yaklaşık 10 MB altında. Bu sınır 16 Aralık 19.34'ten 17 Aralık 04.43 UTC'ye kadar hazineye yazmayı durdurdu. Depo boyutu 11.805.143 KB; her `data` commit'i yaklaşık 74–76 MiB'lık yeni bir ikili blob ekliyor.
5. **YÜKSEK – SSH sunucu kimliği doğrulanmıyor ve bağlantı root ile (B05).** `SERVER_HOST_FINGERPRINT` boş; her koşuda `ssh-keyscan` ile ilk kullanımda güven (TOFU) uygulanıyor. Günlükte "girilmedi" uyarısı var.
6. **YÜKSEK – Kaynak okuma yaklaşık 53 saat hiç çalışmadı (B09).** Source intake 14 Aralık 13.04 UTC ile 16 Aralık 18.28 UTC arasında hiç koşmadı; ardından birleştirme adımı 9 saat "Archive exceeds" hatasıyla durdu. Nedeni doğrulanamadı (büyük olasılıkla iş akışı elle kapatılmıştı).

**Ölçülen olumlu durumlar:**
- CI: son `main` koşusunda 2138 geçti, 6 atlandı, 0 başarısız; kapsam %83,78 (eşik %72).
- Bu denetimin bağımsız koşuları (Python 3.13, venv) farklı commit ve ortamlardadır; birleştirilmemelidir (ayrıntı §4.1):
  - `0a27921` (`main`), `git archive` kopyası, `.git` yok: 2136 geçti, 2 başarısız, 6 atlandı.
  - `6fc7d67` (#521), gerçek çalışma ağacı, `.git` var: 2145 geçti, 1 başarısız, 6 atlandı.
  - `6fc7d67`, CI Core tests run 50136242157 (Python 3.11.18): 2146 geçti, 0 başarısız, 6 atlandı.
  - Yerel başarısızlıkların ikisi de ortam bağımlılığıdır (B28-a, B28-b); ürün regresyonu değildir, ama gizlenmemiştir.
- Testler depo kopyasına yazmadı.
- Son yedek ve geri yükleme testi başarılı (14 Aralık).

**Önerilen ilk adım:** B01 (v3 kanıtlarının kurtarılması) zamana duyarlıdır. Ardından B02 ve B04: `main` kural kümesi ve dağıtımın yalnız `main`'den yapılması.

---

## 2. Mevcut sistem mimarisi (gözlenen)

```
           ┌──────────────── GitHub (herkese açık depo) ────────────────┐
 PR ──► main ──(36 iş akışı; 20 etkin, 18 elle kapalı)                     │
           │   Core tests (lint, tests) · Source intake (gate, intake,    │
           │   persist-memory) · Main guard (uyarı) · Health check (saatlik)│
           │   Server sync (2 saatte bir) · Backup (haftalık) · Bootstrap │
           │                                                              │
           └─► data dalı (kural: silme yok, force push yok)               │
                 archive/research.duckdb 76 MiB · tuik.duckdb 68 MiB ·    │
                 consistency.duckdb 35 MiB · server-status.json 2 MiB     │
                 Yazanlar: source-intake/persist-memory + server-sync     │
                 (ortak eşzamanlılık grubu agroengine-durable-data)       │
           Releases: archive-* şifreli yedekler (son 8)                   │
           └───────────────────────────────────────────────────────────────┘
                 ▲ SSH (root, TOFU)          │ raw.githubusercontent (90 MB üst sınır)
                 │ server-sync okur          ▼
 ┌──────────── VPS (Ubuntu 24.04; 24.030 MB RAM, 218,9 GB boş disk) ─────┐
 │ agroengine-cycle.timer → cycle.sh (oneshot, 4 sa zaman aşımı,         │
 │   MemoryMax=20G, ProtectSystem=strict; ~40 adım; hata zinciri durdurmaz)│
 │ agroengine-watch.timer → github_watch (Actions RW anahtarıyla gecikmiş │
 │   iş akışını başlatır)                                                │
 │ agroengine-stres.service (elle) · SearXNG (Docker) · /opt/agroengine-test│
 │ Durum: /var/lib/agroengine (research.duckdb, SQLite kuyrukları, damgalar)│
 │ Kod: 23c939f (#501) — main'in 11 commit gerisinde                     │
 └────────────────────────────────────────────────────────────────────────┘
 AI sağlayıcıları: Groq, OpenRouter, Mistral, Gemini, DeepSeek, Claude, SambaNova, Ollama
 Yayın: kod yok; publish_enabled her yerde false (73 dosyada bayrak)
```

**Veri akışı (main → data):** `main`'deki kod, kaynak okuma sonuçlarını `data` dalındaki DuckDB dosyalarına yazar. Sunucu her döngü başında arşivi `data` dalından indirir. Döngü sonunda sonuçlarını bir pakete yazar. `server-sync` bu paketi SSH ile okuyup `data`'ya birleştirir. Sunucu, paket onayını (`outbox_ack`) bir sonraki döngüde `data` arşivinden okur.

---

## 3. GitHub ve PR güvenliği raporu

### 3.1 Dal envanteri (49 dal; ham liste `ham/dal_envanteri.txt`)

| Sınıf | Dallar | Not |
|---|---|---|
| Korunan | `data` | Kural kümesi 29742404: deletion + non_fast_forward; atlatma yetkilisi yok |
| Korumasız ana dal | `main` | Koruma ve kural yok |
| Açık PR dalları | `claude/vps-test-import` (#505), `claude/ortak-sinif` (#506), `claude/kro-eksik-dedektoru` (#507), `claude/sync-boyut-sikistirma` (#508), `claude/tekrar-anahtar-kimlik` (#512) | Hepsi `main`'in 7 commit gerisinde |
| PR'sız ama yeni çalışma dalları | `claude/bellek-akis`, `claude/tekrar-anahtar-raporu`, `claude/tekrar-anahtar-testleri`, `claude/ayaz-sunucu` (birleştirilmeyecek) | v3 dosyası içermiyor |
| Test dalları | `test/hafiza-yazim` (349 commit önde; `data`'dan türemiş), `test/pr-vps-test` (yetim geçmiş, raporlar), `test/server-stress-24h` | Silinmemeli; test kanıtı |
| Eski / terk edilmiş aday (silme önerisi DEĞİL, yalnız aday) | 33 dal: `ai/*`, `ai/chatgpt/*`, `ai/codex/*`, `ai/grok/*`, `ai/research/*`, `claude/determined-tesla-ieijqz` | PR'ı kapalı ya da birleşmiş, 48–440 commit geride. `delete_branch_on_merge=true` olduğu hâlde bazı birleşmiş dallar duruyor |
| Belirsiz | `ai/claude/arsiv-eski-dallar` (202 önde), `ai/claude/birlesim-testi` (43 önde), `ai/claude/era5-land-saatlik` (karşılaştırma 422) | Elle inceleme gerekli |

### 3.2 Açık PR'lar

| PR | Taban → hedef | Taslak | Kontroller (head) | Birleşebilirlik | Bağımlılık |
|---|---|---|---|---|---|
| #505 | `claude/vps-test-import` → `main` (`46385b6`) | Hayır | lint, tests, intake, gate: başarılı | unknown (hesaplanıyor) | Zincirin tabanı |
| #506 | `claude/ortak-sinif` → `claude/vps-test-import` | Evet | lint, tests: başarılı; **intake/gate yok** | clean | #505'e bağlı |
| #507 | `claude/kro-eksik-dedektoru` → `claude/ortak-sinif` | Evet | lint, tests: başarılı; intake/gate yok | clean | #506'ya bağlı |
| #508 | `claude/sync-boyut-sikistirma` → `main` | Evet | Hepsi başarılı | unknown | **#509 ile çakışıyor** (`source-intake.yml`, `server_sync.py`); #509 bu PR'dan ayrılarak birleşti |
| #512 | `claude/tekrar-anahtar-kimlik` → `claude/ortak-sinif` | Evet | lint başarılı; tests: **1 iptal (07.46) + 1 başarılı**; intake/gate yok | **unstable** | #506'ya bağlı. Head `9ca6cbc` yalnız **kimlik v2** içeriyor; v3 yok |

**Aynı dosyaya dokunanlar:** `pr-vps-test.yml`, `vps_pr_test.py` ve `pr_vps_test.sh` (#505, #506, #507); `ortak_sinif.py` (#506, #512); `source-intake.yml` ve `server_sync.py` (#508 ile `main`'deki #509).

**Önerilen birleştirme sırası (yalnızca öneri; hiçbir PR birleştirilmedi):**
1. #505: önce `main`'e güncellenir, ardından 4 kontrol yeniden yeşil olmalı.
2. #506: taban `main`'e çevrilir (#505 birleşince). intake ve gate ancak o zaman koşar.
3. #507 ve #512: tabanları `main`'e çevrilir. #512 için v3 kararı (B01) netleşmeden birleştirilmemeli.
4. #508: #509 ile örtüşen bölümler ayıklanır. Kalan kuru çalışma ve ölçüm parçası ayrı PR olur; ya da PR kapatılır. Karar editörün.

> Not: Devir notundaki "PR #505–#508'e dokunulmaz" kuralına uyuldu. Bu bölüm yalnızca okuma ve öneridir.

### 3.3 Birleşmiş ama kontrol güvenliği açısından riskli değişiklikler

- İssue #245'te 40 kayıt var. Bunların 3'ünde kontroller birleştirme anında hâlâ `in_progress` idi (#250, #252, #327). 37'sinde `intake: missing`.
- Örnekler incelendi: #470 ve #499'da Source intake iş akışı PR için hiç koşmamış. Koşu kaydı 14 Aralık 13.04 ile 16 Aralık 19.10 UTC arasında hiçbir PR koşusu göstermiyor (bkz. B09).
- #488, üretime **birleşmeden önce** dağıtıldı (B04).
- İssue #33 (6 Aralık): `1a40707` ve `db11f45`, `main`'e PR dışı yüklenmiş; issue hâlâ açık.

---

## 4. Test altyapısı raporu

| Konu | Ölçüm | Kaynak |
|---|---|---|
| Test dosyası / test fonksiyonu | 228 / 1959 (parametreli koşumla 2144 test) | `tests/` |
| CI son `main` koşusu | 2138 geçti, 6 atlandı, 0 başarısız, 417 s; kapsam %83,78 | Run 50051455717 |
| Yerel koşu 1: `0a27921`, `git archive` kopyası, `.git` yok (Python 3.13.18, duckdb 1.5.6) | 2136 geçti, **2 başarısız**, 6 atlandı, 425 s; kapsam %84 | `test_cikti/pytest.log`, `junit.xml` |
| Yerel koşu 2: `6fc7d67`, gerçek çalışma ağacı, `.git` var (aynı yorumlayıcı) | 2145 geçti, **1 başarısız**, 6 atlandı, 406 s; kapsam %83,73 | `test_cikti/pytest_b02b11.log` |
| CI: `6fc7d67`, Core tests run 50136242157 (Python 3.11.18, venv değil) | 2146 geçti, 0 başarısız, 6 atlandı, 585 s; kapsam %83,78 | CI günlüğü |
| Yerel başarısızlıkların nedeni | İki ayrı ortam bağımlılığı: B28-a (Python ortamı, sembolik bağ) ve B28-b (Git deposu bağlamı). Ayrıntı ve deneyler §4.1 | Ortam kaynaklı; CI'da ikisi de geçiyor. Ürün regresyonu değil; gizlenmedi |
| Her CI koşusunda atlanan 6 test | `numpy` (3) ve `pdfplumber` (3) CI'ın kurduğu gereksinimlerde yok. Test test liste §4.1 | **Ölçülemiyor** (B13) |
| `importorskip("duckdb")` kullanımı | 123 atlama işaretinin büyük kısmı | duckdb kurulamazsa testler sessizce atlanır ve CI yeşil görünür |
| Kabuk betikleri | `cycle.sh` ve `bootstrap.sh` testlerde yalnız metin olarak denetleniyor; çalıştırılmıyor | `tests/test_server_bootstrap.py` |
| Test yalıtımı | Testler depo kopyasına dosya yazmadı (`tar -d` farkı yok) | Bu denetim |
| Eşzamanlılık | Testler sıralı (xdist yok). SQLite tek yazıcı ve kilit ölçümü `app/db_kilit.py` içinde (WAL, busy_timeout) | Paralel koşu etkisi **ölçülmedi** |
| Sürüm uyumu | CI Python 3.11; sunucu Ubuntu 24.04 sistem `python3` (3.12 beklenir, **doğrulanamadı**); bu denetim 3.13. `duckdb>=1.1,<2` sabitlenmemiş: CI'da 1.5.6, sunucudaki sürüm doğrulanamadı | B12 |
| Kapsam kapısı | Eşik %72, gerçek %83,78. 11 puanlık gerileme kapıdan geçer. `scripts/` ölçülmüyor | B30 |
| İptal edilen ve başarısız CI | 3 günde Core tests: 408 koşu, 16 başarısız (hepsi PR dallarında), 2 iptal. PR VPS test: 1 iptal, 1 başarısız | `ham/runs.jsonl` |


### 4.1 Test koşuları ve ortam bağımlılıkları (ek, 17 Aralık 2026)

Üç koşu farklı commit ve ortamlardadır; tek bir test sonucu gibi okunmamalıdır.

| Koşu | Commit | Ortam | Geçti | Başarısız | Atlandı | Başarısız testler |
|---|---|---|---|---|---|---|
| Yerel 1 | `0a27921` (`main`) | `git archive` kopyası, **`.git` yok**; Python 3.13.18 venv | 2136 | 2 | 6 | `test_era5land_saatlik.py::test_ham_zip_depoda_yok`, `test_review_queue.py::test_api_failure_keeps_committed_data_archive` |
| Yerel 2 | `6fc7d67` (#521) | Gerçek çalışma ağacı, **`.git` var**; aynı venv, `PATH` başında venv | 2145 | 1 | 6 | `test_review_queue.py::test_api_failure_keeps_committed_data_archive` |
| CI | `6fc7d67` (#521) | Core tests run 50136242157; Python 3.11.18, `/opt/hostedtoolcache/Python/3.11.18/x64/bin/python` (venv değil) | 2146 | 0 | 6 | — |

Yerel tam takım **yeşil kabul edilmemiştir**. İki başarısızlık iki **ayrı** ortam bağımlılığından kaynaklanır:

**B28-a – Python ortamı (sembolik bağ / venv dışına çıkış)**
- **Test:** `tests/test_review_queue.py::test_api_failure_keeps_committed_data_archive`. Test, `tmp_path/bin/python` → `sys.executable` sembolik bağı kurup PATH başına koyar (`tests/test_review_queue.py:89`); iş akışı adımı `python -c 'import duckdb …'` çalıştırır.
- **Yorumlayıcı:** `sys.executable=…/scratchpad/venv/bin/python`, `sys.prefix=…/venv`, `base_prefix=/usr/local`. Bağ zinciri: `venv/bin/python → python3 → /usr/local/bin/python3 → /usr/local/bin/python3.13`. `pyvenv.cfg` yalnız `venv/` altındadır.
- **Deney:** venv dışındaki bağla `sys.prefix=/usr/local` olur ve `import duckdb` → `ModuleNotFoundError`. **Karşı deney:** venv'in kendi `python`'ı ile `sys.prefix=venv`, içe aktarma başarılı. Sistem yorumlayıcısında duckdb yoktur.
- **CI:** Yorumlayıcı venv değildir; test PASSED.
- **Regresyon değil:** Test her iki yerel koşuda da başarısızdır (`0a27921` ve `6fc7d67`); #521 bu test dosyasına ve `review_queue`'ya dokunmaz.

**B28-b – Git deposu bağlamı (`.git` varlığı)**
- **Test:** `tests/test_era5land_saatlik.py::test_ham_zip_depoda_yok`. Test `git ls-files datasets/iklim/era5land_saatlik` çalıştırır (`tests/test_era5land_saatlik.py:28`).
- **Deney (aynı yorumlayıcı, tek test):** `.git` olan çalışma ağacında **PASSED**; `.git` olmayan `git archive` kopyasında **FAILED**, `fatal: not a git repository (or any of the parent directories): .git`.
- **Sonuç:** Yerel 1 ile Yerel 2 arasındaki tek başarısızlık farkı budur; test dosyası iki commit arasında değişmemiştir.

Her iki alt bulgu için kod düzeltmesi bu aşamada **yapılmamıştır** (editör kararı).

**Her koşuda atlanan 6 test (B13)**

| Test | Neden | Bağımlılık | CI'da adıyla görüldü mü |
|---|---|---|---|
| `tests/test_chirps_il.py:29` | `numpy` yok | Hiçbir requirements dosyasında yok | Evet |
| `tests/test_era5land_il.py:19` | `numpy` yok | Yok | Evet |
| `tests/test_era5land_il.py:41` | `numpy` yok | Yok | Evet |
| `tests/test_tob_belge.py:340` | `pdfplumber` yok | Yalnız `requirements-server.txt` (CI kurmaz) | Evet |
| `tests/test_tob_belge.py:414` | `pdfplumber` yok | Yalnız `requirements-server.txt` | Evet |
| `tests/test_sekil_verisi.py:4` (modül düzeyi) | `pdfplumber` yok | Yalnız `requirements-server.txt` | **Hayır – çıkarım.** Modül düzeyi atlama CI'ın `-v` çıktısında ad satırı üretmez. Dayanak: CI atlama toplamı 6; yerel `-rs` çıktısında açıkça listelendi; `app/sekil_verisi.py` CI kapsamı %13 |

---

## 5. Veri ve arşiv güvenliği raporu

**Olumlu kontroller (kodla doğrulandı):**
- `cycle.sh`: arşiv yalnız `research_memory` başarılı ve şema geçerliyse güncelleniyor (`cp` → `.tmp` → `mv`).
- Birleştirme sonrası `git push` ardından uzak dosya `cmp` ile doğrulanıyor (`server-sync.yml:170-178`, `source-intake.yml:358-366`).
- `shrink_if_large`: satır sayısı, sıradan bağımsız içerik özeti ve PK/UNIQUE kısıtları karşılaştırılıyor; başarısızlıkta özgün dosyaya dokunulmuyor (#509).
- MEDAS taşımasında satır sayısı denetimi var (`official_tables.py:533`).
- `hazine_duzen.yaz`: `BEGIN` / `COMMIT` / `ROLLBACK`.
- Tüm tabloların birincil anahtarı var (30 tablo).

**Arşiv ölçümleri** (`data` kopyası, SHA-256 `68f74c5a…`):

| Ölçü | Değer |
|---|---|
| `intake_versions` / `intake_sightings` | 13.728 / 23.447 |
| Kimlik başına sürüm | 1 sürüm: 12.791; 2: 418; 3+: 27 |
| Aynı URL farklı kimlik | 0 |
| Aynı başlık (25+ karakter) farklı URL, olası mükerrer | 190 |
| `open_data_records`: aynı (kaynak, seri, dönem) için birden çok değer | 51 anahtar (USDA PSD revizyonları; PK `value` içeriyor) |
| `knowledge_entries` kaynaksız | 8.196 (7.774 `source_reliability`, 421 `recommendation_outcome`, 1 `editor_correction`) |
| DOI biçimi | 1.101 DOI, 0 biçimsiz |

**Veri kaybı oluşturabilecek işlemler (envanter):**
- `DELETE FROM hazine_indeks/hazine_karantina`: türetilmiş indeks, işlem içinde.
- `DROP TABLE` (consistency eski tablolar, MEDAS, TÜİK taşıma): taşımalarda sayı denetimi var. `_rewrite_database` ise parmak izi denetimi olmadan kullanılıyor (B23).
- `INSERT OR REPLACE`: `run_ledger`, `source_files`, `tuik_flows`, `continuous.series`.
- `DELETE FROM regional_statistics WHERE source='TÜİK MEDAS'` (CSV boşsa tüm MEDAS satırları silinir).
- Yedek silme: Releases'ta son 8 dışındakiler siliniyor.
- `cycle.sh`: son 12 dışındaki `runs/` klasörleri siliniyor.
- `deploy`: `git checkout --force`.

**Yedek:** 5 sürüm (7, 9, 10, 13 ve 14 Aralık). Sonuncusu `archive-20261214-1233`, 36 MiB, şifreli. Her koşuda indirme, SHA-256, şifre çözme, açma ve doğrulama yapılıyor. **Geri yükleme testi var ve geçiyor.** Eksikler B10'da.

---

## 6. Sunucu ve otomasyon raporu

| Konu | Gözlem |
|---|---|
| Kaynaklar | 24.030 MB RAM (22.940 MB kullanılabilir), 218,9 GB boş disk, load1 0,08 (14.22 UTC dışa aktarımı) |
| Son döngü | `20261217T131338Z`, status ok, başarısız adım 0; son 3 durum ok |
| Kod sürümü | `23c939f` (#501); `main`'in 11 commit gerisinde. Bilinçli olabilir; sürüm sapması alarmı yok |
| Döngü sınırları | `TimeoutStartSec=4h`, `MemoryMax=20G`, Nice 10, systemd sertleştirme var. Çakışma: systemd oneshot aynı birimi iki kez başlatmaz |
| Kaynak sağlığı | 906 kaynak; son koşuda 846 ok, 35 failed, 13 robots. Son 72 saatte hiç başarılı okunamayan 50 kaynak (TÜİK, TAGEM, Tarım ve Orman Bakanlığı, TİGEM, DSİ dahil) |
| Arama motorları | DuckDuckGo 3/3 CAPTCHA; Google CSE 3/3 yanıt |
| GitHub bekçisi | `Server sync` gecikmesi 1,8 sa (sınır 1,5) ve iş başlatıldı ("kicked") |
| Paket kutusu | 8 bekleyen, 8 gönderilen; birleştirmede 8 mükerrer, 0 işlenen (B21, ŞÜPHE) |
| Günlükler | `runs/<ts>/log.txt` ve `steps.txt` (son 12), `uptime.log`, `heartbeat.json`; GitHub'a özet paket. Merkezi günlük ve dış alarm yok; issue #251 tek alarm kanalı |
| İş akışı koşuları (3 gün) | Source intake 106 (19 başarısız), Server bootstrap 66 (8 başarısız), Server sync 69 (1 başarısız, 11 atlandı, 2 sürüyor), Health check 62 (hepsi başarılı) |

---

## 7. Kaynak ve AI kalite raporu

| Ölçü | Değer | Yorum |
|---|---|---|
| Çapraz doğrulama (703) | Doğrulandı 66; aktarım tutarlılığı 310; **çelişkili 268**; tanım farkı 59 | Bağımsız kaynak uyumu yalnız 66 kayıtta. `evidence_kind` 327 kayıtta boş |
| Karşılaştırmalar (248) | Kanıt alan adı sayısı ≤1: **167**; 2: 76; ≥3: 5. Güven: orta 130, düşük 118 | %67'si tek alan adına dayanıyor (B18) |
| AI çağrıları (`model_usage`, 1.022) | **225 başarılı (%22)**. Groq HTTP 400 `max_tokens` hatası 97 kez; OpenRouter ve Mistral "model kalmadı" 202 kez | Yapılandırma hatası ve kota sorunu (B16) |
| AI taslak denetimi | `app/comparison/draft.py:check_draft`: bölümler, `[n]` atfı, kanıtsız soru açıklaması, Çukurova, bölge atfı, sayıların brif ve alıntılarla eşleşmesi (`numbers`/`forms`) | Programatik kontrol **var**. Atfın doğru kaynağa bağlandığı (iddia–kaynak eşleşmesi) denetlenmiyor |
| Editör kuyruğu | #251: 1 analiz 219,3 saattir AI bekliyor; 4 taslak üst üste denetimden geçemedi | Döngü takılı |
| Yayın | Yayın kodu yok; `publish_enabled` false; intake kayıtlarında `publishable=false` | Dışarıya gönderim: AI sağlayıcılarına kaynak alıntısı gidiyor (kamuya açık içerik); issue'lara otomatik yazım var (10 modül) |
| DOI | 1.101 DOI, biçim hatası 0 | Çözümleme (DOI'nin gerçekten var olduğu) **denetlenmedi** |

---

## 8. Kritik riskler listesi (tam bulgu kayıtları)

Biçim: **Etkilenen** · **Tanım** · **Tespit** · **Kanıt** · **Olasılık** · **Etki** · **Çözüm** · **Test** · **Kabul** · **Bağımlılık** · **Yetki**

### KRİTİK

**B01 – Kimlik v3 çalışması ve kanıtları kalıcı yerde değil**
- **Etkilenen:** #512, Kimlik v3, K1/Y1, D1–D3, r4–r7, bellek ölçümü.
- **Tanım:** Devir notundaki v3 kodu ve kanıtları yalnız önceki konteynerin `/var/tmp/t18*` klasörlerinde ve `/tmp/claude-0/s/817373800798` scratchpad'inde duruyordu.
- **Tespit:** Bu konteynerde `/var/tmp` boş, eski scratchpad yok. 6 uzak dalın ağacında `kayit_kimligi_v3`/`kimlik_v3` aranıp bulunamadı. #512 head `9ca6cbc` = "Kayıt kimliği sürüm 2".
- **Kanıt:** `ls /var/tmp` (boş); `git/trees` aramaları.
- **Olasılık:** Yüksek (konteynerler hareketsizlikte geri alınır).
- **Etki:** v3 kodu, T1–T9/K1/Y1/D1–D3 kanıtları ve 20 ölçümlük bellek protokolü kaybolur; iş yeniden yapılır.
- **Çözüm:** Eski oturum hâlâ açıksa, kullanıcı onayıyla oradaki dosyalar ayrı bir kanıt dalına ya da şifreli bir Release varlığına taşınır, SHA listesiyle birlikte.
- **Test:** Taşınan dosyaların SHA-256 değerleri devir notundaki öneklerle eşleşmeli (`e22b8321`, `9670e9e0`, `bb088658`, `f314f3e0`, `1679f14d`, `6086bcf8`).
- **Kabul:** Bütün SHA'lar eşleşir; dosyalar en az iki bağımsız yerde bulunur.
- **Bağımlılık:** Eski oturuma erişim.
- **Yetki:** Kullanıcı onayı (push veya yükleme).

**B02 – `main` korumasız; zorunlu kontrol engeli yok**
- **Etkilenen:** `main`, `main-guard.yml`, `scripts/main_guard.py`.
- **Tanım:** PR zorunluluğu, zorunlu kontrol, force push ve silme engeli yok. `main_guard` yalnız sonradan issue açıyor.
- **Tespit:** `branches/main/protection` → 404; `rules/branches/main` → `[]`; `data` kural kümesi etkin (16 Aralık).
- **Kanıt:** #245'te 40 kayıt; #33'te 2 doğrudan push.
- **Olasılık:** Yüksek (geçmişte tekrar tekrar oldu).
- **Etki:** Yetkisiz veya test edilmemiş kod `main`'e girer; `main` de `data`'ya yazan ve sunucuya dağıtılan kodun kaynağı.
- **Çözüm:** `main` için kural kümesi: PR zorunlu, force push ve silme engeli, zorunlu durum kontrolleri. Önce kontrol adları benzersiz yapılır (B11). Tek kişilik projede onay sayısı 0 olabilir.
- **Test:** Kural kümesi açıldıktan sonra deneme dalından doğrudan push reddedilmeli; kontroller bitmeden birleştirme düğmesi kapalı olmalı.
- **Kabul:** `rules/branches/main` boş değil; deneme push'u reddediliyor.
- **Bağımlılık:** B11.
- **Yetki:** Depo yöneticisi (editör).

**B04 – Üretime birleşmemiş daldan dağıtım (kanıtlı) ve dal kısıtı yok**
- **Etkilenen:** `server-bootstrap.yml`, `bootstrap.sh deploy`, üretim VPS.
- **Tanım:** `DEPLOY_REF=$GITHUB_SHA` olduğu için iş akışı hangi daldan başlatılırsa o dal root olarak kurulur. `bootstrap.sh`'ın kendisi de o daldan gelir.
- **Tespit:** Koşu günlüğü.
- **Kanıt:** Run 49581084385: `STEP: deploy`, `== Kod: 2ec895a…`, dal `ai/grok/sunucu-ayar-20g`, 15 Aralık 15.50 UTC. #488 `merged_at` 16.09 UTC. Aynı #488, #245'te "intake: missing" diye kayıtlı.
- **Olasılık:** Yüksek (oldu).
- **Etki:** İncelenmemiş kod üretimde çalışır; geri dönüş kaydı yok.
- **Çözüm:** `run` işine `if: github.ref == 'refs/heads/main'` (yalnız `deploy`, `services`, `harden` için). GitHub Environment ile elle onay. Dağıtım öncesi ve sonrası SHA kaydı.
- **Test:** Main dışı daldan `deploy` başlatıldığında iş atlanmalı (bir deneme dalında `workflow_dispatch`).
- **Kabul:** Main dışı ref'te `deploy` adımı koşmaz; her dağıtımda önceki ve yeni SHA kayıtlı.
- **Bağımlılık:** B02, B07.
- **Yetki:** İş akışı değişikliği (editör onayı); pilot dondurması 14 Aralık 13.50'de bitti.

### YÜKSEK

**B03 – Arşiv boyut sınırı ve depo büyümesi**
- **Etkilenen:** `data` dalı, `research.duckdb`, `source-intake`, `server-sync`, `cycle.sh`.
- **Tanım:** Arşiv 79.966.208 bayt. Sıkıştırma eşiği 80.000.000, iş akışı sınırı 90.000.000, sunucu indirme sınırı (`--max-filesize`) 90.000.000, GitHub tek dosya sınırı 100 MB. Depo 11,3 GB.
- **Tespit:** İndirilen kopya; `repos` API `size`; `data` geçmişinde 12 ardışık sürüm 73,7–76,2 MiB.
- **Kanıt:** Run 49946228124 ve 49969890751: `RuntimeError: Archive exceeds Git data branch limit`. 16 Aralık'tan bu yana `data`'ya 30 commit.
- **Olasılık:** Yüksek (eşiğe 34 KB kaldı; aşınca sıkıştırma devreye girer, sıkıştırma yetmezse yazma yeniden durur).
- **Etki:** Hazineye yazma durur. 90 MB aşılırsa sunucu `curl 63` hatasıyla eski yerel kopyaya düşer ve sessizce sapar. Depo büyümesi klonlamayı ve yedeği zorlaştırır.
- **Çözüm:** Kalıcı çözüm, `consistency.py`'de de not edildiği gibi, nesne depolama ve Parquet. Ara çözüm: tablo bazlı bölme ve eski tabloların arşive taşınması. `data` geçmişinin büyümesi için Git dışı depolama. Hiçbir geçmiş yeniden yazılmamalı (force push yasak).
- **Test:** Sentetik 95 MB arşivle iş akışının ve `cycle.sh`'ın davranışı test ortamında denenir.
- **Kabul:** 90 MB'ı aşan arşiv sessiz sapma üretmez; boyut eğilimi günlük ölçülür ve %80'de uyarı verilir.
- **Bağımlılık:** B10.
- **Yetki:** Mimari karar (editör).

**B05 – SSH sunucu kimliği doğrulanmıyor; root erişimi**
- **Etkilenen:** `server-sync.yml`, `server-bootstrap.yml`, `pr-vps-test.yml`.
- **Tanım:** `SERVER_HOST_FINGERPRINT` boş. Her koşuda `ssh-keyscan` ile alınan anahtar güvenilir sayılıyor.
- **Tespit:** Koşu günlükleri.
- **Kanıt:** Uyarı "SERVER_HOST_FINGERPRINT girilmedi"; `FINGERPRINT:` boş (16 Aralık 19.26). `bootstrap.sh` root ile çalışıyor.
- **Olasılık:** Düşük (ağ düzeyinde saldırı gerekir).
- **Etki:** Ortadaki adam saldırısında deploy anahtarıyla root oturumu ve sır sızıntısı.
- **Çözüm:** Sır girilir ve boşsa iş durdurulur (uyarı değil, hata).
- **Test:** Yanlış parmak iziyle iş durmalı.
- **Kabul:** Bütün SSH işleri parmak izi zorunlu.
- **Bağımlılık:** —
- **Yetki:** Sır ekleme (editör), iş akışı değişikliği.

**B06 – Sunucu bekçisinin "Actions: Read and write" anahtarı servis grubunca okunabilir**
- **Etkilenen:** `/etc/agroengine/github-dispatch.token` (izin 640, grup agroengine), `github_watch.py`.
- **Tanım:** Döngü süreçleri (aynı grup) internetten gelen HTML ve PDF'leri ayrıştırıyor. Bu süreçlerden biri ele geçirilirse anahtarla `server-bootstrap` (deploy, disable-password, stres-durdur) gibi işler başlatılabilir.
- **Tespit:** `bootstrap.yml` adımı (`chgrp agroengine`, `chmod 640`); `github_watch.py:8-9`.
- **Kanıt:** Kod.
- **Olasılık:** Düşük.
- **Etki:** Yüksek (sunucuda root ile çalışan işleri tetikleme yolu).
- **Çözüm:** Anahtarı yalnız bekçi birimine özel kullanıcıya vermek; iş akışı tarafında `dispatch` yalnız izinli iş akışları için (ör. `server-sync`) kabul edilir, `bootstrap` için Environment onayı istenir.
- **Test:** Döngü kullanıcısı (`agroengine`) olarak anahtar okunamamalı.
- **Kabul:** `sudo -u agroengine cat` → izin yok.
- **Bağımlılık:** B04.
- **Yetki:** Sunucu yapılandırması (üretim onayı). Anahtarın gerçek kapsamı **doğrulanamadı**.

**B07 – Dağıtım, sürmekte olan döngüyü denetlemiyor; geri dönüş yok**
- **Etkilenen:** `bootstrap.sh deploy`.
- **Tanım:** `git checkout --force` öncesinde `agroengine-cycle.service` etkin mi diye bakılmıyor. Bash betiği çalışırken dosyadan okumaya devam ettiği için `cycle.sh` çalışma sırasında değişirse koşu bozulabilir. Önceki SHA kaydedilmiyor, dağıtım sonrası duman testi yok.
- **Tespit:** Kod okuma. AGENTS.md madde 10 "dağıtım döngü bittikten sonra" diyor; kod bunu uygulamıyor.
- **Kanıt:** `bootstrap.sh` `deploy()`.
- **Olasılık:** Orta (döngü 4 saate kadar sürüyor; sürekli zamanlayıcıyla neredeyse hep etkin).
- **Etki:** Yarım kalmış veya karışık sürümle çalışmış döngü; paket hatası.
- **Çözüm:** Dağıtım önce zamanlayıcıyı durdurur ve döngünün bitmesini bekler (stres birimindeki deseni kullanır). Önceki SHA'yı `/opt/agroengine/CODE_VERSION.prev`'e yazar. Duman testinden sonra zamanlayıcıyı açar.
- **Test:** Test sunucusu yolunda (`/opt/agroengine-test`) döngü sürerken dağıtım denemesi.
- **Kabul:** Döngü sürerken dağıtım bekler; başarısız duman testinde önceki SHA'ya döner.
- **Bağımlılık:** B04.
- **Yetki:** Üretim onayı.

**B08 – `data`'ya yazan işler main dışı daldan başlatılabiliyor**
- **Etkilenen:** `server-sync.yml` (`if: github.event_name != 'pull_request'`; ref denetimi yok), `livestock-archive` işi.
- **Tanım:** Başka bir dal kendi kodunu `data`'ya yazdırabilir. `source-intake` ise `refs/heads/main` ile korunuyor.
- **Tespit:** Koşu kaydı.
- **Kanıt:** Run 49918632178 (`claude/sync-boyut-sikistirma`, 16 Aralık 22.15): "data dalına yaz ve doğrula" adımı atlandı. Yazmayı engelleyen şey o dalın kendi kodundaki kuru çalışmaydı; `main`'deki kural değildi.
- **Olasılık:** Orta.
- **Etki:** İncelenmemiş birleştirme kodu üretim hazinesini değiştirir.
- **Çözüm:** Yazma adımlarına `github.ref == 'refs/heads/main'`. `data` kural kümesine "yalnız belirli iş akışları" kısıtı eklenip eklenemeyeceği araştırılır.
- **Test:** Deneme dalından dispatch → yazma adımı atlanmalı.
- **Kabul:** Main dışı koşu `data`'ya hiç push etmez.
- **Bağımlılık:** B02.
- **Yetki:** İş akışı değişikliği.

**B09 – Kaynak okuma 53 saat kesintisi ve sonrasında 9 saat yazma durması**
- **Etkilenen:** `source-intake.yml`.
- **Tanım:** 14 Aralık 13.04 ile 16 Aralık 18.28 UTC arasında hiç koşu yok (saatlik cron'a göre yaklaşık 53 beklenen koşu). Ardından 3 dispatch başarısız oldu. Sonra 16 Aralık 19.34 ile 17 Aralık 04.43 arasında `persist-memory` "Archive exceeds" hatasıyla durdu.
- **Tespit:** `actions/workflows/443029611/runs` aralık sorgusu: 7 koşu.
- **Kanıt:** Yukarıdaki koşu listesi.
- **Olasılık:** Oldu.
- **Etki:** Haber ve araştırma tazeliği kaybı; o aralıkta PR'lara `intake` kontrolü hiç bağlanmadı.
- **Çözüm:** İş akışı elle kapatılırsa kaydı tutulur. Health check "son başarılı intake yaşı" ölçüsünü zaten içeriyor; eşik ve alarm kanalı ayrılır (B17).
- **Test:** Kapalı iş akışında bekçi alarmı üretmeli.
- **Kabul:** 6 saatten uzun intake boşluğu alarm verir.
- **Bağımlılık:** B17.
- **Yetki:** —
- **Not:** Nedeni **doğrulanamadı**. `actions/workflows` API'si erişilebilir değildi; iş akışının elle kapatılıp açıldığı yalnızca bir çıkarım.

**B10 – Yedek bağımsızlığı ve kapsamı yetersiz**
- **Etkilenen:** `backup.yml`.
- **Tanım:** Yedek aynı deponun Releases'ına gidiyor; depo veya hesap kaybında yedek de gider. Sıklık haftalık; son yedek 14 Aralık 12.33, yani 3 günden eski ve arada #509 sıkıştırma değişikliği girdi. Sunucu yerel durumu yedekte yok: `arastirma-kuyrugu.sqlite3`, `tob-erisim.sqlite3`, `ortak-bellek.sqlite`, damgalar, `runs/` (iş akışında yalnız `data` dalı dosyaları var).
- **Tespit:** Releases listesi; `backup.yml`.
- **Kanıt:** 5 yedek; en eskisi 7 Aralık.
- **Olasılık:** Orta.
- **Etki:** Sunucu diski kaybında kuyruk ve erişim hafızası kaybolur. RPO en çok 7 gün.
- **Çözüm:** İkinci bir bağımsız hedef (ör. ayrı hesapta nesne depolama); sunucu SQLite'larının da yedeklenmesi; günlük sıklık.
- **Test:** Boş makinede, yalnızca yedekten tam geri yükleme ve döngünün bir tur çalışması.
- **Kabul:** Belgelenmiş ve son 30 günde denenmiş tam geri yükleme; RPO ≤24 sa.
- **Bağımlılık:** B03.
- **Yetki:** Yeni depolama hesabı ve sır (editör).

### ORTA

| No | Etkilenen | Tanım ve kanıt | Olasılık / etki | Çözüm · test · kabul | Bağımlılık · yetki |
|---|---|---|---|---|---|
| B11 | `main_guard.py`, kontrol adları | `REQUIRED=("lint","tests","intake")`; AGENTS.md'deki `gate` yok. `lint` adı 3 iş akışında (`test.yml`, `pr-vps-test.yml`, `server-bootstrap.yml`), `run` adı 2'sinde. `check_status` en son tamamlananı aldığı için başarısız bir `lint`, başka iş akışının başarılı `lint`'iyle örtülebilir | Orta / yanlış "geçti" | Benzersiz kontrol adları; `gate` eklenir. Test: aynı adla biri başarısız iki koşu → uyarı. Kabul: birim testi | B02 · kod PR'ı |
| B12 | Sürüm uyumu | CI 3.11; sunucu sistem `python3` (**doğrulanamadı**); duckdb sabitlenmemiş. Farklı DuckDB sürümleri aynı dosyaya yazınca biçim uyumsuzluğu olabilir | Orta / arşiv okunamaz | Sürümleri kilit dosyasıyla sabitlemek; CI'da sunucu sürümüyle ek iş. Kabul: CI ve sunucuda aynı sürüm | · kod PR'ı, üretim onayı |
| B13 | Atlanan testler | Her CI koşusunda 6 test atlanıyor (numpy 3, pdfplumber 3; test test liste §4.1; `test_sekil_verisi.py` CI adı çıkarım); `importorskip("duckdb")` başarısızlığı gizleyebilir | Kesin / ölçülemeyen yol | Gereksinimlere eklenir ya da ayrı CI işi açılır; atlama sayısı >6 ise CI kırmızı | · kod PR'ı |
| B14 | PR zinciri | #505→#506→{#507,#512} zinciri; zincirdeki PR'larda intake ve gate hiç koşmuyor. #508 ile #509 örtüşüyor. #512'nin kontrolü `unstable` | Kesin / yanlış birleştirme sırası | Tabanı `main`'e çevirerek sırayla birleştirme (§3.2) | B02 · editör |
| B15 | `open_data_records` | PK `value` içeriyor; 51 anahtarda birden çok değer var ve hangisinin güncel olduğu tabloda belli değil | Kesin / yanlış değer seçimi (**okuyucu davranışı doğrulanamadı**) | Gözlem zamanı ve sürüm sütunu; okuyucu testi | · şema kararı |
| B16 | AI sağlayıcıları | 1.022 çağrının yalnız 225'i başarılı (%22); Groq `max_tokens` 400 hatası 97 kez; 1 analiz 219 saattir bekliyor; 4 taslak üst üste reddedildi | Kesin / kuyruk tıkanıyor | `max_tokens` sınırını sağlayıcıya göre ayarlamak; ölü kuyruk süresi alarmı | · kod PR'ı |
| B17 | Alarm kanalı | #251: 128 yorum, aynı dakikada çift yorum; hiç kapanmıyor. #245 (40) ve #33 açık | Kesin / alarm yorgunluğu | Tekilleştirme, önem seviyesi, kapanış ölçütü | · kod PR'ı |
| B18 | Kanıt zinciri | 248 karşılaştırmanın 167'si tek alan adına dayanıyor; 703 çapraz doğrulamanın 268'i çelişkili, 327'sinde `evidence_kind` boş | Kesin / tek kaynaklı iddia | Tek kaynaklı karşılaştırma "kanıt gerekli" ile işaretlenir ve yayın adayı olamaz | · kod PR'ı |
| B20 | Kaynak erişimi | 72 saatte 50/906 kaynak hiç okunamadı; aralarında TÜİK, TAGEM, Tarım ve Orman Bakanlığı var; 11 kaynak robots yasağı | Kesin / Türkiye resmî veri boşluğu | Resmî API ve alternatif kanal envanteri; robots aşılmaz | · |
| B21 | Paket onayı | Kutuda 8 bekleyen + 8 gönderilen; birleştirme 8 mükerrer ve 0 yeni diyor. Onay döngüsü takılı olabilir (**ŞÜPHE**; zaman farkından da kaynaklanabilir) | Orta / tekrar gönderim | Sunucuda `outbox` ve `server_packages` eşleşmesi salt okunur ölçülür | · sunucu okuma yetkisi |
| B22 | Eşzamanlılık grubu | `agroengine-durable-data` grubunda GitHub yalnız 1 bekleyen koşu tutar; yeni gelen bekleyeni iptal eder. Bekleyen bir `persist-memory` iptal edilirse o koşunun okuma sonucu yazılmaz (**ŞÜPHE**; kanıtlı örnek bulunmadı) | Orta / sessiz atlama | İptal edilen persist koşularının sayımı; yazma kuyruğunun iş akışından ayrılması | · |
| B24 | Dal ve kimlik hijyeni | 33 eski dal aday; dal adı kuralı ihlalleri (`claude/*`, `cursor/*`, `zeynep/*`); bütün ajanlar ve editör aynı GitHub hesabıyla çalışıyor, bu yüzden "birleştirmeyi yalnız editör yapar" kuralı teknik olarak ayırt edilemiyor | Kesin / denetlenebilirlik | Ajanlara ayrı kimlik ya da GitHub App; eski dallar onayla arşivlenir | · editör |
| B25 | PR VPS test | Üretim sunucusunda root ile kurulum; `venv` bir kez kuruluyor ve gereksinimler değişince yenilenmiyor; deneme sürecinde ağ ve dosya yalıtımı yok (üretim sırlarına erişim **doğrulanamadı**) | Orta | `requirements` özeti değişince venv yenilenir; `ProtectSystem` ve `InaccessiblePaths=/etc/agroengine` | · üretim onayı |
| B26 | Bellek sınırları | RAM 24.030 MB; döngü ve stres birimi 20G, PR testi 4G, artı SearXNG. Toplam sınır RAM'i aşabilir (döngü ile stres karşılıklı dışlanıyor; PR testi dışlanmıyor) | Düşük / OOM | Toplam sınır bütçesi; `MemorySwapMax` | Y4 · üretim onayı |

### DÜŞÜK

| No | Konu | Kanıt | Öneri |
|---|---|---|---|
| B23 | `_rewrite_database` taşımalarda parmak izi denetimi olmadan çalışıyor; `os.replace` öncesi `fsync` yok | `consistency.py:616-634` | `_fingerprint` her yeniden yazımda kullanılır |
| B27 | Sunucu kodu `main`'in 11 commit gerisinde; sapma alarmı yok | `server-status.json` `code_version` | Health check'e sürüm farkı satırı |
| B28-a | Python ortamı: test, venv yorumlayıcısına venv dışında sembolik bağ kurunca `pyvenv.cfg` bulunamıyor, sistem Python'ına düşülüyor, duckdb yok (`test_api_failure_keeps_committed_data_archive`) | §4.1: deney ve karşı deney; `0a27921` ve `6fc7d67` yerel koşularında başarısız, CI'da geçti | Açık; düzeltme yok (editör kararı). Olası yön: alt kabukta `sys.executable` doğrudan kullanmak |
| B28-b | Git deposu bağlamı: `.git` olmayan kopyada `git ls-files` → `fatal: not a git repository` (`test_ham_zip_depoda_yok`) | §4.1: `.git` var → PASSED, yok → FAILED (aynı yorumlayıcı) | Açık; düzeltme yok (editör kararı). Olası yön: git yoksa açık atlama nedeni |
| B29 | Node 20 kullanım dışı uyarısı (checkout v4.4.0) | Bootstrap koşu notu | Sabit SHA ile sürüm yükseltme |
| B30 | Kapsam eşiği %72, gerçek %83,78; `scripts/` ölçülmüyor | CI günlüğü | Eşiği kademeli yükseltmek |

---

## 9. Önceden bilinen konuların yeniden denetimi

| Konu | Güncel durum | Sonuç |
|---|---|---|
| PR #512 ve T1–T9 | Head `9ca6cbc`, kimlik **v2**. PR gövdesinde T1–T6 tablosu var. T7–T9, D1–D3 ve r7 kanıtları uzak depoda yok | T1–T6: PR metninde iddia var, bu denetimde **yeniden koşulmadı**. T7–T9: **doğrulanamadı** |
| K1 (hazırlık, belirsizlik) | v3 dosyası yok | **Doğrulanamadı** |
| Y1 (`server_packages` payload) | v3 dosyası yok. `server_packages` tablosunda 223 satır var, payload sütunu yok (`sonuc` var) | **Doğrulanamadı** |
| Y2 (kalıcı kimlik ve sürüm geçmişi) | Hiçbir dalda uygulanmamış | Açık |
| Y3 (global durum, üretim entegrasyonu) | Kanıt yok | **Doğrulanamadı** |
| Y4 (bellek) | Ölçüm dosyaları yok; sunucu RAM'i 24.030 MB (dışa aktarımdan) | Beklemede; ölçüm yeniden yapılmalı |
| O1–O5 | Depoda veya PR'larda tanım bulunamadı | **Doğrulanamadı**; tanım listesi gerekli |
| #506 (ortak sınıflandırma, bellek) | Taslak, kontroller yeşil, intake ve gate yok | Bellek ölçülmedi |
| #507 (eksik bilgi dedektörü) | Taslak, kontroller yeşil, zincire bağlı | Değişmedi |
| #508 (sıkıştırma, 90 MB) | Ana düzeltme #509 ile `main`'e girdi; #508 örtüşüyor | Yeniden kapsamlandırma gerekli |
| #505 (VPS test altyapısı) | 4 kontrol yeşil, `main`'in 7 commit gerisinde | B25 riskleri geçerli |
| #245, #33 | İkisi de açık; #245'teki son kayıt 16 Aralık (#499) | Kural kümesi olmadan tekrarlanabilir |
| #251 | Açık; güncel sorun: 219 saatlik AI bekleyişi ve 4 reddedilen taslak | Geçerli |
| B11 (ek) | #521 (`6fc7d67`): `gate` zorunlu, aynı adlı kontroller (ad, iş akışı koşusu) grubuna göre; yeni testler eski sürümde 4 başarısız, yenide 16/16; CI run 50136242157 başarılı | **CI açısından tamamlandı**; #521 taslak, birleşmedi |
| B02 (ek) | #521'de varsayım ve `main-protection.json` düzeltildi; GitHub'da etkin `main` ruleset'i henüz doğrulanmadı | **Açık**; depodaki JSON etkin kural değildir, salt okunur API doğrulaması bekleniyor |

---

## 10. Önceliklendirilmiş yol haritası

| Aşama | Amaç | Mevcut sorunlar | Yapılacak işler | Öncelik | Bağımlılık | Riskler | Test senaryoları | Ölçülebilir başarı | Tamamlanma koşulu |
|---|---|---|---|---|---|---|---|---|---|
| **0. Kanıt kurtarma** | v3 kanıtını korumak | B01 | Eski oturumdan dosyaları SHA listesiyle taşımak | Acil | Eski oturum | Konteyner geri alınmış olabilir | SHA eşleşmesi | 6/6 SHA eşleşir | Dosyalar 2 bağımsız yerde |
| **1. GitHub koruma ve değişiklik güvenliği** | Onaysız ve test edilmemiş değişikliği engellemek | B02, B04, B08, B11, B14, B24 | `main` kural kümesi; benzersiz kontrol adları; `deploy` ve `data` yazımı yalnız `main`; Environment onayı; PR zinciri sırası | 1 | B11 → B02 | Kuralın ajan akışını kilitlemesi | Doğrudan push, kırmızı PR ve main dışı deploy denemeleri | 3 denemenin 3'ü reddedilir | Kural kümesi etkin, 1 hafta ihlal 0 |
| **2. CI/CD ve test** | Test sonucunu güvenilir kılmak | B12, B13, B28, B30 | Sürüm kilidi; atlama bütçesi; 3.12 CI işi; ortam bağımsız testler | 2 | 1 | CI süresinin uzaması | Kasıtlı atlama, sürüm farkı | Atlama ≤ izinli liste; CI = sunucu sürümü | 2 hafta kırmızı ana dal yok |
| **3. Veri bütünlüğü ve arşiv** | Kayıp ve sessiz sapmayı önlemek | B03, B10, B15, B22, B23 | Boyut eğilimi alarmı; bölme ya da nesne depolama kararı; bağımsız ikinci yedek; sunucu SQLite yedeği; değer sürümü | 3 | 1 | Göç sırasında kayıp | Boş makineden geri yükleme; 95 MB sentetik arşiv | RPO ≤24 sa; geri yükleme ≤2 sa | Belgelenmiş geri yükleme tatbikatı |
| **4. Sunucu ve otomasyon** | Dağıtım ve döngü dayanıklılığı | B05, B06, B07, B21, B25, B26, B27 | Parmak izi zorunlu; anahtar yalıtımı; döngü bekleyen dağıtım ve geri dönüş; outbox ölçümü | 4 | 1, 3 | Üretim kesintisi | Test yolunda dağıtım; yanlış parmak izi | Dağıtım kesintisi 0 | 3 dağıtım geri dönüşle |
| **5. Kaynak ve araştırma doğruluğu** | Kanıta dayalı veri | B18, B20, B09 | Tek kaynak işareti; resmî kaynak erişim planı; DOI çözümleme örneklemi | 5 | 3 | Kapsam daralması | Bağımsız örneklem (n≥50) | Tek kaynaklı yayın adayı 0 | Örneklem doğruluk raporu |
| **6. AI editör ve yayın** | Onaysız dış gönderimi önlemek | B16, B17 | Sağlayıcı ayarı; iddia–kaynak eşleşme denetimi; ölü kuyruk alarmı | 6 | 5 | Model maliyeti | Uydurma sayı içeren taslak reddedilmeli | Kabul edilen taslakta kaynaksız sayı 0 | Editör onay kaydı |
| **7. Performans ve bellek (Y4)** | Ölçülü kazanç | Y4, B26 | 20 ölçümlük protokol yeniden; bileşen ölçümü | 7 | 0, 2 | Doğruluk kaybı | T1–T9, K1/Y1 | Bellek azalır, testler değişmez | 4 kabul ölçütü |
| **8. Uzun dönem izleme** | Hatayı erken görmek | B17, B27, B09 | Tek alarm panosu, eşikler, sürüm sapması, boyut eğilimi | 8 | 1–4 | Alarm yorgunluğu | Kasıtlı arıza enjeksiyonu (test ortamında) | Ortalama tespit süresi <1 sa | 30 gün yanlış alarm oranı <%10 |

---

## 11. Hedef kabul kriterleri ve mevcut durum

Bunlar **hedeftir**; mevcut durum ayrı sütundadır.

| Hedef | Mevcut durum (ölçüm) |
|---|---|
| Yetkisiz değişiklik ve onaysız birleştirme engellenmeli | **Karşılanmıyor**: `main` kuralsız (B02), main dışı deploy oldu (B04) |
| Zorunlu testler bitmeden PR birleştirilememeli | **Karşılanmıyor**: #245'te 40 örnek |
| Başarısız, iptal edilmiş veya çalışmamış test başarılı gösterilmemeli | **Kısmen**: 6 kalıcı atlama; aynı adlı kontroller örtülebilir (B11, B13) |
| Kaynak veri değişiklikleri izlenebilir olmalı | **Kısmen**: `intake_versions` digest var; `open_data` değer sürümü yok (B15) |
| Veri kaybı ve sessiz kayıt atlama engellenmeli | **Kısmen**: atomik değişim ve `cmp` var; 90 MB'da sessiz sapma riski (B03); B22 şüphesi |
| Tekrarlı işlemler idempotent olmalı | **Doğrulanamadı** (v3 T5 kanıtı yok; v2 için PR metninde iddia var) |
| Arşiv geri yükleme test edilmiş olmalı | **Kısmen karşılanıyor**: CI içi geri yükleme testi var; boş makine tatbikatı yok; sunucu durumu kapsamda değil |
| Sunucu hataları görünür olmalı | **Kısmen**: #251 var ama gürültülü; 53 saatlik intake boşluğu (B09) |
| AI çıktıları kaynak kanıtına dayanmalı | **Kısmen**: `check_draft` sayı denetimi var; iddia–kaynak eşleşmesi yok |
| Kullanıcı onayı olmadan yayın veya dış gönderim olmamalı | **Yayın için karşılanıyor** (yayın kodu yok). Dış gönderim: AI sağlayıcılarına alıntı ve otomatik issue yazımı var (tasarım gereği) |

---

## 12. Henüz doğrulanamayan konular

1. Devir notundaki bütün v3 kanıtları: `/var/tmp/t18*`, r4–r7, bellek ölçümü, scratchpad raporları (bu konteynerde yok).
2. Source intake'in 14–16 Aralık boşluğunun nedeni. `actions/workflows` ve izin API'leri vekil sunucu tarafından engellendi (HTTP 403).
3. Sır adları ve kapsamları, deploy anahtarları, ortak çalışanlar, dispatch anahtarının gerçek izinleri (API 403).
4. Sunucudaki Python ve DuckDB sürümleri, gerçek bellek tepe değerleri, `journalctl` hataları (SSH yok).
5. B21 paket onayı döngüsünün gerçekten takılı olup olmadığı.
6. B22 kapsamında iptal edilmiş bekleyen bir persist koşusunun veri kaybettirip kaydettirmediği.
7. O1–O5 bulgularının tanımı.
8. `open_data_records` okuyucularının çok değerli anahtarlarda hangi değeri seçtiği.
9. DOI'lerin gerçekten çözümlendiği.
10. PR #505 ve #508'in güncel birleşebilirliği (GitHub `unknown` döndürdü).
11. CI'da atlanan 6. testin `tests/test_sekil_verisi.py` olduğu (CI günlüğünde ad satırı yok; çıkarım, §4.1).
12. GitHub'da etkin `main` ruleset'i (B02; editör açacak, ardından salt okunur API ile doğrulanacak).

---

## 13. İlk uygulanacak 10 iş (öneri; hiçbiri başlatılmadı)

| # | İş | Bulgu | Yetki |
|---|---|---|---|
| 1 | Eski oturumdaki v3 kodu ve kanıtlarını SHA doğrulamalı olarak kalıcı yere taşımak | B01 | Kullanıcı onayı |
| 2 | Kontrol adlarını benzersizleştirmek ve `main_guard`'a `gate` eklemek (küçük PR) | B11 | Editör onayı |
| 3 | `main` için kural kümesi açmak (PR zorunlu, zorunlu kontroller, force push ve silme engeli) | B02 | Depo yöneticisi |
| 4 | `server-bootstrap` `deploy` ve `server-sync` yazma adımlarını yalnız `main`'e sınırlamak; Environment onayı | B04, B08 | Editör onayı |
| 5 | `SERVER_HOST_FINGERPRINT` sırrını girmek ve boşsa işi durdurmak | B05 | Editör (sır) |
| 6 | Dağıtıma "döngü bitene kadar bekle, önceki SHA'yı kaydet, duman testi, geri dönüş" eklemek | B07 | Üretim onayı |
| 7 | Arşiv boyutu eğilimini her koşuda raporlamak ve %80 eşikte uyarmak; kalıcı depolama kararını hazırlamak | B03 | Editör kararı |
| 8 | İkinci bağımsız yedek hedefi ve sunucu SQLite'larının yedeklenmesi; boş makine geri yükleme tatbikatı | B10 | Editör (hesap, sır) |
| 9 | Groq `max_tokens` hatasını düzeltmek; 48 saati aşan AI kuyruğu için ayrı alarm | B16 | Editör onayı |
| 10 | Python ve DuckDB sürümlerini sabitlemek; atlanan 6 test için bağımlılıkları eklemek ya da ayrı CI işi açmak | B12, B13 | Editör onayı |

---

## Ek: Kanıt dosyaları (scratchpad; uçucu, depoya ALINMADI)

> Bu belge depoya yalnızca rapor olarak eklendi (kullanıcı kararı, 17 Aralık 2026). Aşağıdaki ham API dökümleri, test çıktıları ve arşiv kopyası güvenlik gereği commit edilmedi; yalnızca denetimin yapıldığı oturumun scratchpad'inde duruyordu. Ölçümler, belgede verilen koşu kimlikleri, commit SHA'ları ve API uçlarıyla yeniden üretilebilir.

- `ham/`: API yanıtları (`branches.json`, `open_prs.json`, `pr*.json`, `checks*.json`, `files*.txt`, `runs.jsonl`, `i245.json`, `ruleset_data.json`, `server-status.json`, `dal_envanteri.txt`, `ci_tests_log.txt`, `arsiv_olcum.txt`)
- `test_cikti/`: `pytest.log`, `junit.xml`, `.coverage`
- `arsiv_kopya/`: `research.duckdb` (salt okunur kopya, SHA-256 `68f74c5a…`), `data_sha.txt`
- `kopya_main/`: `git archive origin/main` kopyası (`.kaynak_sha` = `0a27921…`)

> Uyarı: Scratchpad yeniden başlatmada silinebilir. Bu rapor dahil hiçbir dosya kalıcı bir yere yazılmadı; kalıcılaştırma kullanıcı onayı bekliyor.
