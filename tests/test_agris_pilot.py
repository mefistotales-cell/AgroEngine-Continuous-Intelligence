"""AGRIS pilotu (ağ yok): ilk koşu, zamanlama kapısı, sınır, mükerrer DOI, güncellenen kayıt, bot engeli, ölçüm."""
import json
from datetime import date

import duckdb

from app import agris_kanali as ak
from app import agris_pilot as ap
from app import knowledge

KOK = "https://agris.fao.org"


def kayit_url(pid, i):
    return f"{KOK}/search/en/providers/{pid}/records/{i:024x}"


def sayfa(baslik, doi=None):
    d = f'<a href="https://doi.org/{doi}">doi</a>' if doi else ""
    return f'<html><meta name="citation_title" content="{baslik}"><meta name="citation_author" content="Yazar, A.">{d}</html>'


class Sahte:
    """agris_kanali.Istemci yerine: site haritası dizini, haritalar ve kayıt sayfaları sözlükten."""

    def __init__(self, kayitlar, engel_sonra=None):
        self.istek, self.kayitlar, self.engel_sonra = 0, kayitlar, engel_sonra  # kayitlar: {url: (lastmod, sayfa)}

    def getir(self, url, sinir, ilk_bayt=False):
        self.istek += 1
        if url == KOK + "/sitemap.xml":
            pids = sorted({u.split("/providers/")[1].split("/")[0] for u in self.kayitlar})
            return "".join(f"<sitemap><loc>{KOK}/sitemaps/agris_sitemap_{p}_0.xml</loc></sitemap>" for p in pids).encode()
        if "/sitemaps/" in url:
            pid = url.split("agris_sitemap_")[1].split("_")[0]
            return "".join(f"<url><loc>{u}</loc><lastmod>{lm}</lastmod></url>"
                           for u, (lm, _) in self.kayitlar.items() if f"/providers/{pid}/" in u).encode()
        if self.engel_sonra is not None:
            self.engel_sonra -= 1
            if self.engel_sonra < 0:
                raise ak.Engellendi("bot doğrulama sayfası: " + url)
        return self.kayitlar[url][1].encode()


CFG = {"haftalik_acik": False, "aralik_gun": 7, "kosu_siniri": 3, "ilk_pencere_gun": 30,
       "saglayicilar": [{"kimlik": "1", "ad": "A", "neden": "x"}, {"kimlik": "2", "ad": "B", "neden": "y"}],
       "konular": {"sulama": ["irrigation", "sulama"], "sut_yem_maliyeti": ["dairy", "silage"]}}


def veri():
    return {
        kayit_url(1, 1): ("2026-12-10", sayfa("Drip irrigation of maize", "10.1/abc")),
        kayit_url(1, 2): ("2026-12-09", sayfa("Wheat rust genetics")),
        kayit_url(1, 3): ("2025-01-01", sayfa("Old irrigation study")),       # pencere dışı
        kayit_url(2, 4): ("2026-12-11", sayfa("Silage quality for dairy cows")),
        kayit_url(2, 5): ("2026-12-08", sayfa("Süt sığırlarında sulama suyu")),
    }


def kos(tmp, ist, cfg=CFG, bugun=date(2026, 12, 13), arsiv=None, zorla=False):
    return ap.kos(tmp / "durum", tmp / "out", arsiv, cfg=cfg, ist=ist, bugun=bugun, zorla=zorla)


def tohum(tmp):
    return json.loads((tmp / "out" / "agris-seed.json").read_text())["entries"]


def test_ilk_kosu_sinir_konu_ve_anahtar(tmp_path):
    r = kos(tmp_path, Sahte(veri()))
    assert r["calisti"] and r["neden"] == "ilk koşu" and r["okunan"] == 3  # koşu sınırı 3; pencere dışı aday değil
    assert r["aday"] == 4
    girdi = [e for e in tohum(tmp_path) if e["kind"] == "research"]
    keys = {e["key"] for e in girdi}
    assert "doi:10.1/abc|agris" in keys and f"agris:{4:024x}" in keys
    for e in girdi:  # hazinenin kayıt kuralından geçer; aday künye, bulgu yok, Crossref için yazar alanı yok
        knowledge.entry(e["kind"], e["key"], e["payload"], e["sources"], e["origin"])
        assert e["origin"] == "science" and e["payload"]["durum"] == "aday" and "authors" not in e["payload"]
        assert e["payload"]["finding"].startswith("künye")
    olcum = [e for e in tohum(tmp_path) if e["kind"] == "source_reliability"][0]["payload"]
    assert olcum["ilgili"] + olcum["ilgisiz"] == olcum["okunan"] == 3


def test_zamanlama_kapali_ikinci_kosu_yok(tmp_path):
    kos(tmp_path, Sahte(veri()))
    r = kos(tmp_path, Sahte(veri()), bugun=date(2026, 12, 25))
    assert not r["calisti"] and "kapalı" in r["neden"]


def test_haftalik_yalniz_yeni_ve_guncellenen(tmp_path):
    db = tmp_path / "h.duckdb"
    kos(tmp_path, Sahte(veri()), cfg={**CFG, "kosu_siniri": 10})
    knowledge.store(db, [knowledge.entry(e["kind"], e["key"], e["payload"], e["sources"], e["origin"]) for e in tohum(tmp_path)],
                    "2026-12-13")
    cfg = {**CFG, "haftalik_acik": True, "kosu_siniri": 10}
    assert not kos(tmp_path, Sahte(veri()), cfg=cfg, bugun=date(2026, 12, 16), arsiv=db)["calisti"]  # 7 gün dolmadı
    v = veri()
    v[kayit_url(2, 4)] = ("2026-12-18", sayfa("Silage quality for dairy cows (revised)"))  # güncellendi
    v[kayit_url(1, 6)] = ("2026-12-19", sayfa("Deficit irrigation in cotton"))           # yeni
    ist = Sahte(v)
    r = kos(tmp_path, ist, cfg=cfg, bugun=date(2026, 12, 20), arsiv=db)
    assert r["calisti"] and r["okunan"] == 2 and r["yeni"] == 1 and r["guncellenen"] == 1
    assert r["ilgisiz"] == 0  # önceki koşudaki ilgisiz kayıt (buğday pası) yeniden okunmadı


def test_mukerrer_doi_yazilmaz(tmp_path):
    db = tmp_path / "h.duckdb"
    p = {"title": "Drip irrigation of maize", "subjects": ["sulama"], "finding": "künye", "location": "x", "design": "y",
         "doi": "10.1/ABC"}
    knowledge.store(db, [knowledge.entry("research", "doi:10.1/abc|gap-1", p, ["https://doi.org/10.1/abc"], "science")],
                    "2026-12-01")
    r = kos(tmp_path, Sahte(veri()), cfg={**CFG, "kosu_siniri": 10}, arsiv=db)
    assert r["mukerrer_doi"] == 1
    assert "doi:10.1/abc|agris" not in {e["key"] for e in tohum(tmp_path)}


def test_bot_engeli_durur_okunanlari_yazar(tmp_path):
    r = kos(tmp_path, Sahte(veri(), engel_sonra=1), cfg={**CFG, "kosu_siniri": 10})
    assert r["engel"] and r["okunan"] == 1
    assert [e for e in tohum(tmp_path) if e["kind"] == "source_reliability"][0]["payload"]["fetch"] == "engel"


def test_olcum_haftalik_sonuc(tmp_path):
    db = tmp_path / "h.duckdb"
    kos(tmp_path, Sahte(veri()), cfg={**CFG, "kosu_siniri": 10})
    ents = [knowledge.entry(e["kind"], e["key"], e["payload"], e["sources"], e["origin"]) for e in tohum(tmp_path)]
    knowledge.store(db, ents, "2026-12-13")
    # zincirin tam metin sürümü: aynı anahtar, işlenebilir tam metin + B3
    e = next(x for x in ents if x["key"] == "doi:10.1/abc|agris")
    yeni = {**e["payload"], "fulltext": {"processable": True}, "science_level": "B3", "revision": 2}
    knowledge.store(db, [knowledge.entry("research", e["key"], yeni, e["sources"], "science")], "2026-12-14")
    h = ap.olcum(db)["haftalar"]["2026-12-13"]
    assert h["okunan"] == 4 and h["ilgili"] == 3 and h["hazinede"] == 3
    assert h["kullanilabilir_tam_metin"] == 1 and h["dogrulanmis_veri"] == 1
    with duckdb.connect(str(db), read_only=True) as c:
        assert c.execute("SELECT count(DISTINCT key) FROM knowledge_entries WHERE payload->>'kaynak'='agris'").fetchone()[0] == 3


def test_konu_kelime_siniri():
    s = {"sulama": ["irrigation"], "gubreleme": ["urea"]}
    assert ap.konular({"baslik": "Irrigation scheduling"}, s) == ["sulama"]
    assert ap.konular({"baslik": "Ureaplasma infection"}, s) == []
