"""Gelecek motoru ve birleşim eleği: senaryo kurulur, ihtiyaç hipoteze ve yazıya gider; milyonlarca birleşimden denenmemişi seçilir (ağ ve model yok)."""
from datetime import date
from itertools import islice
import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from app import birlesim_elegi as be, gelecek_motoru as gm, hipotez_motoru as hm, knowledge, makale, panel_besleme, uygulanabilirlik, yazi_masasi
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi

GUN = date(2026, 12, 24)
KELIME = ["pınar", "yaprak", "tohum", "keçiler", "ambar", "bahçe", "yonca", "kovan", "fidelik", "pancar", "zeytin", "balık"]


def _yayin(i, baslik, cumle, ulke="TR"):
    return knowledge.entry("research", f"r{i}", {"title": baslik, "subjects": ["wheat"], "finding": cumle, "location": ulke, "design": "d", "doi": f"10.1/{i}", "year": 2022,
                                                 "finding_type": "olculmus_etki"}, [f"https://doi.org/10.1/{i}"], "science")


def _senaryo(i=0, **degis):
    k = KELIME[i % len(KELIME)] + " " + KELIME[(i // len(KELIME) + i + 1) % len(KELIME)]
    return {"baslik": f"Suyu paylaşan {k} yılları", "dunya": f"Çekiliş böyle sürerse {k} için ayrılan su dünyanın kurak bölgelerinde azalabilir.",
            "turkiye": "İç Anadolu'da kuyuya bağlı çiftçi daha az suyla üretmek zorunda kalabilir.", "kurum": "Kooperatif",
            "ihtiyac": f"{k.capitalize()} için sıra bilinmiyor, karar gecikiyor.", "neden": "Herkes suyu aynı gün istiyor; sıra yazılmadığı için güçlü pompa önce çekiyor, zayıf parsel kuruyor.", "sinama": "Kurak ve yağışlı yılların sulama kayıtları yan yana konur; fark çıkmazsa senaryo düşer.", "sistem": "Sırayla bırakılan su ile alışılmış düzen yan yana konur; hasatta ölçülen fark geri yazılır.", "fikir": "Köyün tarlaları tek bir su defterinde toplanır, dayanıklı parsel suyunu ötekine sırayla bırakabilir.",
            "bugun": "İki komşu parselde suyu sırayla bırakan düzen alışılmış düzenle karşılaştırılır, hasat tartılır.", "isaret": "Kuyuların yaz ortasında daha erken çekilmesi izlenir.",
            "yanlislayan": "Kuyu düzeyi birkaç kurak yılda da düşmezse senaryo yanlış çıkar.", "dayanak": ["B1", "B2"], "arama": "groundwater irrigation sharing", **degis}


class Model:
    def __init__(self, uret):
        self.uret, self.istek, self.n = uret, [], 0

    def __call__(self, p, system=None, validate=None, **ek):
        p = json.loads(p)
        self.istek.append(p)
        out = []
        for h in p["yerler"]:
            no = [y.split(":")[0] for y in h["yayinlar"]][:2]
            out.append({"no": h["no"], **self.uret(self.n), "dayanak": no})
            self.n += 1
        return json.dumps({"senaryolar": out}, ensure_ascii=False)


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [])  # arama testinin dışında dizin boş döner
    d = tmp_path / "h.duckdb"
    knowledge.store(d, [_yayin(1, "Drought and wheat yield", "Drought reduced wheat yield by 20%."), _yayin(2, "Water scarcity and maize", "Water scarcity reduced maize yield by 38%.")], "2026-12-01")
    return d


def test_iki_motor_ayni_tur_adini_kullanir():
    assert gm.TUR == hm.GELECEK


def test_yuz_binlerce_yer_gezilir_art_arda_gelen_benzemez():
    ilk = list(islice(gm.yerler(), 3000))
    assert gm.yer_sayisi() >= 5_000_000 and len({x[0] for x in ilk}) == 3000, "hiçbir yer iki kez gelmez"
    dongu = ilk[:gm.ISTEK * gm.YER]
    assert len(dongu) >= 72 and {x[4] for x in dongu} == {5, 10, 20} and len({x[5][0] for x in dongu}) >= 25
    assert len({x[1][0] for x in dongu}) >= 40 and len({x[2][0] for x in dongu}) >= 20 and len({x[3][0] for x in dongu}) >= 35, "bir döngü bile geniş bakar"
    assert all(len({x[2][2], x[3][2], x[5][2]} - {"ortak"}) < 2 for x in ilk), "ahır işi buğdaya, budama süt sığırına düşmez"


def test_senaryo_yazilir_yinelenmez_ikinci_dongu_yeni_yere_gecer(db, tmp_path):
    z = Model(_senaryo)
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=z)
    assert len(r["yeni"]) == 12 == r["toplam"]["senaryo"] and r["publish_enabled"] is False and "tahmin ya da bulgu değildir" in r["etiket"]
    assert all(len(p["ornek_basliklar"]) == gm.BASLIK for p in z.istek) and z.istek[0]["ornek_basliklar"] != z.istek[1]["ornek_basliklar"], "örnekler istekten isteğe döner"
    liste = (tmp_path / "o" / "gelecek-listesi.md").read_text(encoding="utf-8")
    assert "(12 madde)" in liste and liste.count("Sorun: ") == liste.count("Neden: ") == liste.count("Çözüm (yeni fikir): ") == liste.count("Sistem: ") == liste.count("Senaryo: ") == 12
    r2 = gm.calistir(tmp_path / "o", db, db, istek=1, rota=(z2 := Model(_senaryo)))
    assert not r2["yeni"] and list(r2["elenen"]) == ["bu ihtiyaç daha önce yazıldı"], "aynı ihtiyaç ikinci kez girmez"
    yer = lambda z: {(h["gidis"], h["alan"], h["is"], h["kosul"], h["kac_yil_sonra"]) for p in z.istek for h in p["yerler"]}
    assert not yer(z) & yer(z2)
    assert not any("su defterinde" in json.dumps(e["payload"], ensure_ascii=False) for e in knowledge.latest(db)), "senaryo hazineye bilgi diye girmez"


def test_anlamsiz_dusen_yer_atlanir_yeniden_sorulmaz(db, tmp_path):
    atla = lambda p, **ek: json.dumps({"senaryolar": [{"no": h["no"], "atla": "bağ yok"} for h in json.loads(p)["yerler"]]})
    r = gm.calistir(tmp_path / "o", db, db, istek=1, rota=atla)
    assert (r["atlanan"], r["toplam"]["senaryo"], r["elenen"]) == (6, 0, {})
    z = Model(_senaryo)
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=z)
    ilk = [x[0] for x in islice(gm.yerler(), 12)]
    assert [f"{h['gidis']}|{h['alan']}|{h['is']}|{h['kosul']}|{h['kac_yil_sonra']}" for h in z.istek[0]["yerler"]] == ilk[6:]


def test_binlerce_kayitta_yineleme_denetimi_hizlidir():
    y = gm.Yazilmis(f"Kooperatif {a} {b} {c} hangi sırayla korunur bilmiyor." for a in KELIME for b in KELIME for c in KELIME)
    b = time.monotonic()
    assert all(y.var("Kooperatif yaprak yonca zeytin hangi sırayla korunur bilmiyor.") for _ in range(20)) and not y.var("Süt birliği yaz gecesinde ahırın neden serinlemediğini ayıramıyor.")
    assert time.monotonic() - b < 5


def test_saglayici_arizasi_hucrenin_hakkini_yemez(db, tmp_path):
    def bozuk(p, **ek):
        raise RuntimeError("geçersiz JSON")
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=bozuk)
    assert len(r["hatalar"]) == 2 and not r["yeni"] and not [t for t in Queue.load(db).tasks.values() if t["kind"] == gm.TUR]


@pytest.mark.parametrize("degis,neden", [
    ({"dunya": "Sıcaklık yüzde 20 artabilir, su da buna bağlı olarak azalabilir."}, "senaryoda rakam var"),
    ({"dunya": "Kuyuların kuruması kaçınılmaz görünüyor, su dünyanın her yerinde azalacak."}, "kesinlik bildiriyor"),
    ({"bugun": "İki parselde yeni bir fungisit denenir ve hastalık sayılarak karşılaştırılır."}, "ilaç, hormon ya da GDO denemesi öneriyor"),
    ({"kurum": "uzaylılar"}, "kurum listede yok"),
    ({"fikir": ""}, "eksik ya da çok kısa: fikir"),
    ({"neden": ""}, "eksik ya da çok kısa: neden"),
    ({"sinama": ""}, "eksik ya da çok kısa: sinama"),
])
def test_kod_kapisi(degis, neden):
    assert gm.suz(_senaryo(**degis), {}, gm.Yazilmis()) == (None, neden)


def test_rakam_gecen_cumle_cikar_fikir_kalir():
    temiz = _senaryo()["neden"]
    s, _ = gm.suz(_senaryo(neden=temiz + " Bu kayıp yüzde 30 kadardır."), {}, gm.Yazilmis())
    assert s["neden"] == temiz


def test_uydurma_yayin_numarasi_dayanak_olmaz():
    s, _ = gm.suz(_senaryo(dayanak=["B1", "B99", "B1"]), {"B1": "10.1/1"}, gm.Yazilmis())
    assert s["dayanak"] == ["10.1/1"]


def test_gelecek_ihtiyaci_hipotezin_malzemesidir_tek_basina_dayanak_olmaz(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    g, yayin = hm.gelecekler(Queue.load(db)), hm.dizin(knowledge.latest(db, kinds=["research"]))
    m = hm.malzeme(yayin, [], {}, 1, GUN, gelecek=g)
    n = [x for x in m if x["no"].startswith("N")]
    assert len(n) == hm.IHTIYAC and "yıl sonra" in n[0]["metin"] and "karar gecikiyor" in n[0]["metin"]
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
    assert "tahmin değildir" in k["senaryo"] and k["notlar"]["senaryo"]["kac_yil_sonra"] in ("beş yıl sonra", "on yıl sonra", "yirmi yıl sonra")
    assert makale.PLANLAR["senaryo"] == makale.PLANLAR["arastirma"], "senaryo malzemedir, yazının biçimi değişmez"


def test_senaryo_yazisi_panele_olasilik_notuyla_gider(db, tmp_path, monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])
    kuyruk = Queue.load(db)
    s, _ = gm.suz(_senaryo(), {"B1": "10.1/1", "B2": "10.1/2"}, gm.Yazilmis())
    kuyruk.done(gm.TUR, "kurak|buğday|10", "surum-1", {**s, "gidis": "kurak yıl", "alan": "buğday", "is": "sulama", "ufuk": 10})
    kuyruk.save()
    metin, sistem = yazi("senaryo", kaynak=(1, 2)), []

    def rota(yuk, system=None, validate=None):
        sistem.append(system)
        return json.dumps(metin)
    r = yazi_masasi.calistir(None, db, db, en_cok=1, rota=rota, denetci=lambda *a, **k: json.dumps(UYGUN))
    assert (r["senaryo_konusu"], r["senaryo_yazisi"]) == (1, 1), Queue.load(db).get("yazi", "gelecek|kurak|buğday|10")["last_error"]
    assert "BU YAZININ MALZEMESİDİR" in sistem[0]
    c = panel_besleme.adaylar(db)[0]
    assert c["category"] == "Gelecek senaryosu" and "10 YIL SONRASI" in c["tr_cukurova_eval"] and "tahmin ya da bulgu değildir" in c["source_verification_note"]


def test_panelde_deneme_ve_senaryo_ayri_yer_tutar():
    assert [panel_besleme._yer(k) for k in ("yazi|deneme|hip-1", "yazi|gelecek|x|y|5", "yazi|10.1/2", None)] == ["yazi|deneme|", "yazi|gelecek|", "", ""]


def test_yazilmis_ya_da_editoru_bekleyen_senaryo_siradaki_yeri_tutmaz():
    q = Queue(None)
    assert yazi_masasi._bekler(q, "gelecek|a", {})
    q.done(yazi_masasi.TUR, "gelecek|a", "x", {})
    assert not yazi_masasi._bekler(q, "gelecek|a", {}) and yazi_masasi._bekler(q, "gelecek|a", {f"{yazi_masasi.TUR}|gelecek|a": {}})


def _sonuc(ad, durum, deger=None):
    return {"dayanak": [f"gelecek:{ad}", "10.1/1"], "hipotez": f"{durum} çıkan fikir.", "durum": durum, "deger": deger, "bitti": "2026-12-24", "halkalar": [], "kusak": 1, "uygulama": "u"}


def test_kendi_sonucundan_ogrenir_tutanin_komsusuna_iner_tutmayani_ders_yapar(db, tmp_path, monkeypatch):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    g = hm.gelecekler(Queue.load(db))
    tutan, tutmayan = list(g)[:2]
    hip = {"hip-1": _sonuc(tutan, hm.DESTEKLI), "hip-2": _sonuc(tutmayan, hm.CURUTULDU), "hip-3": {**_sonuc(tutan, hm.ACIK), "bitti": ""}}
    ders, umut = gm.dersler(g, hip)
    assert len(ders) == 2 and umut == {(g[tutan]["gidis"], g[tutan]["alan"]), (g[tutan]["alan"], g[tutan]["is"])}, "sonuçlanmamış hipotez ders olmaz"
    monkeypatch.setattr(hm, "oku", lambda yol: hip)
    z = Model(_senaryo)
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=z, hipotezler="h.sqlite3")
    assert r["ders"] == 2 and any(hm.CURUTULDU in x for x in z.istek[0]["dersler"])
    yer = [h for p in z.istek for h in p["yerler"]]
    yakin = [h for h in yer if (h["gidis"], h["alan"]) in umut or (h["alan"], h["is"]) in umut]
    assert len(yer) == 12 and 4 <= len(yakin) <= 6, "üçte biri derinleşir, kalanı yeni yere bakar"


def test_eksigi_arar_bulduğunu_hazineye_koyar_bulunamayani_bosluk_sayar(db, tmp_path, monkeypatch):
    aranan = []

    def ara(ist, sorgu, n=10, dil=None, yildan=2005):
        aranan.append(sorgu)
        return [{"baslik": f"{sorgu} field trial {i}", "ozet": f"{sorgu} was studied in a field trial. Groundwater irrigation sharing significantly increased yield by 18% compared with control.",
                 "doi": f"10.9/{len(aranan)}-{i}", "ulkeler": ["TR"], "yil": 2022, "dergi": "Field Crops Research", "url": ""} for i in range(4)] if "sharing" in sorgu else []
    monkeypatch.setattr(hm.mp, "openalex_ara", ara)
    monkeypatch.setattr(gm, "EKSIK", 30)
    monkeypatch.setattr(gm, "evren", lambda e=gm.evren(): {**e, "gidisler": e["gidisler"][:2]})
    monkeypatch.setattr(gm, "ISTEK", 1)
    say = lambda: sum(e["kind"] == "research" for e in knowledge.latest(db))
    once = say()

    def uret(n):
        return _senaryo(n, arama="groundwater irrigation sharing" if n % 2 else "unknown orchard idea")
    z = Model(uret)
    dayanaksiz = lambda p, **ek: json.dumps({"senaryolar": [{**v, "dayanak": []} for v in json.loads(z(p, **ek))["senaryolar"]]})
    dizinler = iter([lambda en: 0b1111])  # ilk bakış: listenin adları hazinede var; yalnız dayanaksız senaryolar aranır
    monkeypatch.setattr(gm, "Dizin", lambda y: next(dizinler, None) or be.Dizin(y))
    r = gm.calistir(tmp_path / "o", db, db, istek=1, rota=dayanaksiz)
    assert 4 <= r["aranan"] <= 6 and r["yeni_yayin"] >= 4 and say() == once + r["yeni_yayin"], "bulunan yayın hazineye girer"
    g = hm.gelecekler(Queue.load(db))
    bulunan, bosluk = [s for s in g.values() if s["bulunan"]], [s for s in g.values() if s["bosluk"]]
    assert len(bulunan) == len(bosluk) == 3 == r["bosluk"]
    assert len(gm.yazi_konulari(Queue.load(db), knowledge.latest(db))) == 3, "araştırınca yayını bulunan senaryo da yazıya malzeme olur"
    m = hm.malzeme({}, [], {}, 1, GUN, gelecek=g)
    assert {x["kimlik"] for x in m if x["no"] in ("N1", "N2", "N3")} == {f"gelecek:{k}" for k, s in g.items() if s["bosluk"]}, "kimsenin çalışmadığı yer öne geçer"


def test_eski_suzgecler_kendi_fikrimizi_durdurmaz(monkeypatch):
    monkeypatch.setattr(yazi_masasi.yazi_suzgeci, "uymayan_konu", lambda *a: "Türkiye'de yok")
    k = {"urun_metni": "moringa", "ana": []}
    assert yazi_masasi._uymayan({**k, "plan": "arastirma"}) and not any(yazi_masasi._uymayan({**k, "plan": p}) for p in ("deneme", "senaryo"))


@pytest.mark.parametrize("motor", ["gelecek_motoru", "hipotez_motoru", "deneme_masasi", "yazi_masasi", "birlesim_elegi", "talep_masasi"])
def test_motor_tek_basina_acilir(motor):
    """Sunucu her motoru ayrı başlatır; testler hepsini birlikte yüklediği için dairesel içe aktarma görünmüyordu."""
    r = subprocess.run([sys.executable, "-c", f"import app.{motor}"], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]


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


def test_elegin_sectigi_birlesim_hipotez_olur_ayni_birlesim_bir_daha_verilmez(tmp_path, monkeypatch):
    _hazine(tmp_path, *AYRI)
    db, durum, gorulen = tmp_path / "e.duckdb", tmp_path / "hip.sqlite3", []
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [])
    monkeypatch.setattr(hm, "siradaki", lambda tur: [])

    def rota(p, system=None, validate=None, **ek):
        p = json.loads(p)
        a = [m for m in p.get("malzeme", []) if m["no"].startswith("A")]
        gorulen.extend(m["metin"] for m in a)
        return json.dumps({"hipotezler": [{"dayanak": ["A1", "B1"], "hipotez": "Kurakta aşılı domates fidesiyle biyokömürün birlikte kök bölgesinde nemi uzun tutması beklenir.",
                                           "halkalar": [{"iddia": "Biyokömür toprağın nemini artırır.", "arama": "biochar soil moisture"}, {"iddia": "Aşılı fide derin kök yapar.", "arama": "grafted tomato rooting depth"},
                                                        {"iddia": "İkisi birlikte hasadı korur.", "arama": "grafted tomato biochar drought"}],
                                           "curuten": "Hasat ayrı uygulamalarla aynı çıkarsa.", "uygulama": "Aşılı fide ve biyokömür", "uygulama_arama": "grafted tomato biochar"}] if a else [], "yayinlar": [], "arama": "tomato"})
    kos = lambda: hm.calistir(None, db, durum, tmp_path / "havuz.json", rota=rota, denetci=rota, istemci=object(), gun=GUN)
    r = kos()
    assert r["birlesimden_dogan"] == 1 and r["taranan_birlesim"] > 50_000_000 and gorulen and gorulen[0].startswith("domates")
    gorulen.clear()
    assert kos()["birlesimden_dogan"] == 0 and not gorulen
