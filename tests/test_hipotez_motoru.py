"""Hipotez motoru: yapay zekâ kurar, motor boşluğu bulup araştırır, yayınlar sınar, sonuç yeni hipoteze döner (ağ ve model yok)."""
from datetime import date, timedelta
import json
from pathlib import Path
import re
import sqlite3

import pytest

from app import acik_kaynak as ak, hipotez_motoru as hm, knowledge
from app.analysis_queue import NOT_CONFIGURED

GUN = date(2026, 12, 23)
KOK = Path(__file__).resolve().parents[1]
SIRADAKI = hm.siradaki
CUMLE = "Straw mulch significantly increased soil moisture by 18% compared with bare soil."


def _bulgu(i, baslik, cumle):
    return knowledge.entry("research", f"r{i}", {"title": baslik, "subjects": ["wheat"], "finding": cumle, "location": "ES", "design": "d", "doi": f"10.1/{i}",
                                                 "finding_type": "olculmus_etki"}, [f"https://doi.org/10.1/{i}"], "science")


def _yayin(i, konu):
    return {"baslik": f"{konu} field trial {i}", "ozet": f"{konu} was studied in a field trial. {CUMLE}", "doi": f"10.9/{konu.split()[0].lower()}{i}", "ulkeler": ["TR"],
            "yil": 2022, "dergi": "Field Crops Research", "url": ""}


def _hipotez(**degis):
    return {"dayanak": ["B1", "B2"], "hipotez": "Saman örtüsü serilen kiraz bahçesinde çiçek donu zararının azalması beklenir.",
            "halkalar": [{"iddia": "Saman örtüsü toprağın nemini artırır.", "arama": "straw mulch soil moisture"},
                         {"iddia": "Nemli toprak gece bahçenin soğumasını azaltır.", "arama": "irrigated orchard night cooling"}],
            "curuten": "Örtülü bahçede don zararı örtüsüz bahçeyle aynı çıkarsa.", "uygulama": "Kirazda dona karşı saman örtüsü", "uygulama_arama": "cherry orchard mulch frost", **degis}


class Zeka:
    """yon(iddia) → okuyucunun kararı; hipotezler sırayla verilir. bag, ongoru: o turların cevabı, ötekilerden ayrıdır."""
    def __init__(self, *cevaplar, yon=lambda iddia: "olumlu", hata=None, bag=(), ongoru=(), uymaz=lambda hipotez: ""):
        self.uymaz, self.tartilan = uymaz, []  # uymaz(hipotez) → ret nedeni
        self.bag, self.bag_istegi, self.ongoru, self.ongoru_istegi = list(bag), [], list(ongoru), []
        self.cevaplar, self.yon, self.hata, self.kurma, self.okuma = list(cevaplar), yon, hata, [], []

    def __call__(self, p, system=None, validate=None, **ek):
        p = json.loads(p) if isinstance(p, str) else p
        if self.hata:
            raise RuntimeError(self.hata)
        if system.endswith((hm.BAG, hm.ONGOR)):
            bag = system.endswith(hm.BAG)
            (self.bag_istegi if bag else self.ongoru_istegi).append(p)
            cevap = {"hipotezler": self.bag if bag else self.ongoru}
        elif system.startswith(hm.KUR):
            self.kurma.append(p)
            cevap = {"hipotezler": self.cevaplar.pop(0) if self.cevaplar else []}
        elif system == hm.TART:
            self.tartilan += [x["hipotez"] for x in p["dusunceler"]]
            cevap = {"kararlar": [{"no": x["no"], "olur": not self.uymaz(x["hipotez"]), "neden": self.uymaz(x["hipotez"])} for x in p["dusunceler"]]}
        elif system.startswith(hm.SINA):
            self.okuma.append(p["konu"])
            cevap = {"yayinlar": [{"no": y["no"], "ilgili": True, "yon": self.yon(p["konu"]), "alinti": y["cumleler"][0][:60]} for y in p["yayinlar"]]}
        else:
            cevap = {"arama": "orchard floor cover temperature"}
        metin = json.dumps(cevap, ensure_ascii=False)
        assert validate(metin)
        return metin


@pytest.fixture
def kos(tmp_path, monkeypatch):
    monkeypatch.setattr(hm, "TUR_SAYISI", 1)
    monkeypatch.setattr(hm, "siradaki", lambda tur: [])  # halka testlerine konu araması karışmaz; konu testi gerçeğini geri koyar
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_bulgu(1, "Mulch in wheat", "Mulching increased yield by 9%."), _bulgu(2, "Frost in cherry", "Frost reduced fruit set by 40%.")], "2026-11-01")
    kos.aranan = []

    def ara(ist, sorgu, n=10, dil=None, yildan=2005):
        kos.aranan.append(sorgu)
        return [_yayin(i, sorgu.title()) for i in range(5)] if kos.bulunur(sorgu) else []
    kos.bulunur = lambda sorgu: True
    monkeypatch.setattr(hm.mp, "openalex_ara", ara)
    kos.db, kos.durum, kos.havuz = db, tmp_path / "hip.sqlite3", tmp_path / "havuz.json"
    def tara(h, rota):
        raise ak.AramaYok("arama hizmeti yok")
    kos.tara = tara
    kos.calis = lambda z, gun=GUN: hm.calistir(tmp_path / "o", db, kos.durum, kos.havuz, rota=z, denetci=z, istemci=object(), gun=gun, tara=lambda *a: kos.tara(*a))
    kos.hepsi = lambda: list(hm.Depo(kos.durum).oku()["hipotezler"].values())
    return kos


def test_yapay_zeka_kurar_motor_boslugu_arastirir_yayinlar_sinar_havuza_gider(kos):
    r = kos.calis(Zeka([_hipotez()]))
    assert r["yeni"] == [_hipotez()["hipotez"]] and (r["bosluk"], r["aranan"], r["yeni_yayin"]) == (2, 2, 10)
    assert kos.aranan == ["straw mulch soil moisture", "irrigated orchard night cooling"], "motor yalnız kanıtsız halkayı arar"
    h, = kos.hepsi()
    assert h["durum"] == hm.DESTEKLI and [x["sonuc"] for x in h["halkalar"]] == [hm.DESTEK] * 2 and h["halkalar"][0]["kanit"][0]["alinti"]
    konu = json.loads(kos.havuz.read_text(encoding="utf-8"))["konular"][h["havuz"]]
    assert konu["ad"] == "Kirazda dona karşı saman örtüsü" and konu["fikir"] == h["hipotez"] and konu["durum"] == "aranacak"
    assert r["toplam"]["havuza_giden"] == 1 and r["publish_enabled"] is False
    assert not any(h["hipotez"] in json.dumps(e["payload"], ensure_ascii=False) for e in knowledge.latest(kos.db)), "hipotez bilgi olarak hazineye girmez"


def test_bir_halka_curukse_hipotez_curur_havuza_gitmez_ve_yenisine_malzeme_olur(kos):
    z = Zeka([_hipotez()], yon=lambda iddia: "olumsuz" if "artırır" in iddia else "olumlu")
    kos.calis(z)
    h, = kos.hepsi()
    assert h["durum"] == hm.CURUTULDU and set(z.okuma) == {"Saman örtüsü toprağın nemini artırır."}, "ilk halka çürüyünce ikincisi okunmaz"
    assert "havuz" not in h
    yeni = _hipotez(dayanak=["B1", "H1"], hipotez="Koyu renkli örtü serilen kiraz bahçesinde toprağın gündüz daha çok ısınması beklenir.")
    z = Zeka([yeni])
    r = kos.calis(z)
    onceki = [m["metin"] for m in z.kurma[0]["malzeme"] if m["no"] == "H1"]
    assert onceki and "çürütüldü" in onceki[0] and "nemini artırır. (çürütülüyor)" in onceki[0]
    assert (r["toplam"]["en_ileri_kusak"], r["toplam"]["hipotezden_dogan"]) == (2, 1)


def test_yayini_bulunamayan_halkanin_aramasi_degisir_sonra_bosluk_diye_kalir(kos, monkeypatch):
    monkeypatch.setattr(hm, "TEKRAR", 1)  # adımlar tek tek görülsün
    kos.bulunur = lambda sorgu: "mulch" in sorgu
    z = Zeka([_hipotez()])
    r = kos.calis(z)
    assert r["degisen_arama"] == 1 and kos.hepsi()[0]["durum"] == hm.ACIK
    kos.calis(z)
    assert kos.aranan[-1] == "orchard floor cover temperature"
    h, = kos.hepsi()
    assert [x["sonuc"] for x in h["halkalar"]] == [hm.DESTEK, hm.YAYIN_YOK] and h["durum"] == hm.BOSLUK and "havuz" not in h
    n = len(kos.aranan)
    kos.calis(z)
    assert kos.aranan[n:] == ["cherry orchard mulch frost"], "biten hipotezin halkası yeniden aranmaz; yalnız sonucu bir kez araştırılır"
    kos.calis(z)
    assert len(kos.aranan) == n + 1


def test_yapay_zeka_kesikken_arastirma_surer_hipotez_kaybolmaz(kos, monkeypatch):
    monkeypatch.setattr(hm, "EN_COK_ARAMA_DONGU", 0)
    kos.calis(Zeka([_hipotez()]))
    monkeypatch.setattr(hm, "EN_COK_ARAMA_DONGU", 24)
    r = kos.calis(Zeka(hata="deepseek: HTTP 503"))
    assert r["aranan"] == 2 and r["yeni"] == [] and "HTTP 503" in r["hatalar"][0] and kos.hepsi()[0]["durum"] == hm.ACIK
    assert kos.calis(Zeka(hata=NOT_CONFIGURED))["durum"] == "yapay zekâ tanımlı değil"
    assert kos.calis(Zeka())["sinanan"][0]["durum"] == hm.DESTEKLI, "servis dönünce kaldığı yerden sürer"


def test_eski_hipotez_yeni_yayin_gelince_yeniden_sinanir(kos):
    kos.calis(Zeka([_hipotez()]))
    ileri = GUN + timedelta(days=hm.YENIDEN_GUN)
    assert kos.calis(Zeka(), gun=ileri)["yeniden_acilan"] == 0, "yeni yayın yoksa aynı soru yeniden sorulmaz"
    knowledge.store(kos.db, [_bulgu(f"y{i}", "Straw mulch and soil moisture", "Straw mulch did not change soil moisture.") for i in range(3)], ileri.isoformat())
    r = kos.calis(Zeka(yon=lambda i: "olumsuz"), gun=ileri)
    h, = kos.hepsi()
    assert r["yeniden_acilan"] == 1 and h["durum"] == hm.CURUTULDU and h["gecmis"] == [{"gun": GUN.isoformat(), "durum": hm.DESTEKLI}]


def test_okunamayan_cevap_hukum_sayilmaz(kos):
    class Bozuk(Zeka):
        def __call__(self, p, system=None, validate=None, **ek):
            m = super().__call__(p, system=system, validate=validate, **ek)
            return m if not system.startswith(hm.SINA) else re.sub(r'"alinti": "[^"]+"', '"alinti": "yayında hiç geçmeyen uydurma bir cümle"', m)
    z = Bozuk([_hipotez()])
    for _ in range(hm.OKUMA_HAKKI):
        kos.calis(z)
    h, = kos.hepsi()
    assert h["durum"] == hm.OKUNAMADI and [x["sonuc"] for x in h["halkalar"]] == [None, None]


@pytest.mark.parametrize("degis,neden", [
    ({"dayanak": ["B1"]}, "en az iki malzemeye"), ({"dayanak": ["B1", "B99"]}, "en az iki malzemeye"), ({"curuten": ""}, "çürüten"),
    ({"halkalar": [{"iddia": "Saman örtüsü nemi artırır.", "arama": "straw mulch"}]}, "iki-dört halka"),
    ({"halkalar": [{"iddia": "Saman örtüsü nemi artırır.", "arama": "straw mulch soil"}, {"iddia": "Örtü serilen toprak nemli kalır.", "arama": "soil straw mulch"}]}, "aynı şeyi"),
    ({"hipotez": "Saman örtüsü serilen kiraz bahçesinde çiçek donu zararının 30 azalması beklenir."}, "rakam")])
def test_kapi_uydurma_dayanagi_ve_sinanamaz_hipotezi_eler(degis, neden):
    m = [{"no": "B1", "kimlik": "a", "metin": ""}, {"no": "B2", "kimlik": "b", "metin": ""}]
    h, n = hm.suz(_hipotez(**degis), m, {})
    assert h is None and neden in n
    iyi, _ = hm.suz(_hipotez(), m, {})
    assert hm.suz(_hipotez(), m, {"x": iyi}) == (None, "bu hipotez daha önce kuruldu")


def test_malzeme_her_turda_degisir_eski_ve_yeni_birlikte_gelir():
    yayin = lambda i, gun: {"doi": f"{gun}{i}", "baslik": "b", "cumleler": ["c"], "gun": gun, "olcum": True}
    d = {y["doi"]: y for y in [yayin(i, "2026-12-20") for i in range(100)] + [yayin(i, "2026-10-01") for i in range(400)]}
    bulgu = lambda *a: {m["kimlik"] for m in hm.malzeme(*a) if m["no"][0] == "B"}
    turlar = [bulgu(d, [], {}, t, GUN) for t in range(1, 61)]
    assert turlar[0] == bulgu(d, [], {}, 1, GUN) != turlar[1]
    assert all(sum(k.startswith("2026-12") for k in t) == hm.YENI and len(t) == hm.YENI + hm.ESKI for t in turlar)
    assert len(set().union(*turlar)) > 0.9 * len(d), "sıra döndükçe hazinenin tamamından geçilir"
    yalniz_yeni = {k: y for k, y in d.items() if k.startswith("2026-12")}
    assert len(bulgu(yalniz_yeni, [], {}, 1, GUN)) == hm.YENI + hm.ESKI, "eski kayıt yoksa yeri yeniye kalır"


@pytest.mark.parametrize("yonler,sonuc", [("+++", hm.DESTEK), ("+++-", hm.DESTEK), ("---", hm.CURUK), ("++--", hm.KARISIK), ("++?", hm.YAYIN_YOK), ("000", hm.CURUK)])
def test_halka_sonucu(yonler, sonuc):
    ad = {"+": "olumlu", "-": "olumsuz", "0": "değişmedi", "?": "belirsiz"}
    assert hm.halka_sonucu([{"yon": ad[c]} for c in yonler]) == sonuc


def test_yarida_kesilen_adimda_yazilmis_hipotez_kalir(tmp_path):
    depo = hm.Depo(tmp_path / "h.sqlite3")
    d = depo.oku()
    d.update(tur=3, hipotezler={"a": {"durum": hm.ACIK, "kusak": 1, "kuruldu": "2026-12-23"}})
    depo.yaz(d)
    assert hm.Depo(tmp_path / "h.sqlite3").oku() == d
    with sqlite3.connect(tmp_path / "h.sqlite3") as c:
        assert c.execute("SELECT durum, count(*) FROM hipotez GROUP BY 1").fetchall() == [(hm.ACIK, 1)]


def test_dongude_havuzdan_once_calisir():
    dongu = (KOK / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert dongu.index("-m app.hipotez_motoru") < dongu.index("-m app.arastirma_havuzu")


def test_butun_urun_hayvan_teknoloji_iklim_olayi_ve_buyuk_sorunlara_sirayla_ugranir():
    e = hm.evren()
    assert len(e["urun"]) > 150 and all(len(e[k]) >= 25 for k in ("hayvan", "teknoloji", "iklim", "sorun", "gelecek"))
    pay = {k: sum(x[0] == k for x in hm.siradaki(1)) for k in e}
    for kol, liste in e.items():
        tur = -(-len(liste) // pay[kol])
        assert tur <= 70, "bütün liste birkaç günde biter"
        gelen = [x[1] for t in range(1, tur + 1) for x in hm.siradaki(t) if x[0] == kol][:len(liste)]
        assert sorted(gelen) == sorted(tr for tr, _ in liste), "her konu bir kez gelir, hiçbiri atlanmaz"


def test_siradaki_konunun_kullanilmamis_yayini_gelir_yayini_olmayan_da_konudur():
    kol, tr, en = hm.siradaki(1)[0]
    y = lambda i: {"doi": f"10.5/{i}", "baslik": f"Yield of {en} under mulch", "cumleler": ["Yield increased."], "gun": "2026-10-01", "olcum": True}
    d = {k["doi"]: k for k in [y(i) for i in range(60)]}
    m = hm.malzeme(d, [], {}, 1, GUN, bitmis={f"10.5/{i}" for i in range(58)})
    b = {x["kimlik"] for x in m if x["no"][0] == "B"}
    g = [x["kimlik"] for x in m if x["no"][0] == "G"]
    assert g and not b & set(g)
    bos = sorted({"10.5/58", "10.5/59"} - b)
    assert g[:len(bos)] == bos, "önce kullanılmamış yayın"
    k = [x for x in m if x["no"][0] == "K"]
    assert [x["kimlik"] for x in k][0] == f"konu:{kol}:{tr}" and len(k) == len(hm.siradaki(1))
    assert any("yayını yok" in x["metin"] for x in k)


@pytest.mark.parametrize("en,metin,var", [("pea", "Yield of pea crops", True), ("pea", "Peanut and peach yield", False), ("oat", "Oats were sown", True), ("hop", "Workshop", False),
                                          ("soil moisture sensor", "Sensors measured the moisture of soils", True), ("spring frost", "Spring barley", False)])
def test_konu_adi_yayinda_aranir(en, metin, var):
    assert hm.geciyor(en, {"baslik": metin, "cumleler": []}) is var


def test_yayini_olmayan_konu_kendiliginden_aranir(kos, monkeypatch):
    monkeypatch.setattr(hm, "siradaki", SIRADAKI)
    r = kos.calis(Zeka([]))
    konular = hm.siradaki(1)
    assert [x.split(":")[0] for x in r["konu_aranan"]] == [tr for _, tr, _ in konular] and {en for *_, en in konular} <= set(kos.aranan)
    assert r["yeni_yayin"] > 0 and hm.Depo(kos.durum).oku()["tur"] == 1


def test_denetimden_gecemeyen_yazinin_konusu_malzeme_olur_iddiasi_olmaz(tmp_path):
    q = hm.Queue.load(tmp_path / "k.duckdb")
    q.fail("yazi", "a", "g", "x", error_kind="quality", partial={"kalan": {"yazi": {"baslik": "Kirazda dona karşı örtü", "govde": "Verim %90 artar."}, "duzeltmeler": ["Kaynaklarda geçmeyen sayı"]}})
    q.fail("yazi", "b", "g", "ağ yok", error_kind="network", partial={"kalan": {"yazi": {"baslik": "Ağ hatası"}}})
    e = hm.elenenler(q)
    assert len(e) == 1 and "Kirazda dona karşı örtü" in e[0]["metin"] and "geçmeyen sayı" in e[0]["metin"] and "90" not in e[0]["metin"]
    m = hm.malzeme({}, [], {}, 1, GUN, e)
    assert [x["no"] for x in m] == ["E1"]
    m += [{"no": "K1", "kimlik": "konu:urun:kiraz", "metin": ""}, {"no": "B1", "kimlik": "10.1/1", "metin": ""}]
    assert hm.suz(_hipotez(dayanak=["E1", "K1"]), m, {}) == (None, "konu, elenen yazı, birleşim ve gelecek ihtiyacı tek başına dayanak olmaz")
    assert hm.suz(_hipotez(dayanak=["K1", "B1"]), m, {})[0]["dayanak"] == ["konu:urun:kiraz", "10.1/1"]


def test_denemeye_deger_yayinlarin_destekledigi_ama_uygulamasi_denenmemis_hipotezdir(kos):
    r = kos.calis(Zeka([_hipotez()]))
    assert r["sinanan"][0]["deger"] == hm.DENEMEYE_DEGER and r["toplam"]["denemeye_deger"] == 1
    assert r["toplam"]["kapsam"]["urun"] == [0, len(hm.evren()["urun"])]
    h = kos.hepsi()[0]
    bilinen = {str(i): {"doi": str(i), "baslik": "Cherry orchard mulch frost trial", "kok": hm.cozum_kesfi._kokler(["cherry orchard mulch frost"])} for i in range(3)}
    assert hm.deger(h, bilinen) is None, "uygulaması zaten denenmiş"
    halka = lambda *s: {"durum": hm.BOSLUK, "uygulama_arama": "a", "halkalar": [{"sonuc": x} for x in s]}
    assert hm.deger(halka(hm.DESTEK, hm.YAYIN_YOK), {}) == hm.HALKASI_ACIK
    assert hm.deger(halka(hm.YAYIN_YOK, hm.YAYIN_YOK), {}) is None


def test_okuyucuya_ozetin_iddiaya_yakin_cumleleri_gider():
    """Hazineye giren "yem tüketimi düştü" cümlesi değil, iddianın ölçüldüğü cümle okunur; iddiayı tek cümlede anmayan yayın okunmaz."""
    ilgili = "Heat affects dairy farms. Dry matter intake was reduced by 1 kg. Rectal temperature was lower in slick hair cows than in wild type cows."
    d = {"10.1/a": ("Slick hair cows", ilgili), "10.1/b": ("Milk market", "Milk prices rose by 5%. Cows were counted. Temperature was not studied.")}
    a = hm.adaylar(d, "slick hair cows rectal temperature")
    assert [y["doi"] for y in a] == ["10.1/a"] and any("Rectal temperature was lower" in c for c in a[0]["cumleler"])
    assert json.dumps(a), "aday listesi durum dosyasına yazılır"


def test_yayinlar_iddiayi_olcmuyorsa_arama_degisir_olcen_yayin_kaybolmaz(kos, monkeypatch):
    monkeypatch.setattr(hm, "TEKRAR", 1)  # adımlar tek tek görülsün
    ilk = {"n": 0}

    def yon(iddia):
        ilk["n"] += 1
        return "belirsiz" if len(kos.aranan) <= 2 else "olumlu"
    z = Zeka([_hipotez()], yon=yon)
    r = kos.calis(z)
    assert r["sinanan"] == [] and r["yeniden_aranacak"] == 1 and kos.hepsi()[0]["durum"] == hm.ACIK, "tek aramayla 'kanıt yok' denmez"
    assert all(x["olcmeyen"] and x["sonuc"] is None for x in kos.hepsi()[0]["halkalar"])
    for _ in range(3):
        r = kos.calis(z)
    h = kos.hepsi()[0]
    assert h["durum"] in hm.BITEN and all(len(x["aramalar"]) == 2 and "adaylar" not in x for x in h["halkalar"])


def test_eski_duzenle_kanitsiz_kalan_hipotez_bir_kez_daha_aranir():
    h = {"durum": hm.BOSLUK, "halkalar": [{"sonuc": hm.DESTEK, "aranan": 1}, {"sonuc": hm.YAYIN_YOK, "aranan": 1, "bulunan": ["10.1/a"]}]}
    curuk = {"durum": hm.CURUTULDU, "halkalar": []}
    d = {"a": h, "b": curuk}
    assert hm.tazele(d) == 1 and h["durum"] == hm.ACIK and curuk["durum"] == hm.CURUTULDU
    assert h["halkalar"][0]["sonuc"] == hm.DESTEK and h["halkalar"][1] == {"sonuc": None, "aranan": 0}
    assert hm.tazele(d) == 0


def test_ters_yonden_olculen_ayni_bag_desteklemedir_eski_kuralla_curutulen_bir_kez_daha_okunur(kos):
    """23 Aralık 2026: "ısı yükü azalınca solunum düşer" iddiası çürütülmüş sayıldı; yayınlar bu bağı çoğunlukla "yük artınca solunum arttı" diye ölçer."""
    assert "'A artınca B arttı' bulgusu aynı bağı" in hm.SINA
    r = kos.calis(Zeka([_hipotez()], yon=lambda iddia: "olumsuz" if "artırır" in iddia else "olumlu"))
    kanit = r["sinanan"][0]["curuten_yayinlar"]
    assert kanit and all(k["yon"] == "olumsuz" and k["doi"] and k["alinti"] for k in kanit), "çürütme hangi yayına dayandığıyla raporlanır"
    h, = kos.hepsi()
    assert hm.tazele({"a": h}) == 0, "yeni kuralla çürütülen hemen yeniden açılmaz"
    depo = hm.Depo(kos.durum)
    d = depo.oku()
    next(iter(d["hipotezler"].values())).pop("yon_kurali")
    depo.yaz(d)
    depo.c.close()
    r = kos.calis(Zeka())
    h, = kos.hepsi()
    assert r["yeniden_acilan"] == 1 and h["durum"] == hm.DESTEKLI and h["gecmis"][0]["durum"] == hm.CURUTULDU
    assert r["sinanan"][0]["curuten_yayinlar"] == []


def test_her_dongu_once_kendi_sonuclarindan_ogrenir_ayni_sonuctan_iki_kez_uretmez(kos):
    """24 Aralık 2026: 167 hipotezin yalnız 1'i önceki bir sonuçtan doğmuştu; önceki sonuca dayanmak artık öğrenme turunda zorunludur."""
    z = Zeka([_hipotez()])
    assert kos.calis(z)["sonuctan_dogan"] == 0 and len(z.kurma) == 1, "sonucu alınmış hipotez yokken öğrenme turu yoktur"
    kopuk = _hipotez(dayanak=["B1", "B2"], hipotez="Koyu renkli örtü serilen bağda toprağın gündüz daha çok ısınması beklenir.")
    ileri = _hipotez(dayanak=["H1", "B1"], hipotez="Saman örtüsü ile gece sulaması birlikte uygulanan elma bahçesinde çiçeğin daha geç üşümesi beklenir.")
    z = Zeka([kopuk, ileri], [])
    r = kos.calis(z)
    ogren = z.kurma[0]["malzeme"]
    assert [m["no"][0] for m in ogren if m["no"][0] in "KEGS"] == [] and "yayınlar destekliyor" in ogren[0]["metin"]
    assert r["sonuctan_dogan"] == 1 and r["elenen"] == {"öğrenme turunda en az bir kendi sonucumuza (H ya da T) dayanmalı": 1}
    assert r["toplam"]["en_ileri_kusak"] == 2
    ilk = next(k for k, h in hm.oku(kos.durum).items() if h["kusak"] == 1)
    kos.calis(z := Zeka())
    assert ilk not in [m.get("kimlik") for m in hm.ogrenme_malzemesi({}, hm.oku(kos.durum), 9)], "üstüne hipotez kurulan sonuç yeniden sorulmaz"


def test_saha_sonucu_ogrenme_turuna_girer_ve_kusagi_surdurur():
    h = {**_hipotez(), "kusak": 2, "durum": hm.OKUNAMADI, "dayanak": ["a", "b"], "halkalar": []}
    saha = [{"kimlik": "saha:bir-1", "hipotez": "hip-x", "metin": "Adana ilinde denendi. Sonuç: fark görülmedi."}]
    m = hm.ogrenme_malzemesi({}, {"hip-x": h}, 1, saha)
    assert [x["no"] for x in m] == ["T1"], "hüküm verilememiş hipotezden ders çıkmaz"
    m, r, hepsi = m + [{"no": "B1", "kimlik": "10.1/1", "metin": "x"}], {"yeni": [], "elenen": hm.Counter()}, {"hip-x": h}
    assert hm.ekle(hepsi, [_hipotez(dayanak=["T1", "B1"], hipotez="Daha kalın örtü serilen zeytin bahçesinde nemin daha uzun kalması beklenir.")], m, GUN, r, True) == []
    assert list(hepsi.values())[-1]["kusak"] == 3 and hm.ogrenme_malzemesi({}, hepsi, 1, saha) == []


def test_biten_hipotezin_sonucu_arastirilir_yeni_fikre_dayanak_olur(kos):
    kos.calis(Zeka([_hipotez()]))
    assert kos.hepsi()[0]["deger"] == hm.DENEMEYE_DEGER
    r = kos.calis(z := Zeka())
    h, = kos.hepsi()
    assert r["sonucu_aranan"] == 1 and kos.aranan[-1] == "cherry orchard mulch frost" and len(h["sonuc_yayin"]) >= hm.EN_AZ_YAYIN
    assert h["deger"] is None, "uygulaması yayınlarda bulunan fikir artık denenmemiş sayılmaz"
    kos.calis(z := Zeka())
    ilk = next(m["metin"] for m in z.kurma[0]["malzeme"] if m["no"] == "B1")
    assert "Cherry Orchard Mulch Frost" in ilk, "sonucun yayınları öğrenme turunda en öndedir"


def test_tek_bozuk_cevap_dongunun_sinamasini_durdurmaz(kos, monkeypatch):
    """24 Aralık 2026 04.21: arama değiştirirken gelen tek "geçersiz JSON" yüzünden o döngüde hiçbir hipotez sınanmadı."""
    kos.bulunur = lambda sorgu: "mulch" in sorgu or "vine" in sorgu
    knowledge.store(kos.db, [_bulgu(3, "Pruning in grape", "Pruning reduced mildew by 30%.")], "2026-11-01")
    ikinci = _hipotez(dayanak=["B2", "B3"], hipotez="Kuru budanan bağda külleme zararının azalması beklenir.", halkalar=[
        {"iddia": "Budama bağın içindeki nemi azaltır.", "arama": "vine pruning canopy humidity"}, {"iddia": "Düşük nem küllemeyi azaltır.", "arama": "grapevine powdery mildew severity"}])
    z = Zeka([_hipotez(), ikinci])
    monkeypatch.setattr(hm.ah, "aramayi_degistir", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("nanogpt: geçersiz JSON")))
    r = kos.calis(z)
    assert [s["durum"] for s in r["sinanan"]] == [hm.DESTEKLI] and any("arama değiştirme" in h for h in r["hatalar"])


def test_kucuk_bicim_hatasi_hipotezi_dusurmez():
    assert hm._arama("CO2 enrichment, tomato (yield) 2020") == "enrichment tomato yield" and hm._arama("domates ışığı ve verimi") is None
    assert not hm.RAKAM.search("H2O2 ve CO2 verilen su") and hm.RAKAM.search("verim 20 artar") and hm.RAKAM.search("yüzde 5")


def test_yarida_kesilen_sinamada_okunan_iddia_kaybolmaz(kos, monkeypatch):
    """24 Aralık 2026: süre bitince hipotezin okunmuş halkaları da siliniyor, 86 hipotezin 83'ü sırada bekliyordu."""
    asil, n = hm.ah.oku, []

    def oku(*a, **k):
        n.append(1)
        if len(n) == 2:
            raise RuntimeError("adımın süresi doldu")
        return asil(*a, **k)
    monkeypatch.setattr(hm.ah, "oku", oku)
    kos.calis(Zeka([_hipotez()]))
    assert kos.hepsi()[0]["durum"] == hm.ACIK and [bool(x["sonuc"]) for x in kos.hepsi()[0]["halkalar"]].count(True) == 1
    kos.calis(Zeka([]))
    assert kos.hepsi()[0]["durum"] == hm.DESTEKLI and len(n) == 1 + len(kos.hepsi()[0]["halkalar"]), "okunan halka yeniden okunmaz"


def test_okuyucu_aramalarin_bitmesini_beklemez(kos, monkeypatch):
    """Yayını hazır hipotez okunurken sıradaki aranır; önceden bütün aramalar bitmeden okuma başlamıyordu."""
    sira, asil_oku, asil_ara = [], hm.ah.oku, hm.arastir
    monkeypatch.setattr(hm, "SINAMA_ISCI", 1)
    monkeypatch.setattr(hm.ah, "oku", lambda *a, **k: sira.append("oku") or asil_oku(*a, **k))
    monkeypatch.setattr(hm, "arastir", lambda x, kimlik, *a: (sira.append("ara") if kimlik.startswith("hip-") else None) or asil_ara(x, kimlik, *a))
    knowledge.store(kos.db, [_bulgu(3, "Pruning in grape", "Pruning reduced mildew by 30%.")], "2026-11-01")
    ikinci = _hipotez(dayanak=["B2", "B3"], hipotez="Kuru budanan bağda külleme zararının azalması beklenir.", halkalar=[
        {"iddia": "Budama bağın içindeki nemi azaltır.", "arama": "vine pruning canopy humidity"}, {"iddia": "Düşük nem küllemeyi azaltır.", "arama": "grapevine powdery mildew severity"}])
    kos.calis(Zeka([_hipotez(), ikinci]))
    assert "ara" in sira[sira.index("oku"):], sira


KOPUK = {"eksik_halka": {"halka": "Kayıt", "var_olan": "Örtünün etkisi bilinir, çiftçi uygular ama sonucu yazılmaz.", "tanim": "Birlik her bahçenin sonucunu aynı biçimde yazınca kapanır."},
         "duzeltme": "Örtü tutmazsa ertesi yıl kalınlığı değiştirilir."}


def _bag(**degis):
    return _hipotez(**{"dayanak": ["Y1", "B1", "B2"], "olcum": ["tarlanın kazancı", "ahırın yem açığı"], **KOPUK, **degis})


def _ongoru(**degis):
    return _hipotez(**{"dayanak": ["K1", "B1"], "olcum": ["meyve tutumu", "su tüketimi"], "hedef": "Çukurova kiraz bahçeleri", "yer": "Güney İspanya", "yer_arama": "Spain",
                       "benzerlik": "Kışı ılıman, yazı daha kurak geçiyor.", "ayrilan": "Toprağı daha hafif, su hakkı düzeni başka.",
                       "halkalar": [{"iddia": "Saman örtüsü orada toprağın nemini artırdı.", "arama": "spain straw mulch orchard moisture"},
                                    {"iddia": "Aynı örtü burada da çiçek tutumunu korur.", "arama": "irrigated orchard night cooling"}], **KOPUK, **degis})


def test_bag_turu_dusunme_yolu_iki_kanit_ve_iki_ayri_olcum_ister():
    m = [{"no": "Y1", "kimlik": "yol:iki ayrı hesabı birlikte ölçmek"}, {"no": "N1", "kimlik": "gelecek:x"}, {"no": "B1", "kimlik": "10.1/1"}, {"no": "B2", "kimlik": "10.1/2"}]
    h, neden = hm.suz(_bag(), m, {}, bag=True)
    assert h["yol"] == "iki ayrı hesabı birlikte ölçmek" and h["olcum"] == ["tarlanın kazancı", "ahırın yem açığı"] and neden == ""
    for bozuk in ({"dayanak": ["B1", "B2"]}, {"dayanak": ["Y1", "N1", "B1"]}):
        assert "düşünme yolu ve iki ayrı kanıt" in hm.suz(_bag(**bozuk), m, {}, bag=True)[1]
    for olcum in (None, ["tek sonuç"], ["aynı sonuç", "aynı sonuç"], ["yüzde 5 artış", "ahırın yem açığı"], [{"a": 1}, 3]):
        assert "en az iki sonuç" in hm.suz(_bag(olcum=olcum), m, {}, bag=True)[1]
    assert hm.suz(_bag(dayanak=["Y1", "N1"]), m, {})[0] is None, "düşünme yolu ve ihtiyaç kanıt değildir"
    assert "yol" not in hm.suz(_hipotez(), m, {})[0]


def test_bag_malzemesi_hayvanla_bitkiyi_hafizayi_ve_siradaki_yolu_getirir():
    y = {f"10.1/{i}": {"doi": f"10.1/{i}", "baslik": f"{'Dairy cattle drought feed' if i < 3 else 'Wheat drought' if i < 9 else 'Wheat straw'} trial {i}", "cumleler": [CUMLE], "olcum": True, "gun": "2026-11-01"} for i in range(60)}
    from app import ogrenme_defteri as od
    kayit = lambda k, hukum: {"kimlik": k, "tur": "kayıt", "hukum": hukum, "hipotez": "Arpa: kurak kışta verim düşer", "neden": "n"}
    gecmis = [kayit("kesif:1", od.TUTTU), kayit("kesif:2", od.ZAYIF)]
    m = hm.bag_malzemesi(y, {}, gecmis, {}, 0)
    tur = lambda m, harf: [x for x in m if x["no"][0] == harf]
    assert len(tur(m, "Y")) == hm.BAG_YOLU and len(tur(m, "B")) == hm.BAG_YAYINI and len({x["kimlik"] for x in tur(m, "B")}) == hm.BAG_YAYINI
    ortak = [x["metin"] for x in tur(m, "B") if x["metin"].startswith("Ortak sorun: ")]
    assert len(ortak) == 8 and sum("Dairy" in x for x in ortak) == 3, "aynı sorunun ahırdaki ve tarladaki bulguları yan yana gelir"
    assert [x["kimlik"] for x in tur(m, "D")] == ["kesif:1"], "kanıtı yetersiz sonuç ders diye verilmez"
    gezilen = {x["kimlik"] for t in range(len(hm.yollar())) for x in tur(hm.bag_malzemesi(y, {}, [], {}, t), "Y")}
    assert len(gezilen) == len(hm.yollar()) and hm.bag_malzemesi({}, {}, gecmis, {}, 0) == []


def test_son_halkasi_olculmus_hipotez_yeni_sayilmaz():
    h = lambda *s, durum=hm.BOSLUK: {"durum": durum, "halkalar": [{"iddia": "x", "sonuc": a} for a in s]}
    assert hm.yenilik(h(hm.DESTEK, hm.DESTEK, hm.YAYIN_YOK)) == hm.BIRLESIM_YENI
    assert hm.yenilik(h(hm.DESTEK, hm.DESTEK, durum=hm.DESTEKLI)) == hm.BIRLESIM_VAR
    assert hm.yenilik(h(hm.YAYIN_YOK, hm.YAYIN_YOK)) == hm.yenilik(h(hm.CURUK, None, durum=hm.CURUTULDU)) == hm.PARCASI_EKSIK
    assert hm.yenilik(h(None, None, durum=hm.ACIK)) is None and hm.yenilik(h(None, durum=hm.OKUNAMADI)) is None


def test_bag_turu_dongude_calisir_yeni_birlesim_raporda_ayri_gorunur(kos):
    kos.bulunur = lambda sorgu: "straw" in sorgu.lower()  # son halkanın kendisini ölçen yayın yok, değiştirilen aramada da yok
    z = Zeka(bag=[_bag()])
    r = kos.calis(z)
    assert any(x["no"] == "Y1" for x in z.bag_istegi[0]["malzeme"]) and r["bagdan_dogan"] == 1
    for g in range(1, 4):
        r = kos.calis(Zeka(), GUN + hm.timedelta(days=g))
    assert r["toplam"]["yenilik"] == {hm.BIRLESIM_YENI: 1} and r["toplam"]["bagdan_dogan"] == 1
    assert r["yeni_birlesimler"][0]["olcum"] == ["tarlanın kazancı", "ahırın yem açığı"]
    assert hm.Depo(kos.durum).oku()["bag"] == 4, "her döngü sıradaki düşünme yollarıyla sorar"


def test_eksik_halkayi_tanimlamayan_dusunce_gecmez():
    m = [{"no": "Y1", "kimlik": "yol:x"}, {"no": "K1", "kimlik": "konu:urun:kiraz"}, {"no": "B1", "kimlik": "10.1/1"}, {"no": "B2", "kimlik": "10.1/2"}]
    h, neden = hm.suz(_bag(), m, {}, bag=True)
    assert neden == "" and h["eksik_halka"]["halka"] == "kayıt" and h["eksik_halka"]["duzeltme"]
    for bozuk in ({"eksik_halka": None}, {"duzeltme": ""}, {"eksik_halka": {**KOPUK["eksik_halka"], "halka": "satış"}}, {"eksik_halka": {**KOPUK["eksik_halka"], "tanim": "kısa"}}):
        assert "eksik halka tanımlanmamış" in hm.suz(_bag(**bozuk), m, {}, bag=True)[1]
        assert "eksik halka tanımlanmamış" in hm.suz(_ongoru(**bozuk), m, {}, ongoru=True)[1]


def test_ongoru_yarini_bugun_yasayan_yerde_olculeni_aramak_zorunda():
    m = [{"no": "K1", "kimlik": "konu:urun:kiraz"}, {"no": "İ1", "kimlik": "ikiz:Adana"}, {"no": "B1", "kimlik": "10.1/1"}]
    h, neden = hm.suz(_ongoru(), m, {}, ongoru=True)
    assert neden == "" and h["ongoru"]["yer"] == "Güney İspanya" and h["olcum"] == ["meyve tutumu", "su tüketimi"]
    eklenen = hm.suz(_ongoru(yer_arama="Tunisia"), m, {}, ongoru=True)[0]
    assert eklenen["halkalar"][0]["aramalar"][0].startswith("tunisia ") and len(eklenen["halkalar"][0]["aramalar"][0].split()) <= 8, "yazılmamış yer adını aramaya kod ekler"
    assert "yarını bugün yaşayan yerin" in hm.suz(_ongoru(yer_arama=""), m, {}, ongoru=True)[1]
    assert "hedefin kendisi" in hm.suz(_ongoru(yer="Çukurova"), m, {}, ongoru=True)[1]
    assert "yazılmamış" in hm.suz(_ongoru(ayrilan=""), m, {}, ongoru=True)[1]
    assert "en az iki sonuç" in hm.suz(_ongoru(olcum=["tek sonuç"]), m, {}, ongoru=True)[1]
    assert hm.suz(_ongoru(dayanak=["K1", "İ1"]), m, {}, ongoru=True)[0] is None, "iklim ikizi kanıt değildir"


def test_ongoru_malzemesi_konulari_ikizleri_ve_hafizayi_getirir():
    from app import ogrenme_defteri as od
    y = {f"10.1/{i}": {"doi": f"10.1/{i}", "baslik": f"Wheat trial {i}", "cumleler": [CUMLE], "olcum": True, "gun": "2026-11-01"} for i in range(20)}
    gecmis = [{"kimlik": "kesif:yarin-1", "tur": "kayıt", "hukum": od.TUTMADI, "hipotez": "Fındık ikiz illere kayar", "neden": "n"}]
    m = hm.ongoru_malzemesi(y, {}, gecmis, {"Adana": ["Hatay", "İzmir"]}, 0)
    assert {x["no"][0] for x in m} == {"K", "B", "İ", "D"} and len({x["no"] for x in m}) == len(m)
    assert next(x for x in m if x["no"] == "İ1")["metin"].endswith("Hatay, İzmir")


def test_ongoru_turu_dongude_calisir(kos):
    z = Zeka(ongoru=[_ongoru(dayanak=["B1", "B2"])])
    r = kos.calis(z)
    assert z.ongoru_istegi and r["ongoru"] == r["toplam"]["ongoru"] == 1 and r["toplam"]["eksik_halka"] == {"kayıt": 1}
    assert hm.Depo(kos.durum).oku()["ongoru"] == 1 and any("spain" in a for a in kos.aranan), "o yerde ölçülen aranır"


def test_acik_dunyada_uygulanan_dusunce_yeni_sayilmaz_hafizaya_boyle_girer(kos):
    kos.bulunur = lambda sorgu: "straw" in sorgu.lower()
    r = kos.calis(Zeka(bag=[_bag()]))
    assert "arama hizmeti yok" in r["acik_kaynak"] and r["acik_taranan"] == [] and "acik" not in kos.hepsi()[0], "hizmet yokken 'benzeri yok' denmez"
    sayfa = {"url": "https://ornek.org/a", "baslik": "Örnek", "ayni_is": True, "halkalar": ["uygulama", "kayıt"], "kim": "Örnek Birlik", "alinti": "x" * 30}
    kos.tara = lambda h, rota: {"hukum": ak.hukum([sayfa], h["eksik_halka"]["halka"]), "sayfalar": [sayfa], "bakilan": 1}
    for g in range(1, 5):
        r = kos.calis(Zeka(), GUN + hm.timedelta(days=g))
    h = kos.hepsi()[0]
    assert h["acik"]["hukum"] == ak.VAR and h["deger"] is None and r["toplam"]["yenilik"] == {hm.UYGULANIYOR: 1} and r["yeni_birlesimler"] == []
    assert "Örnek Birlik" in hm.ozet(h) and r["acik_taranan"] == [], "taranan düşünce yeniden taranmaz"
    from app import ogrenme_defteri as od
    assert any("Örnek Birlik" in x["neden"] for x in od.oku(kos.durum))


def test_acik_kaynak_basliklari_malzemeye_girer_ama_kanit_sayilmaz():
    k = [{"key": "a", "payload": {"title": "Cooperative tests new feed plan", "subjects": ["drought"], "publisher": "Agrarheute", "region": "Avrupa"}, "sources": ["https://a.de/1"]},
         {"key": "b", "payload": {"title": "drought paper", "subjects": []}, "sources": ["https://doi.org/10.1/2"]}, {"key": "c", "payload": {"title": "Milk price"}, "sources": ["https://a.de/2"]}]
    w = hm.haber_satirlari(hm.basliklar(k), [("kuraklık", "drought")], 1)
    assert [x["kimlik"] for x in w] == ["haber:a"] and w[0]["metin"].startswith("Agrarheute, Avrupa: ")
    assert hm.suz(_bag(dayanak=["Y1", "B1", "W1"]), [{"no": "Y1", "kimlik": "yol:x"}, {"no": "B1", "kimlik": "10.1/1"}, *w], {}, bag=True)[0] is None


def test_aramasi_degisen_hipotez_ayni_dongude_biter(kos):
    kos.bulunur = lambda sorgu: "floor" in sorgu.lower()  # ilk aramalar boş, değişen arama dolu
    r = kos.calis(Zeka([_hipotez()]))
    assert r["degisen_arama"] >= 1 and len(r["sinanan"]) == 1 and kos.hepsi()[0]["durum"] in hm.BITEN
    assert list(r["sure_sn"]) == ["kurma", "tartma", "arastirma", "sinama"]


def test_akla_uymayan_dusunce_arastirilmaz_nedeniyle_hafizada_kalir_ve_kurucuya_gosterilir(kos):
    z = Zeka([_hipotez()], uymaz=lambda h: "Bir ürünün meyvesi başka ürünün çiçeğini dondan koruyamaz.")
    r = kos.calis(z)
    h = kos.hepsi()[0]
    assert h["durum"] == hm.AKLA_UYMADI and r["akla_uymayan"][0]["neden"] == h["akla_uymama"] and r["aranan"] == 0 and z.okuma == []
    z = Zeka([_hipotez()])
    kos.calis(z, GUN + hm.timedelta(days=1))
    assert "dondan koruyamaz" in z.kurma[0]["akla_uymayanlar"][0]["neden"] and len(kos.hepsi()) == 1, "aynı düşünce yeniden kurulmaz"
    assert z.tartilan == [], "geri çevrilen yeniden tartılmaz"


def test_nedeni_yazilmamis_ret_sayilmaz_tartilamayan_dusunce_engellenmez(kos):
    assert hm.tart([_hipotez()], None, lambda p, system, validate: '{"kararlar": [{"no": 1, "olur": false, "neden": "yok"}, {"no": 7, "olur": false, "neden": "listede olmayan bir düşünce"}, "bozuk"]}') == {}

    class Kesik(Zeka):
        def __call__(self, p, system=None, validate=None, **ek):
            if system == hm.TART:
                raise RuntimeError("zaman aşımı")
            return super().__call__(p, system, validate, **ek)
    r = kos.calis(Kesik([_hipotez()]))
    assert any("akla uygunluk" in x for x in r["hatalar"]) and len(r["sinanan"]) == 1
