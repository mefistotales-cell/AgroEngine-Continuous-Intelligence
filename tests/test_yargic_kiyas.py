"""Hafıza yargıcı ölçümü (scripts/yargic_kiyas.py): yargıcın kendi yönergesi ve cevap denetimiyle sorar, haksız reddi ve yakalananı ayrı sayar."""
import json

from app import bilgi_bekcisi
from scripts import yargic_kiyas as y


def _is(no, dogru, soru="bulgu"):
    return {"id": f"b{no}", "soru": soru, "dogru": dogru, "etiket": "bulgu" if dogru else "genel", "title": f"Yayın {no}", "finding": f"Cümle {no}"}


def _rota(hayir, istekler=None):
    def rota(yuk, system, validate):
        if istekler is not None:
            istekler.append((yuk, system))
        metin = json.dumps({"cevaplar": [{"no": x["no"], "bulgu": x["cumle"] not in hayir, "tarim": True} for x in yuk["yayinlar"]]})
        assert validate(metin)
        return metin
    return rota


def _satirlar(capsys):
    return [json.loads(x[len(y.SATIR):]) for x in capsys.readouterr().out.splitlines() if x.startswith(y.SATIR)]


def test_yargicin_yonergesiyle_sorar_cift_yalniz_ikisi_de_hayir_derse_reddeder(capsys):
    istek = []
    y.olc([_is(1, True), _is(2, False), _is(3, True)], {"deepseek": _rota({"Cümle 2"}, istek), "deepseek_ikinci": _rota({"Cümle 2"}), "yerel": _rota({"Cümle 2", "Cümle 3"})})
    assert istek[0][1] == bilgi_bekcisi.YONERGE and istek[0][0]["yayinlar"][0] == {"no": 1, "baslik": "Yayın 1", "cumle": "Cümle 1"}
    r = y.topla(_satirlar(capsys))
    assert r["yerel"]["bulgu"] == {"yakalanan": 1, "yanlis_kayit": 1, "haksiz": 1, "dogru_kayit": 2}
    assert r["deepseek + yerel"]["bulgu"] == {"yakalanan": 1, "yanlis_kayit": 1, "haksiz": 0, "dogru_kayit": 2, "ayrisan": 1}


def test_cevap_vermeyen_yargic_gizlenmez(capsys):
    def bozuk(yuk, system, validate):
        raise RuntimeError("geçersiz cevap")
    y.olc([_is(1, False)], {"deepseek": _rota({"Cümle 1"}), "deepseek_ikinci": _rota(set()), "yerel": bozuk})
    r = y.topla(_satirlar(capsys))
    assert r["yerel"]["cevapsiz"] == 1 and r["yerel"]["bulgu"]["yanlis_kayit"] == 0
