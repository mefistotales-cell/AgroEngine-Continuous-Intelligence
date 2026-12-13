import json
from datetime import datetime, timedelta, timezone

from app import tob_belge as tb
from app import tob_envanter as te

SIMDI = datetime(2026, 12, 13, 12, tzinfo=timezone.utc)
PDF = b"%PDF-1.7 TAGEM bugday raporu"


class Etiket:
    def __init__(self, v):
        self.value = v


class Prov:
    def __init__(self, p):
        self.page_no = p


class Df:
    def __init__(self, rows):
        self.columns, self._rows = rows[0], rows[1:]

    def astype(self, _):
        return self

    @property
    def values(self):
        return self

    def tolist(self):
        return self._rows


class Oge:
    def __init__(self, label, text="", page=1, rows=None):
        self.label, self.text, self.prov, self._rows = Etiket(label), text, [Prov(page)], rows

    def export_to_dataframe(self, doc=None):
        return Df(self._rows)


class Belge:
    def __init__(self, ogeler):
        self.ogeler = ogeler

    def iterate_items(self):
        return [(o, 0) for o in self.ogeler]


def ornek_belge():
    return Belge([
        Oge("title", "Çukurova Koşullarında Buğdayda Azaltılmış Toprak İşlemenin Verim ve Maliyete Etkisi", 1),
        Oge("text", "Doğu Akdeniz Tarımsal Araştırma Enstitüsü, Adana, 2023.", 1),
        Oge("section_header", "ÖZET", 1),
        Oge("text", "Bu çalışmanın amacı, Adana ili Ceyhan ilçesinde buğday üretiminde azaltılmış toprak işlemenin verim ve maliyete etkisini belirlemektir.", 1),
        Oge("section_header", "2. MATERYAL VE YÖNTEM", 2),
        Oge("text", "Deneme tesadüf blokları deneme desenine göre 4 tekerrürlü olarak tarla koşullarında yürütülmüştür. "
                     "Kontrol parseli olarak geleneksel toprak işleme kullanılmıştır. Dekara 16 kg N gübre uygulanmıştır.", 2),
        Oge("section_header", "BULGULAR VE TARTIŞMA", 3),
        Oge("text", "Azaltılmış toprak işlemede dane verimi 612,5 kg/da olarak belirlenmiştir. "
                     "Üretim maliyeti dekara 1.250 TL azalmıştır. Uygulamalar arasındaki fark istatistiki olarak önemli bulunmuştur (p<0,05).", 3),
        Oge("table", page=3, rows=[["Uygulama", "Verim (kg/da)", "Maliyet (TL/da)"],
                                    ["Geleneksel", "580,1", "9.800"], ["Azaltılmış", "612,5", "8.550"]]),
        Oge("table", page=4, rows=[["Not"], ["-"]]),
        Oge("section_header", "SONUÇ VE ÖNERİLER", 4),
        Oge("text", "Sonuçlar tek yıl verisine dayandığından sınırlıdır. Azaltılmış toprak işleme Çukurova'da üreticilere önerilmektedir.", 4),
        Oge("section_header", "KAYNAKLAR", 5),
        Oge("text", "Yılmaz, A. 2019. Toprak işleme. Ankara. Verim 999 kg/da arttı. Kaya, B. 2019. Gübreleme. Kaya, C. 2019.", 5),
    ])


class Kural:
    reason = "robots.txt okundu"

    def __init__(self, yasak=()):
        self.yasak = yasak

    def can_fetch(self, a, u):
        return not any(y in u for y in self.yasak)


def hazir(tmp_path, adresler):
    durum = tmp_path / "d.sqlite3"
    db = tb.baglan(durum)
    for i, (u, kid, il) in enumerate(adresler):
        db.execute("INSERT INTO belge VALUES (?,?,?,?,?,?,?)", (u, kid, il, "pdf", "Buğday raporu", f"2026-12-0{i + 1}", "x"))
    db.commit()
    db.close()
    return durum


def test_alanlar_turkce_bolum_desen_verim_ekonomi_sinirlilik(tmp_path):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://arastirma.tarimorman.gov.tr/tagem/Belgeler/a.pdf", "tagem", "Adana"),
                             ("https://adana.tarimorman.gov.tr/Belgeler/kopya.pdf", "il-01", "Adana"),
                             ("https://ornek.com/x.pdf", "il-01", "Adana"),
                             ("https://dsi.gov.tr/x.pdf", "dsi", None)])
    indirilen = []

    def indir(url, meta):
        indirilen.append(url)
        return {"status": "yeni", "data": PDF, "meta": {"sha256": "s", "status": "yeni", "etag": '"e1"'}}

    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c={**c, "belge_isleme": {**c["belge_isleme"], "parti": 10}}, indir=indir,
                      donustur=lambda data, cfg: ornek_belge(), robots_for=lambda u: Kural(("dsi.gov.tr",)), iller=["Adana", "Mersin"])
    # kapsam dışı (.gov.tr değil) ve robots yasaklı adres indirilmez
    assert "https://ornek.com/x.pdf" not in indirilen and "https://dsi.gov.tr/x.pdf" not in indirilen
    assert out["belge"]["islenen_benzersiz"] == 1 and out["belge"]["islenen_adres"] == 2 and out["belge"]["mukerrer_orani_yuzde"] == 50.0
    db = tb.baglan(durum)
    al = json.loads(db.execute("SELECT alanlar FROM islenen").fetchone()[0])
    assert al["baslik"].startswith("Çukurova Koşullarında Buğdayda")
    assert al["urunler"] == ["wheat"] and al["bolge"]["metindeki_iller"] == ["Adana"] and "Adana/Ceyhan" in al["bolge"]["metindeki_ilceler"]
    assert al["tarih"]["yil"] == 2023 and al["kurum"].startswith("TAGEM")
    assert al["amac"] and al["yontem"]["bolum_bulundu"] and {d["etiket"] for d in al["yontem"]["desen"]} >= {"tesadüf blokları", "tarla denemesi"}
    assert al["kontrol_grubu"] and al["girdiler"]
    v = al["verim"][0]
    assert "612,5 kg/da" in v["metin"] and v["sayfa"] == 3
    assert al["ekonomik"] and al["anlamlilik"] and al["sinirliliklar"] and al["uygulanabilirlik"]
    # kaynakçadaki sayı bulgu sayılmaz
    assert not any("999" in x["metin"] for x in al["verim"])
    assert al["lisans"] == "belgede belirtilmemiş" and al["kaynak"].endswith("a.pdf")
    # sayısal kayıtlar: etiket + sütun başlığı + birim; okunamayan tablo doğrulamada
    rows = db.execute("SELECT etiket, sutun_basligi, ham, deger, birim, il, yil, urunler FROM sayisal ORDER BY satir, sutun").fetchall()
    assert ("Geleneksel", "Verim (kg/da)", "580,1", "580.1", "kg/da", "Adana", 2023, '["wheat"]') in rows
    assert ("Azaltılmış", "Maliyet (TL/da)", "8.550", "8550", "TL/da", "Adana", 2023, '["wheat"]') in rows
    assert out["dogrulama_nedenleri"].get("tablo okunamadı (satır ya da hücre yok)") == 1
    p = {x["id"]: x for x in out["pilotlar"]}
    assert p["bugday-maliyet"]["islenen_belge"] == 1 and p["kuraklik-cesit"]["kanitlar"] == "kanıt gerekli (işlenmiş belge yok)"
    assert out["publish_enabled"] is False


def test_degismeyen_belge_yeniden_islenmez_docling_hatasi_dogrulamada(tmp_path):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://adana.tarimorman.gov.tr/Belgeler/a.pdf", "il-01", "Adana"),
                             ("https://adana.tarimorman.gov.tr/Belgeler/b.pdf", "il-01", "Adana")])
    cagri = []

    def donustur(data, cfg):
        cagri.append(1)
        if b"bozuk" in data:
            raise RuntimeError("tablo yapısı çözülemedi")
        return ornek_belge()

    def indir(url, meta):
        if meta:  # ikinci çalışma: koşullu istek 304
            return {"status": "değişmedi", "data": None, "meta": {**meta, "status": "değişmedi"}}
        return {"status": "yeni", "data": PDF + (b"bozuk" if url.endswith("b.pdf") else b""), "meta": {"sha256": url, "status": "yeni"}}

    k = dict(c=c, indir=indir, donustur=donustur, robots_for=lambda u: Kural(), iller=["Adana"])
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, **k)
    assert out["belge"]["durum"] == {"islendi": 1, "hata": 1}
    assert any(n.startswith("Docling okuyamadı") for n in out["dogrulama_nedenleri"])
    # işlenen belge bir sonraki çalışmada seçilmez; hatalı belge 14 gün sonra yeniden denenir
    out2 = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(hours=7), **k)
    assert out2["calisma"]["secilen"] == 0 and len(cagri) == 2
    out3 = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(days=15), **k)
    assert out3["calisma"]["secilen"] == 1 and out3["calisma"]["sonuclar"][0]["durum"] == "degismedi" and len(cagri) == 2


def test_pdf_yerine_sayfa_aşılmaz_ve_docling_yoksa_atlanir(tmp_path, monkeypatch):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://adana.tarimorman.gov.tr/Belgeler/a.pdf", "il-01", "Adana")])
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c=c, robots_for=lambda u: Kural(), iller=["Adana"],
                      indir=lambda u, m: {"status": "yeni", "data": b"<html>giris</html>", "meta": {}},
                      donustur=lambda d, cfg: (_ for _ in ()).throw(AssertionError("çağrılmamalı")))
    assert out["belge"]["durum"] == {"pdf_degil": 1}
    monkeypatch.setattr(tb, "docling_var", lambda: False)
    monkeypatch.setattr(tb, "calistir", lambda *a, **k: (_ for _ in ()).throw(AssertionError("çalışmamalı")))
    assert tb.main([str(tmp_path / "o"), "--durum", str(durum)]) is None


def test_birimsiz_ya_da_etiketsiz_hucre_dogrulamaya_gider():
    kay, dog = tb.sayisal_kayitlar([{"index": 1, "page": 2, "rows": [["İl", "2023", "2024"], ["Adana", "1.234", "1.300"], ["", "5", "6"]]}], "k", 100)
    assert len(kay) == 4 and all(k["birim"] is None for k in kay)
    assert {d["neden"] for d in dog} == {"birim yok", "satır etiketi yok"}


def test_konu_arastirmaci_sure_ve_motor_entegrasyonu(tmp_path):
    from app import arastirma_yurutucu as ay
    c = te.yapilandirma()
    belge = ornek_belge()
    belge.ogeler.insert(2, Oge("text", "Proje Yürütücüsü: Dr. Ayşe Yılmaz, Dr. Mehmet Kaya", 1))
    belge.ogeler.insert(6, Oge("text", "Deneme 2021-2023 yılları arasında iki yıl süreyle yürütülmüştür.", 2))
    durum = hazir(tmp_path, [("https://arastirma.tarimorman.gov.tr/tagem/Belgeler/eski.pdf", "tagem", None),
                             ("https://arastirma.tarimorman.gov.tr/tagem/Belgeler/2022-rapor.pdf", "tagem", "Adana")])
    sira = []

    def indir(url, meta):
        sira.append(url)
        return {"status": "yeni", "data": PDF + url.encode(), "meta": {"sha256": url}}

    k = dict(c={**c, "belge_isleme": {**c["belge_isleme"], "parti": 1}}, indir=indir, donustur=lambda d, cfg: belge,
             robots_for=lambda u: Kural(), iller=["Adana"])
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, **k)
    assert sira == ["https://arastirma.tarimorman.gov.tr/tagem/Belgeler/2022-rapor.pdf"]  # 2010-2026 önce
    db = tb.baglan(durum)
    al = json.loads(db.execute("SELECT alanlar FROM islenen").fetchone()[0])
    assert al["arastirmacilar"][0]["metin"].startswith("Dr. Ayşe Yılmaz")
    assert "2021-2023 yılları" in al["deneme_suresi"][0]["metin"]
    assert {"gubreleme", "uretim_maliyeti", "toprak_verimliligi"} <= set(al["konular"])
    assert out["kayit"]["bilimsel_arastirma"] == 1 and out["kapsam"]["ilce"] == 1 and out["kapsam"]["konular"]["gubreleme"] == 1
    # aynı başlıklı ikinci belge (farklı içerik) aynı köken grubunda: bağımsız sayılmaz
    tb.calistir(tmp_path / "o", durum, simdi=SIMDI, **k)
    kan = tb.kanitlar(durum, ["wheat"])
    assert len(kan["belgeler"]) == 2 and kan["bagimsiz_koken"] == 1
    assert tb.kanitlar(durum, ["cotton"])["belgeler"] == [] and tb.kanitlar(tmp_path / "yok.sqlite3")["bagimsiz_koken"] == 0
    # bilim motoru TOB belgelerini okur ve kaynağını yazar
    eski = ay.TOB_DURUM
    try:
        ay.TOB_DURUM = str(durum)
        m = ay.motor_bilim({"urunler": ["wheat"], "anahtar_kelimeler": []})
    finally:
        ay.TOB_DURUM = eski
    assert m["bulgu"]["tob_tagem"]["bagimsiz_koken"] == 1 and not m["eksik"]
    assert any(x["tur"] == "kurumsal_rapor" for x in m["kaynaklar"])
