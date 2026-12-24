"""Yazı yaması: geri dönen yazının yalnız kusurlu cümleleri düzelir, denetçi yalnız değişeni okur, düzeltme panele döner (ağ ve model yok)."""
import json

import pytest

from app import duzeltme_istegi, makale as m, yazi_masasi as ym, yazi_yamasi as yy
from app.analysis_queue import Queue
from tests.ornek_yazi import COK_UYDURMA, UYGUN, yazi
from tests.test_makale import KAYNAK
from tests.test_yazi_masasi import _agsiz, _denetci, _gorev, _hazir  # noqa: F401  (_agsiz: ağ kapalı)
from tests.test_yenilik_takibi import _opener

RAPOR = "Bu çalışmada suyun yüzde 38 azaldığı görüldü. Bu makalede tarlanın serinlediği yazıldı. İncelenen araştırmada kökün derine indiği söylendi."
# Son turda da çıkarılamayacak kadar çok: yazı geri döner.
COK_UYDURMAK = " ".join(f"{a} yüzde {60 + i} arttı." for i, a in enumerate(
    ("Gelir", "Masraf", "Nem", "Tuz", "Gölge", "Yaprak", "Kök", "Sap", "Başak", "Tohum", "Gübre", "Mazot", "Yem", "Süt", "Et", "Yün")))
DUZ = ("Su yüzde 38 azaldı.", "Tarla serin kaldı.", "Kök derine indi.")


def _yazi(**ek):
    return m.coz(json.dumps(yazi(**ek)))


def _no(istek, parca):
    return next(c["no"] for b in istek["onceki_yazi"]["bolumler"] for c in b["cumleler"] if parca in c["metin"])


def _yamaci(ilk, *yamalar):
    """İlk çağrıda yazıyı, sonrakilerde yalnız değişen cümleleri veren yazar. yama: {cümle parçası: yeni cümle}."""
    sira, cagri = list(yamalar), []

    def rota(yuk, system=None, validate=None):
        istek = json.loads(yuk)
        cagri.append((istek, system))
        if "duzeltmeler" not in istek:
            metin = json.dumps(ilk)
        else:
            yama = sira.pop(0)
            metin = json.dumps({"degisen": [{"no": _no(istek, p), "yeni": c} for p, c in yama.items()]} if isinstance(yama, dict) and "baslik" not in yama else yama)
        assert validate(metin)
        return metin
    rota.cagri = cagri
    return rota


def test_yama_yalniz_verilen_cumleyi_degistirir():
    y = _yazi(ek="Bu çalışmada su azaldı.")
    istek = {"onceki_yazi": yy.numarali(y)}
    no = _no(istek, "Bu çalışmada")
    yeni = m.coz(yy.uygula(y, {no: "Su azaldı."}))
    assert m.govde(yeni) == m.govde(y).replace("Bu çalışmada su azaldı.", "Su azaldı.") and yeni["baslik"] == y["baslik"]
    assert "Bu çalışmada" not in m.govde(m.coz(yy.uygula(y, {no: ""}))), "boş yama cümleyi siler"
    assert m.coz(yy.uygula(y, {0: "Kuruyan kuyunun çıkış yolu: suyu köke vermek"}))["baslik"].startswith("Kuruyan")
    for bozuk in ({9999: "x"}, {0: ""}, {no: "Bu çalışmada su azaldı."}):
        assert yy.uygula(y, bozuk) is None


@pytest.mark.parametrize("cevap", ["", "{}", '{"degisen": []}', '{"degisen": [{"no": "1", "yeni": "x"}]}', '{"degisen": [{"no": true, "yeni": "x"}]}',
                                   '{"degisen": [{"no": 1, "yeni": "x"}, {"no": 1, "yeni": "y"}]}', '{"degisen": "x"}', "[1]"])
def test_bozuk_yama_okunmaz(cevap):
    assert yy.coz(cevap) is None


def test_rapor_dili_cumle_cumle_duzelir_yazi_bastan_yazilmaz():
    rota = _yamaci(yazi(ek=RAPOR), dict(zip(("Bu çalışmada", "Bu makalede", "İncelenen araştırmada"), DUZ)))
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(rota.cagri) == 2 and m.govde(c["yazi"]) == m.govde(_yazi(ek=" ".join(DUZ))) and c["cikan"] == []
    assert "Rapor dili" in rota.cagri[1][0]["duzeltmeler"][0]
    ilk, sonraki = rota.cagri[0][1], rota.cagri[1][1]
    assert '"degisen"' in sonraki and '"bolumler"' not in sonraki and '"bolumler"' in ilk and "HİKÂYE" in sonraki, "kurallar aynı, cevap biçimi farklı"


def test_yama_uydurma_sayi_getirirse_suzgec_yine_tutar():
    kusur = dict(zip(("Bu çalışmada", "Bu makalede", "İncelenen araştırmada"), ("Su yüzde 91 azaldı.", "Gelir yüzde 92 arttı.", "Kök yüzde 93 indi.")))
    rota = _yamaci(yazi(ek=RAPOR), kusur, dict(zip(("yüzde 91", "yüzde 92", "yüzde 93"), DUZ)))
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert "Kaynaklarda geçmeyen sayı" in " ".join(rota.cagri[2][0]["duzeltmeler"]) and "91" not in m.govde(c["yazi"])


def test_etkisiz_yamada_yazi_eskisi_gibi_bastan_yazilir():
    cagri = []

    def rota(yuk, system=None, validate=None):
        istek = json.loads(yuk)
        cagri.append(system)
        if '"degisen"' in system:
            no = _no(istek, "Gelir yüzde 77")
            return json.dumps({"degisen": [{"no": no, "yeni": "Gelir yüzde 77 arttı."}]})
        return json.dumps(yazi() if "duzeltmeler" in istek else yazi(ek=COK_UYDURMA))
    c = m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))
    assert len(cagri) == 3 and "77" not in m.govde(c["yazi"])


def test_denetci_yalniz_degisen_paragrafi_okur():
    cumle = "Kuyudaki su yüzde 38 yükseldi [1]."
    okunan = []

    def denetci(yuk, system, validate):
        okunan.append(yuk["draft"])
        return json.dumps(UYGUN if len(okunan) > 1 else {"verdict": "düzeltilmeli", "issues": ["yön ters", "neden yanlış", "yer yanlış"], "sentences": [
            cumle, "Pompa daha az çalışacağı için elektrik faturası hafifleyebilir; artan su komşu parsele yetebilir.", "Düğüm toprağın üstünde atılıyor."]})
    rota = _yamaci(yazi(ek=cumle), {"Kuyudaki su": "Sulama suyu yüzde 38 azaldı [1].", "Pompa daha az": "Pompa daha az çalışabilir.", "Düğüm toprağın": "Kayıp toprağın üstünde başlıyor."})
    c = m.yaz("arastirma", KAYNAK, {}, rota, denetci)
    assert c["denetim"]["verdict"] == "uygun" and len(okunan) == 2
    assert "Temmuz ortasında" in okunan[0] and "Temmuz ortasında" not in okunan[1] and "Sulama suyu yüzde 38 azaldı" in okunan[1]
    assert len(okunan[1]) < len(okunan[0]) / 1.5


def test_yeri_bilinmeyen_hatada_yazinin_tamami_yeniden_denetlenir():
    y = _yazi()
    assert yy.temiz(y, ["Yazıda olmayan cümle."]) == [] and yy.kalan_paragraflar(y, []) is None
    assert yy.kalan_paragraflar(y, yy.temiz(y)) is None, "hepsi temizse de yazının tamamı okunur"


def test_geri_donen_yazi_sonraki_dongude_yamalanir_ve_one_gecer(tmp_path):
    db = _hazir(tmp_path)
    gelen = []

    def rota(yuk, system=None, validate=None):
        gelen.append(json.loads(yuk))
        return json.dumps(yazi(ek=COK_UYDURMAK))
    calis = lambda r: ym.calistir(None, db, db, rota=r, denetci=lambda *a, **k: json.dumps(UYGUN), opener=_opener())
    assert calis(rota)["denetimden_gecmedi"] == 1 and "temiz" in _gorev(db)["result"]["kalan"]
    gelen.clear()
    yamaci = _yamaci(None, {p: "" for p in ("Gelir yüzde 77", "Masraf yüzde 78", "Kuyuların yüzde 79")})
    kalan = _gorev(db)["result"]["kalan"]
    q = Queue.load(db)
    q.tasks[_gorev(db)["task_id"]]["result"]["kalan"] = {**kalan, "yazi": _yazi(ek=COK_UYDURMA), "duzeltmeler": ["Kaynaklarda geçmeyen sayı: 77, 78, 79"]}
    q.touched.add(_gorev(db)["task_id"])
    q.save()
    r = calis(yamaci)
    assert (r["yazi"], r["yamalanan"]) == (1, 1) and all("duzeltmeler" in i for i, _ in yamaci.cagri), "yazı baştan istenmedi"


def test_eski_yontemle_birakilan_yazi_bir_kez_yeniden_acilir():
    q = Queue()
    for ad, kalan in (("eski", {"yazi": _yazi()}), ("yeni", {"yazi": _yazi(), "temiz": []})):
        for _ in range(6):
            q.fail("yazi", ad, "g", "geçmedi", error_kind="quality", partial={"kalan": kalan})
    assert m.yeniden_ac(q, "cozum") == 0 and m.yeniden_ac(q, "yazi") == 1 and m.yeniden_ac(q, "yazi") == 0
    assert (q.get("yazi", "eski")["status"], q.get("yazi", "yeni")["status"]) == ("pending", "needs_editor")


def test_editorun_istegi_saklanan_yaziyi_yamalar(tmp_path):
    db = _hazir(tmp_path)
    denetci = lambda *a, **k: json.dumps(UYGUN)
    ym.calistir(None, db, db, rota=_yamaci(yazi()), denetci=denetci, opener=_opener())
    ilk = _gorev(db)
    istek = {f"yazi|{ilk['subject']}": {"kimlik": "a-1", "gerekce": "Düğüm cümlesini sadeleştir.", "metin": ilk["result"]["govde"]}}
    yamaci = _yamaci(None, {"Düğüm toprağın": "Kayıp toprağın üstünde başlıyor."})
    r = ym.calistir(None, db, db, rota=yamaci, denetci=denetci, opener=_opener(), istekler=istek)
    son = _gorev(db)["result"]
    assert r["duzeltme_istegi"] == 1 and len(yamaci.cagri) == 1 and "Düğüm cümlesini" in yamaci.cagri[0][0]["duzeltmeler"][0]
    assert son["govde"] == ilk["result"]["govde"].replace("Düğüm toprağın üstünde atılıyor.", "Kayıp toprağın üstünde başlıyor."), "istenmeyen yer değişmez"
    assert m.istekten_kalan({"result": {"govde": "eski kayıt"}}, duzeltme_istegi.yazara(istek[f"yazi|{ilk['subject']}"])) is None


def test_iki_denetcinin_gosterdigi_ayni_cumle_bir_kez_sayilir():
    """24 Aralık 2026 ölçümü: iki denetçi aynı cümleyi gösterince "biri yazıda bulunamadı" sanılıyor, tek cümlelik kusur yazıyı geri çeviriyordu."""
    cumle = "Kuyudaki su yüzde 38 yükseldi [1]."
    cift = {"verdict": "düzeltilmeli", "issues": ["yön ters", "artış değil azalış"], "sentences": [cumle, "Kuyudaki su yüzde 38 yükseldi."]}
    rota = _yamaci(yazi(ek=cumle))
    c = m._yaz("arastirma", KAYNAK, {}, rota, _denetci(cift))
    assert c["tur"] == 1 and c["denetim"]["verdict"] == "uygun" and c["cikan"] and "yükseldi" not in m.govde(c["yazi"])
    bulunmayan = {**cift, "sentences": [cumle, "Yazıda hiç geçmeyen uzunca bir cümle."]}
    with pytest.raises(m.YaziReddi):
        m._yaz("arastirma", KAYNAK, {}, _yamaci(yazi(ek=cumle)), _denetci(bulunmayan), turlar=1)


def test_bolumu_eksik_yazi_yamalanmaz_bastan_istenir():
    """Yama var olan cümleleri değiştirir, eksik bölümü ekleyemez."""
    eksik, cagri = yazi(), []
    eksik["bolumler"] = eksik["bolumler"][:-1]

    def rota(yuk, system=None, validate=None):
        cagri.append(system)
        return json.dumps(yazi() if "duzeltmeler" in json.loads(yuk) else eksik)
    assert m.yaz("arastirma", KAYNAK, {}, rota, _denetci(UYGUN))["tur"] == 2
    assert len(cagri) == 2 and '"degisen"' not in cagri[1]


def test_denetcinin_gosterdigi_cumlenin_numarasi_yazara_gider():
    """24 Aralık 2026 ölçümü: yazara yalnız "bu cümle öncekini yineliyor" deniyordu, hangi cümle olduğu gitmiyordu."""
    kotu = ["Kuyudaki su yüzde 38 yükseldi [1].", "Düğüm toprağın üstünde atılıyor.", "Yöntem, suyun kıymetli olduğu yerde parlıyor."]
    karar = {"verdict": "düzeltilmeli", "issues": ["yön ters", "yineleme", "yineleme"], "sentences": kotu}
    rota = _yamaci(yazi(ek=kotu[0]), {"Kuyudaki su": "Sulama suyu yüzde 38 azaldı [1].", "Düğüm toprağın": "Kayıp yüzeyde başlıyor.", "Yöntem, suyun": ""})
    m.yaz("arastirma", KAYNAK, {}, rota, _denetci(karar, UYGUN))
    istek = rota.cagri[1][0]
    metin = {c["no"]: c["metin"] for b in istek["onceki_yazi"]["bolumler"] for c in b["cumleler"]}
    assert sorted(metin[n] for n in istek["hatali_cumleler"]) == sorted(kotu) and "hatali_cumleler" in rota.cagri[1][1]
    with pytest.raises(m.YaziBekliyor) as h:  # süre ilk turda doldu
        m._yaz("arastirma", KAYNAK, {}, _yamaci(yazi(ek=kotu[0])), _denetci(karar), bitis=1e-9)
    assert h.value.kalan["gosterilen"] == kotu, "sonraki döngü de cümleyi bilir"
