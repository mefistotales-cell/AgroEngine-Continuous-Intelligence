# Yapay zekâ ajanları için çalışma kuralları

Bu depoda çalışan her yapay zekâ ajanı (Claude, Codex vb.) bu kurallara uyar. Ayrıntı: `docs/BRANCHING.md`.

1. **Ayrı görev dalı.** Her ajan, her görev için güncel `main`'den kendi dalını açar: `ai/<ajan>/<kısa-görev>` (ör. `ai/claude/fuar-takvimi`, `ai/codex/gosterge-b`). İki ajan aynı dalda çalışmaz. Başka bir ajanın açık dalına commit atılmaz; gerekirse o dalın PR'ına yorum yazılır.
2. **`main`'e doğrudan yükleme yok.** Değişiklik yalnızca PR ile gelir. PR küçük ve tek konuludur.
3. **Testler geçmeden birleştirme yok.** `lint`, `tests` ve `intake` kontrolleri yeşil olmalıdır. Kırmızı PR birleştirilmez, düzeltilir.
4. **Force push ve dal silme.** `main` ve `data` dallarına force push yapılmaz, bu dallar silinmez. Birleşen görev dalı silinir.
5. **`data` dalı.** Yalnızca `source-intake` iş akışı yazar. Ajanlar `data` dalına commit atmaz, dosyalarını elle değiştirmez.
6. **Otomatik yayın kapalı.** `publish_enabled` hiçbir yerde `true` yapılmaz. `tarimdapusula-brecete` deposuna, Cloudflare'a ve siteye yazan kod eklenmez. Her içerik editör onayından geçer.
7. **Kaynaksız sayı yok.** Karşılaştırma, gösterge ve fuar tarihi kaynağıyla girilir; kaynak yoksa alan boş bırakılır.
8. **Yeni yapılandırma dosyası** şemasıyla birlikte gelir (`config/schemas/`, `tests/test_config_schemas.py`).
9. **Belgeler güncel tutulur.** Her PR `MODULES.md`'yi ve gerekiyorsa `ROADMAP.md`'yi günceller.
10. **Karar destek, haber değil.** Her öneri ve taslak altı soruya cevap verir: Türkiye'de neden uygulanmıyor, çiftçiye ne kazandırır, yatırım maliyeti nedir, hangi kurumlar sorumlu, Çukurova'da nasıl denenir, başarısız olma ihtimali nedir. Kanıt yoksa soru atlanmaz; "kanıt gerekli" yazılır ve gereken bilgi belirtilir (`app/comparison/decision.py`).
