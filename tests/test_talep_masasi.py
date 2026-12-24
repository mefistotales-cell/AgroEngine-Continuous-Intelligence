"""Talep masası: yapay zekâ eksikleri görüp motorlardan iş ister (ağ ve model yok)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sqlite3
import subprocess

import pytest

from app import arastirma_havuzu, arastirma_kuyrugu as aq, knowledge, talep_masasi as tm
from app.analysis_queue import NOT_CONFIGURED, Queue
from app.engine_registry import LAYERS

T0 = datetime(2026, 12, 23, 6, 0, tzinfo=timezone.utc)
KOK = Path(__file__).resolve().parents[1]
YAYIN = {"tur": "yayin", "ad": "Fiyat riskine karşı vadeli satış", "arama": "futures hedging grain producers", "boyut": "ekonomi", "neden": "pazarlık gücü"}
SORU = {"tur": "soru", "sorun_id": "biber-para-etmiyor", "soru": "Sözleşmeli üretim biber gelirini nasıl değiştiriyor?", "arama": "contract farming pepper income"}
SORUN = {"tur": "sorun", "sorun": "Zeytinde verim bir yıl çok, bir yıl neden az?", "konu": "periyodisite", "urun": "olive",
         "neden_sorulari": ["Budama yetersiz mi?"], "cozum_yonleri": ["düzenli budama"]}


@pytest.fixture
def ortam(tmp_path, monkeypatch):
    db = tmp_path / "h.duckdb"
    knowledge.store(db, [knowledge.entry("research", "r1", {"title": "Pepper", "subjects": ["biber"], "finding": "Income rose by 9%.", "location": "ES", "design": "d",
                                                             "gorev_id": "sor-biber-para-etmiyor-202612"}, ["https://doi.org/10.1/a"], "science")], "2026-12-22")
    monkeypatch.setenv("BULUNAN_SORUNLAR", str(tmp_path / "liste.json"))
    return tmp_path


def _calis(d, *talepler, simdi=T0, hata=None, birlesim_hatasi=None):
    def rota(yuk, system=None, validate=None):
        birlesim = system.startswith(tm.BIRLESTIR)
        if birlesim:
            rota.birlesim = json.loads(yuk)
            if birlesim_hatasi:
                raise RuntimeError(birlesim_hatasi)
            return json.dumps({"talepler": [t for t in talepler if isinstance(t, dict) and t.get("tur") == "birlestir"] or [{}]})
        rota.yuk = json.loads(yuk)
        if hata:
            raise RuntimeError(hata)
        metin = json.dumps({"tespit": "Pazarlama tarafı boş.", "talepler": list(talepler)})
        assert validate(metin)
        return metin
    r = tm.calistir(d / "o", d / "h.duckdb", d / "talep.json", d / "havuz.json", d / "g.sqlite3", d / "talepler", d / "liste.json", rota=rota, simdi=simdi)
    return r, rota


def test_talepler_motorlara_ulasir(ortam):
    r, rota = _calis(ortam, YAYIN, SORU, SORUN, {"tur": "coz", "sorun_id": "sut-geliri" if "sut-geliri" in {s["id"] for s in aq.tum_sorunlar()} else "biber-para-etmiyor"},
                     {"tur": "calistir", "motor": "kesif_motoru", "neden": "yeni veri var"})
    assert [t["tur"] for t in r["istenen"]] == ["yayin", "soru", "sorun", "coz", "calistir"] and r["elenen"] == []
    konu = json.loads((ortam / "havuz.json").read_text(encoding="utf-8"))["konular"][r["istenen"][0]["hedef"]]
    assert konu["durum"] == "aranacak" and konu["amac"] == tm.AMAC and konu["boyut"] == "ekonomi"
    with sqlite3.connect(ortam / "g.sqlite3") as c:
        assert c.execute("SELECT durum, kapsam FROM gorevler WHERE gorev_id = ?", (r["istenen"][1]["hedef"],)).fetchone() == ("pending", "Türkiye")
    assert any(s["sorun"] == SORUN["sorun"] for s in aq.tum_sorunlar()), "yeni sorun haber beklemeden motorların listesine girer"
    assert (ortam / "talepler" / "kesif_motoru").exists() and json.loads((ortam / "talep.json").read_text(encoding="utf-8"))["oncelik"]
    biber = next(s for s in rota.yuk["sorunlar"] if s["id"] == "biber-para-etmiyor")
    assert biber["bulgu"] == 1 and biber["cozum"] == "yok"


def test_sonraki_turda_onceki_talebin_sonucunu_gorur_ve_yineleyemez(ortam):
    _calis(ortam, YAYIN, SORU, {"tur": "calistir", "motor": "kesif_motoru"})
    havuz = json.loads((ortam / "havuz.json").read_text(encoding="utf-8"))
    for k in havuz["konular"].values():
        k.update(durum="okunacak", yayin=12)
    (ortam / "havuz.json").write_text(json.dumps(havuz), encoding="utf-8")
    (ortam / "talepler" / "kesif_motoru").unlink()  # motor çalıştı
    r, rota = _calis(ortam, YAYIN, SORU, {"tur": "calistir", "motor": "kesif_motoru"}, simdi=T0 + timedelta(hours=4))
    assert [t["sonuc"] for t in rota.yuk["onceki_talepler"]] == ["okunacak, 12 yayın", "bekliyor", "çalıştı"]
    assert r["istenen"] == [] and [e["neden"] for e in r["elenen"]] == ["Konu daha önce istenmiş", "daha önce istenmiş", "bugün istenmiş"]


def test_sinirlar_koddadir(ortam):
    ikinci = {**SORU, "arama": "pepper storage postharvest loss"}
    r, _ = _calis(ortam, {"tur": "calistir", "motor": "yayinla"}, {"tur": "sil"}, "metin", SORU, ikinci, {**SORU, "arama": "pepper price farmgate margin"},
                  {**SORU, "sorun_id": "yok"}, {**YAYIN, "arama": "42"}, SORUN)
    assert len(r["istenen"]) == 2 and [e["neden"] for e in r["elenen"]] == [
        "izinli motor değil", "bilinmeyen talep türü", "bilinmeyen talep türü", "aynı soruna çok talep", "sorun, soru ya da arama uygun değil",
        "Arama iki-altı İngilizce sözcük olmalı, rakam olmamalı"], "turda en çok sekiz talep okunur"
    assert not (ortam / "talepler").exists() and r["publish_enabled"] is False


def test_yapay_zeka_yoksa_dongu_durmaz_baska_hata_gizlenmez(ortam):
    r, _ = _calis(ortam, hata=NOT_CONFIGURED)
    assert r["durum"] == "yapay zekâ tanımlı değil" and r["istenen"] == []
    with pytest.raises(RuntimeError, match="HTTP 500"):
        _calis(ortam, hata="HTTP 500")


def test_izinli_motorlar_dongude_saatini_bekleyenlerdir():
    dongu = (KOK / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert set(tm.MOTORLAR) <= set(re.findall(r"^\s*periyot (\w+)", dongu, re.M)) and tm.V2_KATMAN in LAYERS
    assert dongu.index("periyot talep_masasi") < dongu.index("periyot sorun_avcisi") < dongu.index("step cozum_uretici")


def test_istenen_motor_saatini_beklemez_basarisiz_olursa_istek_kalir(tmp_path):
    metin = (KOK / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    islev = metin[metin.index("periyot() {"):metin.index("\n}\n", metin.index("periyot() {")) + 3]
    (tmp_path / "stamps").mkdir()
    (tmp_path / "talepler").mkdir()
    (tmp_path / "stamps" / "motor").touch()
    betik = f"STATE={tmp_path}; RUN={tmp_path}; failed=()\nstep() {{ shift; if \"$@\"; then echo calisti; else failed+=(x); fi; }}\n{islev}\n"

    def kos(komut):
        return subprocess.run(["bash", "-c", betik + komut], capture_output=True, text=True, check=True).stdout.split()
    assert kos("periyot motor 24 true") == []
    (tmp_path / "talepler" / "motor").touch()
    assert kos("periyot motor 24 false") == [] and (tmp_path / "talepler" / "motor").exists()
    assert kos("periyot motor 24 true; periyot motor 24 true") == ["calisti"] and not (tmp_path / "talepler" / "motor").exists()


def test_butun_kaynaklari_ve_alanlarin_durumunu_gorur(ortam):
    """Editör: "Hepsini bilsin 1224 kaynağın"; alanlar tarım, hayvancılık, teknoloji, ekipman, AR-GE, finansman ve iklim."""
    _, rota = _calis(ortam, YAYIN)
    kaynaklar = json.loads(tm.KAYNAKLAR.read_text(encoding="utf-8"))
    gorulen = " ; ".join(rota.yuk["bagli_kaynaklar"].values())
    assert len(kaynaklar) >= 1224 and all(k["name"] in gorulen for k in kaynaklar) and next(iter(rota.yuk["bagli_kaynaklar"])) == "Türkiye"
    alan = {a["alan"]: a for a in rota.yuk["alanlar"]}
    assert len(alan) == 9 and sum(a["bilgi"] for a in alan.values()) >= 1
    _, rota = _calis(ortam, SORU, simdi=T0 + timedelta(hours=4))
    finans = next(a for a in rota.yuk["alanlar"] if "finansman" in a["alan"])
    assert finans["talep"] == 1, "önceki talep hangi alana yapıldıysa orada sayılır"


def test_yerel_modelde_istek_baglama_sigar(ortam, monkeypatch):
    """24 Aralık 2026: 1.265 kaynak ve 80 çıktı yaklaşık 28 bin birim tuttu, 24.576'lık yerel model isteği 400 ile geri çevirdi."""
    adlar = [k["name"] for k in json.loads(tm.KAYNAKLAR.read_text(encoding="utf-8"))]
    adlar = list(dict.fromkeys(adlar))[:tm.YEREL_KAYNAK + 30]
    kayitlar = [{"payload": {"publisher": a}} for i, a in enumerate(adlar) for _ in range(2 if i >= 30 else 1)]
    monkeypatch.setenv("MODEL_ORDER", "deepseek,nanogpt")
    assert sum(len(v.split("; ")) for v in tm.bagli_kaynaklar(kayitlar).values()) >= 1224
    monkeypatch.setenv("MODEL_ORDER", "yerel")
    kisa = tm.bagli_kaynaklar(kayitlar)
    gorulen = " ; ".join(kisa.values())
    assert gorulen.count(" (2)") >= tm.YEREL_KAYNAK and " (1)" not in gorulen, "en çok kayıt verenler kalır"
    sentez = [{"kind": "synthesis", "key": f"s{i}", "recorded": f"2026-12-{i % 28 + 1:02d}", "payload": {"title": f"b{i}", "result": "x" * 900}} for i in range(90)]
    assert len(tm.urettiklerimiz(sentez, Queue([]))) == tm.YEREL_CIKTI
    monkeypatch.delenv("MODEL_ORDER")
    assert len(tm.urettiklerimiz(sentez, Queue([]))) == tm.EN_COK_CIKTI


def _ciktilar(db):
    q = Queue.load(db)
    q.done("yazi", "y1", "g", {"status": "editor_review", "baslik": "Az suyla mısır", "govde": "Giriş.\n\nÇözüm\nSu çiçeklenmeye ayrıldı.\n\nÖneriler\nBaşla."})
    q.done("cozum", "c1", "g", {"status": "editor_review", "baslik": "Kaba yem açığı", "govde": "Yem pahalı."})
    q.done("yazi", "y2", "g", {"status": "reddedildi", "baslik": "Gitmeyen", "govde": "x"})
    q.save()


BIRLES = {"tur": "birlestir", "ad": "Az suyla silajlık yem", "dayanak": ["Ç1", "Ç2"], "fikir": "Az suyla yetişen silajlık ürün kaba yem açığını kapatabilir.",
          "arama": "deficit irrigation silage forage", "boyut": "uretim", "neden": "iki sonuç birleşiyor"}


def test_kendi_urettiklerini_gorur_ve_birlestirip_yeni_sonuc_ister(ortam):
    """Editör yönü (22 Aralık 2026): "ürettiklerinden farklı sonuçlar çıkarmaya devam etsin"."""
    _ciktilar(ortam / "h.duckdb")
    r, rota = _calis(ortam, BIRLES)
    gorulen = rota.birlesim["urettiklerimiz"]
    assert gorulen == rota.yuk["urettiklerimiz"] and r["birlesim"] == 1
    assert {c["baslik"] for c in gorulen} == {"Az suyla mısır", "Kaba yem açığı"} and [c["no"] for c in gorulen] == ["Ç1", "Ç2"]
    assert next(c["oz"] for c in gorulen if c["tur"] == "yazı").startswith("Su çiçeklenmeye ayrıldı"), "yazının çözüm bölümü taşınır"
    konu = json.loads((ortam / "havuz.json").read_text(encoding="utf-8"))["konular"][r["istenen"][0]["hedef"]]
    assert konu["dayanak"] == ["c1", "y1"] and konu["fikir"] == BIRLES["fikir"] and konu["durum"] == "aranacak" and konu["isteyen"] == arastirma_havuzu.ISTEYEN
    r, rota = _calis(ortam, {**BIRLES, "arama": "sorghum drought feed", "dayanak": ["Ç2", "Ç1"]}, simdi=T0 + timedelta(hours=2))
    assert r["elenen"][0]["neden"] == "bu çıktılar daha önce birleştirildi" and rota.yuk["onceki_talepler"][0]["sonuc"] == "aranacak, 0 yayın"
    assert rota.birlesim["birlestirilmis"] == [["Az suyla mısır", "Kaba yem açığı"]] or rota.birlesim["birlestirilmis"] == [["Kaba yem açığı", "Az suyla mısır"]]


def test_birlestirme_ayri_cagridir_hatasi_talepleri_dusurmez(ortam):
    """22 Aralık 2026 denemesi: uzun talimatın içinde bir madde iken yapay zekâ 19 çıktıyı gördü, hiçbirini birleştirmedi."""
    assert "birlestir" not in tm.SISTEM.replace("birlestirilmis", "")
    r, rota = _calis(ortam, YAYIN)
    assert not hasattr(rota, "birlesim"), "iki çıktı yokken çağrı harcanmaz"
    _ciktilar(ortam / "h.duckdb")
    r, _ = _calis(ortam, {**YAYIN, "arama": "goat milk cheese market"}, BIRLES, simdi=T0 + timedelta(hours=2), birlesim_hatasi="HTTP 500")
    assert [t["tur"] for t in r["istenen"]] == ["yayin"] and r["birlesim_hatasi"] == "HTTP 500"
    assert len(json.loads((ortam / "talep.json").read_text(encoding="utf-8"))["talepler"]) == 2


@pytest.mark.parametrize("degis, neden", [({"dayanak": ["Ç1", "Ç1"]}, "en az iki"), ({"dayanak": ["Ç1", "Ç99"]}, "en az iki"), ({"dayanak": "Ç1"}, "en az iki"),
                                          ({"fikir": "olur"}, "fikir yazılmamış")])
def test_birlestirme_iki_gercek_ciktiya_dayanir(ortam, degis, neden):
    _ciktilar(ortam / "h.duckdb")
    r, _ = _calis(ortam, {**BIRLES, **degis})
    assert r["istenen"] == [] and neden in r["elenen"][0]["neden"]


def test_talep_masasi_her_dongude_calisir():
    metin = (KOK / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert re.search(r'^periyot talep_masasi "\$TALEP_SAAT" timeout "\$TALEP_SURE" ', metin, re.M) and re.search(r"^KISA_SURE=300 TALEP_SURE=300 TALEP_SAAT=1 ", metin, re.M)
    assert re.findall(r"TALEP_SAAT=(\d+)", metin) == ["1", "6"] and "if yerel_gerek; then KISA_SURE=1800 TALEP_SURE=3000 TALEP_SAAT=6 " in metin, "yalnız yavaş yerel modelde seyrekleşir"
