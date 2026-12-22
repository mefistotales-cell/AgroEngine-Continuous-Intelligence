"""Ek araştırma kanalları: cevapsız kalan soruları haftada bir sekiz açık katalogda arar (yalnız üstveri, yapay zekâ yok).

Neden var (22 Aralık 2026): sekiz okuyucu yazılmış ve denenmişti, ama hiçbir yerden çağrılmıyordu. Soru taraması yalnız
OpenAlex'e bakar; 7.000 sorunun 1.854'ü orada cevap bulamadı. Bu adım o soruları öteki kataloglarda arar.

- Her hafta sıradaki 40 cevapsız soru sorulur. Kanallar ayrı sitelerdir; yan yana çalışır, her birinin hızı kendi okuyucusundadır.
- Başlığında sorunun ürünü ve konusu geçmeyen kayıt ile konu kapısından (app/konu_kapisi.py) geçmeyen kayıt alınmaz.
- DOI'si olan yayın hafızaya künye olarak girer; bulgusunu künye okuyucu (app/kunye_okuyucu.py) yazar. Hafızada olan DOI yeniden girmez.
- Veri kümesi hafızaya girmez, raporda aday olarak durur. CSIRO "ai-train=no" der: kayıtları hiç hafızaya girmez, yapay zekâya gitmez.
- Lisansı belli olmayan aday "lisans_belirsiz" yazılır ve doğrulanmış sayılmaz.

Kullanım: python -m app.ek_kanallar <çıktı klasörü> --hazine research.duckdb
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import time

from app import (crossref_oneki, csiro_dap, data_gov_au, datacite_osf, gbif_veri, knowledge, konu_kapisi, oft_arama, openaire_arama,
                 rda_kayitlari, soru_talimati)
from app.cozum_kesfi import _kokler

V2_KATMAN = "Kaynak keşfi"
HAFTALIK, SONUC, BUTCE_SN, EN_COK_HATA, EN_COK_ADAY = 40, 10, 300, 3, 120
GENEL = _kokler(["turkey turkish türkiye farm farms farmer farmers farming producer grower production crop agriculture area region expansion "
                 "effect impact analysis factors study case value rate change comparison performance growth causes country challenges use "
                 "early period estimation management system development research successful reasons abandonment limiting critical"])
# Sorunun asıl konusu varken tek başına ilgi göstermeyen sözcükler ("grape berry quality", "biological control" sorusunun cevabı değildir)
ZAYIF = _kokler(["economic loss losses profitability quality natural survey fruit damage fertility reproduction mortality failure yield harvest feed "
                 "mediterranean income margin share cost"])
# Tek başına yeten asıl konular; öteki üç ve daha çok sözcüklü soruda iki eşleşme aranır.
GUCLU = _kokler(["pest disease insect weed postharvest salinity drought frost irrigation climate mycotoxin insurance"])
# Sözcükleri ayrı ayrı başka anlama gelen ikililer tek kavramdır: "control system" biyolojik mücadele, "neural contract" sözleşmeli tarım değildir.
BILESIK = {
    "biological control": r"biological(ly)?[ -](\w+ ){0,2}control|biocontrol|natural enem|parasitoid|predator",
    "heat stress": r"(heat|thermal)[ -](stress|load|toleran)|hot (climate|weather|condition)|high (ambient )?temperature",
    "contract farming": r"contract (farm|grow|produc|agric)|contract-farm|outgrower",
    "remote sensing": r"remote(ly)?[ -]sens|satellite|\buavs?\b|\bdrones?\b|unmanned aerial|hyperspectral|multispectral|\bndvi\b",
    "precision agriculture": r"precision (agri|farm|irrig|fertil|manag|spray|livestock)|variable[ -]rate|site[ -]specific|smart farm",
}
KUNYE = "künye: bulgu metni okunmadı; editör ya da tam metin incelemesi gerekir"
YAYIN_TURU = frozenset({"journal-article", "proceedings-article", "book-chapter", "report", "posted-content",
                        "Preprint", "JournalArticle", "ConferencePaper", "Report", "Text"})
# kanal → (arama, yayın verir mi). Yayın vermeyen kanalın kaydı DOI'si olsa da hafızaya girmez.
KANALLAR = {
    "openaire_arama": (lambda s, ist=None: openaire_arama.ara(s, ist, boyut=SONUC), True),
    "crossref_oneki": (lambda s, ist=None: crossref_oneki.ara("asabe", s, ist, boyut=SONUC), True),
    "datacite_osf": (lambda s, ist=None: datacite_osf.ara(s, ist, en_cok_sayfa=1, boyut=SONUC), True),
    "gbif_veri": (lambda s, ist=None: gbif_veri.ara(s, ist, boyut=SONUC), False),
    "csiro_dap": (lambda s, ist=None: csiro_dap.ara(s, ist, boyut=SONUC), False),
    "data_gov_au": (lambda s, ist=None: data_gov_au.ara(s, ist, boyut=SONUC), False),
    "oft_arama": (lambda s, ist=None: oft_arama.ara(s, ist, boyut=SONUC), False),
    "rda_kayitlari": (lambda s, ist=None: rda_kayitlari.ara(s, istemci=ist, boyut=SONUC), False),
}


def konu_kokleri(q) -> set[str]:
    """Sorunun ürün ve genel sözcükler ("production", "farmers", "Turkey") dışındaki konu sözcükleri."""
    return _kokler([q["arama"]]) - _kokler([q["urun"]]) - GENEL


def acik_sorular(gun: date, adet=HAFTALIK) -> list[dict]:
    """Soru talimatının cevap bulamadığı sorulardan bu haftanın payı. Konu sözcüğü olmayan soru başlıktan eşleştirilemez, sorulmaz."""
    cevapsiz = set(json.loads((soru_talimati.VERI / "ozet.json").read_text(encoding="utf-8"))["cevapsiz"])
    liste = [q for q in soru_talimati.tum_sorular() if q["no"] in cevapsiz and konu_kokleri(q)]
    adim = max(1, -(-len(liste) // adet))  # komşu sorular aynı konudadır; her haftanın payı listenin tamamına yayılır
    return liste[gun.toordinal() // 7 % adim::adim]


def ilgili(q, baslik) -> bool:
    """Başlıkta sorunun ürünü ve konusu geçer; ürünü olmayan soruda iki konu sözcüğü. "Rice production" tek başına
    "çiftçi çeltiği neden bırakıyor" sorusunun cevabı değildir."""
    konu = konu_kokleri(q)
    asil = konu - ZAYIF or konu
    ortak = asil & _kokler([baslik])
    bilesik = [kalip for ad, kalip in BILESIK.items() if ad in q["arama"].lower()]
    if bilesik:
        konusu = any(re.search(kalip, baslik, re.I) for kalip in bilesik)
    else:
        konusu = len(ortak) >= (2 if len(asil) >= 3 or not q["urun"] else 1) or bool(q["urun"] and ortak & GUCLU)
    if not konusu or not konu_kapisi.tarimsal(baslik):
        return False
    if not q["urun"]:
        return not bilesik or len(konu & _kokler([baslik])) >= 2
    if q["capa"]:
        return bool(re.search(rf"(?<![a-z])({q['capa']})", baslik, re.I))
    urun = q["urun"].split()  # üç sözcüğe kadar hepsi, daha uzun adda dörtte üçü ("electronic nose", "electronic ear tag" değildir)
    gecen = sum(bool(re.search(rf"(?<![a-z]){re.escape(w[:5])}", baslik, re.I)) for w in urun)
    return gecen >= (len(urun) if len(urun) <= 3 else 0.75 * len(urun))


def metinler(q) -> list[str]:
    """Sorunun arama metni; katalog bütün sözcükleri birden arayıp boş dönerse sırayla kısaltılmışı: ürün + ilk konu sözcüğü, ürün."""
    urun = q["urun"]
    konu = [w for w in q["arama"].split() if _kokler([w]) & konu_kokleri(q)]
    kisa = [" ".join([urun, *konu[:1]]), urun] if urun else [" ".join(konu[:2])]
    return list(dict.fromkeys(x for x in [q["arama"], *kisa] if x))


def kanal_tara(ad, sorular, bitis, istemci=None) -> dict:
    """Bir kanalda soruları sırayla arar. Üst üste üç hatada kanal kesik sayılır; bulunanlar kalır."""
    ara, _ = KANALLAR[ad]
    r, bulunan, ust_uste, bellek = {"soru": 0, "istek": 0, "kayit": 0, "ilgili": 0, "hata": None}, [], 0, {}
    for q in sorular:
        if time.monotonic() > bitis:
            r["hata"] = "süre doldu"
            break
        for metin in metinler(q):
            if metin not in bellek:
                r["istek"] += 1
                try:
                    bellek[metin] = ara(metin, istemci)
                except Exception as h:  # noqa: BLE001 — beklenmeyen yanıt biçimi öteki kanalları durdurmaz
                    bellek[metin] = {"kayitlar": [], "hata": f"{type(h).__name__}: {h}"[:200]}
            c = bellek[metin]
            if c["kayitlar"] or c["hata"]:
                break
        r["soru"] += 1
        r["kayit"] += len(c["kayitlar"])
        uygun = [(q, k) for k in c["kayitlar"] if ilgili(q, k["baslik"])]
        r["ilgili"] += len(uygun)
        bulunan += uygun
        ust_uste = ust_uste + 1 if c["hata"] else 0
        if c["hata"]:
            r["hata"] = c["hata"]
            if ust_uste >= EN_COK_HATA:
                break
    return {**r, "bulunan": bulunan}


def _doi(k) -> str:
    d = str(k.get("doi") or "").strip().lower().removeprefix("https://doi.org/")
    return d if re.fullmatch(r"10\.\d{4,9}/\S+", d) else ""


def kunye(ad, q, k):
    d = _doi(k)
    return knowledge.entry("research", f"kanal:{d}|{q['sorun'] or 'genel'}", {
        "title": k["baslik"], "subjects": [q["urun"] or q["sorun"] or "genel"], "finding": KUNYE, "location": "belirtilmedi",
        "design": f"yayın üstverisi ({ad})", "doi": d, "venue": k.get("kaynak"), "year": k.get("yil"), "verification": "künye",
        "questions": [q["soru"]],
        **({"gorev_id": f"sor-{q['sorun']}-202612-q{q['no']:03d}", "sorun": q["soru"]} if q["sorun"] else {})},
        [f"https://doi.org/{d}"], origin="science")


def calistir(out, hazine, gun=None, istemciler=None, butce_sn=BUTCE_SN) -> dict:
    gun = gun or datetime.now(timezone.utc).date()
    sorular, bitis = acik_sorular(gun), time.monotonic() + butce_sn
    with ThreadPoolExecutor(len(KANALLAR)) as havuz:
        sonuc = dict(zip(KANALLAR, havuz.map(lambda ad: kanal_tara(ad, sorular, bitis, (istemciler or {}).get(ad)), KANALLAR)))
    # Geri çekilmiş kayıt da "var" sayılır: bir kez çekilen yayın başka kanaldan geri gelmez.
    var = {_doi(e["payload"]) for e in knowledge.latest(hazine, ["research"], include_withdrawn=True)}
    kunyeler, adaylar, gorulen = [], [], set()
    for ad, r in sonuc.items():
        r["kunye"] = r["aday"] = r["hafizada_var"] = 0
        for q, k in r.pop("bulunan"):
            yayin = KANALLAR[ad][1] and _doi(k) and k.get("tur", "journal-article") in YAYIN_TURU
            kimlik = _doi(k) or k.get("adres") or k["baslik"].lower()
            if yayin and kimlik in var:
                r["hafizada_var"] += 1
            elif kimlik not in gorulen and knowledge.valid_source(f"https://doi.org/{_doi(k)}" if yayin else k.get("adres") or "https://doi.org/"):
                if yayin:
                    kunyeler.append(kunye(ad, q, k))
                    r["kunye"] += 1
                else:
                    adaylar.append({"kanal": ad, "baslik": k["baslik"][:200], "adres": k.get("adres"), "lisans": (k.get("lisans") or "lisans_belirsiz")[:80],
                                    "atif": (k.get("atif") or "")[:300], "soru": q["soru"][:200]})
                    r["aday"] += 1
            gorulen.add(kimlik)
    yazilan = knowledge.store(hazine, kunyeler, gun.isoformat()) if kunyeler else {}
    toplam = {a: sum(r[a] for r in sonuc.values()) for a in ("istek", "kayit", "ilgili", "kunye", "aday")}
    rapor = {"gun": gun.isoformat(), "soru": len(sorular), "ilk_soru": sorular[0]["no"] if sorular else None, **toplam,
             "uretim": toplam["kunye"] + toplam["aday"], "kanallar": sonuc, "hafiza": yazilan, "adaylar": adaylar[:EN_COK_ADAY],
             "uyari": "Adaylar üstveridir; içerik okunmadı, doğrulanmadı. CSIRO kayıtları yapay zekâya verilmez.", "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "ek-kanallar.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if sorular and not toplam["kayit"] and all(r["hata"] for r in sonuc.values()):
        raise SystemExit("ek kanallar: hiçbir kanal okunamadı")
    return rapor


def main(argv=None):
    p = argparse.ArgumentParser(description="Cevapsız soruları sekiz açık katalogda arar (yalnız üstveri, yayın yok)")
    p.add_argument("out")
    p.add_argument("--hazine", required=True)
    p.add_argument("--butce-sn", type=int, default=BUTCE_SN)
    a = p.parse_args(argv)
    r = calistir(a.out, a.hazine, butce_sn=a.butce_sn)
    print("EK_KANALLAR " + json.dumps({k: v for k, v in r.items() if k != "adaylar"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
