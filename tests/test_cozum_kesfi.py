"""CLC Aşama 4 — sorundan çözüme çok dilli keşif (ağ yok; sahte istemci)."""
import json
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

import pytest

from app import arastirma_kuyrugu as aq
from app import cozum_kesfi as ck
from app import multilingual_pilot as mp
from app import robots_gate

T = ck.terimler()


@pytest.fixture(autouse=True)
def _robots_temiz():
    robots_gate.clear()
    yield
    robots_gate.clear()


def _openalex(*works):
    return json.dumps({"results": list(works)}).encode()


def _work(doi, title, abstract, lang="en", year=2020, countries=("ES",), oa=True, kopya=None):
    inv = {}
    for i, w in enumerate(abstract.split(" ")):
        inv.setdefault(w, []).append(i)
    return {"id": "https://openalex.org/W" + doi[-3:], "doi": "https://doi.org/" + doi, "title": title, "language": lang,
            "publication_year": year, "open_access": {"is_oa": oa}, "abstract_inverted_index": inv,
            "authorships": [{"countries": list(countries)}], "primary_location": {"landing_page_url": "https://x.org/a",
                                                                                 "source": {"display_name": "Dergi"}},
            "locations": [{"is_oa": True, "landing_page_url": kopya}] if kopya else [], "best_oa_location": {"license": "cc-by"}}


class Sahte:
    """URL içeriğine göre yanıt veren sahte ağ; istenen her URL kaydedilir."""

    def __init__(self, yanit, robots=b"User-agent: *\nAllow: /\n"):
        self.yanit, self.robots, self.istenen = yanit, robots, []

    def get(self, url):
        self.istenen.append(url)
        for parca, y in self.yanit.items():
            if parca in url:
                if isinstance(y, Exception):
                    raise y
                return y() if callable(y) else y
        return json.dumps({"results": [], "message": {"items": []}, "resultList": {"result": []}, "data": []}).encode()

    def robots_get(self, url):
        r = self.robots(url) if callable(self.robots) else self.robots
        if isinstance(r, Exception):
            raise r
        return r

    def istemci(self):
        return mp.Istemci(get=self.get, robots_get=self.robots_get, sleep=lambda s: None)


def test_sorgular_her_dilde_urun_ve_sorun():
    qs = dict(ck.sorgular("don", "citrus", T))
    assert qs["pt"] == "citros proteção contra geada danos" and qs["tr"] == "narenciye don zararı korunma"
    assert set(qs) == set(T["diller"])
    # yürütücü konu adı eşlenir; sözlükte olmayan konu yalnız Türkçe serbest metinle aranır
    assert dict(ck.sorgular("thi", "dairy", T))["de"] == "Milchkühe Hitzestress Minderung"
    assert ck.sorgular("veteriner maliyeti", "dairy", T, serbest="süt ineğinde veteriner gideri") == \
        [("tr", "süt sığırı süt ineğinde veteriner gideri")]


def test_terim_sozlugu_tutarli():
    for s, d in T["sorunlar"].items():
        assert set(d) == set(T["diller"]), s
        assert T["cekirdek"][s], s
    for u, d in T["urunler"].items():
        assert set(d) == set(T["diller"]), u
    assert set(T["etki_kaliplari"]) == set(T["oneri_kaliplari"]) == set(T["diller"])


def test_sayi_yil_degildir():
    assert not ck.SAYI.search("Insurance reduces risks in the year 2024.")
    assert not ck.SAYI.search("Spraying reduced losses in 2019 and 2020.")
    for c in ("Yield decreased by 26,3% after frost.", "aumentó entre 69 a 92%", "kept above 0 °C", "rose 2019.5 kg/ha"):
        assert ck.SAYI.search(c), c


def test_cozum_cumleleri_cok_dilli_ve_sirali():
    metin = ("This study was conducted in Valencia. Microsprinkler irrigation reduced fruit frost damage by 40% compared "
             "with control trees. Growers are recommended to start sprinklers before temperature drops below zero. "
             "Results showed that wind machines protected the orchard during radiative frosts.")
    c = ck.cozum_cumleleri(metin, T)
    assert [x["tur"] for x in c] == ["olculmus_etki", "oneri", "nitel_etki"]
    pt = ck.cozum_cumleleri("A irrigação por aspersão reduziu os danos por geada em 35% nos pomares de citros.", T)
    assert pt[0]["tur"] == "olculmus_etki"
    assert ck.cozum_cumleleri("Frost is a major risk for citrus growers worldwide and in Turkey.", T) == []


def test_narenciye_portakal_limon_basligini_da_alir():
    """Yayın başlığında citrus yok, orange/lemon varsa ürün eşleşmesi kaçmasın."""
    urun = ck._kokler(T["urunler"]["citrus"].values()) | ck._kokler(["orange", "lemon", "mandarin", "grapefruit"])
    s = ck.sorun_anahtari("verim_acigi", T)
    sorun = ck._kokler(T["sorunlar"][s].values())
    cek = ck.cekirdek_desen(T["cekirdek"][s])
    k = {"baslik": "Salinity reduces orange orchard yield", "ozet": "Fruit yield fell under saline irrigation."}
    assert ck.ilgi(k, urun, sorun, cek)["urun"]


def test_ilgi_cekirdek_terim_zorunlu():
    s = ck.sorun_anahtari("don", T)
    urun = ck._kokler(T["urunler"]["citrus"].values())
    sorun = ck._kokler(T["sorunlar"][s].values())
    cek = ck.cekirdek_desen(T["cekirdek"][s])
    k = {"baslik": "Incidência de cancro cítrico em laranja sob proteção com quebra-vento", "ozet": "citros proteção"}
    assert not ck.ilgi(k, urun, sorun, cek)["ilgili"]  # "proteção" var ama don/geada yok
    k2 = {"baslik": "Proteção de citros contra geada", "ozet": ""}
    assert ck.ilgi(k2, urun, sorun, cek)["ilgili"]


def _don_agi(**ek):
    w1 = _work("10.1/abc", "Microsprinkler frost protection of citrus",
               "Microsprinkler irrigation reduced frost damage of citrus by 40% compared with control trees.")
    w2 = _work("10.1/def", "Proteção de citros contra geada",
               "A irrigação reduziu os danos por geada em citros em 35% nos pomares.", lang="pt", countries=("BR",))
    w3 = _work("10.1/zzz", "Citrus canker under windbreak protection", "Copper sprays reduced canker by 43% in citrus.")
    y = {"api.openalex.org/works?search=citrus": _openalex(w1, w3), "api.openalex.org/works?search=citros": _openalex(w2),
         "api.openalex.org/works?filter=doi": _openalex()}
    y.update(ek)
    return Sahte(y)


def test_kesfet_tekillestirir_ilgisizi_atar_ve_rapor_yazar():
    ag = _don_agi()
    s = ck.kesfet("Narenciyede don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en", "pt"],
                  metin_ust=0)
    assert sorted(a["doi"] for a in s["adaylar"]) == ["10.1/abc", "10.1/def"]  # kanser yayını konu dışı
    assert s["ozet"]["cozum_cumlesi_olan"] == 2 and s["ozet"]["dil_basina"] == {"en": 1, "pt": 1}
    assert {d["dil"] for d in s["denemeler"]} == {"en", "pt"} and all(d["durum"] == "sonuc_var" for d in s["denemeler"])
    md = ck.rapor(s)
    assert "40%" in md and "geada" in md and "Kanıtlanmış gerçek değildir" in md
    assert "dergipark.org.tr/tr/search" in md  # robots engelli kaynak için editör adresi
    assert s["publish_enabled"] is False


def test_robots_reddi_istek_gondermez_ve_kaydedilir():
    ag = _don_agi()
    ag.robots = lambda u: b"User-agent: *\nDisallow: /\n" if "doaj.org" in u else b"User-agent: *\nAllow: /\n"
    s = ck.kesfet("Narenciyede don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex", "doaj"], diller=["en"],
                  metin_ust=0)
    doaj = [d for d in s["denemeler"] if d["saglayici"] == "doaj"][0]
    assert doaj["durum"] == "erisilemedi" and "robots" in doaj["neden"]
    assert not any("doaj.org/api" in u for u in ag.istenen)  # reddedilen kaynağa istek gitmedi


def test_robots_ulasilamazsa_temkinli_ret_ayri_etiketlenir():
    ag = Sahte({}, robots=urllib.error.URLError("proxy 403"))
    with pytest.raises(mp.Erisilemedi, match="doğrulanamadı, temkinli ret") as e:
        ag.istemci().ham("https://dergi.example/makale")
    assert "izin vermiyor" not in e.value.neden
    assert ag.istenen == []  # robots doğrulanamadan sayfaya istek gitmez


def test_kota_429_sinirli_yeniden_dener_sonra_erisilemedi():
    sayac = {"n": 0}

    def kota():
        sayac["n"] += 1
        raise urllib.error.HTTPError("u", 429, "Too Many", {"Retry-After": "1"}, None)
    ag = Sahte({"api.semanticscholar.org": kota})
    ist = ag.istemci()
    with pytest.raises(mp.Erisilemedi, match="429"):
        mp.semanticscholar_ara(ist, "frost citrus")
    assert sayac["n"] == mp.YENIDEN + 1
    ag2 = Sahte({"doaj.org": urllib.error.HTTPError("u", 403, "Forbidden", {}, None)})
    with pytest.raises(mp.Erisilemedi, match="403"):
        mp.doaj_ara(ag2.istemci(), "x")
    with pytest.raises(mp.Erisilemedi, match="https"):
        ag.istemci().ham("http://api.openalex.org/works")


def test_saglayici_bicimleri_normalize():
    ag = Sahte({
        "api.crossref.org": json.dumps({"message": {"items": [{"DOI": "10.2/X", "title": ["Frost citrus"], "abstract": "<p>Reduced 20%.</p>",
                                                               "published": {"date-parts": [[2019]]}}]}}).encode(),
        "ebi.ac.uk": json.dumps({"resultList": {"result": [{"doi": "10.3/y", "pmid": "1", "title": "T", "abstractText": "A",
                                                            "pubYear": "2021", "isOpenAccess": "Y", "pmcid": "PMC1"}]}}).encode(),
        "doaj.org": json.dumps({"results": [{"id": "d1", "bibjson": {"title": "T", "year": "2022", "abstract": "A",
                                                                     "identifier": [{"type": "doi", "id": "10.4/Z"}],
                                                                     "journal": {"language": ["ES"], "country": "AR", "title": "R"},
                                                                     "link": [{"url": "https://r.org/a"}]}}]}).encode(),
    })
    ist = ag.istemci()
    c = mp.crossref_ara(ist, "q")[0]
    assert (c["doi"], c["ozet"].strip(), c["yil"]) == ("10.2/x", "Reduced 20%.", 2019)
    e = mp.europepmc_ara(ist, "q")[0]
    assert e["acik_kopyalar"] == ["https://europepmc.org/article/PMC/PMC1"] and e["acik_erisim"] is True
    d = mp.doaj_ara(ist, "q")[0]
    assert (d["doi"], d["dil"], d["ulkeler"]) == ("10.4/z", "es", ["AR"])


def test_ozetsiz_aday_acik_kopyadan_trafilatura_ile_okunur():
    pytest.importorskip("trafilatura")
    w = _work("10.1/abc", "Frost protection of citrus with wind machines", "", kopya="https://yayinci.org/makale")
    w["abstract_inverted_index"] = None
    govde = " ".join(["Citrus orchards in the region suffer frost every winter."] * 30)
    html = (f"<html><body><article><h1>Frost</h1><p>{govde}</p><p>Results showed that wind machines reduced frost "
            f"damage of citrus fruit by 55% compared with unprotected blocks.</p></article></body></html>").encode()
    ag = Sahte({"api.openalex.org/works?search": _openalex(w), "api.openalex.org/works?filter=doi": _openalex(),
                "yayinci.org/makale": html})
    s = ck.kesfet("don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en"])
    a = s["adaylar"][0]
    assert a["cozumler"] and "55%" in a["cozumler"][0]["cumle"]
    assert a["metin_kaynagi"].startswith("açık kopya (Trafilatura)")
    assert s["ozet"]["acik_metin"]["metin"] == 1


def test_meta_ozetleri_cok_dilli_ve_genel_description_alinmaz():
    uzun_en = "Kaolin sprays reduced sunburn of pistachio nuts by 30% compared with control in two seasons " * 3
    uzun_tr = "Kaolin uygulaması antep fıstığında güneş yanığını iki sezonda kontrole göre yüzde 30 azalttı " * 3
    html = (f'<meta name="DC.Description" xml:lang="en" content="{uzun_en}">'
            f'<meta name="citation_abstract" xml:lang="tr" content="{uzun_tr}">'
            f'<meta name="dc.description" xml:lang="en" content="{uzun_en}">'  # aynı metin tekrar: tekil
            f'<meta name="description" content="{uzun_en} site">')
    m = ck.meta_ozetleri(html)
    assert [o["dil"] for o in m] == ["en", "tr"]


def test_kaynakca_ve_sekil_numarasi_cozum_sayilmaz():
    t = ck.terimler()
    metin = ("Smith, J. A., Brown, K., & Lee, P. (2019). Frost damage reduced in citrus. Plant Sci. 56(4), 231.\n"
             "Water sprays reduced frost damage. https://doi.org/10.1/abc\n"
             "Figure 1\nWind machines reduced frost injury of oranges (Figure 2).\n"
             "Wind machines reduced frost injury of oranges by 42% in 2021.\n"
             "Andrade et al. (2019) showed that heaters reduced frost damage by 60%.\n"
             "Heaters reduced frost damage of lemons by 61% (Lopez and Diaz, 2018).\n"
             "Garcia (2017) found that fans reduced frost loss by 30%.")
    c = ck.cozum_cumleleri(metin, t, en_cok=99)
    olculmus = [x["cumle"] for x in c if x["tur"] == "olculmus_etki"]
    assert olculmus == ["Wind machines reduced frost injury of oranges by 42% in 2021."]
    assert not any("doi.org" in x["cumle"] or "56(4)" in x["cumle"] for x in c)


def test_pmc_kopyasi_resmi_tam_metin_apisinden_okunur_kaynakca_haric():
    w = _work("10.1/pmc", "Heat stress abatement in dairy cows", "", kopya="https://europepmc.org/article/PMC/PMC123")
    w["abstract_inverted_index"] = None
    govde = " ".join(["Dairy cows were housed in free-stall barns during summer."] * 30)
    xml = (f"<article><front><abstract><p>Cooling of cows.</p></abstract></front><body><p>{govde}</p>"
           "<p>Results showed that fans and soakers reduced milk yield loss of dairy cows by 18% during heat stress.</p>"
           "</body><back><ref-list><ref><p>Heat stress reduced milk by 99% (ref).</p></ref></ref-list></back></article>")
    ag = Sahte({"api.openalex.org/works?search": _openalex(w), "api.openalex.org/works?filter=doi": _openalex(),
                "webservices/rest/PMC123/fullTextXML": xml.encode()})
    s = ck.kesfet("sıcak stresi", "thi", "dairy", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en"])
    a = s["adaylar"][0]
    assert "18%" in a["cozumler"][0]["cumle"] and not any("99%" in c["cumle"] for c in a["cozumler"])
    assert "Europe PMC tam metin API" in a["metin_kaynagi"]
    assert not any("europepmc.org/article" in u for u in ag.istenen)  # bot korumalı HTML sayfasına gidilmez
    assert s["ozet"]["acik_metin"]["pmc_api"] == 1


def test_kuyruk_kesif_kaydi_dil_ve_kaynak(tmp_path):
    db = str(tmp_path / "k.sqlite")
    t0 = datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)
    e = {"konu": "don", "urun": "citrus", "il": "Adana", "neden": "don–ekim takvimi karşılaştırması yok"}
    aq.uret(db, aq.yurutucu_gorevleri({"soru": {"id": "s1"}, "sonuc": {"eksikler": {"eksikler": [e]}}}), t0)
    ag = _don_agi()
    out = ck.kuyruktan(db, "kesif-1", 1, tmp_path / "cikti", istemci=ag.istemci(), simdi=t0, saglayicilar=["openalex"],
                       diller=["en", "pt"], metin_ust=0)
    assert out[0]["durum"] == "processing" and out[0]["cozum_cumlesi_olan"] == 2
    gid = out[0]["gorev_id"]
    with aq.baglan(db) as c:
        k = c.execute("SELECT saglayici, dil, durum, ilgili FROM kesif WHERE gorev_id=? ORDER BY dil", (gid,)).fetchall()
        g = c.execute("SELECT denenen_kaynaklar FROM gorevler WHERE gorev_id=?", (gid,)).fetchone()[0]
        d = c.execute("SELECT kaynak, sonuc FROM deneyim WHERE gorev_id=? ORDER BY kaynak", (gid,)).fetchall()
        n = c.execute("SELECT count(*) FROM kesif_adaylari WHERE gorev_id=?", (gid,)).fetchone()[0]
    assert [tuple(x) for x in k] == [("openalex", "en", "sonuc_var", 1), ("openalex", "pt", "sonuc_var", 1)]
    assert json.loads(g) == ["openalex:en", "openalex:pt"]
    assert [tuple(x) for x in d] == [("openalex:en", "aday"), ("openalex:pt", "aday")]
    assert n == 2 and (tmp_path / "cikti" / gid / "cozum-kesfi.md").exists()
    # başka sahip kaydedemez
    with pytest.raises(ValueError, match="alınmış değil"):
        aq.kesif_kaydet(db, gid, "baskasi", {"denemeler": [], "adaylar": [], "ozet": {}}, simdi=t0)


def test_hicbir_sey_bulunamazsa_retry_ve_veri_yok(tmp_path):
    db = str(tmp_path / "k.sqlite")
    t0 = datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)
    e = {"konu": "don", "urun": "citrus", "il": "Adana", "neden": "x"}
    aq.uret(db, aq.yurutucu_gorevleri({"soru": {"id": "s1"}, "sonuc": {"eksikler": {"eksikler": [e]}}}), t0)
    out = ck.kuyruktan(db, "k", 1, tmp_path / "o", istemci=Sahte({}).istemci(), simdi=t0, saglayicilar=["openalex"],
                       diller=["en"], metin_ust=0)
    assert out[0]["durum"] == "retry"
    with aq.baglan(db) as c:
        assert c.execute("SELECT sonuc FROM deneyim").fetchone()[0] == "veri_yok"


def test_kuyruk_sure_butcesi_dolunca_yeni_gorev_almaz(tmp_path):
    db = str(tmp_path / "k.sqlite")
    t0 = datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)
    es = [{"konu": "don", "urun": "citrus", "il": il, "neden": "x"} for il in ("Adana", "Mersin", "Antalya")]
    aq.uret(db, aq.yurutucu_gorevleri({"soru": {"id": "s1"}, "sonuc": {"eksikler": {"eksikler": es}}}), t0)
    saniye = iter([0, 0, 50, 120, 999])  # başlangıç, 1. görev öncesi, 2. görev öncesi, 3. görev öncesi (bütçe 100)
    out = ck.kuyruktan(db, "k", 3, tmp_path / "o", istemci=Sahte({}).istemci(), simdi=t0, saglayicilar=["openalex"],
                       diller=["en"], metin_ust=0, butce_sn=100, saat=lambda: next(saniye))
    assert len(out) == 2
    with aq.baglan(db) as c:
        assert c.execute("SELECT count(*) FROM gorevler WHERE durum='pending'").fetchone()[0] == 1


def test_kuyruk_en_uzun_gorev_kalan_butceye_sigmazsa_yeni_gorev_almaz(tmp_path):
    db = str(tmp_path / "k.sqlite")
    t0 = datetime(2026, 12, 13, 10, 0, tzinfo=timezone.utc)
    es = [{"konu": "don", "urun": "citrus", "il": il, "neden": "x"} for il in ("Adana", "Mersin", "Antalya")]
    aq.uret(db, aq.yurutucu_gorevleri({"soru": {"id": "s1"}, "sonuc": {"eksikler": {"eksikler": es}}}), t0)
    # bütçe 600: 1. görev 0–350 sn sürdü; 350 + 350 > 600 olduğundan 2. görev başlamaz (eski davranışta başlardı)
    saniye = iter([0, 0, 350, 999])
    out = ck.kuyruktan(db, "k", 3, tmp_path / "o", istemci=Sahte({}).istemci(), simdi=t0, saglayicilar=["openalex"],
                       diller=["en"], metin_ust=0, butce_sn=600, saat=lambda: next(saniye))
    assert len(out) == 1
    with aq.baglan(db) as c:
        assert c.execute("SELECT count(*) FROM gorevler WHERE durum='pending'").fetchone()[0] == 2


def test_sunucu_dongusu_eksikleri_kuyruga_alir_ve_acik_kaynakta_arastirir():
    c = (Path(__file__).resolve().parents[1] / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    i, j = c.index("step derin_arastirma"), c.index("step kuyruk_kesfi")
    assert i < j and "app.arastirma_kuyrugu uret" in c[i:j] and "--butce-sn" in c[j:c.index("\n", j)]
    assert '--kuyruk "$STATE/arastirma-kuyrugu.sqlite3"' in c[j:c.index("\n", j)]


def test_motoru_olmayan_konuda_genel_cumle_yerine_konu_aranir():
    g = {"konu": "robotların Türkiye fiyatı ve servis ağı", "eksik": "bu konu için uzman motor ya da veri yok"}
    assert ck.gorev_sorunu(g) == "robotların Türkiye fiyatı ve servis ağı"
    assert ck.gorev_sorunu({"konu": "don", "eksik": "x eksik"}) == "x eksik"
    qs = ck.sorgular(g["konu"], None, ck.terimler(), serbest=ck.gorev_sorunu(g))
    assert qs == [("tr", "robotların Türkiye fiyatı ve servis ağı")]


def test_ders_kaydi_D01_konu_disi_yayini_kesifte_eler():
    hasta = _work("10.1/hst", "Frost protection of citrus and hospital patient outcomes",
                  "Microsprinkler irrigation reduced frost damage of citrus by 30% compared with control; patient survey.")
    ag = _don_agi(**{"api.openalex.org/works?search=citrus": _openalex(hasta)})
    s = ck.kesfet("Narenciyede don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en"], metin_ust=0)
    assert "10.1/hst" not in [a["doi"] for a in s["adaylar"]] and s["denemeler"][0]["ders_dislanan"] == 1
    ham = ck.kesfet("Narenciyede don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en"], metin_ust=0,
                    ders_dislama=False)
    assert "10.1/hst" in [a["doi"] for a in ham["adaylar"]]  # ölçüm betikleri ham adayları görür


def test_verim_hafizasindaki_birlesim_istenmez_ama_kayda_gecer():
    hasta = _work("10.1/don", "Frost protection of citrus", "Microsprinkler irrigation reduced frost damage of citrus by 30%.")
    ag = _don_agi(**{"api.openalex.org/works?search=citrus": _openalex(hasta)})
    s = ck.kesfet("Narenciyede don", "don", "citrus", istemci=ag.istemci(), saglayicilar=["openalex"], diller=["en"], metin_ust=0,
                  atla={("openalex", "en"): "verim hafızası: 40 denemede 0 özgün ilgili yayın"})
    assert s["adaylar"] == [] and s["denemeler"][0]["durum"] == "atlandi"
    assert s["denemeler"][0]["neden"].startswith("verim hafızası") and s["ozet"]["deneme"] == 0 and s["ozet"]["atlandi"] == 1


def test_ozetteki_html_kalintisi_cumlelere_tasinmaz():
    ozet = ("Mulch increased yield by 5% compared to&amp;nbsp;bare ridges.<p><p>A utilização de lodo é promissora para sistemas. "
            "Grain yield was higher under CA (+806 kg ha&amp;#8722;1) than CV, p < 0.05 in both years.")
    c = ck.cumleler(ozet)
    assert c[0] == "Mulch increased yield by 5% compared to bare ridges."
    assert c[1].startswith("A utilização de lodo")
    assert "kg ha\u22121" in c[2] and "p < 0.05" in c[2]
    assert not any("&" in x or "<p>" in x for x in c)
