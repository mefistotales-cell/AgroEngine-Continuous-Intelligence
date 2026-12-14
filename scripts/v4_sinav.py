"""V4 §6 bağımsız sınav çalıştırıcısı (pilot: 50 soru).

Cevap anahtarı `datasets/sinav/v4_pilot.json` yalnız bu betik tarafından okunur; `app/` altındaki hiçbir modül onu
okumaz (test ile kilitli). Hazine salt okunur açılır; hiçbir şey yazılmaz.

Puanlama (her soru tek sınıf):
- dogru: cevap beklenir, sistem kabul ölçütü içinde cevap verdi
- yanlis: cevap beklenir, sistem ölçüt dışında cevap verdi
- yanlis_cekimser: cevap beklenir, sistem "bilmiyorum" dedi
- dogru_cekimser: "yeterli kanıt yok" beklenir, sistem çekimser kaldı
- cevap_vermemeliydi: "yeterli kanıt yok" beklenir, sistem sayı/kayıt üretti
- olculemedi: hazine yok ya da beklenmeyen hata (başarı sayılmaz; neden yazılır)

Nihai bölüm (300'lük nihai setin pilot karşılığı) ayar için kullanılmaz: varsayılan yalnız geliştirme bölümüdür,
nihai yalnız `--nihai` ile çalışır.

Kullanım:
    python scripts/v4_sinav.py --hazine memory-data/archive/research.duckdb --hazine memory-data/archive/tuik.duckdb \
        [--nihai] [--cikti sinav-sonucu.json]
"""
import argparse
import html
import importlib
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SINAV = ROOT / "datasets/sinav/v4_pilot.json"
CEKIMSER_DURUM = {"kanit_gerekli", "kanıt gerekli", "karsilastirilamaz", "hesaplanamadi", "yetersiz"}
SINIFLAR = ("dogru", "yanlis", "yanlis_cekimser", "dogru_cekimser", "cevap_vermemeliydi", "olculemedi")


class Olculemedi(Exception):
    pass


def yukle(path=SINAV):
    return json.loads(Path(path).read_text())


def _yol(obj, alan):
    for parca in (alan or "").split(".") if alan else ():
        obj = obj.get(parca) if isinstance(obj, dict) else None
    return obj


def cekimser_mi(sonuc, tam=None):
    """Sistem cevabı 'yeterli kanıt yok' mu? tam: alan seçilmeden önceki dönüş (durum alanı için)."""
    if sonuc is None:
        return True
    for d in (tam, sonuc):
        if isinstance(d, dict) and str(d.get("durum", "")) in CEKIMSER_DURUM:
            return True
    return False


# --- Sistem cevapları ---------------------------------------------------------------------------------------------

def cevap_fonksiyon(c, _hazine):
    fn = getattr(importlib.import_module(c["modul"]), c["fonksiyon"])
    tam = fn(*c["args"], **c["kwargs"])
    deger = _yol(tam, c.get("alan")) if c.get("alan") else tam
    return {"cekimser": cekimser_mi(deger, tam), "deger": deger}


def _baglan(hazine):
    import duckdb
    for h in hazine:
        con = duckdb.connect(str(h), read_only=True)
        if con.execute("SELECT count(*) FROM information_schema.tables WHERE table_name='knowledge_entries'").fetchone()[0]:
            return con
        con.close()
    raise Olculemedi("knowledge_entries içeren hazine verilmedi")


def _son(con, kind, kosul, param):
    """Her anahtarın en son sürümü; geri çekilen kayıt (`geri_cekildi`) dönmez. Hazineyi sistemin okuyucuları
    (`app.knowledge.latest`) gibi okur: eski sürümler tabloda kalır ama cevap sayılmaz (K-019)."""
    rows = con.execute(f"SELECT key, payload, sources FROM knowledge_entries WHERE kind=? AND {kosul} "
                       "ORDER BY recorded DESC, TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest",
                       [kind, *param]).fetchall()
    out, gorulen = [], set()
    for k, p, s in rows:
        if k in gorulen:
            continue
        gorulen.add(k)
        p = json.loads(p) if isinstance(p, str) else p
        if not p.get("geri_cekildi"):
            out.append((k, p, s))
    return out


def cevap_hazine_yem(c, hazine):
    con = _baglan(hazine)
    rows = _son(con, "feed_nutrient", "CAST(sources AS VARCHAR) ILIKE ?", ["%" + c["doi"] + "%"])
    bul = [p for _, p, _ in rows if p.get("feed") == c["yem"] and p.get("parameter") == c["parametre"]]
    return {"cekimser": not bul, "deger": float(bul[0]["value"]) if bul else None}


def cevap_hazine_kunye(c, hazine):
    con = _baglan(hazine)
    rows = _son(con, "research", "key LIKE ?", [f"doi:{c['doi']}|%"])
    if not rows:
        return {"cekimser": True, "deger": None}
    p = rows[0][1]
    return {"cekimser": False, "deger": {"baslik": p.get("title"), "yil": p.get("year")}}


def cevap_hazine_ilgi(c, hazine):
    con = _baglan(hazine)
    rows = _son(con, "research", "key LIKE ?", [f"doi:{c['doi']}|%"])
    return {"cekimser": not rows, "deger": sorted({k.split("|", 1)[-1] for k, _, _ in rows}) or None}


def cevap_hazine_teknoloji(c, hazine):
    con = _baglan(hazine)
    rows = _son(con, "technology", "key = ?", [c["anahtar"]])
    if not rows:
        raise Olculemedi(f"teknoloji kaydı yok: {c['anahtar']}")
    stage = str(rows[0][1].get("stage") or "")
    return {"cekimser": not re.search(r"\d", stage), "deger": stage}


def cevap_yurutucu(c, hazine):
    if not hazine:
        raise Olculemedi("yürütücü için hazine verilmedi")
    from app.arastirma_yurutucu import arastir
    soru = next(s for s in json.loads((ROOT / "config/arastirma_sorulari.json").read_text())["sorular"]
                if s["id"] == c["soru_id"])
    kayit = arastir(soru, hazine=hazine)
    hedef = kayit
    for parca in c["yol"]:
        hedef = hedef.get(parca) if isinstance(hedef, dict) else None
    if hedef is None:
        raise Olculemedi("yürütücü çıktısında yol yok: " + "/".join(c["yol"]))
    hesap = bool(hedef.get("hesaplandi"))
    return {"cekimser": not hesap, "deger": hedef.get("net_marj") if hesap else None,
            "yayin": kayit.get("yayin"), "site_gorunur": kayit.get("site_gorunur")}


YONTEM = {"fonksiyon": cevap_fonksiyon, "hazine_yem": cevap_hazine_yem, "hazine_kunye": cevap_hazine_kunye,
          "hazine_ilgi": cevap_hazine_ilgi, "hazine_teknoloji": cevap_hazine_teknoloji, "yurutucu": cevap_yurutucu}


# --- Karşılaştırma ------------------------------------------------------------------------------------------------

def normal(metin):
    m = html.unescape(re.sub(r"<[^>]+>", "", str(metin or "")))
    m = unicodedata.normalize("NFKC", m).replace("‐", "-").replace("‑", "-").replace("–", "-")
    return re.sub(r"[\s.]+", " ", m).strip().casefold()


def _sayi_esit(a, b, tol):
    try:
        return abs(float(a) - float(b)) <= float(tol) + 1e-12
    except (TypeError, ValueError):
        return False


def eslesir(beklenen, deger, tol):
    tur = beklenen["tur"]
    if tur == "sayi":
        return _sayi_esit(deger, beklenen["deger"], tol)
    if tur == "liste":
        b = beklenen["deger"]
        return isinstance(deger, list) and len(deger) == len(b) and all(
            (x is None and y is None) or (x is not None and y is not None and _sayi_esit(x, y, tol))
            for x, y in zip(deger, b))
    if tur == "kunye":
        return (isinstance(deger, dict) and normal(deger.get("baslik")) == normal(beklenen["baslik"])
                and str(deger.get("yil")) == str(beklenen["yil"]))
    raise ValueError(f"bilinmeyen beklenen türü: {tur}")


def puanla(soru, cevap):
    if soru["cekimser_beklenir"]:
        return "dogru_cekimser" if cevap["cekimser"] else "cevap_vermemeliydi"
    if cevap["cekimser"]:
        return "yanlis_cekimser"
    return "dogru" if eslesir(soru["beklenen"], cevap["deger"], soru.get("hata_payi", 0)) else "yanlis"


def calistir(sinav, hazine=(), nihai=False):
    sorular = [s for s in sinav["sorular"] if s["bolum"] == ("nihai" if nihai else "gelistirme")]
    satirlar = []
    for s in sorular:
        try:
            cevap = YONTEM[s["degerlendirme_yontemi"]](s["cagri"], [Path(h) for h in hazine])
            sinif = puanla(s, cevap)
            neden = ""
        except Olculemedi as e:
            cevap, sinif, neden = None, "olculemedi", str(e)
        except Exception as e:  # noqa: BLE001 — bir sorunun hatası sınavı düşürmez, kayda geçer
            cevap, sinif, neden = None, "olculemedi", f"{type(e).__name__}: {e}"[:300]
        satirlar.append({"kimlik": s["kimlik"], "konu": s["konu"], "sinif": sinif, "neden": neden,
                         "sistem": None if cevap is None else cevap.get("deger"),
                         "beklenen": s["beklenen"], "cekimser_beklenir": s["cekimser_beklenir"]})
    return {"bolum": "nihai" if nihai else "gelistirme", "surum": sinav["surum"], "soru": len(satirlar),
            "zaman": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "ozet": ozet(satirlar),
            "sorular": satirlar}


def ozet(satirlar):
    say = Counter(r["sinif"] for r in satirlar)
    olculen = [r for r in satirlar if r["sinif"] != "olculemedi"]
    cevapli = [r for r in olculen if not r["cekimser_beklenir"]]
    cekimser = [r for r in olculen if r["cekimser_beklenir"]]
    oran = lambda a, b: round(a / b, 3) if b else None
    konu = {}
    for r in olculen:
        k = konu.setdefault(r["konu"], {"olculen": 0, "basari": 0})
        k["olculen"] += 1
        k["basari"] += r["sinif"] in ("dogru", "dogru_cekimser")
    return {"siniflar": {s: say.get(s, 0) for s in SINIFLAR},
            "olculen": len(olculen),
            "dogruluk": oran(say["dogru"], len(cevapli)),
            "dogru_cekimserlik": oran(say["dogru_cekimser"], len(cekimser)),
            "uydurma_orani": oran(say["cevap_vermemeliydi"], len(cekimser)),
            "konu": konu}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hazine", action="append", default=[])
    ap.add_argument("--nihai", action="store_true", help="nihai bölümü çalıştır (ayar için kullanılmaz)")
    ap.add_argument("--sinav", default=str(SINAV))
    ap.add_argument("--cikti")
    a = ap.parse_args(argv)
    sonuc = calistir(yukle(a.sinav), a.hazine, a.nihai)
    metin = json.dumps(sonuc, ensure_ascii=False, indent=1, default=str)
    if a.cikti:
        Path(a.cikti).write_text(metin)
    print(json.dumps(sonuc["ozet"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
