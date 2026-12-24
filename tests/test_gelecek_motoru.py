"""Gelecek motoru ve birleşim eleği: senaryo kurulur, ihtiyaç hipoteze ve yazıya gider; milyonlarca birleşimden denenmemişi seçilir (ağ ve model yok)."""
from datetime import date
import json

import pytest

from app import birlesim_elegi as be, gelecek_motoru as gm, hipotez_motoru as hm, knowledge, makale, panel_besleme, uygulanabilirlik, yazi_masasi
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi
from tests.test_deneme_masasi import FIKIR
from tests import ornek_yazi

GUN = date(2026, 12, 24)
KELIME = ["pınar", "yaprak", "tohum", "keçiler", "ambar", "bahçe", "yonca", "kovan", "fidelik", "pancar", "zeytin", "balık"]


def _yayin(i, baslik, cumle, ulke="TR"):
    return knowledge.entry("research", f"r{i}", {"title": baslik, "subjects": ["wheat"], "finding": cumle, "location": ulke, "design": "d", "doi": f"10.1/{i}", "year": 2022,
                                                 "finding_type": "olculmus_etki"}, [f"https://doi.org/10.1/{i}"], "science")


def _senaryo(i=0, **degis):
    k = KELIME[i % len(KELIME)] + " " + KELIME[(i // len(KELIME) + i + 1) % len(KELIME)]
    return {"baslik": f"Suyu paylaşan {k} yılları", "dunya": f"Çekiliş böyle sürerse {k} için ayrılan su dünyanın kurak bölgelerinde azalabilir.",
            "turkiye": "İç Anadolu'da kuyuya bağlı çiftçi daha az suyla üretmek zorunda kalabilir.", "sorun": f"Çiftçi {k} işini susuz günlerde sürdüremeyebilir.",
            "ihtiyac": f"{k.capitalize()} hangi sırayla korunur?", "fikir": "Köyün tarlaları tek bir su defterinde toplanır, dayanıklı parsel suyunu ötekine sırayla bırakabilir.",
            "bugun": "İki komşu parselde suyu sırayla bırakan düzen alışılmış düzenle karşılaştırılır, hasat tartılır.", "isaret": "Kuyuların yaz ortasında daha erken çekilmesi izlenir.",
            "yanlislayan": "Kuyu düzeyi birkaç kurak yılda da düşmezse senaryo yanlış çıkar.", "dayanak": ["B1", "B2"], "arama": "groundwater irrigation sharing", **degis}


class Model:
    def __init__(self, uret):
        self.uret, self.istek, self.n = uret, [], 0

    def __call__(self, p, system=None, validate=None, **ek):
        p = json.loads(p)
        self.istek.append(p)
        out = []
        for h in p["hucreler"]:
            no = [y.split(":")[0] for y in h["yayinlar"]][:2]
            out.append({"no": h["no"], **self.uret(self.n), "dayanak": no})
            self.n += 1
        return json.dumps({"senaryolar": out}, ensure_ascii=False)


@pytest.fixture
def db(tmp_path):
    d = tmp_path / "h.duckdb"
    knowledge.store(d, [_yayin(1, "Drought and wheat yield", "Drought reduced wheat yield by 20%."), _yayin(2, "Water scarcity and maize", "Water scarcity reduced maize yield by 38%.")], "2026-12-01")
    return d


def test_binlerce_hucre_gezilir_art_arda_gelen_benzemez():
    h = gm.hucreler()
    assert len(h) == len({x[0] for x in h}) >= 5000 and {x[3] for x in h} == {5, 10, 20}
    ilk = h[:24]
    assert len({x[1][0] for x in ilk}) >= 12 and len({x[2][0] for x in ilk}) >= 12 and len({x[3] for x in ilk}) == 3, "ilk döngü geniş bakar"


def test_senaryo_yazilir_yinelenmez_ikinci_dongu_yeni_hucreye_gecer(db, tmp_path):
    z = Model(_senaryo)
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=z)
    assert len(r["yeni"]) == 12 == r["toplam"]["senaryo"] and r["publish_enabled"] is False and "tahmin ya da bulgu değildir" in r["etiket"]
    assert len(z.istek[0]["ornekler"]) == 15, "editörün örnekleri her istekte yol gösterir"
    r2 = gm.calistir(tmp_path / "o", db, db, istek=1, rota=(z2 := Model(_senaryo)))
    assert not r2["yeni"] and list(r2["elenen"]) == ["bu ihtiyaç daha önce yazıldı"], "aynı ihtiyaç ikinci kez girmez"
    ilk = {(h["gidis"], h["alan"], h["kac_yil_sonra"]) for p in z.istek for h in p["hucreler"]}
    assert not ilk & {(h["gidis"], h["alan"], h["kac_yil_sonra"]) for p in z2.istek for h in p["hucreler"]}
    assert not any("su defterinde" in json.dumps(e["payload"], ensure_ascii=False) for e in knowledge.latest(db)), "senaryo hazineye bilgi diye girmez"


def test_saglayici_arizasi_hucrenin_hakkini_yemez(db, tmp_path):
    def bozuk(p, **ek):
        raise RuntimeError("geçersiz JSON")
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=bozuk)
    assert len(r["hatalar"]) == 2 and not r["yeni"] and not [t for t in Queue.load(db).tasks.values() if t["kind"] == gm.TUR]


@pytest.mark.parametrize("degis,neden", [
    ({"dunya": "Sıcaklık yüzde 20 artabilir, su da buna bağlı olarak azalabilir."}, "senaryoda rakam var"),
    ({"dunya": "Kuyuların kuruması kaçınılmaz görünüyor, su dünyanın her yerinde azalacak."}, "kesinlik bildiriyor"),
    ({"bugun": "İki parselde yeni bir fungisit denenir ve hastalık sayılarak karşılaştırılır."}, "ilaç, hormon ya da GDO denemesi öneriyor"),
    ({"ihtiyac": "Suyun sırayla verilmesi gerekir."}, "ihtiyaç soru cümlesi değil"),
    ({"fikir": ""}, "eksik ya da çok kısa: fikir"),
])
def test_kod_kapisi(degis, neden):
    assert gm.suz(_senaryo(**degis), {}, []) == (None, neden)


def test_uydurma_yayin_numarasi_dayanak_olmaz():
    s, _ = gm.suz(_senaryo(dayanak=["B1", "B99", "B1"]), {"B1": "10.1/1"}, [])
    assert s["dayanak"] == ["10.1/1"]


def test_gelecek_ihtiyaci_hipotezin_malzemesidir_tek_basina_dayanak_olmaz(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    g, yayin = hm.gelecekler(Queue.load(db)), hm.dizin(knowledge.latest(db, kinds=["research"]))
    m = hm.malzeme(yayin, [], {}, 1, GUN, gelecek=g)
    n = [x for x in m if x["no"].startswith("N")]
    assert len(n) == hm.IHTIYAC and "yıl sonra" in n[0]["metin"] and "hangi sırayla korunur?" in n[0]["metin"]
    v = {"dayanak": ["N1", "N2"], "hipotez": "Suyu sırayla bırakan iki komşu parselde toplam hasadın korunması beklenir.", "curuten": "Toplam hasat alışılmış düzenden az çıkarsa.",
         "uygulama": "Sırayla sulama düzeni", "uygulama_arama": "alternate field irrigation", "halkalar": [
             {"iddia": "Kısa susuzluk buğdayda hasadı az düşürür.", "arama": "short drought wheat yield"}, {"iddia": "Bırakılan su öteki parselde hasadı artırır.", "arama": "irrigation transfer maize response"}]}
    assert hm.suz(v, m, {})[1].endswith("gelecek ihtiyacı tek başına dayanak olmaz")
    h, _ = hm.suz({**v, "dayanak": ["N1", "B1"]}, m, {})
    r = {"yeni": [], "elenen": hm.Counter()}
    hepsi = {}
    hm.ekle(hepsi, [{**v, "dayanak": ["N1", "B1"]}], m, GUN, r)
    assert h and r["gelecekten_dogan"] == 1
    kullanilan = next(k for k in next(iter(hepsi.values()))["dayanak"] if k.startswith("gelecek:"))
    assert kullanilan not in [x["kimlik"] for x in hm.malzeme(yayin, [], hepsi, 1, GUN, gelecek=g)], "üstüne hipotez kurulmamış ihtiyaç öne geçer"


def test_yayina_dayanan_senaryo_yaziya_konu_olur_dayanmayan_olmaz(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    kuyruk = Queue.load(db)
    t = next(t for t in kuyruk.tasks.values() if t["kind"] == gm.TUR)
    t["result"]["dayanak"] = ["10.1/1", "10.1/2"]
    for o in kuyruk.tasks.values():
        if o["kind"] == gm.TUR and o is not t:
            o["result"]["dayanak"] = ["10.1/1"]
    k, = gm.yazi_konulari(kuyruk, knowledge.latest(db))
    assert k["plan"] == "senaryo" and k["notlar"]["senaryo"]["dayanak"] == k["notlar"]["yeni_fikir"]["dayanak"] == "öneri" and len(k["ana"]) == 2
    assert "tahmin değildir" in k["senaryo"] and k["notlar"]["senaryo"]["kac_yil_sonra"] in (5, 10, 20)
    assert set(makale.PLANLAR["senaryo"]) <= set(makale.BASLIKLAR) and "OLASILIK" in makale.EK_KURAL["senaryo"].upper().replace("İ", "I")


def test_senaryo_yazisi_panele_olasilik_notuyla_gider(db, tmp_path, monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])
    monkeypatch.setitem(ornek_yazi._METIN, "fikir", FIKIR)
    kuyruk = Queue.load(db)
    s, _ = gm.suz(_senaryo(), {"B1": "10.1/1", "B2": "10.1/2"}, [])
    kuyruk.done(gm.TUR, "kurak|buğday|10", "surum-1", {**s, "gidis": "kurak yıl", "alan": "buğday", "ufuk": 10})
    kuyruk.save()
    metin, sistem = yazi("senaryo", kaynak=(1, 2)), []

    def rota(yuk, system=None, validate=None):
        sistem.append(system)
        return json.dumps(metin)
    r = yazi_masasi.calistir(None, db, db, en_cok=1, rota=rota, denetci=lambda *a, **k: json.dumps(UYGUN))
    assert (r["senaryo_konusu"], r["senaryo_yazisi"]) == (1, 1), Queue.load(db).get("yazi", "gelecek|kurak|buğday|10")["last_error"]
    assert "BU YAZI BİR GELECEK SENARYOSUDUR" in sistem[0]
    c = panel_besleme.adaylar(db)[0]
    assert c["category"] == "Gelecek senaryosu" and "10 YIL SONRASI" in c["tr_cukurova_eval"] and "tahmin ya da bulgu değildir" in c["source_verification_note"]


def test_panelde_deneme_ve_senaryo_ayri_yer_tutar():
    assert [panel_besleme._yer(k) for k in ("yazi|deneme|hip-1", "yazi|gelecek|x|y|5", "yazi|10.1/2", None)] == ["yazi|deneme|", "yazi|gelecek|", "", ""]


def test_yazilmis_ya_da_editoru_bekleyen_senaryo_siradaki_yeri_tutmaz():
    q = Queue(None)
    assert yazi_masasi._bekler(q, "gelecek|a", {})
    q.done(yazi_masasi.TUR, "gelecek|a", "x", {})
    assert not yazi_masasi._bekler(q, "gelecek|a", {}) and yazi_masasi._bekler(q, "gelecek|a", {f"{yazi_masasi.TUR}|gelecek|a": {}})


# Birleşim eleği
def _hazine(tmp_path, *metinler):
    d = tmp_path / "e.duckdb"
    knowledge.store(d, [_yayin(i, b, b + " increased yield by 9%.") for i, b in enumerate(metinler, 1)], "2026-12-01")
    return hm.dizin(knowledge.latest(d, kinds=["research"]))


AYRI = ("Biochar in tomato under drought", "Biochar in pepper under drought", "Grafting of tomato under drought", "Grafting of melon under drought")


def test_elek_milyonlarca_birlesimden_ayri_ayri_calisilmis_birlikte_calisilmamisi_secer(tmp_path):
    r = be.ele(_hazine(tmp_path, *AYRI), [("kuraklık", "drought")])
    assert r["taranan"] > 500_000 and r["aday"] == 1
    x, = r["secilen"]
    assert (x["urun"], {x["a"], x["b"]}, x["hedef"]) == ("domates", {"biyokömür", "aşılı fide"}, "kuraklık") and 2 <= len(x["yayinlar"]) <= 4
    assert not be.ele(_hazine(tmp_path, *AYRI), [("kuraklık", "drought")], gorulen={x["kimlik"]})["secilen"], "aynı birleşim ikinci kez verilmez"


def test_birlikte_yayini_olan_birlesim_yeni_degildir(tmp_path):
    assert not be.ele(_hazine(tmp_path, *AYRI, "Biochar and grafting of tomato"), [("kuraklık", "drought")])["aday"]


def test_ayni_turden_iki_is_birlestirilmez(tmp_path):
    y = _hazine(tmp_path, "Compost in tomato under drought", "Compost in pepper under drought", "Vermicompost in tomato under drought", "Vermicompost in pepper under drought")
    assert not be.ele(y, [("kuraklık", "drought")])["aday"]


def test_dunyada_denenmis_birlesim_yapay_zekaya_gitmez(monkeypatch):
    x = {"arama": "tomato biochar grafting", "adlar": ["tomato", "biochar", "grafting"]}
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [{"baslik": "Tomato grafting with biochar", "ozet": ""}] * 3)
    assert hm.denenmis(x, object())
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [{"baslik": "Tomato grafting", "ozet": "drought"}] * 9)
    assert not hm.denenmis(x, object())
