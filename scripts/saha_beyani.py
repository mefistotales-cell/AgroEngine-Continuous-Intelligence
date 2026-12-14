"""Üretici (saha) beyanından dönüm başına maliyet, gelir ve net aralığı.

Girdi `datasets/maliyet/saha_beyanlari/*.json`. Her değer beyandır (kanıt sınıfı `uretici_beyani`): AgroEngine maliyet
motorunun (app.agroengine_hesap, kaynak adresi ve alıntı ister) yerine geçmez, ona girmez, bilgi hazinesine yazılmaz.
Aralıklar alt-üst uçlarla toplanır; net = gelir − gider en kötü ve en iyi uçlardan; başabaş verimi = gider ÷ fiyat.

    python scripts/saha_beyani.py [DOSYA ...]    # rapor: reports/saha-beyani/<id>.md
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIRDI = ROOT / "datasets" / "maliyet" / "saha_beyanlari"
CIKTI = ROOT / "reports" / "saha-beyani"


SINIF = {"uretici_beyani": "üretici beyanı", "uretici_orgutu_hesabi": "üretici örgütü hesabı",
         "ticari_satici_sayfasi": "ticari satıcı sayfası"}


def hesapla(b):
    """Gider toplamı her kayıtta; gelir, net ve başabaş yalnız verim ve satış fiyatı beyan edildiyse."""
    out = {}
    gelirli = b.get("verim_kg_donum") and b.get("satis_fiyati_tl_kg")
    for y in b["sulama_yontemleri"]:
        g_lo = round(sum(k[y][0] for k in b["giderler"]), 2)
        g_hi = round(sum(k[y][1] for k in b["giderler"]), 2)
        out[y] = {"gider": (g_lo, g_hi)}
        if gelirli:
            (v_lo, v_hi), (f_lo, f_hi) = b["verim_kg_donum"], b["satis_fiyati_tl_kg"]
            ek = round(sum(x["tutar"] for x in b.get("diger_gelir") or []), 2)  # destek, yan ürün
            gelir = (round(v_lo * f_lo + ek, 2), round(v_hi * f_hi + ek, 2))
            out[y].update(gelir=gelir, net=(round(gelir[0] - g_hi, 2), round(gelir[1] - g_lo, 2)),
                          basabas_kg=(round((g_lo - ek) / f_hi), round((g_hi - ek) / f_lo)))
    return out


def tl(x):
    s = f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s[:-3] if s.endswith(",00") else s


def aralik(a, b):
    return tl(a) if a == b else f"{tl(a)}–{tl(b)}"


def rapor(b):
    h = hesapla(b)
    yy = b["sulama_yontemleri"]
    sinif = SINIF.get(b["kanit_sinifi"], b["kanit_sinifi"])
    yer = f"{b['il']} {b['ilce']}".strip()
    sat = [f"# {sinif.capitalize()}: {b['urun']}, {yer}, {b['sezon']} ({b['ekim']})", "",
           f"> Kanıt sınıfı **{sinif}**. {b['kaynak']}. Doğrulama: {b['dogrulama']}. Resmî istatistik ya da "
           "AgroEngine maliyet motoru hesabı değildir; yayın değerleriyle karıştırılmaz.", "",
           f"Birim {b['birim']}" + (f"; parsel {b['parsel_donum']} dönüm." if b.get("parsel_donum") else "."), "",
           "## Giderler", "", "| Kalem | " + " | ".join(y.capitalize() for y in yy) + " |", "|---|" + "---|" * len(yy)]
    for k in b["giderler"]:
        not_ = (" ¹" if k.get("varsayim") else "") + (" (~)" if k.get("yaklasik") else "")
        sat.append(f"| {k['kalem']}{not_} | " + " | ".join(aralik(*k[y]) for y in yy) + " |")
    sat.append("| **Toplam** | " + " | ".join(f"**{aralik(*h[y]['gider'])}**" for y in yy) + " |")
    for k in b["giderler"]:
        if k.get("varsayim"):
            sat += ["", f"¹ Varsayım: {k['varsayim']}."]
    if b.get("diger_gelir"):
        sat += ["", "Diğer gelir (gelire eklenir): " + "; ".join(f"{x['kalem']} {tl(x['tutar'])}" for x in b["diger_gelir"]) + "."]
    if b.get("kaynagin_kendi_degerleri"):
        sat += ["", f"Kaynağın kendi değerleri: {b['kaynagin_kendi_degerleri']}."]
    if b.get("sayfanin_kendi_toplami"):
        sat += ["", f"Kaynağın kendi toplamı: {b['sayfanin_kendi_toplami']}."]
    if b.get("sayfanin_ton_maliyeti"):
        sat += ["", "Kaynağın ton başına maliyet tablosu: " + "; ".join(b["sayfanin_ton_maliyeti"]) + "."]
    if b.get("celiskiler"):
        sat += ["", "## Kaynaktaki çelişkiler (silinmedi)", ""] + [f"- {c}" for c in b["celiskiler"]]
    if not ("gelir" in h[yy[0]]):
        sat += ["", "## Kayıtta olmayan kalemler", ""] + [f"- {e}" for e in b["eksik_kalemler"]]
        return "\n".join(sat) + "\n"
    sat += ["", "## Gelir ve net", "",
            f"Verim {aralik(*b['verim_kg_donum'])} kg ({b['verim_notu']}); satış {aralik(*b['satis_fiyati_tl_kg'])} TL/kg"
            + (f" ({b['fiyat_notu']})" if b.get("fiyat_notu") else "") + ".", "",
            "| | " + " | ".join(y.capitalize() for y in yy) + " |", "|---|" + "---|" * len(yy),
            "| Gelir | " + " | ".join(aralik(*h[y]["gelir"]) for y in yy) + " |",
            "| **Net** | " + " | ".join(f"**{aralik(*h[y]['net'])}**" for y in yy) + " |",
            "| Başabaş verimi (kg) | " + " | ".join(aralik(*h[y]["basabas_kg"]) for y in yy) + " |", "",
            "Net, en kötü uç (düşük verim × düşük fiyat − yüksek gider) ile en iyi uç arasıdır.", "",
            "## Beyanda olmayan kalemler (net olduğundan yüksek görünebilir)", ""]
    sat += [f"- {e}" for e in b["eksik_kalemler"]]
    return "\n".join(sat) + "\n"


def main(argv=None):
    dosyalar = [Path(x) for x in (argv if argv is not None else sys.argv[1:])] or sorted(GIRDI.glob("*.json"))
    CIKTI.mkdir(parents=True, exist_ok=True)
    for f in dosyalar:
        b = json.loads(f.read_text(encoding="utf-8"))
        (CIKTI / f"{b['id']}.md").write_text(rapor(b), encoding="utf-8")
        print(b["id"], json.dumps(hesapla(b), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
