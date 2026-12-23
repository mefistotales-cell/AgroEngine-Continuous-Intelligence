"""Olgunluk karnesi: çalışan prototip ürün olmaya ne kadar yakın? (editör isteği, 23 Aralık 2026)

Her döngüde dört eksik ölçülür. Tahmin yoktur; ölçülemeyen alan None kalır ve "ölçülemedi" diye görünür.

  kararlilik : son 7 ve 30 günde hatasız biten döngünün payı (hedef %99, docs/PILOT_30_GUN.md), en son hatasız geçen süre ve en çok
               düşen adımlar. Yayın kurulumu için duran süre döngü sayılmaz, `en_uzun_ara_saat` onu ayrıca gösterir.
  kalite     : son 7 günde yazılan yazıların kaçı kod denetiminde notsuz: çıkarılan cümle, üslup notu, editör notu yok. En sık notlar ve
               editörün paneldeki son kararları (onay, düzeltme, ret) ayrıca durur. Notsuz yazı onaylanmış yazı demek değildir.
  saha       : config/saha_denemeleri.json içindeki gerçek denemeler (app/saha_denemesi.py).
  yayin      : onaylanan yazı ile bekleyen yazı. Sistem siteye yazmaz; yayımlanan sayısını bilmez.

Yazının metni ve başlığı rapora girmez. Yapay zekâ ve ağ yok (panel sayısı aynı sunucudan sorulur), yayın yok (publish_enabled=false).
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from app import saha_denemesi, server_sync
from app.consistency import open_archive_db
from app.motor_sayim import ADIM_ADI, adim_satirlari

V2_KATMAN = "Raporlama ve görselleştirme"
HEDEF_KARARLILIK, HEDEF_NOTSUZ = 99.0, 80.0
EN_AZ_DONGU, EN_AZ_YAZI = 20, 10  # daha azıyla oran verilmez


def _zaman(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y%m%dT%H%M%SZ")


def _oran(pay: int, payda: int, en_az: int) -> float | None:
    return round(100 * pay / payda, 1) if payda >= en_az else None


def kararlilik(kosular: dict[str, list[str]], simdi: datetime) -> dict:
    """kosular: {koşu: düşen adımlar}."""
    sirali = sorted((_zaman(k), v) for k, v in kosular.items())
    out = {}
    for ad, gun in (("hafta", 7), ("ay", 30)):
        d = [v for z, v in sirali if z >= simdi - timedelta(days=gun)]
        out[ad] = {"dongu": len(d), "hatasiz": sum(not v for v in d), "yuzde": _oran(sum(not v for v in d), len(d), EN_AZ_DONGU)}
    ay = [(z, v) for z, v in sirali if z >= simdi - timedelta(days=30)]
    son_hata = max((z for z, v in sirali if v), default=None)
    bas = son_hata or (sirali[0][0] if sirali else None)
    out["son_hatadan_beri_saat"] = round((simdi - bas).total_seconds() / 3600, 1) if bas else None
    out["en_uzun_ara_saat"] = round(max(((b - a).total_seconds() / 3600 for (a, _), (b, _) in zip(ay, ay[1:])), default=0), 1) if ay else None
    out["dusen_adimlar"] = {ADIM_ADI.get(a, a): n for a, n in Counter(a for _, v in ay for a in v).most_common(6)}
    return out


def _not_turu(metin: str) -> str:
    """"Türkiye'deki ruhsat ve güvenlik durumuna bakın: ..." → iki noktaya kadar; yazının içeriği rapora girmez."""
    return str(metin).split(":")[0].split(";")[0].strip()[:80]


def kalite(sonuclar: list[dict]) -> dict:
    """sonuclar: son yazıların kuyruk sonucu (app/makale.py sonuc_kaydi). Yeni kurallardan önce yazılan yazı (editor_notlari yok) sayılmaz."""
    y = [s for s in sonuclar if isinstance(s, dict) and s.get("status") == "editor_review" and "editor_notlari" in s]
    notlar = [Counter({_not_turu(n) for a in ("uslup_notu", "editor_notlari") for n in s.get(a) or []}
                      | ({"Denetimde cümle çıkarıldı"} if s.get("cikarilan_cumleler") else set())) for s in y]
    notsuz = sum(not n for n in notlar)
    return {"yazi": len(y), "notsuz": notsuz, "notsuz_yuzde": _oran(notsuz, len(y), EN_AZ_YAZI),
            "sik_notlar": dict(sum(notlar, Counter()).most_common(8))}


def eksikler(r: dict) -> list[str]:
    """Editörün okuyacağı kısa cümleler: ürün demek için ne eksik."""
    k, y, s, p = r["kararlilik"]["hafta"], r["kalite"], r["saha"], r["yayin"]
    tr = lambda v: f"{v:g}".replace(".", ",")
    out = []
    if k["yuzde"] is None:
        out.append(f"Kararlılık: son 7 günde {k['dongu']} döngü var, oran için yetersiz.")
    elif k["yuzde"] < HEDEF_KARARLILIK:
        out.append(f"Kararlılık: son 7 günde döngülerin yüzde {tr(k['yuzde'])} kadarı hatasız bitti; hedef yüzde {tr(HEDEF_KARARLILIK)}.")
    if y["notsuz_yuzde"] is None:
        out.append(f"Yazı kalitesi: yeni kurallarla yazılmış {y['yazi']} yazı var, oran için yetersiz.")
    elif y["notsuz_yuzde"] < HEDEF_NOTSUZ:
        out.append(f"Yazı kalitesi: son 7 günde yazıların yüzde {tr(y['notsuz_yuzde'])} kadarı notsuz; hedef yüzde {tr(HEDEF_NOTSUZ)}.")
    if not s["biten"]:
        out.append(f"Saha kanıtı: biten deneme yok ({s['suren']} sürüyor, {s['planlanan']} planlandı).")
    if p["onaylanan"] is None:
        out.append("Yayın: panel sayısı okunamadı.")
    elif p["bekleyen"]:
        out.append(f"Yayın: {p['onaylanan']} yazı onaylı, {p['bekleyen']} yazı onay bekliyor; siteye gönderimi editör yapar.")
    return out


def calistir(out, arsiv, kosu, kosular=None, simdi=None, panel=None) -> dict:
    kosu = Path(kosu)
    simdi = simdi or datetime.now(timezone.utc).replace(tzinfo=None)
    gecmis, sonuclar = {}, []
    with open_archive_db(str(arsiv), read_only=True) as db:
        tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if "server_runs" in tablolar:
            gecmis = {ts: json.loads(f or "[]") for ts, f in db.execute("SELECT ts, failed FROM server_runs").fetchall()}
        if "analysis_queue" in tablolar:
            sonuclar = [json.loads(s) for (s,) in db.execute(
                "SELECT result FROM analysis_queue WHERE kind IN ('yazi', 'cozum') AND status='done' AND result IS NOT NULL "
                "AND CAST(updated_at AS TIMESTAMP) >= ?", [simdi - timedelta(days=7)]).fetchall()]
    for k in [kosu, *(Path(kosular).glob("*/") if kosular else [])]:  # GitHub'a henüz işlenmemiş koşular
        if k.name not in gecmis and (k / "steps.txt").is_file() and (k == kosu or (k / "pilot-output" / "motor-bekcisi.json").is_file()):
            gecmis[k.name] = [a for d, a in adim_satirlari((k / "steps.txt").read_text(encoding="utf-8")) if d == "FAIL"]
    panel = panel if panel is not None else server_sync.panel_onay()
    r = {"ts": kosu.name, "kararlilik": kararlilik(gecmis, simdi), "kalite": {**kalite(sonuclar), "editor": (panel or {}).get("kararlar")},
         "saha": saha_denemesi.ozet(), "yayin": {"onaylanan": sum(panel["gunler"].values()) if panel else None, "bekleyen": panel["bekleyen"] if panel else None},
         "publish_enabled": False}
    r["eksikler"] = eksikler(r)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "olgunluk.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Dört eksiğin ölçümü: kararlılık, yazı kalitesi, saha kanıtı, yayın (yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--arsiv", required=True)
    p.add_argument("--kosu", required=True)
    p.add_argument("--kosular")
    a = p.parse_args(argv)
    print("OLGUNLUK " + json.dumps(calistir(a.cikti, a.arsiv, a.kosu, a.kosular)["eksikler"], ensure_ascii=False))


if __name__ == "__main__":
    main()
