# Pilot: sunucu eşitleme incelemesi ve geri yükleme sınaması

Tarih: 9 Aralık 2026 (Türkiye saati, 12:00–14:00). Pilot kabulü: 11 Aralık 13.50'den sonra 72 saat, bir gerçek geri yükleme, veri bütünlüğü ve regresyon testleri.
Bu belge iki şeyi kaydeder: (1) PR kontrollerinde `sync` ve `persist-memory` işlerinin neden "skipping" göründüğü, (2) data dalı anlık görüntüsünden ve şifreli bağımsız yedekten yapılan geri yükleme sınaması. Sır içermez; mevcut iş akışı dosyalarına dokunulmadı.

## 1. Sunucu eşitlemesi: "skipping" neden görünüyor?

**Hangi iş akışı:** `.github/workflows/server-sync.yml`, iş adı `sync`. Sunucudaki `/var/lib/agroengine/export/latest.json` paketini SSH ile yalnızca okur, `data` dalındaki `archive/research.duckdb` dosyasına birleştirir.
`persist-memory` ise `source-intake.yml` içindedir; kaynak okumanın çıktısını aynı `data` dalına yazar. İkisi aynı eşzamanlılık grubunu (`agroengine-durable-data`) kullanır.

**Kök neden (hata değil, tasarım):**
- `server-sync.yml` içinde `sync` işinin koşulu: `if: github.event_name != 'pull_request'`. İş akışı PR'da yalnızca dosya yolu eşleşince tetiklenir (`app/server_sync.py`, `config/targets.json` vb.) ve her tetiklenmede `sync` işi atlanır. Sunucu SSH anahtarı ve data dalına yazma yetkisi PR'larda hiç kullanılmaz.
- `source-intake.yml` içinde `persist-memory` işinin koşulu: `if: github.event_name != 'pull_request' && github.ref == 'refs/heads/main'`. PR çalışmalarında yalnızca `gate` ve `intake` işleri koşar, kalıcılaştırma atlanır.
- Kanıt: PR çalışması 48259656054 (`ai/grok/olcum-madde10-takip`, event `pull_request`): `sync` = skipped. Aynı PR'ın source-intake çalışması 48259656132: `gate` ve `intake` başarılı, `persist-memory` skipped.

**main üzerinde gerçekten çalışıyor mu? Evet.** `gh run list --workflow server-sync.yml` (son 100 çalışma, 7 Aralık 20.11'den beri):

| Olay | Sayı | Sonuç |
|---|---|---|
| pull_request | 69 | hepsi skipped (beklenen) |
| schedule (main) | 3 | 3 başarılı (örn. 48233896326, 9 Aralık 08.09 TSİ) |
| workflow_dispatch (main) | 25 | 23 başarılı, 1 başarısız, 1 iptal |

- En son başarılı main çalışması: 48254371950 (9 Aralık 10.43 TSİ). Bütün adımlar başarılı; `data` dalına "Server sync 48254371950" kaydı (cf117c4) yazıldı. Pakette `runs: 6`, `exported_at: 20261209T040205Z`, 136,8 MB açık / 2,0 MB sıkıştırılmış.
- Başarısız çalışma 48052832438 (8 Aralık 14.45 TSİ): düz 5 MB bayt kesimi paketi ortadan kesti (`JSONDecodeError ... char 4924376`). Kod yorumunda yazan düzeltme (sıkıştırılmış aktarım, boyut denetimi) sonradan geldi; bu çalışmadan sonraki bütün main çalışmaları (aşağıdaki iptal hariç) başarılı. İptal edilen 48065901128 (8 Aralık 16.02 TSİ) "Hazineye birleştir" adımında, yaklaşık 10 dakika sonra iptal edilmiş; iptalin nedeni kayıtlarda yazmıyor (elle iptal beklenir), veri bozulması yok: sonraki çalışma başarılı.
- Zamanlanmış tetikleme (`53 */2 * * *`) GitHub tarafından seyrek çalıştırılıyor: yaklaşık 36 saatte 3 çalışma (beklenen ~18). Sunucudaki bekçi bunu görüyor: `archive/server-status.json` içinde `github_schedule.status: gecikme`, `stale: ["Server sync"]`, `kicked: ["Server sync"]` yani bekçi çalışmayı elle (workflow_dispatch) tetikliyor. Eşitleme bu yüzden kesintisiz sürüyor; ama gecikme gerçek ve `server_runs` tablosuna giren paket sayısını (20) belirliyor.
- Sunucu tarafı sağlıklı: son sunucu çalışması `ok`, `failed: []`, 1155 haber öğesi, disk 70,9 GB boş.

**Gerekli düzeltme var mı?** Hayır; "skipping" bir hata değildir. İki isteğe bağlı iyileştirme (pilot boyunca uygulanmaz, karar editörün):

1. Kozmetik: PR kontrol listesinde "skipped" yerine açıklayıcı ad görünsün.
```diff
--- a/.github/workflows/server-sync.yml
+++ b/.github/workflows/server-sync.yml
@@ jobs:
   sync:
+    name: sync (yalnız main/zamanlanmış/elle; PR'da atlanır)
     if: github.event_name != 'pull_request'
--- a/.github/workflows/source-intake.yml
+++ b/.github/workflows/source-intake.yml
@@
   persist-memory:
+    name: persist-memory (yalnız main; PR'da atlanır)
     needs: intake
```
   Dikkat: iş adı değişince kontrol adı da değişir. Zorunlu kontroller `main` ruleset'inde tanımlıdır (`.github/rulesets/main-protection.json`, `docs/BRANCHING.md`); ada bağlı betik de vardır (`scripts/main_guard.py` `lint`, `tests`, `intake`, `gate` adlarına bakar; `sync`e bakmaz). İş adı değiştirilmeden önce ikisinde de arama yapılmalı.
2. Zamanlama gecikmesi için kod değişikliği gerekmiyor; bekçi zaten tetikliyor. Bekçiyi (`server-status.json: github_schedule`) pilot raporunda "gecikme sayısı" olarak raporlamak yeterli.

## 2. Geri yükleme sınaması

**Mekanizma (depoda var olan):**
- Canlı kopya: `data` dalı `archive/` klasörü (`research.duckdb` 65,8 MB, `consistency.duckdb` 37,5 MB, `tuik.duckdb` 31,2 MB, `gaps-registry.json`, `server-status.json`, `target-progress.json`, `TARGET_PROGRESS.md`, `analysis-queue.json`). Her dosya 90.000.000 baytın altında kalmak zorunda.
- Bağımsız yedek: `.github/workflows/backup.yml` + `scripts/backup_verify.py`. Haftalık (Pazar 05.41 TSİ) ve elle: data dalındaki arşivi tar+gpg (AES-256, `BACKUP_PASSPHRASE`) ile GitHub Releases'a yükler (son 8), sonra indirir, sha256 denetler, şifresini çözer, açar, manifest ile karşılaştırır.
- Kod tarafı: `app/memory_restore.py` önceki başarılı çalışmanın `research-memory` çıktısını geri yükler (CI içi sürekliliğin yolu).

**Neyi, nereden geri yükledim (hiçbir şey data dalına yazılmadı, sunucuya bağlanılmadı):**

| # | Kaynak | Hedef | Yöntem |
|---|---|---|---|
| A | `data` dalı anlık görüntüsü, commit `cf117c47b5f7` ("Server sync 48254371950", 9 Aralık 10.47 TSİ) ve önceki `d23fe01cf5f4` (8.14 TSİ) | kutuda geçici klasör (`restored/`, `prev/`) | `git show <commit>:archive/...` ile 8 dosya |
| B | Şifreli bağımsız yedek, sürüm `archive-20261207-0955` | kutuda indirildi (2,5 MB) | `gh release download`, `sha256sum -c`, gpg başlığı (AES-256) |
| C | Aynı mekanizma, yeni yedek `archive-20261209-0958` | GitHub Actions çalışması 48276278880 (elle tetiklendi) | indir, sha256, parola ile çöz, aç, `backup_verify.py verify` |

**Denetimler ve sonuç:**

| Denetim | Sonuç |
|---|---|
| A: 8 dosya boyut ve sha256 çıkarıldı; her dosyanın git blob özeti GitHub API ağaç kaydıyla karşılaştırıldı | 8/8 uyuşuyor |
| A: boyut sınırı (90 MB) | en büyük 65,8 MB, geçti |
| A: üç veritabanı salt okunur açıldı, 28 tablonun her satırı sonuna kadar okundu | 28 tablo, 1.062.836 satır, okuma hatası yok; sayılan satır = okunan satır |
| A: önceki anlık görüntüyle satır sayıları | hiçbir tablo azalmadı; yalnızca `server_runs` 19→20 ve `turkey_candidates` 328→333 arttı (arada bir eşitleme çalışması oldu) |
| A: JSON dosyaları | 3 dosya ayrıştırıldı (gaps-registry: 106 boşluk) |
| A: `backup_verify.py manifest` + `verify` (geri yüklenen kopya) | sorun yok: intake_versions 3049, intake_sightings 5616, knowledge_entries 4167, run_ledger 42, model_usage 903, indicator_observations 2716, analysis_queue 86, review_queue_listings 245 |
| B: sha256 | `agroengine-archive.tar.gz.gpg: OK`; paket gerçekten şifreli (düz gzip değil) |
| C: indir, sha256, çöz, aç, doğrula (CI) | başarılı; geri yüklenen tablo sayıları A ile aynı, `problems: []` |
| Regresyon (geri yüklenen veri üzerinde): `app.cross_verify` | 703 kayıt (doğrulandı 66, çelişkili 268, aktarım tutarlılığı 310, karşılaştırılamaz 59) = depodaki sayılarla aynı |
| Regresyon: `app.consistency run` | `consistency_checks` 318.289 ve `consistency_untested_cells` 8.054; depodaki dosyayla aynı |
| Regresyon: `app.target_progress record`, eşitlemenin çalıştığı kodla (78fea1c) | çıktı depodaki `target-progress.json` ile birebir aynı (0 fark) |
| Test paketi (`pytest`, tam, kutuda) | 933 geçti, 1 başarısız: `test_review_queue::test_api_failure_keeps_committed_data_archive` (bash adımı 127 koduyla çıkıyor: kutuda gereken komut/duckdb eksik; bilinen, bu işle ilgisiz yerel ortam eksiği) |

Regresyon yeniden hesapları geri yüklenen verinin **kopyasında** çalıştırıldı; data dalı ve sunucu değişmedi.

**Bulgu: güncel `main` koduyla aynı hesap farklı.** `target_progress record` güncel `main` (5a2ef96) koduyla çalıştırılınca "editör onaylı" 23 yerine 15 çıkıyor (`verified_records` 91 yerine 83). Veri aynı; fark eşitlemenin çalıştığı koddan (78fea1c) sonra gelen sayım değişikliğinden. Geri yükleme hatası değildir; sonraki eşitlemede rapor sayısının 23'ten 15'e inmesi beklenmeli.

**Sonuç: GEÇTİ** (data dalı anlık görüntüsü ve şifreli yedek zinciri). Gerçek geri yükleme için sunucu kimlik bilgisi gerekmedi. Yedek parolası (`BACKUP_PASSPHRASE`) yalnızca GitHub Secrets'ta olduğu için şifre çözme adımı kutuda değil, yedeğin kendi CI testinde (C) yapıldı.

## 3. Açık nokta: bağımsız yedek kapsamı eksik (öneri, uygulanmadı)

`backup.yml` yalnızca `research.duckdb` ve `gaps-registry.json` dosyalarını yedekler; `consistency.duckdb` (37,5 MB) ve `tuik.duckdb` (31,2 MB) yedekte yok, yani data dalı kaybolursa bunlar geri gelmez. `backup_verify.py` ayrıca `research.duckdb` içindeki 21 tablonun yalnızca 8'ini sayar (maliyet gözlemleri, bölgesel istatistikler, açık veri kayıtları, çapraz doğrulamalar gibi tablolar sayılmaz). Öneri (pilot sonrası, mevcut dosyalara dokunduğu için editör kararı gerekir; gerçek veride denendi: manifest ve doğrulama geçti, mevcut test geçti):

```diff
diff --git a/.github/workflows/backup.yml b/.github/workflows/backup.yml
index 1525d22..9bf4254 100644
--- a/.github/workflows/backup.yml
+++ b/.github/workflows/backup.yml
@@ -39,6 +39,7 @@ jobs:
         run: |
           mkdir -p backup
           cp data-branch/archive/research.duckdb backup/
+          for f in consistency.duckdb tuik.duckdb; do if [ -f "data-branch/archive/$f" ]; then cp "data-branch/archive/$f" backup/; fi; done
           if [ -f data-branch/archive/gaps-registry.json ]; then cp data-branch/archive/gaps-registry.json backup/; fi
           python scripts/backup_verify.py manifest backup
           tar -czf agroengine-archive.tar.gz -C backup .
diff --git a/scripts/backup_verify.py b/scripts/backup_verify.py
index a0a22a2..a5ce603 100644
--- a/scripts/backup_verify.py
+++ b/scripts/backup_verify.py
@@ -12,7 +12,8 @@ from pathlib import Path
 
 TABLES = ("intake_versions", "intake_sightings", "knowledge_entries", "run_ledger", "model_usage",
           "indicator_observations", "analysis_queue", "review_queue_listings")
-FILES = ("research.duckdb", "gaps-registry.json")
+FILES = ("research.duckdb", "consistency.duckdb", "tuik.duckdb", "gaps-registry.json")
+DB_FILES = ("research.duckdb", "consistency.duckdb", "tuik.duckdb")
 
 
 def sha256(path):
@@ -33,12 +34,28 @@ def counts(db_path):
         con.close()
 
 
+def all_counts(folder):
+    """Klasördeki her veritabanının bütün tablolarının satır sayısı (yedeğin tamlığı için)."""
+    import duckdb
+    out = {}
+    for name in DB_FILES:
+        if not (Path(folder) / name).exists():
+            continue
+        con = duckdb.connect(str(Path(folder) / name), read_only=True)
+        try:
+            out[name] = {t: con.execute(f'SELECT count(*) FROM "{t}"').fetchone()[0]
+                         for (t,) in con.execute("SHOW TABLES").fetchall()}
+        finally:
+            con.close()
+    return out
+
+
 def manifest(folder):
     folder = Path(folder)
     files = {name: sha256(folder / name) for name in FILES if (folder / name).exists()}
     if "research.duckdb" not in files:
         raise SystemExit("research.duckdb yok")
-    data = {"files": files, "tables": counts(folder / "research.duckdb")}
+    data = {"files": files, "tables": counts(folder / "research.duckdb"), "all_tables": all_counts(folder)}
     if (folder / "gaps-registry.json").exists():
         data["gaps"] = len(json.loads((folder / "gaps-registry.json").read_text()).get("gaps", []))
     (folder / "manifest.json").write_text(json.dumps(data, indent=2))
@@ -52,6 +69,9 @@ def verify(folder):
     problems = [f"{n}: özet tutmuyor" for n, h in expected["files"].items() if sha256(folder / n) != h]
     got = counts(folder / "research.duckdb")
     problems += [f"{t}: {got.get(t, 0)} < {n}" for t, n in expected["tables"].items() if got.get(t, 0) < n]
+    for db, tabs in expected.get("all_tables", {}).items():
+        now = all_counts(folder).get(db, {})
+        problems += [f"{db}/{t}: {now.get(t, 0)} < {n}" for t, n in tabs.items() if now.get(t, 0) < n]
     if expected["tables"].get("intake_versions", 0) == 0:
         problems.append("arşiv boş")
     print(json.dumps({"restored_tables": got, "problems": problems}, ensure_ascii=False))
```

## 4. Bir sonraki adımlar
- Pilot kabulünde 11 Aralık 13.50'den sonra aynı sınama bir kez daha, data dalının o günkü anlık görüntüsüyle tekrarlanır (komutlar yukarıdaki tabloda).
- Pazar 13 Aralık 05.41 TSİ'deki zamanlanmış `backup.yml` çalışması ilk kez zamanlanmış olarak sınanacak (şimdiye dek yalnızca elle ve PR'da çalıştı).

## 5. Eşitleme boşluğu 10.43–13.17 TSİ (9 Aralık 2026) ve bekçi eşiği

- 9 Aralık 10.43 ile 13.17 TSİ arasında sunucu eşitlemesi yapılmadı (yaklaşık 2 saat 34 dakika). Sağlık denetimi de 10.12'den beri çalışmadı. Bu bir **sunucu kesintisi değildir**: sunucu döngüleri sürdü; 12.17 TSİ çevrimi durumu ok.
- Neden: GitHub'ın zamanlanmış çalışmaları atladı. Sunucudaki bekçi 12.41 TSİ'de baktı (094110Z); eşitleme yaşı 1,9 sa (eşik 2 sa), sağlık denetimi yaşı 2,5 sa (eşik 3 sa) olduğundan gecikme saymadı ve tetiklemedi.
- Kapanış: 13.17 TSİ'de elle başlatılan eşitleme (çalışma 48279569429, data dalı eadc4bc) ve sağlık denetimi (çalışma 48279578466) başarılı oldu. 12.17 TSİ sunucu çevrimi arşive girdi (`server_runs` 20 → 21).
- 72 saatlik kanıtta bu aralık "eşitleme boşluğu" olarak işaretlenir; sunucunun kesintisizliğini kesmez.
- Önlem (editör onayı, 9 Aralık 2026): bekçi eşikleri sunucu eşitlemesi için 1,5 saate, sağlık denetimi için 2 saate indirildi (`app/schedule_limits.py`). 12.41 bakışı yeni eşiklerle gecikme sayılır; sınama `tests/test_github_watch.py`.
