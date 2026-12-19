"""app.sekil_verisi: değerleri bilinen, elle yazılmış vektörel PDF grafikleri (matplotlib gerekmez)."""
import pytest

from app import sekil_verisi as sv


@pytest.fixture(autouse=True)
def _pdfplumber_gerekli():
    # Modül düzeyi importorskip dosyanın tamamını tek atlama olarak gizlerdi; fixture içinde her test kendi adıyla SKIPPED görünür.
    pytest.importorskip("pdfplumber")

H = 400  # sayfa yüksekliği (PDF koordinatı alttan)


def _pdf(akis, tmp_path, ad="g.pdf"):
    akis = akis.encode("latin-1")
    nes = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
           b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 400] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
           b"<< /Length %d >>\nstream\n" % len(akis) + akis + b"\nendstream",
           b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, ofs = b"%PDF-1.4\n", []
    for i, n in enumerate(nes, 1):
        ofs.append(len(out))
        out += b"%d 0 obj\n" % i + n + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(nes) + 1) + b"".join(b"%010d 00000 n \n" % o for o in ofs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(nes) + 1, x)
    p = tmp_path / ad
    p.write_bytes(out)
    return p


def _yazi(x, y, t, boy=8):
    return f"BT /F1 {boy} Tf {x} {y} Td ({t}) Tj ET\n"


def _y_ekseni(degerler, y0=100, adim=40, x=60, tik=True):
    """Etiketin sağ kenarı x'te; y = y0 + i*adim (PDF koordinatı)."""
    s = ""
    for i, v in enumerate(degerler):
        y = y0 + i * adim
        s += _yazi(x - 4.5 * len(str(v)), y - 3, v)
        if tik:
            s += f"{x + 2} {y} m {x + 6} {y} l S\n"
    return s


def test_cubuk_grafigi_degerleri_ve_kategori_etiketleri(tmp_path):
    # Ölçek: y=100 -> 0, her 40 pt 10 birim. Çubuk tabanı y=100.
    akis = _y_ekseni(["0", "10", "20", "30"]) + "0.2 0.4 0.7 rg\n"
    for x, v in ((90, 12.5), (150, 27), (210, 5)):
        akis += f"{x} 100 30 {v * 4} re f\n"
    akis += "0 0 0 rg\n" + _yazi(98, 88, "N0") + _yazi(158, 88, "N1") + _yazi(218, 88, "N2") + _yazi(70, 60, "Sekil 1. Verim (kg/da)")
    s = sv.pdf_sekilleri(_pdf(akis, tmp_path))
    assert len(s) == 1 and s[0]["tur"] == "çubuk" and s[0]["durum"] == "okundu" and s[0]["sekil"] == "Sekil 1. Verim (kg/da)"
    assert [(v["etiket"], round(v["deger"], 2)) for v in s[0]["veriler"]] == [("N0", 12.5), ("N1", 27.0), ("N2", 5.0)]
    assert s[0]["uyari"].startswith("Şekilden okunmuştur")


def test_tik_cizgisi_olmayan_sayi_sutunu_eksen_sayilmaz(tmp_path):
    # Tablodaki yıl sütunu: dikey doğrusal ama tik/ızgara yok; yanındaki dolu kutu çubuk sanılmamalı.
    akis = _y_ekseni(["2019", "2018", "2017", "2016"], tik=False) + "0.9 0.9 0.9 rg 70 100 200 20 re f\n"
    assert sv.pdf_sekilleri(_pdf(akis, tmp_path)) == []


def test_logaritmik_eksen_okunmaz(tmp_path):
    akis = _y_ekseni(["1", "10", "100", "1000"]) + "0.2 0.4 0.7 rg 90 100 30 50 re f\n" + "0 0 0 rg\n" + _yazi(70, 60, "Figure 2. Log")
    s = sv.pdf_sekilleri(_pdf(akis, tmp_path))
    assert s and s[0]["tur"] is None and s[0]["durum"].startswith("eksen doğrusal değil")


def test_isaretcisiz_cizgi_grafigi_koseleri_okunur(tmp_path):
    akis = _y_ekseni(["0.0", "0.5", "1.0", "1.5"])
    for i, x in enumerate((80, 140, 200, 260)):  # x ekseni: 80 -> 1, her 60 pt 1 birim
        akis += _yazi(x - 2, 85, str(i + 1)) + f"{x} 100 m {x} 96 l S\n"
    akis += "0 0 1 RG 80 120 m 140 160 l 200 140 l 260 220 l S\n0 0 0 RG\n" + _yazi(70, 60, "Figure 3. Nem")
    s = sv.pdf_sekilleri(_pdf(akis, tmp_path))
    assert s[0]["tur"] == "çizgi" and len(s[0]["seriler"]) == 1
    assert [(p["x"], p["y"]) for p in s[0]["seriler"][0]["noktalar"]] == [(1.0, 0.25), (2.0, 0.75), (3.0, 0.5), (4.0, 1.5)]


def test_ust_uste_iki_grafigin_eksenleri_ayrilir():
    w = [{"text": t, "x1": 60, "top": y, "bottom": y + 8} for t, y in
         (("30", 50), ("20", 70), ("10", 90), ("0", 110), ("3", 250), ("2", 270), ("1", 290), ("0", 310))]
    tik = [(y + 4, 61, 66) for y in (50, 70, 90, 110, 250, 270, 290, 310)]
    e = sv.y_eksenleri(w, tik)
    assert sorted([x["text"] for x in g["etiketler"]] for g in e) == [["3", "2", "1", "0"], ["30", "20", "10", "0"]]
    assert all(g["r2"] > 0.9999 for g in e)


def test_arastirma_motoru_sekil_ozeti_hata_vermez(tmp_path):
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("gc", Path(__file__).resolve().parents[1] / "scripts" / "global_cozumler20.py")
    gc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gc)
    akis = _y_ekseni(["0", "10", "20", "30"]) + "0.2 0.4 0.7 rg 90 100 30 50 re f 150 100 30 70 re f\n"
    o = gc.sekil_ozeti(_pdf(akis, tmp_path).read_bytes())
    assert o["sekil"] == 1 and o["okunan"] == 1 and o["ornek"][0]["veriler"][0]["deger"] == pytest.approx(12.5)
    assert gc.sekil_ozeti(b"%PDF-bozuk")["hata"]
