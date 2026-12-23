"""Kaynak nöbeti: susan kaynak görünür, günü kaçan kaynak okunur, yeni bilgi motoru çalıştırır (ağ yok)."""
import json
from datetime import datetime, timedelta, timezone

from app import kaynak_nobeti as kn, robots_gate, source_intake as si

GUN = "2026-12-23"
KAYNAK = {"name": "DEFRA", "homepage": "https://a.org/", "feed_url": "https://a.org/f.atom", "region": "Avrupa", "language": "en", "topics": ["production"]}


def _atom(*girdi):
    return ("<feed xmlns='http://www.w3.org/2005/Atom'>" + "".join(
        f"<entry><title>{t}</title><link href='{u}'/>{z}</entry>" for t, u, z in girdi) + "</feed>").encode()


def test_yalniz_guncelleme_tarihi_yazan_atom_okunur():
    """GOV.UK akışı 152 okumada hiç kayıt vermedi: `published` yok, `updated` var."""
    sayac, tarihsiz = {}, []
    ham = _atom(("Wheat yield survey", "https://a.org/1", "<updated>2026-12-22T09:00:00Z</updated>"),
                ("Old barley report", "https://a.org/2", "<updated>2026-01-02T09:00:00Z</updated>"),
                ("Farm grant", "https://a.org/3", ""),
                ("Milk prices", "https://a.org/4", "<published>2026-12-20T09:00:00Z</published><updated>2026-12-22T09:00:00Z</updated>"))
    r = si.parse_feed(ham, KAYNAK, GUN, sayac, tarihsiz)
    assert [(x["published"], x["date_confidence"]) for x in r] == [("2026-12-22", "orta"), ("2026-12-20", "yüksek")]
    assert sayac == {"gorulen": 4, "kabul": 2, "elenen": {"eski": 1, "tarihsiz": 1}} and tarihsiz[0][0] == "https://a.org/3"
    assert len(si.parse_feed(ham, KAYNAK, GUN)) == 2


class _Izin:
    def __init__(self, evet):
        self.evet = evet

    def can_fetch(self, *a):
        return self.evet


def test_tarihsiz_akisin_tarihi_haber_sayfasindan_okunur(monkeypatch):
    sayfa = b'<html><head><meta property="article:published_time" content="2026-12-21T10:00:00Z"></head></html>'
    istek = []

    def fetch(u, hosts, **k):
        istek.append(u)
        return (_atom(("Wheat yield survey", "https://a.org/1", "")) if u.endswith("atom") else sayfa), u
    monkeypatch.setattr(si, "fetch", fetch)
    monkeypatch.setattr(robots_gate, "rules_for", lambda *a, **k: _Izin(True))
    r = si.read_once(KAYNAK, GUN)
    assert [x["published"] for x in r["items"]] == ["2026-12-21"] and r["sayac"]["sayfadan"] == 1
    istek.clear()
    monkeypatch.setattr(robots_gate, "rules_for", lambda *a, **k: _Izin(False))
    assert si.read_once(KAYNAK, GUN)["items"] == [] and istek == ["https://a.org/f.atom"], "izin yoksa sayfa istenmez"


def test_bos_akis_onarilir_sessiz_yayinciya_dokunulmaz(monkeypatch):
    akis = {"https://a.org/f.atom": _atom(), "https://a.org/feed": _atom(("Wheat yield", "https://a.org/1", "<updated>2026-12-22</updated>"))}
    istek = []

    def fetch(u, hosts, **k):
        istek.append(u)
        if u not in akis:
            raise ValueError("yok")
        return akis[u], u
    monkeypatch.setattr(si, "fetch", fetch)
    monkeypatch.setattr(robots_gate, "rules_for", lambda *a, **k: _Izin(True))
    from app import erisim_onarim
    monkeypatch.setattr(erisim_onarim, "_bilinen", lambda: {"DEFRA": "https://a.org/feed"})
    assert si.read_source(KAYNAK, GUN)["items"] == [] and len(istek) == 1
    r = si.read_source({**KAYNAK, "_bos_onar": "bos"}, GUN)
    assert len(r["items"]) == 1 and r["bos_onarim"] and r["status"] == "ok" and r["onarim"]["yol"] == "bilinen_iyi"
    akis["https://a.org/f.atom"] = _atom(("Old barley", "https://a.org/2", "<updated>2026-01-02</updated>"))
    istek.clear()
    assert "bos_onarim" not in si.read_source({**KAYNAK, "_bos_onar": "bos"}, GUN) and len(istek) == 1
    assert si.read_source({**KAYNAK, "_bos_onar": "olu"}, GUN)["items"], "terk edilmiş akışın öteki yolu denenir"


def test_terk_edilmis_akis_haftada_bir_onarilir():
    d, eski = kn.oku(None), {"gorulen": 9, "elenen": {"eski": 9}}
    for g in ("2026-12-19", "2026-12-20"):
        kn.isle(d, [_tur("a", eski)], g)
    assert kn.onarilacak(d, "a", "2026-12-21") == "bos"
    kn.isle(d, [_tur("a", eski)], "2026-12-21")
    assert kn.onarilacak(d, "a", GUN) == "olu" and [x["ad"] for x in kn.susanlar(d, "2026-12-24")] == ["a"]
    kn.isle(d, [_tur("a", eski, bos_onarim=True)], GUN)
    assert kn.onarilacak(d, "a", GUN) == "" and kn.onarilacak(d, "a", "2026-12-25") == "bos" and kn.onarilacak(d, "a", "2026-12-30") == "olu"
    assert kn.isle(d, [_tur("a", eski, 4, bos_onarim=True)], "2026-12-30")["bos_onarilan"] == ["a"]
    assert kn.onarilacak(d, "a", "2026-12-31") == "olu", "bulunan yol ertesi gün de kullanılır"
    d["kaynak"]["b"] = {"neden": "eski", "okuma": 9, "haber": "2026-12-10", "ilk": "2026-12-01", "son": GUN}
    assert kn.onarilacak(d, "b", GUN) == "bos", "yakında haber vermiş yayıncı yalnız sessizdir"


def test_gunu_kacan_ve_hic_okunmayan_kaynak_gununu_beklemez():
    k = [{"name": f"h{i}", "okuma_gunu": "cuma"} for i in range(20)] + [{"name": "taze", "okuma_gunu": "cuma"}, {"name": "kacan", "okuma_gunu": "cuma"},
                                                                        {"name": "g", "okuma_gunu": "gunluk"}, {"name": "surekli"}]
    d = kn.oku(None)
    d["kaynak"] = {"taze": {"son": "2026-12-18"}, "kacan": {"son": "2026-12-11"}}
    erken, bitti = kn.sirasi_gelen(k, d, GUN)
    assert len(erken) == kn.ERKEN_SINIR + 1 and "g" in erken and not {"taze", "surekli"} & erken and bitti == set()
    assert "kacan" in kn.sirasi_gelen(k[20:], d, GUN)[0]
    d["kaynak"]["g"] = {"son": GUN}
    d["kaynak"]["h0"] = {"deneme_gun": GUN, "deneme": 1}
    erken, bitti = kn.sirasi_gelen(k, d, GUN)
    assert bitti == {"g"} and "h0" not in erken
    d["kaynak"]["g"] = {"deneme_gun": GUN, "deneme": kn.GUNLUK_DENEME}
    assert kn.sirasi_gelen(k, d, GUN)[1] == {"g"}


def _tur(ad, gun_sayac=None, items=0, **ek):
    return {"name": ad, "status": "ok", "item_count": items, "sayac": gun_sayac, **ek}


def test_susan_kaynak_uc_gunde_gorunur():
    d = kn.oku(None)
    bozuk, sakin = {"gorulen": 9, "elenen": {"tarihsiz": 8, "eski": 1}}, {"gorulen": 9, "elenen": {"eski": 9}}
    for g in ("2026-12-19", "2026-12-20", "2026-12-23"):
        r = kn.isle(d, [_tur("bozuk", bozuk), _tur("sakin", sakin), _tur("iyi", None, 3), _tur("bos", {"gorulen": 0}),
                        {"name": "atlanan", "status": "ok", "atlandi": "haftalık", "item_count": None}, {"name": "x", "status": "failed"}], g)
    assert (r["okunan"], r["atlanan"], r["haber_veren"], r["okunamayan"]) == (4, 1, 1, 1)
    assert [(s["ad"], s["neden"]) for s in kn.susanlar(d, GUN)] == [("bos", "boş akış"), ("bozuk", "tarihsiz"), ("sakin", "eski")], "hiç haber vermemiş akış da görünür"
    assert "atlanan" not in d["kaynak"] and "son" not in d["kaynak"]["x"], "sırası gelmeyen okundu sayılmaz"


def _calis(tmp_path, adaylar, simdi, kanit=None):
    (tmp_path / "source-intake.json").write_text(json.dumps({"date": GUN, "candidates": adaylar, "nobet": {"gun": GUN, "okunan": 5}}))
    if kanit is not None:
        (tmp_path / "kanit.json").write_text(json.dumps(kanit))
    return kn.calistir(tmp_path, tmp_path / "nobet.json", tmp_path / "talepler", tmp_path / "kanit.json", simdi)


def test_yeni_haber_ve_kanit_motoru_tetikler(tmp_path):
    t = datetime(2026, 12, 23, 9, tzinfo=timezone.utc)
    haber = lambda a, n: [{"url": f"https://h.org/{a}{i}", "region": "Türkiye"} for i in range(n)]
    assert _calis(tmp_path, haber("a", 30), t, {"okunan": {}, "kanit": []})["tetiklenen"] == [], "ilk kurulumda her şey yeni görünür"
    assert _calis(tmp_path, haber("a", 30) + haber("b", 9), t)["tetiklenen"] == []
    r = _calis(tmp_path, haber("c", 12), t)
    assert [x["motor"] for x in r["tetiklenen"]] == ["sorun_avcisi"] and (tmp_path / "talepler" / "sorun_avcisi").exists()
    (tmp_path / "talepler" / "sorun_avcisi").unlink()  # motor çalıştı
    assert _calis(tmp_path, haber("d", 12), t + timedelta(hours=1))["tetiklenen"] == [], "ara süresi dolmadan yeniden tetiklenmez"
    assert _calis(tmp_path, haber("e", 12), t + timedelta(hours=4))["tetiklenen"]
    r = _calis(tmp_path, [], t, {"okunan": {"u": {"gun": "2026-12-22", "durum": "robots yasağı"}}, "kanit": [1]})
    assert [x["motor"] for x in r["tetiklenen"]] == ["resmi_kanit", "neden_motoru"]
    assert json.loads((tmp_path / "kaynak-nobeti.json").read_text())["publish_enabled"] is False


def test_tetiklenen_motorlar_donguda_istegi_dinler():
    from pathlib import Path
    dongu = (Path(__file__).resolve().parents[1] / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    nobet = dongu.index("\nstep kaynak_nobeti ")
    assert dongu.index("\nstep source_intake ") < nobet
    assert all(dongu.index(f"\nperiyot {m} ") > nobet for m in ("sorun_avcisi", "kaynak_arama", "resmi_kanit", "neden_motoru"))


def test_bekci_susan_kaynagi_soyler(tmp_path):
    from app import motor_bekcisi as mb

    class B:
        out = tmp_path
    assert mb.susan_kaynak(B) == []
    (tmp_path / "kaynak-nobeti.json").write_text(json.dumps({"susan": [{"ad": "DEFRA", "neden": "tarihsiz"}]}))
    assert "DEFRA" in json.dumps(mb.susan_kaynak(B), ensure_ascii=False)


def test_okuma_turu_nobeti_yazar(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    k = {"homepage": "https://a.org/", "region": "ABD", "language": "en", "topics": []}
    monkeypatch.setattr(si, "registry", lambda: [{**k, "name": "h", "okuma_gunu": "pazartesi"}, {**k, "name": "g", "okuma_gunu": "gunluk"}])
    okunan = []

    def oku(s, day):
        okunan.append((s["name"], s["okuma_gunu"]))
        return {"name": s["name"], "status": "ok", "items": []}
    monkeypatch.setattr(si, "read_source", oku)
    r = si.run(tmp_path / "1", None, tmp_path / "n.json")
    assert sorted(okunan) == [("g", None), ("h", None)] and r["nobet"]["okunan"] == 2 and [x["item_count"] for x in r["sources"]] == [0, 0]
    okunan.clear()
    r = si.run(tmp_path / "2", None, tmp_path / "n.json")
    assert [a for a, _ in okunan] == ["h"] and [x["item_count"] for x in r["sources"]] == [0, None], "günlük kaynak günde bir kez okunur"


def _dusen(ad, hata="HTTP Error 403: Forbidden"):
    return {"name": ad, "status": "failed", "error": hata, "items": []}


def test_kapali_site_dinlendirilir_acilinca_olagan_duzene_doner():
    d, s = kn.oku(None), {"name": "a"}
    for _ in range(kn.DINLENME_HATA - 1):
        kn.isle(d, [_dusen("a")], "2026-12-23")
    assert kn.dinleniyor(d, s, "2026-12-23") is None, "bir günlük kesinti dinlendirme sayılmaz"
    kn.isle(d, [_dusen("a")], "2026-12-23")
    r = kn.dinleniyor(d, s, "2026-12-23")
    assert (r["status"], r["error"], r["dinleniyor"], r["items"]) == ("failed", "HTTP Error 403: Forbidden", True, [])
    assert kn.isle(d, [r], "2026-12-23")["dinlenen"] == 1 and d["kaynak"]["a"]["hata"] == kn.DINLENME_HATA, "dinlenme deneme sayılmaz"
    assert kn.dinleniyor(d, s, "2026-12-24") is None, "ertesi gün bir kez denenir"
    kn.isle(d, [_dusen("a")], "2026-12-30")
    assert kn.dinleniyor(d, s, "2027-01-01") and kn.dinleniyor(d, s, "2027-01-02") is None, "yedi günden sonra üç günde bir"
    assert kn.dinleniyor(d, {"name": "a", "api": "openalex_kurum"}, "2026-12-30") is None
    kn.isle(d, [{"name": "a", "status": "ok", "items": [], "item_count": 1}], "2027-01-02")
    assert kn.dinleniyor(d, s, "2027-01-02") is None and "hata" not in d["kaynak"]["a"]


def test_okuma_turu_kapali_siteye_istek_gondermez_ama_okunamiyor_der(tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setattr(si, "registry", lambda: [{"name": "a", "homepage": "https://a.org/", "region": "ABD", "language": "en", "topics": []}])
    istek = []

    def oku(s, day):
        istek.append(s["name"])
        return _dusen("a")
    monkeypatch.setattr(si, "read_source", oku)
    for i in range(kn.DINLENME_HATA + 2):
        r = si.run(tmp_path / str(i), None, tmp_path / "n.json")
    assert len(istek) == kn.DINLENME_HATA and r["sources"][0]["status"] == "failed" and "403" in r["sources"][0]["error"]
    assert r["nobet"]["dinlenen"] == 1 and (tmp_path / "haber-sayfalari.json").exists()


def test_eski_ve_bozuk_haber_sayfasi_kaydi_atilir(tmp_path):
    yol = tmp_path / "haber-sayfalari.json"
    yol.write_text(json.dumps({"yeni": {"t": "2026-12-20", "b": ["Başlık"], "g": "2026-12-20"}, "eski": {"t": "x", "b": ["y"], "g": "2026-10-01"}, "bozuk": 3}))
    assert list(kn.sayfalari_oku(yol, "2026-12-23")) == ["yeni"]
    yol.write_text("{yarım")
    assert kn.sayfalari_oku(yol, "2026-12-23") == {}
