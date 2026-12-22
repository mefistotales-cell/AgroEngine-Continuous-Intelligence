# Yapay zekâ ajanları için çalışma kuralları

Bu depoda çalışan her yapay zekâ ajanı (Claude, Codex vb.) bu kurallara uyar. Ayrıntı: `docs/BRANCHING.md`.

1. **Ayrı görev dalı.** Her ajan, her görev için güncel `main`'den kendi dalını açar: `ai/<ajan>/<kısa-görev>`. Ajan adları: `claude`, `codex`, `grok` (ör. `ai/claude/fuar-takvimi`, `ai/codex/gosterge-b`, `ai/grok/bekci-esik`). İki ajan aynı dalda çalışmaz. Başka bir ajanın açık dalına commit atılmaz; gerekirse o dalın PR'ına yorum yazılır.
2. **`main`'e doğrudan yükleme yok.** Değişiklik yalnızca PR ile gelir. PR küçük ve tek konuludur.
3. **Kontroller bitip geçmeden birleştirme yok.** `lint`, `tests`, `intake` ve `gate` kontrollerinin hepsi bitmiş ve yeşil olmalıdır; bekleyen (`pending`, `in_progress`) kontrol varken birleştirilmez. Dal koruması olmadığı için (`--required` boş döner) her kontrol tek tek okunur. Kırmızı PR birleştirilmez, düzeltilir. Birleştirmeyi yalnız editör (Mustafa) yapar.
4. **Force push ve dal silme.** `main` ve `data` dallarına force push yapılmaz, bu dallar silinmez. Birleşen görev dalı silinir.
5. **`data` dalı.** Yalnızca `source-intake` iş akışı yazar. Ajanlar `data` dalına commit atmaz, dosyalarını elle değiştirmez.
6. **Otomatik yayın kapalı.** `publish_enabled` hiçbir yerde `true` yapılmaz. `tarimdapusula-brecete` deposuna, Cloudflare'a ve siteye yazan kod eklenmez. Her içerik editör onayından geçer.
7. **Kaynaksız sayı yok.** Karşılaştırma, gösterge ve fuar tarihi kaynağıyla girilir; kaynak yoksa alan boş bırakılır.
8. **Yeni yapılandırma dosyası** şemasıyla birlikte gelir (`config/schemas/`, `tests/test_config_schemas.py`).
9. **Belgeler güncel tutulur.** Her PR `MODULES.md`'yi ve gerekiyorsa `ROADMAP.md`'yi günceller.
10. **Pilot dondurması.** Mevcut iş akışı dosyaları (`.github/workflows/`) pilot bitene kadar, **14 Aralık 2026 13.50 TSİ**'ye kadar değiştirilmez (editör onayı, 13 Aralık 2026: bu pilotta istisna yok). Yeni zamanlanmış iş gerekiyorsa ayrı, yeni dosyada olur. İş akışını elle başlatmak dosyayı değiştirmez ama arşive yazabilir; editöre haber verilir.
    - **Kapsam.** Dondurma yalnız `.github/workflows/` dosyalarını kapsar. Sunucu döngüsü (`scripts/server/cycle.sh`) kapsam dışıdır: değişikliği CI yeşil olunca ve editör onayıyla birleşir; sunucuya dağıtım, sürmekte olan döngü bittikten sonra yapılır.
    - **Yedek istisnası (sonraki dondurmalar).** Bu pilottan sonraki her dondurmada yedek iş akışı (`backup.yml`) dondurma dışındadır: yedek kapsamındaki açık, dondurma bitmeden editör onayıyla kapatılabilir.
    - **Dondurma bitince ilk işler (14 Aralık 2026 13.50 TSİ sonrası, sırayla).** (1) Yedek kapsamına `tuik.duckdb` ve consistency veritabanı eklenir. (2) Dondurma sonrasına bırakılan PR'lar (#357 FAOSTAT haftalık, #374 NASA POWER eski ek temizliği) birleştirilir. (3) `cycle.sh` adım başına süre ve bellek kaydı eklenir.
11. **Karar destek, haber değil.** Her öneri ve taslak altı soruya cevap verir: hangi sorunu ve hangi nedeni çözüyor, Türkiye'de neden uygulanmıyor, çiftçiye ne kazandırır, hangi kurumlar sorumlu, Çukurova'da nasıl denenir, başarısız olma ihtimali nedir. Kanıt yoksa soru atlanmaz; "kanıt gerekli" yazılır ve gereken bilgi belirtilir (`app/comparison/decision.py`).
12. **İşimiz nedenler ve çözümler (editör yönü, 22 Aralık 2026).** Araştırma "biberin girdisi kaç TL" sorusuyla değil, "biber neden para etmiyor, neden pahalıya satılıyor, bunu ne çözer" sorusuyla başlar (`config/sorunlar.json`). Sistemin amacı `docs/AMAC.md` belgesindedir; yeni modül bu amaca hizmet eder. Maliyet verisi kaydedilir ama hedef, zorunlu soru ya da öneri engeli değildir; yüksek maliyet, çözülecek bir sorundur.
