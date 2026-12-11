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


def _cfg():
    return {"setler": [{"id": "DF_TARIM_MAK_TRAKTOR", "tablo": 7, "konu": "traktör", "not": ""},
                       {"id": "DF_YOK", "tablo": 1, "konu": "x", "not": ""}],
            "kimlik_sozcukleri": ["HAYVAN", "TARIM"], "dislanan_sozcukler": ["MOTORLU"], "kesif_en_cok": 10}


def test_kimlikle_secim_ve_dislama():
    ak = [{"id": i, "agency": "TR", "version": "1.0", "ad_tr": "", "ad_en": ""} for i in
          ("DF_TARIM_MAK_TRAKTOR", "DF_HAYVAN_SAYI", "DF_MOTORLU_KARA_TASIT_TARIM", "DF_TUFE")]
    istenen, kesif, yok = t.secim(ak, _cfg())
    assert [a["id"] for a in istenen] == ["DF_TARIM_MAK_TRAKTOR"]
    assert [a["id"] for a in kesif] == ["DF_HAYVAN_SAYI"]
    assert yok == ["DF_YOK"]
    gercek = t.ayar()
    assert gercek["publish_enabled"] is False and len({s["id"] for s in gercek["setler"]}) == len(gercek["setler"])


def test_yanit_denetimi():
    assert t.yanit_denetimi(b"A,B\n1,2\n", "application/vnd.sdmx.data+csv", "csv") == ("tamam", 1)
    assert t.yanit_denetimi(b"A,B\n", "text/csv", "csv") == ("bos", 0)
    assert t.yanit_denetimi(b"<html>giris</html>", "text/html", "csv")[0] == "gecersiz_yanit"
    assert t.yanit_denetimi(b"hata metni", "text/plain", "csv")[0] == "gecersiz_yanit"


def test_belirtec_401_de_ve_surede_yenilenir(monkeypatch):
    monkeypatch.setenv("TUIK_API_KEY", "sahte")
    monkeypatch.setattr(t.time, "sleep", lambda s: None)
    saat = [0.0]
    tok = [0]
    cagri = []

    def http(url, h, data=None, timeout=0):
        if "token" in url:
            tok[0] += 1
            return 200, ('{"access_token": "t%d"}' % tok[0]).encode(), "application/json"
        cagri.append(h["Authorization"])
        return (401, b"", "") if h["Authorization"] == "Bearer t1" else (200, b"A,B\n1,2\n", "text/csv")

    monkeypatch.setattr(t, "_http", http)
    o = t.Oturum(saat=lambda: saat[0])
    assert o.istek("https://x/data", "csv")[0] == 200 and o.yenileme == 2
    saat[0] = t.YENILE_SN + 1
    o.istek("https://x/data", "csv")
    assert o.yenileme == 3 and cagri == ["Bearer t1", "Bearer t2", "Bearer t3"]


def test_aylik_is_akisi():
    wf = yaml.safe_load(Path(".github/workflows/tuik-sdmx-aylik.yml").read_text(encoding="utf-8"))
    tetik = wf.get("on") or wf.get(True)
    assert set(tetik) == {"schedule", "workflow_dispatch"} and tetik["schedule"][0]["cron"] == "17 3 6 * *"
    assert wf["permissions"] == {"contents": "read"}
    is_ = wf["jobs"]["aylik"]
    assert is_["permissions"] == {"contents": "write"}
    assert all(len(s["uses"].split("@")[1]) == 40 for s in is_["steps"] if "uses" in s)
    metin = Path(".github/workflows/tuik-sdmx-aylik.yml").read_text(encoding="utf-8")
    assert "git push" not in metin and "gh release upload" in metin and "persist-credentials: false" in metin
