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
    monkeypatch.setattr(ah.mp, "Istemci", lambda **k: object())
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


def test_ikinci_okuyucu_yayinlarin_tamamini_gorur_eksik_cevap_sessiz_gecmez(kur):
    """İstek düz metin gittiği için sağlayıcı uzun isteği ilk 1.500 karaktere kesiyordu: 20 yayının 2-5'i kalıyordu."""
    calis, _, db, _ = kur
    from app.model_draft import shrink
    kesen = Model()
    r = calis(Model(), lambda p, *a, **ek: kesen(shrink(p, 1500), *a, **ek))
    assert r["yeni_sonuc"] == 1 and len(kesen.yuk["oku"][0]["yayinlar"]) == 7
    assert r["okumalar"] == [{"konu": "Mısırda kısıntılı sulama", "okunan": 7, "sayilan": 7, "uyusmadi": 0, "ilk_okuyucu": {"olumlu": 7}, "ikinci_okuyucu": {"olumlu": 7}}]


def test_hazineye_ulasmayan_yayin_kotu_arama_sayilmaz(kur):
    """22 Aralık 2026: 40 yayını kayıtlı konu okuyucuya 0 yayınla ulaştı; "az yayın" sayılıp iyi çalışan araması değiştirildi."""
    calis, _, db, durum = kur
    assert calis(Model(), Model(), en_cok_konu=0)["yeni_bulgu"] == 7 and _konu(durum)["durum"] == "okunacak"
    db.unlink()                                                                  # sonraki döngü eşitlemeden önceki hazineyle başlar
    m = Model()
    r = calis(m, Model(), en_cok_toplama=0)
    assert r["eksik_hazine"] == [{"konu": "Mısırda kısıntılı sulama", "kayitli": 7, "ulasan": 0}]
    assert (r["degistirilen_arama"], r["okunan_konu"]) == (0, 0) and not m.yuk.get("oku")
    assert _konu(durum)["aramalar"] == ["deficit irrigation maize yield"] and _konu(durum)["durum"] == "aranacak"
    r = calis(Model(), Model())                                                  # aynı aramayla toplar ve bu kez okur
    assert (r["yeni_bulgu"], r["yeni_sonuc"], r["eksik_hazine"]) == (7, 1, [])


def test_kisaltma_json_metninin_sonunu_atmaz():
    from app.model_draft import shrink
    istek = {"yayinlar": [{"no": i, "cumleler": ["Yield rose. " * 200]} for i in range(20)]}
    kisa = json.loads(shrink(json.dumps(istek), 700))
    assert [y["no"] for y in kisa["yayinlar"]] == list(range(20)) and all(len(y["cumleler"][0]) <= 702 for y in kisa["yayinlar"])
    assert shrink("{bozuk " + "a " * 800, 700).endswith("…")


def test_ikinci_okuyucunun_eksik_cevabi_bir_kez_daha_istenir_sonra_gorunur(kur):
    calis, _, db, _ = kur
    az = Model(okuma=lambda p: {"yayinlar": _okuma(p)["yayinlar"][:2]})
    r = calis(Model(), az)
    assert r["denetimden_gecmedi"] == 1 and "7 yayının yalnız 2 tanesine" in r["hatalar"][0] and len(az.yuk["oku"]) == 2 and _sentez(db) == []


def test_ikinci_okuyucunun_alintisindaki_fark_oyu_dusurmez(kur):
    calis, _, db, _ = kur
    farkli = Model(okuma=lambda p: {"yayinlar": [{**y, "alinti": "verim arttı"} for y in _okuma(p)["yayinlar"]]})
    calis(Model(), farkli)
    assert _sentez(db)[0]["payload"]["measures"]["yayin"] == 7 and all("significantly" in s["quote"] for s in _sentez(db)[0]["payload"]["studies"])


def test_ikinci_saglayici_yoksa_sonuc_yazilmaz_nedeni_gorunur(kur):
    calis, _, db, _ = kur
    r = calis(Model(), Model(okuma=lambda p: RuntimeError(ah.NOT_CONFIGURED)))
    assert _sentez(db) == [] and r["hata"] == 1 and "bağımsız ikinci okuyucu cevap vermedi: başka sağlayıcı tanımlı değil" in r["hatalar"][0]


@pytest.mark.parametrize("degis,neden", [
    ({"sonuc": "Verim yüzde 87 artmıştır."}, "Yayınlarda geçmeyen sayı: 87"),
    ({"nedenler": [{"boyut": "iklim", "metin": "Su azdı.", "kaynak": [99]}]}, "Verilmeyen kaynak numarası"),
    ({"nedenler": [{"boyut": "iklim", "metin": "Su azdı.", "kaynak": []}]}, "en az bir yayına dayanmalı"),
    ({"turkiye": "Türkiye'de uygulanır mı?"}, "alanları dolu olmalı"),
    ({"turkiye": "Ancak yüksek dozda verim düşüşü riski var. Kompostla birlikte uygulama öne çıkmalı."}, "kendi başına okunmalı"),
    ({"turkiye": "Bu bölgeler, İspanya gibi ülkelerin iklimine benziyor."}, "kendi başına okunmalı"),
    ({"turkiye": "Su giderinin azalması beklenir. Kaynaklarda Türkiye'den yayın bulunmamaktadır."}, "yayın yokluğundan söz etme"),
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


def _hafizaya(db, numaralar, gun, cumle=CUMLE):
    """Başka bir motorun hafızaya koyduğu yayınlar (havuz aramasından gelmez)."""
    kayit = [knowledge.entry("research", f"baska:{i}", {"title": f"Deficit irrigation maize yield study {i}", "subjects": ["mısır"], "finding": cumle.format(n=i), "location": "-",
                             "design": "özet", "verification": "künye", "doi": f"10.9999/b{i}", "year": 2026}, [f"https://doi.org/10.9999/b{i}"], origin="science") for i in numaralar]
    knowledge.store(db, kayit, gun.isoformat())


def test_yeni_yayin_gelince_biten_konu_yeniden_ogrenilir(kur):
    """Editör isteği (22 Aralık 2026): "sürekli öğrenen, öğrendiklerinden tekrar tekrar sonuçlar çıkarmalı"."""
    calis, _, db, durum = kur
    calis(Model(), Model())
    m, sekiz, bitis = Model(okuma=lambda p: {"yayinlar": [{**y, "yon": "olumlu" if "trial" in p["yayinlar"][i]["baslik"] else "olumsuz"}
                                             for i, y in enumerate(_okuma(p)["yayinlar"])]}), date(2026, 12, 30), date(2027, 1, 12)
    d = Model(okuma=m.okuma)
    _hafizaya(db, [50, 51], sekiz)
    assert calis(m, d, gun=sekiz)["yeniden_acilan"] == 0, "iki yayın sonucu yeniden açmaya yetmez"
    _hafizaya(db, [52, 53, 54, 55], sekiz)
    assert calis(m, d, gun=date(2026, 12, 25))["yeniden_acilan"] == 0, "konu haftada birden sık açılmaz"
    r = calis(m, d, gun=sekiz)
    assert (r["yeniden_acilan"], r["yeni_sonuc"]) == (1, 1), r
    p = _sentez(db)[0]["payload"]
    assert p["change"] == {"onceki_karar": "tutarlı", "yeni_karar": "koşula bağlı", "karar_degisti": True, "eklenen_yayin": 6} and p["revision"] == 2
    assert m.yuk["uret"][0]["onceki_sonuc"]["finding"] and r["sonuclar"][0]["degisim"]["karar_degisti"]
    assert calis(m, d, gun=bitis)["yeniden_acilan"] == 0 and "yenileme" not in _konu(durum), "okunan yayın yeniden saymaz"


def test_sinir_dolu_konuda_yeni_yayina_yer_acilir_disarida_kalan_yeniden_acmaz():
    kayit = lambda i: {"kind": "research", "key": f"k{i:03}", "recorded": "2026-12-22", "sources": [f"https://doi.org/10.1/{i}"],
                       "payload": {"doi": f"10.1/{i}", "title": "maize deficit irrigation yield", "finding": "Yield rose."}}
    k = {"aramalar": ["deficit irrigation maize yield"], "durum": "bitti", "toplandi": "2026-12-22", "okundu": {f"10.1/{i}": True for i in range(40)}}
    hepsi = [kayit(i) for i in range(60)]
    secilen = [y["doi"] for y in ah.havuz("x", k, hepsi)]
    assert len(secilen) == ah.EN_COK_YAYIN and sum(d not in k["okundu"] for d in secilen) == ah.YENI_YER
    assert ah.ogrenilecek("x", k, hepsi, date(2027, 1, 5)) == 20
    k["disarida"] = [f"10.1/{i}" for i in range(40, 60)]
    assert ah.ogrenilecek("x", k, hepsi, date(2027, 1, 5)) == 0


def test_yenileme_yeni_konularin_sirasini_yemez(kur, monkeypatch):
    calis, _, db, durum = kur
    calis(Model(), Model())
    d = json.loads(durum.read_text(encoding="utf-8"))
    ilk = next(iter(d["konular"].values()))
    d["konular"] = {f"k{i}": {**ilk, "ad": f"Konu {i}", "durum": "okunacak", **({"yenileme": 5} if i < 5 else {})} for i in range(10)}
    durum.write_text(json.dumps(d), encoding="utf-8")
    m = Model()
    calis(m, Model(), en_cok_konu=3)
    assert [y["konu"] for y in m.yuk["uret"]] == ["Konu 5", "Konu 6", "Konu 0"]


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
    dongu = (Path(__file__).resolve().parents[1] / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    satir = dongu.split("step arastirma_havuzu ")[1][:400]
    butce = int(re.search(r"--butce-sn (\d+)", satir)[1])
    sure = re.search(r'timeout (\d+|"\$HAVUZ_SURE")', satir)[1]
    # 1 Ocak 2027: süre değişkense iki değeri de (ücretli sağlayıcı açık ve yerel model) sınanır.
    kesmeler = [int(sure)] if sure.isdigit() else [int(x) for x in re.findall(r"HAVUZ_SURE=(\d+)", dongu)]
    assert kesmeler and all(k - butce >= 250 for k in kesmeler), "son çağrı (90 sn cevap + 65 sn hız sınırı beklemesi + 90 sn yeniden deneme) sığmalı"


def test_yeni_fikir_kaydedilir_sinanir_ve_sonraki_uretime_girer(kur):
    """Editör yönü (22 Aralık 2026): "Denenmişlerden daha iyi şeyler çıkarmak, öğrenerek, tecrübe ederek"."""
    calis, _, db, _ = kur
    fikir = {"fikir": "Kısıntılı sulamayı malçla birleştir", "neden_daha_iyi": "Toprak nemi daha uzun kalabilir", "deneme": "Bir köşede nem ve verim ölçülür",
             "arama": "deficit irrigation mulch combined maize", "kaynak": [1, 2]}
    tek = {**fikir, "fikir": "Tek yayına dayanan fikir", "kaynak": [1]}
    r = calis(Model(sonuc=_sonuc(gelistirme=[fikir, tek])), Model())
    p = _sentez(db)[0]["payload"]
    assert [x["fikir"] for x in p["improvement"]] == [fikir["fikir"]] and p["improvement"][0]["status"] == ah.YENI_FIKIR and len(p["improvement"][0]["sources"]) == 2
    assert r["yeni_sonuc"] == 1 and r["yeni_konu"] >= 1, "fikri sınayan arama yeni konu olur"
    m = Model()
    calis(m, Model(), gun=date(2027, 3, 1))
    calis(m, Model(), gun=date(2027, 3, 25))
    assert any((y["onceki_sonuc"] or {}).get("improvement") for y in m.yuk["uret"])


def test_soru_ve_hatali_cumle_kodla_cikar_bosalan_madde_duser():
    y = _sonuc(turkiye="Peki Türkiye'de olur mu? Uygulanması hâlinde su giderinin azalması beklenir. Karadeniz çok bulutludur.")
    y.setdefault("gelistirme", [])
    y["nedenler"] = [*y["nedenler"], {"boyut": "teknik", "metin": "Bu neden doğru mu?", "kaynak": [1]}]
    t = ah.cumle_at(y, ["Karadeniz çok bulutludur."])
    assert t["turkiye"] == "Uygulanması hâlinde su giderinin azalması beklenir." and len(t["nedenler"]) == 1
    assert not ah._kalan(t, ["Karadeniz çok bulutludur."]) and ah._kalan(y, ["Karadeniz çok bulutludur."])


def test_birlesen_fikir_yayinlarla_sinanir_ve_kayda_girer(kur):
    """Editör yönü (22 Aralık 2026): "ürettiklerinden farklı sonuçlar çıkarmaya devam etsin"."""
    calis, _, db, durum = kur
    fikir = {"fikir": "Az su ile malç birlikte çalışır", "dayanak": ["a", "b"], "dayanak_basliklari": ["Az su", "Malç"]}
    d = ah.durum_oku(durum, GUN)
    next(iter(d["konular"].values())).update(fikir)
    ah.durum_yaz(durum, d)
    m = Model()
    calis(m, Model())
    assert m.yuk["uret"][0]["sinanan_fikir"] == {"fikir": fikir["fikir"], "ciktigi_sonuclar": ["Az su", "Malç"]} and "sinanan_fikir" in ah.URET
    s = _sentez(db)[0]
    assert s["payload"]["idea"]["derived_from"] == ["a", "b"] and s["payload"]["idea"]["status"] == ah.YENI_FIKIR
    assert all(k.startswith("https://doi.org/") for k in s["sources"]), "dayanak yayınlardır, sistemin kendi yazısı kaynak olmaz"
    assert yazi_masasi._havuz_konulari(knowledge.latest(db))[0]["notlar"]["birlesen_sonuclar"]["fikir"] == fikir["fikir"]


def test_yapay_zekanin_istedigi_konu_birikenlerin_arkasinda_beklemez(kur, monkeypatch):
    calis, _, _, durum = kur
    d = ah.durum_oku(durum, GUN)
    for i, ad in enumerate(["soil cover crop", "goat feed barley", "olive pruning timing", "silage deficit irrigation"]):
        ah.ekle(d, [{"ad": ad, "arama": ad, "boyut": "iklim"}], "cozum", ah.ISTEYEN if i > 1 else "önceki sonuç", GUN)
    d["konular"][list(d["konular"])[-1]].update(fikir="Az suyla silaj", dayanak=["a", "b"], dayanak_basliklari=["A", "B"])
    ah.durum_yaz(durum, d)
    sira = []
    monkeypatch.setattr(ah.mp, "openalex_ara", lambda ist, arama, n, yildan: sira.append(arama) or [])
    calis(Model(), Model())
    assert sira[0] == "silage deficit irrigation" and sira.index("olive pruning timing") == 2, "birleşen fikir en önde, istenen ile biriken dönüşümlü"


def test_openalex_geri_cevirince_havuz_oteki_dizinlerden_dolar(kur, monkeypatch):
    calis, _, db, _ = kur

    def ret(*a, **k):
        raise ah.mp.Erisilemedi("HTTP 429: 2 yeniden denemeden sonra sürdü")
    sorulan = {}

    def dizin(ad, yayinlar):
        return lambda ist, arama, n, yildan, suzgec: sorulan.update({ad: suzgec}) or yayinlar
    monkeypatch.setattr(ah.mp, "openalex_ara", ret)
    cekilmis = {**_yayin(9), "baslik": "RETRACTED: Deficit irrigation maize yield trial 9"}
    monkeypatch.setattr(ah.mp, "europepmc_ara", dizin("europepmc", [_yayin(i) for i in range(1, 5)] + [cekilmis]))
    monkeypatch.setattr(ah.mp, "crossref_ara", dizin("crossref", [_yayin(i) for i in range(3, 8)]))
    r = calis(Model(), Model())
    assert r["yeni_sonuc"] == 1 and r["hata"] == 0 and r["dizin"] == {"europepmc+crossref": 1}
    dois = [e["payload"]["doi"] for e in knowledge.latest(db, kinds=["research"])]
    assert sorted(dois) == [f"10.1234/a{i}" for i in range(1, 8)], "iki dizindeki aynı yayın bir kez, geri çekilen hiç"
    assert "PPR" in sorulan["europepmc"] and "Retracted" in sorulan["europepmc"] and "journal-article" in sorulan["crossref"]
    monkeypatch.setattr(ah.mp, "europepmc_ara", ret)
    monkeypatch.setattr(ah.mp, "crossref_ara", ret)
    with pytest.raises(ah.mp.Erisilemedi):
        ah._ara(None, "x")
