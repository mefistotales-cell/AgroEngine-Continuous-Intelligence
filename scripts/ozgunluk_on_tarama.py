"""Ar-Ge adayları için bilimsel literatürde önceki çalışma ön taraması (patent taraması değildir).

Her proje için OpenAlex'te iki arama yapılır: dünya geneli ve Türkiye kurumlu yazarlar (institutions.country_code:TR).
Başlık + özetinde her kavram grubundan terim geçen çalışma "yakın önceki çalışma" sayılır. Sonuç bir özgünlük kararı
değildir: yakın çalışma bulunmaması özgünlük kanıtı sayılmaz (arama sınırlı, patentler ve gri literatür kapsam dışı).
Ağa yalnız multilingual_pilot.Istemci üzerinden çıkılır (robots, host başına hız sınırı). Özet depoya yazılmaz.

  python3 scripts/ozgunluk_on_tarama.py --out reports/ozgunluk-on-tarama [--n 50]
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse as up
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import arastirma_dersleri as ad  # noqa: E402
from app import multilingual_pilot as mp  # noqa: E402

AYAR = ROOT / "config" / "ozgunluk_on_tarama.json"


def yakin_mi(metin, gruplar):
    """Her kavram grubundan en az bir terim; eşleşen terimler (yoksa None)."""
    k = ad.kucuk(metin)
    eslesen = []
    for g in gruplar:
        m = ad.desen(g).search(k)
        if not m:
            return None
        eslesen.append(m.group(0).strip())
    return eslesen


def ara(ist, sorgu, n, ulke=None):
    f = ["from_publication_date:1990-01-01"] + ([f"institutions.country_code:{ulke}"] if ulke else [])
    url = "https://api.openalex.org/works?" + up.urlencode(
        {"search": sorgu, "per-page": n, "filter": ",".join(f),
         "select": "id,doi,title,publication_year,abstract_inverted_index,type,primary_location,cited_by_count"}, safe=":,|")
    out = []
    for w in ist.json(url).get("results", []):
        out.append({"doi": w.get("doi"), "baslik": w.get("title"), "yil": w.get("publication_year"), "tur": w.get("type"),
                    "dergi": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                    "atif": w.get("cited_by_count"), "ozet": mp._ozet_openalex(w.get("abstract_inverted_index"))})
    return out


def tara(proje, ist, n=50):
    sonuc = {"no": proje["no"], "ad": proje["ad"], "sorgu": proje["sorgu"]}
    for kapsam, ulke in (("dunya", None), ("turkiye", "TR")):
        try:
            kayit = ara(ist, proje["sorgu"], n, ulke)
        except mp.Erisilemedi as e:
            sonuc[kapsam] = {"durum": "erisilemedi", "neden": e.neden}
            continue
        yakin = []
        for k in kayit:
            e = yakin_mi((k["baslik"] or "") + " " + (k["ozet"] or ""), proje["gruplar"])
            if e:
                yakin.append({x: k[x] for x in ("doi", "baslik", "yil", "tur", "dergi", "atif")} | {"eslesen": e})
        yakin.sort(key=lambda x: (-(x["yil"] or 0), -(x["atif"] or 0)))
        sonuc[kapsam] = {"durum": "tamam", "incelenen": len(kayit), "yakin": len(yakin), "ornek": yakin[:8],
                         "derleme": sum(1 for y in yakin if y["tur"] == "review")}
    return sonuc


def karar(s):
    d, t = s.get("dunya", {}), s.get("turkiye", {})
    if d.get("durum") != "tamam" or t.get("durum") != "tamam":
        return "ölçülemedi (erişim)"
    if t["yakin"]:
        return "Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde"
    if d["yakin"]:
        return "dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde"
    return "taranan kayıtlarda yakın çalışma bulunamadı (özgünlük kanıtı değildir)"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=50)
    a = p.parse_args(argv)
    cfg = json.loads(AYAR.read_text(encoding="utf-8"))
    ist = mp.Istemci()
    out = []
    for pr in cfg["projeler"]:
        s = tara(pr, ist, a.n)
        s["karar"] = karar(s)
        out.append(s)
        print(f"{pr['no']:2d} dünya {s['dunya'].get('yakin')} · TR {s['turkiye'].get('yakin')} · {s['karar']}", flush=True)
    o = Path(a.out)
    o.mkdir(parents=True, exist_ok=True)
    (o / "ozgunluk_on_tarama.json").write_text(json.dumps({"not": cfg["aciklama"], "projeler": out}, ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8")


if __name__ == "__main__":
    main()
