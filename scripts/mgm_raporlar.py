"""MGM yıllık iklim ve yağış raporları: künye (SHA-256), sayfa referanslı resmî değerler ve CHIRPS karşılaştırması.

Resmî ölçüm (MGM istasyon ağından alansal) ile model/uydu türevi (CHIRPS) ayrı dosyalarda ve ayrı `kaynak_turu` ile tutulur.
Değerler PDF metninden okunur; her satır rapor SHA-256'sı, sayfa ve kısa alıntı taşır. Metinde bulunamayan değer yazılmaz.
Kullanım: python scripts/mgm_raporlar.py   (datasets/iklim/mgm_raporlar/*.pdf → manifest, resmî değerler, karşılaştırma)
Gerekenler: poppler-utils (pdftotext, pdfinfo).
"""
import csv
import hashlib
import sys
import json
import re
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
KOK = Path(__file__).resolve().parents[1] / "datasets" / "iklim"
RAPOR = KOK / "mgm_raporlar"
KAYNAK_TURU = "resmi_istasyon_alansal"  # MGM istasyon ağından alansal ortalama; model değildir

# (dosya, yıl/dönem, ölçü, alan, değer, normal, normal dönemi, aranan metin) — aranan metin PDF'te bulunmazsa satır yazılmaz.
DEGERLER = [
    ("MGM-2015-iklim-degerlendirmesi.pdf", "2015", "yillik_alansal_yagis", "Türkiye", 577, 574, "1981-2010", "alansal ortalama yağış 577 mm"),
    ("MGM-2016-iklim-degerlendirmesi.pdf", "2016", "yillik_alansal_yagis", "Türkiye", 598, 574, "1981-2010", "alansal ortalama yağış 598 mm"),
    ("MGM-2017-iklim-degerlendirmesi.pdf", "2017", "yillik_alansal_yagis", "Türkiye", 506.6, 574, "1981-2010", "toplam yağışı 506.6 mm"),
    ("MGM-2018-iklim-degerlendirmesi.pdf", "2018", "yillik_alansal_yagis", "Türkiye", 658.7, 574, "1981-2010", "alansal yağış miktarı 658.7 mm"),
    ("MGM-2019-iklim-degerlendirmesi.pdf", "2019", "yillik_alansal_yagis", "Türkiye", 585.1, 574, "1981-2010", "yıllık alansal yağış 585,1 mm"),
    ("MGM-2023-iklim-degerlendirmesi.pdf", "2023", "yillik_alansal_yagis", "Türkiye", 641.5, 573.4, "1991-2020", "alansal yağışı 641.5 mm"),
    ("MGM-2024-yagis-degerlendirmesi.pdf", "2024", "yillik_alansal_yagis", "Türkiye", 537.2, 573.4, "1991-2020", "alansal yağışı 537.2 mm"),
    ("MGM-2024-iklim-degerlendirmesi.pdf", "2024", "yillik_alansal_yagis", "Türkiye", 537.2, None, "", "alansal yağışı 537,2 mm"),
    ("MGM-2025-yagis-degerlendirmesi.pdf", "2025", "yillik_alansal_yagis", "Türkiye", 414.9, 573.4, "1991-2020", "alansal yağışı 414.9 mm"),
    ("MGM-2025-iklim-degerlendirmesi.pdf", "2025", "yillik_alansal_yagis", "Türkiye", 414.9, 573.4, "1991-2020", "alansal yağışı 414.9 mm"),
    ("MGM-2022-su-yili-alansal-yagis.pdf", "2021-10/2022-09", "su_yili_alansal_yagis", "Türkiye", 550.9, 573.4, "1991-2020", "su yılı yağışı 550.9 mm"),
    ("MGM-2022-su-yili-alansal-yagis.pdf", "2020-10/2021-09", "su_yili_alansal_yagis", "Türkiye", 465.5, None, "", "su yılı yağışı 465.5 mm"),
    ("MGM-2023-su-yili-alansal-yagis.pdf", "2022-10/2023-09", "su_yili_alansal_yagis", "Türkiye", 540.4, 573.4, "1991-2020", "su yılı yağışı 540.4 mm"),
    ("MGM-2026-su-yili-alansal-yagis.pdf", "2025-10/2026-09", "su_yili_alansal_yagis", "Türkiye", 741.6, 573.4, "1991-2020", "TÜRKİYE 741.6 573.4"),
    ("MGM-2026-su-yili-alansal-yagis.pdf", "2024-10/2025-09", "su_yili_alansal_yagis", "Türkiye", 422.5, 573.4, "1991-2020", "TÜRKİYE 741.6 573.4 422.5"),
    ("MGM-2026-erken-iklim-degerlendirmesi.pdf", "2026-01/2026-08", "donem_alansal_yagis", "Türkiye", 562.2, None, "", "bölgesel yağış miktarı 562,2 mm"),
] + [("MGM-2025-yagis-degerlendirmesi.pdf", "2025", "yillik_alansal_yagis", b, v, n, "1991-2020", f"{b} {v}")
     for b, v, n in (("Marmara", 457.6, 670.0), ("Ege", 418.9, 604.7), ("Akdeniz", 402.9, 665.1), ("İç Anadolu", 276.6, 402.2),
                     ("Karadeniz", 623.7, 697.0), ("Doğu Anadolu", 422.3, 537.3), ("Güneydoğu Anadolu", 275.3, 533.9))] \
  + [("MGM-2025-yagis-degerlendirmesi.pdf", "2025", "yillik_il_yagisi_bolge_uc_degeri", il, v, None, "", f"{v} mm ile {il}")
     for il, v in (("Sakarya", 609.9), ("Bilecik", 325.5), ("Muğla", 636.8), ("Afyonkarahisar", 326.6), ("Antalya", 537.0),
                   ("Mersin", 281.0), ("Sivas", 380.5), ("Karaman", 228.3), ("Rize", 1445.2), ("Çorum", 291.6),
                   ("Hakkâri", 560.4), ("Iğdır", 299.2), ("Şırnak", 427.8), ("Kilis", 197.5))]
# Kullanıcının tablosunda olup PDF'i verilmeyen yıllar: değer yazılmaz, eksik olarak listelenir.
PDF_YOK = {"2020": "MGM 2020 Yılı Türkiye İklim Değerlendirmesi", "2021": "MGM 2021 Yılı Türkiye İklim Değerlendirmesi",
           "2022": "MGM 2022 Yılı Türkiye İklim Değerlendirmesi"}


def sayfalar(pdf):
    t = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return [" ".join(p.split()) for p in t.split("\f")]


def bilgi(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    d = dict(line.split(":", 1) for line in out.splitlines() if ":" in line)
    return {"sayfa_sayisi": int(d["Pages"].strip()), "olusturma": d.get("CreationDate", "").strip(),
            "pdf_basligi": d.get("Title", "").strip()}


def baslik(metin):
    m = re.search(r"((?:TÜRKİYE )?\d{4} (?:SU )?YILI[^.]{0,60}?(?:DEĞERLENDİRMESİ))", metin.upper())
    return m.group(1) if m else ""  # büyük harfle, metindeki gibi; PDF üst verisindeki başlık güvenilmez (şablon: "2013 Yılı")


def manifest():
    raporlar, gorulen = [], {}
    for pdf in sorted(RAPOR.glob("*.pdf")):
        sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
        if sha in gorulen:
            raise SystemExit(f"Mükerrer PDF: {pdf.name} = {gorulen[sha]}")
        gorulen[sha] = pdf.name
        s = sayfalar(pdf)
        i = bilgi(pdf)
        raporlar.append({"dosya": pdf.name, "sha256": sha, "bayt": pdf.stat().st_size, **i,
                         "baslik_metinden": baslik(" ".join(s[:4])), "yayinci": "T.C. Çevre, Şehircilik ve İklim Değişikliği "
                         "Bakanlığı, Meteoroloji Genel Müdürlüğü", "kaynak_turu": KAYNAK_TURU})
    return raporlar, gorulen


def resmi_degerler(raporlar):
    sha = {r["dosya"]: r["sha256"] for r in raporlar}
    metin = {r["dosya"]: sayfalar(RAPOR / r["dosya"]) for r in raporlar}
    satir, bulunamayan = [], []
    for dosya, donem, olcu, alan, deger, normal, ndonem, aranan in DEGERLER:
        sayfa = next((i for i, p in enumerate(metin.get(dosya, []), 1) if aranan in p), None)
        if sayfa is None:
            bulunamayan.append(f"{dosya}: {aranan}")
            continue
        p = metin[dosya][sayfa - 1]
        j = p.find(aranan)
        kid = f"mgm:{olcu}:{alan}:{donem}"
        onceki = next((x for x in satir if x["kayit_id"] == kid), None)
        if onceki:  # aynı değer ikinci raporda: yeni kayıt değil, teyit
            onceki["teyit"] = (onceki["teyit"] + "; " if onceki["teyit"] else "") + f"{dosya} s.{sayfa}" + \
                ("" if float(onceki["deger"]) == float(deger) else f" (FARKLI DEĞER {deger})")
            continue
        satir.append({"kayit_id": kid, "olcu": olcu, "donem": donem, "alan": alan, "deger": deger,
                      "birim": "mm", "normal_mm": normal if normal is not None else "", "normal_donemi": ndonem,
                      "rapor": dosya, "rapor_sha256": sha[dosya], "sayfa": sayfa,
                      "alinti": p[max(0, j - 60):j + len(aranan) + 40].strip(), "teyit": "", "kaynak_turu": KAYNAK_TURU})
    return satir, bulunamayan


def chirps_turkiye():
    """İklim motorundaki hesap (app.iklim_gostergeler.turkiye_yagis): il alanıyla ağırlıklı ve ağırlıksız."""
    from app.iklim_gostergeler import turkiye_yagis
    return turkiye_yagis(KOK)


def karsilastirma(satir):
    ag, duz = chirps_turkiye()
    n_ag = sum(ag[y] for y in range(1991, 2021)) / 30
    n_duz = sum(duz[y] for y in range(1991, 2021)) / 30
    mgm = {}
    for s in satir:
        if s["olcu"] == "yillik_alansal_yagis" and s["alan"] == "Türkiye" and s["donem"] not in mgm:
            mgm[s["donem"]] = s
    out = []
    for y in range(2015, 2026):
        m = mgm.get(str(y))
        out.append({"yil": y, "mgm_mm": m["deger"] if m else "", "mgm_normal_mm": m["normal_mm"] if m else "",
                    "mgm_normal_donemi": m["normal_donemi"] if m else "", "mgm_rapor": m["rapor"] if m else "",
                    "mgm_sayfa": m["sayfa"] if m else "", "mgm_durum": "pdf_dogrulandi" if m else f"pdf_verilmedi ({PDF_YOK[str(y)]})",
                    "chirps_alan_agirlikli_mm": round(ag[y], 1), "chirps_normale_gore_yuzde": round(100 * (ag[y] / n_ag - 1), 1),
                    "chirps_agirliksiz_il_ortalamasi_mm": round(duz[y], 1),
                    "fark_yuzde_chirps_mgm": round(100 * (ag[y] / m["deger"] - 1), 1) if m else "",
                    "chirps_kaynak_turu": "model_uydu_turevi"})
    ozet = {"chirps_normal_1991_2020_alan_agirlikli_mm": round(n_ag, 1), "chirps_normal_1991_2020_agirliksiz_mm": round(n_duz, 1)}
    return out, ozet


def yaz(yol, satirlar):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0]))
        w.writeheader()
        w.writerows(satirlar)


def main():
    raporlar, _ = manifest()
    satir, bulunamayan = resmi_degerler(raporlar)
    karsi, ozet = karsilastirma(satir)
    yaz(KOK / "mgm_resmi_yagis.csv", satir)
    yaz(KOK / "mgm_chirps_karsilastirma.csv", karsi)
    pairs = [(r["mgm_mm"], r["chirps_alan_agirlikli_mm"]) for r in karsi if r["mgm_mm"] != ""]
    mx = sum(a for a, _ in pairs) / len(pairs)
    my = sum(b for _, b in pairs) / len(pairs)
    r = sum((a - mx) * (b - my) for a, b in pairs) / (sum((a - mx) ** 2 for a, _ in pairs) * sum((b - my) ** 2 for _, b in pairs)) ** 0.5
    man = {"raporlar": raporlar, "rapor_sayisi": len(raporlar), "resmi_deger_satiri": len(satir), "bulunamayan": bulunamayan,
           "pdf_verilmeyen": PDF_YOK, "karsilastirma": {**ozet, "yil": len(pairs), "korelasyon_mgm_chirps": round(r, 3)},
           "lisans": "MGM raporu; açık yeniden dağıtım lisansı belgelenmedi. Editör kararıyla (2026-12-10) bilgi amaçlı, atıfla "
                     "depoda tutulur. Atıf: Meteoroloji Genel Müdürlüğü, ilgili yıl iklim/yağış değerlendirmesi.",
           "edinim": "Editör yüklemesi, 2026-12-10 (mgm.gov.tr taranmadı).", "publish_enabled": False}
    (RAPOR / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in man.items() if k != "raporlar"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
