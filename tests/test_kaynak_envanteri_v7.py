"""V7 talimat 1 kaynak envanteri: tekillik, durum kuralları ve mevcut kayıtlarla çakışmama."""

import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config" / "kaynak_envanteri_v7.json").read_text(encoding="utf-8"))
K = CFG["kaynaklar"]


def _host(u):
    h = urlsplit(u).hostname or ""
    return h[4:] if h.startswith("www.") else h


def test_17_aday_ve_yayin_kapali():
    assert len(K) == 17
    assert CFG["publish_enabled"] is False


def test_tekillestirme_id_url_kalici_kimlik():
    assert len({k["id"] for k in K}) == len(K)
    assert len({_host(k["url"]) for k in K}) == len(K)
    kimlik = [k["kalici_kimlik"] for k in K if k["kalici_kimlik"]]
    assert len(set(kimlik)) == len(kimlik)


def test_okunmus_ve_dogrulanmis_izinli_200_deneme_ister():
    for k in K:
        if k["durum"] in ("okunmuş", "doğrulanmış"):
            assert any(d["http"] == 200 and d["robots_izin"] for d in k["denemeler"]), k["id"]
            assert k["son_basarili_erisim"], k["id"]


def test_reddedilmis_hata_yazar_basari_tarihi_yok():
    for k in K:
        if k["durum"] == "reddedilmiş":
            assert k["hata"] and k["son_basarili_erisim"] is None, k["id"]


def test_robots_yasaginda_istek_yok():
    for k in K:
        for d in k["denemeler"]:
            if not d["robots_izin"]:
                assert d["http"] is None, (k["id"], d["url"])


def test_dogrulanmis_lisans_okunmus_olmali():
    for k in K:
        if k["durum"] == "doğrulanmış":
            assert k["lisans"] != "doğrulanmadı", k["id"]


def test_mevcut_kayit_dosyalari_var():
    for k in K:
        for m in k["mevcut_kayitlar"]:
            assert (ROOT / m.split("#")[0]).exists(), (k["id"], m)


def test_source_inventory_kayitlari_cogaltilmaz():
    inv = json.loads((ROOT / "config" / "source_inventory.json").read_text(encoding="utf-8"))
    ids = {s["id"] for s in inv["kaynaklar"]}
    for k in K:
        if k["id"] in ids:
            assert f"config/source_inventory.json#{k['id']}" in k["mevcut_kayitlar"], k["id"]


def test_korunan_kurumlar_eklenmez():
    yasak = ("cgiar", "cimmyt", "ilri", "wur.nl", "inrae", "embrapa", "usda.gov", "teagasc", "ahdb")
    for k in K:
        assert not any(y in k["url"].lower() for y in yasak), k["id"]


def test_grdc_osf_alternatif_yollar():
    by = {k["id"]: k for k in K}
    for kid, host in (("grdc", "www.farmtrials.com.au"), ("osf", "api.datacite.org")):
        k = by[kid]
        assert k["durum"] == "okunmuş" and k["son_basarili_erisim"]
        assert any(host in d["url"] and d["http"] == 200 and d["robots_izin"] for d in k["denemeler"]), kid
    # yasaklı yollar kullanılmamış: api.osf.io isteği yok, OFT dışa aktarma yok
    assert all(d["http"] is None for d in by["osf"]["denemeler"] if "api.osf.io" in d["url"])
    assert not any("export.php" in d["url"] for d in by["grdc"]["denemeler"])
