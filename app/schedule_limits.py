"""Çalışma düzeni eşikleri tek yerde (sunucu döngüsü ve GitHub iş akışları).

Sunucu kesintisizliği ile GitHub zamanlayıcısı ayrı şeylerdir; burada yalnızca eşikler ortaktır.
"""

CYCLE_H = 4  # agroengine-cycle.timer aralığı
GAP_OK_H = 5  # iki sunucu döngüsü arasında kabul edilen en uzun boşluk (döngü + 1 sa pay)
MAX_SERVER_SILENCE_H = 2 * CYCLE_H + 1  # sağlık kontrolü: bir döngü kaçırma payıyla 9 sa
UPTIME_TARGETS_H = (72, 168)  # ara hedef ve pilot hedefi

# Bekçi (app/github_watch.py): iş akışı başına son başarılı üretim çalışmasının en büyük yaşı
GITHUB_LIMITS_H = {"Source intake and category validation": GAP_OK_H, "Server sync": 3, "Health check": 3}
