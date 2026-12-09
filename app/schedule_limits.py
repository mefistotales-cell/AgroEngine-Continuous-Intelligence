"""Çalışma düzeni eşikleri tek yerde (sunucu döngüsü ve GitHub iş akışları).

Sunucu kesintisizliği ile GitHub zamanlayıcısı ayrı şeylerdir; burada yalnızca eşikler ortaktır.
"""

CYCLE_H = 4  # agroengine-cycle.timer aralığı
GAP_OK_H = 5  # iki sunucu döngüsü arasında kabul edilen en uzun boşluk (döngü + 1 sa pay)
MAX_SERVER_SILENCE_H = 2 * CYCLE_H + 1  # sağlık kontrolü: bir döngü kaçırma payıyla 9 sa
UPTIME_TARGETS_H = (72, 168)  # ara hedef ve pilot hedefi

# Bekçi (app/github_watch.py): son başarılı üretim çalışmasının en büyük yaşı (saat).
# Karşılaştırma `>=`: yaş tam eşiğe eşitse gecikmedir. Bekçi her saat :41'de bakar; `>`
# eşitliği bir sonraki saate bırakır.
# Server sync 2 saatte bir (:53) planlanır. Eşik 2 sa iken kaçan tur sonraki :41'de
# (yaş yaklaşık 2,8 sa) yakalanır; eşitleme en geç yaklaşık 3 saatte bir başlar.
# Eski 3 saatlik eşik bu 2,8 saati taze sayıp tetiklemeyi yaklaşık 4. saate itiyordu.
# Health check saatliktir (:47); eşik 3 sa kalır. Sağlıklı turda yaş yaklaşık 1 saattir,
# bekçi normal tura karışmaz. Zamanlayıcı durursa tetikleme yaklaşık 4. saatte olur.
# Ayrıntı: docs/SERVER_SERVICES.md.
# 9 Aralık 2026 (editör onayı): 10.43–13.17 TSİ eşitleme boşluğu. Bekçi 12.41'de baktı; eşitleme yaşı 1,9 sa
# (eşik 2) ve sağlık denetimi yaşı 2,5 sa (eşik 3) olduğundan gecikme saymadı. Eşikler daraltıldı:
# eşitleme 1,5 sa, sağlık denetimi 2 sa. Bekçi saatte bir baktığı için en kötü boşluk yaklaşık 2,5 sa olur.
GITHUB_LIMITS_H = {"Source intake and category validation": GAP_OK_H, "Server sync": 1.5, "Health check": 2}

# Sağlık uyarısı eşikleri (scripts/health_check.py). Tetikleme eşiği (yukarıda) ile uyarı eşiği ayrıdır.
# GitHub zamanlayıcısı işlerin çoğunu atladığı için (8–9 Aralık 2026: 13 eşitlemenin 2'si zamanlayıcıdan)
# bekçinin tetiklemesi olağan düzendir; 1,5 sa eşiğiyle sağlıklı günde de her 2 saatte bir gecikme görünür.
# Bekçi işi başlattıysa ve yaş uyarı eşiğinin altındaysa uyarı açılmaz. Tetikleme yapılamadıysa
# (anahtar yok, tetikleme hatası, önceki tetikleme işe yaramadı) eşikten bağımsız uyarı açılır.
# Eşitleme 3 sa: eşik 2 sa iken yazılan "eşitleme en geç yaklaşık 3 saatte bir" hedefi. Sağlık 3 sa: #224 öncesi
# onaylı eşik. Kaynak okuma: tetikleme eşiğiyle aynı (davranış değişmez).
GITHUB_ALARM_H = {"Source intake and category validation": GAP_OK_H, "Server sync": 3, "Health check": 3}
