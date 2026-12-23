"""5.000 soruluk araştırma talimatı (editör isteği, 22 Aralık 2026): geniş soru listesi, toplu arama ve hazineye kayıt.

`config/soru_talimati.json`: 300 soru elle yazıldı (31 çiftçi sorununa bağlı); 4.700 soru ürün × soru kalıbı düzeninden
üretilir (bitki, hayvan, su ürünleri, arıcılık, genel konular). Aynı yapılandırma her zaman aynı 5.000 soruyu verir.

  tara   : her soru OpenAlex'te bir kez aranır (kaldığı yerden sürer).
  gunluk : sunucu her gün sıradaki 280 soruyu yeni yayınlar için arar, bulguyu hazineye yazar (7.000 soru 25 günde döner).

Sebep-sonuç konuları (editör isteği, 22 Aralık 2026): `config/sebep_sonuc.json` ile 2.000 soru daha (no 5001-7000). 988'i TÜİK
il-ürün verisindeki gerçek değişimden seçilir (`scripts/il_urun_konulari.py`), kalanı hayvancılık, teknoloji, makine ve tesisat.
İl-ürün sorusu önce o ilin adıyla aranır; bulgu yoksa ürünün genel nedeni aranır.
  derle  : sıkı ölçüyle elenir ve `datasets/soru_talimati/` altına yazılır: bulgular.jsonl.gz, ozet.json.
  kayitlar: bulgular bilgi hazinesi kaydı olur (app/knowledge.py). Doğrulama düzeyi "künye": özet cümlesidir, tam metin
            okunmamıştır; doğrulanmış bilgi sayılmaz. Yayın yok.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import gzip
import json
import os
from pathlib import Path
import re

from app.cozum_kesfi import _kokler

V2_KATMAN = "Veri toplama"
ROOT = Path(__file__).resolve().parents[1]
AYAR = ROOT / "config" / "soru_talimati.json"
VERI = ROOT / "datasets" / "soru_talimati"
SEBEP_SONUC = ROOT / "config" / "sebep_sonuc.json"
SORU_SAYISI, SEBEP_SONUC_SAYISI, ORAN, SORU_BASI, GUNLUK = 5000, 2000, 0.6, 2, 280
EN_COK_GUNLUK = 560  # üretim düşünce bilgi bekçisi (app/bilgi_bekcisi.py) günlük soruyu buraya kadar çıkarır
SADE = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
TURKIYE = re.compile(r"turk(ey|iye|ish)\b|türkiye|anatolia|çukurova", re.I)


# Sonuç değil, çalışmanın ne yaptığını anlatan cümle ("the present study deals with…", "trials were conducted to…").
YONTEM = re.compile(
    r"\b(this|the present|the current|our|present) (study|paper|work|research|article|review|experiment|investigation)\b[^.]{0,40}\b"
    r"(aim|deal|investigat|examin|evaluat|assess|explor|review|focus|analy[sz]|present|discuss|describ|attempt|seek|was (conduct|carried|undertaken))"
    r"|\b(was|were) (conducted|carried out|undertaken|performed|designed|initiated)\b|\b(aim|objective|purpose|goal)s? (of|was|were|is)\b"
    r"|\bwe (aimed|investigated|examined|evaluated|assessed|studied|tested|compared)\b", re.I)
SONUC = re.compile(r"\b(found|show(s|ed|n)?|reveal|result(s|ed)|indicat|demonstrat|conclud|suggest)", re.I)


def _bas(s):
    return {"i": "İ", "ı": "I"}.get(s[0], s[0].upper()) + s[1:]


def sorular(ayar=None) -> list[dict]:
    """5.000 soru: [{no, tur, soru, arama, grup, urun, sorun, capa}]. Aynı soru ya da arama ikinci kez girmez."""
    a = ayar or json.loads(AYAR.read_text(encoding="utf-8"))
    out = [{"no": q["no"], "tur": q["tur"], "soru": q["soru"], "arama": q["arama"], "grup": "sorun", "urun": "",
            "sorun": q["sorun"], "capa": a["capalar"][q["sorun"]]} for q in a["cekirdek"]]
    soru_g, arama_g = {q["soru"] for q in out}, {q["arama"].lower() for q in out}
    for g in a["gruplar"]:
        for tur, soru, arama in a["kaliplar"][g["kalip"]]:
            for ad, en in g["urunler"]:
                s, x = soru.replace("{U}", _bas(ad)), arama.replace("{e}", en)
                if s in soru_g or x.lower() in arama_g:
                    continue
                soru_g.add(s)
                arama_g.add(x.lower())
                out.append({"no": len(out) + 1, "tur": tur, "soru": s, "arama": x, "grup": g["ad"], "urun": en, "sorun": None,
                            "capa": None if g["ad"] == "genel" else re.escape(en).replace(r"\ ", r"[\s-]+")})
    return out


def _da(ad):
    """Bulunma eki: Konya'da, Mersin'de, Yozgat'ta, Tokat'ta."""
    unlu = [h for h in ad.lower() if h in "aıoueiöü"][-1]
    return f"{ad}'{'t' if ad[-1] in 'fstkçşhp' else 'd'}{'a' if unlu in 'aıou' else 'e'}"


def sebep_sonuc_sorulari() -> list[dict]:
    a = json.loads(SEBEP_SONUC.read_text(encoding="utf-8"))
    kacis = lambda en: re.escape(en).replace(r"\ ", r"[\s-]+")
    out = []

    def ekle(tur, soru, arama, grup, urun, capa=None, **ek):
        out.append({"no": SORU_SAYISI + len(out) + 1, "tur": tur, "soru": soru, "arama": arama, "grup": grup, "urun": urun,
                    "sorun": None, "capa": capa, **ek})
    en = {u[0]: u[1] for u in a["urunler"]}
    with open(VERI / "il_urun_konulari.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            e = en[r["urun"]]
            soru, yerel, genel = a["sinyaller"][r["sinyal"]]
            # Dal adı iki sözcüklüyse yayın çoğu kez yalnız ürün adını kullanır (sweet cherry → cherry).
            ekle("turkiye", soru.replace("{I}", _da(r["il"])).replace("{u}", r["urun"]),
                 yerel.replace("{e}", e).replace("{il}", r["il"].translate(SADE)), "il-ürün", e, kacis(e),
                 yedek=genel.replace("{e}", e), veri={k: r[k] for k in ("il", "sinyal", "eski", "yeni")})
    for ad, e in a["hayvanlar"]:
        for nad, nen in a["hayvan_nedenleri"]:
            for ead, een in a["hayvan_etkileri"]:
                ekle("neden", f"{_bas(ad)} {nad} {ead} nasıl etkiliyor, nedeni ne?", f"{e} {nen} {een}", "hayvancılık", e, kacis(e))
    for grup, liste, kalip in (("teknoloji", "teknolojiler", "teknoloji_kaliplari"),
                               ("makine-tesisat", "makine_tesisat", "makine_tesisat_kaliplari")):
        for ad, e in a[liste]:
            for tur, soru, arama in a[kalip]:
                ekle(tur, soru.replace("{U}", _bas(ad)), arama.replace("{e}", e), grup, e)
    return out


def ek_sorular(ayar=None) -> list[dict]:
    """Listeye sonradan giren sorunların elle yazılmış soruları. Numaraları sona eklenir: sorulmuş soruların kaydı numaraya bağlıdır."""
    a = ayar or json.loads(AYAR.read_text(encoding="utf-8"))
    return [{"no": q["no"], "tur": q["tur"], "soru": q["soru"], "arama": q["arama"], "grup": "sorun", "urun": "",
             "sorun": q["sorun"], "capa": a["capalar"][q["sorun"]]} for q in a["cekirdek_ek"]]


def tum_sorular() -> list[dict]:
    return sorular() + sebep_sonuc_sorulari() + ek_sorular()


def ele(q, adaylar) -> list[dict]:
    """Soruya gerçekten değen yayınlar: ürün başlıkta ya da en az iki kez geçer, arama sözcüklerinin çoğu tutar, Türkiye
    sorusunda yayın Türkiye'yle ilgilidir. `bulgu`: sorunun konusuna değen sonuç cümleleri (yoksa boş)."""
    kok, urun_kok = _kokler([q["arama"]]) - {"turke", "türki"}, _kokler([q["urun"]])
    capa = re.compile(rf"(?<![a-z])({q['capa']})", re.I) if q["capa"] else None
    out = []
    for a in adaylar:
        ham = f"{a.get('baslik') or ''} {a.get('ozet') or ''}"
        var = _kokler([ham])
        if capa and not capa.search(a.get("baslik") or "") and len(capa.findall(ham)) < 2:
            continue
        if not capa and len(urun_kok & var) < min(2, len(urun_kok)):
            continue
        if q["tur"] == "turkiye" and not (TURKIYE.search(ham) or "TR" in (a.get("ulkeler") or [])):
            continue
        if len(kok & var) < ORAN * len(kok):
            continue
        bulgu = [c for c in a.get("cozumler") or [] if (kok - urun_kok) & _kokler([c["cumle"]])
                 and (SONUC.search(c["cumle"]) or not YONTEM.search(c["cumle"]))]
        # Sonuç cümlesi öneriden önce gelir; sonra soruya en çok değen cümle, eşitlikte ölçülmüş etki.
        bulgu.sort(key=lambda c: (c["tur"] == "oneri", -len(kok & _kokler([c["cumle"]])), c["tur"] != "olculmus_etki"))
        out.append({**a, "bulgu": bulgu})
    olcum = lambda a: sum(c["tur"] == "olculmus_etki" for c in a["bulgu"])
    return sorted(out, key=lambda a: (-olcum(a), -len(a["bulgu"]), -(a.get("yil") or 0), a["anahtar"]))


def durum(elenen) -> str:
    olculmus = [a for a in elenen if any(c["tur"] == "olculmus_etki" for c in a["bulgu"])]
    return "güçlü" if len(olculmus) > 1 else "var" if any(a["bulgu"] for a in elenen) else "zayıf" if elenen else "yok"


def ara(ist, q, t, yildan=2005) -> list[dict]:
    """Bir sorunun yayınları, sonuç cümleleriyle. OpenAlex günlük hakkı dolunca Europe PMC ve Crossref aranır.

    Erişilemezse multilingual_pilot.Erisilemedi. Ön baskı alınmaz."""
    from app import arastirma_dersleri as dersler, cozum_kesfi, multilingual_pilot as mp
    try:
        kayitlar = mp.openalex_ara(ist, q["arama"], n=10, yildan=yildan)
    except mp.Erisilemedi as ilk:
        kayitlar, cevap = [], False
        for ara_, suzgec in ((mp.europepmc_ara, ' NOT SRC:PPR NOT PUB_TYPE:"Retracted Publication"'),
                             (mp.crossref_ara, ",type:journal-article")):
            try:
                kayitlar += ara_(ist, q["arama"], n=10, yildan=yildan, suzgec=suzgec)
                cevap = True
            except (mp.Erisilemedi, ValueError, KeyError, TypeError):
                continue
        if not cevap:
            raise ilk
    return [{"anahtar": k["doi"] or k["kimlik"], **{a: k[a] for a in ("doi", "url", "baslik", "ozet", "yil", "ulkeler")},
             "cozumler": cozum_kesfi.cozum_cumleleri(k["ozet"], t)}
            for k in kayitlar
            if k["baslik"] and not dersler.dislama_eslesmesi(f"{k['baslik']} {k['ozet'] or ''}")]


def ara_ele(ist, q, t, yildan=2005, bellek=None) -> list[dict]:
    """Arar ve eler. İl-ürün sorusunda yerel bulgu yoksa genel neden aranır; aynı genel arama bellekten gelir."""
    elenen = ele(q, ara(ist, q, t, yildan))
    if q.get("yedek") and not any(a["bulgu"] for a in elenen):
        bellek = {} if bellek is None else bellek
        if q["yedek"] not in bellek:
            bellek[q["yedek"]] = ara(ist, {**q, "arama": q["yedek"]}, t, yildan)
        elenen = ele({**q, "arama": q["yedek"], "tur": "neden"}, bellek[q["yedek"]]) or elenen
    return elenen


def tara(out, kol=4, istemci=None):
    """Aranmamış soruları OpenAlex'te arar; her kol ayrı dosyaya yazar. Erişilemeyen soru yazılmaz, sonraki koşuda denenir."""
    from app import cozum_kesfi, multilingual_pilot as mp
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    biten = {d["no"] for d in _oku(out)}
    kalan = [q for q in tum_sorular() if q["no"] not in biten]

    def is_(k):
        ist, t, hata, bellek = istemci or mp.Istemci(), cozum_kesfi.terimler(), 0, {}
        with open(out / f"kol-{k}.jsonl", "a", encoding="utf-8") as f:
            for q in kalan[k::kol]:
                try:
                    adaylar = ara_ele(ist, q, t, bellek=bellek) if q.get("yedek") else ara(ist, q, t)
                except (mp.Erisilemedi, ValueError, KeyError, TypeError):
                    hata += 1
                    if hata > 20:
                        break
                    continue
                f.write(json.dumps({"no": q["no"], "aday": adaylar, **({"elendi": True} if q.get("yedek") else {})},
                                   ensure_ascii=False) + "\n")
        return hata
    with ThreadPoolExecutor(kol) as p:
        return {"aranan": len(kalan), "hata": sum(p.map(is_, range(kol)))}


def _oku(out):
    for yol in sorted(Path(out).glob("*.jsonl")):
        for satir in yol.read_text(encoding="utf-8").splitlines():
            if satir.strip():
                yield json.loads(satir)


def _bulgu_ekle(bulgular, q, elenen):
    for a in [x for x in elenen if x["bulgu"] and x.get("doi")][:SORU_BASI]:
        b = bulgular.setdefault((q["sorun"] or "", a["doi"]), {
            "doi": a["doi"], "baslik": a["baslik"][:300], "yil": a["yil"], "ulkeler": (a["ulkeler"] or [])[:5],
            "bulgu": a["bulgu"][0]["cumle"], "bulgu_turu": a["bulgu"][0]["tur"], "olculmus": sum(c["tur"] == "olculmus_etki" for c in a["bulgu"]),
            "sorular": []})
        b["sorular"].append(q["no"])


def derle(out, veri=VERI) -> dict:
    """Ham aramalardan soru başına en iyi iki bulgu. Özet saklanmaz; yalnız kısa alıntı ve kaynak."""
    ham = {d["no"]: d for d in _oku(out)}
    say, tur, grup, bulgular, cevapsiz = Counter(), {}, {}, {}, []
    for q in tum_sorular():
        if q["no"] not in ham:
            say["aranmadı"] += 1
            continue
        elenen = ham[q["no"]]["aday"] if ham[q["no"]].get("elendi") else ele(q, ham[q["no"]]["aday"])
        d = durum(elenen)
        say[d] += 1
        tur.setdefault(q["tur"], Counter())[d] += 1
        grup.setdefault(q["grup"], Counter())[d] += 1
        if d in ("zayıf", "yok"):
            cevapsiz.append(q["no"])
        _bulgu_ekle(bulgular, q, elenen)
    ozet = {"soru": len(tum_sorular()), "durum": dict(say), "tur": {k: dict(v) for k, v in tur.items()},
            "grup": {k: dict(v) for k, v in grup.items()}, "bulgu": len(bulgular), "yayin": len({k[1] for k in bulgular}),
            "cevapsiz": cevapsiz, "publish_enabled": False}
    veri = Path(veri)
    veri.mkdir(parents=True, exist_ok=True)
    metin = "".join(json.dumps(b, ensure_ascii=False, sort_keys=True) + "\n" for _, b in sorted(bulgular.items()))
    (veri / "bulgular.jsonl.gz").write_bytes(gzip.compress(metin.encode("utf-8"), mtime=0))
    (veri / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return ozet


def kayitlar(veri=VERI) -> list[dict]:
    """Bulgular → bilgi hazinesi kayıtları. Çiftçi sorununa bağlı olan, o sorunun çözüm yazısına bulgu olarak girer."""
    yol = Path(veri) / "bulgular.jsonl.gz"
    if not yol.exists():
        return []
    return _kayda([json.loads(x) for x in gzip.decompress(yol.read_bytes()).decode("utf-8").splitlines()], tum_sorular())


def _kayda(bulgular, liste) -> list[dict]:
    from app import bulgu_kapisi, knowledge, konu_kapisi
    q = {x["no"]: x for x in liste}
    out = []
    for b in bulgular:
        ilk = q[b["sorular"][0]]
        kaynak = f"https://doi.org/{b['doi']}"
        tur = bulgu_kapisi.tur(b["bulgu"], b.get("bulgu_turu", "nitel_etki"))
        if not knowledge.valid_source(kaynak) or not tur or not konu_kapisi.tarimsal(b["baslik"], b["bulgu"]):
            continue
        out.append(knowledge.entry("research", f"talimat:{b['doi']}|{ilk['sorun'] or 'genel'}", {
            "title": b["baslik"], "subjects": sorted({q[n]["urun"] or q[n]["sorun"] for n in b["sorular"]}), "finding": b["bulgu"],
            "location": "Türkiye" if "TR" in b["ulkeler"] else ", ".join(b["ulkeler"]) or "-", "design": "yayın özeti (soru talimatı)",
            "verification": "künye", "finding_type": tur, "revision": int(bulgu_kapisi.SURUM), "measured_effects": b["olculmus"], "doi": b["doi"], "year": b["yil"],
            "questions": [q[n]["soru"] for n in b["sorular"][:5]],
            **({"gorev_id": f"sor-{ilk['sorun']}-202612-q{ilk['no']:03d}", "sorun": ilk["soru"]} if ilk["sorun"] else {})},
            [kaynak], origin="science"))
    return out


def kota(yol, gun: date) -> int:
    """Bilgi bekçisinin yazdığı günlük soru sayısı; dosya yoksa, bozuksa ya da iki günden eskiyse olağan sayı."""
    try:
        k = json.loads(Path(yol).read_text(encoding="utf-8"))
        taze = 0 <= (gun - date.fromisoformat(k["gun"])).days <= 2
        return min(EN_COK_GUNLUK, max(GUNLUK, int(k["adet"]))) if taze else GUNLUK
    except (OSError, ValueError, KeyError, TypeError):
        return GUNLUK


def gunun_sorulari(liste, gun: date, adet=GUNLUK) -> tuple[int, list]:
    """(ilk sıra, sorular). Olağan sıra her gün en çok GUNLUK ilerler; fazlası listenin öbür yarısından gelir, yarının sorusu bugün harcanmaz."""
    adim = min(adet, GUNLUK)
    ilk = (gun - date(2026, 12, 23)).days * adim % len(liste)
    ek = (ilk + len(liste) // 2) % len(liste)
    cift = liste + liste
    return ilk, cift[ilk:ilk + adim] + cift[ek:ek + max(0, adet - GUNLUK)]


def gunluk(out, hazine_db, gun=None, adet=GUNLUK, istemci=None, butce_sn=720) -> dict:
    """Sıradaki soruları bu yılın ve geçen yılın yayınlarında arar; hazinede olmayan bulguyu ekler."""
    import time
    from app import cozum_kesfi, knowledge, multilingual_pilot as mp
    gun = gun or datetime.now(timezone.utc).date()
    liste, basla, bellek = tum_sorular(), time.monotonic(), {}
    ilk, sorulacak = gunun_sorulari(liste, gun, adet)
    ist, t = istemci or mp.Istemci(), cozum_kesfi.terimler()
    r, bulgular = {"gun": gun.isoformat(), "ilk_soru": ilk + 1, "kota": adet, "aranan": 0, "bulgulu": 0, "hata": 0, "yeni_bulgu": 0,
                   "publish_enabled": False}, {}
    for q in sorulacak:
        if time.monotonic() - basla > butce_sn or r["hata"] >= 10:
            break
        try:
            elenen = ara_ele(ist, q, t, gun.year - 1, bellek)
        except (mp.Erisilemedi, ValueError, KeyError, TypeError):
            r["hata"] += 1
            continue
        r["aranan"] += 1
        r["bulgulu"] += any(a["bulgu"] for a in elenen)
        _bulgu_ekle(bulgular, q, elenen)
    # Geri çekilen kayıt da bilinir: aynı hatalı cümle ertesi gün yeniden eklenmez.
    var = {e["key"] for e in knowledge.latest(hazine_db, kinds=["research"], include_withdrawn=True)} if Path(hazine_db).exists() else set()
    yeni = [e for e in _kayda(bulgular.values(), liste) if e["key"] not in var]
    if yeni:
        knowledge.store(hazine_db, yeni, gun.isoformat())
    r["yeni_bulgu"], r["ornek"] = len(yeni), [{"baslik": e["payload"]["title"], "soru": e["payload"]["questions"][0]} for e in yeni[:10]]
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "soru-taramasi.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    if not r["aranan"]:
        raise SystemExit("soru taraması: hiçbir soru aranamadı")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="5.000 soruluk araştırma talimatı (yayın yok)")
    p.add_argument("komut", choices=["say", "tara", "derle", "gunluk"])
    p.add_argument("--hazine", help="gunluk: bilgi hazinesi (research.duckdb)")
    p.add_argument("--out", default="soru-talimati")
    p.add_argument("--kol", type=int, default=4)
    a = p.parse_args(argv)
    if a.komut == "say":
        r = dict(Counter(q["grup"] for q in tum_sorular()))
    elif a.komut == "gunluk":
        r = gunluk(a.out, a.hazine, adet=kota(os.environ.get("SORU_KOTASI", ""), datetime.now(timezone.utc).date()))
    else:
        r = tara(a.out, a.kol) if a.komut == "tara" else derle(a.out)
        r.pop("cevapsiz", None)
    print(json.dumps(r, ensure_ascii=False))


if __name__ == "__main__":
    main()
