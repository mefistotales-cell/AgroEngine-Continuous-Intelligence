# Madde 10: Aday kayıtların dürüst ölçümü (9 Aralık 2026)

Talimat: "Bilimsel kalite ve hedefler için uygulama talimatı (9 Aralık 2026)", madde 10.
Komut: `python -m app.target_progress audit` (hazineye yazmaz; arşivin kopyası salt okunur açılır).

## 1. "9.114 aday kayıt" nereden geliyor

- **Dosya:** `data` dalı, `archive/TARGET_PROGRESS.md` ve `archive/target-progress.json`, satır
  "Durumlara göre kayıtlar: aday 9114, künye 87, doğrulandı 68, editör onaylı 23".
- **Commit'ler:** `a991267` (2026-12-09 02:45 UTC, 05:45 TSİ) ve `5e5cb95` (04:21 UTC, 07:21 TSİ).
  Sonraki `d23fe01` (05:14 UTC, 08:14 TSİ) commit'inde sayı 9179 oldu (bilgi kayıtları 3529 → 3594).
- **Kod:** `app/target_progress.py` → `measure(db)["status_counts"]["aday"]`. Tablo dökümü (`by_table`):

| Tablo | Aday |
|---|---|
| knowledge_entries (en son sürüm, durumu aday) | 3529 |
| indicator_verifications (doğrulanmamış, tekil ölçü) | 3 |
| indicator_observations | 2716 |
| cost_observations (reddedilen ve onaylı hariç) | 2538 |
| turkey_candidates | 328 |
| **Toplam** | **9114** |

- **Yeniden üretim:** `git show a991267:archive/research.duckdb > /tmp/r.duckdb` (SHA-256 `6eec1271…a623b`) ve
  `measure()` → `aday 9114`. Yeni `candidates()` aynı kurallarla kayıtları tek tek listeler; sayı rapordakinden
  farklıysa komut durur.

`knowledge_entries` içindeki 3529 aday kaydın türleri: haber (`development`, intake) 2725, kaynak güvenilirliği
ölçümü (`source_reliability`, sistem) 598, kurumsal eksik (`institutional_gap`, sistem) 104, öneri sonucu
(`recommendation_outcome`, sistem) 97, elle girilen araştırma künyesi 5.

## 2. Denetim yöntemi

Her kayıt dört denetimden geçer. "Denetlenmedi" ve "denetlenemedi" **geçti sayılmaz**.

1. **Köken:** Sistemin kendi ürettiği kayıt (kaynak güvenilirliği, kurumsal eksik, öneri sonucu; `origin = system`)
   motor çıktısıdır, bağımsız kanıt değildir: kalır.
2. **Mükerrerlik:** Aynı bilgi bir kez sayılır. Anahtar: haberde normalize başlık ya da adres; sayıda ölçü, konu,
   bölge, dönem, değer ve birim; maliyette ürün, etiket, bölge, dönem, değer ve birim; arama sonucunda adres.
   Grubun temsilcisi önce dış kaynaklı, sonra erişim ve içerik denetiminden geçen kayıttır. Örnek: FAOSTAT'ın
   TÜİK'ten aktardığı Türkiye üretim sayısı ile TÜİK portalındaki aynı sayı tek kayıttır.
3. **Kaynağa erişim (ağ):** robots.txt kapısı (`app/robots_gate.py`), TLS doğrulaması açık (`app/tls.py`), alan
   adı başına istekler arası 1,5 sn. "Robots izin vermedi" ve "erişilemedi" ayrı sayılır.
4. **İçerik uyumu:** Haber ve arama sonucu: başlığın (4+ harfli) sözcüklerinin en az %80'i sayfada. USDA CSV:
   aynı satırda değer ve dönem. FAOSTAT: toplu dosyada (`Production_Crops_Livestock_E_All_Data_(Normalized).zip`)
   aynı alan/ürün/öğe/yıl satırında aynı değer. PDF: değer belgede geçiyor (satır/etiket eşleşmesi editörde).
   Araştırma künyesi: bulgudaki sayılar belgede. TÜİK veri portalı dinamik sayfadır, ham tablo depoda yok:
   "denetlenemedi".

## 3. Sonuç (arşiv `a991267`, 9 Aralık 2026 09.22 TSİ, tam liste, örneklem değil)

Komut:
```
python -m app.target_progress audit --archive /tmp/r.duckdb --network --cache net_cache.json \
    --out net.json --records net_records.jsonl --markdown net.md
```
2973 adres (270 alan adı) denetlendi.

**Toplam aday 9114 | geçti 7049 | kaldı 2065**

İlk kalma nedeni (her kayıt bir kez, denetim sırasına göre):

| Neden | Kayıt |
|---|---|
| Köken: motor çıktısı | 799 |
| Mükerrer | 596 |
| Erişilemedi | 290 |
| robots.txt izin vermedi | 188 |
| İçerik denetlenemedi: TÜİK dinamik portal, ham tablo depoda yok | 163 |
| İçerik: başlık sayfada bulunamadı | 25 |
| İçerik: değer kaynakta bulunamadı | 3 |
| İçerik denetlenemedi: bulguda sayı yok | 1 |
| **Toplam kalan** | **2065** |

Denetim bazında (bir kayıt birden çok denetimde kalabilir): mükerrer 667; erişilemedi 308; robots izin vermedi 213;
TÜİK portalı denetlenemedi 569 (406'sı FAOSTAT'taki aynı sayının mükerreri olduğu için ilk nedeni mükerrerlik).

Tablo bazında (toplam / geçti): knowledge_entries 3529 / 2279; indicator_verifications 3 / 0 (TEPGE PDF'i, robots
izin vermedi); indicator_observations 2716 / 2143 (FAOSTAT toplu dosyası); cost_observations 2538 / 2484;
turkey_candidates 328 / 143.

İçerik uyumunda geçenlerin yöntemi: başlık sayfada 2549; CSV satırında dönem ve değer 2405; FAOSTAT toplu dosyasında
aynı değer 2143; değer PDF'te geçiyor 86; bulgudaki sayılar belgede 3.

**Hedefe etkisi:** Kalan 2065 kayıt 5.000 hedefine eklenmez. Geçen 7049 kayıt 5.000 hedefi için **üst sınırdır**,
kendiliğinden sayılmaz: geçenlerin 2549'u haber başlığıdır (haberin var olduğunu gösterir, kanıt değeri ayrı),
2405'i ABD maliyet tablosu satırıdır, 2143'ü FAOSTAT satırıdır (Türkiye dışı ülkeler dahil). Hangilerinin
"araştırma ve kanıt kaydı" sayılacağı editör kararıdır (aşağıda).

Erişim sonuçları 9 Aralık sabahının durumudur; "erişilemedi" geçici olabilir. Önbellek dosyası silinip komut
yeniden çalıştırılırsa yeniden denenir.

## 4. "~700 editör onaylı" tahmininin katı G3 ile yeniden hesabı

**Eski tahmin:** Kaynağı depoda yok (sohbetteki hız tahmini; yöntemi yazılmamış). Bu yüzden karşılaştırma değil,
yeni hesap yapıldı.

**Katı G3 kuralı (#204, `app/cause_evidence.assess`):** aynı ölçünün farklı kökenden en az iki bağımsız K1'i;
verinin kendi kökeni (Türkiye için TÜİK), öngörü ve haber sayılmaz; K2 ve K3 bağımsızlık eklemez.

**Ölçüm (arşiv `a991267`):**
- Çapraz doğrulamada eski kuralla "doğrulandı" 66 kayıt; hepsinin kökeni "TÜİK + USDA FAS (ataşe tahmini)".
  TÜİK verinin kendi kökeni olduğu için katı G3'te geriye tek K1 (USDA FAS) kalıyor: **katı G3 = 0**.
- #204'teki gerçek 10 neden grubunun hiçbiri G3 değil (#204 PR gövdesi).
- Bugün editör onaylı kayıt: **23** (`status_counts`, `a991267` ve `d23fe01`).
- Editör onaylı sayının geçmişi (`data` dalı, `target-progress.json`): 9 (8 Aralık 04.34 UTC) → 15 → 18 → 23
  (8 Aralık 14.05 UTC) → 23 (9 Aralık 05.14 UTC). Bir günlük geçmiş, hız çıkarmaya yetmez.
- B türü taslak: son 7 günde editör onaylı 7 (`TARGET_PROGRESS.md`).

**Yeni hesap (7 Ocak 2027'ye 29 gün):**

| Bileşen | Sayı | Dayanak |
|---|---|---|
| Bugün editör onaylı | 23 | arşiv |
| Katı G3'le doğrulanmış (editörün "doğrulandı" diye onaylayabileceği sayısal kayıt) | 0 | çapraz doğrulama 66 → 0 |
| Ölçülen taslak hızıyla (7/hafta × 29 gün) | 29 | haftalık taslak ölçümü |
| **K2 hariç tahmin** | **52** | 23 + 0 + 29 |
| #205'teki zirai don K2 adayları (editör tek tek/grup grup kabul ederse; doğrulanmış sayılmaz) | en çok 722 | #203/#205 |
| **K2 kabulleri sayılırsa üst sınır** | **774** | 52 + 722 |

Sonuç: Katı G3 ile ~700'e yalnız editörün #205'teki K2 adaylarını büyük ölçüde kabul etmesi ve bu kabullerin
"editör onaylı kayıt" sayılmasıyla yaklaşılır. K2 kabulleri sayılmazsa ölçülen hızla tahmin 52'dir. Sayı zorlanmadı.

## 5. Editör kararı gereken noktalar

1. **5.000 hedefinin kapsamı:** Denetimden geçen 7049 kaydın hangi türleri sayılsın? (haber başlığı 2549, ABD
   maliyet satırı 2405, FAOSTAT satırı 2143 — Türkiye dışı ülkeler dahil).
2. **A2 (300 hedefi) ile katı G3:** 66 "doğrulandı" kaydı (TÜİK + USDA FAS) katı G3'te 0 oluyor. Katı G3 A2
   hedefine de uygulanacak mı? USDA FAS ataşe tahmini "öngörü" sayılacak mı?
3. **700 hedefinde K2:** #205'te kabul edilen don K2 kayıtları "editör onaylı kayıt" sayılacak mı?
4. **TÜİK portal kayıtları (569):** Ham tablo depoda olmadığı için içerik denetlenemiyor. Editörün indirdiği
   dosyaların depoya (ya da SHA ile bir sürüme) konması gerekiyor mu?
5. **robots izin vermeyen kaynaklar (213):** TEPGE PDF'lerinin bir kısmı dahil; editör elle denetleyebilir.
