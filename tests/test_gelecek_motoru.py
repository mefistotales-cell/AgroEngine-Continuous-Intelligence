"""Gelecek motoru ve birleşim eleği: senaryo kurulur, ihtiyaç hipoteze ve yazıya gider; milyonlarca birleşimden denenmemişi seçilir (ağ ve model yok)."""
from datetime import date
from itertools import islice
import json
from pathlib import Path
import random
import sqlite3
import subprocess
import sys
import time

import pytest

from app import birlesim_elegi as be, gelecek_motoru as gm, hipotez_motoru as hm, knowledge, makale, ogrenme_defteri as od, panel_besleme, senaryo_sinama as ss, uygulanabilirlik, yazi_masasi
from app.analysis_queue import Queue
from tests.ornek_yazi import UYGUN, yazi

GUN = date(2026, 12, 24)
KELIME = ["pınar", "yaprak", "tohum", "keçiler", "ambar", "bahçe", "yonca", "kovan", "fidelik", "pancar", "zeytin", "balık"]


def _yayin(i, baslik, cumle, ulke="TR"):
    return knowledge.entry("research", f"r{i}", {"title": baslik, "subjects": ["wheat"], "finding": cumle, "location": ulke, "design": "d", "doi": f"10.1/{i}", "year": 2022,
                                                 "finding_type": "olculmus_etki"}, [f"https://doi.org/10.1/{i}"], "science")


def _senaryo(i=0, **degis):
    k = KELIME[i % len(KELIME)] + " " + KELIME[(i // len(KELIME) + i + 1) % len(KELIME)]
    return {"baslik": f"Suyu paylaşan {k} yılları", "dunya": f"Çekiliş böyle sürerse {k} için ayrılan su dünyanın kurak bölgelerinde azalabilir.",
            "turkiye": "İç Anadolu'da kuyuya bağlı çiftçi daha az suyla üretmek zorunda kalabilir.", "kurum": "Kooperatif",
            "ihtiyac": f"{k.capitalize()} için sıra bilinmiyor, karar gecikiyor.", "neden": "Herkes suyu aynı gün istiyor; sıra yazılmadığı için güçlü pompa önce çekiyor, zayıf parsel kuruyor.", "sinama": "Kurak ve yağışlı yılların sulama kayıtları yan yana konur; fark çıkmazsa senaryo düşer.", "sistem": "Sırayla bırakılan su ile alışılmış düzen yan yana konur; hasatta ölçülen fark geri yazılır.", "fikir": "Köyün tarlaları tek bir su defterinde toplanır, dayanıklı parsel suyunu ötekine sırayla bırakabilir.",
            "bugun": "İki komşu parselde suyu sırayla bırakan düzen alışılmış düzenle karşılaştırılır, hasat tartılır.", "isaret": "Kuyuların yaz ortasında daha erken çekilmesi izlenir.",
            "yanlislayan": "Kuyu düzeyi birkaç kurak yılda da düşmezse senaryo yanlış çıkar.", "dayanak": ["B1", "B2"], "arama": "groundwater irrigation sharing",
            "hipotez": f"Suyu {k} ile sırayla paylaşan komşu parsellerde toplam hasadın korunması beklenir.", "uygulama": f"Sırayla {k} suyu", "uygulama_arama": "alternate field irrigation",
            "halkalar": [{"iddia": "Kısa susuzluk buğdayda hasadı az düşürür.", "arama": "short drought wheat yield"}, {"iddia": "Bırakılan su öteki parselde hasadı artırır.", "arama": "irrigation transfer maize response"}],
            "kayit": None, "kullanilan_ders": [], "dersten": "", **degis}


class Model:
    def __init__(self, uret):
        self.uret, self.istek, self.n = uret, [], 0

    def __call__(self, p, system=None, validate=None, **ek):
        p = json.loads(p)
        self.istek.append(p)
        out = []
        for h in p["yerler"]:
            no = [y.split(":")[0] for y in h["yayinlar"]][:2]
            bak = [y.split(":")[0] for y in h["denenenler"]][:1]
            out.append({"no": h["no"], **self.uret(self.n), "dayanak": no, **({"kullanilan_ders": bak, "dersten": "Önceki sonuç tutmadığı için sıra değiştirildi."} if bak else {})})
            self.n += 1
        return json.dumps({"senaryolar": out}, ensure_ascii=False)


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [])  # arama testinin dışında dizin boş döner
    d = tmp_path / "h.duckdb"
    knowledge.store(d, [_yayin(1, "Drought and wheat yield", "Drought reduced wheat yield by 20%."), _yayin(2, "Water scarcity and maize", "Water scarcity reduced maize yield by 38%.")], "2026-12-01")
    return d


def test_iki_motor_ayni_tur_adini_kullanir():
    assert gm.TUR == hm.GELECEK


def test_yuz_binlerce_yer_gezilir_art_arda_gelen_benzemez():
    ilk = list(islice(gm.yerler(), 3000))
    assert gm.yer_sayisi() >= 5_000_000 and len({x[0] for x in ilk}) == 3000, "hiçbir yer iki kez gelmez"
    dongu = ilk[:gm.ISTEK * gm.YER]
    assert len(dongu) >= 72 and {x[4] for x in dongu} == {5, 10, 20} and len({x[5][0] for x in dongu}) >= 25
    assert len({x[1][0] for x in dongu}) >= 40 and len({x[2][0] for x in dongu}) >= 20 and len({x[3][0] for x in dongu}) >= 35, "bir döngü bile geniş bakar"
    assert all(len({x[2][2], x[3][2], x[5][2]} - {"ortak"}) < 2 for x in ilk), "ahır işi buğdaya, budama süt sığırına düşmez"


def test_senaryo_yazilir_yinelenmez_ikinci_dongu_yeni_yere_gecer(db, tmp_path):
    z = Model(_senaryo)
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=z)
    assert len(r["yeni"]) == 12 == r["toplam"]["senaryo"] and r["publish_enabled"] is False and "tahmin ya da bulgu değildir" in r["etiket"]
    assert all(len(p["ornek_basliklar"]) == gm.BASLIK for p in z.istek) and z.istek[0]["ornek_basliklar"] != z.istek[1]["ornek_basliklar"], "örnekler istekten isteğe döner"
    liste = (tmp_path / "o" / "gelecek-listesi.md").read_text(encoding="utf-8")
    assert "(12 madde)" in liste and liste.count("Sorun: ") == liste.count("Neden: ") == liste.count("Çözüm (yeni fikir): ") == liste.count("Sistem: ") == liste.count("Senaryo: ") == 12
    r2 = gm.calistir(tmp_path / "o", db, db, istek=1, rota=(z2 := Model(_senaryo)))
    assert not r2["yeni"] and list(r2["elenen"]) == ["bu ihtiyaç daha önce yazıldı"], "aynı ihtiyaç ikinci kez girmez"
    yer = lambda z: {(h["gidis"], h["alan"], h["is"], h["kosul"], h["kac_yil_sonra"]) for p in z.istek for h in p["yerler"]}
    assert not yer(z) & yer(z2)
    assert not any("su defterinde" in json.dumps(e["payload"], ensure_ascii=False) for e in knowledge.latest(db)), "senaryo hazineye bilgi diye girmez"


def test_anlamsiz_dusen_yer_atlanir_yeniden_sorulmaz(db, tmp_path):
    atla = lambda p, **ek: json.dumps({"senaryolar": [{"no": h["no"], "atla": "bağ yok"} for h in json.loads(p)["yerler"]]})
    r = gm.calistir(tmp_path / "o", db, db, istek=1, rota=atla)
    assert (r["atlanan"], r["toplam"]["senaryo"], r["elenen"]) == (6, 0, {})
    z = Model(_senaryo)
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=z)
    ilk = [x[0] for x in islice(gm.yerler(), 12)]
    assert [f"{h['gidis']}|{h['alan']}|{h['is']}|{h['kosul']}|{h['kac_yil_sonra']}" for h in z.istek[0]["yerler"]] == ilk[6:]


def test_binlerce_kayitta_yineleme_denetimi_hizlidir():
    y = gm.Yazilmis(f"Kooperatif {a} {b} {c} hangi sırayla korunur bilmiyor." for a in KELIME for b in KELIME for c in KELIME)
    b = time.monotonic()
    assert all(y.var("Kooperatif yaprak yonca zeytin hangi sırayla korunur bilmiyor.") for _ in range(20)) and not y.var("Süt birliği yaz gecesinde ahırın neden serinlemediğini ayıramıyor.")
    assert time.monotonic() - b < 5


def test_saglayici_arizasi_hucrenin_hakkini_yemez(db, tmp_path):
    def bozuk(p, **ek):
        raise RuntimeError("geçersiz JSON")
    r = gm.calistir(tmp_path / "o", db, db, istek=2, rota=bozuk)
    assert len(r["hatalar"]) == 2 and not r["yeni"] and not [t for t in Queue.load(db).tasks.values() if t["kind"] == gm.TUR]


@pytest.mark.parametrize("degis,neden", [
    ({"dunya": "Sıcaklık yüzde 20 artabilir, su da buna bağlı olarak azalabilir."}, "senaryoda rakam var"),
    ({"dunya": "Kuyuların kuruması kaçınılmaz görünüyor, su dünyanın her yerinde azalacak."}, "kesinlik bildiriyor"),
    ({"bugun": "İki parselde yeni bir fungisit denenir ve hastalık sayılarak karşılaştırılır."}, "ilaç, hormon ya da GDO denemesi öneriyor"),
    ({"kurum": "uzaylılar"}, "kurum listede yok"),
    ({"fikir": ""}, "eksik ya da çok kısa: fikir"),
    ({"neden": ""}, "eksik ya da çok kısa: neden"),
    ({"sinama": ""}, "eksik ya da çok kısa: sinama"),
])
def test_kod_kapisi(degis, neden):
    assert gm.suz(_senaryo(**degis), {}, gm.Yazilmis()) == (None, neden)


def test_rakam_gecen_cumle_cikar_fikir_kalir():
    temiz = _senaryo()["neden"]
    s, _ = gm.suz(_senaryo(neden=temiz + " Bu kayıp yüzde 30 kadardır."), {}, gm.Yazilmis())
    assert s["neden"] == temiz


def test_uydurma_yayin_numarasi_dayanak_olmaz():
    s, _ = gm.suz(_senaryo(dayanak=["B1", "B99", "B1"]), {"B1": "10.1/1"}, gm.Yazilmis())
    assert s["dayanak"] == ["10.1/1"]


def test_gelecek_ihtiyaci_hipotezin_malzemesidir_tek_basina_dayanak_olmaz(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    g, yayin = hm.gelecekler(Queue.load(db)), hm.dizin(knowledge.latest(db, kinds=["research"]))
    m = hm.malzeme(yayin, [], {}, 1, GUN, gelecek=g)
    n = [x for x in m if x["no"].startswith("N")]
    assert len(n) == hm.IHTIYAC and "yıl sonra" in n[0]["metin"] and "karar gecikiyor" in n[0]["metin"]
    v = {"dayanak": ["N1", "N2"], "hipotez": "Suyu sırayla bırakan iki komşu parselde toplam hasadın korunması beklenir.", "curuten": "Toplam hasat alışılmış düzenden az çıkarsa.",
         "uygulama": "Sırayla sulama düzeni", "uygulama_arama": "alternate field irrigation", "halkalar": [
             {"iddia": "Kısa susuzluk buğdayda hasadı az düşürür.", "arama": "short drought wheat yield"}, {"iddia": "Bırakılan su öteki parselde hasadı artırır.", "arama": "irrigation transfer maize response"}]}
    assert hm.suz(v, m, {})[1].endswith("gelecek ihtiyacı tek başına dayanak olmaz")
    h, _ = hm.suz({**v, "dayanak": ["N1", "B1"]}, m, {})
    r = {"yeni": [], "elenen": hm.Counter()}
    hepsi = {}
    hm.ekle(hepsi, [{**v, "dayanak": ["N1", "B1"]}], m, GUN, r)
    assert h and r["gelecekten_dogan"] == 1
    kullanilan = next(k for k in next(iter(hepsi.values()))["dayanak"] if k.startswith("gelecek:"))
    assert kullanilan not in [x["kimlik"] for x in hm.malzeme(yayin, [], hepsi, 1, GUN, gelecek=g)], "üstüne hipotez kurulmamış ihtiyaç öne geçer"


def test_yayina_dayanan_senaryo_yaziya_konu_olur_dayanmayan_olmaz(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    kuyruk = Queue.load(db)
    t = next(t for t in kuyruk.tasks.values() if t["kind"] == gm.TUR)
    t["result"]["dayanak"] = ["10.1/1", "10.1/2"]
    for o in kuyruk.tasks.values():
        if o["kind"] == gm.TUR and o is not t:
            o["result"]["dayanak"] = ["10.1/1"]
    k, = gm.yazi_konulari(kuyruk, knowledge.latest(db))
    assert k["plan"] == "senaryo" and k["notlar"]["senaryo"]["dayanak"] == k["notlar"]["yeni_fikir"]["dayanak"] == "öneri" and len(k["ana"]) == 2
    assert "tahmin değildir" in k["senaryo"] and k["notlar"]["senaryo"]["kac_yil_sonra"] in ("beş yıl sonra", "on yıl sonra", "yirmi yıl sonra")
    assert makale.PLANLAR["senaryo"] == makale.PLANLAR["arastirma"], "senaryo malzemedir, yazının biçimi değişmez"


def test_senaryo_yazisi_panele_olasilik_notuyla_gider(db, tmp_path, monkeypatch):
    monkeypatch.setattr(uygulanabilirlik, "benzer_denemeler", lambda *a, **k: [])
    kuyruk = Queue.load(db)
    s, _ = gm.suz(_senaryo(), {"B1": "10.1/1", "B2": "10.1/2"}, gm.Yazilmis())
    kuyruk.done(gm.TUR, "kurak|buğday|10", "surum-1", {**s, "gidis": "kurak yıl", "alan": "buğday", "is": "sulama", "ufuk": 10})
    kuyruk.save()
    metin, sistem = yazi("senaryo", kaynak=(1, 2)), []

    def rota(yuk, system=None, validate=None):
        sistem.append(system)
        return json.dumps(metin)
    r = yazi_masasi.calistir(None, db, db, en_cok=1, rota=rota, denetci=lambda *a, **k: json.dumps(UYGUN))
    assert (r["senaryo_konusu"], r["senaryo_yazisi"]) == (1, 1), Queue.load(db).get("yazi", "gelecek|kurak|buğday|10")["last_error"]
    assert "BU YAZININ MALZEMESİDİR" in sistem[0]
    c = panel_besleme.adaylar(db)[0]
    assert c["category"] == "Gelecek senaryosu" and "10 YIL SONRASI" in c["tr_cukurova_eval"] and "tahmin ya da bulgu değildir" in c["source_verification_note"]


def test_panelde_deneme_ve_senaryo_ayri_yer_tutar():
    assert [panel_besleme._yer(k) for k in ("yazi|deneme|hip-1", "yazi|gelecek|x|y|5", "yazi|10.1/2", None)] == ["yazi|deneme|", "yazi|gelecek|", "", ""]


def test_yazilmis_ya_da_editoru_bekleyen_senaryo_siradaki_yeri_tutmaz():
    q = Queue(None)
    assert yazi_masasi._bekler(q, "gelecek|a", {})
    q.done(yazi_masasi.TUR, "gelecek|a", "x", {})
    assert not yazi_masasi._bekler(q, "gelecek|a", {}) and yazi_masasi._bekler(q, "gelecek|a", {f"{yazi_masasi.TUR}|gelecek|a": {}})


def _hipotezler(yol, senaryolar, durumlar):
    """Senaryolar hipotez motorundaki yoldan hipotez olur; sonuçları elle yazılır."""
    depo, hepsi = hm.Depo(yol), {}
    hm.senaryodan(hepsi, senaryolar, GUN)
    for ad, durum in durumlar.items():
        h = hepsi[hm.senaryo_kimligi(ad)]
        h.update(durum=durum, bitti="2026-12-24")
        for x in h["halkalar"]:
            x["sonuc"] = hm.CURUK if durum == hm.CURUTULDU else hm.DESTEK
    depo.yaz({"tur": 1, "birlesim": {}, "hipotezler": hepsi})
    depo.c.close()
    return hepsi


def test_sinav_yeni_gorevde_onceki_sonuca_bakilir(db, tmp_path):
    """Öğrenme sınavının 5. kaydı: "Motor hafızayı kullanmıyor. Yeni bir görevde önceki raporlara bakmıyor." Aynı görev hafızayla ve hafızasız verilir."""
    yol = tmp_path / "h.sqlite3"
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo), hipotezler=yol, gun=GUN)
    g = hm.gelecekler(Queue.load(db))
    tutan, tutmayan = list(g)[:2]
    hepsi = _hipotezler(yol, g, {tutan: hm.DESTEKLI, tutmayan: hm.CURUTULDU})
    assert len(hepsi) == 6 and all(h["durum"] == hm.ACIK for k, h in hepsi.items() if k not in (hm.senaryo_kimligi(tutan), hm.senaryo_kimligi(tutmayan))), "her senaryo sınamaya girer, seçilmeyi beklemez"
    yeni = "Gölgelik altında damlayan hat yalnız gece açılır; kök bölgesi serin kaldığı için bitki gündüzü daha az suyla geçirebilir."
    bos = tmp_path / "bos.duckdb"
    bos.write_bytes(db.read_bytes())
    r = gm.calistir(tmp_path / "o", db, db, istek=3, rota=(z := Model(lambda n: _senaryo(n + 6, fikir=yeni))), hipotezler=yol, gun=GUN)
    r0 = gm.calistir(tmp_path / "o0", bos, bos, istek=3, rota=(z0 := Model(lambda n: _senaryo(n + 6, fikir=yeni))), hipotezler=tmp_path / "yok.sqlite3", gun=GUN)
    verilen = lambda z: [(h, d) for p in z.istek for h in p["yerler"] for d in h["denenenler"]]
    assert r["defter"]["satir"] == r["defter"]["yeni"] == 2 and r["hafizasi_olan"] == r["hafizadan_ogrenen"] == len({id(h) for h, _ in verilen(z)}) >= 4
    assert any("tutmadı" in d for _, d in verilen(z)) or any("tuttu" in d for _, d in verilen(z))
    assert not verilen(z0) and r0["hafizasi_olan"] == r0["defter"]["satir"] == 0, "hafızasız kolda ders yoktur: fark hafızadan gelir"
    g = hm.gelecekler(Queue.load(db))
    assert g[tutan]["sonuc"]["hukum"] == od.TUTTU and g[tutmayan]["sonuc"]["hukum"] == od.TUTMADI, "sonuç senaryonun üstüne yazılır"
    ogrenen = {ad: s for ad, s in g.items() if s["ogrenilen"]}
    hm.senaryodan(hepsi, ogrenen, GUN)
    assert all(hepsi[hm.senaryo_kimligi(ad)]["kusak"] == 2 for ad in ogrenen), "dersten doğan iş bir sonraki kuşaktır"
    liste = (tmp_path / "o" / "gelecek-listesi.md").read_text(encoding="utf-8")
    assert "Sonuç: tutmadı" in liste and "Önceki denemeden öğrenilen: " in liste


def _ders(kimlik="hip-1", hukum=od.TUTMADI, tur="yayın", hipotez="Kurak yılda buğdayda sıralı sulama hasadı korur", neden="sıra tutmadı", yer=None, dayanak=(), fikir="", kaynak=("10.1/1",)):
    return od._kayit(kimlik, tur, hukum, hukum == od.TUTTU, hipotez, neden, kaynak, yer, dayanak, fikir=fikir)


def test_hafizaya_bakmayan_ve_tutmayan_cozumu_yineleyen_senaryo_gecmez():
    d = {"D1": _ders()}
    bak = {"kullanilan_ders": ["D1", "D9"], "dersten": "Önceki sonuç yüzünden sıra değişti."}
    assert gm.suz(_senaryo(), {}, gm.Yazilmis(), d)[1].startswith("hafızaya bakmamış")
    s, _ = gm.suz(_senaryo(**bak), {}, gm.Yazilmis(), d)
    assert s["ogrenilen"] == ["hip-1"] and s["dersten"], "uydurma numara sayılmaz"
    s, _ = gm.suz(_senaryo(dersten="O sonuç tarladan, bu iş ise depodan söz ediyor."), {}, gm.Yazilmis(), d)
    assert s["ogrenilen"] == [], "bakıp uymadığını söyleyen, öğrenmiş sayılmaz"
    assert gm.suz(_senaryo(**bak), {}, gm.Yazilmis(), {"D1": _ders(fikir=_senaryo()["fikir"])}) == (None, "tutmayan çözümü yineliyor")


def test_her_kayit_ayni_bicimde_ve_bagli():
    """2 ve 3: hipotez, koşul, kaynak, sonuç, neden; "kurak yılda buğdayda ne denedik" tek sorgudur."""
    k = _ders(hipotez="Adana'da kurak yılda buğdayda azaltılmış toprak işleme nemi korur", dayanak=["hip-0"])
    assert {"hipotez", "kosul", "kaynaklar", "hukum", "neden"} <= set(k) and k["kosul"]["urun"] == ["buğday"] and k["kosul"]["il"] == ["Adana"]
    baska = [_ders(f"hip-{i}", hipotez="Sağım hijyeni süt sığırında meme iltihabını azaltır") for i in range(2, 50)]
    assert [x["kimlik"] for x in od.ilgili("kurak yılda buğdayda ne denedik, ne çıktı", [*baska, k])] == ["hip-1"]
    assert {x["kimlik"] for x in od.ilgili("süt sığırı", [*baska, k])} == {"hip-2", "hip-3", "hip-4"}



def test_yalniz_kurak_sozcugu_ortak_diye_barbunya_sonucu_sut_sigirina_gelmez():
    """24 Aralık 2026, gerçek kayıtlarla: süt sığırının kurak yıl senaryosuna barbunyada örtü sonucu "ilgili" diye geliyordu."""
    k = _ders(hipotez="Barbunyada su tutan polimer ile organik malç kuraklık stresinde baklayı korur")
    assert not od.ilgili("süt sığırı arka arkaya kurak yıllar", [k])
    assert not od.ilgili("nohut kurak yıl", [k]) and od.ilgili("nohutta kuraklıkta damla sulama", [_ders(hipotez="Barbunyada damla sulama kuraklık stresinde baklayı korur")]), "başka ürüne ders, iki ayrı bağla taşınır"
    assert not od.karsitlar([_ders("hip-1", od.TUTTU, hipotez="Mısırda ekim sıklığı koçanı artırır"), _ders("hip-2", hipotez="Mısırda gece hasadı kaybı azaltır")])


def test_her_urun_ve_hayvan_ekiyle_ve_buyuk_harfle_taninir():
    """24 Aralık 2026: "arpada yağış" sorusu boş dönüyordu, "İncir:" kaydı incire bağlanmıyordu."""
    ad = lambda metin: {a for t, a in od.baglar(metin) if t in od.CANLI}
    for t, a, *_ in od.sozluk():
        if t in od.CANLI:
            buyuk = a[0].replace("i", "İ").replace("ı", "I").upper() + a[1:]
            assert a in ad(f"{buyuk}: kurak yıl"), a
            assert any(a in ad(f"{a}{ek} kurak yıl") for ek in ("da", "de", "ta", "te", "nda", "nde")), a
    assert "arpa" in ad("arpanın verimi") and "nar" not in ad("narenciye bahçesi") and "arpa" not in ad("arpacık soğan") and "üzüm" not in ad("çözüm")


def test_deftere_sorulan_soru_tek_sorguda_cevaplanir(tmp_path, capsys):
    d = od.Defter(yol := tmp_path / "h.sqlite3")
    d.ekle([_ders(), _ders("hip-2", hipotez="Kurak yılda nohutta erken ekim verimi korur")], GUN)
    d.kapat()
    od.main([str(yol), "kurak", "yılda", "buğdayda", "ne", "denedik"])
    cikti = capsys.readouterr().out
    assert "2 kayıttan 1 ilgili sonuç" in cikti and "sıralı sulama" in cikti and "nohut" not in cikti


def test_defter_yalniz_buyur_eski_sonuc_isaretlenir(tmp_path):
    yol = tmp_path / "h.sqlite3"
    d = od.Defter(yol)
    assert d.ekle([_ders()], GUN) == 1 and d.ekle([_ders()], GUN) == 0
    assert d.ekle([_ders(neden="yeni yayın da aynı yönde", kaynak=("10.1/1", "10.1/2"))], GUN) == 1
    assert d.ekle([_ders(hukum=od.TUTTU)], GUN) == 1 and d.ekle([_ders()], GUN) == 1, "eski hükme dönüş de yeni satırdır"
    for komut in ("DELETE FROM defter", "UPDATE defter SET hukum = 'x'", "DELETE FROM defter_bag", "UPDATE defter_isaret SET durum = 'x'"):
        with pytest.raises(sqlite3.IntegrityError, match="yalnız eklenir"):
            d.c.execute(komut)
    assert [x[0] for x in d.c.execute("SELECT durum FROM defter_isaret ORDER BY yeni")] == [od.SURUYOR, od.GECERSIZ, od.GECERSIZ]
    d.kapat()
    son, = od.oku(yol)  # yeniden açılınca sıfırlanmaz
    assert (son["hukum"], son["eski"], son["sira"]) == (od.TUTMADI, [od.TUTMADI, od.TUTTU], 4) and "önceki sonuç" in od.cumle(son)


def test_yeni_hipotez_tutanla_tutmayanin_farkindan_kurulur():
    """4: aynı yerde ayrı sonuç veren çift öğrenme turunda öne geçer; üstüne hipotez kurulunca yeri sıradakine kalır."""
    tutan, tutmayan = _ders("hip-1", od.TUTTU, hipotez="Kurak yılda buğdayda malç nemi korur"), _ders("hip-2", hipotez="Kurak yılda buğdayda derin sürüm nemi korur")
    uzak = _ders("hip-3", hipotez="Buzağıda erken ağız sütü ishali azaltır")
    cift = od.karsitlar([uzak, tutmayan, tutan])
    assert [(a["kimlik"], b["kimlik"]) for a, b, _ in cift] == [("hip-1", "hip-2")] and "buğday" in cift[0][2]
    m = hm.ogrenme_malzemesi({}, {}, 1, karsit=cift)
    assert [x["kimlik"] for x in m] == ["hip-1", "hip-2"] and all("KARŞITLIK 1" in x["metin"] for x in m)
    assert not hm.ogrenme_malzemesi({}, {"hip-9": {"dayanak": ["hip-1", "hip-2"], "durum": hm.ACIK, "halkalar": []}}, 1, karsit=cift)


def _halka(iddia, sonuc=None):
    return {"iddia": iddia, "aramalar": ["mulch soil moisture wheat"], "sonuc": sonuc, **({"okunan": ["10.1/1"], "kanit": [{"doi": "10.1/1", "yon": "olumlu", "alinti": "a"}]} if sonuc else {})}


def test_bilinen_iddia_yeniden_okunmaz_ters_iddia_ve_eskimis_kanit_okunur():
    ortak = {"dayanak": [], "kusak": 1, "kuruldu": "2026-12-24"}
    hepsi = {"hip-1": {**ortak, "durum": hm.DESTEKLI, "halkalar": [_halka("Malç örtüsü buğday tarlasında toprağın nemini artırır.", hm.DESTEK)]},
             "hip-2": {**ortak, "durum": hm.ACIK, "halkalar": [_halka("Malç örtüsü buğday tarlasında toprağın nemini artırır."), _halka("Malç örtüsü buğday tarlasında toprağın nemini azaltır.")]}}
    yeni = [{"doi": f"10.9/{i}", "baslik": "Mulch and soil moisture in wheat", "cumleler": ["Mulch increased soil moisture in wheat."], "metin": "", "olcum": True} for i in range(3)]
    asil, hm_bul = json.dumps(hepsi), hm.bul
    assert hm.hafizadan(hepsi, {}) == 1
    bilinen, ters = hepsi["hip-2"]["halkalar"]
    assert (bilinen["sonuc"], bilinen["hafizadan"], ters["sonuc"]) == (hm.DESTEK, "hip-1", None) and bilinen["kanit"]
    try:
        hm.bul = lambda x, y: yeni
        assert hm.hafizadan(json.loads(asil), {}) == 0, "hükümden sonra yeterince yeni yayın geldiyse iddia baştan sınanır"
    finally:
        hm.bul = hm_bul


def test_ogrenme_olculur():
    """6: ilgili sonucu olan yeni işlerin kaçı ona dayandı? Sonradan gelen sonuca bakmamış olmak kusur sayılmaz."""
    k = [_ders("hip-1") | {"gun": "2026-12-20"}]
    h = lambda gun, *dayanak: {"hipotez": "Kurak yılda buğdayda gece sulaması nemi korur", "kuruldu": gun, "dayanak": list(dayanak), "halkalar": [{"sonuc": hm.DESTEK, "hafizadan": "hip-1"}, {"sonuc": hm.CURUK}]}
    s = od.sinav({"a": h("2026-12-24", "hip-1"), "b": h("2026-12-24", "10.1/1"), "c": h("2026-12-19")}, k)
    assert s == {"hafizasi_olan_is": 2, "hafizayi_kullanan": 1, "sinanan_iddia": 6, "hafizadan_gelen_iddia": 3}


def test_sinanmayi_bekleyen_yigilinca_yeni_senaryo_yazilmaz(db, tmp_path, monkeypatch):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(_senaryo))
    monkeypatch.setattr(gm, "SINANMAMIS", 6)
    r = gm.calistir(tmp_path / "o", db, db, istek=5, rota=(z := Model(_senaryo)))
    assert not z.istek and r["sinanmayi_bekleyen"] == 6
    monkeypatch.setattr(gm, "SINANMAMIS", 12)
    gm.calistir(tmp_path / "o", db, db, istek=5, rota=(z := Model(lambda n: _senaryo(n + 6))))
    assert len(z.istek) == 1


def _kayitli(yol, etki):
    """On ilin yirmi iki yıllık buğday verimi: haziran sıcaklığı arttıkça verim `etki` kadar değişir."""
    zar, seri, iklim = random.Random(3), {}, {}
    yil = {y: zar.gauss(0, 1) for y in range(2003, 2027)}
    for n in range(10):
        for y in yil:
            for ay in range(1, 13):
                iklim["sıcaklık", f"İl{n}", y, ay] = 20 + (yil[y] if ay == 6 else 0) + zar.gauss(0, 0.2)
            seri.setdefault(("buğday", f"İl{n}"), {})[y] = 300 + etki * iklim["sıcaklık", f"İl{n}", y, 6] + zar.gauss(0, 2)
    return {k: {y: v for y, v in s.items() if 2004 <= y <= 2025} for k, s in seri.items()}, iklim


@pytest.mark.parametrize("etki,hukum", [(-20, od.TUTTU), (20, od.TUTMADI), (0, od.ZAYIF)])
def test_kayit_iddiasi_yazildigi_dongude_sinanir_sonucu_deftere_girer(db, tmp_path, monkeypatch, etki, hukum):
    seri, iklim = _kayitli(tmp_path, etki)
    monkeypatch.setattr(ss.km, "verim_oku", lambda *a, **k: (seri, {}))
    monkeypatch.setattr(ss.hk, "iklim_oku", lambda *a, **k: (iklim, iklim))
    (tmp_path / "tuik.duckdb").write_bytes(b"")
    kayit = {"urun": "buğday", "olcu": "sıcaklık", "ilk_ay": 6, "son_ay": 6, "onceki_yil": False, "yon": "azalır"}
    kos = lambda z: gm.calistir(tmp_path / "o", db, db, istek=1, rota=z, hipotezler=tmp_path / "h.sqlite3", tuik=tmp_path / "tuik.duckdb", gun=GUN)
    r = kos(z := Model(lambda n: _senaryo(n, kayit=kayit)))
    assert z.istek[0]["kayit_urunleri"] == ["buğday"] and (r["toplam"]["kayitla_sinanan"], r["defter"]["yeni"]) == (6, 6)
    s = next(iter(hm.gelecekler(Queue.load(db)).values()))
    assert hukum in s["sonuc"]["metin"] and (s["sonuc"]["hukum"] == od.TUTMADI) == (hukum == od.TUTMADI), "tutmayan kayıt senaryoyu düşürür; tutan tek başına çözümü kanıtlamaz"
    r = kos(Model(lambda n: _senaryo(n + 6)))
    assert (r["toplam"]["kayitla_sinanan"], r["defter"]["satir"], r["defter"]["yeni"]) == (6, 6, 0), "aynı sınav yinelenmez, ders kalır"


def test_uymayan_kayit_iddiasi_senaryoyu_dusurmez():
    s, _ = gm.suz(_senaryo(kayit={"urun": "moringa", "olcu": "sıcaklık", "ilk_ay": 6, "son_ay": 6, "yon": "artar"}), {}, gm.Yazilmis(), {}, ["buğday"])
    assert s and s["kayit"] is None


def test_sinamada_dusen_senaryo_yaziya_gitmez(db, tmp_path):
    gm.calistir(tmp_path / "o", db, db, istek=1, rota=Model(lambda n: _senaryo(n)))
    q = Queue.load(db)
    g = hm.gelecekler(q)
    ilk = next(iter(g))
    for s in g.values():
        s["dayanak"] = ["10.1/1", "10.1/2"]
    g[ilk]["sonuc"] = {"hukum": od.TUTMADI, "metin": "x"}
    assert {k["anahtar"] for k in gm.yazi_konulari(q, knowledge.latest(db))} == {f"gelecek|{ad}" for ad in g if ad != ilk}


def test_eksigi_arar_bulduğunu_hazineye_koyar_bulunamayani_bosluk_sayar(db, tmp_path, monkeypatch):
    aranan = []

    def ara(ist, sorgu, n=10, dil=None, yildan=2005):
        aranan.append(sorgu)
        return [{"baslik": f"{sorgu} field trial {i}", "ozet": f"{sorgu} was studied in a field trial. Groundwater irrigation sharing significantly increased yield by 18% compared with control.",
                 "doi": f"10.9/{len(aranan)}-{i}", "ulkeler": ["TR"], "yil": 2022, "dergi": "Field Crops Research", "url": ""} for i in range(4)] if "sharing" in sorgu else []
    monkeypatch.setattr(hm.mp, "openalex_ara", ara)
    monkeypatch.setattr(gm, "EKSIK", 30)
    monkeypatch.setattr(gm, "evren", lambda e=gm.evren(): {**e, "gidisler": e["gidisler"][:2]})
    monkeypatch.setattr(gm, "ISTEK", 1)
    say = lambda: sum(e["kind"] == "research" for e in knowledge.latest(db))
    once = say()

    def uret(n):
        return _senaryo(n, arama="groundwater irrigation sharing" if n % 2 else "unknown orchard idea")
    z = Model(uret)
    dayanaksiz = lambda p, **ek: json.dumps({"senaryolar": [{**v, "dayanak": []} for v in json.loads(z(p, **ek))["senaryolar"]]})
    dizinler = iter([be.Dizin, lambda y: lambda en: 0b1111])  # ikinci bakış: listenin adları hazinede var; yalnız dayanaksız senaryolar aranır
    monkeypatch.setattr(gm, "Dizin", lambda y: next(dizinler)(y))
    r = gm.calistir(tmp_path / "o", db, db, istek=1, rota=dayanaksiz)
    assert 4 <= r["aranan"] <= 6 and r["yeni_yayin"] >= 4 and say() == once + r["yeni_yayin"], "bulunan yayın hazineye girer"
    g = hm.gelecekler(Queue.load(db))
    bulunan, bosluk = [s for s in g.values() if s["bulunan"]], [s for s in g.values() if s["bosluk"]]
    assert len(bulunan) == len(bosluk) == 3 == r["bosluk"]
    assert len(gm.yazi_konulari(Queue.load(db), knowledge.latest(db))) == 3, "araştırınca yayını bulunan senaryo da yazıya malzeme olur"
    m = hm.malzeme({}, [], {}, 1, GUN, gelecek=g)
    assert {x["kimlik"] for x in m if x["no"] in ("N1", "N2", "N3")} == {f"gelecek:{k}" for k, s in g.items() if s["bosluk"]}, "kimsenin çalışmadığı yer öne geçer"


def test_eski_suzgecler_kendi_fikrimizi_durdurmaz(monkeypatch):
    monkeypatch.setattr(yazi_masasi.yazi_suzgeci, "uymayan_konu", lambda *a: "Türkiye'de yok")
    k = {"urun_metni": "moringa", "ana": []}
    assert yazi_masasi._uymayan({**k, "plan": "arastirma"}) and not any(yazi_masasi._uymayan({**k, "plan": p}) for p in ("deneme", "senaryo"))


@pytest.mark.parametrize("motor", ["gelecek_motoru", "hipotez_motoru", "deneme_masasi", "yazi_masasi", "birlesim_elegi", "talep_masasi", "senaryo_sinama", "ogrenme_defteri"])
def test_motor_tek_basina_acilir(motor):
    """Sunucu her motoru ayrı başlatır; testler hepsini birlikte yüklediği için dairesel içe aktarma görünmüyordu."""
    r = subprocess.run([sys.executable, "-c", f"import app.{motor}"], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]


# Birleşim eleği
def _hazine(tmp_path, *metinler):
    d = tmp_path / "e.duckdb"
    knowledge.store(d, [_yayin(i, b, b + " increased yield by 9%.") for i, b in enumerate(metinler, 1)], "2026-12-01")
    return hm.dizin(knowledge.latest(d, kinds=["research"]))


AYRI = ("Biochar in tomato under drought", "Biochar in pepper under drought", "Grafting of tomato under drought", "Grafting of melon under drought")


def test_elek_milyonlarca_birlesimden_ayri_ayri_calisilmis_birlikte_calisilmamisi_secer(tmp_path):
    r = be.ele(_hazine(tmp_path, *AYRI), [("kuraklık", "drought")])
    assert r["taranan"] > 500_000 and r["aday"] == 1
    x, = r["secilen"]
    assert (x["urun"], {x["a"], x["b"]}, x["hedef"]) == ("domates", {"biyokömür", "aşılı fide"}, "kuraklık") and 2 <= len(x["yayinlar"]) <= 4
    assert not be.ele(_hazine(tmp_path, *AYRI), [("kuraklık", "drought")], gorulen={x["kimlik"]})["secilen"], "aynı birleşim ikinci kez verilmez"


def test_birlikte_yayini_olan_birlesim_yeni_degildir(tmp_path):
    assert not be.ele(_hazine(tmp_path, *AYRI, "Biochar and grafting of tomato"), [("kuraklık", "drought")])["aday"]


def test_ayni_turden_iki_is_birlestirilmez(tmp_path):
    y = _hazine(tmp_path, "Compost in tomato under drought", "Compost in pepper under drought", "Vermicompost in tomato under drought", "Vermicompost in pepper under drought")
    assert not be.ele(y, [("kuraklık", "drought")])["aday"]


def test_dunyada_denenmis_birlesim_yapay_zekaya_gitmez(monkeypatch):
    x = {"arama": "tomato biochar grafting", "adlar": ["tomato", "biochar", "grafting"]}
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [{"baslik": "Tomato grafting with biochar", "ozet": ""}] * 3)
    assert hm.denenmis(x, object())
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [{"baslik": "Tomato grafting", "ozet": "drought"}] * 9)
    assert not hm.denenmis(x, object())


def test_elegin_sectigi_birlesim_hipotez_olur_ayni_birlesim_bir_daha_verilmez(tmp_path, monkeypatch):
    _hazine(tmp_path, *AYRI)
    db, durum, gorulen = tmp_path / "e.duckdb", tmp_path / "hip.sqlite3", []
    monkeypatch.setattr(hm.mp, "openalex_ara", lambda *a, **k: [])
    monkeypatch.setattr(hm, "siradaki", lambda tur: [])

    def rota(p, system=None, validate=None, **ek):
        p = json.loads(p)
        a = [m for m in p.get("malzeme", []) if m["no"].startswith("A")]
        gorulen.extend(m["metin"] for m in a)
        return json.dumps({"hipotezler": [{"dayanak": ["A1", "B1"], "hipotez": "Kurakta aşılı domates fidesiyle biyokömürün birlikte kök bölgesinde nemi uzun tutması beklenir.",
                                           "halkalar": [{"iddia": "Biyokömür toprağın nemini artırır.", "arama": "biochar soil moisture"}, {"iddia": "Aşılı fide derin kök yapar.", "arama": "grafted tomato rooting depth"},
                                                        {"iddia": "İkisi birlikte hasadı korur.", "arama": "grafted tomato biochar drought"}],
                                           "curuten": "Hasat ayrı uygulamalarla aynı çıkarsa.", "uygulama": "Aşılı fide ve biyokömür", "uygulama_arama": "grafted tomato biochar"}] if a else [], "yayinlar": [], "arama": "tomato"})
    kos = lambda: hm.calistir(None, db, durum, tmp_path / "havuz.json", rota=rota, denetci=rota, istemci=object(), gun=GUN)
    r = kos()
    assert r["birlesimden_dogan"] == 1 and r["taranan_birlesim"] > 50_000_000 and gorulen and gorulen[0].startswith("domates")
    assert set(r["hafiza_sinavi"]) == {"hafizasi_olan_is", "hafizayi_kullanan", "sinanan_iddia", "hafizadan_gelen_iddia"} and r["defter"]["satir"] == r["toplam"]["durum"].get(hm.BOSLUK, 0), "biten sonuç aynı döngüde deftere girer"
    gorulen.clear()
    assert kos()["birlesimden_dogan"] == 0 and not gorulen
