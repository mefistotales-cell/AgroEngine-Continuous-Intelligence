"""Ek araştırma kanalları: soru seçimi, ilgi süzgeci, hafıza ve rapor ayrımı, hata dayanıklılığı (ağ yok)."""
from datetime import date, timedelta
import json
import time

import pytest

from app import ek_kanallar as ek, knowledge

GUN = date(2026, 12, 22)
Q = {"no": 1, "soru": "Kirazda çatlama neden olur?", "arama": "sweet cherry fruit cracking causes Turkey", "urun": "sweet cherry", "sorun": None, "capa": None}
IYI = "Rain cracking of sweet cherry fruit in protected orchards"


def _k(baslik=IYI, doi="10.1000/a", **alan):
    return {"baslik": baslik, "doi": doi, "adres": f"https://doi.org/{doi}" if doi else "https://example.org/x", "lisans": "CC-BY", "atif": "Atıf.", **alan}


@pytest.fixture
def h(tmp_path, monkeypatch):
    class H:
        db, out = tmp_path / "h.duckdb", tmp_path / "out"
        cevap = {}

        def calis(self, **ayar):
            return ek.calistir(self.out, self.db, GUN, **ayar)

        def kayitlar(self):
            return knowledge.latest(self.db, ["research"])
    h = H()
    h.cevap = {}
    knowledge.store(h.db, [], "2026-12-01")

    def ara(ad):
        def f(s, ist=None):
            c = h.cevap.get(ad, [])
            if isinstance(c, Exception):
                raise c
            return {"kayitlar": [] if isinstance(c, str) else c, "hata": c if isinstance(c, str) else None}
        return f
    monkeypatch.setattr(ek, "KANALLAR", {ad: (ara(ad), yayin) for ad, (_, yayin) in ek.KANALLAR.items()})
    monkeypatch.setattr(ek, "acik_sorular", lambda gun: [Q])
    return h


def test_sorular_cevapsizlardan_haftada_bir_ilerler():
    bu, sonraki = ek.acik_sorular(GUN), ek.acik_sorular(GUN + timedelta(days=7))
    cevapsiz = set(json.loads((ek.soru_talimati.VERI / "ozet.json").read_text(encoding="utf-8"))["cevapsiz"])
    assert ek.HAFTALIK - 1 <= len(bu) <= ek.HAFTALIK and {q["no"] for q in bu} <= cevapsiz and not {q["no"] for q in bu} & {q["no"] for q in sonraki}
    assert ek.acik_sorular(GUN + timedelta(days=1)) == bu  # aynı hafta aynı sorular
    assert all(ek.konu_kokleri(q) for q in bu)
    tur = [q["no"] for h in range(43) for q in ek.acik_sorular(GUN + timedelta(days=7 * h))]
    assert len(set(tur)) == len(tur) > 1600  # bir turda her soru bir kez sorulur, atlanan kalmaz


@pytest.mark.parametrize("urun, capa, arama, baslik, beklenen", [
    ("sweet cherry", None, Q["arama"], IYI, True),
    ("sweet cherry", None, Q["arama"], "Sweet cherry production in Croatia", False),       # yalnız ürün ve genel sözcük
    ("sweet cherry", None, Q["arama"], "Sweet potato fruit cracking", False),
    ("rice", None, "rice production abandonment farmers Turkey", "Optimizing rice production", False),
    ("quince", "quince", "quince fruit yield decline", "Review: Rohan Quince. Shakespeare in South Africa", False),
    ("oat", None, "oat yield decline Turkey", "Yield decline of soybean after wheat", False),  # üç harfli ürün de aranır
    ("oat", None, "oat yield decline Turkey", "Yield decline of oat on acid soils", True),
    ("electronic ear tag", None, "electronic ear tag investment payback", "Investment in an electronic nose for poultry", False),
    # 22 Aralık 2026 gerçek koşusunda süzgeçten kaçanlar: ikili kavram ve zayıf sözcük tek başına yetmez
    ("rice", None, "rice biological control natural enemies", "DGPS Navigation Control System for Rice Transplanter", False),
    ("rice", None, "rice biological control natural enemies", "Modeling In-Bin Rice Drying Using Natural Air and Controlled Air Drying", False),
    ("rice", None, "rice biological control natural enemies", "Biological control of rice stem borer", True),
    ("raspberry", None, "raspberry contract farming income", "Neural-network on farm raspberry: a contract-based methodology", False),
    ("laying hen", None, "laying hen heat stress economic loss profitability", "Effect of Acclimation on Partitioning of Heat Loss by the Laying Hen", False),
    ("sour cherry", None, "sour cherry labor requirement mechanization harvest", "Harvesting times and quality of sour cherry", False),
    ("plum", None, "plum soil salinity yield tolerance", "Long-term response of mature plum trees to salinity", True),
    ("", "citrus|frost", "citrus frost damage Turkey Mediterranean", "Mechanical Properties of Citrus and Impact Damage", False),
    ("", None, "farm labor shortage mechanization policy", "Labor shortage and mechanization of wheat farms", True),
    ("", None, "farm labor shortage mechanization policy", "Mechanization of wheat farms", False),
])
def test_ilgi_suzgeci(urun, capa, arama, baslik, beklenen):
    assert ek.ilgili({**Q, "urun": urun, "capa": capa, "arama": arama}, baslik) is beklenen


def test_doi_li_yayin_kunye_olur_veri_kumesi_yalniz_raporda(h):
    h.cevap = {"openaire_arama": [_k(), _k("Sweet cherry cracking thesis", None)], "crossref_oneki": [_k()],
               "gbif_veri": [_k("Sweet cherry fruit cracking dataset", "10.1000/gbif")], "csiro_dap": [_k("Sweet cherry cracking trial data", "10.1000/csiro")],
               "datacite_osf": [_k("Sweet cherry cracking data", "10.17605/osf.io/x", tur="Dataset")]}
    r = h.calis()
    (e,) = h.kayitlar()
    assert e["payload"]["doi"] == "10.1000/a" and e["payload"]["finding"].startswith("künye") and e["origin"] == "science"
    assert e["payload"]["questions"] == [Q["soru"]] and e["sources"] == ["https://doi.org/10.1000/a"]
    assert r["kunye"] == 1 and {a["kanal"] for a in r["adaylar"]} == {"openaire_arama", "gbif_veri", "csiro_dap", "datacite_osf"}
    assert json.loads((h.out / "ek-kanallar.json").read_text(encoding="utf-8"))["kanallar"]["csiro_dap"]["aday"] == 1
    r = h.calis()
    assert r["kunye"] == 0 and r["kanallar"]["openaire_arama"]["hafizada_var"] == 1 and len(h.kayitlar()) == 1


def test_geri_cekilmis_yayin_baska_kanaldan_geri_gelmez(h):
    h.cevap = {"openaire_arama": [_k()]}
    h.calis()
    (e,) = h.kayitlar()
    knowledge.store(h.db, [knowledge.geri_cekme_surumu(e, "n", "k", {"editor": "e", "tarih": "2026-12-22", "yer": "t"})], "2026-12-22")
    assert h.calis()["kunye"] == 0 and h.kayitlar() == []


def test_bozuk_kanal_otekileri_durdurmaz_hepsi_bozuksa_adim_basarisiz(h):
    h.cevap = {ad: "HTTP 500" for ad in ek.KANALLAR} | {"openaire_arama": [_k()], "gbif_veri": ValueError("beklenmeyen")}
    r = h.calis()
    assert r["kunye"] == 1 and r["kanallar"]["gbif_veri"]["hata"].startswith("ValueError") and r["kanallar"]["oft_arama"]["hata"] == "HTTP 500"
    h.cevap = {ad: "HTTP 500" for ad in ek.KANALLAR}
    with pytest.raises(SystemExit):
        h.calis()
    assert json.loads((h.out / "ek-kanallar.json").read_text(encoding="utf-8"))["uretim"] == 0  # rapor yine yazılır


def test_ust_uste_hatada_kanal_birakilir_sure_dolunca_durur(monkeypatch):
    say = []
    monkeypatch.setitem(ek.KANALLAR, "gbif_veri", (lambda s, ist=None: say.append(s) or {"kayitlar": [], "hata": "HTTP 503"}, False))
    sorular = [{**Q, "no": i, "arama": f"sweet cherry cracking deneme{'abcdefgh'[i]}"} for i in range(8)]
    assert ek.kanal_tara("gbif_veri", sorular, time.monotonic() + 60)["soru"] == ek.EN_COK_HATA == len(say)
    assert ek.kanal_tara("gbif_veri", sorular, time.monotonic() - 1)["hata"] == "süre doldu" and len(say) == 3


def test_bos_donen_arama_kisaltilir_ayni_metin_bir_kez_sorulur(monkeypatch):
    say = []
    monkeypatch.setitem(ek.KANALLAR, "gbif_veri", (lambda s, ist=None: say.append(s) or {"kayitlar": [], "hata": None}, False))
    r = ek.kanal_tara("gbif_veri", [Q, {**Q, "no": 2}], time.monotonic() + 60)
    assert say == [Q["arama"], "sweet cherry fruit", "sweet cherry"] and (r["soru"], r["istek"]) == (2, 3)
