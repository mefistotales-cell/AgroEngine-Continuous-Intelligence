"""100 görev sınav kaydı. Puan yazmaz.

Katalog eski sınavdadır (10 bölüm, 10'ar görev). Görev, çekme çıktısı duruyorsa ölçülür.
Çıktı yoksa ölçülemedi kalır ve başarılı sayılmaz. Eski 52/100 kanıt incelemesiyle verilmişti;
hedef 80. Bu modül ikisini de yeni puan diye yazmaz.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "sinav_100.json"


def ayar(yol=None):
    return json.loads(Path(yol or CONFIG).read_text(encoding="utf-8"))


def katalog(yol=None):
    """Eski sınavdaki görev numarası ve bölüm. Eski durum yeni sonuç sayılmaz."""
    cfg = ayar()
    data = json.loads((ROOT / (yol or cfg["katalog"])).read_text(encoding="utf-8"))
    out = [{"no": int(g["no"]), "bolum": g.get("bolum") or "", "kanit": g.get("kanit") or ""} for g in data["gorevler"]]
    if len(out) != 100 or [g["no"] for g in out] != list(range(1, 101)):
        raise ValueError("sınav kataloğu 1–100 değil")
    say = Counter(g["bolum"] for g in out)
    if len(say) != 10 or any(n != 10 for n in say.values()):
        raise ValueError("sınav kataloğu 10 bölüm ve bölüm başına 10 görev değil")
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
    aday = sorted(p for p in d.glob(f"{no}-*.json") if p.name.split("-", 1)[0] == str(no))
    if not aday:
        return None
    return json.loads(aday[0].read_text(encoding="utf-8"))


def kos(out, cekme=False, rapor_yol=None, cfg_yol=None):
    """Çekme bu fonksiyonun içinde yapılmaz. Çıktı varsa sayılır, yoksa ölçülemedi."""
    cfg = ayar(cfg_yol)
    if cfg.get("publish_enabled") is not False:
        raise ValueError("publish_enabled false olmalı")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    from app.sinav_kanit import inceleme_nedeni, olc
    ilk, son = int(cfg["cekme_ilk"]), int(cfg["cekme_son"])
    satirlar = []
    for g in katalog():
        no = g["no"]
        if ilk <= no <= son:
            ham = _ham(out, no)
            if ham is None:
                neden = "çekme çıktısı yok" if cekme else "çekme çıktısı yok; görev çalışmadan ölçülmüş sayılmaz"
                satirlar.append({**g, "kosucu": "cekme", "durum": "olculemedi", "neden": neden})
            else:
                satirlar.append({**g, "kosucu": "cekme", "durum": "olculdu", "olcum": _olcu(ham)})
        else:
            sonuc = olc(no)
            if sonuc and sonuc.get("durum") == "olculdu":
                satirlar.append({
                    **g, "kosucu": "kanit", "durum": "olculdu", "olcum": sonuc["olcum"],
                    "neden": "yerel ölçüm; puan değildir",
                })
            else:
                neden = (sonuc or {}).get("neden") or inceleme_nedeni(g.get("kanit") or "")
                satirlar.append({**g, "kosucu": "yok", "durum": "olculemedi", "neden": neden})
    bolum = {}
    for s in satirlar:
        b = bolum.setdefault(s["bolum"], {"gorev": 0, "olculdu": 0, "olculemedi": 0})
        b["gorev"] += 1
        b[s["durum"]] += 1
    paket = {
        "publish_enabled": False,
        "puan": None,
        "puan_notu": "verilmedi; eski 52/100 kanıt incelemesiyle verilmişti; hedef 80; bu koşu puan üretmez",
        "gorev": len(satirlar),
        "olculdu": sum(s["durum"] == "olculdu" for s in satirlar),
        "olculemedi": sum(s["durum"] == "olculemedi" for s in satirlar),
        "bolum": bolum,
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
        "Hedef 80/100. Bu koşu puan vermez. Çalışmayan ya da ölçülemeyen görev başarılı sayılmaz.",
        "Kanıt incelemesi bekliyor.",
        "",
        f"Ölçülen: {paket['olculdu']}. Ölçülemedi: {paket['olculemedi']}.",
        "",
        "## Bölümler",
        "",
    ]
    for ad, b in paket["bolum"].items():
        satir.append(f"- {ad}: {b['gorev']} görev, ölçülen {b['olculdu']}, ölçülemedi {b['olculemedi']}")
    satir += [
        "",
        "| No | Bölüm | Koşucu | Durum | Not |",
        "|---|---|---|---|---|",
    ]
    for s in paket["satirlar"]:
        if s["durum"] == "olculdu" and "ilgili" in s.get("olcum", {}):
            o = s["olcum"]
            notu = f"ilgili {o['ilgili']}, bulgu {o['bulgu']}, tam metin {o['tam_metin']}"
            if o.get("hata"):
                notu += f"; hata: {o['hata']}"
        elif s["durum"] == "olculdu":
            notu = (s.get("neden") or "yerel ölçüm; puan değildir") + " " + json.dumps(s.get("olcum"), ensure_ascii=False)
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
