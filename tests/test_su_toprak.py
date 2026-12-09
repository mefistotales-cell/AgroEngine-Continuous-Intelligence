import csv
import gzip
import json

from app import su_toprak as st

ILLER = {"Adana", "Şanlıurfa", "Hakkari"}


def row(**kw):
    r = {"il": "Adana", "yil": "sabit", "ay": "", "gosterge": "kil_0_5cm_yuzde", "deger": "31.2", "birim": "%",
         "kaynak_id": "soilgrids", "kaynak_turu": "model_tahmini", "yontem": "tek_hucre", "erisim_tarihi": "2026-12-09",
         "ham_dosya": "clay_0-5cm_mean.vrt", "sha256": "a" * 64, "lisans": "CC BY 4.0"}
    r.update(kw)
    return r


def write(path, rows):
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def setup(tmp_path, rows, extra_manifest=None):
    p = tmp_path / "soilgrids_il.csv.gz"
    write(p, rows)
    m = {"dosyalar": [{"dosya": p.name, "kaynak_id": "soilgrids", "erisim_tarihi": "2026-12-09", "lisans": "CC BY 4.0",
                       "robots": "files.isric.org robots.txt okundu, kısıtlama yok", "sha256": st.sha256_file(p)}]}
    m["dosyalar"] += extra_manifest or []
    (tmp_path / "manifest.json").write_text(json.dumps(m, ensure_ascii=False))
    return p


def test_config_locks_evidence_role_and_publish():
    cfg = st.load_config()
    assert cfg["publish_enabled"] is False
    assert cfg["kanit_rolu"]["g3_adayi"] is False and cfg["kanit_rolu"]["k1_sayilir"] is False
    k = {x["id"]: x for x in cfg["kaynaklar"]}
    assert k["aquastat"]["lisans"] == "CC BY-NC-SA 4.0" and "Ticari kullanım olmayacak" in k["aquastat"]["editor_karari"]["karar"]
    assert set(k["soilgrids"]["yontemler"]) == {"tek_hucre", "il_ortalamasi"}


def test_medas_names_are_the_key():
    iller = st.medas_illeri()
    assert len(iller) == 81 and {"Şanlıurfa", "Kırıkkale", "Hakkari", "Diyarbakır"} <= iller


def test_two_methods_are_one_record_and_counted_per_method():
    rows = [row(), row(yontem="il_ortalamasi", deger="28.7"), row(il="Şanlıurfa", deger="40.1")]
    r = st.say(rows, st.load_config(), ILLER)
    assert r["kayit"] == 2 and r["yontem_basina"] == {"il_ortalamasi": 1, "tek_hucre": 2}
    assert r["celiskili"] == [] and r["mukerrer_satir"] == 0 and r["il_kapsami"] == {"soilgrids": 2}


def test_duplicate_and_conflict():
    rows = [row(), row(), row(deger="35.0")]
    r = st.say(rows, st.load_config(), ILLER)
    assert r["kayit"] == 1 and r["mukerrer_satir"] == 1 and r["mukerrer_orani"] == round(1 / 3, 4)
    assert r["celiskili"] == [{"anahtar": ["soilgrids", "Adana", "su_toprak", "sabit", "kil_0_5cm_yuzde"],
                               "yontem": "tek_hucre", "degerler": [31.2, 35.0]}]


def test_empty_value_is_not_a_record_and_not_a_problem():
    r = st.say([row(deger="")], st.load_config(), ILLER)
    assert r["kayit"] == 0 and r["bos_deger"] == 1 and r["sorunlu_satir"] == 0


def test_country_level_and_monthly_period():
    aq = row(il="Türkiye", yil="2020", gosterge="sulanan_alan_ha", deger="5340000", birim="ha", kaynak_id="aquastat",
             kaynak_turu="kurumsal_derleme", yontem="resmi_tablo", lisans="CC BY-NC-SA 4.0")
    r = st.say([aq], st.load_config(), ILLER)
    assert r["kayit"] == 1 and r["il_kapsami"] == {"aquastat": 0}
    assert st.donem(row(yil="2021", ay="4")) == "2021-04" and st.donem(row()) == "sabit"


def test_row_problems():
    cfg = st.load_config()
    bad = [row(il="SANLIURFA"), row(yil="21"), row(lisans="CC BY"), row(yontem="resmi_tablo"), row(deger="yok"),
           row(erisim_tarihi="9.12.2026"), row(sha256="xyz"), row(kaynak_id="hwsd"), row(ham_dosya=""), row(ay="13", yil="2020")]
    r = st.say(bad, cfg, ILLER)
    assert r["kayit"] == 0 and r["sorunlu_satir"] == len(bad)
    text = json.dumps(r["sorunlar"], ensure_ascii=False)
    for s in ("MEDAS yazımında değil", "dört hane", "lisans kaynakla uyuşmuyor", "bu kaynakta beklenmiyor", "sayı değil",
              "YYYY-AA-GG", "64 haneli", "config/su_toprak.json'da yok", "eksik alan: ham_dosya", "ay 1–12"):
        assert s in text, s


def test_denetle_passes_on_clean_directory(tmp_path):
    setup(tmp_path, [row(), row(il="Hakkari", deger="22")])
    r = st.denetle(tmp_path, iller=ILLER)
    assert r["durum"] == "gecti" and r["kayit"] == 2 and r["manifest_sorunlari"] == []


def test_denetle_manifest_problems(tmp_path):
    p = setup(tmp_path, [row()], extra_manifest=[{"dosya": "aquastat.csv.gz", "kaynak_id": "aquastat"}])
    write(tmp_path / "fazla.csv.gz", [row()])
    p.write_bytes(p.read_bytes() + b"x")
    r = st.denetle(tmp_path, iller=ILLER)
    text = " ".join(r["manifest_sorunlari"])
    assert r["durum"] == "sorunlu"
    assert "SHA-256 uyuşmuyor" in text and "dizinde yok" in text and "manifestte yok" in text and "'robots' eksik" in text
    assert "BadGzipFile" in r["okunamayan"]["soilgrids_il.csv.gz"]


def test_missing_columns_reported(tmp_path):
    rows = [{k: v for k, v in row().items() if k != "lisans"}]
    setup(tmp_path, rows)
    r = st.denetle(tmp_path, iller=ILLER)
    assert r["eksik_sutun"] == {"soilgrids_il.csv.gz": ["lisans"]} and r["durum"] == "sorunlu"


def test_no_data_yet_and_cli(tmp_path, capsys):
    assert st.denetle(tmp_path, iller=ILLER)["durum"] == "veri_yok"
    assert st.main(["denetle", str(tmp_path)]) == 0
    setup(tmp_path, [row(il="Yok")])
    assert st.main(["denetle", str(tmp_path)]) == 1
    assert st.main([]) == 2
    capsys.readouterr()
