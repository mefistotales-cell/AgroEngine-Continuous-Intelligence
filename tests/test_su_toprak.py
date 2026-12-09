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


def test_source_estimates_are_kept_but_not_counted():
    aq = dict(il="Türkiye", yil="2020", gosterge="Total renewable water resources [4188]", birim="10^9 m3/year",
              kaynak_id="aquastat", kaynak_turu="kurumsal_derleme", yontem="resmi_tablo", lisans="CC BY-NC-SA 4.0")
    rows = [row(**aq, deger="211.6", kaynak_sembol="A"), row(**dict(aq, yil="2021"), deger="211.6", kaynak_sembol="E"),
            row(**dict(aq, yil="2022"), deger="211.6", kaynak_sembol="I"), row(**dict(aq, yil="2023"), deger="1", kaynak_sembol="X")]
    r = st.say(rows, st.load_config(), ILLER)
    assert r["kayit"] == 2 and r["kaynak_tahmini_sayilmadi"] == {"aquastat:E": 1, "aquastat:I": 1}


def _paket(tmp_path):
    p = tmp_path / "paket"
    (p / "cikti").mkdir(parents=True)
    (p / "ham/aquastat").mkdir(parents=True)
    sg = [{k: v for k, v in row(yil="", kaynak_id="isric-soilgrids-v2.0-1000m").items()}]
    for ad, rows in [("su_toprak_il.csv", sg), ("il_eslestirme.csv", [{"plaka": "1", "medas_il": "Adana"}]),
                     ("soilgrids_tek_hucre_noktalari.csv", [{"il": "Adana"}]), ("soilgrids_il_ici_bos_hucreler.csv", [{"il": "Adana"}]),
                     ("ham_dosyalar_sha256.csv", [{"ham_dosya": "x", "sha256": "a" * 64}])]:
        with open(p / "cikti" / ad, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    hdr = ["Country", "IsAggregate", "Variable", "VariableCode", "Year", "Value", "Unit", "UnitDescription", "Symbol", "SymbolDescription"]
    data = [["Türkiye", "false", "Ratio between rainfed and irrigated yields", "4559", "2015", "0.512345678", "", "No Measure", "E", "Estimate"],
            ["Türkiye", "false", "Total renewable water resources", "4188", "2020", "211.6", "10^9 m3/year", "", "A", "Official"]]
    with open(p / st.AQUASTAT_HAM, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        w.writerows(data)
    return p


def test_ice_al_converts_without_touching_values(tmp_path):
    hedef = tmp_path / "su_toprak"
    out = st.ice_al(_paket(tmp_path), hedef, st.ROBOTS)
    assert out["soilgrids_satir"] == 1 and out["aquastat_satir"] == 2
    sg = st.read_rows(hedef / st.SOILGRIDS_DOSYA)
    assert sg[0]["kaynak_id"] == "soilgrids" and sg[0]["yil"] == "sabit" and sg[0]["deger"] == "31.2"
    aq = st.read_rows(hedef / st.AQUASTAT_DOSYA)
    oran = next(x for x in aq if x["gosterge"].startswith("Ratio"))
    assert oran["deger"] == "0.512345678" and oran["birim"] == "birimsiz" and oran["il"] == "Türkiye" and oran["kaynak_sembol"] == "E"
    r = st.denetle(hedef, iller=ILLER)
    assert r["durum"] == "gecti" and r["kayit"] == 2 and r["kaynak_tahmini_sayilmadi"] == {"aquastat:E": 1}
    once = st.sha256_file(hedef / st.AQUASTAT_DOSYA)
    st.ice_al(_paket(tmp_path / "b"), hedef, st.ROBOTS)
    assert st.sha256_file(hedef / st.AQUASTAT_DOSYA) == once  # aynı girdi, aynı bayt


def test_repository_data_passes_audit():
    """Depodaki gerçek veri (9 Aralık 2026): SoilGrids 81 il; AQUASTAT Türkiye (E ve I sayılmaz); TÜİK Su ve Atıksu
    81 il × 48 gösterge × 2020/2022/2024, Türkiye geneli 1994–2024; TÜİK 2001 Genel Tarım Sayımı sulama tabloları."""
    r = st.denetle()
    assert r["durum"] == "gecti" and r["gelen_satir"] == 39458 and r["sorunlu_satir"] == 0
    assert r["kayit"] == 30446 and r["kaynak_basina"] == {"aquastat": 2418, "dsi": 11681, "soilgrids": 1944, "tuik": 14403}
    assert r["il_kapsami"] == {"soilgrids": 81, "aquastat": 0, "tuik": 81, "dsi": 81} and r["bos_deger"] == 3445
    assert r["kaynak_tahmini_sayilmadi"] == {"aquastat:E": 2280, "aquastat:I": 1451}
    assert r["mukerrer_satir"] == 0 and r["celiskili"] == []


def test_irrigation_tables_are_2001_census():
    """Sulama XLS'lerinde yıl yok; Türkiye satırı FAO 2001 sayım notuyla birebir olduğu için yıl 2001."""
    m = json.loads((st.DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
    s = next(d for d in m["dosyalar"] if d["dosya"] == st.SULAMA_DOSYA)
    assert s["satir"] == 81 * 23 and s["ortak_sutun_uyusmayan"] == [] and "FAO" in s["yil_dogrulama"]
    rows = st.read_rows(st.DATA_DIR / s["dosya"])
    assert {r["yil"] for r in rows} == {"2001"} and len({r["il"] for r in rows}) == 81 and "Afyonkarahisar" in {r["il"] for r in rows}
    assert st.SULAMA_TURKIYE_FAO == {"Toplam işletme sayısı": 3022127, "Sulama yapan işletme sayısı": 1295676}


def test_tuik_browser_csv(tmp_path):
    d = tmp_path / "ham/tuik"
    d.mkdir(parents=True)
    hdr = "SU_MIKTAR;Su Miktarı (4);SU_KAYNAK_TUR;Su Kaynak Türü (_T);ALICI_ORTAM;Alıcı Ortam (_Z);REF_AREA;Coğrafi Kapsam (TR);UNIT_MEASURE;Ölçü Birimi (BM3);Zaman (TIME_PERIOD);Gözlem Değeri;GOZLEM_DURUMU;Gözlem Durumu;GIZLILIK;Gizlilik Durumu"
    lines = [hdr,
             "4;Çekilen Su;_T;Toplam;_Z;-;TR;Türkiye;BM3;Bin Metreküp;2024;7467879,733;;;;",
             "4;Çekilen Su;_T;Toplam;_Z;-;TR621;Şanlıurfa;BM3;Bin Metreküp;2024;1161020,209;;;;",
             "4;Çekilen Su;_T;Toplam;_Z;-;TRC2;Güneydoğu;BM3;Bin Metreküp;2024;5;;;;",
             "4;Çekilen Su;_T;Toplam;_Z;-;TR100;HAKKARİ;BM3;Bin Metreküp;2024;-;;;;"]
    (d / "X (İllere göre) (TR,DF_SU_ATIKSU_DENEME_V1,1.0).csv").write_text("\ufeff" + "\n".join(lines), encoding="utf-8")
    rows, dusen = st.tuik_satirlari(tmp_path, ILLER)
    assert [(r["il"], r["deger"]) for r in rows] == [("Şanlıurfa", "1161020.209"), ("Hakkari", "")]
    assert rows[0]["gosterge"] == "Çekilen Su | Toplam [TR,DF_SU_ATIKSU_DENEME_V1]" and rows[0]["birim"] == "Bin Metreküp"
    assert dusen["Türkiye toplamı (il tablosu)"] == 1 and sum(dusen.values()) == 2
    # aynı akışın ALLYEARS dosyası gelince tek yıllık dosya atlanır; ulusal tabloda Türkiye satırı kalır
    (d / "ALLYEARS_X (İllere göre) (TR,DF_SU_ATIKSU_DENEME_V1,1.0).csv").write_text("\ufeff" + "\n".join(lines[:3]), encoding="utf-8")
    (d / "ulusal").mkdir()
    (d / "ulusal/Y (TR,DF_SU_ATIKSU_ULUSAL_V1,1.0).csv").write_text("\ufeff" + "\n".join(lines[:2]), encoding="utf-8")
    rows, dusen = st.tuik_satirlari(tmp_path, ILLER)
    assert [(r["il"], r["deger"]) for r in rows] == [("Şanlıurfa", "1161020.209"), ("Türkiye", "7467879.733")]
    assert rows[0]["ham_dosya"].startswith("ham/tuik/ALLYEARS_") and rows[1]["ham_dosya"].startswith("ham/tuik/ulusal/")
    assert dusen["tek yıllık dosya atlandı (ALLYEARS var): TR,DF_SU_ATIKSU_DENEME_V1"] == 1


def test_dsi_2024_set():
    """DSİ 2024 seti: il tabloları 81 il; 2.5, 3.1, 5.1'de il toplamı Türkiye satırına eşit (içe almada denetlenir);
    2.14 bölge düzeyi (il değil); 2.4'teki 4 bozuk hücre düzeltilmeden boş, ham metni saklı."""
    from collections import Counter
    rows = st.read_rows(st.DATA_DIR / st.DSI_DOSYA)
    tablo = Counter(r["gosterge"].split("[DSİ tablo ")[1].rstrip("]") for r in rows)
    assert tablo == {"4.8": 6990, "2.5": 2916, "3.1": 1944, "5.1": 1377, "2.4": 588, "2.13": 486, "2.14": 260, "2.3": 200, "2.2": 48}
    for t in ("2.5", "2.13", "3.1", "5.1"):
        assert len({r["il"] for r in rows if r["gosterge"].endswith(f"tablo {t}]")}) == 81, t
    assert len({r["il"] for r in rows if r["gosterge"].endswith("tablo 4.8]")}) == 75  # izlenen baraj kaynakta 75 ilde
    assert all(st.DSI_BOLGE.match(r["il"]) for r in rows if r["gosterge"].endswith("tablo 2.14]"))
    assert {r["il"] for r in rows if r["gosterge"].endswith(("tablo 2.2]", "tablo 2.3]", "tablo 2.4]"))} == {"Türkiye"}
    bozuk = [r for r in rows if r["kaynak_ham_deger"]]
    assert sorted(r["kaynak_ham_deger"] for r in bozuk) == ["1,076,0", "1.245.3", "1.441.7", "4.325.8"]
    assert sorted(r["deger"] for r in bozuk) == ["1076.0", "1245.3", "1441.7", "4325.8"]
    assert all(r["yil"] == "2018" and r["duzeltme"].startswith("editör onaylı") for r in bozuk)
    assert st.DSI_DUZELTME and len(st.DSI_DUZELTME) == 4
    m = json.loads((st.DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
    d = next(x for x in m["dosyalar"] if x["dosya"] == st.DSI_DOSYA)
    assert set(d["toplam_denetimi"]) == {"2.5", "3.1", "5.1", "2.4 düzeltme"}
    toplam = Counter()
    for r in rows:
        if r["gosterge"].endswith("tablo 3.1]") and r["deger"]:
            toplam[(r["yil"], r["birim"])] += float(r["deger"])
    assert toplam[("2013", "ha")] == 1567910 and toplam[("2024", "adet")] == 11064


def test_dsi_region_mapping_helper():
    rows = st.read_rows(st.DATA_DIR / "ek/dsi_214_il_bolge_eslesmesi.csv.gz")
    assert len(rows) == 81 and {r["il"] for r in rows} == st.medas_illeri()
    assert next(r for r in rows if r["il"] == "Adana")["dsi_bolge_no"] == "6"
