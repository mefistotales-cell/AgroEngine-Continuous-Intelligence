"""Araştırma havuzu: konu, toplama, iki bağımsız okuma, sayım, üretim süzgeci, aramayı değiştirme (ağ ve gerçek model yok)."""
from __future__ import annotations

import json
from datetime import date

import pytest

from app import arastirma_havuzu as ah, hafiza_raporu, knowledge, yazi_masasi

GUN = date(2026, 12, 22)
UYGUN = {"verdict": "uygun", "issues": []}
CUMLE = "Deficit irrigation of maize significantly increased grain yield by {n}% compared with full irrigation."


def _yayin(i, konu="Deficit irrigation maize yield", cumle=CUMLE):
    return {"baslik": f"{konu} trial {i}", "ozet": cumle.format(n=10 + i), "doi": f"10.1234/a{i}", "dergi": "Field Crops Research", "yil": 2020,
            "ulkeler": ["TR"] if i == 1 else ["ES"]}


@pytest.fixture
def kur(tmp_path, monkeypatch):
    """Tek konulu havuz; `aramalar` arama metnine göre yayın listesi verir."""
    aramalar = {"deficit irrigation maize yield": [_yayin(i) for i in range(1, 8)]}
    gercek = ah.ayar()
    monkeypatch.setattr(ah, "ayar", lambda yol=None: {**gercek, "konular": [["cozum", "iklim", "Mısırda kısıntılı sulama", "deficit irrigation maize yield"]]})
    monkeypatch.setattr(ah.mp, "openalex_ara", lambda ist, arama, n, yildan: aramalar.get(arama, []))
    monkeypatch.setattr(ah.mp, "Istemci", lambda: object())
    db, durum = tmp_path / "h.duckdb", tmp_path / "durum.json"

    def calis(rota, denetci=None, gun=GUN, **ek):
        return ah.calistir(tmp_path / "cikti", db, db, durum, rota=rota, denetci=denetci, gun=gun, **ek)
    return calis, aramalar, db, durum


def _okuma(p, yon="olumlu", ilgili=lambda y: True):
    return {"yayinlar": [{"no": y["no"], "ilgili": ilgili(y), "yon": yon, "alinti": y["cumleler"][0]} for y in p["yayinlar"]]}


def _sonuc(**degis):
    return {"sonuc": "Kısıntılı sulama verimi korumuştur.", "nedenler": [{"boyut": "iklim", "metin": "Su kritik dönemde verilmiştir.", "kaynak": [1]}],
            "oneriler": [{"ne": "Suyu çiçeklenmeye ayır", "kim": "sulu mısır üreticisi", "nasil": "sulama çizelgesiyle", "kazanc": "su gideri azalır", "kaynak": [n]} for n in (1, 2)],
            "turkiye": "Uygulanması hâlinde su giderinin azalması beklenir.", "yenilik": "Yayınlar aynı yönü göstermektedir.",
            "malzeme": [{"tur": t, "baslik": "Mısırda az suyla verim", "ozet": "Karşılaştırma sonucu", "kaynak": [1, 2]} for t in ("makale", "haber")],
            "eksik": [], **degis}


class Model:
    """Sahte yapay zekâ: isteğe göre cevap verir, gelen yükleri saklar."""

    def __init__(self, okuma=_okuma, sonuc=None, arama="maize water stress"):
        self.okuma, self.sonuc, self.arama, self.yuk = okuma, sonuc or _sonuc(), arama, {"iste": [], "degistir": [], "oku": [], "uret": [], "denetim": []}

    def __call__(self, p, system=None, validate=None, **ek):
        ad = {ah.ISTE: "iste", ah.DEGISTIR: "degistir", ah.OKU: "oku", ah.URET: "uret"}.get((system or "").split(ah.ai_kopru.DERS_BASLIGI)[0], "denetim")
        yuk = json.loads(p) if isinstance(p, str) else p  # denetçi sözlük alır
        self.yuk[ad].append(yuk)
        v = {"iste": lambda: {"konular": [{"ad": "x"}]}, "degistir": lambda: {"arama": self.arama, "neden": "dar"}, "oku": lambda: self.okuma(yuk),
             "uret": lambda: self.sonuc, "denetim": lambda: UYGUN}[ad]()
        if isinstance(v, Exception):
            raise v
        return json.dumps(v)


def _sentez(db):
    return [e for e in knowledge.latest(db, kinds=["synthesis"])]


def _konu(durum):
    return next(iter(json.loads(durum.read_text(encoding="utf-8"))["konular"].values()))


def test_bastan_sona_konu_toplanir_iki_kez_okunur_ve_oneri_cikar(kur):
    calis, _, db, durum = kur
    m, d = Model(), Model()
    r = calis(m, d)
    assert (r["yeni_bulgu"], r["yeni_sonuc"], r["hata"], r["publish_enabled"]) == (7, 1, 0, False), r["hatalar"]
    p = _sentez(db)[0]["payload"]
    assert p["measures"]["olumlu"] == 7 and p["measures"]["karar"] == "tutarlı" and p["measures"]["turkiye"] == 1 and p["revision"] == 1
    assert all(x["sources"][0].startswith("https://doi.org/10.1234/") for x in p["advice"]) and len(p["studies"]) == 7
    assert len(m.yuk["oku"]) == len(d.yuk["oku"]) == 1 and _konu(durum)["durum"] == "bitti"
    assert calis(m, d)["yeni_sonuc"] == 0 and len(m.yuk["uret"]) == 1, "biten konu yeniden çağrılmaz"


def test_ayni_ya_da_benzer_konu_ikinci_kez_eklenmez():
    d = {"konular": {}, "son_istek": {}}
    k = lambda arama, boyut="iklim": {"ad": "Konu", "arama": arama, "boyut": boyut}
    assert ah.ekle(d, [k("deficit irrigation maize yield")], "cozum", "deneme", GUN) == []
    assert ah.ekle(d, [k("maize yield deficit irrigation"), k("yield 2020 maize"), k("cattle feed cost", "uydurma")], "cozum", "deneme", GUN) == [
        "Konu daha önce istenmiş", "Arama iki-altı İngilizce sözcük olmalı, rakam olmamalı", "Konunun adı, araması ya da boyutu eksik"]
    assert ah.ekle(d, [k("cattle feed cost")], "olmayan", "deneme", GUN) == ["bilinmeyen amaç"] and len(d["konular"]) == 1


def test_uydurma_alinti_sayilmaz_ve_okuma_reddedilir(kur):
    calis, _, db, _ = kur
    bozuk = lambda p: {"yayinlar": [{**y, "alinti": "Bu cümle hiçbir yayında geçmiyor"} for y in _okuma(p)["yayinlar"]]}
    r = calis(Model(okuma=bozuk), Model())
    assert r["yeni_sonuc"] == 0 and r["denetimden_gecmedi"] == 1 and "Alıntı yayında aynen geçmiyor" in r["hatalar"][0] and _sentez(db) == []


def test_iki_okuyucu_ayri_karar_verirse_yayin_sayilmaz(kur):
    calis, _, db, _ = kur

    def ayri(p):
        v = _okuma(p)
        v["yayinlar"][0]["yon"] = "olumsuz"
        return v
    calis(Model(), Model(okuma=ayri))
    h = _sentez(db)[0]["payload"]["measures"]
    assert (h["okunan"], h["yayin"], h["okuyucular_uyusmadi"]) == (7, 6, 1)


def test_ikinci_saglayici_yoksa_sonuc_yazilmaz_nedeni_gorunur(kur):
    calis, _, db, _ = kur
    r = calis(Model(), Model(okuma=lambda p: RuntimeError(ah.NOT_CONFIGURED)))
    assert _sentez(db) == [] and r["hata"] == 1 and "bağımsız ikinci okuyucu cevap vermedi: başka sağlayıcı tanımlı değil" in r["hatalar"][0]


@pytest.mark.parametrize("degis,neden", [
    ({"sonuc": "Verim yüzde 87 artmıştır."}, "Yayınlarda geçmeyen sayı: 87"),
    ({"nedenler": [{"boyut": "iklim", "metin": "Su azdı.", "kaynak": [99]}]}, "Verilmeyen kaynak numarası"),
    ({"nedenler": [{"boyut": "iklim", "metin": "Su azdı.", "kaynak": []}]}, "en az bir yayına dayanmalı"),
    ({"turkiye": "Türkiye'de uygulanır mı?"}, "Metinde soru var"),
    ({"oneriler": _sonuc()["oneriler"][:1]}, "En az iki öneri"),
    ({"malzeme": _sonuc()["malzeme"][:1]}, "bir makale ve bir haber")])
def test_suzgec_hatali_sonucu_reddeder(kur, degis, neden):
    calis, _, db, _ = kur
    m = Model(sonuc=_sonuc(**degis))
    r = calis(m, Model())
    assert _sentez(db) == [] and r["denetimden_gecmedi"] == 1 and neden in r["hatalar"][0]
    assert len(m.yuk["uret"]) == 3 and m.yuk["uret"][1]["duzeltmeler"], "ret nedeni yazara geri gider"


def test_az_yayin_cikan_arama_degisir_ve_hak_bitince_kapanir(kur):
    calis, aramalar, _, durum = kur
    aramalar.clear()
    for i in range(1, ah.EN_COK_ARAMA + 1):
        calis(Model(arama=f"maize water stress {'abcd'[i - 1] * 3}"), Model())
    k = _konu(durum)
    assert k["durum"] == "bulunamadı" and len(k["aramalar"]) == ah.EN_COK_ARAMA


def test_arama_degisince_yeni_yayinlar_okunur_konu_disi_yeniden_okunmaz(kur):
    calis, aramalar, db, durum = kur
    aramalar["deficit irrigation maize yield"] = [_yayin(i) for i in range(100, 100 + ah.EN_COK_YAYIN)]  # sınırı konu dışı yayınlar dolduruyor
    aramalar["maize water stress"] = [_yayin(i, "Maize water stress") for i in range(1, 8)]
    iyi = {f"Maize water stress trial {i}" for i in range(1, 8)} | {"Deficit irrigation maize yield trial 100"}
    oku = lambda p: _okuma(p, ilgili=lambda y: y["baslik"] in iyi)
    calis(Model(okuma=oku), Model(okuma=oku))
    assert _sentez(db) == [] and _konu(durum)["aramalar"][-1] == "maize water stress"
    m = Model(okuma=oku)
    r = calis(m, Model(okuma=oku))
    assert r["yeni_sonuc"] == 1, r
    assert {y["baslik"] for y in m.yuk["oku"][0]["yayinlar"]} == iyi, "yalnız ilgisi görülen ve yeni aramayla gelen yayın"


def test_yapay_zeka_yokken_toplama_surer(kur):
    calis, _, db, durum = kur

    def yok(*a, **k):
        raise RuntimeError(ah.NOT_CONFIGURED)
    r = calis(yok)
    assert (r["yeni_bulgu"], r["hata"], r["havuz"]["yapay_zeka"]) == (7, 0, False) and _konu(durum)["durum"] == "okunacak"


def test_geri_cekilen_yayin_havuza_geri_girmez(kur):
    calis, _, db, durum = kur

    def yok(*a, **k):
        raise RuntimeError(ah.NOT_CONFIGURED)
    calis(yok)
    for e in knowledge.latest(db, kinds=["research"])[:3]:
        knowledge.store(db, [knowledge.geri_cekme_surumu(e, "konu dışı", "deneme", "editör")], GUN.isoformat())
    durum.unlink()
    r = calis(yok)
    assert r["yeni_bulgu"] == 0 and _konu(durum)["yayin"] == 4 and _konu(durum)["durum"] == "az yayın"


def test_konu_yenilenince_onceki_sonuc_gider_ve_surum_artar(kur):
    calis, _, db, _ = kur
    calis(Model(), Model())
    m = Model()
    assert calis(m, Model(), gun=date(2027, 3, 1))["yeni_sonuc"] == 0
    assert calis(m, Model(), gun=date(2027, 3, 25))["yeni_sonuc"] == 1
    assert m.yuk["uret"][0]["onceki_sonuc"]["result"] == _sonuc()["sonuc"] and _sentez(db)[0]["payload"]["revision"] == 2


@pytest.mark.parametrize("olumlu,olumsuz,degismedi,karar", [(18, 2, 0, "tutarlı"), (1, 3, 12, "faydasız"), (6, 6, 1, "koşula bağlı"), (4, 1, 0, "koşula bağlı")])
def test_sayim_karari(olumlu, olumsuz, degismedi, karar):
    y = lambda yon: {"yon": yon, "ulke": "Türkiye", "uyusmadi": False}
    h = ah.hesapla([y("olumlu")] * olumlu + [y("olumsuz")] * olumsuz + [y("değişmedi")] * degismedi + [y("belirsiz")] * 3)
    assert h["karar"] == karar and h["yayin"] == olumlu + olumsuz + degismedi


def test_havuz_sonucu_yazi_konusu_olur_ve_raporda_sayilir(kur):
    calis, _, db, _ = kur
    calis(Model(), Model())
    konu = yazi_masasi._havuz_konulari(knowledge.latest(db))
    assert len(konu) == 1 and len(konu[0]["ana"]) == 7 and konu[0]["notlar"]["oneriler"] and "karşılaştırılan 7 yayından" in konu[0]["notlar"]["sayim"]
    say = lambda: hafiza_raporu.donem(_oku(db), GUN, GUN)["bulgu"]["havuz_sonucu"]
    assert say() == 1
    knowledge.store(db, [knowledge.geri_cekme_surumu(_sentez(db)[0], "yanlış", "deneme", "editör")], GUN.isoformat())
    assert say() == 0, "geri çekilen sonuç sayılmaz"


def _oku(db):
    import duckdb
    with duckdb.connect(str(db), read_only=True) as c:
        return hafiza_raporu._oku(c)


def test_havuz_yazisi_oteki_yazilarla_donusumlu_siralanir():
    assert yazi_masasi._donusumlu([1, 2, 3], ["a"]) == [1, "a", 2, 3] and yazi_masasi._donusumlu([], []) == []


@pytest.mark.parametrize("nerede", ["oku", "uret"])
def test_sure_dolunca_konu_yarim_kalir_adim_kesilmeden_biter(kur, monkeypatch, nerede):
    """22 Aralık 2026: v0.7.3'ün ilk çalışmasında adım düştü; başlamış konu süreye bakmıyordu."""
    calis, _, db, durum = kur
    simdi = [0.0]
    monkeypatch.setattr(ah.time, "monotonic", lambda: simdi[0])

    class Yavas(Model):
        def __call__(self, p, system=None, **ek):
            cevap = super().__call__(p, system=system, **ek)
            if len(self.yuk[nerede]) == 1 and simdi[0] < 600:
                simdi[0] = 600.0
            return cevap
    m = Yavas()
    r = calis(m, butce_s=500)
    assert (r["yarim_konu"], r["yeni_sonuc"], r["hata"]) == (1, 0, 0), r["hatalar"]
    assert len(m.yuk[nerede]) == 1 and not m.yuk["denetim"], "süre dolduktan sonra çağrı yapılmaz"
    assert _konu(durum)["durum"] == "okunacak"
    simdi[0] = 0.0
    assert calis(Model(), Model(), butce_s=500)["yeni_sonuc"] == 1, "yarım kalan konu sonraki döngüde baştan okunur"


def test_surenin_sonunda_yeni_konuya_baslanmaz(kur, monkeypatch):
    calis, *_ = kur
    simdi = [0.0]
    monkeypatch.setattr(ah.time, "monotonic", lambda: simdi[0])
    monkeypatch.setattr(ah, "iste", lambda *a: simdi.__setitem__(0, 400.0) or 0)
    m = Model()
    r = calis(m, butce_s=500)
    assert r["yeni_bulgu"] == 7 and r["okunan_konu"] == 0 and not m.yuk["oku"]


def test_dongu_kesme_siniri_adimin_suresinden_genis():
    import re
    from pathlib import Path
    satir = (Path(__file__).resolve().parents[1] / "scripts/server/cycle.sh").read_text(encoding="utf-8").split("step arastirma_havuzu ")[1][:400]
    kesme, butce = int(re.search(r"timeout (\d+)", satir)[1]), int(re.search(r"--butce-sn (\d+)", satir)[1])
    assert kesme - butce >= 250, "son çağrı (90 sn cevap + 65 sn hız sınırı beklemesi + 90 sn yeniden deneme) sığmalı"
