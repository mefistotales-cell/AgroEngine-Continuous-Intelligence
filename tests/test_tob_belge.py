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


def test_pdf_yerine_sayfa_aşılmaz_ve_cozumleyici_ve_kunye_yoksa_atlanir(tmp_path, monkeypatch):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://adana.tarimorman.gov.tr/Belgeler/a.pdf", "il-01", "Adana")])
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c=c, robots_for=lambda u: Kural(), iller=["Adana"],
                      indir=lambda u, m: {"status": "yeni", "data": b"<html>giris</html>", "meta": {}},
                      donustur=lambda d, cfg: (_ for _ in ()).throw(AssertionError("çağrılmamalı")))
    assert out["belge"]["durum"] == {"pdf_degil": 1}
    # #419 §4: Docling yoksa pdfplumber yedeği ve künye özetleri çalışır; hiçbiri yoksa adım istek göndermeden atlanır.
    monkeypatch.setattr(tb, "docling_var", lambda: False)
    monkeypatch.setattr(tb, "pdfplumber_var", lambda: False)
    monkeypatch.setattr(tb, "KUNYE", tmp_path / "yok.jsonl.gz")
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


# ---------- #419: OpenAlex künye kuyruğu, lisans kuralı, hız sınırı, ortam hatası, pdfplumber, özet bilgisi ----------

def kunye_dosyasi(tmp_path, kayitlar):
    import gzip
    yol = tmp_path / "k.jsonl.gz"
    with gzip.open(yol, "wt", encoding="utf-8") as f:
        for k in kayitlar:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    return yol


def kn(i, lisans="cc-by", acik=True, pdf=True, yil=2020, kurumlar=("I1",), **ek):
    return {"openalex": f"W{i}", "doi": f"10.1/{i}", "baslik": f"Buğday çalışması {i}", "yil": yil, "dergi": "Dergi",
            "lisans": lisans, "acik_erisim": acik, "pdf": f"https://dergi{i}.org/{i}.pdf" if pdf else None,
            "kurumlar": list(kurumlar), "adres_eslesmesi": [], "geri_cekildi": False, **ek}


def test_kunye_kuyrugu_cc_once_kapali_eklenmez_yayinci_alani_kapsamda_kunye_ve_kullanim_yazilir(tmp_path):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://adana.tarimorman.gov.tr/Belgeler/2021-site.pdf", "il-01", "Adana")])
    yol = kunye_dosyasi(tmp_path, [kn(1, lisans=None), kn(2, lisans="cc-by"), kn(3, acik=False, pdf=False, lisans=None),
                                   kn(4, lisans="publisher-specific-oa"), kn(5, geri_cekildi=True)])
    db = tb.baglan(durum)
    assert tb.kunye_yukle(db, SIMDI, yol) == 3  # kapalı ve geri çekilmiş eklenmez
    assert tb.kunye_yukle(db, SIMDI, yol) == 0  # ikinci kez eklenmez
    sira = [r[0] for r in tb.bekleyenler(db, SIMDI, 10)]
    assert sira[0] == "https://dergi2.org/2.pdf" and sira[1].endswith("2021-site.pdf")  # CC önce, kurum belgesi, sonra yalnız bilgi
    assert set(sira[2:]) == {"https://dergi1.org/1.pdf", "https://dergi4.org/4.pdf"}
    db.close()
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c={**c, "belge_isleme": {**c["belge_isleme"], "parti": 2}},
                      indir=lambda u, m: {"status": "yeni", "data": PDF + u.encode(), "meta": {}}, donustur=lambda d, cfg: ornek_belge(),
                      robots_for=lambda u: Kural(), iller=["Adana"], kunye_yolu=yol, ozet_getir=lambda u: {"results": []},
                      uyku=lambda s: None)
    assert [r["durum"] for r in out["calisma"]["sonuclar"]] == ["islendi", "islendi"]
    db = tb.baglan(durum)
    al = {u: json.loads(a) for u, a in db.execute("SELECT url, alanlar FROM islenen")}
    a = al["https://dergi2.org/2.pdf"]
    assert a["kunye"]["doi"] == "10.1/2" and a["kunye"]["baglanti"] == "https://doi.org/10.1/2" and a["kullanim"] == "cc"
    assert a["lisans"] == "cc-by" and a["cozumleyici"] == "docling"
    assert all(len(x["metin"]) <= 300 for k in ("amac", "verim", "ekonomik") for x in a[k])  # kısa alıntı
    assert a["tablolar"][0] == {"no": 1, "sayfa": 3, "satir": 3, "sutun": 3}  # tablo yeri; hücre kopyalanmaz
    k = out["kunye"]
    assert k["kuyrukta"] == 3 and k["kullanim"] == {"cc": 1, "yalniz_bilgi": 2} and k["islenen_pdf"] == 1
    assert k["sayisal_veri_cikan_belge"] == 1


def test_kullanim_notu_lisanssiz_ve_cc_disi_yalniz_bilgi():
    assert tb.kunye_alanlari(("W1", None, "B", 2020, "D", None, "yalniz_bilgi", "[]", "[]"))["kullanim"] == \
        "lisans: belirtilmemiş; kullanım: yalnız bilgi"
    a = tb.kunye_alanlari(("W1", None, "B", 2020, "D", "publisher-specific-oa", "yalniz_bilgi", '["I1"]', '["tmo"]'))
    assert a["kullanim"] == "lisans: publisher-specific-oa; kullanım: yalnız bilgi"
    assert a["kunye"]["baglanti"] == "https://openalex.org/W1" and a["kunye"]["adres_eslesmesi"] == ["tmo"]


def test_retry_after_alan_adini_bu_calismada_kapatir_hiz_siniri_ve_ortam_hatasi(tmp_path):
    import urllib.error
    c = te.yapilandirma()
    # a.* adresleri yıl taşır (2010-2026 önce), b.* taşımaz: sıra a, a, b, b kalır (alan karıştırma öncelik grubu içinde).
    durum = hazir(tmp_path, [("https://a.tarimorman.gov.tr/Belgeler/2021-1.pdf", "il-01", None),
                             ("https://a.tarimorman.gov.tr/Belgeler/2021-2.pdf", "il-01", None),
                             ("https://b.tarimorman.gov.tr/Belgeler/3.pdf", "il-01", None),
                             ("https://b.tarimorman.gov.tr/Belgeler/4.pdf", "il-01", None)])
    istek, uyku = [], []

    def indir(url, meta):
        istek.append(url)
        if "a.tarim" in url:
            raise urllib.error.HTTPError(url, 429, "x", {"Retry-After": "172800"}, None)
        return {"status": "yeni", "data": PDF + url.encode(), "meta": {}}

    def donustur(d, cfg):
        raise OSError("LocalEntryNotFoundError: cannot find the requested files in the huggingface cache (ds4sd/docling-models)")

    cc = {**c, "belge_isleme": {**c["belge_isleme"], "parti": 4, "alan_araligi_sn": 5}}
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c=cc, indir=indir, donustur=donustur, robots_for=lambda u: Kural(),
                      iller=[], uyku=uyku.append)
    s = [r["durum"] for r in out["calisma"]["sonuclar"]]
    assert s == ["hata", "ertelendi", "ortam_hatasi"]  # ortam hatasında kalan belge denenmez
    assert istek == ["https://a.tarimorman.gov.tr/Belgeler/2021-1.pdf", "https://b.tarimorman.gov.tr/Belgeler/3.pdf"]
    assert out["calisma"]["sonuclar"][0]["retry_after"] == 172800
    assert out["dogrulama_nedenleri"] == {}  # ortam hatası belge hatası değil
    db = tb.baglan(durum)
    d = dict(db.execute("SELECT url, sonraki_deneme FROM dosya").fetchall())
    assert d["https://a.tarimorman.gov.tr/Belgeler/2021-1.pdf"].startswith("2026-12-15")  # Retry-After 2 gün
    assert d["https://b.tarimorman.gov.tr/Belgeler/3.pdf"].startswith("2026-12-14")  # ortam: 1 gün
    assert tb.ortam_hatasi_mi(OSError("huggingface hub unreachable")) and not tb.ortam_hatasi_mi(ValueError("bozuk PDF"))


def test_hiz_siniri_ayni_alan_adinda_bekler():
    zaman = [0.0]
    uyku = []
    h = tb.Hiz(10, uyku=lambda s: (uyku.append(s), zaman.__setitem__(0, zaman[0] + s)), saat=lambda: zaman[0])
    h.bekle("x.org")
    zaman[0] += 3
    h.bekle("x.org")
    h.bekle("y.org")
    assert uyku == [7.0]


def _pdf(satirlar):
    """Tek sayfalı, metin tabanlı en küçük PDF (Helvetica, ASCII)."""
    akis = "BT /F1 11 Tf 50 780 Td " + " ".join(f"({s}) Tj 0 -16 Td" for s in satirlar) + " ET"
    nesneler = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
                f"<< /Length {len(akis)} >>\nstream\n{akis}\nendstream", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, yer = b"%PDF-1.4\n", []
    for i, n in enumerate(nesneler, start=1):
        yer.append(len(out))
        out += f"{i} 0 obj\n{n}\nendobj\n".encode()
    x = len(out)
    out += f"xref\n0 {len(nesneler) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{y:010d} 00000 n \n".encode() for y in yer)
    out += f"trailer\n<< /Size {len(nesneler) + 1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF\n".encode()
    return out


def test_docling_yoksa_pdfplumber_metin_tabanli_pdf(monkeypatch):
    import pytest
    pytest.importorskip("pdfplumber")
    monkeypatch.setattr(tb, "docling_var", lambda: False)
    c = te.yapilandirma()
    bloklar, tablolar, y = tb.cozumle(_pdf(["Wheat tillage trial", "Results", "Grain yield was 612.5 kg/da in reduced tillage plots."]),
                                      tb._cfg(c))
    assert y == "pdfplumber" and tablolar == []
    assert {"kind": "heading", "text": "Results", "page": 1} in bloklar
    assert any("612.5 kg/da" in b["text"] and b["page"] == 1 for b in bloklar if b["kind"] == "text")


def test_ozet_bilgisi_kapali_erisim_once_ozet_metni_saklanmaz(tmp_path):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [])
    yol = kunye_dosyasi(tmp_path, [kn(1, yil=2024), kn(2, acik=False, pdf=False, lisans=None, yil=2019), kn(3, yil=2025)])
    istek = []
    ozet = "Bu çalışmanın amacı buğday üretiminde azotlu gübrenin etkisini belirlemektir. Dane verimi 612,5 kg/da olarak bulunmuştur."
    ters = {}
    for i, k in enumerate(ozet.split()):
        ters.setdefault(k, []).append(i)

    def getir(url):
        istek.append(url)
        return {"results": [{"id": "https://openalex.org/W2", "abstract_inverted_index": ters}, {"id": "https://openalex.org/W3"}]}

    db = tb.baglan(durum)
    r = tb.ozet_bilgileri(db, {**c, "belge_isleme": {**c["belge_isleme"]}}, SIMDI, 2, getir, yol, uyku=lambda s: None)
    assert r == {"secilen": 2, "sorulan": 2, "ozetli": 1, "hata": None}
    assert "W2%7CW3" in istek[0] or "W2|W3" in istek[0]  # kapalı önce, sonra en yeni yıl
    assert "mailto" not in istek[0]
    rows = {o: (k, json.loads(a)) for o, k, a in db.execute("SELECT openalex, kullanim, alanlar FROM ozet_bilgi")}
    k, a = rows["W2"]
    assert k == "kapalı erişim: yalnız künye ve özet bilgisi" and a["ozet_var"]
    assert "612,5 kg/da" in a["bilgi"]["verim"][0]["metin"] and a["bilgi"]["urunler"] == ["wheat"]
    assert a["bilgi"]["kaynak"] == "https://doi.org/10.1/2"
    assert ozet not in json.dumps(a, ensure_ascii=False) or len(ozet) <= 300  # özet metni bütün olarak saklanmaz
    assert not rows["W3"][1]["ozet_var"] and rows["W3"][1]["bilgi"] is None
    assert tb.ozet_bilgileri(db, c, SIMDI, 5, getir, yol, uyku=lambda s: None)["secilen"] == 1  # yalnız kalan W1


def test_docling_modelleri_kurulumda_bir_kez_iner_hata_ortam_hatasi(tmp_path):
    cagri = []

    def indir(output_dir, with_layout=True, with_tableformer=True, with_code_formula=True, with_rapidocr=True):
        cagri.append((output_dir, with_layout, with_tableformer, with_code_formula, with_rapidocr))

    hedef = tmp_path / "docling-modeller"
    assert tb.modelleri_indir(hedef, indir) == 0
    assert cagri == [(hedef, True, True, False, False)]  # OCR ve formül modelleri indirilmez; tanınmayan seçenek gönderilmez
    durum = tb.model_durumu(tmp_path / "tob-erisim.sqlite3")
    assert durum["durum"] == "tamam" and durum["klasor"] == str(hedef)

    def bozuk(output_dir, **k):
        raise OSError("Connection error: huggingface.co unreachable")

    assert tb.modelleri_indir(hedef, bozuk) == 1
    durum = tb.model_durumu(tmp_path / "tob-erisim.sqlite3")
    assert durum["durum"] == "ortam_hatasi" and "huggingface" in durum["hata"]
    assert tb.model_durumu(tmp_path / "yok" / "x.sqlite3") is None


def test_bootstrap_docling_editor_karariyla_kurulur_modeller_bir_kez_ve_dongu_cevrimdisi():
    kok = te.ROOT
    b = (kok / "scripts/server/bootstrap.sh").read_text(encoding="utf-8")
    assert (kok / "deploy/server/docling-enabled").read_text(encoding="utf-8").startswith("Editör kararı")
    i = b.index("deploy/server/docling-enabled ]")
    assert i < b.index("install -m 644 /opt/agroengine/app/deploy/server/docling-enabled /etc/agroengine/docling-enabled") \
        < b.index("requirements-pdf.txt") < b.index("modelleri_indir(\"/var/lib/agroengine/docling-modeller\")")
    assert "ortam hatası: docling modelleri indirilemedi" in b and "runuser -u agroengine" in b
    c = (kok / "scripts/server/cycle.sh").read_text(encoding="utf-8")
    assert c.index('DOCLING_ARTIFACTS_PATH="$STATE/docling-modeller" HF_HUB_OFFLINE=1') < c.index("step tob_belge")


def test_iki_sutunlu_sayfa_once_sol_sonra_sag_okunur():
    import pytest
    pytest.importorskip("pdfplumber")
    import io
    import pdfplumber
    sol = ["Left column one", "Left column two", "Left column three"]
    sag = ["Right column one", "Right column two", "Right column three"]
    akis = " ".join(f"BT /F1 11 Tf {x} {780 - 16 * i} Td ({t}) Tj ET" for x, satir in ((50, sol), (320, sag)) for i, t in enumerate(satir))
    veri = _pdf([]).replace(b"BT /F1 11 Tf 50 780 Td  ET", akis.encode()).replace(b"/Length 25", f"/Length {len(akis)}".encode())
    with pdfplumber.open(io.BytesIO(veri)) as pdf:
        metin = tb._sayfa_metni(pdf.pages[0]).splitlines()
    assert metin == sol + sag


def test_kuyruk_ayni_oncelikte_alan_adlarini_karistirir(tmp_path):
    adresler = [(f"https://{a}/2020-{i}.pdf", "k", None) for i, a in enumerate(["a.org"] * 5 + ["b.org"] * 2)]
    db = tb.baglan(hazir(tmp_path, adresler))
    secilen = [r[0].split("/")[2] for r in tb.bekleyenler(db, SIMDI, 4)]
    assert secilen == ["a.org", "b.org", "a.org", "b.org"]


# ---------- doğrulama kuyruğu: çıkarma düzeltmeleri ve ön tarama ----------
def _t(rows, caption="", index=1, page=3):
    return {"index": index, "page": page, "rows": rows, "caption": caption}


def test_genotip_kodlu_ilk_sutun_satir_etiketi_olur():
    kay, dog = tb.sayisal_kayitlar([_t([["GN", "Fruit Weight (g)", "Yield (kg/da)"], ["15", "212,4", "5.120"],
                                        ["1105-W", "198,0", "4.870"], ["Geleneksel", "5", "6"]])], "k", 100)
    assert [k["etiket"] for k in kay[:4]] == ["GN 15", "GN 15", "GN 1105-W", "GN 1105-W"]
    assert kay[4]["etiket"] == "Geleneksel"  # metin etiketin önüne başlık eklenmez
    assert [k["birim"] for k in kay[:2]] == ["g", "kg/da"] and all(k["birim_kaynagi"] == "sutun_basligi" for k in kay)
    assert dog == []


def test_tanimlayici_olmayan_sayisal_ilk_sutun_hala_etiketsiz():
    kay, dog = tb.sayisal_kayitlar([_t([["Değer", "Verim (kg/da)"], ["15", "212"], ["16", "230"]])], "k", 100)
    assert all(k["etiket"] is None for k in kay) and {d["neden"] for d in dog} == {"satır etiketi yok"}


def test_cok_katli_baslik_ve_birim_mirasi_soldan_doldurma():
    rows = [["GN", "Control", "", "50% Irrigation", ""],
            ["", "Fruit Weight (g)", "", "Fruit Weight (g)", ""],
            ["", "1st Harv", "2nd Harv", "1st Harv", "2nd Harv"],
            ["15", "210", "190", "150", "140"],
            ["32", "220", "200", "160", "150"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert len(kay) == 8 and dog == []
    assert kay[1]["sutun_basligi"] == "Control / Fruit Weight (g) / 2nd Harv"
    assert kay[3]["sutun_basligi"] == "50% Irrigation / Fruit Weight (g) / 2nd Harv"
    assert all(k["birim"] == "g" for k in kay) and kay[0]["satir"] == 3


def test_docling_sira_numarali_sutun_adlari_baslik_sayilmaz():
    rows = [["0", "1", "2"], ["Çeşit", "Verim (kg/da)", "Protein (%)"], ["Ceyhan 99", "612,5", "12,1"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert [(k["sutun_basligi"], k["birim"]) for k in kay] == [("Verim (kg/da)", "kg/da"), ("Protein (%)", "%")]
    assert kay[0]["etiket"] == "Ceyhan 99" and dog == []


def test_istatistik_satiri_isaretlenir_silinmez():
    rows = [["Çeşit", "Verim (kg/da)"], ["Ceyhan 99", "612"], ["LSD (0.05)", "35,2"], ["CV (%)", "8,4"], ["Mean", "580"]]
    kay, _ = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert [k["tur"] for k in kay] == ["bulgu", "istatistik", "istatistik", "istatistik"]
    assert kay[1]["etiket"] == "LSD (0.05)"


def test_yil_sutununda_birim_uydurulmaz_ve_parantez_ici_yil_birim_degil():
    kay, dog = tb.sayisal_kayitlar([_t([["İl", "2023", "Üretim (2024)"], ["Adana", "1.234", "1.300"]],
                                       caption="Tablo 1. İllere göre üretim (ton)")], "k", 100)
    assert all(k["birim"] is None for k in kay) and {d["neden"] for d in dog} == {"birim yok"}
    # D21 aday: yalnız açıkça açılırsa ve başlıkta tek açık birim varsa tablo başlığından alınır
    kay2, dog2 = tb.sayisal_kayitlar([_t([["İl", "2023"], ["Adana", "1.234"]], caption="Üretim (ton)")], "k", 100, baslik_birimi=True)
    assert kay2[0]["birim"] == "ton" and kay2[0]["birim_kaynagi"] == "tablo_basligi" and dog2 == []
    kay3, _ = tb.sayisal_kayitlar([_t([["İl", "2023"], ["Adana", "1.234"]], caption="Üretim (ton) ve verim (kg/da)")], "k", 100,
                                  baslik_birimi=True)
    assert kay3[0]["birim"] is None


def test_on_tarama_siniflari_incelenecek_tablo_ve_not(tmp_path):
    db = tb.baglan(tmp_path / "d.sqlite3")
    tablolar = [_t([["Değer", "A", "B"], ["1", "5", "6"], ["2", "7", "8"], ["3", "9", "10"]], index=1),   # etiket yok ×6
                _t([["İl", "2023", "Verim (kg/da)"], ["Adana", "5", "6"]], index=2),                    # 2023: birim yok
                _t([["Çeşit", "Verim (kg/da)"], ["LSD", "3"]], index=3),                                # istatistik ama birimli
                _t([["Çeşit", "Ağırlık"], ["LSD", "3"], ["A", "4"]], index=4),                          # istatistik, birim yok
                _t([["x"]], index=5)]                                                                   # okunamadı
    kay, dog = tb.sayisal_kayitlar(tablolar, "kk", 100)
    for k in kay:
        db.execute("INSERT INTO sayisal VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                   (k["anahtar"], "kk", None, None, "[]", None, k["tablo"], k["sayfa"], k["satir"], k["sutun"], k["etiket"],
                    k["sutun_basligi"], k["ham"], k["deger"], k["birim"], "https://x.org/a.pdf"))
    for d in dog:
        db.execute("INSERT INTO dogrulama VALUES (?,?,?,?,?,?,?)", ("kk", "https://x.org/a.pdf", d["neden"], d.get("tablo"),
                                                                   d.get("sayfa"), d.get("anahtar"), "t"))
    ot = tb.on_tarama(db)
    assert ot["kuyruk_satiri"] == len(dog) == 10
    assert ot["incelenecek_tablo"] == 4
    assert ot["siniflar"] == {"tablo_okunamadi": 1, "istatistik_satiri": 1, "etiket_yok_tanimlayici_olabilir": 6,
                              "birim_ust_baslikta_olabilir": 1, "birim_belgede_yok": 1, "insan_incelemesi": 0}
    assert ot["en_buyuk_tablolar"][0] == {"url": "https://x.org/a.pdf", "tablo": 1, "sayfa": 3, "satir": 6}
    assert "doğrulama değildir" in ot["not"]
    c = te.yapilandirma()
    r = tb.rapor(db, c, {})
    assert r["dogrulama_on_tarama"]["not"] == tb.ON_TARAMA_NOTU and r["kayit"]["dogrulama_kuyrugu"] == 10
    assert r["ayristirici"]["yeniden_isleme_parti"] == 0 and r["ayristirici"]["tablo_basligi_birimi"] is False


def test_eski_surumlu_belge_yalniz_acikca_acilirsa_kosulsuz_yeniden_islenir(tmp_path):
    c = te.yapilandirma()
    url = "https://adana.tarimorman.gov.tr/Belgeler/a.pdf"
    durum = hazir(tmp_path, [(url, "il-01", "Adana")])
    istekler = []

    def indir(url_, meta):
        istekler.append(dict(meta or {}))
        if meta and meta.get("etag"):
            return {"status": "değişmedi", "data": None, "meta": {**meta, "status": "değişmedi"}}
        return {"status": "yeni", "data": PDF, "meta": {"sha256": "x", "etag": "e1", "status": "yeni"}}

    k = dict(indir=indir, donustur=lambda d, cfg: ornek_belge(), robots_for=lambda u: Kural(), iller=["Adana"])
    tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c=c, **k)
    db = tb.baglan(durum)  # eski sürümü taklit et: sürüm alanı yok, kayıtlar eski
    al = json.loads(db.execute("SELECT alanlar FROM islenen").fetchone()[0])
    al.pop("ayristirici_surumu")
    db.execute("UPDATE islenen SET alanlar=?", (json.dumps(al),))
    db.execute("INSERT INTO dogrulama VALUES (?,?,?,?,?,?,?)", (db.execute("SELECT sha256 FROM islenen").fetchone()[0], url,
                                                               "satır etiketi yok", 1, 3, "eski", "t"))
    db.commit()
    db.close()
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(days=8), c=c, **k)
    assert out["calisma"]["yeniden_isleme_secilen"] == 0 and out["ayristirici"]["eski_surumlu_belge"] == 1  # varsayılan kapalı
    c2 = json.loads(json.dumps(c))
    c2["belge_isleme"]["yeniden_isleme_parti"] = 1
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(days=9), c=c2, **k)
    assert out["calisma"]["yeniden_isleme_secilen"] == 1
    assert out["calisma"]["sonuclar"][-1]["durum"] == "yeniden_islendi" and istekler[-1].get("etag") is None
    assert out["ayristirici"]["eski_surumlu_belge"] == 0 and out["belge"]["islenen_benzersiz"] == 1
    # eski "satır etiketi yok" satırı silindi, mükerrer yok; kalan tek satır örnekteki okunamayan tablo
    assert out["kayit"]["sayisal"] == 4 and out["dogrulama_nedenleri"] == {"tablo okunamadı (satır ya da hücre yok)": 1}
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(days=10), c=c2, **k)
    assert out["calisma"]["yeniden_isleme_secilen"] == 0


def test_birim_kabi_koseli_parantez_ve_birim_olmayan_parantez():
    assert tb._birim("Content [g · kg -1 ]") == "g · kg -1"
    assert tb._birim("Initial weight (g)") == "g" and tb._birim("Temperature (°C)") == "°C"
    assert tb._birim("Tank 1 (large fish)") is None and tb._birim("Örnek (n=3)") is None and tb._birim("Üretim (2024)") is None
    assert tb._birim("Yield kg ha-1") is None  # üs gösterimi kap dışında: "kg" tek başına yanlış birim olur
    assert tb._birim("Polymorphism %") == "%" and tb._birim("Çukurova'da verim") is None and tb._birim("50% Irrigation") is None


def test_ara_baslik_birimi_degistirir_celiskide_birim_secilmez():
    rows = [["Ingredient", "FO", "SO"],
            ["", "Content [g · kg -1 ]", "Content [g · kg -1 ]"],
            ["Fish meal", "300", "300"],
            ["", "Proximate composition [%]", "Proximate composition [%]"],
            ["Crude protein", "45.54", "45.62"],
            ["Gross energy [kJ · g -1 ]", "22.28", "22.28"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    birim = {(k["etiket"], k["sutun_basligi"]): (k["birim"], k["birim_kaynagi"]) for k in kay}
    assert birim[("Fish meal", "FO")] == ("g · kg -1", "ara_baslik")
    assert birim[("Crude protein", "SO")] == ("%", "ara_baslik")
    assert birim[("Gross energy [kJ · g -1 ]", "FO")] == (None, None)
    assert [d["neden"] for d in dog] == ["birim çelişkili (başlık ve satır)"] * 2


def test_sira_sutunu_ve_tanimlayici_ikinci_sutun():
    rows = [["N", "GN", "Verim (kg/da)"], ["1", "405-A", "612"], ["2", "15", "580"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert [(k["etiket"], k["sutun"], k["birim"]) for k in kay] == [("GN 405-A", 2, "kg/da"), ("GN 15", 2, "kg/da")] and dog == []


def test_birlesik_hucreli_tabloda_birim_atanmaz():
    rows = [["GN", "Verim (g)", "Ağırlık (g)"], ["15", "212 190", "30"], ["32", "14.7 22.7", "31"], ["36", "5 6", "32"],
            ["74", "11", "33"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert kay and all(k["birim"] is None for k in kay)
    assert {d["neden"] for d in dog} == {"tablo yapısı şüpheli (birleşik hücre)"}
    # ± ile yazılan değerler birleşik hücre sayılmaz
    kay2, dog2 = tb.sayisal_kayitlar([_t([["GN", "Verim (g)", "A (g)"], ["15", "212 ± 3", "30"], ["32", "1 ± 2", "31"],
                                          ["36", "5 ± 6", "32"]])], "k", 100)
    assert all(k["birim"] == "g" for k in kay2) and dog2 == []


def test_bosluklu_birlesik_hucre_sayi_sayilmaz_olcu_yuksekligi_birim_degil():
    assert tb.hucre_sayisi("1 2 3 4 5") is None and tb.hucre_sayisi("14.7 22.7") is None
    assert tb.hucre_sayisi("1 234") == "1234" and tb.hucre_sayisi("812 356", supheli=True) is None
    assert tb.hucre_sayisi("612,5") == "612.5"
    assert tb._birim("Rüzgar hızı (2 m)") is None and tb._birim("Derinlik (0-20 cm)") is None
    assert tb._birim("Sıcaklık ( o C)") == "o C"


def test_ortalama_hata_ve_onemlilik_harfi_okunur_birim_ve_kelime_okunmaz():
    assert tb.hucre_ayristir("30.20 ± 0.48") == {"deger": "30.2", "sapma": "0.48", "onem": None}
    assert tb.hucre_ayristir("39 ± 0.24 a,b") == {"deger": "39", "sapma": "0.24", "onem": "a,b"}
    assert tb.hucre_ayristir("10.67 ± 0.57a")["onem"] == "a" and tb.hucre_ayristir("1.2 +/- 0.3")["sapma"] == "0.3"
    assert tb.hucre_ayristir("612,5 bc") == {"deger": "612.5", "sapma": None, "onem": "bc"}
    assert tb.hucre_ayristir("7.1**")["onem"] == "**"
    for h in ("5 kg", "1 2 3", "p < 0.05", "NS", "+12.29"):
        assert tb.hucre_ayristir(h) is None, h


def test_ortalama_hatali_satir_baslik_sayilmaz():
    rows = [["Parameter", "FO", "SO"], ["Initial weight [g]", "30.20 ± 0.48", "30.21 ± 0.44"],
            ["Weight gain [%]", "166.95 ± 9.07 a", "164.70 ± 10.8 b"], ["SGR", "1.10 ± 0.04", "1.11 ± 0.03"]]
    kay, dog = tb.sayisal_kayitlar([_t(rows)], "k", 100)
    assert [k["sutun_basligi"] for k in kay[:2]] == ["FO", "SO"]  # veri satırı başlığa karışmaz
    assert [(k["etiket"], k["deger"], k["sapma"], k["onem"], k["birim"]) for k in kay[:4]] == [
        ("Initial weight [g]", "30.2", "0.48", None, "g"), ("Initial weight [g]", "30.21", "0.44", None, "g"),
        ("Weight gain [%]", "166.95", "9.07", "a", "%"), ("Weight gain [%]", "164.7", "10.8", "b", "%")]
    assert [d["neden"] for d in dog] == ["birim yok", "birim yok"]  # SGR: birim yazmıyor


def test_ozet_429_alinan_partiler_korunur_kisa_retry_after_bir_kez_beklenir(tmp_path):
    import urllib.error
    from email.message import Message
    c = te.yapilandirma()
    durum = hazir(tmp_path, [])
    yol = kunye_dosyasi(tmp_path, [kn(i, yil=2020) for i in range(1, 121)])  # 3 parti (50+50+20)

    def h(ra):
        m = Message()
        m["Retry-After"] = str(ra)
        return urllib.error.HTTPError("https://api.openalex.org/works", 429, "Too Many", m, None)
    yanitlar = [{"results": []}, h(5), {"results": []}, h(3600)]
    bekle = []

    def getir(url):
        y = yanitlar.pop(0)
        if isinstance(y, Exception):
            raise y
        return y
    db = tb.baglan(durum)
    r = tb.ozet_bilgileri(db, c, SIMDI, 120, getir, yol, uyku=bekle.append)
    assert r["secilen"] == 120 and r["sorulan"] == 100 and "Retry-After 3600" in r["hata"]
    assert 5 in bekle and 3600 not in bekle  # kısa bekleme bir kez; uzun beklenmez
    assert db.execute("SELECT count(*) FROM ozet_bilgi").fetchone()[0] == 100  # sorulmayan 20 sonraki çalışmaya kalır
    r2 = tb.ozet_bilgileri(db, c, SIMDI, 120, lambda u: {"results": []}, yol, uyku=lambda s: None)
    assert r2["secilen"] == 20 and r2["hata"] is None


def test_sure_asimi_belge_hatasi_sayilmaz_ve_butce_yetmezse_yeni_belge_baslamaz(tmp_path):
    c = te.yapilandirma()
    durum = hazir(tmp_path, [("https://adana.tarimorman.gov.tr/Belgeler/a.pdf", "il-01", "Adana"),
                             ("https://adana.tarimorman.gov.tr/Belgeler/b.pdf", "il-01", "Adana")])

    def donustur(data, cfg):
        raise TimeoutError("Docling tek belge süre sınırı (5 sn)")
    indir = lambda url, meta: {"status": "yeni", "data": PDF, "meta": {"sha256": url, "status": "yeni"}}  # noqa: E731
    k = dict(indir=indir, donustur=donustur, robots_for=lambda u: Kural(), iller=["Adana"])
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI, c=c, **k)
    assert {r["durum"] for r in out["calisma"]["sonuclar"]} == {"sure_asimi"}
    assert out["kayit"]["dogrulama_kuyrugu"] == 0  # süre aşımı doğrulama kuyruğuna girmez
    db = tb.baglan(durum)
    assert {r[0] for r in db.execute("SELECT sonraki_deneme FROM dosya")} == {(SIMDI + timedelta(days=1)).isoformat(timespec="seconds")}
    c2 = json.loads(json.dumps(c))
    c2["belge_isleme"]["en_az_kalan_sn"] = c2["belge_isleme"]["butce_sn"] + 1  # bütçe yetmiyor
    out = tb.calistir(tmp_path / "o", durum, simdi=SIMDI + timedelta(days=2), c=c2, **k)
    assert out["calisma"]["secilen"] == 2 and out["calisma"]["islenen"] == 0
    assert "alt_surec_tepe_mb" in out["kaynak_tuketimi"]


def test_docling_alt_surecte_sure_dolunca_sonlandirilir(monkeypatch):
    import time as _t

    from app.comparison import science_fulltext as sf

    class Havuz:
        def __init__(self):
            self.sonlandi = False

        def apply_async(self, f, args):
            class S:
                def get(self, timeout):
                    import multiprocessing
                    _t.sleep(0)
                    raise multiprocessing.TimeoutError()
            return S()

        def terminate(self):
            self.sonlandi = True

        def join(self):
            pass
    h = Havuz()

    class Baglam:
        def Pool(self, n, maxtasksperchild=None):  # noqa: N802
            return h
    import multiprocessing
    monkeypatch.setattr(multiprocessing, "get_context", lambda yontem: Baglam())
    try:
        sf.docling_isolated(b"%PDF", {}, 5)
        raise AssertionError("TimeoutError bekleniyordu")
    except TimeoutError as e:
        assert "5 sn" in str(e) and h.sonlandi
