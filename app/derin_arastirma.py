"""V7 §26 derin araştırma programı: haftanın gününe göre araştırma sorularını mevcut yürütücüyle çalıştırır.

Yeni motor değildir: her görev `app.arastirma_yurutucu.arastir` (13 adım) ile çalışır; pazar günü bilgi açığı ve kalite
denetimi `scripts/v7_denetim.py` ile yapılır. Gün → görev eşlemesi `config/v7_gelistirme.json`
(`derin_arastirma_gorevleri`). Mevcut haftalık kaynak okuma programı (Küresel 1000) değişmez; bu iş okuma yapmaz.

Kurallar:
- Ağ isteği yok, hazineye yazmaz (yürütücünün tek yazar kuralı); çıktı yalnız iç analizdir, yayın kapalı.
- `--son` verilirse günde en çok bir kez çalışır (sunucu döngüsü 4 saatte bir döner).
- Görevler sırayla çalışır (4 GB RAM / 4 CPU); her görevin süresi ve sürecin en yüksek belleği kaydedilir.
- Bir görev düşerse sonraki görevler sürer; özet (`derin-arastirma.json`) küçük tutulur, sunucu paketine girer.

    python -m app.derin_arastirma OUT [--son DURUM/derin-arastirma-son.json] [--arsiv research.duckdb] [--gun pazartesi]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import resource
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"  # motor envanteri (V2 §12) katmanı
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "v7_gelistirme.json"
SORULAR = ROOT / "config" / "arastirma_sorulari.json"
GUNLER = ("pazartesi", "sali", "carsamba", "persembe", "cuma", "cumartesi", "pazar")
DENETIM = "v7_denetim"
OZET = "derin-arastirma.json"


def gun_adi(simdi: datetime) -> str:
    """Türkiye saatiyle (UTC+3) haftanın günü."""
    return GUNLER[datetime.fromtimestamp(simdi.timestamp() + 3 * 3600, timezone.utc).weekday()]


def plan(cfg: dict | None = None) -> dict[str, list[str]]:
    cfg = cfg or json.loads(CONFIG.read_text(encoding="utf-8"))
    return cfg["derin_arastirma_gorevleri"]


def _bellek_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)  # Linux: KB


def _denetim(arsiv: str | None) -> dict:
    spec = importlib.util.spec_from_file_location("v7_denetim", ROOT / "scripts" / "v7_denetim.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    s = mod.denetle(arsiv)
    return {"kategoriler": {k: {x: v[x] for x in ("v7_hedef", "listede", "okunuyor", "besliyor")}
                            for k, v in s["kategoriler"].items()},
            "kalan_eksikler": s["kalan_eksikler"]}


def calistir(out, gun: str, arsiv: str | None = None, simdi: datetime | None = None, yurutucu=None,
             kuyruk: str | None = None) -> dict:
    from app import arastirma_yurutucu as ay

    yurutucu = yurutucu or ay
    simdi = simdi or datetime.now(timezone.utc)
    out = Path(out)
    sorular = {s["id"]: s for s in json.loads(SORULAR.read_text(encoding="utf-8"))["sorular"]}
    gorevler = plan().get(gun, [])
    ozet = {"ts": simdi.strftime("%Y%m%dT%H%M%SZ"), "gun": gun, "gorevler": [], "yayin": False, "ic_analiz": True}
    t_bas = time.monotonic()
    for g in gorevler:
        t0 = time.monotonic()
        satir = {"gorev": g}
        try:
            if g == DENETIM:
                d = _denetim(arsiv)
                (out / "derin-arastirma").mkdir(parents=True, exist_ok=True)
                (out / "derin-arastirma" / "v7-denetim.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                                                                        encoding="utf-8")
                satir.update(durum="tamam", kalan_eksik=len(d["kalan_eksikler"]))
            elif g not in sorular:
                satir.update(durum="basarisiz", hata="soru tanımlı değil")
            else:
                # Hazine yalnız bilim motoruna tam metin incelemesi için verilir (hazine taraması adımı değişmez).
                ek = {**({"kuyruk": kuyruk} if kuyruk else {}), **({"kanit_arsivi": [arsiv]} if arsiv else {})}
                k = yurutucu.arastir(sorular[g], simdi=simdi, **ek)
                yurutucu.yaz(k, out / "derin-arastirma" / g)
                adim = {a["adim"]: a["durum"] for a in k["adimlar"]}
                eksik = ((k.get("sonuc") or {}).get("eksikler") or {}).get("eksikler") or []
                satir.update(durum="tamam" if all(v in ("tamam", "kismi") for a, v in adim.items() if a != "hazine")
                             else "kismi", adimlar=adim, eksik=len(eksik))
                if kuyruk:  # kalıcı öğrenme: önceki deneyimden gelen kaçınılacak kaynak sayısı ve bu koşunun kaydı
                    satir.update(deneyimli_eksik=len(k.get("deneyim") or {}),
                                 kacinilacak=sum(len(v["kacinilacak"]) for v in (k.get("deneyim") or {}).values()),
                                 deneyim_kaydi=k.get("deneyim_kaydi"), deneyim_hatasi=k.get("deneyim_hatasi"))
        except Exception as e:  # noqa: BLE001 - bir görev diğerlerini durdurmaz
            satir.update(durum="basarisiz", hata=f"{type(e).__name__}: {e}"[:300])
        satir.update(sure_s=round(time.monotonic() - t0, 2), bellek_mb=_bellek_mb())
        ozet["gorevler"].append(satir)
    ozet.update(sure_s=round(time.monotonic() - t_bas, 2), en_yuksek_bellek_mb=_bellek_mb(),
                basarili=sum(g["durum"] == "tamam" for g in ozet["gorevler"]),
                basarisiz=sum(g["durum"] == "basarisiz" for g in ozet["gorevler"]))
    out.mkdir(parents=True, exist_ok=True)
    (out / OZET).write_text(json.dumps(ozet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return ozet


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--son", help="son çalışma damgası; verilirse günde en çok bir kez")
    ap.add_argument("--arsiv", help="research.duckdb (salt okunur; pazar denetimi için)")
    ap.add_argument("--gun", choices=GUNLER, help="günü elle seç (varsayılan: bugün, TSİ)")
    ap.add_argument("--kuyruk", help="kalıcı deneyim belleği (arastirma_kuyrugu SQLite)")
    ap.add_argument("--tob-durum", help="TOB/TAGEM işlenmiş belgeleri (app.tob_belge sqlite); bilim motoru okur")
    a = ap.parse_args(argv)
    if a.tob_durum:
        from app import arastirma_yurutucu as ay
        ay.TOB_DURUM = a.tob_durum
    simdi = datetime.now(timezone.utc)
    gun = a.gun or gun_adi(simdi)
    bugun = datetime.fromtimestamp(simdi.timestamp() + 3 * 3600, timezone.utc).strftime("%Y-%m-%d")
    if a.son:
        son = Path(a.son)
        try:
            if json.loads(son.read_text(encoding="utf-8")).get("tarih") == bugun and not a.gun:
                print("DERIN_ARASTIRMA atlandı: bugün çalıştı")
                return 0
        except (OSError, ValueError):
            pass
    arsiv = a.arsiv if a.arsiv and Path(a.arsiv).exists() else None
    ozet = calistir(a.out, gun, arsiv, simdi, kuyruk=a.kuyruk)
    if a.son:
        Path(a.son).write_text(json.dumps({"tarih": bugun, "gun": gun, "ts": ozet["ts"]}) + "\n", encoding="utf-8")
    print("DERIN_ARASTIRMA", json.dumps({k: ozet[k] for k in ("gun", "basarili", "basarisiz", "sure_s", "en_yuksek_bellek_mb")},
                                        ensure_ascii=False))
    return 0 if ozet["basarisiz"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
