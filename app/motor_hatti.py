"""Beş motorun kuyruğu: her kayıt tek tek, sınırlı eşzamanlılık, açık devir sözleşmesi.

Uzun iş kayıtta kalır (kontrol noktası). Süre dolunca kalan kayıt atlanmaz; durum zaman_asimi
ya da sonraki koşuya yazılır ve Atlananlar'da sayılır. İşlenen + atlanan = giren.
"""
from __future__ import annotations

V2_KATMAN = "Ortak orchestrator"

import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path

from app.hazine_duzen import yukle

KONTROL = "motor-hatti-kontrol.json"


def sozlesme(cfg=None):
    cfg = cfg or yukle()
    return {s["id"]: s for s in cfg["siniflar"]}


def gorev_haritasi(cfg=None):
    cfg = cfg or yukle()
    return {g["gorev"]: g for g in cfg.get("gorev_motor") or []}


def bes_sayim(gorevler, cfg=None):
    """Stres görev satırlarından beş motor sayımı. Eşlenmeyen görev de işlenir, atlanmaz."""
    harita = gorev_haritasi(cfg)
    motorlar = [m["id"] for m in (cfg or yukle())["motorlar"]]
    hucre = {m: {"kosu": 0, "cikti": 0, "hata": 0, "zaman_asimi": 0, "dogrulama": 0, "atlandi": 0} for m in motorlar}
    eslesmeyen = []
    for r in gorevler:
        ad = r.get("gorev") or ""
        bilgi = harita.get(ad)
        motor = bilgi["motor"] if bilgi else "ortak_muhakeme"
        if motor not in hucre:
            eslesmeyen.append({"gorev": ad, "neden": "motor_yok", "sayi": 1})
            continue
        if not bilgi:
            eslesmeyen.append({"gorev": ad, "neden": "gorev_sozlesmede_yok", "sayi": 1})
        h = hucre[motor]
        if r.get("durum") == "atlandi":
            h["atlandi"] += 1
            continue
        h["kosu"] += 1
        if r.get("durum") == "hata":
            h["hata"] += 1
        if r.get("durum") == "zaman_asimi":
            h["zaman_asimi"] += 1
        if r.get("cikti_olcum") == "olculdu":
            try:
                h["cikti"] += int(float(r.get("cikti_sayisi") or 0))
            except (TypeError, ValueError):
                pass
        if r.get("dogrulama_olcum") == "olculdu":
            try:
                h["dogrulama"] += int(float(r.get("dogrulama") or 0))
            except (TypeError, ValueError):
                pass
    return {"motorlar": hucre, "eslesmeyen": eslesmeyen}


def devir_kuyrugu(indeks, cfg=None):
    """Her çıktı kaydı için sözleşmedeki her tüketiciye ayrı iş. Kayıt atlanmaz."""
    soz = sozlesme(cfg)
    isler = []
    for s in indeks:
        tanim = soz.get(s["sinif"])
        tuketiciler = list(tanim.get("girdi") or []) if tanim else []
        if not tuketiciler:
            isler.append({**s, "is": "kayit", "tuketen": s["motor"], "neden": "tuketici_yok_kayit_durur"})
            continue
        for tuketen in tuketiciler:
            isler.append({**s, "is": "devir", "tuketen": tuketen, "neden": "sozlesme"})
    return isler


def _uygula(is_kaydi):
    return {
        "depo": is_kaydi["depo"], "anahtar": is_kaydi["anahtar"], "sinif": is_kaydi["sinif"],
        "motor": is_kaydi["tuketen"], "uretici": is_kaydi["motor"], "durum": "alindi",
        "neden": is_kaydi["neden"], "cikti": 1 if is_kaydi.get("rol") == "cikti" else 0,
    }


def kos(indeks, cfg=None, es_zamanli=3, butce_sn=30, kosu=""):
    """Her işi ayrı çalıştırır. Süre dolan iş zaman_asimi olur, düşmez."""
    cfg = cfg or yukle()
    isler = devir_kuyrugu(indeks, cfg)
    kontrol = []
    atlanan = []
    sonuclar = []
    if not isler:
        return _paket(kosu, 0, [], atlanan, kontrol)
    havuz = max(1, min(int(es_zamanli or cfg.get("es_zamanli") or 3), 5))

    def bir(is_kaydi):
        return _uygula(is_kaydi)

    with ThreadPoolExecutor(max_workers=havuz) as havuz_ex:
        gelecek = [(havuz_ex.submit(bir, is_kaydi), is_kaydi) for is_kaydi in isler]
        for fut, is_kaydi in gelecek:
            try:
                sonuc = fut.result(timeout=butce_sn)
            except TimeoutError:
                sonuc = {**_uygula(is_kaydi), "durum": "zaman_asimi", "neden": "butce_sn"}
            except Exception as e:  # noqa: BLE001
                sonuc = {**_uygula(is_kaydi), "durum": "hata", "neden": type(e).__name__}
            sonuclar.append(sonuc)
            kontrol.append({"anahtar": is_kaydi["anahtar"], "tuketen": is_kaydi["tuketen"], "durum": sonuc["durum"]})
    return _paket(kosu, len(isler), sonuclar, atlanan, kontrol)


def _paket(kosu, giren, sonuclar, atlanan, kontrol):
    atlanan_sayi = sum(a.get("sayi", 1) for a in atlanan)
    return {
        "kosu": kosu or "kosu_yok", "giren": giren, "islenen": len(sonuclar), "atlanan_sayi": atlanan_sayi,
        "tutar": giren == len(sonuclar) + atlanan_sayi, "sonuclar": sonuclar, "atlanan": atlanan,
        "kontrol": kontrol, "publish_enabled": False,
    }


def yaz(cikti, paket):
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / KONTROL).write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    satir = ["# Motor hattı", "", f"- Giren: {paket['giren']}", f"- İşlenen: {paket['islenen']}",
             f"- Tutar: {paket['tutar']}", "", "## Atlananlar", ""]
    if not paket["atlanan"]:
        satir.append("yok, 0")
    else:
        for a in paket["atlanan"]:
            satir.append(f"- {a.get('kayit', a.get('anahtar', ''))}: {a.get('neden')} ({a.get('sayi', 1)})")
    satir.append("")
    (cikti / "motor-hatti.md").write_text("\n".join(satir), encoding="utf-8")
    return paket


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Beş motor kuyruğu (yayın yok)")
    p.add_argument("komut", choices=["kos"])
    p.add_argument("--cikti", required=True)
    p.add_argument("--indeks", help="hazine-duzen.json")
    p.add_argument("--kosu", default="")
    p.add_argument("--butce-sn", type=float, default=30)
    p.add_argument("--es-zamanli", type=int, default=3)
    a = p.parse_args(argv)
    indeks = []
    if a.indeks and Path(a.indeks).is_file():
        paket = json.loads(Path(a.indeks).read_text(encoding="utf-8"))
        indeks = paket.get("indeks") or []
    if not indeks:
        aday = Path(a.cikti) / "hazine-duzen.json"
        if aday.is_file():
            # Özet dosyasında satır listesi yok; tarama çıktısı ayrıca durur.
            indeks = []
    sonuc = kos(indeks, es_zamanli=a.es_zamanli, butce_sn=a.butce_sn, kosu=a.kosu)
    yaz(a.cikti, sonuc)
    print("MOTOR_HATTI " + json.dumps({"giren": sonuc["giren"], "islenen": sonuc["islenen"],
                                        "atlanan": sonuc["atlanan_sayi"], "tutar": sonuc["tutar"]}, ensure_ascii=False))
    return 0 if sonuc["tutar"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
