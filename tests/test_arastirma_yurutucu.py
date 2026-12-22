"""Araştırma yürütücüsü (V2 §15): 13 adım, motor ve adım yalıtımı, görev günlüğü, eksik veriyle tam hesap yok."""
import json
from datetime import datetime, timezone

import pytest

pytest.importorskip("duckdb")
from app import arastirma_yurutucu as ay  # noqa: E402

SORU = {"id": "deneme-misir", "soru": "Adana ve Mersin'de mısır maliyeti nasıl azaltılır?", "urunler": ["maize"],
        "iller": ["Adana", "Mersin"], "motorlar": ["iklim", "don", "toprak", "su", "uretim", "ekonomi", "pazar", "bilim",
                                                    "teknoloji"],
        "alternatifler": [{"ad": "damla sulama", "anahtar_kelimeler": ["drip"]}]}
SIMDI = datetime(2026, 12, 11, 6, 0, tzinfo=timezone.utc)


def test_real_data_run_has_13_logged_steps_and_no_full_calculation_without_data(tmp_path):
    k = ay.arastir(SORU, simdi=SIMDI)
    assert [a["no"] for a in k["adimlar"]] == list(range(1, 14))
    assert {a["adim"]: a["durum"] for a in k["adimlar"] if a["adim"] != "hazine"} == \
        {a: "tamam" for a in ay.ADIMLAR if a != "hazine"}
    assert k["gorev_id"].startswith("deneme-misir-20261211T060000Z-") and k["sure_ms"] >= 0
    assert all("sure_ms" in a and "motorlar" in a and "kaynaklar" in a for a in k["adimlar"])
    assert set(k["motor_gunlugu"]) == set(SORU["motorlar"])
    assert k["yayin"] is False and k["site_gorunur"] is False and k["ic_analiz"] is True
    ek = k["sonuc"]["ekonomi"]["sonuclar"]
    assert not ek["Adana/maize"]["hesaplandi"] and ek["Adana/maize"]["neden"]  # maliyet tam değil → marj yok
    ik = k["sonuc"]["motorlar"]["iklim"]["bulgu"]
    assert ik["Adana"]["yontem"] == "tek_hucre_il_agirlik_merkezi" and ik["Adana"]["chirps_tarim_yagis_normali_mm"]
    assert "temsil_uyarisi" in ik["Adana"]  # tek hücre yağışı tarım alanından %30'dan fazla sapıyor
    assert all("okunmadı" in (x["bulgu"] or "") for x in k["sonuc"]["motorlar"]["bilim"]["bulgu"]["kayitlar"])
    assert k["sonuc"]["bilim"]["sonuc"].startswith("kanıt değerlendirmesi yapılamaz")
    assert k["sonuc"]["alternatif"]["alternatifler"][0]["karsilastirma"].startswith("yapılmadı")
    assert k["sonuc"]["hafiza"]["yazildi"] is False
    assert k["sonuc"]["hazine"]["taranmadi"]
    out = ay.yaz(k, tmp_path / "o")
    assert {p.name for p in out.iterdir()} == {"kayit.json", "rapor.md", "yagis.svg", "hafiza_adaylari.json"}
    md = (out / "rapor.md").read_text(encoding="utf-8")
    assert "| 11 | Rapor ve grafik | bu belge |" in md and "tek hücredir" in md and "sha256" in md


def test_failing_engine_does_not_stop_others_or_dependent_steps():
    def bozuk(es, data):
        raise RuntimeError("bağlantı koptu")
    motor = dict(ay.MOTOR, toprak=bozuk)
    k = ay.arastir(SORU, motor=motor, simdi=SIMDI)
    g = {a["adim"]: a for a in k["adimlar"]}
    assert g["motorlar"]["durum"] == "kismi" and "toprak" in g["motorlar"]["hata"]
    assert k["motor_gunlugu"]["toprak"]["durum"] == "basarisiz" and k["motor_gunlugu"]["iklim"]["durum"] == "tamam"
    assert all(g[a]["durum"] == "tamam" for a in ("eksikler", "kaynaklar", "ekonomi", "belirsizlik", "hafiza"))
    assert any(e["neden"].startswith("motor çalışmadı: RuntimeError") for e in k["sonuc"]["eksikler"]["eksikler"])
    assert k["sonuc"]["belirsizlik"]["calismayan_motorlar"] == ["toprak"]


def test_invalid_question_fails_first_step_and_skips_dependents_with_log():
    k = ay.arastir(dict(SORU, urunler=["ejderha meyvesi"]), simdi=SIMDI)
    g = {a["adim"]: a for a in k["adimlar"]}
    assert g["cerceve"]["durum"] == "basarisiz" and "katalogda olmayan ürün" in g["cerceve"]["hata"]
    assert g["eslestir"]["durum"] == "atlandi" and g["motorlar"]["durum"] == "atlandi"
    assert g["belirsizlik"]["durum"] == "tamam"  # ön koşulsuz adım yine çalışır


def test_economics_computed_only_with_full_cost_yield_and_kg_price():
    def ekonomi(es, data):
        return {"bulgu": {"Adana": {"maize": {"tam": True, "toplam_aralik": [9000.0, 10000.0], "baslik": "tam"}}},
                "eksik": [], "kaynaklar": [], "uyari": []}

    def uretim(es, data):
        return {"bulgu": {"Adana": {"maize": {"son_yil": 2025, "uretim_ton": 1, "verim": [("Mısır", "1200", "Kg/Dekar")]}}},
                "eksik": [], "kaynaklar": [], "uyari": []}

    def pazar(es, data):
        f = {"madde": "Mısır", "birim": "TL/kg", "son_donem": "2026-11", "son_deger": 11.0, "son12_min": 10.0, "son12_max": 11.0,
             "son12_kayit_donem": ["2025-12", "2026-11"], "bir_yil_once": None}
        return {"bulgu": {}, "ulusal": {"maize": {"maize": f}}, "eksik": [], "kaynaklar": [], "uyari": []}
    soru = dict(SORU, iller=["Adana"], motorlar=["ekonomi", "uretim", "pazar"])
    k = ay.arastir(soru, motor=dict(ay.MOTOR, ekonomi=ekonomi, uretim=uretim, pazar=pazar), simdi=SIMDI)
    r = k["sonuc"]["ekonomi"]["sonuclar"]["Adana/maize"]
    assert r["hesaplandi"] and r["gelir_tl_da"] == [12000.0, 13200.0]
    assert r["brut_marj_tl_da"] == [2000.0, 4200.0] and r["basabas_fiyat_tl_kg"] == [7.5, 8.3333]
    assert r["duyarlilik_verim_eksi10_brut_marj"] == [800.0, 2880.0]
    assert r["fiyat_turu"] == "Türkiye geneli aylık üretici fiyatı (il fiyatı değil)" and r["fiyat_kaynagi"] == "TÜİK, Mısır"
    assert "TL/da (fiyat: Türkiye geneli aylık üretici fiyatı (il fiyatı değil)); başabaş" in k["rapor"]["markdown"]
    # fiyat TL/kg değilse hesap yok
    def pazar2(es, data):
        d = pazar(es, data)
        d["ulusal"]["maize"]["maize"]["birim"] = "TL/adet"
        return d
    k2 = ay.arastir(soru, motor=dict(ay.MOTOR, ekonomi=ekonomi, uretim=uretim, pazar=pazar2), simdi=SIMDI)
    assert k2["sonuc"]["ekonomi"]["sonuclar"]["Adana/maize"]["hesaplandi"] is False


def test_hazine_scan_and_existing_orchestrator_graph(tmp_path):
    import duckdb
    db = tmp_path / "research.duckdb"
    with duckdb.connect(str(db)) as c:
        c.execute("CREATE TABLE regional_statistics (product VARCHAR, province VARCHAR)")
        c.execute("INSERT INTO regional_statistics VALUES ('maize','Adana'), ('maize','Konya'), ('wheat','Adana')")
    k = ay.arastir(dict(SORU, motorlar=["bilim"]), hazine=[db], simdi=SIMDI)
    assert k["sonuc"]["hazine"]["sayimlar"] == {"research.regional_statistics": {"urun": 2, "urun_ve_il": 1}}
    g = ay.grafa_isle(str(tmp_path / "orch.sqlite"), "r1", k)
    # bulgu metni okunmamış kayıtlar kanıt değerlendirmesi sayılmaz: evidence "blocked", sonrası işlenmez
    assert g["islenen"] == [("coverage", "done"), ("source_discovery", "done"), ("research", "done"), ("evidence", "blocked")]
    from app import master_orchestrator as master
    st = master.report(str(tmp_path / "orch.sqlite"), "r1")["states"]
    assert st["evidence"] == "blocked" and st["publication"] == "pending"
    g2 = ay.grafa_isle(str(tmp_path / "orch2.sqlite"), "r2", ay.arastir(dict(SORU, motorlar=["bilim"]), simdi=SIMDI))
    assert g2["islenen"][1] == ("source_discovery", "blocked") and g2["islenmeyen"] == ["research", "evidence"]


def test_three_prototype_questions_run_all_steps_on_repo_data():
    """V2 §16: prototip soruları (üç özgün + dört SPB ürünü) yapılandırmadan çalışır; eksik veride koşullu sonuç, tam hesap yok."""
    sorular = {s["id"]: s for s in json.loads((ay.ROOT / "config" / "arastirma_sorulari.json").read_text(encoding="utf-8"))["sorular"]
               if s["id"].startswith("prototip-")}
    assert set(sorular) == {"prototip-a-cukurova-misir", "prototip-b-sut-ekonomisi", "prototip-c-cukurova-narenciye",
                            "prototip-d-ege-incir", "prototip-e-antep-fistigi", "prototip-f-kanatli", "prototip-g-su-urunleri"}
    sonuc = {i: ay.arastir(s, simdi=SIMDI) for i, s in sorular.items()}
    for i, k in sonuc.items():
        assert all(a["durum"] == "tamam" for a in k["adimlar"] if a["adim"] != "hazine"), (i, k["adimlar"])
        assert all(not v["hesaplandi"] for v in k["sonuc"]["ekonomi"]["sonuclar"].values())
    b = sonuc["prototip-b-sut-ekonomisi"]
    th = b["sonuc"]["motorlar"]["thi"]["bulgu"]
    assert th["il_sayisi"] == 81 and th["tepe_min"] <= th["tepe_medyan"] <= th["tepe_max"]
    assert "Eşik ve stres sınıfı verilmedi" in b["rapor"]["markdown"] and "| güncel |" in b["rapor"]["markdown"]
    assert "| tarihsel |" in b["rapor"]["markdown"]  # eski maliyet kalemi güncel gösterilmez
    assert any(e["neden"] == "bu konu için uzman motor ya da veri yok" for e in b["sonuc"]["eksikler"]["eksikler"])
    c = sonuc["prototip-c-cukurova-narenciye"]
    assert any("Çok yıllık ürün (citrus)" in u for u in c["sonuc"]["motorlar"]["ekonomi"]["uyari"])
    assert c["sonuc"]["motorlar"]["uretim"]["bulgu"]["Adana"]["citrus"]["uretim_ton"] > 0
    # SPB ürünleri (maliyet kataloğunda olmayan incir ve Antep fıstığı): SPB kaydı ve TÜİK madde fiyatı gelir, maliyet yok
    for i, il, u, madde in (("prototip-d-ege-incir", "Aydın", "fig", "Figs"),
                            ("prototip-e-antep-fistigi", "Gaziantep", "pistachio", "Pistachios")):
        mo = sonuc[i]["sonuc"]["motorlar"]
        assert mo["uretim"]["bulgu"][il][u]["spb"] and mo["ekonomi"]["spb"]
        assert [x["madde"] for x in mo["pazar"]["ulusal"][u].values()] == [madde]
        assert "maliyet kataloğunda yok" in sonuc[i]["sonuc"]["ekonomi"]["sonuclar"][f"{il}/{u}"]["neden"][0]
    f = sonuc["prototip-f-kanatli"]["sonuc"]["motorlar"]
    assert f["yem"]["bulgu"] == {} and f["yem"]["eksik"][0][1] == "poultry"  # geviş getiren yem senaryosu kanatlıya uygulanmaz
    assert f["hayvancilik"]["spb"]["Türkiye/poultry"]
    g = sonuc["prototip-g-su-urunleri"]["sonuc"]["motorlar"]
    assert len(g["pazar"]["ulusal"]["aquaculture"]) == 4 and g["hayvancilik"]["spb"]["Türkiye/aquaculture"]
    assert not [x for x in g["hayvancilik"]["spb"]["Türkiye/aquaculture"]
                if "avcılı" in ay._kucuk(" ".join(map(str, x["alanlar"].values())))]  # yetiştiricilik ≠ avcılık


def test_national_question_rejects_province_engines():
    k = ay.arastir(dict(SORU, iller=[], motorlar=["iklim", "bilim"]), simdi=SIMDI)
    assert k["adimlar"][0]["durum"] == "basarisiz" and "il verilmeden çalışmayan motor: ['iklim']" in k["adimlar"][0]["hata"]


def test_new_datasets_feed_existing_engines_era5land_soilgrids_250m_and_support(tmp_path):
    """Gece §3: ERA5-Land tarım ağırlıklı iklim, SoilGrids 250 m ek değişkenleri ve destek mevcut motorlara bağlı;
    destek maliyetten ayrı, koşullu destek toplanmaz."""
    k = ay.arastir(SORU, simdi=SIMDI)
    mo = k["sonuc"]["motorlar"]
    e5 = mo["iklim"]["bulgu"]["Mersin"]["era5land_tarim_agirlikli"]
    assert e5["donem"] == "2015-2025" and e5["yil_sayisi"] == 11 and e5["gun_tanimi"] == "UTC"
    # Mersin merkezi hücresi Toroslarda: tarım ağırlıklı seri daha sıcak ve daha az donlu
    assert e5["ort_sicaklik_c"] > mo["iklim"]["bulgu"]["Mersin"]["ort_sicaklik_c"]
    assert e5["don_gunu"] < mo["iklim"]["bulgu"]["Mersin"]["don_gunu"]
    assert not any("tarım alanı ağırlıklı sıcaklık" in e[3] for e in mo["iklim"]["eksik"])
    assert any("ERA5-Land" in s["ad"] for s in mo["iklim"]["kaynaklar"])
    tp = mo["toprak"]["bulgu"]["Adana"]
    assert {"ocs_0-30cm_250m", "wv0033_0-5cm_250m", "cfvo_0-5cm_250m"} <= set(tp)
    d = mo["ekonomi"]["bulgu"]["Adana"]["maize"]["destek"]
    assert d["uygulanir"] and d["yillar"][2025]["temel_tl_da"] > 0
    assert "planli_uretim" in d["yillar"][2025]["kosullu"]  # koşullu ayrı, temel desteğe eklenmez
    assert d["yillar"][2025]["temel_tl_da"] == 244.0  # mısır dane katsayı 1 × 244 TL (2025)
    assert mo["ekonomi"]["bulgu"]["Adana"]["maize"]["toplam_aralik"] is None  # destek maliyet toplamına girmez
    md = (ay.yaz(k, tmp_path / "o") / "rapor.md").read_text(encoding="utf-8")
    assert "## Destek (ayrı gelir kalemi" in md and "ERA5-Land, tarım alanı ağırlıklı" in md and "## Toprak" in md


def test_technology_engine_reads_cordis_title_matches_and_turkish_partners():
    r = ay.motor_teknoloji({"urunler": ["citrus"], "iller": []})
    c = r["bulgu"]["cordis"]
    assert c["baslikta_eslesen"] >= c["turkiye_ortakli"] >= 1
    assert all(p["id"] and p["baslik"] for p in c["turkiye_ortakli_projeler"])
    assert any("CORDIS" in k["ad"] and k["lisans"] == "CC BY 4.0" for k in r["kaynaklar"])
    assert any("kanıt değildir" in u for u in r["uyari"])


def test_water_engine_gives_dsi_tariff_only_as_national_range_not_cost(tmp_path):
    k = ay.arastir(SORU, simdi=SIMDI)
    su = k["sonuc"]["motorlar"]["su"]
    t = su["bulgu"]["Adana"]["dsi_sulama_ucreti_turkiye_araligi"]
    assert t["yil"] == 2026 and t["alan_tl_da"] == [149, 3428] and "ikincil" in t["dogrulama"]
    assert any("ürün ve sulama birliği bazında DSİ sulama ücreti yok" in e[3] for e in su["eksik"])
    assert k["sonuc"]["motorlar"]["ekonomi"]["bulgu"]["Adana"]["maize"]["toplam_aralik"] is None
    md = (ay.yaz(k, tmp_path / "o") / "rapor.md").read_text(encoding="utf-8")
    assert "DSİ sulama ücreti 2026 (Türkiye geneli" in md


def test_climate_engine_flags_provinces_where_era5land_rain_departs_from_chirps(tmp_path):
    soru = {**SORU, "id": "deneme-yagis", "iller": ["Iğdır", "Adana"], "motorlar": ["iklim"]}
    k = ay.arastir(soru, simdi=SIMDI)
    b = k["sonuc"]["motorlar"]["iklim"]["bulgu"]
    assert b["Iğdır"]["era5land_tarim_agirlikli"]["chirps_yagis_orani"]["oran"] > ay.YAGIS_ORAN_ARALIGI[1]
    assert "tek başına kullanılmamalı" in b["Iğdır"]["era5land_tarim_agirlikli"]["yagis_uyarisi"]
    assert "yagis_uyarisi" not in b["Adana"]["era5land_tarim_agirlikli"]
    assert b["Adana"]["era5land_tarim_agirlikli"]["chirps_yagis_orani"]["yil_sayisi"] == 11
    md = (ay.yaz(k, tmp_path / "o") / "rapor.md").read_text(encoding="utf-8")
    assert "**Iğdır**: ERA5-Land tarım ağırlıklı yağışı" in md


def _es(urunler, iller):
    return {"urunler": urunler, "iller": iller}


def test_water_engine_finds_guide_etc_for_crop_variants_maize():
    """Pilot hatası: motor 'mısır' arıyordu, rehber anahtarı 'mısır (dane)' / 'mısır (silajlık)' — yanlış 'ETc yok'."""
    r = ay.motor_su(_es(["maize"], ["Adana", "Mersin"]))
    assert r["bulgu"]["Adana"]["urun_etc_cesit_mm"]["maize"] == {"mısır (dane)": 628.0, "mısır (silajlık)": 358.0}
    assert r["bulgu"]["Mersin"]["urun_etc_mm"]["maize"] == 850.0  # birincil çeşit: dane
    assert not [e for e in r["eksik"] if e[1] == "maize"]


def test_water_engine_aquastat_prefers_official_value_and_flags_series_break():
    aq = ay.motor_su(_es(["maize"], ["Adana"]))["ulusal"]["aquastat"]
    alan = aq["Area equipped for irrigation: total [4313]"]
    assert alan["resmi"]["sembol"] == "A" and alan["resmi"]["yil"] == "2022" and alan["resmi"]["deger"] == 3564.0
    assert alan["son"]["sembol"] == "E" and "seri kırılması" in alan["uyari"]  # 2023 tahmini 1958 bin ha
    assert "uyari" not in aq["Agricultural water withdrawal [4250]"]


def test_spb_records_reach_production_and_economics_with_source_trace():
    es = _es(["citrus"], ["Adana", "Mersin"])
    ur = ay.motor_uretim(es)
    spb = ur["bulgu"]["Adana"]["citrus"]["spb"]
    por = [x for x in spb if x["deger_alani"] == "Üretim" and x["alanlar"]["Ürün"].startswith("Portakal [")]
    assert [(x["yil"], x["deger"]) for x in por] == [(2023, 631276.0)]
    assert all(x["kaynak"].startswith("turuncgil SPB, EK") and "PDF s." in x["kaynak"] and x["dogrulama"] for x in spb)
    assert any("TAGEM/TOB" in k["ad"] for k in ur["kaynaklar"])
    ek = ay.motor_ekonomi(es, hesap=lambda il, u: {})["spb"]
    assert ek and all(k.startswith("Türkiye/") or k.split("/")[0] in es["iller"] for k in ek)


def test_spb_term_match_is_word_start_and_uses_only_label_fields():
    kay, _ = ay._spb_kayitlar(_es(["dairy"], []), {"Hayvancılık maliyet", "Hayvan performans"}, {"Türkiye"})
    assert kay and all("süt" in ay._kucuk(" ".join(str(a.get(k, "")) for k in ay.SPB_ETIKET)) for _, _, a in kay)
    son = ay._spb_son(kay)
    assert len({(x["sayfa"], json.dumps(x["alanlar"], sort_keys=True), x["deger_alani"])
                for xs in son.values() for x in xs}) == sum(len(xs) for xs in son.values())  # anahtar başına tek (son) yıl


def test_hazine_scan_uses_whole_words_on_values_not_column_names(tmp_path):
    import duckdb
    yol = tmp_path / "h.duckdb"
    with duckdb.connect(str(yol)) as db:
        db.execute("CREATE TABLE t (hucre_sutun VARCHAR, not_ VARCHAR)")
        db.execute("INSERT INTO t VALUES ('Süt ineği', 'x'), ('a', 'sütun: Toplam'), ('b', 'çiğ süt fiyatı Adana')")
    k = ay.arastir({"id": "d-sut", "soru": "süt?", "urunler": ["dairy"], "iller": [], "motorlar": ["hayvancilik"]},
                   hazine=[yol], simdi=SIMDI)
    assert k["sonuc"]["hazine"]["sayimlar"] == {"h.t": {"urun": 2, "urun_ve_il": 0}}


def test_tree_crop_yield_gap_points_to_spb_area_and_tree_count_not_missing_source():
    k = ay.arastir({**SORU, "id": "d-narenciye", "urunler": ["citrus"], "motorlar": ["uretim", "ekonomi", "pazar"]},
                   simdi=SIMDI)
    m = k["sonuc"]["ekonomi"]["sonuclar"]["Adana/citrus"]
    assert not m["hesaplandi"] and "editör kararı" in m.get("brut_gelir_yok", "")


def test_memory_and_report_handle_province_with_only_spb_records():
    """Birleşik test (#365+#366): MEDAS kaydı olmayıp yalnız SPB kaydı olan il/ürün hafıza adımını düşürmemeli."""
    spb = [{"sayfa": "Üretim verim", "alanlar": {"Ürün": "Portakal [x]"}, "yil": 2023, "deger_alani": "Üretim",
            "deger": 10.0, "kaynak": "turuncgil SPB, EK 2.12, PDF s.1", "dogrulama": "d"}]
    ctx = {"sonuc": {"motorlar": {"uretim": {"bulgu": {"Hatay": {"citrus": {"spb": spb}}}}}}}
    h = ay.adim_hafiza(ctx)
    assert h["adaylar"] == [{"tur": "resmi_yayin", "il": "Hatay", "urun": "citrus", "yil": 2023,
                             "alanlar": {"Ürün": "Portakal [x]"}, "Üretim": 10.0, "kaynak": spb[0]["kaynak"],
                             "dogrulama": "d"}] and h["yazildi"] is False


def test_v7_pilot_sorulari_calisir():
    """V7 §25: yapılandırmadaki V7 pilot soruları (config/v7_gelistirme.json soru_id) tanımlı ve bütün adımlar tamamlanır."""
    tum = {s["id"]: s for s in json.loads((ay.ROOT / "config" / "arastirma_sorulari.json").read_text(encoding="utf-8"))["sorular"]}
    v7 = json.loads((ay.ROOT / "config" / "v7_gelistirme.json").read_text(encoding="utf-8"))
    istenen = {p["soru_id"] for p in v7["pilot_arastirmalar"] if p["soru_id"]}
    assert istenen <= set(tum)
    for i in sorted(x for x in istenen if x.startswith("v7-")):
        k = ay.arastir(tum[i], simdi=SIMDI)
        assert all(a["durum"] == "tamam" for a in k["adimlar"] if a["adim"] != "hazine"), (i, k["adimlar"])
        assert k["sonuc"]["eksikler"]["eksikler"], i  # eksik bilgi açıkça listelenir


def test_kalici_ogrenme_onceki_deneyimi_okur_sonra_yazar(tmp_path):
    """Kalıcı öğrenme: ilk koşu deneyimi yazar; ikinci koşu (yeni gorev_id) önceki deneyimi okur. Aynı veriyle
    tekrarlanan koşu yeni olay saymaz; kaçınılacak kaynak için en az iki ayrı olay gerekir."""
    from datetime import datetime, timedelta, timezone

    from app import arastirma_kuyrugu as kq
    soru = next(s for s in json.loads((ay.ROOT / "config/arastirma_sorulari.json").read_text(encoding="utf-8"))["sorular"]
                if s["id"] == "v7-yerli-yem")
    db = str(tmp_path / "kuyruk.sqlite3")
    t0 = datetime(2026, 12, 13, 9, tzinfo=timezone.utc)
    k1 = ay.arastir(soru, simdi=t0, kuyruk=db)
    assert k1["deneyim"] == {} and k1["deneyim_kaydi"]["yeni_kosu"] is True and "deneyim_hatasi" not in k1
    k2 = ay.arastir(soru, simdi=t0 + timedelta(days=1), kuyruk=db)
    eks = (k2["sonuc"]["eksikler"]["eksikler"])
    assert k2["deneyim"] and set(k2["deneyim"]) <= {kq._arg_kimligi(e) for e in eks}
    assert all("kacinilacak" in v and v["deneyim"] for v in k2["deneyim"].values())
    assert k2["deneyim_kaydi"]["yeni_kosu"] is True
    assert ay.arastir(soru, simdi=t0, kuyruk=db)["deneyim_kaydi"]["yeni_kosu"] is False  # aynı koşu ikinci kez yazılmaz


def test_ortak_ders_kaydi_bilim_motorunda_ve_kosu_kaydinda_uygulanir(tmp_path, monkeypatch):
    """Öğrenme motoru bağlantısı: etkin dersler (D01 dışlama, D02/D08 cümle sınıfı, D03 kanıt tanımı, e-posta maskesi)
    bilim motorunda uygulanır; aday dersler uygulanmaz, yalnız listelenir."""
    from app import tob_belge
    (tmp_path / "bilim").mkdir()
    giris = lambda t, d: {"payload": {"title": t, "doi": d, "finding": "künye: bulgu metni okunmadı", "year": 2024}}  # noqa: E731
    (tmp_path / "bilim" / "eksik_arastirma.json").write_text(json.dumps({"entries": [
        giris("Wheat yield under drip irrigation in Adana", "10.1/a"),
        giris("Wheat bran diet for cancer patients", "10.1/b")]}), encoding="utf-8")
    belge = {"koken": "k1", "kaynak": "https://x.gov.tr/a.pdf", "baslik": "Buğdayda sulama", "urunler": ["wheat"],
             "verim": [{"metin": "Damla sulamada verim kontrole göre %12 artarak 612 kg/da oldu (iletişim: a.b@ornek.org).",
                        "sayfa": 3},
                       {"metin": "Dünyada buğday üretimi küresel olarak artmaktadır.", "sayfa": 1}],
             "ekonomik": [{"metin": "Maliyet düştü.", "sayfa": 4}]}
    tumor = {**belge, "koken": "k2", "baslik": "Wheat and tumor growth", "verim": [], "ekonomik": []}
    monkeypatch.setattr(tob_belge, "kanitlar", lambda durum, urunler: {"belgeler": [belge, tumor], "bagimsiz_koken": 2})
    monkeypatch.setattr(ay, "TOB_DURUM", "x.sqlite3")
    m = ay.motor_bilim({"urunler": ["wheat"], "anahtar_kelimeler": []}, data=tmp_path)
    assert [k["doi"] for k in m["bulgu"]["kayitlar"]] == ["10.1/a"]
    assert {(d["terim"], d["kaynak"]) for d in m["bulgu"]["dislanan"]} == {("cancer", "eksik_arastirma"), ("tumor", "tob_tagem")}
    v = m["bulgu"]["tob_tagem"]["belgeler"][0]["verim"]
    assert [x["sinif"] for x in v] == ["bulgu", "arka plan"] and "a.b@ornek.org" not in v[0]["metin"]
    b = ay.adim_bilim({"sonuc": {"motorlar": {"bilim": {"durum": "tamam", **m}}}})
    assert b["ders"]["dislanan"] == 2 and b["ders"]["kanit_sayilan_alinti"] == 1
    assert b["ders"]["alinti_siniflari"] == {"bulgu": 1, "arka plan": 1, "nitel": 1}
    oz = ay.ders_ozeti()
    uygulanan = {d["id"] for d in oz["uygulanan"]}
    assert {"D01", "D02", "D03", "D08", "D11"} <= uygulanan and "D10" in oz["aday"] and "D10" not in uygulanan
    assert {"D04", "D06", "D09"} <= {d["id"] for d in oz["bu_yurutucude_yok"]}  # istemci, zamanlama, göreve özel dışlama


def test_kosu_kaydi_ders_ozetini_tasir():
    k = ay.arastir({**SORU, "motorlar": ["bilim"]}, simdi=SIMDI)
    assert k["dersler"]["kaynak"] == "config/arastirma_dersleri.json" and k["dersler"]["uygulanan"]
    assert "ders" in k["sonuc"]["bilim"] and "Ortak ders kaydı" in k["rapor"]["markdown"]


def test_bilim_motoru_hazinedeki_tam_metin_incelemesini_okur(tmp_path, monkeypatch):
    """Künye ile tam metin arasındaki boşluk: hazinede incelenmiş künye 'okunmadı' kalmaz; inceleme düzeyi, yöntem ve
    sonuç alıntısı (ders kaydıyla sınıflı) gelir. Lisansı alıntıya kapalı kayıt okunmuş sayılır, bulgusu kaynağında."""
    from app.comparison import science_fulltext as sf
    (tmp_path / "bilim").mkdir()
    giris = lambda t, d: {"payload": {"title": t, "doi": d, "finding": "künye: bulgu metni okunmadı", "year": 2024,  # noqa: E731
                                      "science_level": "B1"}}
    (tmp_path / "bilim" / "eksik_arastirma.json").write_text(json.dumps({"entries": [
        giris("Wheat yield under drip irrigation", "10.1/A"), giris("Wheat nitrogen rates", "10.1/b"),
        giris("Wheat sowing dates", "10.1/c")]}), encoding="utf-8")
    arsiv = tmp_path / "research.duckdb"
    arsiv.write_bytes(b"")
    hazine = [{"doi": "10.1/a", "science_level": "B3", "b4_candidate": False, "license": "cc-by", "quotes_withheld": None,
               "design": [{"text": "A randomized complete block design was used.", "anchor": "sec2", "label": "tesadüf blokları"}],
               "sample": [], "control": [], "limitations": [], "level_reason": "yöntem okundu", "source_url": "https://x/a",
               "results": [{"text": "Drip irrigation increased wheat yield by 18% compared with furrow (612 kg/da).",
                            "anchor": "sec3", "match": "tabloyla eşleşti"}]},
              {"doi": "10.1/b", "science_level": "B2", "b4_candidate": False, "license": "cc by-nd",
               "quotes_withheld": "lisans 'cc by-nd' yeniden dağıtıma kapalı", "design": [], "sample": [], "control": [],
               "limitations": [], "results": [], "level_reason": "özet okundu", "source_url": "https://x/b"}]
    monkeypatch.setattr(sf, "bulgular", lambda a, min_level="B2": hazine)
    monkeypatch.setattr(ay, "KANIT_ARSIVI", (str(arsiv),))
    m = ay.motor_bilim({"urunler": ["wheat"], "anahtar_kelimeler": []}, data=tmp_path)
    k = {x["doi"]: x for x in m["bulgu"]["kayitlar"]}
    assert k["10.1/A"]["duzey"] == "B3" and k["10.1/A"]["bulgu"].startswith("Drip irrigation increased")
    assert k["10.1/A"]["kanit"]["sonuclar"][0]["sinif"] == "bulgu" and k["10.1/A"]["kanit"]["tasarim"][0]["etiket"] == "tesadüf blokları"
    assert "lisans alıntıya kapalı" in k["10.1/b"]["bulgu"] and k["10.1/c"]["bulgu"].startswith("künye")
    assert any(x["tur"] == "bilimsel_tam_metin" for x in m["kaynaklar"])
    b = ay.adim_bilim({"sonuc": {"motorlar": {"bilim": {"durum": "tamam", **m}}}})
    assert b["bulgu_metni_okunmamis"] == 1 and b["tam_metin"]["incelenen"] == 2 and b["tam_metin"]["bulgu_cumlesi_olan"] == 1
    assert b["tam_metin"]["alinti_lisansla_kapali"] == 1 and b["tam_metin"]["tabloyla_eslesen_sonuc"] == 1


def test_derin_arastirma_arsivi_bilim_motoruna_verir(tmp_path):
    from app import derin_arastirma as da
    alinan = {}

    class Y:
        @staticmethod
        def arastir(soru, simdi=None, **k):
            alinan.update(k)
            return {"adimlar": [], "sonuc": {}}

        @staticmethod
        def yaz(k, out):
            pass
    gun = next(g for g, v in da.plan().items() if any(x != da.DENETIM for x in v))
    da.calistir(tmp_path, gun, arsiv="/arsiv/research.duckdb", yurutucu=Y)
    assert alinan.get("kanit_arsivi") == ["/arsiv/research.duckdb"]
