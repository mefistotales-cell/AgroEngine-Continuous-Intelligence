"""Çözüm üretici: araştır → üret → bilmediğini sor → cevapla yenile (ağ ve model yok)."""
from __future__ import annotations

from datetime import datetime, timezone
import json

from app import arastirma_kuyrugu as aq, cozum_kesfi, cozum_uretici as cu, knowledge, multilingual_pilot as mp, panel_besleme as pb
from app.analysis_queue import Queue

T0 = datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc)
UYGUN = {"verdict": "uygun", "issues": []}
UZUN = "Üretici ürünü aynı dönemde ve tek alıcıya sattığı için pazarlık gücü zayıf kalıyor. " * 3
ARAMA = "pepper cooperative storage price"


def _cevap(**degis):
    madde = lambda ad, *k: {"ad": ad, "aciklama": UZUN, "kaynak": list(k)}
    return {"baslik": "Biber çiftçide neden para etmiyor", "kisaca": UZUN, "turkiye_nerede": UZUN, "sonuc": UZUN,
            "nedenler": [madde("Hasat yığılması", 1), madde("Tek alıcı")],
            "cozumler": [madde("Ortak depo", 2), madde("Sözleşmeli üretim", 3), madde("Köy kurutma birimi")],
            "ciftci_ne_yapabilir": ["Komşularıyla ortak satış yapabilir"], "yetkililerden_istenen": ["Bakanlıktan depo desteği"],
            "proje": {"ad": "Ortak depo", "amac": "Satışı yaymak", "adimlar": ["Grubu kur"], "olculecek": ["Satış fiyatı"]},
            "riskler": ["Depo boş kalabilir"], "bilinmeyenler": [{"soru": "Ortak depo fiyatı artırıyor mu?", "arama": ARAMA}], **degis}


def _bulgu(i, gorev="sor-biber-para-etmiyor-202612"):
    return knowledge.entry("research", f"kesif:{gorev}:{i}", {
        "title": f"Pepper study {gorev[-3:]} {i}", "subjects": ["pepper"], "finding": "Storage raised income by 38%.", "location": "-",
        "design": "d", "gorev_id": gorev, "sorun": "s"}, [f"https://doi.org/10.1234/{gorev[-3:]}{i}"], "science")


def _hazine(tmp_path, n=3):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [_bulgu(i) for i in range(n)], "2026-12-22")
    return db


def _calis(tmp_path, db, *cevaplar, denetci=UYGUN):
    cagri, sira = [], list(cevaplar)

    def rota(p, system=None, validate=None):
        cagri.append(json.loads(p))
        return json.dumps(sira.pop(0) if len(sira) > 1 else sira[0])
    r = cu.calistir(tmp_path / "o", db, db, str(tmp_path / "k.sqlite"), rota=rota, simdi=T0,
                    denetci=lambda payload, system, validate: json.dumps(denetci))
    return r, cagri


def test_arastir_uret_sor_yeniden_arastir_ve_yenile(tmp_path):
    db, k = _hazine(tmp_path), str(tmp_path / "k.sqlite")
    r, cagri = _calis(tmp_path, db, _cevap())
    assert r["cozulen"] == ["biber-para-etmiyor"] and r["cozum"] == 1 and r["yeni_arastirma"] == 1 and "yem-pahali-sut" in r["kaynak_bekliyor"]
    s = Queue.load(db).get("cozum", "biber-para-etmiyor")["result"]
    assert "Köy kurutma birimi" in s["govde"] and cu.ONERI_ETIKETI in s["govde"] and "[2] https://doi.org/" in s["govde"]
    for b in ("Türkiye nerede, neden ileride değil", "Çiftçi ne yapabilir", "Yetkililerden ne isteniyor", "Henüz bilmediklerimiz"):
        assert b in s["govde"]
    (panel,) = pb.adaylar(db)
    assert panel["category"] == "Çözüm önerisi" and "Ortak depo" in panel["tr_cukurova_eval"]
    assert _calis(tmp_path, db, _cevap())[0]["guncel"] == 1  # yeni bilgi yoksa yapay zekâ çağrılmaz

    g = aq.al(k, "s", T0)  # sistemin kendi sorusu motorlara döndü
    assert g["eksik"] == "Ortak depo fiyatı artırıyor mu?" and cozum_kesfi.gorev_aramasi(g) == ARAMA
    knowledge.store(db, [_bulgu(9, g["gorev_id"])], "2026-12-23")
    r, cagri = _calis(tmp_path, db, _cevap())
    assert r["cozum"] == r["yenilenen"] == 1 and r["yeni_arastirma"] == 0  # yazı yenilenir, döngü sonsuza gitmez
    assert cagri[0]["bulgular"][0]["metin"].endswith("by 38%.") and "Ortak depo" in cagri[0]["onceki_cozum"]


def test_yenileme_basarisizsa_onceki_yazi_unutulmaz(tmp_path):
    db = _hazine(tmp_path)
    _calis(tmp_path, db, _cevap())
    g = aq.al(str(tmp_path / "k.sqlite"), "s", T0)
    knowledge.store(db, [_bulgu(9, g["gorev_id"])], "2026-12-23")
    r, _ = _calis(tmp_path, db, _cevap(), denetci={"verdict": "düzeltilmeli", "issues": ["abartı"]})
    assert r["denetimden_gecmedi"] == 1 and r["cozulen"] == ["biber-para-etmiyor"]
    assert "Ortak depo" in Queue.load(db).get("cozum", "biber-para-etmiyor")["result"]["govde"]


def test_bulgu_yetmezse_yapay_zeka_cagrilmaz(tmp_path):
    r, cagri = _calis(tmp_path, _hazine(tmp_path, 2), _cevap())
    assert r["cozum"] == 0 and cagri == [] and "biber-para-etmiyor" in r["kaynak_bekliyor"]


def test_uydurma_sayi_ve_kaynak_duzeltmeye_gider(tmp_path):
    kotu = _cevap(kisaca=UZUN + " Gelir yüzde 77 arttı.", nedenler=[{"ad": "Neden", "aciklama": UZUN, "kaynak": [99]}])
    r, cagri = _calis(tmp_path, _hazine(tmp_path), kotu, _cevap())
    assert r["cozum"] == 1 and "77" in " ".join(cagri[1]["duzeltmeler"]) and "kaynak numarası" in cagri[1]["duzeltmeler"][0]


def test_denetci_reddederse_panele_gitmez(tmp_path):
    db = _hazine(tmp_path)
    r, _ = _calis(tmp_path, db, _cevap(), denetci={"verdict": "düzeltilmeli", "issues": ["abartı"]})
    assert r["cozum"] == 0 and r["denetimden_gecmedi"] == 1 and pb.adaylar(db) == [] and r["cozulen"] == []


def test_ozel_arama_sozlugun_yerine_gecer(monkeypatch):
    sorgu = []

    def ara(ist, q, n, dil=None):
        sorgu.append(q)
        return [{"baslik": b, "ozet": "", "doi": d, "kimlik": d, "ulkeler": [], "acik_kopyalar": [], "acik_erisim": False, "dil": "en",
                 "yil": 2020, "dergi": None, "lisans": None, "url": None} for b, d in
                (("Cooperative storage of pepper", "10.1/a"), ("Storage of nuclear waste", "10.1/b"))]
    monkeypatch.setattr(mp, "SAGLAYICILAR", {"crossref": ara})
    r = cozum_kesfi.kesfet("soru", "fiyat_dususu", "pepper", istemci=object(), metin_ust=0, arama=ARAMA)
    assert sorgu == [ARAMA] and [a["doi"] for a in r["adaylar"]] == ["10.1/a"]
