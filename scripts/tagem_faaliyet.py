"""TAGEM birim faaliyet raporlarından doğrulama adayı kayıtlar (editörün sağladığı belgeler).

TAGEM sitesi bu ortamdan okunamadığı için (robots yasağı / 404, bkz. docs/TOB_TAGEM_ERISIM.md) editör raporları elle verdi.
Betik ağ kullanmaz; belgeleri depoya kopyalamaz (yalnız SHA-256, sayfa/paragraf referansı ve en çok 300 karakterlik alıntı).
Bilgi hazinesine yazmaz; çıktılar doğrulama adayıdır.

Çıkarılanlar:
- performans göstergeleri (PG kodu, ad, başlangıç A, hedef B, gerçekleşme C, performans %), sayfa/paragraf
- bütçe toplamı (başlangıç, revize, harcama) ve personel toplamı
- yıllar arası metin tekrarı ve aynen tekrarlanan gösterge tabloları (kopya şüphesi; silinmez, işaretlenir)
- 20 araştırma göreviyle eşleşen TAGEM faaliyet cümleleri (pilot-global-solutions-20, "Türkiye'de benzer araştırma")

Kullanım: python3 -I scripts/tagem_faaliyet.py --belge 2022=/yol/a.docx --belge 2025=/yol/b.pdf [--cikti DIZIN]
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIKTI = ROOT / "reports" / "tagem-faaliyet-raporlari"
ALINTI = 300

# Görev anahtar sözcükleri (Türkçe; rapor dili). Sözcük başında eşleşir.
GOREV = {
    1: ("Su kıtlığı", ["kısıntılı sulama", "damla sulama", "su kullanım randımanı", "su kullanım etkinliği", "sulama suyu"]),
    2: ("Narenciye hastalıkları", ["turunçgil", "narenciye"]),
    3: ("Buğday verim sınırı", ["buğday"]),
    4: ("Mısır sıcaklık stresi", ["mısır"]),
    5: ("Robotik yabancı ot", ["yabancı ot", "robot"]),
    6: ("Zirai don", ["zirai don", "geç don", "ilkbahar don", "don zarar", "dondan"]),
    7: ("Süt sığırı sıcak stres", ["sıcaklık stres", "ısı stres", "sıcak stres"]),
    8: ("Buzağı sağlığı", ["buzağı"]),
    9: ("Süt kalitesi sensörleri", ["süt kalite", "somatik hücre", "çiğ süt"]),
    10: ("Alternatif yem bitkileri", ["yem bitki", "silaj", "korunga", "fiğ", "yonca"]),
    11: ("Mera rehabilitasyonu", ["mera"]),
    12: ("Arıtılmış su", ["atık su", "atıksu", "arıtılmış"]),
    13: ("Agrivoltaik", ["agrivoltaik", "fotovoltaik", "güneş enerji", "güneş paneli"]),
    14: ("Yağmur suyu hasadı", ["yağmur suyu", "su hasadı"]),
    15: ("Topraksız tarım", ["topraksız", "hidroponik", "dikey tarım"]),
    16: ("Raf ömrü", ["hasat sonrası", "raf ömrü", "muhafaza süresi", "soğuk hava depo"]),
    17: ("Mikroplastik", ["mikroplastik", "plastik malç"]),
    18: ("Araştırma sistemleri", ["kamu-özel", "kamu – özel", "kamu–özel", "ar-ge destek", "tübitak", "yayım"]),
    19: ("Erken uyarı platformları", ["erken uyarı", "tahmin ve uyarı", "uyarı sistem"]),
    20: ("Buluş fırsatları", ["patent", "faydalı model", "prototip"]),
}


def sha(yol):
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def birimler(yol):
    """[(yer, metin)]: PDF için ("s. N", sayfa metni), DOCX için ("p. N", paragraf)."""
    yol = Path(yol)
    if yol.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(yol) as pdf:
            return [(f"s. {i}", p.extract_text() or "") for i, p in enumerate(pdf.pages, 1)]
    x = zipfile.ZipFile(yol).read("word/document.xml").decode("utf-8")
    x = re.sub(r"</w:p>", "\n", x)
    x = re.sub(r"<w:tab/>", "\t", x)
    x = html.unescape(re.sub(r"<[^>]+>", "", x))
    return [(f"p. {i}", s) for i, s in enumerate(x.split("\n"), 1) if s.strip()]


def sayi(s):
    s = s.strip()
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        return int(s.replace(".", ""))
    return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s) if "." in s else int(s)


PG_PDF = re.compile(r"PG (\d+\.\d+\.\d+) ((?:(?!PG \d)[^\n])+?(?:\n(?!PG \d)[^\n]+?){0,2}?)\s+"
                    r"(\d[\d.]*) (\d[\d.]*) (\d[\d.]*) (\d+(?:,\d+)?)\s*$", re.M)


def gostergeler(bir):
    """Performans göstergesi satırları; PDF'te tek satır/çok satır, DOCX'te art arda paragraflar."""
    out, gor = [], set()
    if bir and bir[0][0].startswith("s."):
        for yer, metin in bir:
            for m in PG_PDF.finditer(metin):
                kod = m.group(1)
                ad = " ".join(m.group(2).split())
                if kod in gor:
                    continue
                gor.add(kod)
                out.append({"kod": kod, "ad": ad, "baslangic_A": sayi(m.group(3)), "hedef_B": sayi(m.group(4)),
                            "gerceklesme_C": sayi(m.group(5)), "performans_yuzde": sayi(m.group(6)), "yer": yer})
        return out
    for i, (yer, s) in enumerate(bir):
        m = re.match(r"PG (\d+\.\d+\.\d+) (.+)", s.strip())
        if not m or m.group(1) in gor:
            continue
        deg = [x.strip() for _, x in bir[i + 1:i + 6]]
        if len(deg) == 5 and all(re.fullmatch(r"\d[\d.]*(?:,\d+)?", x) for x in deg):
            gor.add(m.group(1))
            out.append({"kod": m.group(1), "ad": " ".join(m.group(2).split()), "hedefe_etki_yuzde": sayi(deg[0]),
                        "baslangic_A": sayi(deg[1]), "hedef_B": sayi(deg[2]), "gerceklesme_C": sayi(deg[3]),
                        "performans_yuzde": sayi(deg[4]), "yer": yer})
    return out


def toplamlar(bir):
    """Bütçe tablosunun TOPLAM satırı (başlangıç, revize, harcama) ve personel tablosunun TOPLAM satırı."""
    out = {}
    if bir and bir[0][0].startswith("p."):
        return _toplamlar_docx(bir)
    for yer, metin in bir:
        if "butce" not in out and re.search(r"Bütçe Uygulama Sonuçları", metin):
            m = re.search(r"^TOPLAM\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", metin, re.M)
            if m:
                out["butce_tl"] = {"baslangic": sayi(m.group(1)), "revize": sayi(m.group(2)), "harcama": sayi(m.group(3)), "yer": yer}
        if "personel" not in out and re.search(r"Personel Varlığı", metin):
            m = re.search(r"^TOPLAM\s+((?:[\d.]+\s+){5,}[\d.]+)\s*$", metin, re.M)
            if m:
                out["personel_toplam"] = {"deger": sayi(m.group(1).split()[-1]), "yer": yer}
    return out


def _sayisal_sonrakiler(bir, i, en_cok=16):
    out = []
    for _, x in bir[i + 1:i + 1 + en_cok]:
        if not re.fullmatch(r"\d[\d.]*(?:,\d+)?", x.strip()):
            break
        out.append(sayi(x))
    return out


def _toplamlar_docx(bir):
    """DOCX tablosu paragraflara düzleşir: TOPLAM hücresini izleyen sayısal hücreler okunur."""
    out, bolum = {}, None
    for i, (yer, s) in enumerate(bir):
        if re.search(r"Bütçe Uygulama Sonuçları, Ekonomik Sınıflandırma:", s):
            bolum = "butce"
        elif re.search(r"İnsan Kaynakları|Personel Varlığı", s) and "personel_toplam" not in out:
            bolum = "personel"
        if s.strip() != "TOPLAM" or bolum is None:
            continue
        d = _sayisal_sonrakiler(bir, i)
        if bolum == "butce" and "butce_tl" not in out and len(d) >= 3:
            out["butce_tl"] = {"baslangic": d[0], "revize": d[1], "harcama": d[2], "yer": yer}
            bolum = None
        elif bolum == "personel" and len(d) >= 6:
            out["personel_toplam"] = {"deger": d[-1], "yer": yer}
            bolum = None
    return out


def tekrar(onceki, sonraki):
    """Sonraki yılın 40+ karakterlik satırlarından öncekiyle birebir aynı olanların oranı."""
    def sat(b):
        return [x.strip() for _, m in b for x in m.split("\n") if len(x.strip()) > 40]
    a, b = set(sat(onceki)), sat(sonraki)
    ayni = sum(x in a for x in b)
    return {"satir": len(b), "ayni": ayni, "oran_yuzde": round(100 * ayni / len(b), 1) if b else None}


def ayni_gostergeler(g1, g2):
    """Kod, A, B ve C değerleri birebir aynı gösterge: kopya şüphesi (yıl değiştiği hâlde değer değişmemiş)."""
    k1 = {(x["kod"], x["baslangic_A"], x["hedef_B"], x["gerceklesme_C"]) for x in g1}
    return [x["kod"] for x in g2 if (x["kod"], x["baslangic_A"], x["hedef_B"], x["gerceklesme_C"]) in k1]


def _cumleler(metin):
    metin = re.sub(r"-\n(?=[a-zçğıöşü])", "", metin)
    metin = re.sub(r"\s*\n\s*", " ", metin)
    return [c.strip() for c in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9])", metin) if len(c.strip()) > 30]


def kisalt(s, n=ALINTI):
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def kucuk(m):
    return (m or "").replace("İ", "i").replace("I", "ı").lower()


def desen(terimler):
    """Sözcük başında eşleşme (sondaki boşluk yok sayılır; terimler Türkçe ve çok sözcüklü olabilir)."""
    return re.compile(r"(?<![^\W\d_])(?:" + "|".join(re.escape(t.strip().lower()) for t in terimler) + ")")


def eslesmeler(bir, en_cok=8):
    out = {}
    for no, (ad, terimler) in GOREV.items():
        d = desen(terimler)
        bulunan, gor = [], set()
        for yer, metin in bir:
            for c in _cumleler(metin):
                k = kucuk(c)
                if d.search(k) and k not in gor:
                    gor.add(k)
                    bulunan.append({"yer": yer, "alinti": kisalt(c), "sayi_var": bool(re.search(r"\d", c))})
        bulunan.sort(key=lambda x: not x["sayi_var"])
        out[str(no)] = {"gorev": ad, "toplam_eslesme": len(bulunan), "ornekler": bulunan[:en_cok]}
    return out


def calistir(belgeler, cikti=CIKTI):
    yillar = sorted(belgeler)
    bir = {y: birimler(belgeler[y]) for y in yillar}
    sonuc = {"not": "Editörün sağladığı TAGEM birim faaliyet raporlarından otomatik çıkarım. Doğrulama adayıdır; bilgi hazinesine "
                    "yazılmadı. Alıntılar en çok 300 karakter; belge depoya kopyalanmadı.", "belgeler": {}, "yillar": {}, "tekrar": {}}
    for y in yillar:
        sonuc["belgeler"][y] = {"dosya": Path(belgeler[y]).name, "sha256": sha(belgeler[y]), "birim_sayisi": len(bir[y]),
                                "referans": "sayfa" if bir[y] and bir[y][0][0].startswith("s.") else "paragraf"}
        sonuc["yillar"][y] = {"gostergeler": gostergeler(bir[y]), **toplamlar(bir[y]), "gorevler": eslesmeler(bir[y])}
    for a, b in zip(yillar, yillar[1:]):
        sonuc["tekrar"][f"{a}->{b}"] = {**tekrar(bir[a], bir[b]),
                                        "ayni_degerli_gostergeler": ayni_gostergeler(sonuc["yillar"][a]["gostergeler"],
                                                                                     sonuc["yillar"][b]["gostergeler"])}
    Path(cikti).mkdir(parents=True, exist_ok=True)
    (Path(cikti) / "TAGEM_CIKARIM.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    return sonuc


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--belge", action="append", required=True, help="YIL=yol (pdf ya da docx)")
    p.add_argument("--cikti", default=str(CIKTI))
    a = p.parse_args(argv)
    belgeler = dict(x.split("=", 1) for x in a.belge)
    s = calistir(belgeler, a.cikti)
    for y, v in s["yillar"].items():
        print(y, "gösterge", len(v["gostergeler"]), "bütçe", (v.get("butce_tl") or {}).get("harcama"),
              "personel", (v.get("personel_toplam") or {}).get("deger"))
    print(json.dumps(s["tekrar"], ensure_ascii=False))


if __name__ == "__main__":
    main()
