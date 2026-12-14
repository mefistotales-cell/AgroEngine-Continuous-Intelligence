import json
import urllib.error
import urllib.parse
from datetime import datetime, timedelta, timezone

from app import tob_envanter as te

SIMDI = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)


class Kural:
    def __init__(self, yasak=()):
        self.yasak, self.reason = yasak, "robots.txt okundu"

    def can_fetch(self, agent, url):
        return not any(y in url for y in self.yasak)

    def site_maps(self):
        return ["https://adana.tarimorman.gov.tr/sitemap.xml"]


SAYFA = """<html><body>
<a href="/Haber/1/bugday-hasadi">Buğday hasadı</a>
<a href="/Belgeler/rapor.pdf">2025 Buğday maliyet raporu</a>
<a href="https://adana.tarimorman.gov.tr/Belgeler/rapor.pdf">2025 Buğday maliyet raporu</a>
<a href="/Ilce/Ceyhan">Ceyhan İlçe Müdürlüğü</a>
<a href="https://baska.example.org/x.pdf">dış belge</a>
<a href="/Duyuru/2/narenciye">Narenciye zararlıları</a>
<a href="/files/sulama.docx">Damla sulama el kitabı</a>
</body></html>"""


def kucuk_yapilandirma():
    c = te.yapilandirma()
    return c, [{"plaka": 1, "ad": "Adana"}, {"plaka": 33, "ad": "Mersin"}, {"plaka": 76, "ad": "Iğdır"}]


def test_envanter_81_il_ve_kurumlar_adres_kurali():
    e = te.envanter()
    il = [k for k in e if k["tur"] == "il_mudurlugu"]
    assert len(il) == 81 and len({k["il_plaka"] for k in il}) == 81
    assert {k["id"] for k in e} >= {"tagem", "tepge", "tmo", "dsi", "tigem", "ogm", "esk", "bugem", "haygem"}
    assert te.slug("İzmir") == "izmir" and te.slug("Iğdır") == "igdir" and te.slug("Kahramanmaraş") == "kahramanmaras"
    assert te.slug("Şanlıurfa") == "sanliurfa" and te.slug("Çanakkale") == "canakkale"
    # adres yalnız sunucuda ölçülen illerde doğrulanmış sayılır
    dogru = {k["il"] for k in il if k["adres_dogrulandi"]}
    assert len(dogru) == 25 and "Adana" in dogru
    assert all(k["adresler"][0].endswith(".tarimorman.gov.tr/") for k in il)


def test_olcum_belge_ilce_tekil_robots_yasagi_asilmaz(tmp_path):
    c, iller = kucuk_yapilandirma()
    istekler = []

    def fetch(url, hosts, accept=None, truncate=False):
        istekler.append(url)
        if "mersin" in url:
            raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
        if "igdir" in url:
            raise ValueError("Redirect outside approved publisher: https://baska.gov.tr/")
        if "tarimorman.gov.tr/" in url and "adana" not in url and "arastirma" not in url and "istatistik" not in url:
            raise urllib.error.URLError("[Errno -2] Name or service not known")
        return SAYFA.encode(), url

    def robots_for(u):
        if "www.tarimorman.gov.tr" in u or "dsi.gov.tr" in u:
            return Kural(yasak=("/",))
        if "tigem" in u:
            k = Kural(yasak=("/",))
            k.reason = "erişilemez (bağlantı yok: OSError)"
            return k
        return Kural()

    durum = tmp_path / "d.sqlite3"
    out = te.calistir(tmp_path / "o", durum, parti=200, simdi=SIMDI, fetch=fetch, robots_for=robots_for, c=c, iller=iller)
    # robots yasaklı alan adına sayfa isteği gönderilmez
    assert not any("www.tarimorman.gov.tr" in u or "dsi.gov.tr" in u for u in istekler)
    kay = {r["id"]: r for r in out["kaynaklar"]}
    assert kay["dsi"]["neden"] == "robots_yasagi" and not kay["dsi"]["basarili"]
    assert kay["tigem"]["neden"] == "robots_erisilemez"  # okunamayan robots.txt gerçek yasak sayılmaz
    assert kay["il-33"]["neden"] == "http_403" and kay["il-76"]["neden"] == "adres_degisti"
    assert kay["il-01"]["basarili"] and kay["il-01"]["ilce"] == 1
    # aynı belge iki bağlantıdan gelse de bir kez; dış alan adı belgesi de keşif listesinde (kaynağına bağlı)
    assert out["belge"]["uzanti"]["pdf"] >= 1 and out["belge"]["indirilen"] == 0
    rapor = json.loads((tmp_path / "o" / "tob-erisim.json").read_text())
    assert rapor["publish_enabled"] is False
    h = {x["alan"]: x for x in rapor["hedefler_30_gun"]}
    assert h["Benzersiz bilimsel belge işleme"]["olculen"] == "olculmedi"
    assert all(x["durum"] == "geliştirme hedefi" for x in rapor["hedefler_30_gun"])
    # başarısız kaynak başarı sayılmaz: okuma başarısı yalnız son denemede okunanlardan
    assert rapor["kurum"]["son_denemede_okunan"] < rapor["kurum"]["denenen"]
    pil = {p["id"]: p for p in rapor["pilotlar"]}
    assert pil["bugday-maliyet"]["aday_belge"] >= 1 and pil["bugday-maliyet"]["bulgu"] == "kanıt gerekli"
    kuyruk = json.loads((tmp_path / "o" / "tob-belge-kuyrugu.json").read_text())
    assert all(k["url"].endswith(".pdf") for k in kuyruk) and len({k["url"] for k in kuyruk}) == len(kuyruk)


def test_hafiza_devam_eder_ve_yeniden_deneme_araligi(tmp_path):
    c, iller = kucuk_yapilandirma()
    sayac = []

    def fetch(url, hosts, accept=None, truncate=False):
        sayac.append(url)
        return SAYFA.encode(), url

    durum = tmp_path / "d.sqlite3"
    te.calistir(tmp_path / "o", durum, parti=3, simdi=SIMDI, fetch=fetch, robots_for=lambda u: Kural(), c=c, iller=iller)
    db = te.baglan(durum)
    ilk = {r[0] for r in db.execute("SELECT id FROM profil")}
    assert len(ilk) == 3
    # yarıda kalan iş: ikinci parti önceki üçü atlar, kalanlardan sürer
    te.calistir(tmp_path / "o", durum, parti=3, simdi=SIMDI, fetch=fetch, robots_for=lambda u: Kural(), c=c, iller=iller)
    ikinci = {r[0] for r in db.execute("SELECT id FROM profil")}
    assert len(ikinci) == 6 and ilk < ikinci
    # aynı belge yeniden eklenmez
    n = db.execute("SELECT count(*) FROM belge").fetchone()[0]
    assert n == db.execute("SELECT count(DISTINCT url) FROM belge").fetchone()[0]
    p = db.execute("SELECT basari, deneme, yontem, sonraki_deneme FROM profil WHERE id=?", (sorted(ilk)[0],)).fetchone()
    assert p[:3] == (1, 1, "html_sayfa") and p[3] == (SIMDI + timedelta(days=7)).isoformat(timespec="seconds")
    assert te.sonraki(SIMDI, False, "robots_yasagi", 1) == SIMDI + timedelta(days=30)
    assert te.sonraki(SIMDI, False, "http_5xx", 3) == SIMDI + timedelta(days=4)
    assert te.sonraki(SIMDI, False, "dns", 9) == SIMDI + timedelta(days=30)


def test_neden_ve_icerik_sinifi():
    assert te.neden(urllib.error.HTTPError("u", 429, "x", {}, None)) == "http_429"
    assert te.neden(urllib.error.HTTPError("u", 503, "x", {}, None)) == "http_5xx"
    assert te.neden(urllib.error.URLError("[SSL: CERTIFICATE_VERIFY_FAILED]")) == "ssl"
    assert te.neden(TimeoutError("timed out")) == "zaman_asimi"
    assert te.icerik_sinifi("<script></script>" * 3, 0) == "javascript_icerik"
    assert te.icerik_sinifi("/_layouts/15/start.aspx", 2) == "sharepoint"
    assert te.icerik_sinifi("/_layouts/15/start.aspx", 50) is None
    assert te.icerik_sinifi(SAYFA, 7) is None
    assert te.belge_mi("https://x.gov.tr/a/b.PDF", {"pdf"}) == "pdf"
    assert te.belge_mi("https://x.gov.tr/tepge/Belgeler/PDF%20Yay%C4%B1nlar/2024", {"pdf"}) == "belge"
    assert te.belge_mi("https://x.gov.tr/Haber/1/a", {"pdf"}) is None


def test_damga_varsa_aralik_dolmadan_istek_gondermez(tmp_path, monkeypatch):
    son = tmp_path / "son.json"
    son.write_text(json.dumps({"ts": SIMDI.isoformat()}))
    monkeypatch.setattr(te, "calistir", lambda *a, **k: (_ for _ in ()).throw(AssertionError("istek")))
    yarim = timedelta(hours=te.ARALIK_SAAT) / 2
    assert te.main([str(tmp_path / "o"), "--durum", str(tmp_path / "d"), "--son", str(son)], simdi=SIMDI + yarim) is None
    # aralık dolunca çalışır (sürekli döngüde saatte bir)
    monkeypatch.setattr(te, "calistir", lambda *a, **k: "calisti")
    monkeypatch.setattr(te, "bellek_siniri", lambda: None)
    assert te.main([str(tmp_path / "o"), "--durum", str(tmp_path / "d"), "--son", str(son)],
                   simdi=SIMDI + timedelta(hours=te.ARALIK_SAAT, minutes=1)) == "calisti"
    assert te.ARALIK_SAAT <= 1


def test_yerel_bilgi_site_haritasi_ve_81_il_envanteri(tmp_path):
    c, _ = kucuk_yapilandirma()
    sayfa = """<a href="/Haber/1/x">Buğday ekim zamanı ve tohumluk önerileri</a>
<a href="/Duyuru/2/y">Turunçgillerde ilaçlama zamanı (Tahmin ve Erken Uyarı)</a>
<a href="/Duyuru/3/z">Zirai don uyarısı</a><a href="/a">Anasayfa</a>"""
    harita_dizin = b"<sitemapindex><sitemap><loc>https://adana.tarimorman.gov.tr/sm1.xml</loc></sitemap></sitemapindex>"
    harita = (b"<urlset><url><loc>https://adana.tarimorman.gov.tr/Belgeler/2021%20Pamuk%20Raporu.pdf</loc></url>"
              b"<url><loc>https://baska.gov.tr/d.pdf</loc></url></urlset>")

    def fetch(url, hosts, accept=None, truncate=False):
        if url.endswith("sitemap.xml"):
            return harita_dizin, url
        if url.endswith("sm1.xml"):
            return harita, url
        return sayfa.encode(), url

    durum = tmp_path / "d.sqlite3"
    iller = [{"plaka": 1, "ad": "Adana"}, {"plaka": 33, "ad": "Mersin"}]
    out = te.calistir(tmp_path / "o", durum, parti=1, simdi=SIMDI, fetch=fetch, robots_for=lambda u: Kural(), c=c,
                      iller=iller)  # parti 1: yalnız ilk sıradaki kaynak
    db = te.baglan(durum)
    ilk = db.execute("SELECT id FROM profil").fetchone()[0]
    # il müdürlüğünü doğrudan ölç
    k = next(x for x in te.envanter(c, iller) if x["id"] == "il-01")
    r = te.olc(k, fetch, lambda u: Kural(), "text/html", "AgroEngineResearch", {"pdf"}, SIMDI, c["yerel_bilgi_sozlugu"])
    te.kaydet(db, k, r, SIMDI)
    db.commit()
    kat = {y["kategori"] for y in r["yerel"]}
    assert kat == {"ekim_hasat_takvimi", "hastalik_zararli_uyarisi", "zirai_don_kuraklik"}
    # site haritası dizini izlenir; yalnız kurumun alan adındaki belge alınır, metin adresten çözülür
    assert [b["metin"] for b in r["belgeler"]] == ["2021 Pamuk Raporu.pdf"] and r["site_haritasi"]["okunan"] == 2
    rap = te.rapor(db, te.envanter(c, iller), c, {}, [r], durum)
    il = {x["il"]: x for x in rap["il_envanteri"]}
    assert len(il) == 2 and il["Adana"]["durum"] == "okundu" and il["Adana"]["belge"] == 1
    assert il["Adana"]["yerel_bilgi"]["zirai_don_kuraklik"] == 1
    assert ilk != "il-33" and il["Mersin"]["durum"] == "olculmedi"  # ölçülmeyen il ölçülmedi kalır
    # ilk partideki kurum da aynı bağlantıları kendi alan adında verdi: her kaynak ayrı sayılır
    assert rap["yerel_bilgi"]["ekim_hasat_takvimi"] == 2 and out["publish_enabled"] is False
    assert len(te.rapor(db, te.envanter(c), c, {}, [], durum)["il_envanteri"]) == 81


# ---------- #419 §5: ağ teşhisi, eski alan adı, enstitüler, kabul ve ana site raporu ----------

def test_vekil_403_ve_baglanti_sifirlamasi_ortam_ag_kisitlamasi_kurum_hatasi_sayilmaz():
    assert te.neden(urllib.error.URLError(OSError("Tunnel connection failed: 403 Forbidden"))) == "ortam_ag_kisitlamasi"
    assert te.neden(ConnectionResetError(104, "Connection reset by peer")) == "ortam_ag_kisitlamasi"
    assert te.neden(urllib.error.HTTPError("https://x.gov.tr/", 403, "Forbidden", {}, None)) == "http_403"  # kurumun 403'ü


def test_eski_alan_adi_ve_http_80_site_haritasi_httpse_cevrilir():
    assert te.adres_duzelt("http://arastirma.tarim.gov.tr/tagem/Belgeler/a.pdf") == "https://arastirma.tarimorman.gov.tr/tagem/Belgeler/a.pdf"
    assert te.adres_duzelt("http://adana.tarimorman.gov.tr:80/sitemap.xml") == "https://adana.tarimorman.gov.tr/sitemap.xml"
    assert te.adres_duzelt("https://vetkontrol.tarim.gov.tr/pendik") == "https://vetkontrol.tarimorman.gov.tr/pendik"
    assert te.adres_duzelt("http://baska.example.org/x") == "http://baska.example.org/x"  # resmî olmayan http dokunulmaz
    b = te.baglantilar('<a href="http://arastirma.tarim.gov.tr/etae/Belgeler/r.pdf">Rapor</a>', "https://adana.tarimorman.gov.tr/")
    assert b == [("https://arastirma.tarimorman.gov.tr/etae/Belgeler/r.pdf", "Rapor")]


def test_enstitu_ve_alt_alan_adlari_olculmedi_olarak_envanterde():
    env = {k["id"]: k for k in te.envanter()}
    for kid in ("zmmae", "sumae", "ktae", "yalovabahce", "etae", "alata", "dagtem", "koyunculuk", "bursagida"):
        k = env[f"tagem-{kid}"]
        assert k["adresler"] == [f"https://arastirma.tarimorman.gov.tr/{kid}"] and k["bilinen_erisim"] == "olculmedi"
    for kid in ("kutuphane", "bulten", "akademi"):
        assert env[f"tob-{kid}"]["adresler"] == [f"https://{kid}.tarimorman.gov.tr/"] and env[f"tob-{kid}"]["tur"] == "alt_alan_adi"
    assert {"vetkontrol-pendik", "vetkontrol-bornova", "vetkontrol-konya"} <= set(env)


def test_kabul_ve_ana_site_raporu_basari_sayilmaz():
    env = te.envanter()
    okunan = [k for k in env if k["id"] in ("tagem-zmmae", "il-01", "tob-kutuphane", "tob")]
    k = te.kabul(env, okunan)
    assert k["enstitu_okunan"] == ["tagem-zmmae"] and k["alt_alan_adi_okunan"] == 3  # www sayılmaz
    a = te.ana_site({"tob": ("tob", "bakanlik", None, 1, 0, "robots_yasagi")})
    n = json.loads(te.OPENALEX.read_text(encoding="utf-8"))["ozet"]["benzersiz_kunye"]
    assert a["basari_sayilmaz"] and a["ozet"] == f"robots_yasagi; açık kanallardan {n} yayın; izin taslağı hazır"


def test_sira_enstitu_alt_alan_ve_ana_site_once_zamani_gelmeyen_beklenir(tmp_path):
    db = te.baglan(tmp_path / "e.sqlite3")
    simdi = datetime(2026, 12, 13, 18, tzinfo=timezone.utc)
    env = [{"id": "gm-1", "tur": "genel_mudurluk"}, {"id": "il-01", "tur": "il_mudurlugu"},
           {"id": "tob", "tur": "bakanlik"}, {"id": "tob-bulten", "tur": "alt_alan_adi"},
           {"id": "tagem-sumae", "tur": "enstitu"}, {"id": "tagem-ktae", "tur": "enstitu"}]
    db.execute("INSERT INTO profil (id, sonraki_deneme) VALUES ('tagem-ktae', '2026-12-20T00:00:00+00:00')")
    assert [k["id"] for k in te.sira(db, env, simdi, 4)] == ["tagem-sumae", "tob-bulten", "tob", "gm-1"]


SP_SAYFA = """<html><head><link href="/_layouts/15/1055/styles/corev15.css" rel="stylesheet"></head><body>
<a href="/Menu/117/Yayinlar">YAYINLAR</a>
<a href="/Link/17/Yayinlarimiz">Yayınlarımız</a>
<a href="/Menu/95/Misafirhane-Ucret-Tarifesi">MİSAFİRHANE</a>
<a href="/Duyuru/1/ihale-ilani-yayin">İhale ilanı yayın</a>
<a href="/Menu/106/Koordinasyon-Ve-Tarimsal-Veriler">Tarımsal Veriler</a>
<a href="/BelgelerArsiv/Yayinlarimiz/turuncgil.pdf">Turunçgil yetiştiriciliği</a>
</body></html>"""
YAYIN_SAYFA = """<html><body><a href="/BelgelerArsiv/Yayinlarimiz/nar.pdf">Nar</a>
<a href="https://cdniys.tarimorman.gov.tr/api/File/GetFile/1/x.pdf">Brifing</a></body></html>"""


def test_sharepoint_baglantili_sayfa_okunur_derin_katman_ve_haric_sozcuk():
    c = te.yapilandirma()
    pro = te.protokol(c)
    istekler = []

    def fetch(url, hosts, accept=None, truncate=False):
        istekler.append(url)
        return (YAYIN_SAYFA if "Yayin" in url or "Veriler" in url else SP_SAYFA).encode(), url

    k = {"id": "il-01", "ad": "Adana", "tur": "il_mudurlugu", "il": "Adana", "adresler": ["https://adana.tarimorman.gov.tr/"],
         "kesif_adresleri": []}
    r = te.olc(k, fetch, lambda u: Kural(yasak=("/Link/",)), "a", "ua", {"pdf"}, SIMDI, None, pro)
    assert r["basarili"] and r["neden"] is None
    assert any(s.get("platform") == "sharepoint" for s in r["sayfalar"])
    # ikinci katman: yayın ve tarımsal veri sayfaları okunur; ihale ve misafirhane okunmaz
    assert "https://adana.tarimorman.gov.tr/Menu/117/Yayinlar" in istekler
    assert "https://adana.tarimorman.gov.tr/Menu/106/Koordinasyon-Ve-Tarimsal-Veriler" in istekler
    assert not any("ihale" in u.lower() or "Misafirhane" in u for u in istekler)
    # robots yasaklı derin sayfaya istek gitmez, tarayıcı listesine yazılır
    assert not any("/Link/" in u for u in istekler)
    assert [x["neden"] for x in r["tarayici"]] == ["robots_yasagi"]
    urls = {b["url"] for b in r["belgeler"]}
    assert "https://adana.tarimorman.gov.tr/BelgelerArsiv/Yayinlarimiz/nar.pdf" in urls
    assert "https://cdniys.tarimorman.gov.tr/api/File/GetFile/1/x.pdf" in urls
    assert r["derin_sayfa"] == 2 and len([u for u in istekler if not u.endswith("sitemap.xml")]) == 3


def test_bos_sharepoint_kabugu_basarisiz_ve_esik():
    assert te.icerik_sinifi('<link href="/_layouts/15/a.css">', 2) == "sharepoint"
    assert te.icerik_sinifi('<link href="/_layouts/15/a.css">', 50) is None
    assert te.icerik_sinifi('<link href="/_layouts/15/a.css">', 50, sp_esik=60) == "sharepoint"


def test_eski_tarim_alan_adi_yeni_adrese_cevrilir():
    assert te.adres_duzelt("http://mersin.tarim.gov.tr:80/sitemap0.xml", {}) == "https://mersin.tarimorman.gov.tr/sitemap0.xml"
    assert te.adres_duzelt("https://ornek.gov.tr/a", {}) == "https://ornek.gov.tr/a"


def test_nazik_aralik_alan_adi_basina():
    zaman, uykular = [0.0], []

    def uyku(s):
        uykular.append(round(s, 3))
        zaman[0] += s

    n = te.Nazik(1.0, saat=lambda: zaman[0], uyku=uyku)
    n.bekle("https://a.gov.tr/1")
    n.bekle("https://b.gov.tr/1")
    zaman[0] += 0.3
    n.bekle("https://a.gov.tr/2")
    assert uykular == [0.7]


def test_protokol_dogrudan_belgeler_ve_tarayici_listesi(tmp_path):
    c = te.yapilandirma()
    pro = te.protokol(c)
    assert pro["istek_araligi_sn"] >= 1.0
    assert all(urllib.parse.urlsplit(b["url"]).hostname == "cdniys.tarimorman.gov.tr" for b in pro["dogrudan_belgeler"])
    db = te.baglan(tmp_path / "d.sqlite3")
    assert te.dogrudan_belge_ekle(db, pro["dogrudan_belgeler"], SIMDI) == len(pro["dogrudan_belgeler"])
    assert te.dogrudan_belge_ekle(db, pro["dogrudan_belgeler"], SIMDI) == 0
    r = {"id": "dsi", "ad": "DSİ", "tarayici": [{"url": "https://www.dsi.gov.tr/", "neden": "robots_yasagi", "ayrinti": None}]}
    yol = tmp_path / "t.json"
    ozet = te.tarayici_listesi_yaz(db, [r], pro, yol, SIMDI)
    veri = json.loads(yol.read_text())
    assert veri["publish_enabled"] is False
    assert ozet["kayit"] == len(pro["tarayici_belgeleri"]) + 1
    assert {"url", "kurum", "ne", "neden_onemli", "engel"} <= set(veri["kayitlar"][0])
    # ikinci yazım öncekini korur, tekrar eklemez
    assert te.tarayici_listesi_yaz(db, [], pro, yol, SIMDI)["kayit"] == ozet["kayit"]
