"""Hafıza yargıcı ölçümü: aynı etiketli yayınları DeepSeek, DeepSeek'in ikinci bakışı ve sunucuya kurulabilen yerel model okur.

Yargıç iki ayrı sağlayıcı ister (app/bilgi_bekcisi.py `yargila`); ikisi de "hayır" derse bulgu hafızadan çekilir. Gemini ödeme beklemesindeyken ikinci
yargıç kalmıyor. Bu betik yerel modelin o yeri tutup tutmayacağını ölçer: yönerge, istek biçimi ve cevap denetimi yargıcınkiyle aynıdır (`_sor`).
Etiketler config/bulgu_sinavi.json ve config/konu_sinavi.json dosyalarındandır (uzman onayı yok). Başlık ve cümle arşiv paketinden okunur. Hiçbir yere yazmaz.

Kullanım: python scripts/yargic_kiyas.py knowledge_entries.parquet --parca 0/6 | --topla günlük.txt ...
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
BULGU = {"bulgu": True, "öneri": True, "yöntem": False, "genel": False, "yarım": False}  # yönerge çalışmanın kendi önerisini kabul eder
SATIR = "YARGI "


def isler(arsiv) -> list[dict]:
    """Etiketli yayınlar, karışık ama her çalıştırmada aynı sırada."""
    import duckdb
    with duckdb.connect() as db:
        satir = db.execute("SELECT lower(payload->>'doi'), any_value(payload->>'title'), max(payload->>'finding') FILTER (WHERE NOT starts_with("
                           "lower(payload->>'finding'), 'künye')) FROM read_parquet(?) WHERE coalesce(payload->>'doi', '') <> '' GROUP BY 1", [str(arsiv)]).fetchall()
    kayit = {doi: (baslik, cumle) for doi, baslik, cumle in satir}
    oku = lambda ad: json.loads((KOK / "config" / ad).read_text(encoding="utf-8"))
    out = []
    for x in oku("bulgu_sinavi.json")["cumleler"]:
        if x["etiket"] in BULGU and kayit.get(x["doi"].lower(), ("",))[0]:
            out.append({"id": f"b{x['no']}", "soru": "bulgu", "dogru": BULGU[x["etiket"]], "etiket": x["etiket"], "title": kayit[x["doi"].lower()][0], "finding": x["cumle"]})
    for x in oku("konu_sinavi.json")["yayinlar"]:
        cumle = kayit.get(x["doi"].lower(), ("", ""))[1]
        if cumle:
            out.append({"id": f"k{x['doi']}", "soru": "tarim", "dogru": x["tarim"], "etiket": "tarım" if x["tarim"] else "konu dışı", "title": x["baslik"], "finding": cumle})
    return sorted(out, key=lambda x: hashlib.sha256(x["id"].encode()).hexdigest())


def olc(liste, yargiclar: dict) -> None:
    from app import bilgi_bekcisi
    for i in range(0, len(liste), bilgi_bekcisi.GRUP):
        grup = liste[i:i + bilgi_bekcisi.GRUP]
        cevap, sure = {}, {}
        for ad, rota in yargiclar.items():
            basla = time.monotonic()
            try:
                cevap[ad] = bilgi_bekcisi.Bekci._sor(None, rota, [{"payload": x} for x in grup])[1]
            except RuntimeError as h:  # cevapsız grup ölçüme "cevap yok" olarak girer
                cevap[ad] = None
                print(f"HATA {ad}: {str(h)[:200]}", flush=True)
            sure[ad] = round(time.monotonic() - basla, 1)
        print(f"grup {i // bilgi_bekcisi.GRUP + 1}: {sure}", flush=True)
        for no, x in enumerate(grup, 1):
            print(SATIR + json.dumps({**{k: x[k] for k in ("id", "soru", "dogru", "etiket")}, "cumle": x["finding"][:160], "sn": {a: s / len(grup) for a, s in sure.items()},
                                      **{ad: c and c[no] for ad, c in cevap.items()}}, ensure_ascii=False), flush=True)


def topla(satirlar) -> dict:
    """Tek yargıcın ve DeepSeek'le kurduğu çiftin sonucu. haksiz: doğru kaydı reddetmek, yakalanan: yanlış kaydı reddetmek."""
    hayir = lambda s, ad: s[ad] is not None and not s[ad][s["soru"]]
    out = {}
    for ad in ("deepseek", "deepseek_ikinci", "yerel"):
        for cift in (False, True):
            if cift and ad == "deepseek":
                continue
            r = {}
            for soru in ("bulgu", "tarim"):
                s = [x for x in satirlar if x["soru"] == soru and x[ad] is not None and x["deepseek"] is not None]
                red = [x for x in s if hayir(x, ad) and (not cift or hayir(x, "deepseek"))]
                r[soru] = {"yakalanan": sum(not x["dogru"] for x in red), "yanlis_kayit": sum(not x["dogru"] for x in s),
                           "haksiz": sum(x["dogru"] for x in red), "dogru_kayit": sum(x["dogru"] for x in s),
                           **({"ayrisan": sum(hayir(x, ad) != hayir(x, "deepseek") for x in s)} if cift else {})}
            out[("deepseek + " if cift else "") + ad] = {**r, "cevapsiz": sum(x[ad] is None for x in satirlar),
                                                         "yayin_basina_sn": round(sum(x["sn"][ad] for x in satirlar) / max(1, len(satirlar)), 1)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("dosya", nargs="+")
    p.add_argument("--parca", default="0/1")
    p.add_argument("--topla", action="store_true")
    a = p.parse_args(argv)
    if a.topla:
        s = [json.loads(x.split(SATIR, 1)[1]) for d in a.dosya for x in Path(d).read_text(encoding="utf-8").splitlines() if SATIR + "{" in x]
        print(json.dumps(topla(s), ensure_ascii=False, indent=1))
        return
    from app import model_router, yerel_model
    no, kac = map(int, a.parca.split("/"))
    liste = isler(a.dosya[0])
    print(f"{len(liste)} yayın, parça {a.parca}", flush=True)
    dis = lambda ek: lambda yuk, system, validate: model_router.route(yuk, system=system + ek, validate=validate, _names=["deepseek"])
    with yerel_model.ac() as model:
        def yerel(yuk, system, validate):
            metin = model(yuk, system)
            if not validate(metin):
                raise RuntimeError("geçersiz cevap: " + str(metin)[:120])
            return metin
        olc(liste[no::kac], {"deepseek": dis(""), "deepseek_ikinci": dis(model_router.IKINCI_BAKIS), "yerel": yerel})


if __name__ == "__main__":
    main()
