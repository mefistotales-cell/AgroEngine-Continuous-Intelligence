"""Olgunluk karnesi: çalışan prototip ürün olmaya ne kadar yakın? (editör isteği, 23 Aralık 2026)

Her döngüde üç eksik ölçülür; saha sonraki aşamadır. Tahmin yoktur; ölçülemeyen alan None kalır ve "ölçülemedi" diye görünür.

  kararlilik : son 7 ve 30 günde hatasız biten döngünün payı (hedef %99, docs/PILOT_30_GUN.md), en son hatasız geçen süre ve en çok
               düşen adımlar. Yayın kurulumu için duran süre döngü sayılmaz, `en_uzun_ara_saat` onu ayrıca gösterir.
  kalite     : son 7 günde yazılan yazıların kaçı kod denetiminde notsuz: çıkarılan cümle, üslup notu, editör notu yok. En sık notlar ve
               editörün paneldeki son kararları (onay, düzeltme, ret) ayrıca durur. Notsuz yazı onaylanmış yazı demek değildir.
  saha       : config/saha_denemeleri.json içindeki gerçek denemeler (app/saha_denemesi.py). Editör kararı (23 Aralık 2026): sahaya proje
               olgunlaşınca, hipotezleri denemek için çıkılır. Bugünkü eksik sayılmaz, `sonraki_asama` alanında durur; tarlada
               sınanmamış öneri yine sınanmış gösterilmez.
  ogrenme    : sistemin kendi sonuçlarını birleştirerek kurduğu fikirlerin akıbeti: kurulan, yayınlarla sınanan, desteklenen, yazıya dönen
               ve yeni bir fikre dayanak olan (halkanın kapandığı yer). Fikrin metni rapora girmez.
  son_gun    : son 24 saatte denetim, veri tutarlılığı ve panel kuyruğu birlikte (app/gun_izleme.py).
  yayin      : onaylanan yazı ile bekleyen yazı. Sistem siteye yazmaz; yayımlanan sayısını bilmez.

Yazının metni ve başlığı rapora girmez. Yapay zekâ ve ağ yok (panel sayısı aynı sunucudan sorulur), yayın yok (publish_enabled=false).
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from app import gun_izleme, saha_denemesi, server_sync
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


def ogrenme(konular: dict | None, sonuclar: dict[str, dict], yazilar: set[str]) -> dict | None:
    """konular: araştırma havuzu (app/arastirma_havuzu.py); fikirden doğan konu `fikir` ve `dayanak` taşır. sonuclar: {konu: karşılaştırma sonucu}.
    yazilar: denetimden geçmiş yazıların kuyruk konuları ("havuz|<konu>|<sıra>"). Havuz okunamadıysa None."""
    if konular is None:
        return None
    fikirler = {k: v for k, v in konular.items() if v.get("fikir")}
    sinanan = {k: (sonuclar[k].get("measures") or {}).get("karar") for k in fikirler if (sonuclar.get(k) or {}).get("idea")}
    konu = lambda c: c.split("|")[1] if c.startswith("havuz|") and c.count("|") >= 2 else c
    yazilan = {konu(y) for y in yazilar} & set(fikirler)
    zincir = sum(any(konu(c) in fikirler for c in v.get("dayanak") or []) for v in fikirler.values())
    desteklenen = sum(k == "tutarlı" for k in sinanan.values())
    return {"fikir": len(fikirler), "aranan": sum(bool(v.get("toplandi")) for v in fikirler.values()), "yayini_yetmeyen": sum(v.get("durum") in ("az yayın", "bulunamadı") for v in fikirler.values()),
            "sinanan": len(sinanan), "kararlar": dict(Counter(k or "belirsiz" for k in sinanan.values())), "desteklenen": desteklenen,
            "desteklenen_yuzde": _oran(desteklenen, len(sinanan), EN_AZ_YAZI), "yaziya_donen": len(yazilan), "yeni_fikre_dayanak": zincir}


def eksikler(r: dict) -> list[str]:
    """Editörün okuyacağı kısa cümleler: ürün demek için ne eksik."""
    k, y, p = r["kararlilik"]["hafta"], r["kalite"], r["yayin"]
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
    if p["onaylanan"] is None:
        out.append("Yayın: panel sayısı okunamadı.")
    elif p["bekleyen"]:
        out.append(f"Yayın: {p['onaylanan']} yazı onaylı, {p['bekleyen']} yazı onay bekliyor; siteye gönderimi editör yapar.")
    return out


def sonraki_asama(r: dict) -> list[str]:
    """Bugünün işi olmayan ama unutulmayacak adımlar; eksik listesine girmez."""
    s = r["saha"]
    if s["biten"]:
        return []
    return [f"Saha: proje olgunlaşınca hipotezler tarlada denenecek; bugüne kadar tarlada sınanmış öneri yok ({s['suren']} sürüyor, {s['planlanan']} planlandı)."]


def _havuz(yol) -> dict | None:
    try:
        d = json.loads(Path(yol).read_text(encoding="utf-8"))["konular"] if yol else None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return d if isinstance(d, dict) else None


def calistir(out, arsiv, kosu, kosular=None, simdi=None, panel=None, havuz=None, gecmis_yolu=None) -> dict:
    kosu = Path(kosu)
    simdi = simdi or datetime.now(timezone.utc).replace(tzinfo=None)
    gecmis, sonuclar, sentez, yazilar = {}, [], {}, set()
    with open_archive_db(str(arsiv), read_only=True) as db:
        tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if "server_runs" in tablolar:
            gecmis = {ts: json.loads(f or "[]") for ts, f in db.execute("SELECT ts, failed FROM server_runs").fetchall()}
        if "analysis_queue" in tablolar:
            sonuclar = [json.loads(s) for (s,) in db.execute(
                "SELECT result FROM analysis_queue WHERE kind IN ('yazi', 'cozum') AND status='done' AND result IS NOT NULL "
                "AND CAST(updated_at AS TIMESTAMP) >= ?", [simdi - timedelta(days=7)]).fetchall()]
            yazilar = {k for (k,) in db.execute("SELECT subject FROM analysis_queue WHERE kind = 'yazi' AND status = 'done' AND (result->>'status') = 'editor_review'").fetchall()}
        if "knowledge_entries" in tablolar:
            sentez = {k: json.loads(p) for k, p in db.execute(
                "SELECT key, payload FROM knowledge_entries WHERE kind = 'synthesis' ORDER BY recorded, TRY_CAST(payload->>'revision' AS INTEGER) NULLS FIRST").fetchall()}
    for k in [kosu, *(Path(kosular).glob("*/") if kosular else [])]:  # GitHub'a henüz işlenmemiş koşular
        if k.name not in gecmis and (k / "steps.txt").is_file() and (k == kosu or (k / "pilot-output" / "motor-bekcisi.json").is_file()):
            gecmis[k.name] = [a for d, a in adim_satirlari((k / "steps.txt").read_text(encoding="utf-8")) if d == "FAIL"]
    panel = panel if panel is not None else server_sync.panel_onay()
    r = {"ts": kosu.name, "kararlilik": kararlilik(gecmis, simdi), "kalite": {**kalite(sonuclar), "editor": (panel or {}).get("kararlar")},
         "saha": saha_denemesi.ozet(), "yayin": {"onaylanan": sum(panel["gunler"].values()) if panel else None, "bekleyen": panel["bekleyen"] if panel else None},
         "ogrenme": ogrenme(_havuz(havuz), sentez, yazilar),
         "son_gun": gun_izleme.degerlendir(gun_izleme.guncelle(gecmis_yolu, kosu, kosular, panel["bekleyen"] if panel else None), datetime.strptime(kosu.name, "%Y%m%dT%H%M%SZ")),
         "publish_enabled": False}
    r["eksikler"], r["sonraki_asama"] = eksikler(r), sonraki_asama(r)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "olgunluk.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Üç eksiğin ölçümü: kararlılık, yazı kalitesi, yayın; saha sonraki aşama (yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--arsiv", required=True)
    p.add_argument("--kosu", required=True)
    p.add_argument("--kosular")
    p.add_argument("--havuz", help="araştırma havuzunun durum dosyası")
    p.add_argument("--gecmis", help="24 saatlik izlemenin kalıcı dosyası (app/gun_izleme.py)")
    a = p.parse_args(argv)
    r = calistir(a.cikti, a.arsiv, a.kosu, a.kosular, havuz=a.havuz, gecmis_yolu=a.gecmis)
    print("OLGUNLUK " + json.dumps({a: r[a] for a in ("eksikler", "ogrenme", "son_gun")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
