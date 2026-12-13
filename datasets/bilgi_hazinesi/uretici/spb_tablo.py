"""SPB PDF'lerinden ham tablo satırı çıkarıcı (pdftotext -layout çıktısı üzerinde).
Kullanım: python3 -I spb_tablo.py <cikti.json> <anahtar>=<x.txt yolu> ...
Her tablo için başlık satırından 'Kaynak' satırına (dahil), sonraki başlığa ya da 70 satıra kadar
boş olmayan satırları sırasıyla, metnini değiştirmeden (2+ boşluk -> ' | ') kaydeder.
İçindekiler satırları ('....' içeren) atlanır. Projeksiyon/tahmin tabloları işaretlenir."""
import json, re, sys

CAP = re.compile(r"^\s*((?:Tablo|TABLO|Çizelge|EK|Ek)\s?\d+(?:\.\d+)*)\s*[.:\-–]?\s+(\S.*)$")
TOC = re.compile(r"\.{4,}|…{2,}")
KAY = re.compile(r"^\s*\.?\s*(Kaynak|KAYNAK|Kaynaklar)\b")
ANLATI = re.compile(r"^\s*Tablo\s?\d+(\.\d+)*['’]?\s*(de|da|te|ta|deki|daki|'de|’de|incelendiğinde|görüldüğü|’te|'te|’da|'da)\b")
PROJ = re.compile(r"projeksiyon|tahmin|öngörü|ihtiyaç analizi|model seçim|tahmininde kullanılan", re.I)
SAYFA_NO = re.compile(r"^\s*(\d{1,3}|[ivxlc]{1,6})\s*$")
UST = re.compile(r"Politika Belgesi\s*\|")


def hucre(s):
    return " | ".join(p for p in re.split(r"\s{2,}", s.strip()) if p)


def cikar(anahtar, yol):
    sayfalar = open(yol, encoding="utf-8").read().split("\f")
    satirlar = []  # (pdf sayfa, metin)
    for i, sf in enumerate(sayfalar, 1):
        for ln in sf.splitlines():
            if ln.strip():
                satirlar.append((i, ln.rstrip()))
    out, i, n = [], 0, len(satirlar)
    while i < n:
        sf, ln = satirlar[i]
        m = CAP.match(ln)
        if not m or TOC.search(ln) or ANLATI.match(ln):
            i += 1
            continue
        no, bas = m.group(1), m.group(2).strip()
        govde, kay, j, duz = [], None, i + 1, 0
        # başlığın ikinci satırı (ör. 'Neticesinde ...') sayı içermiyorsa başlığa eklenir
        while j < n and len(govde) < 70:
            s2, l2 = satirlar[j]
            if CAP.match(l2) and not TOC.search(l2) and not ANLATI.match(l2):
                break
            if KAY.match(l2):
                kay = l2.strip()
                j += 1
                break
            if not SAYFA_NO.match(l2) and not UST.search(l2):
                h = hucre(l2)
                duz = duz + 1 if (" | " not in h and len(h) > 70 and len(h.split()) >= 9) else 0
                if duz >= 2:  # iki ardışık düz yazı satırı: tablo bitti, anlatı başladı
                    govde.pop()
                    break
                govde.append((s2, h))
            j += 1
        sayisal = sum(1 for _, t in govde if re.search(r"\d", t))
        toc = sum(1 for _, t in govde if TOC.search(t))
        if sayisal >= 1 and toc * 5 <= len(govde):
            out.append(dict(belge=anahtar, tablo=no, baslik=bas, sayfa=sf, kaynak=kay, kaynak_bulundu=kay is not None,
                            projeksiyon=bool(PROJ.search(bas)), satirlar=govde))
        i = j if j > i + 1 else i + 1
    return out


if __name__ == "__main__":
    hepsi = []
    for a in sys.argv[2:]:
        k, y = a.split("=", 1)
        t = cikar(k, y)
        print(k, "tablo:", len(t), "satır:", sum(len(x["satirlar"]) for x in t), "kaynaksız:", sum(1 for x in t if not x["kaynak_bulundu"]),
              "projeksiyon:", sum(1 for x in t if x["projeksiyon"]))
        hepsi += t
    json.dump(hepsi, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
