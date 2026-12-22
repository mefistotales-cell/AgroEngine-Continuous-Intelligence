"""Öngörü defteri: tahmin sonradan değişmez, sonucu görmez; bağımsız betik sistemin kodunu kullanmaz ama aynı sayıyı bulur."""
import ast
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import random

import pytest

from app import kesif_motoru as km, knowledge, ongoru_defteri as od
from scripts import bagimsiz_dogrula as bag

DONMUS = {"2026-ilkbahar-yagisi.json": "344bce9d66829f421b8e944b0c3425f2f881c977ad6be03c2c5232dc5d8349d1"}
SIMDI = datetime(2026, 12, 22, 14, tzinfo=timezone.utc)
ILLER = [f"il{i}" for i in range(14)]


def _dunya(etki, son=2026, tohum=5):
    """(verim, yağış): her ilin yağışı ayrı; verim eğilim + etki × yağış."""
    r = random.Random(tohum)
    yagis = {("yağış", il, y, a): r.uniform(10, 90) for il in ILLER for y in range(2004, 2027) for a in (4, 5, 6)}
    seri = {(u, il): {y: .5 + .01 * (y - 2004) + r.gauss(0, .02) + etki * km.mevsimlik(yagis, "yağış", il, y, "ilkbahar") for y in range(2004, son + 1)}
            for u in od.URUNLER for il in ILLER}
    return seri, yagis


def _gercek(seri, yil=2026):
    return {k: s[yil] for k, s in seri.items() if yil in s}


def test_dondurulan_tahmin_degistirilemez():
    """Özet değişirse tahmin sonradan oynanmış demektir. Yeni yıl yeni dosyadır; eskisine dokunulmaz."""
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in od.DEFTER.glob("*.json")} == DONMUS


def test_gercek_etkiyi_yakalar_etkisiz_yagista_esigi_asmaz():
    """Etkisiz yağışta yanlış geçme eşik kadar (yüzde 10) olabilir; 300 denemede yüzde 9 ölçüldü. Burada 60 denemeyle korunur."""
    def oran(etki, n):
        out = []
        for t in range(n):
            seri, yagis = _dunya(etki, tohum=t)
            r = od.puan({u: od.tahmin(seri, yagis, u, 2026) for u in od.URUNLER}, _gercek(seri))
            assert r["plasebo_sayisi"] == 22
            out.append(r["sonuc"] == od.TUTTU)
        return sum(out) / n
    assert oran(.003, 10) == 1 and oran(0, 60) <= .2


def test_tahmin_o_yilin_verimini_gormez():
    seri, yagis = _dunya(.003)
    once = od.tahmin(seri, yagis, "arpa", 2026)
    for s in seri.values():
        s[2026] = 99.0
    assert od.tahmin(seri, yagis, "arpa", 2026) == once


def test_ulke_genelinde_artis_olcutu_etkilemez():
    seri, yagis = _dunya(.003)
    t = {u: od.tahmin(seri, yagis, u, 2026) for u in od.URUNLER}
    artmis = {k: v + .4 for k, v in _gercek(seri).items()}
    assert od.puan(t, artmis)["ortalama_sira_iliskisi"] == od.puan(t, _gercek(seri))["ortalama_sira_iliskisi"]


def test_veri_gelene_kadar_bekler_gelince_bir_kez_yazar(tmp_path, monkeypatch):
    seri, yagis = _dunya(.003)
    eski = {k: {y: v for y, v in s.items() if y < 2026} for k, s in seri.items()}
    gunluk = tmp_path / "g.gz"
    gunluk.write_bytes(b"x")
    monkeypatch.setattr(od, "yagis_oku", lambda *a: yagis)
    monkeypatch.setattr(km, "verim_oku", lambda *a: (eski, {}))
    od.dondur(2026, "t", gunluk, tmp_path / "d", SIMDI)
    with pytest.raises(SystemExit, match="değiştirilemez"):
        od.dondur(2026, "t", gunluk, tmp_path / "d", SIMDI)
    hazine = tmp_path / "h.duckdb"
    r = od.calistir(tmp_path / "o", "t", hazine, tmp_path / "d", date(2026, 12, 23))
    assert r["bekleyen"] == 1 and not hazine.exists()
    monkeypatch.setattr(km, "verim_oku", lambda *a: (seri, {}))
    with pytest.raises(SystemExit, match="sonucu bilinen"):
        od.dondur(2026, "t", gunluk, tmp_path / "d2", SIMDI)
    r = od.calistir(tmp_path / "o", "t", hazine, tmp_path / "d", date(2026, 12, 26))
    assert (r["tutan"], r["yeni_kayit"], r["publish_enabled"]) == (1, 1, False)
    (k,) = knowledge.latest(hazine, ["verification"])
    assert k["payload"]["verdict"] == od.TUTTU and "neden kanıtı değildir" in k["payload"]["finding"]
    assert od.calistir(tmp_path / "o", "t", hazine, tmp_path / "d", date(2026, 12, 27))["yeni_kayit"] == 0


def test_eksik_gunlu_ay_bos_kalir(tmp_path):
    import gzip
    yol = tmp_path / "g.csv.gz"
    with gzip.open(yol, "wt", encoding="utf-8") as f:
        f.write("nokta_turu,il,tarih,PRECTOTCORR\n" + "".join(f"il_agirlik_merkezi,Adana,2030-04-{g:02d},1.5\n" for g in range(1, 31))
                + "".join(f"il_agirlik_merkezi,Adana,2030-05-{g:02d},1.5\n" for g in range(1, 31)))
    y = od.yagis_oku(yol)
    assert y["yağış", "Adana", 2030, 4] == 45 and ("yağış", "Adana", 2030, 5) not in y


def test_bagimsiz_betik_sistemin_kodunu_kullanmaz_ve_ayni_sayiyi_bulur(monkeypatch):
    agac = ast.parse(Path(bag.__file__).read_text(encoding="utf-8"))
    modul = {a.name.split(".")[0] for n in ast.walk(agac) if isinstance(n, ast.Import) for a in n.names}
    modul |= {n.module.split(".")[0] for n in ast.walk(agac) if isinstance(n, ast.ImportFrom)}
    assert modul <= {"csv", "gzip", "json", "collections", "pathlib", "random", "statistics", "math"}
    monkeypatch.setattr(bag, "DENEME", 20)
    yag, bulunan = bag.yagis(), {}
    for u, s in bag.verimler().items():
        r = bag.sina(s, yag)
        bulunan[u] = (r["il"], round(r["r"], 2), round(r["100 mm fazla yağışta verim farkı %"], 1))
    assert bulunan == {"arpa": (42, .36, 16.7), "buğday": (50, .23, 8.6), "çavdar": (26, .38, 16.2)}  # motorun 22 Aralık 2026 bulgusu


def test_defter_dosyasi_okunabilir():
    d = json.loads((od.DEFTER / "2026-ilkbahar-yagisi.json").read_text(encoding="utf-8"))
    assert d["girdi"]["son_verim_yili"] == 2025 and set(d["urunler"]) == set(od.URUNLER) and d["publish_enabled"] is False
