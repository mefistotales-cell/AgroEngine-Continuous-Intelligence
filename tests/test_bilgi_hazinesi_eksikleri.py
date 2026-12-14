"""Merkezi eksik envanteri: tekil kimlik, geçerli bağlar, sonuçsuz saha talepleri, tekrar yok."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "config" / "bilgi_hazinesi_eksikleri.json").read_text(encoding="utf-8"))
EKSIKLER = [e for h in DATA["hazineler"] for e in h["eksikler"]]


def test_yayin_kapali():
    assert DATA["publish_enabled"] is False


def test_eksik_kimlikleri_tekil():
    ids = [e["id"] for e in EKSIKLER]
    assert len(ids) == len(set(ids))


def test_hazine_kimlikleri_tekil_ve_oncelik_sirasinda():
    ids = [h["id"] for h in DATA["hazineler"]]
    assert len(ids) == len(set(ids))
    sirali = [x for v in DATA["oncelik_sirasi"].values() for x in v]
    assert sorted(ids) == sorted(sirali)
    for h in DATA["hazineler"]:
        assert h["id"] in DATA["oncelik_sirasi"][h["oncelik"]]


def test_p0_ekonomi():
    assert DATA["oncelik_sirasi"]["P0"] == ["ekonomi"]


def test_saha_talepleri_sonuc_uretmez_ve_bagli_eksik_var():
    ids = {e["id"] for e in EKSIKLER}
    for s in DATA["saha_kanit_talepleri"]:
        assert s["sonuc"] is None and s["gerceklesen_deneme"] is None
        assert set(s["bagli_eksik"]) <= ids, s["id"]


def test_mevcut_yolu_depoda_var():
    """Mevcut kapsam yolları depoda gerçekten bulunmalı (data dalı ve dal adları hariç)."""
    for h in DATA["hazineler"]:
        for m in h["mevcut"]:
            for parca in m["yer"].split(","):
                yol = parca.strip().split(" ")[0]
                if not yol or "/" not in yol or yol.startswith(("archive/", "ai/")):
                    continue
                assert list(ROOT.glob(yol)), (h["id"], yol)


def test_tekrar_yasagi_260_283_atlandi():
    iklim = next(h for h in DATA["hazineler"] if h["id"] == "iklim")
    metin = " ".join(iklim["atlanan_tekrarlar"])
    assert "#260" in metin and "#283" in metin
    assert not any("ERA5-Land saatlik" in e["konu"] or "SPI" in e["konu"] for e in iklim["eksikler"])


def test_veri_standardi_alanlari_tam():
    alanlar = {a["alan"] for a in DATA["veri_standardi"]["alanlar"]}
    for gerekli in ("benzersiz kayıt kimliği", "kaynak URL veya DOI", "lisans ve erişim koşulları",
                    "kanıt düzeyi", "doğrulama durumu", "sürüm ve SHA-256"):
        assert gerekli in alanlar


def test_sonuc_gerceklesen_deneme_olmadan_girilemez():
    """Pilot tasarımı gerçekleşmiş saha denemesi gibi kaydedilemez: sonuç ancak yer, tarih ve kaynaklı deneme kaydıyla."""
    import copy
    jsonschema = __import__("pytest").importorskip("jsonschema")
    schema = json.loads((ROOT / "config" / "schemas" / "bilgi_hazinesi_eksikleri.schema.json").read_text(encoding="utf-8"))
    x = copy.deepcopy(DATA)
    s = x["saha_kanit_talepleri"][0]
    s["durum"], s["sonuc"] = "deneme_tamamlandi", {"verim": "+%20"}
    with __import__("pytest").raises(jsonschema.ValidationError):
        jsonschema.validate(x, schema)
    s["gerceklesen_deneme"] = {"yer": "Adana", "tarih": "2027-09", "kaynak": "https://example.org/rapor"}
    jsonschema.validate(x, schema)


# --- Tanımlı yeni maddeler (14 Aralık 2026): havada tanımsız bilgi bırakılmaz -----------------------------------------
YENI = {"pat-01", "pat-02", "pat-03", "ces-01", "ces-02", "tek-08"}
TANIM_ALANLARI = ("tanim", "gundem_alani", "beklenen_veri", "kapanis_olcutu", "kuyruk_konusu", "erisim", "erisim_notu")


def _hazine_of(eksik_id):
    return next(h for h in DATA["hazineler"] if any(e["id"] == eksik_id for e in h["eksikler"]))


def test_yeni_maddeler_var_ve_tam_tanimli():
    by_id = {e["id"]: e for e in EKSIKLER}
    assert YENI <= set(by_id)
    for i in YENI:
        for alan in TANIM_ALANLARI:
            assert str(by_id[i].get(alan, "")).strip(), (i, alan)
        assert by_id[i]["durum"] == "baslanmadi"  # kanıt yok: ilerleme yazılmaz


def test_yeni_maddelerin_alani_ve_kuyruk_konusu_gundemle_tutarli():
    from app import arastirma_gundemi as g
    cfg = g.yukle()
    programlar = {p["id"] for p in cfg["programlar"]}
    by_id = {e["id"]: e for e in EKSIKLER}
    for i in YENI:
        e, h = by_id[i], _hazine_of(i)
        assert e["kuyruk_konusu"] == h["id"] or i == "tek-08" and e["kuyruk_konusu"] == "teknoloji", i
        s = g.siniflandir(h["id"], e["konu"], cfg)
        assert (s["alan"] or "diger") == e["gundem_alani"], (i, s)
        if "program" in e:
            assert e["program"] in programlar and s["program"] == e["program"], i


def test_patent_alani_kuyruk_konusu_aldi():
    from app import arastirma_gundemi as g
    a = g.alan_bul("patent")
    assert a and a["id"] == "patent_arge" and a["agirlik_yuzde"] == 15


def test_patent_maddeleri_kanit_ve_hukuki_iddia_sinirlari():
    by_id = {e["id"]: e for e in EKSIKLER}
    assert "çalışan teknoloji" in by_id["pat-01"]["tanim"] and "ticari başarı kanıtı sayılmaz" in by_id["pat-01"]["tanim"]
    assert "hukuki iddia üretmez" in by_id["pat-02"]["tanim"]
    assert "Motor tek başına" in by_id["pat-01"]["kapanis_olcutu"]
    for alan in ("yayın numarası", "aile", "başvuru tarihi", "ülke", "başvuru sahibi", "IPC/CPC"):
        assert alan in by_id["pat-01"]["beklenen_veri"], alan


def test_cesit_maddeleri_erisim_kapali_ve_izne_bagli():
    by_id = {e["id"]: e for e in EKSIKLER}
    assert by_id["ces-01"]["erisim"] == "izin_bekleniyor" and "robots" in by_id["ces-01"]["erisim_notu"]
    assert by_id["ces-02"]["erisim"] == "izin_bekleniyor"
    assert "NVT" in by_id["ces-02"]["sonraki_adim"]


def test_tanimli_madde_tanimsiz_alanla_gelirse_sema_reddeder():
    import jsonschema
    schema = json.loads((ROOT / "config" / "schemas" / "bilgi_hazinesi_eksikleri.schema.json").read_text(encoding="utf-8"))
    bozuk = json.loads(json.dumps(DATA))
    h = next(h for h in bozuk["hazineler"] if h["id"] == "patent")
    del h["eksikler"][0]["kapanis_olcutu"]
    try:
        jsonschema.validate(bozuk, schema)
    except jsonschema.ValidationError as e:
        assert "kapanis_olcutu" in e.message
    else:
        raise AssertionError("kapanis_olcutu eksik olduğu hâlde şema geçti")


def test_kuyruga_tanim_ve_kapanis_olcutu_tasinir():
    from app import arastirma_kuyrugu as k
    from app import knowledge
    g = {x["id"]: x for x in knowledge.queue()}
    assert g["pat-01"]["kapanis_olcutu"] and g["pat-01"]["gundem_alani"] == "patent_arge"
    gorev = {x["gorev_id"]: x for x in k.envanter_gorevleri(list(g.values()))}
    assert gorev["eks-pat-01"]["basari_olcutu"] == g["pat-01"]["kapanis_olcutu"]
    assert "tanım:" in gorev["eks-pat-01"]["gerekce"]
    assert gorev["eks-eko-01"]["basari_olcutu"].startswith("Kanıt sınıfı")  # eski maddeler değişmedi


def test_yeni_maddeler_mevcut_kimlikleri_cogaltmaz():
    konular = [e["konu"].casefold() for e in EKSIKLER if e["id"] not in YENI]
    for i in YENI:
        yeni = next(e["konu"].casefold() for e in EKSIKLER if e["id"] == i)
        assert yeni not in konular
    assert "pat-01" in next(e for e in EKSIKLER if e["id"] == "tek-03")["not"]
