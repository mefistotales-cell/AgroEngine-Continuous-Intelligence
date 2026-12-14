"""TÜİK anahtarı sunucuya kurulumu ve salt-okuma doğrulaması; gerçek anahtar gerekmez."""
import json
from pathlib import Path

from scripts import tuik_anahtar_dogrula as td

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = (ROOT / ".github/workflows/server-bootstrap.yml").read_text(encoding="utf-8")
DOGRULA_WF = (ROOT / ".github/workflows/tuik-anahtar-dogrula.yml").read_text(encoding="utf-8")

FLOWS = json.dumps({"data": {"dataflows": [
    {"id": "DF_NUFUS_V2", "name": "Nüfus"},
    {"id": "DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2", "names": {"tr": "Tarım ürünleri üretici fiyatları"}},
    {"id": "DF_BITKISEL_V2", "name": "Bitkisel üretim"},
]}}).encode()
CSV = (b"STRUCTURE,STRUCTURE_ID,ACTION,REF_AREA,FREQ,TARIM_URUN,TIME_PERIOD,OBS_VALUE,UNIT_MEAS\n"
       b"DATAFLOW,X,I,TR,A,BUGDAY,2024,10.5,TRY\n"
       b"DATAFLOW,X,I,TR,A,BUGDAY,2025,12.0,TRY\n"
       b"DATAFLOW,X,I,TR,A,ARPA,2025,,TRY\n")


def sahte(durumlar=None, cagrilar=None):
    durumlar = durumlar or {}

    def opener(url, headers, data):
        if cagrilar is not None:
            cagrilar.append((url, headers, data))
        if url == td.TOKEN_URL:
            assert b"grant_type=password" in data and b"client_id=nsi-ws-consumer" in data and b"api_key=sahte" in data
            return durumlar.get("token", 200), json.dumps({"access_token": "GIZLI-BELIRTEC"}).encode()
        assert headers.get("Authorization") == "Bearer GIZLI-BELIRTEC"
        if "dataflow" in url:
            return durumlar.get("dataflow", 200), FLOWS
        return durumlar.get("veri", 200), CSV
    return opener


def test_dogrulama_gercek_okuma_ve_sir_yazilmaz():
    satirlar, cagrilar = [], []
    kod, sonuc = td.dogrula({"TUIK_API_KEY": "sahte"}, opener=sahte(cagrilar=cagrilar), sleep=lambda s: None,
                            out=satirlar.append)
    assert kod == 0
    assert sonuc["belirtec_http"] == 200 and sonuc["dataflow_sayisi"] == 3 and sonuc["tarim_akisi"] == 2
    assert sonuc["secilen"]["id"] == "DF_TARIM_URUNLERI_UFE_MADDE_FIYAT_V2"
    assert sonuc["ornekler"][-1]["donem"] == "2025" and sonuc["ornekler"][-1]["deger"] == "12.0"
    metin = "\n".join(satirlar)
    assert "sahte" not in metin and "GIZLI-BELIRTEC" not in metin
    assert len(cagrilar) == 3


def test_dogrulama_anahtar_yoksa_istek_yok():
    cagrilar = []
    kod, _ = td.dogrula({}, opener=sahte(cagrilar=cagrilar), sleep=lambda s: None, out=lambda s: None)
    assert kod == 2 and cagrilar == []


def test_dogrulama_belirtec_reddedilirse_durur():
    cagrilar, satirlar = [], []
    kod, sonuc = td.dogrula({"TUIK_API_KEY": "sahte"}, opener=sahte({"token": 401}, cagrilar), sleep=lambda s: None,
                            out=satirlar.append)
    assert kod == 1 and sonuc["belirtec_http"] == 401 and len(cagrilar) == 1
    assert "sahte" not in "\n".join(satirlar)


def test_akis_secimi_bitkisel_yedegi():
    assert td.akis_sec([("DF_X", "Nüfus"), ("DF_BITKISEL_V2", "Bitkisel üretim")])[0] == "DF_BITKISEL_V2"
    assert td.akis_sec([("DF_X", "Nüfus")]) is None


def test_bootstrap_deploy_tuik_anahtarini_dosyaya_yazar():
    blok = WORKFLOW[WORKFLOW.index("TÜİK API anahtarını sunucuya kur (deploy)"):
                    WORKFLOW.index("İş başlatma anahtarını sunucuya kur")]
    assert "if: inputs.step == 'deploy'" in blok
    assert "secrets.TUIK_API_KEY || secrets.TUIK_SDMX_API_KEY" in blok
    assert "/etc/agroengine/tuik-api-key" in blok and "chmod 640" in blok and "chgrp agroengine" in blok
    assert "echo \"$TUIK_API_KEY\"" not in blok and "set -x" not in blok
    assert "sunucudaki dosyaya dokunulmadı" in blok  # boş secret var olan dosyayı silmez
    cycle = (ROOT / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert "[ -r /etc/agroengine/tuik-api-key ]" in cycle


def test_dogrulama_is_akisi_salt_okur_ve_elle():
    assert "workflow_dispatch" in DOGRULA_WF and "schedule:" not in DOGRULA_WF and "push:" not in DOGRULA_WF
    assert "contents: read" in DOGRULA_WF and "contents: write" not in DOGRULA_WF
    assert "secrets.TUIK_API_KEY || secrets.TUIK_SDMX_API_KEY" in DOGRULA_WF
    assert "upload-artifact" not in DOGRULA_WF and "git push" not in DOGRULA_WF
