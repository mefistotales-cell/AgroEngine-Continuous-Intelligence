"""Sunucu kaynak keşfi (ağ yok): grup sıralaması, robots, tarih ölçümü, pakete ve durum dosyasına aktarım."""
import json

from app import kaynak_kesfi as kk
from app import server_sync as ss

ANA = """<a href="/Haberler/2026/tmo-alim-fiyati">1</a><a href="/Haberler/2026/hububat">2</a>
<a href="/kurumsal/hakkimizda">3</a><a href="/yasak/sayfa">4</a><a href="https://baska.gov.tr/x">5</a><a href="/style.css">6</a>"""
SAYFALAR = {
    "https://www.ornek.gov.tr/": ANA,
    "https://www.ornek.gov.tr/Haberler/2026/tmo-alim-fiyati": '<h1>TMO hububat alım fiyatlarını açıkladı</h1><time datetime="2026-12-10">',
    "https://www.ornek.gov.tr/Haberler/2026/hububat": "<h1>Tarihsiz uzun bir duyuru başlığı</h1>",
    "https://www.ornek.gov.tr/kurumsal/hakkimizda": "<h1>Hakkımızda sayfası başlığı</h1>",
}


class Robots:
    def can_fetch(self, agent, url):
        return "/yasak/" not in url


def fetch(url, hosts, accept=None, truncate=False):
    return SAYFALAR[url].encode(), url


def test_haber_grubu_once_tarih_olculur():
    r = kk.kesfet({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, fetch, lambda u: Robots(), "text/html", "Ajan")
    assert r["gruplar"][0]["onek"] == "/Haberler/2026/" and r["gruplar"][0]["baglanti"] == 2
    assert all("baska.gov.tr" not in g["ilk"][0] and not g["onek"].endswith(".css/") for g in r["gruplar"])
    ornek = {o["adres"].rsplit("/", 1)[-1]: o for o in r["ornekler"]}
    assert ornek["tmo-alim-fiyati"]["tarih"] == "2026-12-10" and ornek["hububat"]["tarih"] is None
    assert ornek["sayfa"]["robots"] is False and "baslik" not in ornek["sayfa"]  # yasak sayfa açılmaz
    assert r["tarihli_ornek"] == 1


def test_ana_sayfa_yasaksa_okunmaz():
    class Yasak:
        def can_fetch(self, a, u):
            return False
    istek = []

    def f(url, hosts, accept=None, truncate=False):
        istek.append(url)
        return b"", url
    r = kk.kesfet({"name": "Bakanlık", "homepage": "https://www.ornek.gov.tr/"}, f, lambda u: Yasak(), "text/html", "Ajan")
    assert istek == [] and r["sayfalar"][0]["robots"] is False and r["ornekler"] == []


def test_kesif_pakete_ve_durum_dosyasina(tmp_path):
    state = tmp_path / "state"
    run = state / "runs" / "20261213T060000Z"
    (run / "pilot-output").mkdir(parents=True)
    (run / "pilot-output" / "kaynak-kesfi.json").write_text(json.dumps({"kaynaklar": [{"name": "TMO", "tarihli_ornek": 1}]}))
    (run / "steps.txt").write_text("ok kaynak_kesfi\n")
    hb = {"ts": "20261213T060000Z", "status": "ok", "run": str(run)}
    (state / "uptime.log").write_text(json.dumps(hb) + "\n")
    (state / "heartbeat.json").write_text(json.dumps(hb))
    b = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    assert b["kaynak_kesfi"]["ts"] == "20261213T060000Z" and b["kaynak_kesfi"]["kaynaklar"][0]["name"] == "TMO"
    st = tmp_path / "server-status.json"
    ss.ingest(b, tmp_path / "h.duckdb", st)
    assert json.loads(st.read_text())["kaynak_kesfi"]["kaynaklar"][0]["tarihli_ornek"] == 1
    b2 = {**b, "kaynak_kesfi": None}
    ss.ingest(b2, tmp_path / "h.duckdb", st)  # yeni keşif yoksa önceki korunur
    assert json.loads(st.read_text())["kaynak_kesfi"]["ts"] == "20261213T060000Z"


def test_kesif_24_saatte_bir_calisir(tmp_path, monkeypatch):
    from datetime import datetime, timedelta, timezone
    cagri = []
    monkeypatch.setattr(kk, "run", lambda cikti, adlar: cagri.append(cikti) or {"kaynaklar": []})
    son = tmp_path / "state" / "kaynak-kesfi-son.json"
    t0 = datetime(2026, 12, 13, 8, 0, tzinfo=timezone.utc)
    assert kk.main([str(tmp_path / "o1"), "--son", str(son)], simdi=t0) is not None  # ilk çalışma
    assert kk.main([str(tmp_path / "o2"), "--son", str(son)], simdi=t0 + timedelta(hours=23, minutes=59)) is None
    assert kk.main([str(tmp_path / "o3"), "--son", str(son)], simdi=t0 + timedelta(hours=24)) is not None
    assert len(cagri) == 2 and json.loads(son.read_text())["ts"].startswith("2026-12-14T08:00")
    son.write_text("bozuk")  # bozuk damga: güvenli tarafta çalışır
    assert kk.main([str(tmp_path / "o4"), "--son", str(son)], simdi=t0) is not None


def test_atlanan_dongude_onceki_kesif_pakete_girer(tmp_path):
    state = tmp_path / "state"
    eski, yeni = state / "runs" / "20261213T060000Z", state / "runs" / "20261213T070000Z"
    (eski / "pilot-output").mkdir(parents=True)
    (yeni / "pilot-output").mkdir(parents=True)  # bu döngüde keşif atlandı: dosya yok
    (eski / "pilot-output" / "kaynak-kesfi.json").write_text(json.dumps({"kaynaklar": [{"name": "TMO"}]}))
    beats = [{"ts": "20261213T060000Z", "run": str(eski)}, {"ts": "20261213T070000Z", "run": str(yeni)}]
    assert ss.son_kesif(state, beats)["ts"] == "20261213T060000Z"


def test_ana_sayfa_yasakken_robots_kurallari_raporlanir():
    from app import robots_gate as rg
    kurallar = rg.Rules(rg.PARSED,
                        rg.Rfc9309(["User-agent: *", "Disallow: /$", "Allow: /Haberler/", "Sitemap: https://www.ornek.gov.tr/sitemap.xml"]),
                        "robots.txt okundu")
    istek = []

    def fetch2(url, hosts, accept=None, truncate=False):
        istek.append(url)
        return SAYFALAR[url].encode(), url
    r = kk.kesfet({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, fetch2, lambda u: kurallar, "text/html", "Ajan")
    assert r["sayfalar"][0]["robots"] is False and istek == []          # yasak ana sayfa yine açılmaz
    assert r["robots"]["kurallar"] == ["Disallow: /$", "Allow: /Haberler/"]
    assert r["robots"]["site_haritalari"] == ["https://www.ornek.gov.tr/sitemap.xml"]


def test_tarihli_grup_icin_liste_denemesi_bulundugu_sayfadan():
    r = kk.kesfet({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, fetch, lambda u: Robots(), "text/html", "Ajan")
    assert r["gruplar"][0]["sayfa"] == "https://www.ornek.gov.tr/"
    cagri = []

    def okur(s):
        cagri.append(s)
        return {"status": "ok", "tarihli": 1, "items": [{"title": "TMO hububat alım fiyatlarını açıkladı"}]}
    d = kk.liste_denemesi({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, r, okur)
    assert len(d) == 1 and d[0]["liste_deseni"] == r"^/Haberler/2026/[^?]+$" and d[0]["oge"] == 1
    assert cagri[0]["liste_url"] == "https://www.ornek.gov.tr/" and d[0]["basliklar"] == ["TMO hububat alım fiyatlarını açıkladı"]
    assert kk.liste_denemesi({"homepage": "https://x/"}, {"gruplar": [], "ornekler": [{"onek": "/a/", "tarih": None}]}, okur) == []


def test_adaylar_kayit_disi_ve_isaretli(tmp_path, monkeypatch):
    from app import source_intake as si
    gorulen = []
    monkeypatch.setattr(kk, "kesfet", lambda s, *a: gorulen.append(s["name"]) or {"name": s["name"], "gruplar": [], "ornekler": []})
    monkeypatch.setattr(si, "read_once", lambda s, d: {"status": "ok", "items": []})
    r = kk.run(tmp_path, adlar=("TMO",), aday_listesi=[{"name": "Bursa Ticaret Borsası", "kategori": "borsa", "homepage": "https://www.bursatb.org.tr/"},
                                                    {"name": "TMO", "kategori": "merkezi_kamu", "homepage": "https://tmo.gov.tr/"}])
    assert sorted(gorulen) == ["Bursa Ticaret Borsası", "TMO"]                    # kayıttaki ad aday olarak tekrar taranmaz
    aday = [k for k in r["kaynaklar"] if k.get("aday")]
    assert [k["name"] for k in aday] == ["Bursa Ticaret Borsası"] and aday[0]["kategori"] == "borsa"


def test_aday_listesi_gecerli():
    assert 0 < len(kk.adaylar()) <= 60 and all(a["homepage"].startswith("https://") for a in kk.adaylar())


def test_sayisal_kimlik_tek_grup_ve_dis_alanlar_kaydedilir():
    ana = ('<a href="/kurum-haber/1351/rapor">1</a><a href="/kurum-haber/1354/satis">2</a>'
           '<a href="https://www.tarimorman.gov.tr/TAGEM/Haber/1/x">3</a><a href="http://eski.ornek.gov.tr/a">4</a>')
    sayfalar = {"https://www.ornek.gov.tr/": ana,
                "https://www.ornek.gov.tr/kurum-haber/1351/rapor": "<h1>Fenolojik değerlendirme raporu yayımlandı</h1><p>10.12.2026</p>",
                "https://www.ornek.gov.tr/kurum-haber/1354/satis": "<h1>Hububat satışları sürüyor başlığı</h1><p>3 Aralık 2026 ve 4 Aralık 2026</p>"}

    def f(url, hosts, accept=None, truncate=False):
        return sayfalar[url].encode(), url
    r = kk.kesfet({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, f, lambda u: Robots(), "text/html", "Ajan")
    assert [g["onek"] for g in r["gruplar"]] == ["/kurum-haber/"] and r["gruplar"][0]["baglanti"] == 2
    assert r["sayfalar"][0]["dis_alanlar"] == {"www.tarimorman.gov.tr": ["/TAGEM/Haber/1/x"], "http://eski.ornek.gov.tr": ["/a"]}
    tarih = {o["adres"].rsplit("/", 1)[-1]: o["tarih"] for o in r["ornekler"]}
    assert tarih == {"rapor": "2026-12-10", "satis": None}  # görünür tek tarih alınır; iki farklı tarih tahmin edilmez


def test_baslik_ve_numara_yolu_tek_grup():
    g = kk.gruplar('<a href="/haber/kilis-zeytinyagi/793">1</a><a href="/haber/besni-uzumu/791">2</a>'
                   '<a href="/Haberler/2026/x">3</a>', "https://www.ika.org.tr/", {"www.ika.org.tr"})
    assert set(g) == {"/haber/", "/Haberler/2026/"} and len(g["/haber/"]) == 2


def test_tarihsiz_ornekte_tarih_adaylari_cevresiyle_kaydedilir():
    sayfalar = {"https://www.ornek.gov.tr/": '<a href="/Haber/12/a">1</a><a href="/Haber/13/b">2</a>',
                "https://www.ornek.gov.tr/Haber/12/a": '<h1>Zeytin hasadı başladı başlığı</h1><div class="tarih">12.12.2026</div>'
                                                      '<div class="yan">03.12.2026</div>',
                "https://www.ornek.gov.tr/Haber/13/b": '<h1>Tek tarihli haber başlığı burada</h1><time datetime="2026-12-10">'}

    def f(url, hosts, accept=None, truncate=False):
        return sayfalar[url].encode(), url
    r = kk.kesfet({"name": "Örnek", "homepage": "https://www.ornek.gov.tr/"}, f, lambda u: Robots(), "text/html", "Ajan")
    o = {x["adres"].rsplit("/", 1)[-1]: x for x in r["ornekler"]}
    assert o["a"]["tarih"] is None and [t["ifade"] for t in o["a"]["tarih_adaylari"]] == ["12.12.2026", "03.12.2026"]
    assert 'class="tarih"' in o["a"]["tarih_adaylari"][0]["cevre"] and len(o["a"]["tarih_adaylari"][0]["cevre"]) <= 160
    assert o["b"]["tarih"] == "2026-12-10" and "tarih_adaylari" not in o["b"]  # tarih bulunduysa teşhis yazılmaz


def test_kuresel_kesif_aday_dosyasi_okuma_ozeti_ve_ayri_cikti(tmp_path, monkeypatch):
    from app import source_intake as si
    import app.research_network as rn
    monkeypatch.setattr(rn, "registry", lambda: [])
    monkeypatch.setattr(si, "fetch", fetch)
    monkeypatch.setattr(si, "read_once", lambda s, gun: {"status": "ok", "method": None, "feed_url": "https://www.ornek.gov.tr/rss",
                                                        "items": [{"title": "Wheat harvest"}]})
    import app.robots_gate as rg
    monkeypatch.setattr(rg, "rules_for", lambda u, f: Robots())
    aday = tmp_path / "aday.json"
    aday.write_text(json.dumps({"adaylar": [{"name": "Örnek", "kategori": "ulusal_tarim_kurumu", "homepage": "https://www.ornek.gov.tr/",
                                             "region": "Dünya", "language": "en", "bulut_hatasi": "HTTP Error 403: Forbidden"}]}))
    r = kk.main([str(tmp_path / "o"), "--adaylar", str(aday), "--dosya", "kuresel-kesif.json", "--okuma"])
    assert [k["name"] for k in r["kaynaklar"]] == ["Örnek"]                 # varsayılan Türkiye kaynakları bırakılır
    k = r["kaynaklar"][0]
    assert k["okuma"]["durum"] == "ok" and k["okuma"]["oge"] == 1 and k["okuma"]["ilk_basliklar"] == ["Wheat harvest"]
    assert k["bulut_hatasi"].startswith("HTTP Error 403") and k["aday"] is True
    assert (tmp_path / "o" / "kuresel-kesif.json").exists() and not (tmp_path / "o" / "kaynak-kesfi.json").exists()


def test_kuresel_kesif_pakete_ayri_anahtarla(tmp_path):
    state = tmp_path / "state"
    run = state / "runs" / "20261213T060000Z"
    (run / "pilot-output").mkdir(parents=True)
    (run / "pilot-output" / "kuresel-kesif.json").write_text(json.dumps({"kaynaklar": [{"name": "IMF", "okuma": {"durum": "ok"}}]}))
    (run / "steps.txt").write_text("ok kuresel_kesif\n")
    hb = {"ts": "20261213T060000Z", "status": "ok", "run": str(run)}
    (state / "uptime.log").write_text(json.dumps(hb) + "\n")
    (state / "heartbeat.json").write_text(json.dumps(hb))
    b = ss.export(state, tmp_path / "b.json", code_version="abc1234")
    assert b["kuresel_kesif"]["kaynaklar"][0]["name"] == "IMF" and b["kaynak_kesfi"] is None
    st = tmp_path / "server-status.json"
    ss.ingest(b, tmp_path / "h.duckdb", st)
    assert json.loads(st.read_text())["kuresel_kesif"]["kaynaklar"][0]["okuma"]["durum"] == "ok"
    ss.ingest({**b, "kuresel_kesif": None}, tmp_path / "h.duckdb", st)       # yeni keşif yoksa önceki korunur
    assert json.loads(st.read_text())["kuresel_kesif"]["ts"] == "20261213T060000Z"


def test_onarim_listesi_sunucuda_okunamayanlar_robots_yasagi_haric(tmp_path):
    import duckdb
    from datetime import date
    db = tmp_path / "a.duckdb"
    with duckdb.connect(str(db)) as c:
        c.execute("CREATE TABLE kaynak_ortam_basari(name VARCHAR, ortam VARCHAR, gun DATE, deneme INTEGER, basari INTEGER, "
                  "son_hata VARCHAR, son_basari VARCHAR)")
        bugun = date.today()
        c.executemany("INSERT INTO kaynak_ortam_basari VALUES (?,?,?,?,?,?,?)", [
            ("B", "sunucu", bugun, 4, 0, "HTTP Error 403: Forbidden", None),
            ("A", "sunucu", bugun, 4, 0, "no_feed_discovered", None),
            ("Y", "sunucu", bugun, 4, 0, "robots disallows homepage: robots.txt okundu", None),
            ("O", "sunucu", bugun, 4, 3, None, "20261213T000000Z"),
            ("G", "github", bugun, 4, 0, "x", None)])
    assert kk.basarisizlar(db) == ["A", "B"]
    assert kk.basarisizlar(db, sinir=1) == ["A"]
    assert kk.basarisizlar(tmp_path / "yok.duckdb") == []


def test_onarim_her_gun_siradaki_dilimi_dener():
    from datetime import date, timedelta
    adlar = [f"K{i:03}" for i in range(95)]
    gunler = [kk.gunun_dilimi(adlar, date(2026, 12, 22) + timedelta(days=i)) for i in range(3)]
    assert all(len(set(g)) == 40 for g in gunler) and set().union(*gunler) == set(adlar)  # üç günde hepsi denenir
    assert kk.gunun_dilimi(["B", "A", "A"], date(2026, 12, 22)) == ["A", "B"]


def test_kapali_kaynak_onarima_girer_engel_asilmaz():
    k = lambda ad, notu, acik=False: {"name": ad, "enabled": acik, "access_note": notu}
    assert kk.kapalilar([k("Akis", "makine okunur RSS bulunamadı"), k("Tls", "TLS/sertifika hatası"), k("Acik", "", True),
                         k("Cift", "kurum OpenAlex üzerinden zaten aktif"), k("Yasak", "canlı denetim (http_403) | HTTP 403 erişim"),
                         k("Robots", "robots.txt engeli (aşılmaz)")]) == ["Akis", "Tls"]
    gercek = kk.kapalilar()
    assert "Letonya Gıda ve Veterinerlik Servisi (PVD)" in gercek and "Western Producer" not in gercek and "Fransa CIRAD" not in gercek


def test_onarim_adaylari_resmi_alternatif_kanal_engel_asilmaz():
    """Alternatif kanal yalnız kayıttaki, okunamayan bir kaynağın kendi resmî giriş noktasıdır; robots yasağı ve
    403/402 veren kaynak için aday yoktur; aday adı kayıtta yoktur (ölçümde kayıt kaynağı yerine geçmez)."""
    from pathlib import Path
    kok = Path(__file__).resolve().parents[1]
    kayit = {s["name"]: s for s in json.loads((kok / "config/global_sources.json").read_text(encoding="utf-8"))}
    ad = json.loads((kok / "config/kaynak_onarim_adaylari.json").read_text(encoding="utf-8"))["adaylar"]
    engel = {"DSİ", "Tarım ve Orman Bakanlığı", "AgFunderNews", "AgWeb", "Agronotizie", "CIP", "DairyNZ", "INIA Uruguay",
             "IWMI", "Morning Ag Clips", "RealAgriculture", "Western Producer", "Successful Farming"}
    for a in ad:
        assert a["onarim_icin"] in kayit and a["name"] not in kayit
        assert a["onarim_icin"] not in engel
        assert "403" not in a["bulut_hatasi"] and "402" not in a["bulut_hatasi"]
    assert len({a["name"] for a in ad}) == len(ad)
