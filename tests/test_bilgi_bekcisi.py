"""Bilgi bekçisi: sekiz işin her biri, ikinci koşu ve bağlantıları (ağ yok, yapay zekâ yok)."""
from datetime import date, datetime, timedelta, timezone
import json

import pytest

from app import bilgi_bekcisi as bb, bulgu_kapisi, konu_kapisi, knowledge, model_router, panel_backend, soru_talimati as st
from app.consistency import open_archive_db
from scripts import health_check

T0 = datetime(2026, 12, 22, 9, 0)
IYI = "Drip irrigation increased tomato yield by 20% compared with furrow irrigation."
KOTU = "The aim of this study was to evaluate three irrigation levels."
KUNYE = "künye: bulgu metni okunmadı; editör ya da tam metin incelemesi gerekir"


def _e(no, bulgu=IYI, origin="science", baslik="Drip irrigation of tomato", **alan):
    return knowledge.entry("research", f"talimat:10.1000/{no}|genel", {
        "title": baslik, "subjects": ["tomato"], "finding": bulgu, "location": "-", "design": "yayın özeti", "doi": f"10.1000/{no}",
        "verification": "künye", **alan}, [f"https://doi.org/10.1000/{no}"], origin=origin)


@pytest.fixture
def h(tmp_path, monkeypatch):
    class H:
        db = tmp_path / "h.duckdb"
        kota_yolu = tmp_path / "soru-kotasi.json"

        def yaz(self, *kayitlar, gun="2026-12-10"):
            knowledge.store(self.db, kayitlar, gun)

        def calis(self, simdi=T0, rota=lambda *a, **k: (_ for _ in ()).throw(RuntimeError("sağlayıcı yok")), kota=True):
            return bb.calistir(tmp_path / "out", self.db, self.kota_yolu if kota else None, simdi, rota)

        def canli(self):
            return {e["key"].split("/")[-1].split("|")[0]: e["payload"] for e in knowledge.latest(self.db, ["research"])}

        def sor(self, sorgu):
            with open_archive_db(str(self.db)) as db:
                return db.execute(sorgu).fetchall()
    return H()


class Yargic:
    """Sahte iki sağlayıcı: ilk çağrıya "bir", exclude verilene "iki" cevap verir. hayir: {sağlayıcı: {cümle parçası: soru}}"""

    def __init__(self, monkeypatch, **hayir):
        self.hayir, self.cagri = hayir, []
        monkeypatch.setattr(model_router, "last_provider", lambda: self.cagri[-1][0])

    def __call__(self, yuk, system=None, validate=None, exclude=()):
        ad = "iki" if exclude else "bir"
        assert not exclude or exclude == ("bir",)
        self.cagri.append((ad, len(yuk["yayinlar"])))
        ret = self.hayir.get(ad, {})
        metin = json.dumps({"cevaplar": [{"no": y["no"], **{s: not any(p in y["cumle"] and s == soru for p, soru in ret.items())
                                                           for s in ("bulgu", "tarim")}} for y in yuk["yayinlar"]]})
        assert validate(metin) and not validate('{"cevaplar": []}') and not validate("metin")
        return metin


@pytest.mark.parametrize("bozulan, ad", [("bulgu", "bulgu kapısı"), ("konu", "konu kapısı")])
def test_1_kapi_sinavdan_kalirsa_hicbir_kayit_degismez(h, monkeypatch, bozulan, ad):
    h.yaz(_e(1), _e(2, KOTU))
    if bozulan == "bulgu":
        monkeypatch.setattr(bulgu_kapisi, "sinav", lambda: {"gecti": False})
    else:
        monkeypatch.setattr(konu_kapisi, "sinav", lambda: {"yayinlar": {"yakalama": 0.5, "koruma": 1.0}})
    y = Yargic(monkeypatch)
    r = h.calis(rota=y)
    assert r["bulgular"][0]["oncelik"] == "P0" and ad in r["bulgular"][0]["cumle"] and r["onarim"] == 0
    assert set(h.canli()) == {"1", "2"} and y.cagri == []


def test_2_yeniden_suzme_surum_basina_bir_kez_gecmeyeni_ceker(h, monkeypatch):
    h.yaz(_e(1), _e(2, KOTU), _e(3, KOTU, origin="curated"), _e(4, KUNYE))
    r = h.calis()
    assert r["yeniden_suzme"]["geri_cekilen"] == 1 and set(h.canli()) == {"1", "3", "4"}  # editörün kaydına ve künyeye dokunulmaz
    (e,) = [x for x in knowledge.latest(h.db, include_withdrawn=True) if x["payload"].get("geri_cekildi")]
    assert e["payload"]["finding"] == KOTU and "amaç" in e["payload"]["geri_cekme"]["kanit"]
    r = h.calis(T0 + timedelta(hours=4))
    assert r["yeniden_suzme"]["durum"] == "gerek yok" and r["onarim"] == 0
    monkeypatch.setattr(bulgu_kapisi, "SURUM", "99")
    assert h.calis(T0 + timedelta(hours=8))["yeniden_suzme"]["durum"] == "tamam"


def test_2_beklenenden_cok_eleniyorsa_durur_ve_bildirir(h):
    h.yaz(*(_e(i, KOTU) for i in range(31)), *(_e(100 + i) for i in range(69)))
    r = h.calis()
    assert r["yeniden_suzme"]["durum"] == "durduruldu" and len(h.canli()) == 100
    assert r["bulgular"][0]["kural"] == "yeniden_suzme" and "31" in r["bulgular"][0]["cumle"]


def test_3_okunmamis_uc_gun_artarsa_bildirilir(h):
    for i in range(4):
        h.yaz(*(_e(f"{i}-{j}", KUNYE) for j in range(2)))
        r = h.calis(T0 + timedelta(days=i))
        assert [b["kural"] for b in r["bulgular"]] == (["okunmamis_yigini"] if i == 3 else [])
    assert "2 → 4 → 6 → 8" in r["bulgular"][0]["cumle"]
    assert h.calis(T0 + timedelta(days=4))["bulgular"] == []


def test_4_ikinci_sayim_hafiza_raporuyla_ayni_fark_bildirilir(h, monkeypatch):
    h.yaz(_e(1), _e(2, KUNYE), _e(3, finding_type="oneri"), _e(1, ek=1), _e(4))
    h.yaz(_e(4, KUNYE, revision=5), _e(9), gun="2026-12-22")  # bugünün kaydı henüz sayılmaz
    r = h.calis()
    assert r["olcum"]["bilgi"] == r["olcum"]["ikinci_sayim"] and r["bulgular"] == []
    monkeypatch.setattr(bb, "SAYIM", "SELECT 7 + 0 * count(*) FROM knowledge_entries WHERE recorded <= ?")
    b = h.calis(T0 + timedelta(hours=4))["bulgular"]
    assert b[0]["kural"] == "ikinci_sayim" and "7" in b[0]["cumle"]


def test_5_kaybolan_bulgu_geri_yazilir_ikinci_kosu_yinelemez(h):
    h.yaz(_e(1, finding_type="olculmus_etki", measured_effects=2, revision=1), gun="2026-12-10")
    h.yaz(_e(1, KUNYE, fulltext={"is_oa": True}), gun="2026-12-21")
    assert h.calis()["geri_donen"] == 1
    p = h.canli()["1"]
    assert (p["finding"], p["finding_type"], p["measured_effects"], p["fulltext"]) == (IYI, "olculmus_etki", 2, {"is_oa": True})
    r = h.calis(T0 + timedelta(hours=4))
    assert r["geri_donen"] == r["onarim"] == 0


def test_6_iki_yargic_da_hayir_derse_cekilir_ayrisirsa_insana_kalir(h, monkeypatch):
    c = {n: f"Mulching raised {n} yield by 1{i}% over bare soil in both seasons." for i, n in enumerate(("maize", "wheat", "barley", "cotton"))}
    h.yaz(*(_e(n, x) for n, x in c.items()), gun="2026-12-21")
    y = Yargic(monkeypatch, bir={"maize": "bulgu", "wheat": "bulgu", "barley": "tarim"}, iki={"maize": "bulgu", "barley": "bulgu"})
    r = h.calis(rota=y)
    assert set(h.canli()) == {"wheat", "barley", "cotton"}  # farklı sorulara verilen iki "hayır" uzlaşma değildir
    assert (r["yargic"]["sorulan"], r["yargic"]["geri_cekilen"], r["yargic"]["ayrisan"], r["insan_gerekli"]) == (4, 1, 2, 2)
    assert y.cagri == [("bir", 4), ("iki", 4)]
    r = h.calis(T0 + timedelta(hours=4), rota=y)
    assert r["yargic"]["sorulan"] == 0 and r["insan_gerekli"] == 2 and len(y.cagri) == 2


def test_6_ayni_cumlenin_kopyasi_da_cekilir(h, monkeypatch):
    cumle = "Mulching raised maize yield by 12% over bare soil."
    kopya = _e(1, cumle)
    kopya = knowledge.entry("research", "talimat:10.1000/1|misir", kopya["payload"], kopya["sources"], origin="science")
    h.yaz(_e(1, cumle), kopya, gun="2026-12-21")
    y = Yargic(monkeypatch, bir={"maize": "bulgu"}, iki={"maize": "bulgu"})
    r = h.calis(rota=y)["yargic"]
    assert (r["sorulan"], r["geri_cekilen"]) == (1, 2) and h.canli() == {}


def test_6_gunde_en_cok_20_bulgu_once_yeniler_ve_kararsizlar(h, monkeypatch):
    h.yaz(*(_e(f"y{i}", f"Mulching raised maize yield by {i + 10}% over bare soil.") for i in range(30)), gun="2026-12-21")
    sinirda = [f"Rows spaced at {i + 20} cm gave a dense canopy in the second season." for i in range(30)]
    assert all(bulgu_kapisi.kararsiz(x) for x in sinirda) and not bulgu_kapisi.kararsiz(IYI)
    h.yaz(*(_e(f"k{i}", x) for i, x in enumerate(sinirda)), _e("eski"), gun="2026-11-01")
    y = Yargic(monkeypatch)
    assert h.calis(rota=y)["yargic"]["sorulan"] == 20 and y.cagri == [("bir", 10), ("iki", 10)] * 2
    sorulan = [a.split("/")[1][0] for (a,) in h.sor("SELECT anahtar FROM bilgi_yargi")]
    assert sorulan.count("y") == sorulan.count("k") == 10
    assert h.calis(T0 + timedelta(hours=4), rota=y)["yargic"] == {"bugun": 20, "sorulan": 0, "geri_cekilen": 0, "ayrisan": 0}
    assert h.calis(T0 + timedelta(days=1), rota=y)["yargic"]["sorulan"] == 20


def test_6_saglayici_yoksa_karar_verilmez_ve_cagri_yapilmaz(h, monkeypatch):
    h.yaz(_e(1), gun="2026-12-21")
    assert "sağlayıcı yok" in h.calis()["yargic"]["hata"]
    cagri = []
    monkeypatch.setattr(model_router, "route", lambda *a, **k: cagri.append(a))
    monkeypatch.setattr(model_router, "order", lambda: ["deepseek"])
    monkeypatch.setattr(model_router, "cooling", lambda ad: (T0, "HTTP 402 ödeme"))
    assert "çağrı yapılmadı" in h.calis(T0 + timedelta(hours=1), rota=None)["yargic"]["hata"] and cagri == []
    assert h.sor("SELECT count(*) FROM bilgi_yargi") == [(0,)] and "1" in h.canli()


@pytest.mark.parametrize("sira", [["deepseek"], ["deepseek", "groq"]])
def test_6_tek_saglayici_varsa_ikinci_bakis_yapar_ve_gizlemez(h, monkeypatch, sira):
    """23 Aralık 2026: ikinci sağlayıcı yok ya da ödeme beklemesindeyken DeepSeek'in cevabı alınıp atılıyordu; artık ikinci kez kendisi bakar."""
    c = {n: f"Mulching raised {n} yield by 1{i}% over bare soil in both seasons." for i, n in enumerate(("maize", "wheat", "barley"))}
    h.yaz(*(_e(n, x) for n, x in c.items()), gun="2026-12-21")
    cagri = []

    def route(yuk, system=None, validate=None, _names=None, exclude=()):
        ikinci = system.endswith(model_router.IKINCI_BAKIS)
        cagri.append((ikinci, _names, exclude))
        ret = ("maize", "wheat") if ikinci else ("maize",)
        metin = json.dumps({"cevaplar": [{"no": y["no"], "bulgu": not any(k in y["cumle"] for k in ret), "tarim": True} for y in yuk["yayinlar"]]})
        assert validate(metin)
        return metin
    monkeypatch.setattr(model_router, "route", route)
    monkeypatch.setattr(model_router, "order", lambda: sira)
    monkeypatch.setattr(model_router, "cooling", lambda ad: (T0, "HTTP 402 ödeme") if ad == "groq" else None)
    monkeypatch.setattr(model_router, "last_provider", lambda: "deepseek")
    r = h.calis(rota=None)["yargic"]
    assert (r["sorulan"], r["geri_cekilen"], r["ayrisan"]) == (3, 1, 1) and "hata" not in r
    assert cagri == [(False, None, ()), (True, ["deepseek"], ())]  # cevap boşa gitmez, beklemedeki sağlayıcı denenmez
    assert set(h.canli()) == {"wheat", "barley"}
    assert {k for (x,) in h.sor("SELECT cevaplar FROM bilgi_yargi") for k in json.loads(x)} == {"deepseek", "deepseek (ikinci bakış)"}
    (neden,), = h.sor("SELECT neden FROM bilgi_onarim WHERE kural = 'yargic'")
    assert "iki bakışta da" in neden and "bağımsız" not in neden


def test_7_uretim_dusunce_soru_sayisi_artar_duzelince_iner(h):
    for g in range(14, 21):
        h.yaz(*(_e(f"{g}-{i}", IYI.replace("20", str(i + 11))) for i in range(4)), gun=f"2026-12-{g}")
    r = h.calis()  # dün (21 Aralık) hiç yeni bilgi yok, ortalama 4
    assert r["kota"]["adet"] == 560 and st.kota(h.kota_yolu, T0.date()) == 560
    assert h.calis(T0 + timedelta(hours=4))["onarim"] == 0  # günde bir kez kaydedilir
    h.yaz(*(_e(f"22-{i}") for i in range(3)), gun="2026-12-22")
    r = h.calis(T0 + timedelta(days=1))
    assert r["kota"]["adet"] == 280 and r["onarimlar"][0]["sonuc"] == "düzeldi"
    assert h.calis(T0 + timedelta(days=1, hours=4))["onarim"] == 0


def test_7_kota_dosyasi_sinirli_ve_eskiyince_gecersiz(tmp_path):
    yol, gun = tmp_path / "k.json", date(2026, 12, 23)
    assert st.kota(yol, gun) == 280
    for icerik, beklenen in (({"gun": "2026-12-22", "adet": 9000}, 560), ({"gun": "2026-12-20", "adet": 560}, 280), ({"gun": "2026-12-23", "adet": 5}, 280)):
        yol.write_text(json.dumps(icerik), encoding="utf-8")
        assert st.kota(yol, gun) == beklenen
    liste = list(range(7000))
    olagan, artan = st.gunun_sorulari(liste, gun)[1], st.gunun_sorulari(liste, gun, 560)[1]
    yarin = st.gunun_sorulari(liste, gun + timedelta(days=1))[1]
    assert olagan == artan[:280] == liste[:280] and len(set(artan)) == 560 and not set(artan) & set(yarin)


def test_8_uc_kez_tutmayan_onarim_yinelenmez_insana_kalir(h):
    h.yaz(_e(1, revision=1), gun="2026-12-10")
    for i in range(4):
        h.yaz(_e(1, KUNYE, revision=50 + 10 * i), gun=(T0 + timedelta(days=i)).date().isoformat())
        r = h.calis(T0 + timedelta(days=i))
        assert r["geri_donen"] == (1 if i < 3 else 0)
    assert r["insan_gerekli"] == 1 and "3 kez" in r["insan_listesi"][0]["neden"] and r["bulgular"][0]["kural"] == "insan_gerekli"
    satir = h.sor("SELECT kural, ne, neden, sonuc FROM bilgi_onarim WHERE kural = 'geri_donus'")
    assert len(satir) == 3 and all(all(s) for s in satir) and {s[3] for s in satir} == {"tuttu"}


def test_uc_gun_duzelmeyen_uretim_insana_kalir(h):
    for g in range(14, 21):
        h.yaz(*(_e(f"{g}-{i}") for i in range(4)), gun=f"2026-12-{g}")
    assert [h.calis(T0 + timedelta(days=i))["insan_gerekli"] for i in range(3)] == [0, 0, 1]


def test_geri_cekilen_kayit_motoru_yeniden_uretince_canlanmaz(h, tmp_path, monkeypatch):
    h.yaz(_e(1), _e(2, KOTU))
    h.calis()
    monkeypatch.setattr(st, "kayitlar", lambda: [_e(1, revision=9), _e(2, KOTU, revision=9)])
    knowledge.run(tmp_path, h.db, day="2026-12-25")
    assert "2" not in h.canli() and h.canli()["1"]["revision"] == 9


def test_panel_ve_saglik_kontrolu_raporu_gosterir(h, monkeypatch, tmp_path):
    h.yaz(_e(1))
    monkeypatch.setattr(bulgu_kapisi, "sinav", lambda: {"gecti": False})
    r = h.calis()
    monkeypatch.setattr(panel_backend, "_archive_dir", lambda: tmp_path)
    monkeypatch.setattr(panel_backend, "_research_db_path", lambda: h.db)
    s = panel_backend.get_system_health()
    assert s["bilgi_bekcisi"]["sinav"].startswith("kaldı") and r["bulgular"][0]["cumle"] in s["warnings"]
    assert "Bilgi Bekçisi" in (panel_backend.Path(panel_backend.__file__).parent / "dashboard.html").read_text(encoding="utf-8")
    simdi = T0.replace(tzinfo=timezone.utc)
    assert health_check.server_problems({"bilgi_bekcisi": r}, simdi) == [r["bulgular"][0]["cumle"]]
    assert health_check.server_problems({"bilgi_bekcisi": r}, simdi + timedelta(hours=20)) == []


def test_kota_dosyasini_bekci_yazar_soru_taramasi_ortamdan_okur(monkeypatch, tmp_path):
    dongu = (bb.Path(bb.__file__).parents[1] / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
    assert dongu.index('export SORU_KOTASI="$STATE/') < dongu.index("app.soru_talimati gunluk") < dongu.index('--kota "$SORU_KOTASI"')
    yol, istenen = tmp_path / "k.json", []
    yol.write_text(json.dumps({"gun": datetime.now(timezone.utc).date().isoformat(), "adet": 560}), encoding="utf-8")
    monkeypatch.setattr(st, "gunluk", lambda out, hazine, adet: istenen.append(adet) or {})
    for ortam in (str(yol), ""):
        monkeypatch.setenv("SORU_KOTASI", ortam)
        st.main(["gunluk", "--hazine", "h.duckdb"])
    assert istenen == [560, 280]
