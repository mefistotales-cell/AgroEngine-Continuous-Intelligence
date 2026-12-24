# Yapay zekâ ajanları için çalışma kuralları

Bu depoda çalışan her yapay zekâ ajanı (Claude, Codex vb.) bu kurallara uyar. Ayrıntı: `docs/BRANCHING.md`.

## Ana amaç (editör yönü, 24 Aralık 2026)

**Bulunanlardan yeni olanı bulmak, dünyanın nereye evrileceğini senaryolarla kurmak ve bulunanın sahada uygulanmasını sağlamak.** Denenmiş olanı bulup
anlatmak amaç değildir; denenmiş araştırma yeni fikrin malzemesi ve dayanağıdır. Her iş öğrenme defteriyle başlar (`app/ogrenme_defteri.py`) ve sonucunu oraya yazar; defter silinmez, birikir. Yol: senaryo ve ihtiyaç → hipotez → deneme → sonuç (tutan ya da tutmayan) →
yeni hipotez. Ayrıntı: `docs/AMAC.md`.

- Aşağıdaki **içerik** kuralları (7, 11, 12) bu amaca hizmet eder. Bu amaçla çelişen eski bir içerik kuralı ya da süzgeç yeni fikri durdurmaz: fikir
  "yayını yok", "Türkiye'de denenmemiş" ya da "benzer hazır yazı reddedildi" diye elenmez. Fikir "öneri", "hipotez" ya da "senaryo" diye etiketlenir; bulgu diye sunulmaz.
- **Güvenlik ve onay** kuralları (1–6, 8–10, 13) değişmez: birleştirme, sunucu, yayın ve üretim verisi editör onayına bağlıdır. İlaç, hormon ve GDO denemesi önerilmez.

## Kurallar

1. **Ayrı görev dalı.** Her ajan, her görev için güncel `main`'den kendi dalını açar: `ai/<ajan>/<kısa-görev>`. Ajan adları: `claude`, `codex`, `grok` (ör. `ai/claude/fuar-takvimi`, `ai/codex/gosterge-b`, `ai/grok/bekci-esik`). İki ajan aynı dalda çalışmaz. Başka bir ajanın açık dalına commit atılmaz; gerekirse o dalın PR'ına yorum yazılır.
2. **`main`'e doğrudan yükleme yok.** Değişiklik yalnızca PR ile gelir. PR küçük ve tek konuludur.
3. **Kontroller bitip geçmeden birleştirme yok.** `lint`, `tests`, `intake` ve `gate` kontrollerinin hepsi bitmiş ve yeşil olmalıdır; bekleyen (`pending`, `in_progress`) kontrol varken birleştirilmez. Dal koruması olmadığı için (`--required` boş döner) her kontrol tek tek okunur. Kırmızı PR birleştirilmez, düzeltilir. Birleştirmeyi yalnız editör (Mustafa) yapar.
4. **Force push ve dal silme.** `main` ve `data` dallarına force push yapılmaz, bu dallar silinmez. Birleşen görev dalı silinir.
5. **`data` dalı.** Yalnızca `source-intake` iş akışı yazar. Ajanlar `data` dalına commit atmaz, dosyalarını elle değiştirmez.
6. **Otomatik yayın kapalı.** `publish_enabled` hiçbir yerde `true` yapılmaz. `tarimdapusula-brecete` deposuna, Cloudflare'a ve siteye yazan kod eklenmez. Her içerik editör onayından geçer. Tek istisna yayın köprüsüdür (`app/yayin_koprusu.py`, editör kararı, 23 Aralık 2026): panelde onaylanan yazıyı site deposuna yalnız **taslak istek** olarak gönderir; `main`'e yazmaz, birleştirmez, varsayılanı kapalıdır (`docs/PUBLISH_BRIDGE.md`).
7. **Kaynaksız sayı yok.** Karşılaştırma, gösterge ve fuar tarihi kaynağıyla girilir; kaynak yoksa alan boş bırakılır.
8. **Yeni yapılandırma dosyası** şemasıyla birlikte gelir (`config/schemas/`, `tests/test_config_schemas.py`).
9. **Belgeler güncel tutulur.** Her PR `MODULES.md`'yi ve gerekiyorsa `ROADMAP.md`'yi günceller.
10. **Pilot dondurması.** Mevcut iş akışı dosyaları (`.github/workflows/`) pilot bitene kadar, **14 Aralık 2026 13.50 TSİ**'ye kadar değiştirilmez (editör onayı, 13 Aralık 2026: bu pilotta istisna yok). Yeni zamanlanmış iş gerekiyorsa ayrı, yeni dosyada olur. İş akışını elle başlatmak dosyayı değiştirmez ama arşive yazabilir; editöre haber verilir.
    - **Kapsam.** Dondurma yalnız `.github/workflows/` dosyalarını kapsar. Sunucu döngüsü (`scripts/server/cycle.sh`) kapsam dışıdır: değişikliği CI yeşil olunca ve editör onayıyla birleşir; sunucuya dağıtım, sürmekte olan döngü bittikten sonra yapılır.
    - **Yedek istisnası (sonraki dondurmalar).** Bu pilottan sonraki her dondurmada yedek iş akışı (`backup.yml`) dondurma dışındadır: yedek kapsamındaki açık, dondurma bitmeden editör onayıyla kapatılabilir.
    - **Dondurma bitince ilk işler (14 Aralık 2026 13.50 TSİ sonrası, sırayla).** (1) Yedek kapsamına `tuik.duckdb` ve consistency veritabanı eklenir. (2) Dondurma sonrasına bırakılan PR'lar (#357 FAOSTAT haftalık, #374 NASA POWER eski ek temizliği) birleştirilir. (3) `cycle.sh` adım başına süre ve bellek kaydı eklenir.
11. **Yeni fikir, uygulanabilir biçimde; yayımlanacak yazı bilimsel makaledir (editör yönü, 22 ve 24 Aralık 2026).** Panele giden makale soru sormaz ve soru başlığı taşımaz: yöntemi, bulguları ve tartışmayı kaynak numarasıyla anlatır, konuları birbirine bağlar. Türkiye bölümü yöntemin Türkiye'de uygulanması hâlinde ne olacağını ve nasıl gelişeceğini anlatır. Kaynak, kanıt ya da veri yokluğu, ek araştırma ihtiyacı ve yazının nasıl hazırlandığı makalede geçmez; bilinmeyen nokta yazılmaz, atlanır (`app/makale.py`). Kaynak ve denetim notu yazıda değil, editörün doğrulama notunda durur. İç karar notu ve öneri kartı altı soruya cevap vermeyi sürdürür: hangi sorunu ve hangi nedeni çözüyor, Türkiye'de neden uygulanmıyor, çiftçiye ne kazandırır, hangi kurumlar sorumlu, Türkiye'nin hangi bölgesinde, nasıl denenir, başarısız olma ihtimali nedir. Kanıt yoksa soru atlanmaz; "kanıt gerekli" yazılır ve gereken bilgi belirtilir (`app/comparison/decision.py`).
12. **Nedenden yeni çözüme (editör yönü, 22 ve 24 Aralık 2026).** Çözüm yalnız bilineni aktarmaz; bilinen parçalardan yeni birleşim kurar ve nasıl deneneceğini söyler. Araştırma "biberin girdisi kaç TL" sorusuyla değil, "biber neden para etmiyor, neden pahalıya satılıyor, bunu ne çözer" sorusuyla başlar (`config/sorunlar.json`). Sistemin amacı `docs/AMAC.md` belgesindedir; yeni modül bu amaca hizmet eder. Maliyet verisi kaydedilir ama hedef, zorunlu soru ya da öneri engeli değildir; yüksek maliyet, çözülecek bir sorundur.
13. **Borsa ve hal fiyatı bu depoda tutulmaz (editör kararı, 22 Aralık 2026).** Ticaret borsası ve hal fiyatlarının kodu, verisi ve belgesi Çukurova Defteri deposundadır (`tarimdapusula-brecete`, `yayin/veri/`). AgroEngine'e borsa ya da hal bülteni okuyan kod, fiyat dosyası ya da görev eklenmez. Araştırma TÜİK'in ulusal üretici fiyatını kullanır; borsaların haber ve rapor sayfaları kaynak olarak okunabilir.
