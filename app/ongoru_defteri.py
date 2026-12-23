"""Öngörü defteri: motorun bulgusu, resmî veri yayımlanmadan yazılan ve tarihi dondurulan tahminle sınanır (editör, 22 Aralık 2026).

Geriye dönük her hesap, sonucu bilinen veriyle yapılır. Burada sıra terstir: önce tahmin yazılır ve depoya girer (kayıt tarihi
GitHub'dadır, sonradan değiştirilemez), sonra TÜİK il tablosu çıkar ve tahmin puanlanır.

  dondur : bulgudaki ürünler için her ilin beklenen verim sapması. Yalnız o yıldan önceki verim ve yağış ile o yılın yağışı kullanılır.
           Ölçüt, başarı eşiği ve 22 plasebo tahmin de dosyaya yazılır; puanlayan bir şey seçemez
  puanla : o yılın il verimi arşive girince çalışır. Girmediyse "veri bekleniyor" der, dosyaya dokunmaz

Ölçüt: hangi il ötekilerden iyi? Tahmin edilen il sırası ile gerçekleşen il sırası arasındaki ilişki (Spearman), üç ürünün ortalaması.
Bütün ülkede verim artmış ya da azalmış olması bu ölçüyü etkilemez; ülke toplamının önceden bilinmesi de tahmine yaramaz.
Plasebo: aynı hesap, o yılın yağışı yerine geçmiş bir yılın yağışı konarak yapılır. Gerçek yağış plaseboları geçmiyorsa bilgi taşımıyordur.

Tek yılın sonucu kanıt değildir; defter her yıl bir satır büyür. Yayın yok, yapay zekâ yok.

Kullanım: python -m app.ongoru_defteri dondur --yil 2026 --tuik tuik.duckdb --yagis nasa_power_gunluk_2026_2026.csv.gz
          python -m app.ongoru_defteri puanla <çıktı klasörü> --tuik tuik.duckdb [--hazine research.duckdb]
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path

from app import kesif_motoru as km, knowledge, veri_tazele

V2_KATMAN = "Uzman araştırma motorları"
SURUM = "1"
DEFTER = km.KOK / "datasets" / "ongoru"
URUNLER = ("arpa", "buğday", "çavdar")  # 22 Aralık 2026'da doğrulanmış üç bulgu: ilkbahar yağışı ile verim
MEVSIM = "ilkbahar"
ESIK = 0.10
EN_AZ_YIL, EN_AZ_IL, ILK_SINAMA = 10, 10, 2015
NASA = "https://power.larc.nasa.gov/"
TUTTU, TUTMADI, BEKLIYOR = "öngörü tuttu", "öngörü tutmadı", "veri bekleniyor"


def yagis_oku(gunluk=None) -> dict:
    """{("yağış", il, yıl, ay): mm}; NASA POWER, ilin ağırlık merkezi. `gunluk`: yeni yılın günlük dosyası (scripts/nasa_power_indir.py)."""
    out, gun = {}, defaultdict(list)
    with gzip.open(veri_tazele.dosya(km.IKLIM, "nasa_power_nokta_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["nokta_turu"] == "il_agirlik_merkezi" and r["yagis_mm_top"]:
                out["yağış", r["il"], int(r["yil"]), int(r["ay"])] = float(r["yagis_mm_top"])
    if gunluk:
        with gzip.open(gunluk, "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["nokta_turu"] == "il_agirlik_merkezi":
                    gun[r["il"], int(r["tarih"][:4]), int(r["tarih"][5:7])].append(r["PRECTOTCORR"])
        for (il, y, a), v in gun.items():
            if "" not in v and len(v) == (datetime(y + a // 12, a % 12 + 1, 1) - datetime(y, a, 1)).days:  # eksik gün varsa ay boş kalır
                out["yağış", il, y, a] = round(sum(map(float, v)), 2)
    return out


def tahmin(seri, yagis, urun, yil) -> dict:
    """{il: {"egilim": ln verim, "sapma": yağışın payı, "yagis": mm, "plasebo": {yıl: sapma}}}; yalnız `yil`den önceki verim kullanılır."""
    out = {}
    for (u, il), s in sorted(seri.items()):
        x_yil = km.mevsimlik(yagis, "yağış", il, yil, MEVSIM) if u == urun else None
        if x_yil is None:
            continue
        ys = [y for y in sorted(s) if y < yil and km.mevsimlik(yagis, "yağış", il, y, MEVSIM) is not None]
        if len(ys) < EN_AZ_YIL:
            continue
        v, x = [s[y] for y in ys], [km.mevsimlik(yagis, "yağış", il, y, MEVSIM) for y in ys]
        (a, b), (c, d), sx = km._dogru(ys, v), km._dogru(ys, x), km._sapma(ys, x)
        _, e = km._dogru(sx, km._sapma(ys, v))
        out[il] = {"egilim": round(a + b * yil, 5), "sapma": round(e * (x_yil - c - d * yil), 5), "yagis": round(x_yil, 1),
                   "plasebo": {str(y): round(e * q, 5) for y, q in zip(ys, sx)}}
    return out


def sira_iliskisi(a, b) -> float:
    """Spearman; eşit değerler ortalama sıra alır."""
    def sira(v):
        d = sorted(v)
        return [d.index(x) + (d.count(x) - 1) / 2 for x in v]
    a, b = sira(a), sira(b)
    n, m = len(a), (len(a) - 1) / 2
    p = (sum((x - m) ** 2 for x in a) * sum((y - m) ** 2 for y in b)) ** .5
    return sum((x - m) * (y - m) for x, y in zip(a, b)) / p if n > 1 and p else 0.0


def puan(tahminler, gercek) -> dict | None:
    """tahminler: {ürün: {il: ...}}, gercek: {(ürün, il): ln verim}. Veri yetmiyorsa None."""
    urun, plasebo = {}, defaultdict(list)
    for u, t in tahminler.items():
        iller = [il for il in t if (u, il) in gercek]
        if len(iller) < EN_AZ_IL:
            return None
        g, p = [gercek[u, il] - t[il]["egilim"] for il in iller], [t[il]["sapma"] for il in iller]
        yalin = sum(map(abs, g))
        urun[u] = {"il": len(iller), "sira_iliskisi": round(sira_iliskisi(p, g), 2),
                   "yon_dogru_yuzde": round(100 * sum(a * b > 0 for a, b in zip(p, g)) / len(g)),
                   "hata_azalmasi_yuzde": round(100 * (1 - sum(abs(a - b) for a, b in zip(g, p)) / yalin), 1) if yalin else None}
        for y in sorted(set.intersection(*(set(t[il]["plasebo"]) for il in iller))):
            plasebo[y].append(sira_iliskisi([t[il]["plasebo"][y] for il in iller], g))
    asil = sum(x["sira_iliskisi"] for x in urun.values()) / len(urun)
    oteki = [sum(v) / len(v) for v in plasebo.values() if len(v) == len(urun)]
    p = (1 + sum(o >= asil for o in oteki)) / (1 + len(oteki))
    return {"urunler": urun, "ortalama_sira_iliskisi": round(asil, 3), "plasebo_sayisi": len(oteki), "p": round(p, 3),
            "sonuc": TUTTU if asil > 0 and p <= ESIK else TUTMADI}


def geriye_donuk(seri, yagis, yillar) -> list[dict]:
    """Aynı ölçüt geçmiş yıllarda ne derdi? Her yıl yalnız öncesiyle tahmin edilir. Eşik bununla seçildi; dondurulan yıla bakılmadı."""
    out = []
    for y in yillar:
        r = puan({u: tahmin(seri, yagis, u, y) for u in URUNLER}, {k: s[y] for k, s in seri.items() if y in s})
        if r:
            out.append({"yil": y, "ortalama_sira_iliskisi": r["ortalama_sira_iliskisi"], "p": r["p"], "sonuc": r["sonuc"]})
    return out


def dondur(yil, tuik_db, gunluk, hedef=DEFTER, simdi=None) -> dict:
    """Tahmini yazar. Var olan dosyanın üstüne yazmaz: dondurulan tahmin değişmez."""
    simdi, yol = simdi or datetime.now(timezone.utc), Path(hedef) / f"{yil}-ilkbahar-yagisi.json"
    if yol.exists():
        raise SystemExit(f"{yol.name} zaten dondurulmuş; değiştirilemez")
    seri, _ = km.verim_oku(tuik_db)
    if any(yil in s for (u, _), s in seri.items() if u in URUNLER):
        raise SystemExit(f"{yil} verimi arşivde var; sonucu bilinen yıl öngörü sayılmaz")
    yagis = yagis_oku(gunluk)
    tahminler = {u: tahmin(seri, yagis, u, yil) for u in URUNLER}
    if any(len(t) < EN_AZ_IL for t in tahminler.values()):
        raise SystemExit("yeterli il yok; yağış dosyası eksik olabilir")
    gecmis = geriye_donuk(seri, yagis, range(ILK_SINAMA, yil))
    d = {"yil": yil, "yontem_surumu": SURUM, "donduruldu": simdi.isoformat(timespec="seconds"), "urunler": tahminler,
         "olcut": "Tahmin edilen ve gerçekleşen il sırasının ilişkisi (Spearman), üç ürünün ortalaması. Tuttu: ortalama artı ve plasebolar arasında p 0,10 ya da altı.",
         "esik": ESIK, "gecmis": gecmis,
         "beklenti": f"Aynı ölçüt geçmiş {len(gecmis)} yılın {sum(g['sonuc'] == TUTTU for g in gecmis)} tanesinde tuttu; {sum(g['ortalama_sira_iliskisi'] > 0 for g in gecmis)} "
                     "tanesinde ilişki artı yöndeydi. Tek yılın tutmaması bulguyu çürütmez, tutması tek başına kanıtlamaz.",
         "bilinenler": "TÜİK'in ülke geneli üretim tahmini dondurmadan önce yayımlanmıştı; hesapta kullanılmadı ve ölçüt ülke genelindeki artıştan etkilenmez.",
         "girdi": {"verim": km.KAYNAKLAR["tuik"], "yagis": NASA, "gunluk_dosya_sha256": hashlib.sha256(Path(gunluk).read_bytes()).hexdigest(),
                   "son_verim_yili": max(y for (u, _), s in seri.items() if u in URUNLER for y in s)}, "publish_enabled": False}
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return d


def kayit(d, r) -> dict:
    return knowledge.entry("verification", f"ongoru:{d['yil']}|{MEVSIM} yağışı", {
        "title": f"{d['yil']} öngörüsü: {MEVSIM} yağışı ile {', '.join(d['urunler'])} verimi", "subjects": [*d["urunler"], "yağış"], "verdict": r["sonuc"],
        "finding": f"{d['donduruldu'][:10]} günü dondurulan il tahmini TÜİK verisiyle puanlandı: il sırası ilişkisi {r['ortalama_sira_iliskisi']:g}, p={r['p']:g}. "
                   "Tek yılın sonucudur; neden kanıtı değildir.", "checks": r, "donduruldu": d["donduruldu"], "yontem_surumu": d["yontem_surumu"]},
        [km.KAYNAKLAR["tuik"], NASA], origin="ongoru_defteri")


def calistir(out, tuik_db, hazine_db=None, defter=DEFTER, gun=None) -> dict:
    gun = gun or datetime.now(timezone.utc).date()
    dosyalar, satir, yeni = sorted(Path(defter).glob("*.json")), [], []
    seri = km.verim_oku(tuik_db)[0] if dosyalar else {}
    for yol in dosyalar:
        d = json.loads(yol.read_text(encoding="utf-8"))
        r = puan(d["urunler"], {k: s[d["yil"]] for k, s in seri.items() if d["yil"] in s})
        satir.append({"yil": d["yil"], "donduruldu": d["donduruldu"], "beklenti": d["beklenti"], **(r or {"sonuc": BEKLIYOR})})
        if r:
            yeni.append(kayit(d, r))
    r = {"gun": gun.isoformat(), "ongoru": satir, "tutan": sum(s["sonuc"] == TUTTU for s in satir), "tutmayan": sum(s["sonuc"] == TUTMADI for s in satir),
         "bekleyen": sum(s["sonuc"] == BEKLIYOR for s in satir),
         "yeni_kayit": knowledge.store(hazine_db, yeni, gun.isoformat())["added_versions"] if hazine_db and yeni else 0, "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "ongoru-defteri.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Tarihi dondurulmuş tahminler ve puanları (yayın yok)")
    alt = p.add_subparsers(dest="komut", required=True)
    a = alt.add_parser("dondur")
    a.add_argument("--yil", type=int, required=True)
    a.add_argument("--tuik", required=True)
    a.add_argument("--yagis", required=True)
    b = alt.add_parser("puanla")
    b.add_argument("out")
    b.add_argument("--tuik", required=True)
    b.add_argument("--hazine")
    a = p.parse_args(argv)
    if a.komut == "dondur":
        d = dondur(a.yil, a.tuik, a.yagis)
        print("ONGORU_DONDURULDU " + json.dumps({"yil": d["yil"], "il": {u: len(t) for u, t in d["urunler"].items()}, "beklenti": d["beklenti"]}, ensure_ascii=False))
    else:
        r = calistir(a.out, a.tuik, a.hazine)
        print("ONGORU_DEFTERI " + json.dumps({k: r[k] for k in ("tutan", "tutmayan", "bekleyen", "yeni_kayit")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
