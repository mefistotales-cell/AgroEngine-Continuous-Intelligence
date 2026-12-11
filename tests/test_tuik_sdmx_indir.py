from pathlib import Path

import yaml

from scripts import tuik_sdmx_indir as t

ORNEK = """<?xml version="1.0" encoding="utf-8"?>
<message:Structure xmlns:message="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/message"
  xmlns:structure="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/structure"
  xmlns:common="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common">
 <message:Structures><structure:Dataflows>
  <structure:Dataflow id="DF_HAYVAN" agencyID="TR" version="1.0">
   <common:Name xml:lang="tr">Hayvan Sayıları - İl</common:Name><common:Name xml:lang="en">Livestock</common:Name>
  </structure:Dataflow>
  <structure:Dataflow id="DF_TUFE" agencyID="TR" version="2.0">
   <common:Name xml:lang="tr">Tüketici Fiyat Endeksi</common:Name>
  </structure:Dataflow>
 </structure:Dataflows></message:Structures>
</message:Structure>""".encode("utf-8")


def test_dataflow_listesi_ve_konu_secimi():
    akis = t.dataflow_listesi(ORNEK)
    assert [a["id"] for a in akis] == ["DF_HAYVAN", "DF_TUFE"]
    assert akis[0]["ad_tr"] == "Hayvan Sayıları - İl" and akis[1]["version"] == "2.0"
    assert "hayvan_sayilari" in t.konular(akis[0]["ad_tr"])
    assert t.konular(akis[1]["ad_tr"]) == []
    assert "uretici_fiyatlari" in t.konular("Tarım Ürünleri Üretici Fiyatları")
    assert "alet_makine" in t.konular("TARIM ALET VE MAKİNE SAYILARI")


def test_anahtar_yoksa_ag_istegi_yapmadan_durur(monkeypatch):
    monkeypatch.delenv("TUIK_API_KEY", raising=False)
    monkeypatch.setattr(t, "_http", lambda *a, **k: (_ for _ in ()).throw(AssertionError("ağa çıkmamalı")))
    try:
        t.belirtec()
    except SystemExit as e:
        assert "TUIK_API_KEY" in str(e)
    else:
        raise AssertionError("SystemExit bekleniyordu")


def test_is_akisi_elle_ve_yalniz_okuma():
    wf = yaml.safe_load(Path(".github/workflows/tuik-sdmx-indir.yml").read_text(encoding="utf-8"))
    tetik = wf.get("on") or wf.get(True)
    assert list(tetik) == ["workflow_dispatch"]
    assert wf["permissions"] == {"contents": "read"}
    adimlar = wf["jobs"]["indir"]["steps"]
    assert all("@" in s["uses"] and len(s["uses"].split("@")[1]) == 40 for s in adimlar if "uses" in s)
    metin = Path(".github/workflows/tuik-sdmx-indir.yml").read_text(encoding="utf-8")
    assert "git push" not in metin and "contents: write" not in metin
