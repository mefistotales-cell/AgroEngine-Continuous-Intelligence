"""DSİ, TÜİK ve TİGEM sürekli veri çekimi için sözleşme ve regresyon koruma testleri.

Amaç ("düzelt ve bozulmasını engelle"):
- TÜİK SDMX: yapılandırmadaki küratörlü tarım/hayvancılık/fiyat/makine akışları, sözcük sınırı ve dışlama
  listesiyle sahte eşleşmelerin (ET_ → FAALIYET_/IKAMET_/HIZMET_/INTERNET_) engellenmesi, geçici ağ/5xx
  yeniden denemesi, 0-satır / hata görünürlüğü (sessiz ok yok) ve server_sync durum raporlaması.
- DSİ: cdniys.tarimorman.gov.tr doğrudan belgelerinin yapılandırma sözleşmesi, robots_yasagi dürüstlüğü,
  tob_belge.bekleyenler() kuyruğunda binlerce OpenAlex CC yayınının arkasında açlık çekmemesi, source_files.fetch
  geçici hata yeniden denemesi ve kurum_ozeti sağlık görünürlüğü.
- TİGEM: 6 /Bilgi/* belge kökünün ve doğrulanmış doğrudan belgelerin yapılandırma sözleşmesi, global_sources.json
  /Haber liste kaynağı, source_intake.fetch_robots geçici zaman aşımı yeniden denemesi ve tob_envanter PDF keşfi.
- Döngü ve güvenlik: cycle.sh bağlaması ve TLS doğrulamasının asla kapatılmaması.
"""
import io
import json
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import pytest

from app import robots_gate, server_sync, source_files, source_intake as si, tob_belge as tb, tob_envanter as te
from app import tuik_sdmx as ts

ROOT = Path(__file__).resolve().parents[1]
SIMDI = datetime(2026, 12, 21, 15, 0, tzinfo=timezone.utc)
CSV_OK = (
    b"STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,TIME_PERIOD,OBS_VALUE,UNIT_MEAS\n"
    b"DATAFLOW,TR:DF_X(1.0),I,TR,A,2025,123.4,TRY\n"
)
CSV_EMPTY = b"STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,TIME_PERIOD,OBS_VALUE,UNIT_MEAS\n"


# ---------- 1. TÜİK SDMX sözleşme ve regresyon testleri ----------


def test_tuik_config_has_curated_agri_flows_and_no_bare_et_bug():
    cfg = ts.config()
    flow_ids = {f["id"] for f in cfg["flows"]}
    required = {
        "DF_TARIMSAL_GIRDI_FIYAT_ENDEKSI_DEGISIM_V2",
        "DF_TARIMSAL_ISLETME_ISGUCU_ORTALAMA_UCRET_V2",
        "DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2",
        "DF_TARIM_URUNLERI_UFE_DEGISIM_V1",
        "DF_SUT_URUNLERI_YILLIK_V2",
        "DF_SUT_URUNLERI_AYLIK_V2",
        "DF_ORGANIK_SUT",
        "DF_KUMES_HAYVANCILIK_URUN_V1",
        "DF_KUMES_HAYVANCILIK_KULUCKAHANE",
        "DF_TARIM_MAK_TRAKTOR",
        "DF_TARIM_BICERDOVER_YAS_GRUP",
        "DF_TARMSAL_ALET",
    }
    assert required <= flow_ids
    keywords = set(cfg["discover"]["keywords"])
    assert "ET_" not in keywords  # 38/38 tarım dışı akışa yol açan alt dize hatası geri dönemez
    assert cfg["discover"]["exclude_keywords"]


def test_tuik_discover_blocks_non_agri_false_positives_and_keeps_agri_flows():
    cfg = ts.config()
    mixed = [
        ("DF_INTIHAR_IL_IKAMET_CINS_C", "Suicides by Province of Residence and Sex"),
        ("DF_BR_FAALIYET_BUYUKLUK_GIRISIM_V1", "Number of Enterprises by Economic Activity"),
        ("DF_EGITIM_HARCAMA_HIZMET_SUNUCU", "Education expenditures"),
        ("DF_ATIK_BELEDIYE_HIZMET_V1", "Municipal Waste Services"),
        ("DF_GENEL_DEVLET_ACIK_FAZLA_BORC_V2", "Deficit/Surplus of General Government"),
        ("DF_INTERNET_ERISIM", "Internet access"),
        ("DF_DIS_TICARET_HADLERI_V1", "Terms of Trade"),
        ("DF_ISGUCU_CEYREK_NEET_EGITIM_C", "Youth NEET"),
        ("DF_ISGUCU_MALIYET_T4", "Labour cost"),
        ("DF_BITKISEL_URETIM_V1", "Bitkisel üretim istatistikleri"),
        ("DF_HAYVAN_SAYILARI_V1", "Hayvan sayıları"),
        ("DF_KIRMIZI_ET_URETIM_V1", "Kırmızı et üretim istatistikleri"),
        ("DF_YEM_BITKILERI_V1", "Yem bitkileri üretimi"),
    ]
    found = {f["id"] for f in ts.discover(mixed, cfg)}
    assert found == {
        "DF_BITKISEL_URETIM_V1",
        "DF_HAYVAN_SAYILARI_V1",
        "DF_KIRMIZI_ET_URETIM_V1",
        "DF_YEM_BITKILERI_V1",
    }


def test_tuik_urlopen_retry_recovers_from_transient_timeout_and_503():
    calls = []

    class FakeResp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def flaky(req, timeout):
        calls.append(timeout)
        if len(calls) == 1:
            raise TimeoutError("handshake timed out")
        if len(calls) == 2:
            raise urllib.error.HTTPError("https://nsiws.tuik.gov.tr/x", 503, "Unavailable", {}, None)
        return FakeResp(b"ok")

    slept = []
    out = ts._urlopen_retry("req", timeout=30, retries=2, sleep=slept.append, opener_fn=flaky)
    assert out == b"ok" and len(calls) == 3 and slept == [1.5, 3.0]


def test_tuik_zero_row_flow_never_reports_silent_ok(tmp_path, monkeypatch):
    cfg = {
        "start_period": "2019",
        "citation": "TÜİK {label} {flow} {date}",
        "flows": [
            {"id": "DF_OK", "label": "Dolu", "kind": "dairy"},
            {"id": "DF_EMPTY", "label": "Boş", "kind": "dairy"},
        ],
    }
    monkeypatch.setattr(ts, "config", lambda: cfg)
    key = tmp_path / "k"
    key.write_text("gizli")

    def opener(url, body):
        if url == "token":
            return "TOK"
        return CSV_EMPTY if "DF_EMPTY" in url else CSV_OK

    rep = ts.collect(tmp_path, key, opener=opener, sleep=lambda s: None)
    assert rep["status"] == "kısmi"
    assert rep["zero_row_flows"] == ["DF_EMPTY"]
    assert rep["expected_flows"] == 2 and rep["ok_flows"] == 2
    assert rep["warnings"]


def test_server_sync_surfaces_tuik_sdmx_health(tmp_path):
    duckdb = pytest.importorskip("duckdb")
    archive = tmp_path / "research.duckdb"
    with duckdb.connect(str(archive)) as db:
        db.execute("CREATE TABLE intake_versions (identity VARCHAR, digest VARCHAR, payload JSON, first_seen DATE)")
    status_path = tmp_path / "server-status.json"
    bundle = {
        "schema": server_sync.SCHEMA,
        "runs": [],
        "tuik": {
            "report": {
                "status": "kısmi",
                "checked_at": "2026-12-21T15:00+00:00",
                "expected_flows": 15,
                "ok_flows": 14,
                "zero_row_flows": ["DF_TARMSAL_ALET"],
                "error_count": 1,
                "errors": ["DF_X: HTTPError: 503"],
                "warnings": ["sıfır satırlı akışlar: DF_TARMSAL_ALET"],
            },
            "flows": {},
            "observations": [],
        },
    }
    server_sync.ingest(bundle, archive, status_path=status_path)
    st = json.loads(status_path.read_text(encoding="utf-8"))
    assert st["tuik_sdmx"]["status"] == "kısmi"
    assert st["tuik_sdmx"]["expected_flows"] == 15
    assert st["tuik_sdmx"]["zero_row_flows"] == ["DF_TARMSAL_ALET"]
    assert st["tuik_sdmx"]["error_count"] == 1


# ---------- 2. DSİ sözleşme, açlık engelleme ve retry testleri ----------


def test_dsi_config_preserves_robots_honesty_and_cdniys_direct_docs():
    c = te.yapilandirma()
    by_id = {k["id"]: k for k in c["kurumlar"]}
    assert by_id["dsi"]["bilinen_erisim"] == "robots_yasagi"
    dsi_docs = [b for b in c["okuma_protokolu"]["dogrudan_belgeler"] if b["kurum"] == "dsi"]
    assert len(dsi_docs) >= 4
    assert all(b["url"].startswith("https://cdniys.tarimorman.gov.tr/") and b["url"].endswith(".pdf") for b in dsi_docs)


def test_tob_belge_bekleyenler_does_not_starve_dsi_and_tigem_behind_cc_papers(tmp_path):
    db = tb.baglan(tmp_path / "d.sqlite3")
    ts_str = SIMDI.isoformat(timespec="seconds")
    # 100 OpenAlex CC yayını (öncelik 0) ekle
    for i in range(100):
        u = f"https://dergi{i % 10}.org/article-{i:03d}.pdf"
        db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (u, "openalex:I1", None, "pdf", f"Paper 2025 {i}", ts_str, None))
        db.execute("INSERT INTO kunye VALUES (?,?,?,?,?,?,?,?,?,?)", (u, f"W{i}", None, f"Paper {i}", 2025, "J", "cc-by", "cc", "[]", "[]"))
    # DSİ ve TİGEM resmî belgeleri (k.kullanim IS NULL -> kurumsal belge)
    dsi_u = "https://cdniys.tarimorman.gov.tr/api/File/GetGaleriFile/425/DosyaGaleri/594/dsi_2024_yili_faaliyet_raporu.pdf"
    tigem_u = "https://www.tigem.gov.tr/Folder/GosterimDetayDosyasi/4201919b-6e2e-412e-afb6-c6469c2ecdde.pdf"
    db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (dsi_u, "dsi", None, "pdf", "DSİ 2024 Faaliyet Raporu", ts_str, None))
    db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (tigem_u, "tigem", None, "pdf", "TİGEM 2025 Hayvancılık Sektör Raporu", ts_str, None))
    db.commit()

    batch = [r[0] for r in tb.bekleyenler(db, SIMDI, 8)]
    assert len(batch) == 8
    assert batch[0].startswith("https://dergi")  # CC ilk sırada korunur
    assert dsi_u in batch and tigem_u in batch  # DSİ ve TİGEM 8'lik ilk partide işlenir, açlık çekmez
    db.close()


def test_tob_belge_kurum_ozeti_exposes_dsi_and_tigem_status(tmp_path):
    db = tb.baglan(tmp_path / "d.sqlite3")
    ts_str = SIMDI.isoformat(timespec="seconds")
    db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", ("https://cdniys.tarimorman.gov.tr/dsi.pdf", "dsi", None, "pdf", "DSİ", ts_str, None))
    db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", ("https://www.tigem.gov.tr/a.pdf", "tigem", None, "pdf", "TİGEM", ts_str, None))
    db.execute("INSERT INTO dosya VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
               ("https://www.tigem.gov.tr/a.pdf", None, None, None, None, ts_str, ts_str, None, "hata", "hata", "timeout", ts_str))
    db.commit()
    ozet = tb.kurum_ozeti(db)
    assert ozet["dsi"]["durum"] == "kuyrukta" and ozet["dsi"]["kuyrukta_pdf"] == 1
    assert ozet["tigem"]["durum"] == "hatali" and ozet["tigem"]["hatali"] == 1
    db.close()


def test_source_files_fetch_retries_transient_timeout(monkeypatch):
    from app import tls

    attempts = []

    class FakeResp:
        status = 200
        headers = {"ETag": '"v1"'}

        def read(self, n=-1):
            return b"%PDF-1.6 test"

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def flaky_urlopen(req, timeout):
        attempts.append(timeout)
        if len(attempts) == 1:
            raise TimeoutError("_ssl handshake timed out")
        return FakeResp()

    monkeypatch.setattr(tls, "urlopen", flaky_urlopen)
    slept = []
    got = source_files.fetch("https://cdniys.tarimorman.gov.tr/test.pdf", retries=2, sleep=slept.append)
    assert got["status"] == "yeni" and got["data"].startswith(b"%PDF")
    assert len(attempts) == 2 and slept == [1.5]


# ---------- 3. TİGEM yapılandırma, robots retry ve keşif testleri ----------


def test_tigem_config_has_belge_kokleri_direct_docs_and_global_source():
    c = te.yapilandirma()
    by_id = {k["id"]: k for k in c["kurumlar"]}
    tigem = by_id["tigem"]
    assert tigem["bilinen_erisim"] == "liste_okunabilir"
    assert set(tigem["belge_kokleri"]) >= {
        "https://www.tigem.gov.tr/Bilgi/Kutuphane",
        "https://www.tigem.gov.tr/Bilgi/Tohumluk",
        "https://www.tigem.gov.tr/Bilgi/Damizlik",
        "https://www.tigem.gov.tr/Bilgi/Fiyatlar",
    }
    tigem_docs = [b for b in c["okuma_protokolu"]["dogrudan_belgeler"] if b["kurum"] == "tigem"]
    assert len(tigem_docs) >= 6
    assert all(b["url"].startswith("https://www.tigem.gov.tr/") and b["url"].endswith(".pdf") for b in tigem_docs)

    gs = json.loads((ROOT / "config/global_sources.json").read_text(encoding="utf-8"))
    sources = gs["sources"] if isinstance(gs, dict) and "sources" in gs else gs
    tigem_src = [s for s in sources if s.get("homepage") == "https://www.tigem.gov.tr/"]
    assert len(tigem_src) == 1
    assert tigem_src[0]["enabled"] is True
    assert tigem_src[0]["liste_url"] == "https://www.tigem.gov.tr/Haber"


def test_fetch_robots_retries_transient_timeout_and_allows_on_404(monkeypatch):
    import urllib.request

    attempts = []

    class FakeOpener:
        def open(self, req, timeout):
            attempts.append(timeout)
            if len(attempts) == 1:
                raise TimeoutError("timed out")
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, None)

    monkeypatch.setattr(urllib.request, "build_opener", lambda *a, **kw: FakeOpener())
    slept = []
    robots_gate._CACHE.clear()
    rp = robots_gate.rules_for(
        "https://www.tigem.gov.tr/robots.txt",
        lambda u: si.fetch_robots(u, retries=2, sleep=slept.append),
    )
    assert rp.can_fetch(si.AGENT, "https://www.tigem.gov.tr/Bilgi/Kutuphane") is True
    assert len(attempts) == 2 and slept == [1.0]


# ---------- 4. Döngü bağlantısı ve TLS güvenliği sözleşmesi ----------


def test_cycle_wires_dsi_tuik_tigem_steps_and_no_insecure_tls():
    cycle = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert "python -m app.tob_envanter" in cycle or '"$PY" -m app.tob_envanter' in cycle
    assert "python -m app.tob_belge" in cycle or '"$PY" -m app.tob_belge' in cycle
    assert "python -m app.tuik_sdmx" in cycle or '"$PY" -m app.tuik_sdmx' in cycle

    for rel in ("app/tuik_sdmx.py", "app/source_files.py", "app/source_intake.py", "app/tob_belge.py", "app/server_sync.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "verify=False" not in text
        assert "CERT_NONE" not in text
        assert "check_hostname = False" not in text
