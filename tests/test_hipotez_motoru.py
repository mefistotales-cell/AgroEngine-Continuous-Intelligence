"""Hipotez motoru: yapay zekâ kurar, motor boşluğu bulup araştırır, yayınlar sınar, sonuç yeni hipoteze döner (ağ ve model yok)."""
from datetime import date, timedelta
import json
from pathlib import Path
import re
import sqlite3

import pytest

from app import hipotez_motoru as hm, knowledge
from app.analysis_queue import NOT_CONFIGURED

GUN = date(2026, 12, 23)
KOK = Path(__file__).resolve().parents[1]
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
    """yon(iddia) → okuyucunun kararı; hipotezler sırayla verilir."""
    def __init__(self, *cevaplar, yon=lambda iddia: "olumlu", hata=None):
        self.cevaplar, self.yon, self.hata, self.kurma, self.okuma = list(cevaplar), yon, hata, [], []

    def __call__(self, p, system=None, validate=None, **ek):
        p = json.loads(p) if isinstance(p, str) else p
        if self.hata:
            raise RuntimeError(self.hata)
        if system.startswith(hm.KUR):
            self.kurma.append(p)
            cevap = {"hipotezler": self.cevaplar.pop(0) if self.cevaplar else []}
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
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_bulgu(1, "Mulch in wheat", "Mulching increased yield by 9%."), _bulgu(2, "Frost in cherry", "Frost reduced fruit set by 40%.")], "2026-11-01")
    kos.aranan = []

    def ara(ist, sorgu, n=10, dil=None, yildan=2005):
        kos.aranan.append(sorgu)
        return [_yayin(i, sorgu.title()) for i in range(5)] if kos.bulunur(sorgu) else []
    kos.bulunur = lambda sorgu: True
    monkeypatch.setattr(hm.mp, "openalex_ara", ara)
    kos.db, kos.durum, kos.havuz = db, tmp_path / "hip.sqlite3", tmp_path / "havuz.json"
    kos.calis = lambda z, gun=GUN: hm.calistir(tmp_path / "o", db, kos.durum, kos.havuz, rota=z, denetci=z, istemci=object(), gun=gun)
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


def test_yayini_bulunamayan_halkanin_aramasi_degisir_sonra_bosluk_diye_kalir(kos):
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
    assert len(kos.aranan) == n, "biten hipotez yeniden aranmaz"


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
    turlar = [{m["kimlik"] for m in hm.malzeme(d, [], {}, t, GUN)} for t in range(60)]
    assert turlar[1] == {m["kimlik"] for m in hm.malzeme(d, [], {}, 1, GUN)} != turlar[2]
    assert all(sum(k.startswith("2026-12") for k in t) == hm.YENI and len(t) == hm.YENI + hm.ESKI for t in turlar)
    assert len(set().union(*turlar)) > 0.9 * len(d), "sıra döndükçe hazinenin tamamından geçilir"
    yalniz_yeni = {k: y for k, y in d.items() if k.startswith("2026-12")}
    assert len(hm.malzeme(yalniz_yeni, [], {}, 1, GUN)) == hm.YENI + hm.ESKI, "eski kayıt yoksa yeri yeniye kalır"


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
