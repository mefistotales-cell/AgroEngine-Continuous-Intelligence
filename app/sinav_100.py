"""100 görev sınav koşucusu. Puan yazmaz.

Görev listesi eski sınav kataloğundan okunur (numara ve bölüm). Yeni durum üretilmez:
çekme çıktısı varsa ham sayılar yazılır, yoksa 'ölçülemedi'. Eski 52/100 kanıt incelemesiyle
verilmişti; hedef 80. Bu modül ikisini de yeni puan diye yazmaz.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "sinav_100.json"
ESKI = ROOT / "reports" / "agroengine-benchmark-100" / "GOREV_SONUCLARI.json"


def ayar(yol=None):
    return json.loads(Path(yol or CONFIG).read_text(encoding="utf-8"))


def katalog(yol=None):
    """Eski sınavdaki görev numarası ve bölüm. Eski durum yeni sonuç sayılmaz."""
    cfg = ayar()
    data = json.loads((ROOT / (yol or cfg["katalog"])).read_text(encoding="utf-8"))
    out = []
    for g in data["gorevler"]:
        out.append({"no": int(g["no"]), "bolum": g.get("bolum") or ""})
    if len(out) != 100 or [g["no"] for g in out] != list(range(1, 101)):
        raise ValueError("sınav kataloğu 1–100 değil")
    return out


def _olcu(r):
    ad = r.get("adaylar") or []
    return {
        "ilgili": sum(x.get("karar") == "ilgili" for x in ad),
        "bulgu": sum(c.get("sinif") == "bulgu" for x in ad for c in x.get("cumleler") or []),
        "tam_metin": sum(x.get("durum") == "okundu" for x in r.get("tam_metin") or []),
        "hata": r.get("hata") or "",
    }


def _ham(out, no):
    d = Path(out) / "ham"
    if not d.is_dir():
        return None
    aday = sorted(p for p in d.glob(f"{no}-*.json"))
    if not aday:
        return None
    return json.loads(aday[0].read_text(encoding="utf-8"))


def cek(out, butce_sn, paralel):
    """Görev 41–60: mevcut çekme betiği. Ağ kullanır."""
    spec = importlib.util.spec_from_file_location("agroengine_benchmark100", ROOT / "scripts" / "agroengine_benchmark100.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    motor = m.motor()
    motor.CIKTI = Path(out)
    motor.main(["tara", "--paralel", str(paralel), "--butce-sn", str(butce_sn)])


def kos(out, cekme=False, butce_sn=5400, paralel=2, rapor_yol=None, cfg_yol=None):
    cfg = ayar(cfg_yol)
    if cfg.get("publish_enabled") is not False:
        raise ValueError("publish_enabled false olmalı")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    if cekme:
        cek(out, butce_sn, paralel)
    ilk, son = int(cfg["cekme_ilk"]), int(cfg["cekme_son"])
    satirlar = []
    for g in katalog():
        no = g["no"]
        if ilk <= no <= son:
            ham = _ham(out, no)
            if ham is None:
                neden = "çekme çıktısı yok" if cekme else "çekme bu çağrıda kapalı"
                satirlar.append({**g, "kosucu": "cekme", "durum": "olculemedi", "neden": neden})
            else:
                satirlar.append({**g, "kosucu": "cekme", "durum": "olculdu", "olcum": _olcu(ham)})
        else:
            satirlar.append({
                **g, "kosucu": "yok", "durum": "olculemedi",
                "neden": "bu bölümün otomatik çekmesi yok; kanıt incelemesi gerekir",
            })
    paket = {
        "publish_enabled": False,
        "puan": None,
        "puan_notu": "verilmedi; eski 52/100 kanıt incelemesiyle verilmişti; hedef 80; bu koşu puan üretmez",
        "gorev": len(satirlar),
        "olculdu": sum(s["durum"] == "olculdu" for s in satirlar),
        "olculemedi": sum(s["durum"] == "olculemedi" for s in satirlar),
        "satirlar": satirlar,
    }
    (out / "sinav-100.json").write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = rapor(paket)
    if rapor_yol:
        Path(rapor_yol).parent.mkdir(parents=True, exist_ok=True)
        Path(rapor_yol).write_text(md, encoding="utf-8")
    return md


def rapor(paket):
    satir = [
        "# 100 görev sınavı",
        "",
        "Eski sınav: 52/100 (48 tamamlandı, 44 kısmi, 4 başarısız, 4 ölçülemedi). Eski puan kanıt incelemesiyle verilmişti.",
        "Hedef 80/100. Bu koşu puan vermez. Başarısız ya da ölçülemeyen görev başarılı sayılmaz.",
        "Kanıt incelemesi bekliyor.",
        "",
        f"Ölçülen: {paket['olculdu']}. Ölçülemedi: {paket['olculemedi']}.",
        "",
        "| No | Bölüm | Koşucu | Durum | Not |",
        "|---|---|---|---|---|",
    ]
    for s in paket["satirlar"]:
        if s["durum"] == "olculdu":
            o = s["olcum"]
            notu = f"ilgili {o['ilgili']}, bulgu {o['bulgu']}, tam metin {o['tam_metin']}"
            if o.get("hata"):
                notu += f"; hata: {o['hata']}"
        else:
            notu = s.get("neden") or "ölçülemedi"
        satir.append(f"| {s['no']} | {s['bolum']} | {s['kosucu']} | {s['durum']} | {notu} |")
    satir += [
        "",
        "## Puan",
        "",
        "Puan verilmedi. Eski yöntemle puan, kanıt incelemesinden sonra verilir. Hedef 80/100.",
    ]
    return "\n".join(satir) + "\n"
