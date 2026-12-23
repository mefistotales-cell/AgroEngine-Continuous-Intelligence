"""Motor bekçisi: her döngünün sonunda motorların kusurunu bulur, güvenli olanı onarır, kalanını raporlar."""
import importlib.util
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import duckdb
import pytest

from app import ai_kopru, dongu_hafizasi, hazine_temizligi, kusur_kaydi, knowledge, model_router, motor_bekcisi as mb, open_data
from app.analysis_queue import Queue
from app.motor_sayim import ADIM_ADI, ADIM_MOTOR

KOK = Path(__file__).resolve().parents[1]
DONGU = (KOK / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8")
T0 = datetime(2026, 12, 22, 10, 0)
ALTYAPI = {"archive_refresh", "baseline", "outbox_ack", "dongu_hafizasi"}  # motor değil, dosya taşıma


def _ts(t):
    return t.strftime("%Y%m%dT%H%M%SZ")


class Sunucu:
    """Sahte sunucu: geçmiş koşular `server_runs` tablosunda, bu koşu klasörde."""

    def __init__(self, kok, simdi=T0):
        self.simdi, self.kosu = simdi, kok / "runs" / _ts(simdi)
        self.out = self.kosu / "pilot-output"
        self.out.mkdir(parents=True)
        self.arsiv, self.onceki = self.out / "research.duckdb", kok / "onceki.duckdb"
        self.adimlar("ok motor_bekcisi")

    def adimlar(self, *satirlar):
        (self.kosu / "steps.txt").write_text("\n".join(satirlar) + "\n", encoding="utf-8")

    def yaz(self, *komutlar, yol=None):
        with duckdb.connect(str(yol or self.arsiv)) as db:
            for k in komutlar:
                db.execute(*k) if isinstance(k, tuple) else db.execute(k)

    def gecmis(self, saat_basi):
        """{kaç saat önce: [adım satırı]} → server_runs."""
        self.yaz("CREATE TABLE IF NOT EXISTS server_runs (ts VARCHAR PRIMARY KEY, status VARCHAR, steps JSON)",
                 *[("INSERT INTO server_runs VALUES (?, 'ok', ?)", [_ts(self.simdi - timedelta(hours=s)), json.dumps(a)])
                   for s, a in saat_basi.items()])

    def cikti(self, dosya, icerik):
        (self.out / dosya).write_text(json.dumps(icerik), encoding="utf-8")

    def calis(self, *kurallar):
        r = mb.calistir(self.out, self.arsiv, self.kosu, onceki=self.onceki, kurallar=kurallar or mb.KURALLAR)
        return {x["kimlik"]: x for x in r["bulgular"]}, r


@pytest.fixture
def s(tmp_path):
    return Sunucu(tmp_path)


# --- Aynı hatanın geri gelmemesi için kapılar --------------------------------------------------------------------------

def test_yeni_adim_adsiz_ve_motorsuz_eklenemez():
    adimlar = mb.dongu_adimlari(DONGU)
    assert len(adimlar) > 50 and adimlar["agtech"] == 24 and adimlar["science"] is None
    assert set(adimlar) == set(ADIM_ADI), "cycle.sh adımının okunur adı app/motor_sayim.ADIM_ADI içinde yazılmalı"
    assert set(adimlar) - ALTYAPI <= set(ADIM_MOTOR), "adımın motoru app/motor_sayim.ADIM_MOTOR içinde yazılmalı"


def test_yeni_veri_kaynagi_sessizlik_siniri_olmadan_eklenemez():
    assert set(open_data.HOSTS) == set(mb.SESSIZLIK_GUN) == set(mb.KAYNAK_ADI)


def test_bekci_son_adimdir_ve_sure_yazilir():
    cagrilar = re.findall(r"^\s*(?:step|periyot) (\w+) ", DONGU, re.M)
    assert cagrilar[-1] == "motor_bekcisi" and DONGU.index("step motor_bekcisi") < DONGU.index("# Arşiv yalnızca hafıza adımı başarılıysa")
    assert '>>"$RUN/sureler.txt"' in DONGU.split("step() {")[1].split("\n}")[0]
    assert dongu_hafizasi.SUNUCUNUN["motor_olcum"] is None and "bekci_raporu" in dongu_hafizasi.HESAPLANAN


# --- Kurallar ----------------------------------------------------------------------------------------------------------

def test_saglam_dongude_bulgu_yok(s):
    bulgular, r = s.calis()
    assert bulgular == {} and r["denetlenen_kural"] == len(mb.KURALLAR) and r["publish_enabled"] is False
    assert json.loads((s.out / "motor-bekcisi.json").read_text(encoding="utf-8"))["kosu"] == _ts(T0)


def test_kopan_hafiza_geri_tasinir_ve_raporlanir(s):
    q = Queue.load(s.onceki)
    q.done("yenilik", "doi:1", "g", {"yenilik": True})
    q.save()
    Queue.load(s.arsiv).save()
    (x,) = s.calis()[0].values()
    assert x["kimlik"] == "M-hafiza_kaybi" and x["onarildi"] and x["kusur"] == "K-021" and "Sistem onardı" in x["cumle"]
    assert Queue.load(s.arsiv).stored("yenilik", "doi:1", "g") == {"yenilik": True}
    assert s.calis()[0] == {}


def test_hazine_azalirsa_acil_uyari(tmp_path):
    for gun, n in ((0, 5), (1, 3)):
        s = Sunucu(tmp_path / str(gun), T0 + timedelta(days=gun))
        s.onceki = tmp_path / "ortak.duckdb"
        s.adimlar("ok archive_refresh")
        s.yaz("CREATE TABLE knowledge_entries AS SELECT range AS i, 'x' AS kind, 'k' AS key, CURRENT_DATE AS recorded FROM range(%d)" % n,
              yol=s.kosu / "baseline.duckdb")
        bulgular, _ = s.calis(mb.arsiv_azaldi, mb.hafiza_kaybi)
        s.onceki.write_bytes(s.arsiv.read_bytes())
    assert bulgular["M-arsiv_azaldi-knowledge_entries"]["oncelik"] == "P0"
    assert "5 satırdan 3 satıra" in bulgular["M-arsiv_azaldi-knowledge_entries"]["kanit"]


def _hazine(yol, satir, temizlenen=(), durum="tamam"):
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE knowledge_entries AS SELECT range AS i, 'x' AS kind, 'k' AS key, CURRENT_DATE AS recorded FROM range(%d)" % satir)
        for n in temizlenen:
            hazine_temizligi._yaz(db, T0.date().isoformat(), "knowledge_entries", "okuma_kaydi", n, durum)


@pytest.mark.parametrize("kalan, uyari", [(40, False), (35, True)])
def test_temizlenen_satir_kayip_sayilmaz(tmp_path, kalan, uyari):
    """100 satırın 60'ı temizlendi: 40 kaldıysa kayıp yok, 35 kaldıysa 5 satır açıklanamıyor."""
    for gun, (satir, temiz) in enumerate(((100, ()), (kalan, (50, 10)))):
        s = Sunucu(tmp_path / str(gun), T0 + timedelta(days=gun))
        s.onceki = tmp_path / "ortak.duckdb"
        s.adimlar("ok archive_refresh")
        _hazine(s.kosu / "baseline.duckdb", satir, temiz)
        bulgular, _ = s.calis(mb.arsiv_azaldi)
        s.onceki.write_bytes(s.arsiv.read_bytes())
    assert bool(bulgular) is uyari


@pytest.mark.parametrize("durum, uyari", [("tamam", False), ("durduruldu", True), ("hata", True)])
def test_durdurulan_temizlik_bildirilir(s, durum, uyari):
    _hazine(s.arsiv, 5, (3,), durum)
    x = s.calis(mb.temizlik_durdu)[0]
    assert set(x) == ({"M-temizlik_durdu-okuma_kaydi"} if uyari else set())


def test_hazine_tazelenemediyse_azaldi_denmez(s):
    s.adimlar("FAIL archive_refresh")
    s.yaz("CREATE TABLE knowledge_entries (i INTEGER)", yol=s.kosu / "baseline.duckdb")
    assert s.calis()[1]["olcum"]["arsiv"] == {}


def test_ayni_yenilik_ikinci_kez_uretilirse_gorulur(s):
    for gun in (T0.date() - timedelta(days=1), T0.date()):
        knowledge.store(s.arsiv, [knowledge.entry("technology", f"yenilik|{i}", {"name": f"Ad {i} {gun}", "description": "d", "countries": ["TR"], "stage": "s"}, ["https://doi.org/10.1/a"], "yenilik_takibi")
                                  for i in range(3)], gun.isoformat())
    x = s.calis(mb.tekrar_is)[0]["M-tekrar_is-technology"]
    assert x["oncelik"] == "P1" and "3 kaydın 3 tanesi" in x["kanit"]


def test_yeni_alan_ekleyen_surum_tekrar_sayilmaz(s):
    """23 Aralık 2026: künyeye sırayla yazar, tam metin ve bulgu eklenmesi 2.484 kayıtta 'boşa tekrar' diye bildirildi."""
    def yaz(ek):
        knowledge.store(s.arsiv, [knowledge.entry("research", f"doi:10.1/{i}", {"title": f"Başlık {i}", "finding": "f", "subjects": ["x"], "location": "TR", "design": "deneme", **ek}, [f"https://doi.org/10.1/{i}"], "test")
                                  for i in range(mb.TEKRAR_EN_AZ)], T0.date().isoformat())
    for ek in ({}, {"authors": ["A"]}, {"authors": ["A"], "fulltext": {"is_oa": True}}):
        yaz(ek)
    assert s.calis(mb.tekrar_is)[0] == {}
    for metin in ("g", "h"):
        yaz({"finding": metin})
    assert "M-tekrar_is-research" in s.calis(mb.tekrar_is)[0], "aynı alanları değiştirip duran motor yine görünür"


def test_gunluk_yapay_zeka_siniri_asilirsa_gorulur(s, monkeypatch):
    monkeypatch.setattr(model_router, "limits", lambda *a, **k: {"deepseek": 2})
    s.yaz("CREATE TABLE model_usage (ts TIMESTAMP, day DATE, provider VARCHAR, model VARCHAR, ok BOOLEAN, error VARCHAR)",
          *[("INSERT INTO model_usage VALUES (?, ?, 'deepseek', 'm', true, NULL)", [T0 - timedelta(minutes=i), T0.date()]) for i in range(3)])
    assert "3 çağrı, sınır 2" in s.calis(mb.gunluk_sinir)[0]["M-gunluk_sinir-deepseek"]["kanit"]


def _ai(motor, n, saat, durum="cevap", sonuc=None, neden=()):
    return [("INSERT INTO ai_cagri VALUES (?, ?, ?, 'deepseek', 'm', 1, ?, ?, 'süzgeç', ?)",
             [f"{motor}{saat}{sonuc}{durum}{i}", T0 - timedelta(hours=saat), motor, durum, sonuc, json.dumps(list(neden))]) for i in range(n)]


def test_yapay_zeka_verimi_ve_kesintisi(s, monkeypatch):
    from app import panel_backend
    s.yaz(ai_kopru.DDL, *_ai("yazi_masasi", 18, 30, sonuc="ret", neden=["Kaynaklarda geçmeyen sayı: 45"]), *_ai("yazi_masasi", 4, 30, sonuc="kabul"),
          *_ai("yenilik_takibi", 25, 30, sonuc="kabul"), *_ai("yenilik_takibi", 5, 2, durum="hata"))
    b, r = s.calis(mb.yapay_zeka)
    assert set(b) == {"M-yapay_zeka-kesinti", "M-yapay_zeka-yazi_masasi"} and b["M-yapay_zeka-kesinti"]["oncelik"] == "P1"
    kanit = b["M-yapay_zeka-yazi_masasi"]["kanit"]
    assert "22 cevabın 18 tanesi" in kanit and "Kaynaklarda geçmeyen sayı" in kanit
    assert r["yapay_zeka"]["motorlar"]["yenilik_takibi"]["kabul_yuzde"] == 100
    monkeypatch.setenv("AGROENGINE_RESEARCH_DB", str(s.arsiv))
    satir = {m["motor"]: m for m in panel_backend.get_system_health()["motor_bekcisi"]["yapay_zeka"]}
    assert satir["Yazı masası"]["ret"] == 18 and satir["Yenilik takibi"]["cevapsiz"] == 5
    s.yaz(*_ai("yazi_masasi", 1, 1, sonuc="kabul"))
    assert "M-yapay_zeka-kesinti" not in s.calis(mb.yapay_zeka)[0], "tek cevap bile gelse kesinti değildir"


def test_kirilgan_ve_surekli_dusen_adim(s):
    s.adimlar("ok agtech", "FAIL science")
    s.gecmis({24: ["FAIL agtech", "FAIL science"], 48: ["FAIL agtech", "FAIL science"], 60: ["skip agtech (yeni)", "ok science"]})
    b = s.calis(mb.adim_kirilgan)[0]
    assert b["M-adim_kirilgan-agtech"]["oncelik"] == "P2" and "3 denemenin 2 tanesi" in b["M-adim_kirilgan-agtech"]["kanit"]
    assert b["M-adim_kirilgan-science"]["oncelik"] == "P1" and "3 deneme" in b["M-adim_kirilgan-science"]["kanit"]
    assert b["M-adim_kirilgan-agtech"]["ne"].startswith("Tarım teknolojisi taraması")


def test_duzelen_adim_eski_hatasiyla_suclanmaz(s):
    """Tarım teknolojisi taraması 21 Aralık akşamı dört kez düştü, ertesi gün düzeldi; alarm sürüyordu."""
    s.adimlar("ok agtech", "FAIL science")
    s.gecmis({24: ["ok agtech", "ok science"], 40: ["ok agtech", "ok science"], **{h: ["FAIL agtech", "FAIL science"] for h in (52, 53, 54, 55)}})
    assert set(s.calis(mb.adim_kirilgan)[0]) == {"M-adim_kirilgan-science"}


def test_uyuyan_adim_yeni_adimi_suclamaz(s):
    s.gecmis({100: ["ok agtech", "ok science"], 90: ["skip agtech (yeni)", "ok science"], 2: ["skip agtech (devre)", "ok science", "ok kesif_motoru"]})
    b = s.calis(mb.adim_uykuda)[0]
    assert set(b) == {"M-adim_uykuda-agtech"} and "18.12.2026 06:00" in b["M-adim_uykuda-agtech"]["kanit"]


def test_girdi_alip_cikti_vermeyen_motor(tmp_path):
    onceki = tmp_path / "ortak.duckdb"
    for i in range(9):
        s = Sunucu(tmp_path / str(i), T0 + timedelta(hours=5 * i))
        s.onceki = onceki
        s.adimlar("ok cozum_uretici", "ok yazi_masasi")
        s.cikti("cozum-uretici.json", {"aday": 3, "cozum": 0})
        s.cikti("yazi-masasi.json", {"aday": 2, "yazi": 1 if i == 4 else 0})
        b, r = s.calis(mb.sifir_uretim)
        onceki.write_bytes(s.arsiv.read_bytes())
        assert bool(b) == (i >= 7)
    assert set(b) == {"M-sifir_uretim-cozum_uretici"} and r["olcum"]["uretim"]["cozum_uretici"] == [3, 0]


def test_susan_bilgi_turu(s):
    knowledge.store(s.arsiv, [knowledge.entry("research", "r1", {"title": "t", "subjects": ["x"], "finding": "f", "location": "-", "design": "d"},
                                              ["https://doi.org/10.1/a"], "science")], (T0.date() - timedelta(days=6)).isoformat())
    assert "6 gündür yeni kayıt yok" in s.calis(mb.uretim_durdu)[0]["M-uretim_durdu-research"]["kanit"]


def test_degismeyen_olcum_durmus_uretim_degildir(s):
    kayit = lambda no: knowledge.entry("institutional_gap", f"g{no}", {"title": "Bitkisel verim", "type": "indicator_behind", "subjects": ["wheat"]}, ["https://ornek.org/a"])
    for i in range(6):
        knowledge.store(s.arsiv, [kayit(i)], (T0.date() - timedelta(days=16 - i)).isoformat())
    s.adimlar("ok gaps")
    s.cikti("gaps-report.json", {"gaps": [{"id": "g1"}]})
    assert "M-uretim_durdu-institutional_gap" not in s.calis(mb.uretim_durdu)[0]
    s.cikti("gaps-report.json", {"gaps": []})  # ölçüm boş dönüyorsa arızadır
    assert "M-uretim_durdu-institutional_gap" in s.calis(mb.uretim_durdu)[0]


def test_sessiz_kaynak(s):
    s.yaz(open_data.YIELD_DDL, *[("INSERT INTO source_yield VALUES (?, ?, ?, '', 1, 0, '')", [k, _ts(T0 - timedelta(days=g)), d]) for k, g, d in
                                 (("psd", 9, "ok"), ("psd", 1, "hata"), ("fao", 9, "ok"), ("eskikaynak", 30, "ok"))])
    b = s.calis(mb.sessiz_kaynak)[0]
    assert set(b) == {"M-sessiz_kaynak-psd"} and "13.12.2026" in b["M-sessiz_kaynak-psd"]["kanit"]


def test_kuyrukta_biriken_is(s):
    s.cikti("analysis-queue.json", {"stale_pending": 4, "oldest_pending_hours": 60, "needs_editor": 1, "waiting": []})
    assert set(s.calis(mb.kuyruk)[0]) == {"M-kuyruk-bekleyen", "M-kuyruk-editor"}


def test_yavaslayan_adim_ve_uzun_dongu(s):
    s.yaz(mb.OLCUM_DDL, *[("INSERT INTO motor_olcum VALUES (?, ?)", [_ts(T0 - timedelta(hours=i)), json.dumps({"uretim": {}, "arsiv": {}, "sure": {"science": 100}})])
                          for i in range(1, 7)])
    (s.kosu / "sureler.txt").write_text("science 400\nkisa 3\nagtech 11000\n", encoding="utf-8")
    b, r = s.calis(mb.yavas_adim)
    assert set(b) == {"M-yavas_adim-science", "M-yavas_adim-dongu"} and "kisa" not in r["olcum"]["sure"]


# --- Raporlama ---------------------------------------------------------------------------------------------------------

def test_kural_hatasi_oteki_kurallari_susturmaz(s):
    def bozuk(b):
        raise KeyError("alan")
    s.cikti("dongu-hafizasi.json", {"tanimsiz": ["yeni_tablo"]})
    b = s.calis(bozuk, mb.tanimsiz_tablo)[0]
    assert set(b) == {"M-bekci_hatasi-bozuk", "M-tanimsiz_tablo-yeni_tablo"} and b["M-bekci_hatasi-bozuk"]["oncelik"] == "P1"


def test_duzelen_kusur_unutulmaz_yeniden_olusursa_isaretlenir(tmp_path):
    onceki = tmp_path / "ortak.duckdb"
    raporlar = []
    for i, tablolar in enumerate((["t"], ["t"], [], ["t"])):
        s = Sunucu(tmp_path / str(i), T0 + timedelta(hours=i))
        s.onceki = onceki
        s.cikti("dongu-hafizasi.json", {"tanimsiz": tablolar})
        raporlar.append(s.calis(mb.tanimsiz_tablo))
        onceki.write_bytes(s.arsiv.read_bytes())
    (b0, _), (b1, _), (b2, r2), (b3, _) = raporlar
    k = "M-tanimsiz_tablo-t"
    assert b0[k]["ilk"] == b1[k]["ilk"] == "2026-12-22T10:00" and not b1[k]["tekrar"] and b1[k]["oncelik"] == "P3"
    assert b2 == {} and r2["duzelen"] == [k]
    assert b3[k]["tekrar"] and b3[k]["oncelik"] == "P2" and b3[k]["ilk"] == "2026-12-22T13:00" and "yeniden oluştu" in b3[k]["cumle"]
    with duckdb.connect(str(onceki)) as db:
        assert [d for _, d in kusur_kaydi.gecmis(db, mb.KAYNAK)[k]] == ["gözleniyor", "artık gözlenmiyor", "gözleniyor"]
        kusur_kaydi.esitle(db, {}, kusurlar=[], simdi=T0)  # çalışma defterinin denetçisi bekçinin kaydını kapatmaz
        assert kusur_kaydi.gecmis(db, mb.KAYNAK)[k][-1][1] == "gözleniyor"


def _saglik():
    spec = importlib.util.spec_from_file_location("health_check", KOK / "scripts" / "health_check.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_github_uyarisi_bekciyi_okur_ve_ayni_sorunu_tekrar_yazmaz(s):
    h, simdi = _saglik(), T0.replace(tzinfo=timezone.utc)
    s.cikti("dongu-hafizasi.json", {"tanimsiz": ["t"], "anahtarsiz": ["k"]})
    _, rapor = s.calis(mb.tanimsiz_tablo)
    sorun = h.server_problems({"motor_bekcisi": rapor}, simdi)
    assert len(sorun) == 1 and "'k' tablosu" in sorun[0]  # P3 yalnız panelde
    assert "rapor vermedi" in h.server_problems({"motor_bekcisi": rapor}, simdi + timedelta(hours=13))[0]
    assert h.server_problems({}, simdi) == []

    class Api:
        def __init__(self):
            self.issue, self.yorum = None, 0

        def open_issue(self):
            return self.issue

        def ensure_label(self):
            pass

        def request(self, method, path, payload=None):
            self.yorum += path.endswith("/comments")
            if method == "POST" and path == "/issues":
                self.issue = {"number": 1, **payload}
            elif method == "PATCH":
                self.issue |= payload
    api = Api()
    assert [h.report(api, p, simdi, "u") for p in (["13 saattir sessiz"], ["14 saattir sessiz"], ["14 saattir sessiz", "yeni"])] == ["opened", "updated", "commented"]
    assert api.yorum == 1 and "yeni" in api.issue["body"]


def test_panel_bekcinin_bulgusunu_gosterir(s, monkeypatch):
    from app import panel_backend
    s.cikti("dongu-hafizasi.json", {"tanimsiz": ["yeni_tablo"]})
    s.calis(mb.tanimsiz_tablo)
    monkeypatch.setenv("AGROENGINE_RESEARCH_DB", str(s.arsiv))
    r = panel_backend.get_system_health()
    assert r["motor_bekcisi"]["bulgu"] == 1 and any("yeni_tablo" in w for w in r["warnings"])
    s.yaz("DROP TABLE bekci_raporu")
    assert panel_backend.get_system_health()["motor_bekcisi"] is None


def test_toplanan_yayin_okuyucuya_ulasmazsa_bildirilir(s):
    s.cikti("arastirma-havuzu.json", {"eksik_hazine": [{"konu": "Sağım robotu", "kayitli": 40, "ulasan": 0}]})
    b = s.calis(mb.eksik_hazine)[0]["M-eksik_hazine-arastirma_havuzu"]
    assert b["oncelik"] == "P1" and "Sağım robotu: 40 kayıtlı, 0 ulaştı" in json.dumps(b, ensure_ascii=False)


def test_ust_uste_kismi_hata_bildirilir(s):
    """Teknoloji taraması kısmi hatada 'ok' biter; üst üste gelirse bekçi söyler."""
    (s.out / "agtech").mkdir()
    s.adimlar("ok agtech", "ok motor_bekcisi")
    s.cikti("agtech/discovery.json", {"queries": 20, "errors": [[3, "HTTP 503"]], "records": [{}]})
    onceki = lambda saat, hata: (("INSERT INTO motor_olcum VALUES (?, ?)", [_ts(s.simdi - timedelta(hours=saat)), json.dumps({"kismi": {"agtech": [hata, 20]}})]))
    s.yaz(mb.OLCUM_DDL, onceki(24, 1))
    assert not s.calis(mb.kismi_hata)[0]
    s.yaz(onceki(48, 2))
    b, _ = s.calis(mb.kismi_hata)
    assert [x["konu"] for x in b.values()] == ["agtech"]
    assert "üst üste 3 çalışmada" in next(iter(b.values()))["kanit"]
    # Son çalışma hatasızsa kapanır
    s.cikti("agtech/discovery.json", {"queries": 20, "errors": [], "records": [{}]})
    assert not s.calis(mb.kismi_hata)[0]


def test_dusen_adim_hatasiyla_raporlanir_ikinci_denemede_gecen_ayri_yazilir(s):
    """Hata nedeni sunucuya bağlanmadan görülür; gizli bilgi rapora girmez."""
    s.adimlar("FAIL yazi_masasi", "ok sorun_avcisi", "FAIL agtech", "ok motor_bekcisi")
    anahtar = "sk-" + "a1B2" * 10
    (s.kosu / "hatalar.txt").write_text(
        f"yazi_masasi\t1\t1\tValueError: ilk\nyazi_masasi\t2\t1\tduckdb.ConnectionException: https://ornek.org/v1?key={anahtar} kisi@ornek.org 10.1.2.3 {anahtar}\n"
        "sorun_avcisi\t1\t1\tTimeoutError: yanıt yok\nsorun_avcisi\t2\t0\t\nagtech\t1\t124\t\nbozuk satır\n", encoding="utf-8")
    b, r = s.calis(mb.adim_dustu)
    assert set(b) == {"M-adim_dustu-yazi_masasi", "M-adim_dustu-agtech"}
    kanit = b["M-adim_dustu-yazi_masasi"]["kanit"]
    assert kanit.startswith("2 deneme, son hata: duckdb.ConnectionException: https://ornek.org") and "süre sınırı" in b["M-adim_dustu-agtech"]["kanit"]
    metin = json.dumps(r, ensure_ascii=False)
    assert not any(x in metin for x in (anahtar, "kisi@", "10.1.2.3", "?key")), metin
    assert r["ikinci_denemede_duzelen"] == {"sorun_avcisi": "TimeoutError: yanıt yok"}


@pytest.mark.parametrize("komut, durum, deneme", [
    ("exit 1", "FAIL", [("1", "1"), ("2", "1")]),
    ('[ -f "$RUN/gecti" ] || { touch "$RUN/gecti"; echo "ValueError: geçici"; exit 3; }', "ok", [("1", "3"), ("2", "0")]),
    ("exit 124", "FAIL", [("1", "124")]),
    ("exit 0", "ok", []),
])
def test_dongu_dusen_adimi_bir_kez_daha_dener(tmp_path, komut, durum, deneme):
    import subprocess
    govde = DONGU[DONGU.index("hata_yaz() {"):DONGU.index("\n# periyot ")]
    betik = f"""set -uo pipefail
export RUN={str(tmp_path)!r}; OZ_DURUM=/yok; ADIM_BEKLE=0; failed=()
echo "KeyError: önceki adımın hatası" >"$RUN/log.txt"
{govde}
step deneme bash -c '{komut}'
echo "${{#failed[@]}}"
"""
    p = subprocess.run(["bash", "-c", betik], capture_output=True, text=True, check=True)
    assert (tmp_path / "steps.txt").read_text(encoding="utf-8") == f"{durum} deneme\n" and p.stdout.strip() == str(int(durum == "FAIL")), p.stderr
    yol = tmp_path / "hatalar.txt"
    satirlar = [x.split("\t") for x in yol.read_text(encoding="utf-8").splitlines()] if yol.exists() else []
    assert [(x[1], x[2]) for x in satirlar] == deneme
    assert not any("KeyError" in x[3] for x in satirlar), "başka adımın hatası bu adıma yazılmaz"
