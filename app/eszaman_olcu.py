"""Eşzamanlılık ölçümü: zaman ağırlıklı ortalama, tepe, boş slot ve kuyruk beklemesi.

Sayı üretilmez. Örnek yoksa alan `olculemedi` kalır.
"""
from __future__ import annotations

V2_KATMAN = "Ortak orchestrator"


def agirlikli(ornekler):
    """ornekler: (t, calisan, sinir, kuyruk_bekleyen)."""
    bos = {"calisan_ort": "olculemedi", "calisan_tepe": "olculemedi", "bos_slot_yuzde": "olculemedi",
           "kuyruk_bekleme_sn": "olculemedi", "sure_sn": 0, "ornek": len(ornekler)}
    if len(ornekler) < 2:
        return bos
    toplam_t = toplam_c = toplam_bos = toplam_slot = toplam_kuyruk = 0.0
    tepe = 0
    for (t0, c0, s0, k0), (t1, _, _, _) in zip(ornekler, ornekler[1:]):
        dt = t1 - t0
        if dt <= 0:
            continue
        toplam_t += dt
        toplam_c += c0 * dt
        slot = s0 if isinstance(s0, (int, float)) else 0
        toplam_slot += slot * dt
        toplam_bos += max(0, slot - c0) * dt
        toplam_kuyruk += (k0 or 0) * dt
        tepe = max(tepe, c0)
    if toplam_t <= 0:
        return bos
    return {
        "calisan_ort": round(toplam_c / toplam_t, 3),
        "calisan_tepe": tepe,
        "bos_slot_yuzde": round(100 * toplam_bos / toplam_slot, 2) if toplam_slot else "olculemedi",
        "kuyruk_bekleme_sn": round(toplam_kuyruk, 3),
        "sure_sn": round(toplam_t, 3),
        "ornek": len(ornekler),
    }


def verim(tamam, sure_sn):
    if not sure_sn or sure_sn <= 0:
        return "olculemedi"
    return round(tamam / (sure_sn / 3600), 1)


def benzet(gorevler, esz, *, sure_sn, adim_sn, artir_her_sn, sure_gorev_sn):
    """Aynı görev listesinde sınır ve kilit kuralını sanal zamanda koşturur.

    `gorevler` öğesi: ad, motor, kilitler. Her görev bir kez koşar.
    """
    from app.stres_yurutucu import adaylar, dolu_kilitler, kapasite_ayarla

    t = 0.0
    sinir = esz["hafif_bas"]
    neden = "baslangic"
    calisan = {}
    durum = {g["ad"]: {"calisiyor": False, "askida": False, "sonraki": 0.0} for g in gorevler}
    ornek = []
    tamam = 0
    son_artir = -artir_her_sn
    tavan = esz.get("motor_tavan") or esz["hafif_max"]
    while t < sure_sn:
        for ad, bit in list(calisan.items()):
            if bit <= t:
                del calisan[ad]
                durum[ad]["calisiyor"] = False
                durum[ad]["sonraki"] = sure_sn + 1
                tamam += 1
        sayac = {}
        for ad in calisan:
            g = next(x for x in gorevler if x["ad"] == ad)
            for k in g.get("kilitler") or []:
                sayac[k] = sayac.get(k, 0) + 1
        kilitli = dolu_kilitler(sayac, esz.get("agir_max", 4))
        if t - son_artir >= artir_her_sn:
            hazir = len(adaylar(gorevler, durum, kilitli, t, []))
            sinir, neden = kapasite_ayarla(sinir, 0, 50, esz, hazir)
            son_artir = t
        motor_say = {}
        for ad in calisan:
            m = next(x["motor"] for x in gorevler if x["ad"] == ad)
            motor_say[m] = motor_say.get(m, 0) + 1
        for ad in adaylar(gorevler, durum, kilitli, t, []):
            if len(calisan) >= sinir:
                break
            g = next(x for x in gorevler if x["ad"] == ad)
            if motor_say.get(g["motor"], 0) >= tavan:
                continue
            if set(g.get("kilitler") or []) & kilitli:
                continue
            calisan[ad] = t + sure_gorev_sn
            durum[ad]["calisiyor"] = True
            motor_say[g["motor"]] = motor_say.get(g["motor"], 0) + 1
            for k in g.get("kilitler") or []:
                sayac[k] = sayac.get(k, 0) + 1
            kilitli = dolu_kilitler(sayac, esz.get("agir_max", 4))
        bekleyen = len(adaylar(gorevler, durum, kilitli, t, []))
        ornek.append((t, len(calisan), sinir, bekleyen))
        t = round(t + adim_sn, 6)
    ornek.append((sure_sn, len(calisan), sinir, 0))
    ozet = agirlikli(ornek)
    ozet["tamam"] = tamam
    ozet["verim_saat"] = verim(tamam, sure_sn)
    ozet["son_sinir"] = sinir
    ozet["neden"] = neden
    return ozet


def karsilastir_kilit_deseni():
    """Önceki: her görev `db` yazar kilidinde, sınır dakikada bir artar.
    Sonraki: okuyucular `db_oku`, sınır 5 saniyede ve `artir_adim` kadar artar, motor tavanı var.
    """
    motorlar = (
        "ortak_muhakeme", "agtech_arastirma", "hayvancilik_arastirmasi",
        "ekonomik_veri", "bolgesel_urun_takvimleri",
    )
    once_gorev = []
    sonra_gorev = []
    for m in motorlar:
        for i, kilit in enumerate(("db", "db", "db")):
            once_gorev.append({"ad": f"{m}-{i}", "motor": m, "motorlar": [m], "kilitler": ["db"]})
        sonra_gorev.append({"ad": f"{m}-yazar", "motor": m, "motorlar": [m], "kilitler": ["db"]})
        sonra_gorev.append({"ad": f"{m}-oku-0", "motor": m, "motorlar": [m], "kilitler": ["db_oku"]})
        sonra_gorev.append({"ad": f"{m}-oku-1", "motor": m, "motorlar": [m], "kilitler": ["db_oku"]})
    taban = {"hafif_bas": 4, "hafif_min": 2, "hafif_max": 20, "agir_max": 4, "cpu_bos_artir_pct": 15}
    once = benzet(once_gorev, {**taban, "artir_adim": 1}, sure_sn=6, adim_sn=0.05,
                  artir_her_sn=60, sure_gorev_sn=1.0)
    sonra = benzet(sonra_gorev, {**taban, "artir_adim": 4, "motor_tavan": 4}, sure_sn=6, adim_sn=0.05,
                   artir_her_sn=5, sure_gorev_sn=1.0)
    return {"once": once, "sonra": sonra, "yuk": "5 motor x 3 gorev, gorev suresi 1 sn, pencere 6 sn"}
