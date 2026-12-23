"""24 saatlik birlikte izleme: denetim, veri tutarlılığı ve panel kuyruğu; olağan döngü durmadan (ağ ve model yok)."""
from datetime import datetime, timedelta
import json

import pytest

from app import gun_izleme as g

T0 = datetime(2026, 12, 24, 12)
ad = lambda saat: (T0 - timedelta(hours=saat)).strftime("%Y%m%dT%H%M%SZ")
IYI = {"dusen": [], "aday": 5, "yazi": 3, "gecmedi": 2, "yazi_hata": 0, "yargi": 20, "yargi_hata": False, "sinav": "geçti", "bilgi": 100, "ikinci_sayim": 100, "bekleyen": 35}


def _gun(son=26, **degis):
    """İki saatte bir döngü; degis: {"s6": {...}} altı saat önceki döngüyü değiştirir."""
    return {ad(s): {**IYI, "bekleyen": 35 + s, **degis.get(f"s{s}", {})} for s in range(0, son + 1, 2)}


def test_dolu_ve_sorunsuz_gun_gecer():
    r = g.degerlendir(_gun(), T0)
    assert (r["durum"], r["dongu"], r["izlenen_saat"], r["en_uzun_ara_saat"], r["sorunlar"]) == ("geçti", 12, 24, 2, [])
    assert r["denetim"] == {"aday": 60, "gecen": 36, "gecmeyen": 24, "hata": 0, "yargica_sorulan": 240}
    assert r["panel"] == {"okunan": 12, "ilk": 57, "son": 35, "en_cok": 57} and r["veri"] == {"olculen": 12, "tutmayan": 0, "bilgi": 100}


def test_24_saat_dolmadan_gecti_denmez():
    r = g.degerlendir(_gun(20), T0)
    assert (r["durum"], r["izlenen_saat"], r["sorunlar"]) == ("sürüyor", 20, [])
    assert g.degerlendir(_gun(24), T0)["durum"] == "geçti" and g.degerlendir({}, T0)["durum"] == "sürüyor"


@pytest.mark.parametrize("degis,beklenen", [
    ({"dusen": ["yazi_masasi"]}, "1 döngüde adım düştü: Yazı masası."), ({"yargi_hata": True}, "Hafıza yargıcı 1 döngüde çalışamadı."),
    ({"ikinci_sayim": 108}, "Bilgi sayısı 1 döngüde iki sayımda tutmadı (son fark 8 kayıt)."), ({"bilgi": None}, "Bilgi sayısı 1 döngüde ölçülemedi."),
    ({"sinav": "kaldı: konu kapısı"}, "Bilgi süzgeci 1 döngüde sınavdan kaldı.")])
def test_tek_bozuk_dongu_gunu_dusurur(degis, beklenen):
    r = g.degerlendir(_gun(s6=degis), T0)
    assert r["durum"] == "kaldı" and r["sorunlar"] == [beklenen]


def test_butun_gun_suren_eksik_gorunur():
    hep = lambda **d: {ts: {**s, **d} for ts, s in _gun().items()}
    assert g.degerlendir(hep(bekleyen=None), T0)["sorunlar"] == ["Panel kuyruğu hiç okunamadı."]
    assert g.degerlendir(hep(yazi=0, gecmedi=0), T0)["sorunlar"] == ["Yazı denetimi hiç sonuç vermedi (60 aday)."]
    assert g.degerlendir(hep(aday=None, yazi=None, gecmedi=None), T0)["sorunlar"] == ["Yazı masasının sonucu okunamadı."]
    bosluk = {ts: s for ts, s in _gun().items() if ts not in {ad(6), ad(8), ad(10)}}
    assert g.degerlendir(bosluk, T0)["sorunlar"] == ["İki döngü arasında 8 saat boşluk var."]


def _kosu(kok, ts, adimlar="ok a", bitti=True, **bilgi):
    k = kok / "runs" / ts
    (k / "pilot-output").mkdir(parents=True, exist_ok=True)
    (k / "steps.txt").write_text(adimlar + "\n", encoding="utf-8")
    (k / "pilot-output" / "yazi-masasi.json").write_text(json.dumps({"aday": 5, "yazi": 3, "denetimden_gecmedi": 2, "hata": 0}), encoding="utf-8")
    (k / "pilot-output" / "bilgi-bekcisi.json").write_text(json.dumps({"sinav": "geçti", "yargic": {"sorulan": 20, **bilgi}, "olcum": {"bilgi": 100, "ikinci_sayim": 100}}), encoding="utf-8")
    if bitti:
        (k / "pilot-output" / "motor-bekcisi.json").write_text("{}", encoding="utf-8")
    return k


def test_satirlar_kosu_klasoru_silinse_de_kalir_sonradan_dusen_adim_gorulur(tmp_path):
    yol = tmp_path / "gun.json"
    once = _kosu(tmp_path, ad(2), bitti=False, hata="sağlayıcı yok")
    assert g.guncelle(yol, once, tmp_path / "runs", 40)[ad(2)] == {**IYI, "yargi_hata": True, "bekleyen": 40}
    _kosu(tmp_path, ad(2), "ok a\nFAIL motor_bekcisi")
    _kosu(tmp_path, ad(1), bitti=False)  # yarıda kalan koşu sayılmaz
    kayit = g.guncelle(yol, _kosu(tmp_path, ad(0), bitti=False), tmp_path / "runs", 38)
    assert set(kayit) == {ad(2), ad(0)} and kayit[ad(2)]["dusen"] == ["motor_bekcisi"] and kayit[ad(2)]["bekleyen"] == 40
    assert set(g.guncelle(yol, _kosu(tmp_path / "x", ad(-2)), tmp_path / "yok", 38)) == {ad(2), ad(0), ad(-2)}
    assert set(g.guncelle(yol, _kosu(tmp_path / "x", ad(-24 * 31)), None, 38)) == {ad(-24 * 31)}, "30 günden eski satır düşer"
    yol.write_text("bozuk", encoding="utf-8")
    assert set(g.guncelle(yol, tmp_path / "x" / "runs" / ad(-2))) == {ad(-2)}
