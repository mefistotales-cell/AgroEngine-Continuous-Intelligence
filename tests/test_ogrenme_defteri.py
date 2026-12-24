"""Öğrenme defteri eski düzende: hipotez işleri kapalıyken de birikir, konu isteği ve çözüm buradan başlar (ağ ve model yok)."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path

from app import ai_kopru, arastirma_havuzu as ah, cozum_uretici as cu, knowledge, ogrenme_defteri as od, server_sync, varsayim, yazi_masasi as ym
from app.analysis_queue import Queue
from tests.test_arastirma_havuzu import UYGUN, Model, kur  # noqa: F401  (kur: pytest aracı)
from tests.test_cozum_uretici import T0, _cevap, _hazine, yazi
from tests.test_yazi_masasi import _opener

KOK = Path(__file__).resolve().parents[1]
GUN = date(2026, 12, 24)


def _sentez(ad, karar, sonuc="Ortak depo satışı yaymıştır.", kimlik="hvz-1"):
    return knowledge.entry("synthesis", kimlik, {"title": ad, "subjects": [ad], "finding": "b", "evidence": "e", "advice": [{"ne": "x"}], "measures": {"karar": karar}, "result": sonuc,
                                                 "studies": [{"doi": "10.1/a"}, {"doi": "10.1/b"}]}, ["https://doi.org/10.1/a"], origin=ah.KAYNAK)


def _varsayim_yolu(tmp_path):
    p = tmp_path / "varsayimlar.json"
    v = {"urun": "Buğday", "olcu": "yağış", "aylar": [4, 5], "kayma": 0, "yon": "+", "beklenen_yon": "+", "durum": varsayim.TERS, "neden": "ilişki ters çıktı"}
    p.write_text(json.dumps({"varsayimlar": [v]}, ensure_ascii=False), encoding="utf-8")
    return p


def test_defter_hipotez_motoru_olmadan_birikir_eski_sonuc_silinmez(tmp_path, monkeypatch):
    monkeypatch.setattr(varsayim, "cumle", lambda v: "Buğday: nisan ve mayısta yağış artınca verim artar")
    db, yol, v = tmp_path / "h.duckdb", tmp_path / "defter.sqlite3", _varsayim_yolu(tmp_path)
    knowledge.store(db, [_sentez("Biberde ortak depo", "tutarlı")], "2026-12-23")
    r = od.besle(yol, db, v, tmp_path / "o", GUN)
    assert (r["yeni"], r["satir"], r["gecerli"], r["publish_enabled"]) == (2, 2, 2, False) and r["hukum"] == {od.TUTTU: 1, od.TUTMADI: 1}
    assert json.loads((tmp_path / "o" / server_sync.RAPORLAR["ogrenme_defteri"]).read_text(encoding="utf-8")) == r
    assert od.besle(yol, db, v, None, GUN)["yeni"] == 0, "aynı sonuç yeniden yazılmaz"
    knowledge.store(db, [_sentez("Biberde ortak depo", "koşula bağlı", "Depo yalnız geç hasatta kazandırmıştır.")], "2026-12-24")
    r = od.besle(yol, db, v, None, GUN)
    assert (r["yeni"], r["satir"], r["gecersiz"], r["gecerli"]) == (1, 3, 1, 2), "yeni sonuç eklenir, eskisi durur"
    assert "önceki sonuç: tuttu" in od.hatirla("biber para etmiyor", od.oku(yol))[0]


def test_cozum_daha_once_sinananlardan_baslar(tmp_path):
    db, yol, yuk = _hazine(tmp_path), tmp_path / "defter.sqlite3", []
    od.ekle(yol, od.arastirma_kayitlari([_sentez("Biberde ortak depo", "faydasız"), _sentez("Buzağıda ağız sütü", "tutarlı", kimlik="hvz-2")]), GUN)

    def rota(p, system=None, validate=None):
        if system == cu.SISTEM:
            yuk.append(json.loads(p))
            return json.dumps(_cevap())
        return json.dumps(yazi("sorun", kaynak=(1, 2)))
    kayit = od.arastirma_kayitlari([_sentez("Biberde deneme", "tutarlı")])[0]
    od.ekle(yol, [{**kayit, "kimlik": "hip-1", "hipotez": "Biberde kurulan hipotez"}], GUN)
    calis = lambda out, **ek: cu.calistir(tmp_path / out, db, db, rota=rota, simdi=T0, denetci=lambda payload, system, validate: json.dumps(UYGUN), **ek)
    r = calis("o", defter=yol)
    assert r["cozum"] == r["hafizadan_baslayan"] == 1
    hafiza = yuk[0]["denediklerimiz"]
    assert len(hafiza) == 1 and "ortak depo" in hafiza[0] and od.TUTMADI in hafiza[0], "yalnız ilgili sonuç gider, hipotez kaydı gitmez"
    assert "denediklerimiz" not in yuk[0]["bulgular"][0] and all("ortak depo" not in b["metin"].lower() for b in yuk[0]["bulgular"]), "hafıza kaynak sayılmaz"


def test_havuz_konu_isterken_oteki_sinamalari_gorur(kur, tmp_path, monkeypatch):  # noqa: F811
    calis, *_ = kur
    monkeypatch.setattr(varsayim, "cumle", lambda v: "Buğday: nisan ve mayısta yağış artınca verim artar")
    yol = tmp_path / "defter.sqlite3"
    od.biriktir(yol, {}, _varsayim_yolu(tmp_path), GUN)
    od.ekle(yol, od.arastirma_kayitlari([_sentez("Biberde ortak depo", "faydasız")]), GUN)
    m = Model()
    calis(m, Model(), defter=yol)
    istek = m.yuk["iste"][0]["denediklerimiz"]
    assert len(istek) == 1 and istek[0].startswith("Buğday") and od.TUTMADI in istek[0], "havuzun kendi sonucu zaten elde_edilen_sonuclar içindedir"
    m = Model()
    calis(m, Model(), gun=date(2026, 12, 25), defter=tmp_path / "yok.sqlite3")
    assert all("denediklerimiz" not in y for y in m.yuk["iste"])


def test_saglayici_kesintisi_sirada_bekleyen_yazilari_yakmaz(tmp_path, monkeypatch):
    """24 Aralık 2026: iki yapay zekâ da kapalıyken döngü başına 50 yazı denendi, hepsi hata ve bekletme cezası aldı."""
    konu = lambda i: {"anahtar": f"k{i}", "puan": 1, "tarih": "2026-12-24", "doi": [f"10.1/{i}"], "notlar": {"yenilik": f"y{i}"}, "arama": "", "urun_metni": f"konu {i}", "ad": f"konu {i}", "ulke": "", "iliski": {}}
    monkeypatch.setattr(ym, "_arastirma_konulari", lambda *a: [konu(i) for i in range(30)])
    monkeypatch.setattr(ym, "_havuz_konulari", lambda *a: [])
    monkeypatch.setattr(ym, "_kesif_konulari", lambda *a: [])
    for ad in ("_uymayan", "_derleme", "_ayni_yazi", "_cakisan"):
        monkeypatch.setattr(ym, ad, lambda *a: False)
    monkeypatch.setattr(ym, "_ana_kaynaklar", lambda k, *a, **ek: [{"baslik": k["ad"], "kaynak": k["anahtar"], "metin": "m", "yil": 2025}])
    monkeypatch.setattr(ym.uygulanabilirlik, "dosya", lambda ana, *a, **ek: ana)

    def kapali(*a, **k):
        raise RuntimeError("Tüm sağlayıcılar başarısız")
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_sentez("x", "tutarlı")], "2026-12-23")
    r = ym.calistir(None, db, db, en_cok=50, rota=kapali, opener=_opener())
    assert (r["aday"], r["hata"], r["yazi"]) == (ai_kopru.KESINTI, ai_kopru.KESINTI, 0) and r["bekleyen"] == 30 - ai_kopru.KESINTI
    assert sum(t["kind"] == "yazi" for t in Queue.load(db).tasks.values()) == ai_kopru.KESINTI, "kalan yazılara dokunulmadı"


def test_dongude_defter_her_zaman_beslenir_ve_okunur():
    dongu = (KOK / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    satir = next(x for x in dongu.splitlines() if x.startswith("step ogrenme_defteri "))
    assert '--besle "$OUT"' in satir, "hipotez anahtarına bağlı değildir"
    yer = [dongu.index(x) for x in ("step arastirma_havuzu ", "step ogrenme_defteri ", "step cozum_uretici ")]
    assert yer == sorted(yer)
    for ad in ("arastirma_havuzu", "cozum_uretici"):
        blok = dongu[dongu.index(f"step {ad} "):]
        assert '--defter "$STATE/hipotezler.sqlite3"' in blok[:blok.index("\n#")], ad


def test_urun_adi_olmayan_sorun_da_hafizasini_bulur():
    """v0.7.20'nin ilk iki döngüsünde denenen yedi çözümün hiçbiri defterde karşılık bulamadı: eşleme yalnız ürün ve hayvan adına bakıyordu."""
    kayit = od.arastirma_kayitlari([_sentez("Küçük işletmelerin ortak makine kullanımı", "tutarlı", kimlik="hvz-1"), _sentez("Güneş enerjili soğuk depo", "tutarlı", kimlik="hvz-2"),
                                    _sentez("Pamukta damla sulama", "faydasız", kimlik="hvz-3"), _sentez("Zeytinde makineli hasat", "tutarlı", kimlik="hvz-4")])
    assert ["ortak makine" in x for x in od.hatirla("Makine pahalı, yılın çoğunda boş duruyor. Ortak makine kullanımı", kayit)] == [True]
    assert ["soğuk depo" in x for x in od.hatirla("Soğuk hava deposuna giren meyve neden bozuluyor. Güneş enerjisiyle soğutma", kayit)] == [True]
    assert od.hatirla("Bilgi neden dağınık", kayit) == [], "ilgisi olmayan kayıt gelmez"
    assert not any("Pamukta" in x for x in od.hatirla("Mısırda damla sulama neden tıkanıyor", kayit)), "başka ürünün sonucu yalnız sözcük benzerliğiyle taşınmaz"
