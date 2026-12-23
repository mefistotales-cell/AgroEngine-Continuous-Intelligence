"""Bulgu doğrulama: sistemin veriden çıkardığı her bulgu, onu bulan motordan ayrı dört sınavdan geçer (yapay zekâ yok, yayın yok).

  veri    : iklim verisi değiştirilir. Bulgu CHIRPS yağışı ya da NASA POWER sıcaklığıyla çıktıysa ERA5-Land ile yeniden aranır
            (2015'ten sonrası). Yön aynı kalmalı ve yıllar karıştırıldığında bu kadar güçlü ilişki 20 denemede birden az çıkmalı
  yöntem  : hesap değiştirilir. Eğilim çıkarılmaz, doğru uydurulmaz; art arda gelen yıllarda verim ile iklim aynı yöne mi gitti,
            ona bakılır. Ayrıca her yıl sırayla çıkarılır: bulgu tek bir yıla dayanıyorsa kalır
  kaynak  : bulgu iki kaynağını da yazmalı; iklim dosyasının özeti kaynak kaydındakiyle, verim sayıları editörün TÜİK'ten ayrıca
            indirdiği tabloyla tutmalı
  tekrar  : aynı veri ve aynı yöntemle bulgunun sayıları yeniden hesaplanır; kayıttakiyle aynı çıkmalı

Dördü de geçerse "doğrulandı", biri kalırsa "doğrulanamadı", veri yetmezse "sınanamadı" yazılır. Sonuç ayrı bir kayıttır
(`verification` türü); bulgunun kendisi değişmez ve silinmez.

Sınavın eleme gücü (22 Aralık 2026, gerçek veri): verimi etkileyemeyecek havayla (gelecek yılın iklimi) kurulan 336 sahte ilişkiden
veri sınavını 48'i, yöntem sınavını 15'i, ikisini birden 5'i geçti (yüzde 1,5). Veri sınavı tek başına zayıftır, çünkü yalnız 11 yıla
bakar; bu yüzden dördü birlikte aranır.

Sınırı: verim verisi her sınavda TÜİK'indir. Türkiye il verimini ölçen ikinci bir kurum yok; bu yüzden "doğrulandı", ilişkinin
başka iklim verisi ve başka yöntemle de çıktığını söyler. Neden kanıtı değildir.

Kullanım: python -m app.bulgu_dogrulama <çıktı klasörü> --tuik tuik.duckdb --hazine research.duckdb
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date, datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random

from app import kesif_motoru as km, knowledge, veri_tazele

V2_KATMAN = "Uzman araştırma motorları"
SURUM = "1"
DOGRU, YANLIS, EKSIK = "doğrulandı", "doğrulanamadı", "sınanamadı"
SINAVLAR = ("veri", "yontem", "kaynak", "tekrar")
KARISTIRMA, ESIK = 2000, 0.05
ERA5_ILK_YIL, EN_AZ_YIL, EN_AZ_TUTMA = 2015, 8, 0.99
ERA5 = "https://doi.org/10.24381/cds.e2161bac"
MEDAS = km.KOK / "datasets" / "official" / "medas_il.csv.gz"
DOSYA = {"yağış": ("chirps_il_aylik.csv.gz", "chirps_manifest.json"), "sıcaklık": ("nasa_power_nokta_aylik.csv.gz", "nasa_power_nokta_aylik_manifest.json")}


def era5_oku(dizin=km.IKLIM) -> dict:
    """{(ölçü, il, yıl, ay): değer}; ilin tarım alanı ortalaması. Keşif motorunun kullanmadığı veri."""
    out = {}
    with gzip.open(veri_tazele.dosya(dizin, "era5land_il_aylik.csv.gz"), "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["agirlik"] == "tarim":
                for olcu, alan in (("yağış", "yagis_toplam_mm"), ("sıcaklık", "t2m_ort_c")):
                    if r[alan]:
                        out[olcu, r["il"], int(r["yil"]), int(r["ay"])] = float(r[alan])
    return out


def _seriler(seri, iklim, b, yillar, en_az) -> dict:
    """{il: (yıllar, verim, iklim)}; ay penceresi bulgudaki aylardır (0 ve altı önceki yılın ayıdır)."""
    pencere, out = (0, tuple(b["aylar"])), {}
    for (u, il), s in seri.items():
        if u == b["urun"]:
            ys = [y for y in yillar if y in s and km.mevsimlik(iklim, b["olcu"], il, y, pencere) is not None]
            if len(ys) >= en_az:
                out[il] = (ys, [s[y] for y in ys], [km.mevsimlik(iklim, b["olcu"], il, y, pencere) for y in ys])
    return out


def _r(h, yillar) -> tuple[float, list]:
    m, _ = km.capraz([(ys, km._sapma(ys, v), km._sapma(ys, x)) for ys, v, x in h.values()], yillar)
    return sum(m[i][i] for i in range(len(yillar))), m


def _duzenler(n, tohum=20261222):
    rng, d = random.Random(tohum), list(range(n))
    for _ in range(KARISTIRMA):
        rng.shuffle(d)
        yield tuple(d)


def veri_sinavi(seri, era5, b) -> dict:
    yon, son = 1 if b["r"] > 0 else -1, max((y for (u, _), s in seri.items() if u == b["urun"] for y in s), default=0)
    yillar = list(range(ERA5_ILK_YIL, son + 1))
    h = _seriler(seri, era5, b, yillar, EN_AZ_YIL)
    if len(h) < km.EN_AZ_IL:
        return {"gecti": None, "aciklama": "ERA5-Land ile yeterli il ve yıl yok"}
    r, m = _r(h, yillar)
    p = (1 + sum(yon * sum(m[j][k] for j, k in enumerate(d)) >= yon * r for d in _duzenler(len(yillar)))) / (KARISTIRMA + 1)
    return {"gecti": yon * r > 0 and p <= ESIK, "r": round(r, 2), "p": round(p, 4), "il": len(h), "yillar": [min(min(v[0]) for v in h.values()), son],
            "aciklama": f"ERA5-Land ile {len(h)} ilde ilişki {'aynı' if yon * r > 0 else 'ters'} yönde (r={r:.2f}, p={p:.3f})".replace(".", ",")}


def yontem_sinavi(seri, iklim, b) -> dict:
    """Art arda yıllarda yön uyumu (eğilim ve doğrusallık varsaymaz) ve yıl çıkarma."""
    yon, son = 1 if b["r"] > 0 else -1, max((y for (u, _), s in seri.items() if u == b["urun"] for y in s), default=0)
    yillar = list(range(km.ILK_YIL, son + 1))
    n, no = len(yillar), {y: i for i, y in enumerate(yillar)}
    h = _seriler(seri, iklim, b, yillar, n - km.EN_COK_EKSIK_YIL)
    if len(h) < km.EN_AZ_IL:
        return {"gecti": None, "aciklama": "yeterli il ve yıl yok"}
    isaret = lambda v: (v > 0) - (v < 0)
    t, cift = [[[0] * n for _ in range(n)] for _ in range(n)], 0
    for ys, v, x in h.values():
        iklim_yonu = [(no[p], no[q], isaret(c - d)) for p, c in zip(ys, x) for q, d in zip(ys, x) if p != q]
        for a, z, v0, v1 in zip(ys, ys[1:], v, v[1:]):
            if z == a + 1:
                cift += 1
                satir, s = t[no[z]], isaret(v1 - v0)
                for p, q, w in iklim_yonu:
                    satir[p][q] += s * w
    uyum = lambda d: sum(t[i][d[i]][d[i - 1]] for i in range(1, n))
    gercek = uyum(range(n))
    p = (1 + sum(yon * uyum(d) >= yon * gercek for d in _duzenler(n))) / (KARISTIRMA + 1)
    tam, _ = _r(h, yillar)
    eksik = []
    for y in yillar:
        kisa = {il: tuple(map(list, zip(*[s for s in zip(*u) if s[0] != y]))) for il, u in h.items()}
        eksik.append((yon * _r(kisa, yillar)[0], y))
    zayif, yil = min(eksik)
    ayni = round(50 + 50 * yon * gercek / cift) if cift else 0  # yön uyumu yüzdesi (beraberlik yarım sayılır)
    return {"gecti": yon * gercek > 0 and p <= ESIK and zayif >= 0.5 * abs(tam), "uyum_yuzde": ayni, "p": round(p, 4), "en_zayif_r": round(yon * zayif, 2),
            "en_etkili_yil": yil, "il": len(h), "aciklama": (f"art arda yılların yüzde {ayni} kadarında yön bulguyla uyumlu (p={p:.3f}); {yil} çıkarılınca "
                                                              f"r={yon * zayif:.2f}").replace(".", ",")}


def tuik_tutarliligi(tuik_db, dosya=MEDAS, urunler=km.URUNLER) -> dict:
    """{ürün: (karşılaştırılan, tutan)}: motorun okuduğu TÜİK arşivi ile editörün indirdiği tablo. Aynı kurumun iki ayrı kopyasıdır."""
    from app.consistency import open_archive_db
    cesit = {c: u[0] for u in json.loads(Path(urunler).read_text(encoding="utf-8"))["urunler"] for c in u[2]}
    tablo = {}
    with gzip.open(dosya, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["product_name"] in cesit and r["metric"] in ("crop_production", "harvested_area", "bearing_trees") and r["value"]:
                tablo[r["product_name"], r["province"], int(r["year"]), r["metric"]] = float(r["value"])
    out = {}
    with open_archive_db(str(tuik_db), read_only=True) as db:
        for ad, il, yil, olcu, deger in db.execute("SELECT product_name, province, year, metric, value FROM regional_statistics WHERE metric IN "
                                                   "('crop_production', 'harvested_area', 'bearing_trees')").fetchall():
            t = tablo.get((ad, il, int(yil), olcu)) if ad in cesit and deger not in (None, "") and int(yil) >= km.ILK_YIL else None
            if t is not None:
                k = out.setdefault(cesit[ad], [0, 0])
                k[0] += 1
                k[1] += abs(t - float(deger)) <= 0.005 * max(1.0, abs(t))
    return out


def dosya_tutuyor(olcu, dizin=km.IKLIM) -> bool:
    """İklim dosyası kaynak kaydındaki özetle (özet yazılmamışsa satır sayısıyla) aynı mı?"""
    ad, kayit = DOSYA[olcu]
    ham, bilgi = veri_tazele.dosya(dizin, ad).read_bytes(), json.loads(veri_tazele.dosya(dizin, kayit).read_text(encoding="utf-8"))
    ozet = (bilgi.get("ciktilar") or {}).get(ad)
    ozet = ozet.get("sha256") if isinstance(ozet, dict) else ozet
    return hashlib.sha256(ham).hexdigest() == ozet if ozet else gzip.decompress(ham).count(b"\n") - 1 == bilgi.get("satir")


def kaynak_sinavi(e, b, tutarlilik, dizin=km.IKLIM) -> dict:
    iki = {km.KAYNAKLAR["tuik"], km.KAYNAKLAR[b["olcu"]]} <= set(e["sources"])
    dosya = dosya_tutuyor(b["olcu"], dizin)
    bakilan, tutan = tutarlilik.get(b["urun"], (0, 0))
    if not bakilan:
        return {"gecti": None, "aciklama": "verim sayıları için ikinci TÜİK tablosu yok"}
    oran = tutan / bakilan
    return {"gecti": iki and dosya and oran >= EN_AZ_TUTMA, "kaynaklar_yazili": iki, "iklim_dosyasi_tutuyor": dosya, "verim_karsilastirilan": bakilan, "verim_tutan": tutan,
            "aciklama": f"iki kaynak {'yazılı' if iki else 'eksik'}; iklim dosyası kaydıyla {'aynı' if dosya else 'farklı'}; {bakilan} TÜİK sayısının {tutan} tanesi ikinci tabloyla aynı"}


def tekrar_sinavi(seri, iklim, b, yillar_, ozet_ayni) -> dict:
    yillar = list(range(yillar_[0], yillar_[1] + 1))
    h = _seriler(seri, iklim, b, yillar, len(yillar) - km.EN_COK_EKSIK_YIL)
    if len(h) < km.EN_AZ_IL:
        return {"gecti": None, "aciklama": "bulgu bugünkü veriyle yeniden kurulamadı"}
    r, _ = _r(h, yillar)
    ust = alt = 0.0
    for ys, v, x in h.values():
        a, c = km._sapma(ys, v), km._sapma(ys, x)
        ust, alt = ust + sum(p * q for p, q in zip(a, c)), alt + sum(q * q for q in c)
    etki = round(100 * (km.math.exp(ust / alt * km.OLCU[b["olcu"]][1]) - 1), 1)
    ayni = abs(round(r, 2) - b["r"]) < 0.005 and abs(etki - b["etki_yuzde"]) < 0.05
    if not ayni and not ozet_ayni:  # veri güncellendi; bulguyu motorun kendisi yenileyecek
        return {"gecti": None, "r": round(r, 2), "etki_yuzde": etki, "aciklama": "veri bulgudan sonra güncellendi; bulgu yenilenince sınanır"}
    return {"gecti": ayni, "r": round(r, 2), "etki_yuzde": etki,
            "aciklama": f"yeniden hesap: r={r:.2f}, etki yüzde {etki:g}; kayıtta r={b['r']:.2f}, etki yüzde {b['etki_yuzde']:g}".replace(".", ",")}


def hukum(sinav) -> str:
    s = [sinav[k]["gecti"] for k in SINAVLAR]
    return YANLIS if False in s else EKSIK if None in s else DOGRU


def kayit(e, sinav) -> dict:
    h, ad = hukum(sinav), {"veri": "veri", "yontem": "yöntem", "kaynak": "kaynak", "tekrar": "tekrar"}
    kalan = [ad[k] for k in SINAVLAR if sinav[k]["gecti"] is not True]
    return knowledge.entry("verification", "dogrulama:" + e["key"], {
        "title": e["payload"]["title"], "subjects": e["payload"]["subjects"], "verdict": h, "checks": sinav, "bulgu": e["key"],
        "finding": ("Bulgu başka iklim verisi ve başka yöntemle de çıktı; kaynağı ve hesabı tuttu. Verim verisi tek kurumundur (TÜİK). İlişkidir, neden değildir."
                    if h == DOGRU else f"Bulgu şu sınavlardan geçmedi: {', '.join(kalan)}." if h == YANLIS else f"Şu sınavlar için veri yetmedi: {', '.join(kalan)}."),
        "yontem_surumu": SURUM, "veri_ozeti": (e["payload"].get("reproduce") or {}).get("veri_ozeti")}, sorted({*e["sources"], ERA5}), origin="bulgu_dogrulama")


def degisenler(hazine_db, sonuc) -> list[dict]:
    """Yalnız sonucu değişen kayıt yazılır. Eski bir sonuca dönüş de yeni sürümdür; sayaç olmasa hazine onu eski kayıt sayıp atlardı."""
    onceki, out = {e["key"]: e["payload"] for e in knowledge.latest(hazine_db, ["verification"], include_withdrawn=True)}, []
    for k in sonuc:
        once = onceki.get(k["key"])
        if once is None:
            out.append(k)
        elif {a: v for a, v in once.items() if a != "revision"} != k["payload"]:
            out.append(knowledge.entry(k["kind"], k["key"], {**k["payload"], "revision": knowledge.revision(once)}, k["sources"], origin=k["origin"]))
    return out


def calistir(out, tuik_db, hazine_db, gun: date | None = None, iklim_dizin=km.IKLIM, medas=MEDAS) -> dict:
    gun = gun or datetime.now(timezone.utc).date()
    bulgular = [e for e in knowledge.latest(hazine_db, ["discovery"]) if (e["payload"].get("measures") or {}).get("aylar")]
    sonuc = []
    if bulgular:
        seri, _ = km.verim_oku(tuik_db)
        iklim, era5, tutarlilik = km.iklim_oku(iklim_dizin), era5_oku(iklim_dizin), tuik_tutarliligi(tuik_db, medas)
        ozet = km.veri_ozeti(seri, iklim)
        for e in bulgular:
            b = e["payload"]["measures"]
            sonuc.append(kayit(e, {
                "veri": veri_sinavi(seri, era5, b), "yontem": yontem_sinavi(seri, iklim, b), "kaynak": kaynak_sinavi(e, b, tutarlilik, iklim_dizin),
                "tekrar": tekrar_sinavi(seri, iklim, b, e["payload"]["years"], (e["payload"].get("reproduce") or {}).get("veri_ozeti") == ozet)}))
    yazilacak = degisenler(hazine_db, sonuc)
    yeni = knowledge.store(hazine_db, yazilacak, gun.isoformat())["added_versions"] if yazilacak else 0
    r = {"gun": gun.isoformat(), "bulgu": len(bulgular), "sonuc": dict(Counter(k["payload"]["verdict"] for k in sonuc)), "yeni_kayit": yeni,
         "ayrinti": [{"bulgu": k["payload"]["title"], "sonuc": k["payload"]["verdict"], **{s: k["payload"]["checks"][s] for s in SINAVLAR}} for k in sonuc],
         "sinir": "verim verisi her sınavda TÜİK'indir; doğrulama neden kanıtı değildir", "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "bulgu-dogrulama.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Sistemin kendi bulgularını başka veri ve yöntemle sınar (yayın yok)")
    p.add_argument("out")
    p.add_argument("--tuik", required=True)
    p.add_argument("--hazine", required=True)
    a = p.parse_args(argv)
    r = calistir(a.out, a.tuik, a.hazine)
    print("BULGU_DOGRULAMA " + json.dumps({k: r[k] for k in ("bulgu", "sonuc", "yeni_kayit")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
