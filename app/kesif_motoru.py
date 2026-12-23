"""Keşif motoru: eldeki veriden, talimat beklemeden ilişki arar, sınar ve yeni araştırma sorusu üretir.

Editör yönü (22 Aralık 2026): sistem yalnız haber toplayıp makale özetlemesin; eldeki bilgiden kanıtlanabilir yeni bilgi üretsin.

Döngü (yapay zekâsız, aynı veriyle aynı sonuç):
  1 veri   : TÜİK il verimi (2004-...) × il iklimi (CHIRPS yağışı, NASA POWER sıcaklığı), dört mevsim
  2 sınama : her ürün × iklim ölçüsü × mevsim için illerin eğilimden arındırılmış verim ve iklim sapmaları birlikte incelenir.
             Yıllar bütün illerde birlikte karıştırılır (iller aynı yılın havasını paylaşır, ayrı kanıt sayılmaz). Eşik, bütün
             sınamaların en büyüğüne göre konur: yüzlerce ilişki içinden tesadüfen çıkanı eler
  3 kontrol: gelecek yılın havası bu yılın verimini etkileyemez. Aynı elek bu sahte ilişkilere de uygulanır; geçen olursa rapora yazılır
  4 ölçü   : iki yarı dönemde aynı yön, öteki iklim ölçüsü sabitken kalan ilişki, önceki yıllardan sonrakini tahminde kazanç,
             hafızada aynı konuyu işleyen kayıt sayısı (özgünlük)
  5 boşluk : verisi yetmediği için sınanamayan ürünler ve eksik etkenler (sulama, toprak, çeşit, ekim tarihi)
  6 soru   : bulunan ilişki ve ona uymayan iller için yeni araştırma görevi
  7 hafıza : bulgu hazineye kendi sınırlarıyla yazılır; sonuç değişmedikçe yeni kayıt açılmaz

İlişki neden değildir; her kayıt "istatistiksel ilişki, neden kanıtı değil" etiketini taşır. Yayın yok (publish_enabled=false).
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import re

from app import arastirma_kuyrugu, knowledge, veri_tazele
from app.consistency import open_archive_db

V2_KATMAN = "Uzman araştırma motorları"
KOK = Path(__file__).resolve().parents[1]
URUNLER = KOK / "config" / "sebep_sonuc.json"
IKLIM = KOK / "datasets" / "iklim"
SURUM = "2"
ILK_YIL = 2004
MEVSIM = {"önceki güz": (-1, (10, 11, 12)), "kış": (0, (1, 2, 3)), "ilkbahar": (0, (4, 5, 6)), "yaz": (0, (7, 8, 9))}
OLCU = {"yağış": ("mm", 100), "sıcaklık": ("°C", 1)}
EN_AZ_IL, EN_COK_EKSIK_YIL, EN_AZ_PAY = 5, 4, 0.005
KARISTIRMA, ESIK = 2000, 0.05
SINAMA_YILI = 8  # tahmin sınaması: son 8 yıl, her biri yalnız kendinden önceki yıllarla
EN_COK_GOREV = 5
EKSIK_ETKEN = ["sulama", "toprak", "çeşit", "ekim ve hasat tarihi", "gübre", "hastalık ve zararlı"]
ETIKET = "istatistiksel ilişki, neden kanıtı değil"
KAYNAKLAR = {"tuik": "https://data.tuik.gov.tr", "yağış": "https://www.chc.ucsb.edu/data/chirps", "sıcaklık": "https://power.larc.nasa.gov"}
VERI_ADI = {"yağış": "CHIRPS uydu yağış verisi", "sıcaklık": "NASA POWER sıcaklık verisi"}
# Aynı ilişkiyi işleyen yayının başlığında geçmesi gereken sözcük (araştırma yazısının bağlantılı araştırmaları).
BASLIKTA = {"yağış": re.compile(r"\b(?:rain(?:fall)?|precipitation|drought\w*|soil moisture|water (?:stress|deficit)|climat\w+|weather|yağış\w*|kurak\w*)\b", re.I),
            "sıcaklık": re.compile(r"\b(?:temperatures?|heat|warm\w*|cold|frost|climat\w+|weather|sıcak\w*)\b", re.I)}
INGILIZCE = {"yağış": "rainfall", "sıcaklık": "temperature", "önceki güz": "autumn", "kış": "winter", "ilkbahar": "spring", "yaz": "summer"}


def iklim_oku(dizin=IKLIM) -> dict:
    """{(ölçü, il, yıl, ay): değer}. Yağış ilin tarım alanı ortalamasıdır; sıcaklık ildeki noktaların ortalamasıdır."""
    with gzip.open(veri_tazele.dosya(dizin, "agera5_il_yillik.csv.gz"), "rt", encoding="utf-8") as f:
        plaka = {int(r["plaka"]): r["il"] for r in csv.DictReader(f)}
    out, nokta = {}, defaultdict(list)
    with gzip.open(veri_tazele.dosya(dizin, "chirps_il_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v = r["yagis_mm_tarim"] or r["yagis_mm_alan"]
            if v:
                out["yağış", plaka[int(r["plaka"])], int(r["yil"]), int(r["ay"])] = float(v)
    with gzip.open(veri_tazele.dosya(dizin, "nasa_power_nokta_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["t2m_ort"]:
                nokta[r["il"], int(r["yil"]), int(r["ay"])].append(float(r["t2m_ort"]))
    out.update({("sıcaklık", *k): sum(v) / len(v) for k, v in nokta.items()})
    return out


def verim_oku(tuik_db, dosya=URUNLER) -> tuple[dict, dict]:
    """({(ürün, il): {yıl: ln(verim)}}, {ürün: İngilizce adı}). Ülke üretimindeki payı küçük iller alınmaz."""
    urunler = json.loads(Path(dosya).read_text(encoding="utf-8"))["urunler"]
    cesit = {c: u[0] for u in urunler for c in u[2]}
    with open_archive_db(str(tuik_db), read_only=True) as db:
        satir = db.execute("SELECT product_name, province, year, metric, value FROM regional_statistics WHERE metric IN "
                           "('crop_production', 'harvested_area', 'sown_area', 'bearing_trees') ORDER BY ALL").fetchall()
    ham, uretim = defaultdict(lambda: defaultdict(float)), defaultdict(float)
    for ad, il, yil, olcu, deger in satir:
        if ad in cesit and deger not in (None, "") and int(yil) >= ILK_YIL:
            ham[cesit[ad], il, int(yil)][olcu] += float(deger)
    seri, ulke = defaultdict(dict), defaultdict(float)
    for (u, il, yil), d in ham.items():
        payda = d.get("bearing_trees") or d.get("harvested_area") or d.get("sown_area")
        if payda and d.get("crop_production", 0) > 0:
            seri[u, il][yil] = math.log(d["crop_production"] / payda)
            uretim[u, il] += d["crop_production"]
            ulke[u] += d["crop_production"]
    return {k: s for k, s in seri.items() if uretim[k] >= EN_AZ_PAY * ulke[k[0]]}, {u[0]: u[1] for u in urunler}


def mevsimlik(iklim, olcu, il, yil, mevsim, kaydir=0):
    """Mevsimin (ya da (yıl kayması, aylar) penceresinin) yağış toplamı veya sıcaklık ortalaması; ayı eksikse None. Ay 13 ertesi
    yılın ocağıdır (app/varsayim.py: kasım-şubat penceresi)."""
    k, aylar = MEVSIM.get(mevsim, mevsim)
    v = [iklim.get((olcu, il, yil + k + kaydir + (a - 1) // 12, (a - 1) % 12 + 1)) for a in aylar]
    return None if None in v else sum(v) if olcu == "yağış" else sum(v) / len(v)


def _dogru(x, y):
    n, mx, my = len(x), sum(x) / len(x), sum(y) / len(y)
    sx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sx if n and sx else 0.0
    return my - b * mx, b


def _sapma(x, y):
    a, b = _dogru(x, y)
    return [v - a - b * u for u, v in zip(x, y)]


def _birim(v):
    s = math.sqrt(sum(a * a for a in v))
    return [a / s for a in v] if s > 1e-12 else None


def capraz(satirlar, yillar):
    """satirlar: [(yıllar, verim sapması, iklim sapması)]. Yıl × yıl matrisi: köşegen ortalaması ortak ilişki (r)."""
    n, no = len(yillar), {y: i for i, y in enumerate(yillar)}
    m, rler = [[0.0] * n for _ in range(n)], []
    for ys, a, b in satirlar:
        a, b = _birim(a), _birim(b)
        if a is None or b is None:
            rler.append(None)
            continue
        rler.append(sum(p * q for p, q in zip(a, b)))
        for y, p in zip(ys, a):
            satir = m[no[y]]
            for z, q in zip(ys, b):
                satir[no[z]] += p * q
    k = sum(r is not None for r in rler)
    return ([[v / k for v in s] for s in m] if k else m), rler


def tahmin_kazanci(iller) -> float | None:
    """Son yılların her birini yalnız önceki yıllarla tahmin eder. Eğilim + iklim, yalnız eğilime göre ortalama mutlak hatayı
    ne kadar azaltır? 0,10 = %10 daha az hata; eksi değer iklimin tahmini bozduğunu gösterir."""
    yalin = iklimli = 0.0
    for ys, v, x in iller:
        for i in range(max(10, len(ys) - SINAMA_YILI), len(ys)):
            a, b = _dogru(ys[:i], v[:i])
            c, d = _dogru(ys[:i], x[:i])
            _, e = _dogru(_sapma(ys[:i], x[:i]), _sapma(ys[:i], v[:i]))
            hata = v[i] - a - b * ys[i]
            yalin += abs(hata)
            iklimli += abs(hata - e * (x[i] - c - d * ys[i]))
    return 1 - iklimli / yalin if yalin else None


def _hazirla(seri, iklim, urun, olcu, mevsim, yillar, kaydir=0):
    out = {}
    for (u, il), s in seri.items():
        if u != urun:
            continue
        ys = [y for y in yillar if y in s and mevsimlik(iklim, olcu, il, y, mevsim, kaydir) is not None]
        if len(ys) >= len(yillar) - EN_COK_EKSIK_YIL - kaydir:
            out[il] = (ys, [s[y] for y in ys], [mevsimlik(iklim, olcu, il, y, mevsim, kaydir) for y in ys])
    return out


def _ele(sinamalar, n, karistirma, tohum=20261222):
    """Her sınamaya ortak eşikli p değeri: aynı karıştırmada bütün sınamaların en büyüğüyle karşılaştırılır."""
    rng, duzen, en_buyuk = random.Random(tohum), list(range(n)), [0.0] * karistirma
    duzenler = []
    for _ in range(karistirma):
        rng.shuffle(duzen)
        duzenler.append(tuple(duzen))
    for s in sinamalar:
        m = s["m"]
        sifir = [sum(satir[j] for satir, j in zip(m, d)) for d in duzenler]
        olcek = math.sqrt(sum(v * v for v in sifir) / karistirma) or 1.0
        s["z"] = abs(s["r"]) / olcek
        en_buyuk = [max(a, abs(v) / olcek) for a, v in zip(en_buyuk, sifir)]
    for s in sinamalar:
        s["p"] = (1 + sum(v >= s["z"] for v in en_buyuk)) / (karistirma + 1)
    return sinamalar


def ara(seri, iklim, karistirma=KARISTIRMA) -> dict:
    """Bütün ilişkileri sınar; geçenleri ölçüleriyle, sınanamayan ürünleri ve sahte kontrolün sonucunu verir."""
    yillar = list(range(ILK_YIL, max((y for s in seri.values() for y in s), default=ILK_YIL) + 1))
    n, yari = len(yillar), len(yillar) // 2
    gercek, sahte, sinanan = [], [], set()
    urunler = sorted({u for u, _ in seri})
    for u in urunler:
        for olcu in OLCU:
            for mevsim in MEVSIM:
                for kaydir, liste in ((0, gercek), (1, sahte)):
                    if kaydir and mevsim == "önceki güz":
                        continue  # gelecek yılın "önceki güz"ü bu yılın güzüdür; hasattan önceki yağışı içerebilir
                    h = _hazirla(seri, iklim, u, olcu, mevsim, yillar, kaydir)
                    if len(h) < EN_AZ_IL:
                        continue
                    m, rler = capraz([(ys, _sapma(ys, v), _sapma(ys, x)) for ys, v, x in h.values()], yillar)
                    liste.append({"urun": u, "olcu": olcu, "mevsim": mevsim, "h": h, "m": m, "r": sum(m[i][i] for i in range(n)),
                                  "rler": dict(zip(h, rler))})
                    sinanan.add(u)
    _ele(gercek, n, karistirma)
    _ele(sahte, n, karistirma)
    bulgular, elenen = [], []
    for s in sorted(gercek, key=lambda s: (s["p"], -s["z"])):
        d = [s["m"][i][i] for i in range(n)]
        ilk, son = sum(d[:yari]), sum(d[yari:])
        if s["p"] > ESIK:
            continue
        if ilk * son <= 0:
            elenen.append({"urun": s["urun"], "olcu": s["olcu"], "mevsim": s["mevsim"], "neden": "iki yarı dönemde yön değişiyor"})
            continue
        bulgular.append(_bulgu(s, seri, iklim, yillar))
    return {"yillar": [yillar[0], yillar[-1]], "sinama": len(gercek), "sahte_sinama": len(sahte),
            "sahte_gecen": sum(s["p"] <= ESIK for s in sahte), "bulgular": bulgular, "elenen": elenen,
            "sinanamayan": [u for u in urunler if u not in sinanan]}


def _bulgu(s, seri, iklim, yillar) -> dict:
    birim, adim = OLCU[s["olcu"]]
    h, yon = s["h"], 1 if s["r"] > 0 else -1
    ust = alt = 0.0
    kismi = []
    oteki = next(o for o in OLCU if o != s["olcu"])
    for il, (ys, v, x) in h.items():
        a, b = _sapma(ys, v), _sapma(ys, x)
        ust += sum(p * q for p, q in zip(a, b))
        alt += sum(q * q for q in b)
        w = [mevsimlik(iklim, oteki, il, y, s["mevsim"]) for y in ys]
        if None not in w:
            w = _sapma(ys, w)
            kismi.append((ys, _sapma(w, a), _sapma(w, b)))
    m, _ = capraz(kismi, yillar)
    rler = {il: r for il, r in s["rler"].items() if r is not None}
    # Tek ilde |r| > 0,42 yaklaşık %5 düzeyidir (22 yıl); onlarca ilden biri tesadüfen de geçebilir, bu yüzden soru olur, bulgu değil.
    uymayan = sorted((il for il, r in rler.items() if r * yon < -0.42), key=lambda il: rler[il] * yon)
    kazanc = tahmin_kazanci(h.values())
    kayma, aylar = MEVSIM.get(s["mevsim"], s["mevsim"])
    return {"urun": s["urun"], "olcu": s["olcu"], "mevsim": s["mevsim"], "aylar": [12 * kayma + a for a in aylar], "r": round(s["r"], 2), "p_ortak": round(s["p"], 4),
            "etki_yuzde": round(100 * (math.exp(ust / alt * adim) - 1), 1), "etki_birimi": f"+{adim} {birim}", "il_sayisi": len(rler),
            "ayni_yon_yuzde": round(100 * sum(r * yon > 0 for r in rler.values()) / len(rler)),
            "r_oteki_sabit": round(sum(m[i][i] for i in range(len(yillar))), 2) if kismi else None, "oteki": oteki,
            "tahmin_kazanci_yuzde": round(100 * kazanc, 1) if kazanc is not None else None, "uymayan_iller": uymayan,
            "guclu_iller": sorted(rler, key=lambda il: -rler[il] * yon)[:5]}


def cumle(b, yillar) -> str:
    yon = "arttığı" if b["r"] > 0 else "azaldığı"
    fazla = "yağışın fazla" if b["olcu"] == "yağış" else "havanın sıcak"
    etki = f"yüzde {abs(b['etki_yuzde']):g} {'artış' if b['etki_yuzde'] > 0 else 'azalış'}".replace(".", ",")
    return (f"{yillar[0]}-{yillar[1]} verisinde {b['il_sayisi']} ilde, {b['mevsim']} döneminde {fazla} olduğu yıllarda {b['urun']} "
            f"veriminin {yon} görüldü ({b['etki_birimi']} için yaklaşık {etki}; aynı yönü gösteren il oranı yüzde {b['ayni_yon_yuzde']}). "
            "İstatistiksel ilişkidir, neden kanıtı değildir.")


def hafizada(kayitlar, urun, ingilizce, olcu) -> int:
    """Özgünlük ölçüsü: hafızada ürünü ve iklim ölçüsünü birlikte anan araştırma. 0, konunun dünyada yeni olduğunu göstermez."""
    olculer = ("yağış", "rain", "precipitation", "kurak", "drought") if olcu == "yağış" else ("sıcaklık", "temperature", "heat")
    return sum((urun in m or ingilizce in m) and any(o in m for o in olculer) for m in kayitlar)


def anlat(b, yillar) -> str:
    """Bulgunun ölçüleri düz cümleyle; araştırma yazısının ana kaynağı budur (app/yazi_masasi.py)."""
    def s(v):
        return f"{abs(v):g}".replace(".", ",")
    yuksek = "yüksek" if b["r"] > 0 else "düşük"
    kosul = f"{b['mevsim']} yağışı {OLCU['yağış'][1]} mm fazla" if b["olcu"] == "yağış" else f"{b['mevsim']} ortalama sıcaklığı 1 derece yüksek"
    kosul = ("İ" if kosul[0] == "i" else kosul[0].upper()) + kosul[1:]
    c = [f"{yillar[0]}-{yillar[1]} yıllarında {b['il_sayisi']} ilin {b['urun']} verimi (Türkiye İstatistik Kurumu) ile {b['mevsim']} {b['olcu']} kayıtları "
         f"({VERI_ADI[b['olcu']]}) karşılaştırıldı; ikisinin de yıllar içindeki genel eğilimi çıkarıldı.",
         f"{kosul} olan yıllarda verim ortalama yüzde {s(b['etki_yuzde'])} daha {yuksek} çıktı. İllerin yüzde {b['ayni_yon_yuzde']} kadarında yön aynıydı.",
         "İlişkinin en belirgin olduğu iller: " + ", ".join(b["guclu_iller"]) + "."]
    if b.get("uymayan_iller"):
        c.append("Ters yön gösteren iller: " + ", ".join(b["uymayan_iller"][:5]) + ".")
    if b.get("r_oteki_sabit") is not None and b["r_oteki_sabit"] * b["r"] > 0:
        c.append(f"Aynı dönemin {b['oteki']} farkı hesaba katıldığında da ilişkinin yönü değişmedi.")
    if (b.get("tahmin_kazanci_yuzde") or 0) > 0:
        c.append(f"Yalnız önceki yıllara bakılarak yapılan verim tahmininin hatası, {b['olcu']} bilgisi eklenince yüzde {s(b['tahmin_kazanci_yuzde'])} azaldı.")
    c.append("Hesap, birlikte değişimi gösterir; sulama, toprak, çeşit ve ekim tarihinin payını ayırmaz. Bu yüzden ilişkidir, neden değildir.")
    return " ".join(c)


def kayit(b, yillar, ozet, sorular=(), kaynak="kesif_motoru", ek=None) -> dict:
    anahtar = f"kesif:{b['urun']}|{b['olcu']}|{b['mevsim']}"
    return knowledge.entry("discovery", anahtar, {
        "title": f"{b['urun']}: {b['mevsim']} {b['olcu']} ile verim ilişkisi", "subjects": [b["urun"], b["olcu"]],
        "finding": cumle(b, yillar), "evidence": ETIKET, "measures": b, "missing_factors": EKSIK_ETKEN, "questions": list(sorular),
        "reproduce": {"yontem_surumu": SURUM, "veri_ozeti": ozet, "komut": f"python -m app.{kaynak}"}, "years": yillar, **(ek or {})},
        [KAYNAKLAR["tuik"], KAYNAKLAR[b["olcu"]]], origin=kaynak)


def arama_metni(urunler, olcu, dosya=URUNLER) -> str:
    """Aynı ilişkinin başka yerlerdeki sonucunu bulacak İngilizce arama. Mevsim adı yazılmaz: "spring barley" ürünün adıdır."""
    ing = {u[0]: u[1] for u in json.loads(Path(dosya).read_text(encoding="utf-8"))["urunler"]}
    return " ".join([*(ing[u] for u in urunler[:2] if u in ing), "yield", {"yağış": "precipitation"}.get(olcu, "temperature"), "variability"])


def gorevler(bulgular, ingilizce) -> list[dict]:
    """Yeni sorular: önce ilişkiye uymayan iller, sonra ilişkinin nedeni. Aynı soru ikinci görev açmaz (kimlik sabit)."""
    out = []
    for b in bulgular:
        ad = f"{b['mevsim']} {b['olcu']} ve {b['urun']} verimi"
        en = f"{ingilizce[b['urun']]} yield {INGILIZCE[b['mevsim']]} {INGILIZCE[b['olcu']]} Turkey"
        sorular = [(f"{ad} arasındaki ilişkinin nedeni ne; sulama, çeşit ve toprak bunu değiştiriyor mu?", en, "Türkiye", "Türkiye")]
        if b["uymayan_iller"]:
            il = b["uymayan_iller"][0]
            sorular.insert(0, (f"{il} ilinde {ad} ilişkisi neden öteki illerin tersine?", f"{en} {il}", il, "il"))
        for soru, arama, kapsam, tur in sorular:
            kimlik = hashlib.sha256(f"{b['urun']}|{b['olcu']}|{b['mevsim']}|{tur}|{kapsam}".encode()).hexdigest()[:12]
            out.append((tur != "il", {
                "gorev_id": f"kesif-{kimlik}", "kaynak": "sorun", "kaynak_kimligi": f"kesif:{b['urun']}|{b['olcu']}|{b['mevsim']}",
                "konu": "iklim", "urun": b["urun"], "kapsam": kapsam, "eksik": soru, "gerekce": "Keşif motoru veride ilişki buldu; nedeni bilinmiyor",
                "oncelik": "P1", "eksiklik": "baslanmadi", "onerilen_kaynaklar": [arastirma_kuyrugu.ARAMA_ONEKI + arama],
                "talep_eden": "kesif_motoru", "basari_olcutu": "Soruya cevap veren kaynaklı yayın"}))
    return [g for _, g in sorted(out, key=lambda x: x[0])]


def veri_ozeti(seri, iklim) -> str:
    h = hashlib.sha256(SURUM.encode())
    for k in sorted(seri):
        h.update(repr((k, sorted(seri[k].items()))).encode())
    son = max((y for s in seri.values() for y in s), default=0)
    for k in sorted(iklim):
        if ILK_YIL - 1 <= k[2] <= son:  # verimi henüz açıklanmamış yılın iklimi bulguyu değiştirmez; her hafta yeniden hesaplatmasın
            h.update(repr((k, iklim[k])).encode())
    return h.hexdigest()[:16]


def calistir(out, tuik_db, hazine_db, durum_yolu, gorev_db=None, iklim_dizin=IKLIM, karistirma=KARISTIRMA, simdi=None) -> dict:
    simdi, durum_yolu = simdi or datetime.now(timezone.utc), Path(durum_yolu)
    seri, ingilizce = verim_oku(tuik_db)
    iklim = iklim_oku(iklim_dizin)
    ozet = veri_ozeti(seri, iklim)
    durum = json.loads(durum_yolu.read_text(encoding="utf-8")) if durum_yolu.exists() else {}
    yeniden = durum.get("veri_ozeti") != ozet
    if yeniden:
        durum = {"veri_ozeti": ozet, "hesaplandi": simdi.date().isoformat(), "gorevli": durum.get("gorevli", []),
                 **ara(seri, iklim, karistirma)}
    metin = [json.dumps(e["payload"], ensure_ascii=False).lower() for e in knowledge.latest(hazine_db, kinds=["research"])]
    for b in durum["bulgular"]:
        b["hafizada"] = hafizada(metin, b["urun"], ingilizce[b["urun"]], b["olcu"])
    # Hafıza sayısı her gün değişir; kayda girerse her gün yeni sürüm açılırdı. Rapora yazılır, hazineye yazılmaz.
    yeni = knowledge.store(hazine_db, [kayit({k: v for k, v in b.items() if k != "hafizada"}, durum["yillar"], ozet,
                                             [g["eksik"] for g in gorevler([b], ingilizce)])
                                       for b in durum["bulgular"]], simdi.date().isoformat())["added_versions"]
    acilan = []
    if gorev_db:
        acilan = [g for g in gorevler(durum["bulgular"], ingilizce) if g["gorev_id"] not in durum["gorevli"]][:EN_COK_GOREV]
        if acilan:
            arastirma_kuyrugu.uret(gorev_db, acilan, simdi)
            durum["gorevli"] += [g["gorev_id"] for g in acilan]
    gecici = durum_yolu.with_suffix(".tmp")
    gecici.write_text(json.dumps(durum, ensure_ascii=False), encoding="utf-8")
    gecici.replace(durum_yolu)
    r = {**{k: v for k, v in durum.items() if k != "gorevli"}, "yeniden_hesaplandi": yeniden, "yeni_kayit": yeni,
         "yeni_soru": [g["eksik"] for g in acilan], "eksik_etkenler": EKSIK_ETKEN, "etiket": ETIKET, "publish_enabled": False}
    (Path(out) / "kesif-motoru.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("out")
    p.add_argument("--tuik", required=True)
    p.add_argument("--hazine", required=True)
    p.add_argument("--durum", required=True)
    p.add_argument("--gorevler")
    a = p.parse_args(argv)
    if not Path(a.tuik).exists():
        raise SystemExit("TÜİK arşivi yok")
    r = calistir(a.out, a.tuik, a.hazine, a.durum, a.gorevler)
    print(json.dumps({"sinama": r["sinama"], "bulgu": len(r["bulgular"]), "sahte_gecen": r["sahte_gecen"], "yeni_kayit": r["yeni_kayit"],
                      "yeni_soru": len(r["yeni_soru"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
