"""İklim katmanı sınamaları. Ağa çıkmaz; CDS ve NASA POWER sahte istemciyle sınanır."""
import csv
import gzip
import json
import os
import sys
import types
import zipfile
from pathlib import Path

import pytest

from app import iklim_katmani as ik

ROOT = Path(__file__).resolve().parents[1]
POWER_ROBOTS = b"User-agent: *\nAllow: /api/pages/\nDisallow: /api/\nDisallow: /beta/\n"


def _medas_names():
    names = {}
    with gzip.open(ik.MEDAS_CSV, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            names[int(r["province_code"])] = r["province"]
    return names


def test_centroids_cover_81_provinces_with_exact_medas_spelling():
    iller = ik.load_centroids()
    assert [i["plaka"] for i in iller] == list(range(1, 82))
    medas = _medas_names()
    assert set(medas) == set(range(1, 82))
    for i in iller:
        assert ik.AREA[1] <= i["boylam"] <= ik.AREA[3] and ik.AREA[2] <= i["enlem"] <= ik.AREA[0], i
        assert i["ad"] == medas[i["plaka"]], i  # Türkçe harfler dahil birebir aynı yazım (ör. Hakkari)


def test_centroid_points_known_provinces():
    by = {i["ad"]: i for i in ik.load_centroids()}
    assert 36.2 < by["Adana"]["enlem"] < 38.0 and 34.5 < by["Adana"]["boylam"] < 36.5
    assert 39.0 < by["Ankara"]["enlem"] < 40.5 and 31.5 < by["Ankara"]["boylam"] < 33.5


def test_agera5_request_is_single_variable_yearly_and_has_no_secret(monkeypatch):
    monkeypatch.setenv("CDSAPI_KEY", "gizli-anahtar-degeri")
    for g in ik.GROUPS:
        req = ik.agera5_request(g, 2019)
        assert req["year"] == ["2019"] and len(req["month"]) == 12 and req["version"] == "2_0"
        assert len(req["variable"]) == 1 and len(req.get("statistic", [None])) == 1
        assert "gizli-anahtar-degeri" not in json.dumps(req)
    assert ik.agera5_request("nem", 2015)["time"] == ["12_00"]


def test_make_client_uses_env_key_and_official_url(monkeypatch, capsys):
    seen = {}
    fake = types.SimpleNamespace(Client=lambda **kw: seen.update(kw) or "istemci")
    monkeypatch.setitem(sys.modules, "cdsapi", fake)
    monkeypatch.delenv("CDSAPI_URL", raising=False)
    monkeypatch.setenv("CDSAPI_KEY", "  abc123\n\n")
    assert ik.make_client() == "istemci"
    assert seen["url"] == "https://cds.climate.copernicus.eu/api" and seen["key"] == "abc123"
    assert os.environ["CDSAPI_KEY"] == "abc123"
    monkeypatch.setenv("CDSAPI_URL", " https://cds.climate.copernicus.eu/api \n")
    assert ik.make_client() == "istemci"
    assert os.environ["CDSAPI_URL"] == "https://cds.climate.copernicus.eu/api"
    assert seen["url"] == "https://cds.climate.copernicus.eu/api"
    cikti = capsys.readouterr()
    assert "abc123" not in cikti.out and "abc123" not in cikti.err
    monkeypatch.setenv("CDSAPI_KEY", "\n\n")
    with pytest.raises(SystemExit, match="CDSAPI_KEY"):
        ik.make_client()


class FakeClient:
    def __init__(self, fail=()):
        self.calls, self.fail = [], set(fail)

    def retrieve(self, dataset, req, target):
        self.calls.append((dataset, req["variable"][0], req["year"][0]))
        if req["year"][0] in self.fail:
            raise RuntimeError("403 cost limits exceeded gizli-anahtar-degeri")
        Path(target).write_bytes(b"zip")


def test_fetch_is_resumable_polite_and_redacts_key(tmp_path, monkeypatch):
    monkeypatch.setenv("CDSAPI_KEY", "gizli-anahtar-degeri")
    monkeypatch.setattr(ik.time, "sleep", lambda s: None)
    (tmp_path / ik.zip_name("tmax", 2015)).write_bytes(b"var")
    c = FakeClient(fail={"2016"})
    logs = []
    res = ik.agera5_fetch(tmp_path, [2015, 2016], groups=["tmax", "yagis"], client=c, log=logs.append)
    assert res["atlandi"] == 1 and res["ok"] == 1 and len(res["hata"]) == 2
    assert ("sis-agrometeorological-indicators", "precipitation_flux", "2015") in c.calls
    assert all("gizli-anahtar-degeri" not in str(x) for x in res["hata"]) and all("gizli-anahtar-degeri" not in m for m in logs)
    assert not list(tmp_path.glob("*.part"))


def test_nearest_index_and_unit_conversion():
    assert ik.nearest_index([42.1, 42.0, 41.9], 41.93) == 2
    assert ik.convert("tmax_c", 300.15) == 27.0
    assert ik.convert("radyasyon_mj_m2", 15_000_000) == 15.0
    assert ik.convert("yagis_mm", 2.5) == 2.5 and ik.convert("ruzgar_ms", 3.14159) == 3.14
    assert ik.convert("tmin_c", float("nan")) is None and ik.convert("tmin_c", None) is None


def test_extract_zip_with_fake_reader(tmp_path):
    zp = tmp_path / "x.zip"
    with zipfile.ZipFile(zp, "w") as z:
        for d in ("a", "b"):
            z.writestr(f"{d}.nc", b"x")
    lats, lons = [38.0, 37.9, 37.8], [35.5, 35.6]
    day = {"Temperature_Air_2m_Max_24h": [[300.0, 301.0], [302.0, 303.0], [304.0, 305.0]]}

    def reader(path):
        import datetime
        return datetime.date(2020, 1, 1 if path.endswith("a.nc") else 2), lats, lons, day

    prov = [{"plaka": 1, "ad": "Deneme", "boylam": 35.61, "enlem": 37.88}]
    rows, cells = ik.extract_zip(zp, "tmax", prov, reader=reader)
    assert cells[1][2:] == (37.9, 35.6)  # en yakın 0,1° hücre
    assert rows[(1, "2020-01-01")]["tmax_c"] == round(303.0 - 273.15, 2)
    assert set(rows) == {(1, "2020-01-01"), (1, "2020-01-02")}


def test_yearly_summary_definitions():
    days = [((1, "2020-01-01"), {"tmax_c": 10.0, "tmin_c": -2.0, "tmean_c": 4.0, "yagis_mm": 2.0, "radyasyon_mj_m2": 5.0}),
            ((1, "2020-07-01"), {"tmax_c": 36.0, "tmin_c": 20.0, "tmean_c": 28.0, "yagis_mm": 0.0, "radyasyon_mj_m2": 25.0}),
            ((1, "2021-01-01"), {"tmax_c": 12.0, "tmin_c": 1.0, "tmean_c": 6.0, "yagis_mm": 1.0, "radyasyon_mj_m2": 6.0})]
    s = {(r["plaka"], r["yil"]): r for r in ik.yearly_summary(days)}
    a = s[(1, 2020)]
    assert a["gun_sayisi"] == 2 and a["don_gunu_tmin_lt0"] == 1 and a["yaz_gunu_tmax_gt25"] == 1 and a["tmax_ge35_gun"] == 1
    assert a["yagis_toplam_mm"] == 2.0 and a["gdd_taban10"] == 18.0  # (36+20)/2-10 = 18; ilk gün (10-2)/2-10 < 0
    assert s[(1, 2021)]["don_gunu_tmin_lt0"] == 0
    assert a["yagisli_gun_ge1mm"] == 1 and a["en_uzun_kurak_dizi_gun"] == 1 and a["gunluk_yagis_maks_mm"] == 2.0


def test_at_least_ten_yearly_indicators_and_consecutive_dry_days():
    days = [((1, f"2020-01-{d:02d}"), {"tmax_c": 10.0, "tmin_c": 1.0, "tmean_c": 5.0, "yagis_mm": p, "radyasyon_mj_m2": 5.0, "nem12_yuzde": 70.0, "ruzgar_ms": 2.0})
            for d, p in enumerate([0.0, 0.5, 3.0, 0.0, 0.0, 0.0, 2.0], start=1)]
    row = ik.yearly_summary(days)[0]
    indicators = [k for k in row if k not in ("plaka", "yil", "gun_sayisi")]
    assert len(indicators) >= 10, indicators
    assert row["en_uzun_kurak_dizi_gun"] == 3 and row["yagisli_gun_ge1mm"] == 2 and row["nem12_ort_yuzde"] == 70.0


def test_crop_links_real_medas_data_only_candidate():
    groups, (y0, y1) = ik.crop_groups()
    assert len(groups) == 23 and (y0, y1) == (2015, 2025)
    summary = [{"plaka": 1, "yil": 2020}, {"plaka": 1, "yil": 2021}]
    links = ik.crop_links(summary)
    assert links and all(l["baglanti"] == "aday" and l["yil"] in (2020, 2021) and l["plaka"] == 1 for l in links)
    assert {l["urun_grubu"] for l in links} <= set(groups)
    # gerçek veri sağlaması: buğday grubu üretimi, MEDAS dosyasındaki alt kalemlerin toplamıdır
    want = 0.0
    with gzip.open(ik.MEDAS_CSV, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["province_code"] == "1" and r["year"] == "2020" and r["metric"] == "crop_production" and r["product"] in ("wheat", "durum_wheat"):
                want += float(r["value"])
    got = next(l for l in links if l["urun_grubu"] == "buğday" and l["yil"] == 2020)
    assert abs(got["uretim_ton"] - round(want, 1)) < 0.11


def test_power_is_blocked_by_robots_without_editor_decision(monkeypatch):
    monkeypatch.setattr(ik.time, "sleep", lambda s: None)
    called = []
    with pytest.raises(ik.RobotsBlocked):
        ik.power_fetch([{"plaka": 1, "enlem": 37.4, "boylam": 35.6}], lambda u: called.append(u), lambda u: POWER_ROBOTS)
    assert called == []
    out = ik.power_fetch([{"plaka": 1, "enlem": 37.4, "boylam": 35.6}], lambda u: {"url": u}, lambda u: POWER_ROBOTS, editor_karari="deneme")
    assert "latitude=37.4" in out[1]["url"] and "community=AG" in out[1]["url"]


def test_power_robots_allowed_when_site_allows(monkeypatch):
    monkeypatch.setattr(ik.time, "sleep", lambda s: None)
    out = ik.power_fetch([{"plaka": 1, "enlem": 37.4, "boylam": 35.6}], lambda u: {"ok": 1}, lambda u: b"User-agent: *\nAllow: /\n")
    assert out == {1: {"ok": 1}}


def test_config_records_decisions_and_pending_item():
    cfg = json.loads((ROOT / "config/iklim_katmani.json").read_text(encoding="utf-8"))
    by = {s["id"]: s for s in cfg["kaynaklar"]}
    assert by["copernicus-agera5"]["editor_karari"] == ik.EDITOR_KARARI_AGERA5
    assert by["nasa-power"]["durum"] == "editor_onayi_bekliyor"
    # model ve yeniden analiz kaynakları ölçüm değildir; istasyon ölçümü (NOAA ISD, 9 Aralık 2026) ölçümdür
    assert all(s["olcum_degil"] == (s["kok_turu"] != "istasyon_olcumu") for s in cfg["kaynaklar"]) and cfg["publish_enabled"] is False
    assert by["noaa-isd"]["kok_turu"] == "istasyon_olcumu"


def test_no_secret_and_no_server_word_in_outputs():
    for rel in ("config/iklim_katmani.json", "config/il_merkezleri.json", "app/iklim_katmani.py"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "server" not in text.lower(), rel
        key = os.environ.get("CDSAPI_KEY", "")
        assert not key or key not in text, rel  # anahtarın değeri hiçbir dosyada yok (değişken adı olabilir)


# ---------------------------------------------------------------- gerçek veri kabul sınaması (depodaki özet ve örnek)
DATASETS = ROOT / "datasets/iklim"


def _read(name):
    with gzip.open(DATASETS / name, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_real_summary_covers_81_provinces_by_11_years_and_is_physical():
    rows = _read("agera5_il_yillik.csv.gz")
    assert len(rows) == 81 * 11
    assert {(int(r["plaka"]), int(r["yil"])) for r in rows} == {(p, y) for p in range(1, 82) for y in range(2015, 2026)}
    for r in rows:
        assert int(r["gun_sayisi"]) == (366 if int(r["yil"]) % 4 == 0 else 365), r
        assert float(r["tmin_ort_c"]) < float(r["tmean_ort_c"]) < float(r["tmax_ort_c"]), r
        assert -10 < float(r["tmean_ort_c"]) < 25 and 0 <= float(r["yagis_toplam_mm"]) < 4000, r
        assert 0 <= float(r["nem12_ort_yuzde"]) <= 100 and 0 < float(r["radyasyon_ort_mj_m2"]) < 40, r
        assert int(r["en_uzun_kurak_dizi_gun"]) <= int(r["gun_sayisi"])
    indicators = [k for k in rows[0] if k not in ("plaka", "yil", "gun_sayisi")]
    assert len(indicators) >= 10


def test_real_summary_regional_sanity_adana_warmer_than_ardahan():
    rows = {(int(r["plaka"]), int(r["yil"])): r for r in _read("agera5_il_yillik.csv.gz")}
    ardahan = next(i["plaka"] for i in ik.load_centroids() if i["ad"] == "Ardahan")
    for y in range(2015, 2026):
        assert float(rows[(1, y)]["tmean_ort_c"]) > float(rows[(ardahan, y)]["tmean_ort_c"]) + 5
        assert int(rows[(ardahan, y)]["don_gunu_tmin_lt0"]) > int(rows[(1, y)]["don_gunu_tmin_lt0"])


def test_real_crop_links_candidate_only_and_cover_23_groups():
    links = _read("iklim_urun_aday_bagi.csv.gz")
    groups, _ = ik.crop_groups()
    assert {l["urun_grubu"] for l in links} <= set(groups) and len({l["urun_grubu"] for l in links}) >= 20
    assert {l["baglanti"] for l in links} == {"aday"}
    assert {int(l["yil"]) for l in links} <= set(range(2015, 2026))


def test_real_manifest_provenance_and_sample_matches_summary():
    m = json.loads((DATASETS / "agera5_manifest.json").read_text(encoding="utf-8"))
    assert m["olcum_degil"] is True and m["kok_turu"] == "model_yeniden_analiz_turevi" and m["alma_tarihi"]
    assert m["editor_karari"] == ik.EDITOR_KARARI_AGERA5 and m["il_sayisi"] == 81 and m["surum"].startswith("AgERA5 v2.0")
    assert len(m["il_hucreleri"]) == 81
    sample = _read("agera5_il_gunluk_ornek.csv.gz")
    assert {int(r["plaka"]) for r in sample} == set(ik.SAMPLE_PROVINCES)
    # örnek günlük satırlardan yeniden hesaplanan Adana 2020 yağış toplamı özetle aynı
    summ = next(r for r in _read("agera5_il_yillik.csv.gz") if r["plaka"] == "1" and r["yil"] == "2020")
    total = sum(float(r["yagis_mm"]) for r in sample if r["plaka"] == "1" and r["tarih"].startswith("2020") and r["yagis_mm"] != "")
    assert abs(total - float(summ["yagis_toplam_mm"])) < 0.2


def test_climate_keys_match_medas_and_frost_province_keys():
    """il, yıl ve ay anahtarları MEDAS ve zirai don (Ek-1) kayıtlarıyla birebir aynı yazımda; iklim kaydı kendiliğinden birleşir."""
    medas = set(_medas_names().values())
    frost = json.loads((ROOT / "config/zirai_don_2025.json").read_text(encoding="utf-8"))
    yearly = _read("agera5_il_yillik.csv.gz")
    monthly = _read("agera5_il_aylik.csv.gz")
    for table in (yearly, monthly):
        assert {r["il"] for r in table} == medas
    assert set(frost["ek1"]) <= {r["il"] for r in yearly}
    # zirai don olayı 2025-02-01 … 2025-04-13: Ek-1 illerinin her biri için bu aylarda aylık iklim kaydı var
    start, end = frost["event"]["start"], frost["event"]["end"]
    months = {m for m in range(int(start[5:7]), int(end[5:7]) + 1)}
    have = {(r["il"], int(r["yil"]), int(r["ay"])) for r in monthly}
    for il in frost["ek1"]:
        for m in months:
            assert (il, int(frost["event"]["record_year"]), m) in have, (il, m)
    # MEDAS satırlarındaki (il, yıl) ikilileri iklim yıllık tablosunda karşılığını bulur
    keys = {(r["il"], int(r["yil"])) for r in yearly}
    with gzip.open(ik.MEDAS_CSV, "rt", encoding="utf-8", newline="") as f:
        medas_keys = {(r["province"], int(r["year"])) for r in csv.DictReader(f) if 2015 <= int(r["year"]) <= 2025 and r["province"] in medas}
    assert medas_keys <= keys


def test_every_climate_record_carries_source_type_and_counts_follow_rule():
    for name in ("agera5_il_yillik.csv.gz", "agera5_il_aylik.csv.gz", "agera5_il_gunluk_ornek.csv.gz", "iklim_urun_aday_bagi.csv.gz"):
        rows = _read(name)
        col = "iklim_kaynak_turu" if name.startswith("iklim_urun") else "kaynak_turu"
        assert rows and {r[col] for r in rows} == {"model_yeniden_analiz_turevi"}, name  # istasyon ölçümü (MGM) bu dilimde yok
    m = json.loads((DATASETS / "agera5_manifest.json").read_text(encoding="utf-8"))
    assert m["kayit_sayisi_yillik"] == 81 * 11 * len(ik.GOSTERGELER) and m["kayit_sayisi_aylik"] == 81 * 132 * len(ik.GOSTERGELER)
    assert not set(ik.KAYIT_SAYILMAYAN) & set(ik.GOSTERGELER)
    assert "günlük satırlar ham dosyadadır ve sayılmaz" in m["kayit_kurali"]


def test_docs_state_climate_is_causal_evidence_not_g3_candidate():
    text = (ROOT / "docs/IKLIM_KATMANI.md").read_text(encoding="utf-8")
    assert "G3 adayı değildir" in text and "nedensellik kanıtı" in text and "K1 sayılmaz" in text
    assert "server" not in text.lower()


def test_no_missing_values_in_any_variable():
    """Gerçek veri sınaması: hiçbir değişkende boş değer yok (rüzgâr değişken adı hatası bu sınamayla yakalandı)."""
    m = json.loads((DATASETS / "agera5_manifest.json").read_text(encoding="utf-8"))
    assert set(m["eksik_deger_sayisi"]) == set(ik.COLUMNS)
    assert all(v == 0 for v in m["eksik_deger_sayisi"].values()), m["eksik_deger_sayisi"]
    for r in _read("agera5_il_yillik.csv.gz"):
        assert 0.3 <= float(r["ruzgar_ort_ms"]) <= 8.0, r


def test_cds_ayrinti():
    from app.iklim_katmani import cds_ayrinti

    class Yanit:
        text = '{"title": "limit"}'

    class Hata(Exception):
        response = Yanit()

    assert "limit" in cds_ayrinti(Hata()) and cds_ayrinti(ValueError()) == ""
