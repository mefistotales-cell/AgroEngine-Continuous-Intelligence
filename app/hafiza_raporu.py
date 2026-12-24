"""Hafıza raporu: sistem gerçekten yeni bilgi üretiyor mu? (editör isteği, 22 Aralık 2026)

Her gün, biten son gün, son 7 gün ve son 30 gün için altı soruyu hazinedeki kayıtlardan cevaplar; biten her haftanın raporunu
saklar. Yapay zekâ kullanmaz, tahmin etmez; ölçüsü olmayan alan boş (None) kalır.

  1 kaynak    : sunucunun başarıyla okuduğu kaynak, ilk kez okunan kaynak, ilk kez görülen belge
  2 bilgi     : bulgusu yazılı yeni araştırma ve teknoloji kaydı, sistemin veriden çıkardığı kendi bulgusu
                (app/kesif_motoru.py). Haber başlığı, künye ve sistem kaydı ayrı sayılır, bilgi sayılmaz.
                Aynı yayın bir kez sayılır. Künyeyken sonradan okunan yayın, bulgusunun yazıldığı gün yeni bilgidir
  3 destek    : bu bilgilerden DOI'li olan ve en az iki ayrı siteden kaynağı olan; bağımsız doğrulanmış kayıt ayrıca yazılır.
                DOI yayının varlığını gösterir, bulgunun doğrulandığını göstermez
  4 ilişki    : önceki bilgiyle ortak konusu olan yeni bilgi (konu bağı, neden-sonuç değildir) ve yapay zekânın gerekçesiyle
                yazdığı ilişki
  5 süreklilik: döngü sayısı, hatalı döngü, hatadan sonra hatasız döngüye dönüş, en uzun ara
  6 büyüme    : hafızadaki tekil bilgi, dönem başı ve sonu
  bulgu       : asıl ölçü (editör, 22 Aralık 2026): kaç yeni, kaynaklı ve doğrulanmış bulgu üretildi? `dogrulanmis`, bağımsız sınavdan
                (app/bulgu_dogrulama.py) dönem içinde ilk kez geçen ve bugün de geçerli olan kendi bulgularımızdır; bulgu yazıldığı
                gün değil doğrulandığı gün sayılır. `resmi_aciklama`, nedeni resmî belgede yazan açıklamalardır; resmî kaynak
                kanıttır, ama bağımsız sınav değildir, bu yüzden ayrı durur. Makaleden okunan bulgu buraya girmez: onu biz sınamadık
                `yanlislanan` = bağımsız sınavdan kalan + tutmayan öngörü + yanlış bulunup geri çekilen. Konu dışı ya da kapsam dışı diye
                geri çekilen kayıt yanlışlanmış sayılmaz. Hiç yanlışlanmayan bir sistem kendini sınamıyordur; sıfır tek başına iyi değildir
  kalite      : dönemin yeni bilgisi hangi kaynaktan okundu? Her bilgi en güçlü tek basamakta sayılır: tam metni incelenmiş, resmî kurum,
                hakemli dergi özeti, DOI'li özet (hakemliği denetlenmedi), ön baskı, öteki. `guclu_yuzde` ilk üç basamağın payıdır.
                Kendi bulgularımız burada sayılmaz: kaynakları veridir, sınavları `bulgu` alanındadır
  kıyas       : kanıtlı bilgi sayısı ve ölçülmüş bulgu oranı, önceki günlere göre arttı mı? Gün, önceki 7 günün ortancasıyla
                kıyaslanır (bir günlük toplu yükleme sonraki günleri kötü göstermesin); hafta ve ay, bir önceki dönemle

`uretim`: editörün istediği 12 bilgi üretim çıktısı. Kaydı olmayan çıktı None'dır: henüz üretilmiyor ya da ölçülmüyor.
Yayın yok (publish_enabled=false).
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
from statistics import median
from urllib.parse import urlsplit

from app import yanit
from app.consistency import open_archive_db

V2_KATMAN = "Raporlama ve görselleştirme"
BILGI_TURLERI = ("research", "technology", "discovery")
CIKTILAR = ("yeni bulgu", "ilişki keşfi", "araştırma sentezi", "çelişki raporu", "bilgi boşluğu", "yeni hipotez", "neden analizi",
            "eğilim analizi", "risk analizi", "senaryo", "tahmin", "yeni araştırma gündemi")
SAKLANAN_HAFTA = 60
KIYAS_GUN = 7
OLCUM = re.compile(r"%\s?\d|yüzde \d|\d\s?(?:%|percent|kg|g|t|ton|tons|mm|cm|°C|L|l|ha|da|MJ|kcal)(?![a-zçğıöşü])")


def _gun(ts) -> date | None:
    """'20261222T052230Z', '2026-12-22…' ya da tarih → gün."""
    s = str(ts or "").replace("-", "")[:8]
    return date(int(s[:4]), int(s[4:6]), int(s[6:])) if len(s) == 8 and s.isdigit() else None


def _bilgi_mi(tur, payload) -> bool:
    """Öneri cümlesi (app/bulgu_kapisi.py) çalışmanın sonucu değildir; bilgi sayılmaz."""
    if payload.get("geri_cekildi") or payload.get("finding_type") == "oneri":
        return False
    return tur != "research" or not str(payload.get("finding") or "künye").lower().startswith("künye")


def _olculmus(payload) -> bool:
    """Bulguda ölçülmüş bir sayı var mı? Nitel bulgudan daha kolay sınanır; kalite ölçüsü budur."""
    return bool(payload.get("measured_effects")) or bool(OLCUM.search(str(payload.get("finding") or payload.get("description") or "")))


def _bilgiler(satirlar) -> dict:
    """Bütün sürümler (kayıt ve sürüm sırasıyla) → {"bilgi", "oneri", "kunye", "cekilen", "yanlis"}. Aynı DOI tek yayındır."""
    kayitlar = {}
    for tur, anahtar, gun, payload, kaynak in satirlar:
        p, g = json.loads(payload), _gun(gun)
        k = kayitlar.setdefault((tur, anahtar), {"ilk": g, "bulgu": None})
        if k["bulgu"] is None and _bilgi_mi(tur, p):
            k["bulgu"] = g
        k.update(tur=tur, p=p, son=g, kaynaklar=json.loads(kaynak or "[]"))
    yayinlar = {}
    for (tur, anahtar), k in kayitlar.items():
        doi = str(k["p"].get("doi") or "").lower()
        yayinlar.setdefault(f"doi:{doi}" if doi else f"{tur}|{anahtar}", []).append(k)
    out = {"bilgi": [], "oneri": [], "kunye": [], "cekilen": [], "yanlis": []}
    for kimlik, grup in yayinlar.items():
        bilgi = [k for k in grup if _bilgi_mi(k["tur"], k["p"])]
        duran = [k for k in grup if not k["p"].get("geri_cekildi")]
        if bilgi:
            out["bilgi"].append({
                "anahtar": kimlik, "gun": min(k["bulgu"] for k in bilgi),
                "konular": {str(s).casefold() for k in bilgi for s in k["p"].get("subjects") or []},
                "kaynaklar": [s for k in bilgi for s in k["kaynaklar"]], "olculmus": any(_olculmus(k["p"]) for k in bilgi),
                "iliski": any((k["p"].get("onceki_ile_iliski") or {}).get("ilgili") for k in bilgi),
                "kendi": any(k["tur"] == "discovery" for k in bilgi),
                "kalite": min((_kalite(k["p"], k["kaynaklar"]) for k in bilgi), key=KALITE.index),
                "resmi": any(k["p"].get("verification") == RESMI_ACIKLAMA for k in bilgi),
                "soru": sum(len(k["p"].get("questions") or []) for k in bilgi if k["tur"] == "discovery")})
        elif duran:
            out["oneri" if any(k["p"].get("finding_type") == "oneri" for k in duran) else "kunye"].append(min(k["ilk"] for k in duran))
        else:
            out["cekilen"].append(max(k["son"] for k in grup))
            if not all(KONU_DISI.search(str((k["p"].get("geri_cekme") or {}).get("neden"))) for k in grup):
                out["yanlis"].append(max(k["son"] for k in grup))
    return out


KALITE = ("tam_metin", "resmi", "hakemli_ozet", "doi_ozet", "on_baski", "oteki")  # güçlüden zayıfa
GUCLU = KALITE[:3]
RESMI_SITE = re.compile(r"(?:^|\.)(?:gov(?:\.[a-z]{2})?|resmigazete\.gov\.tr|fao\.org|europa\.eu)$")
# bioRxiv, Preprints.org, Research Square, arXiv, SSRN, OSF, Authorea, EarthArXiv
ON_BASKI = re.compile(r"(?:https://doi\.org/)?10\.(?:1101/\d|(?:20944|21203|48550|2139|31219|22541|31223)/)", re.I)
KONU_DISI = re.compile(r"dışı")  # "tarım dışı", "kapsam dışı": kayıt yanlış değildir, yeri burası değildir
RESMI_ACIKLAMA = "resmî kaynakta yazılı"  # app/neden_motoru.py aciklama_kaydi


def _kalite(p, kaynaklar) -> str:
    if p.get("science_level") in ("B3", "B4", "B5", "B6"):
        return "tam_metin"
    if p.get("verification") == RESMI_ACIKLAMA or any(RESMI_SITE.search(s) for s in _siteler(kaynaklar)):
        return "resmi"
    doi = str(p.get("doi") or next((k for k in kaynaklar if "doi.org/" in k), ""))
    if ON_BASKI.match(doi):
        return "on_baski"
    return "hakemli_ozet" if str(p.get("design") or "").startswith("hakemli makale") else "doi_ozet" if doi else "oteki"


def _dogrulamalar(satirlar) -> dict:
    """Bütün doğrulama sürümleri (sırayla) → {"gecen": [ilk geçtiği gün], "kalan": [son sonucun günü], "bekleyen": [...],
    "ongoru_tuttu": [...], "ongoru_tutmadi": [...]}; son sonuç geçerlidir."""
    son, ilk = {}, {}
    for anahtar, gun, payload in satirlar:
        p = json.loads(payload)
        son[anahtar] = ("cekildi" if p.get("geri_cekildi") else p.get("verdict"), _gun(gun))
        if p.get("verdict") == "doğrulandı":
            ilk.setdefault(anahtar, _gun(gun))
    return {"gecen": [ilk[a] for a, (h, _) in son.items() if h == "doğrulandı"], "kalan": [g for h, g in son.values() if h == "doğrulanamadı"],
            "bekleyen": [g for h, g in son.values() if h == "sınanamadı"], "ongoru_tuttu": [g for h, g in son.values() if h == "öngörü tuttu"],
            "ongoru_tutmadi": [g for h, g in son.values() if h == "öngörü tutmadı"]}


def _oku(db) -> dict:
    """Raporun kullandığı kayıtlar; tablo yoksa liste boş kalır."""
    tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    al = lambda tablo, sorgu: db.execute(sorgu).fetchall() if tablo in tablolar else []
    # Son sürüm knowledge.latest ile aynıdır: gün, revizyon, sonra küçük digest.
    # digest ASC ile yürünürse aynı gün+revizyonda büyük digest sonda kalır; ikinci sayım küçük digest'i seçer.
    v = {"haber": [], "bosluk": [], **_bilgiler(al("knowledge_entries", (
        "SELECT kind, key, recorded, payload, sources FROM knowledge_entries WHERE kind IN "
        f"({', '.join(repr(t) for t in BILGI_TURLERI)}) ORDER BY recorded, TRY_CAST(payload->>'revision' AS INTEGER) NULLS FIRST, digest DESC")))}
    v["dogrulama"] = _dogrulamalar(al("knowledge_entries", "SELECT key, recorded, payload FROM knowledge_entries WHERE kind = 'verification' "
                                      "ORDER BY recorded, TRY_CAST(payload->>'revision' AS INTEGER) NULLS FIRST, digest"))
    v["havuz"] = [_gun(r[0]) for r in al("knowledge_entries", "SELECT min(recorded) FROM knowledge_entries WHERE kind = 'synthesis' GROUP BY key "
                                       "HAVING NOT bool_or(coalesce(payload->>'geri_cekildi', 'false') = 'true')")]
    for tur, ilk in al("knowledge_entries", "SELECT kind, min(recorded) FROM knowledge_entries "
                                            "WHERE kind IN ('development', 'institutional_gap') GROUP BY kind, key"):
        v["haber" if tur == "development" else "bosluk"].append(_gun(ilk))
    v["belge"] = [_gun(r[0]) for r in al("intake_versions", "SELECT min(first_seen) FROM intake_versions GROUP BY identity")]
    v["okuma"] = [(ad, _gun(g)) for ad, g in al("server_source_status",
                                                "SELECT DISTINCT name, left(ts, 8) FROM server_source_status WHERE status = 'ok'")]
    v["dongu"] = al("server_runs", "SELECT ts, status FROM server_runs ORDER BY ts")
    v["celiski"] = [r[0] for r in al("cross_verifications", "SELECT count(*) FROM cross_verifications WHERE status = 'çelişkili'")]
    v["dogrulanan"] = {_gun(g): (json.loads(r).get("status_counts") or {}).get("doğrulandı")
                       for g, r in al("target_progress", "SELECT day, report FROM target_progress")}
    v["cozum"] = [_gun(r[0]) for r in al("analysis_queue", "SELECT updated_at FROM analysis_queue "
                                                           "WHERE kind = 'cozum' AND status = 'done'")]
    return v


def _siteler(kaynaklar) -> set[str]:
    return {(urlsplit(k).hostname or "").removeprefix("www.") for k in kaynaklar} - {""}


def _zaman(ts) -> datetime:
    return datetime.strptime(ts, "%Y%m%dT%H%M%SZ")


def _sureklilik(dongu, icinde) -> dict | None:
    d = [(_zaman(ts), durum) for ts, durum in dongu if icinde(_gun(ts))]
    if not d:
        return None
    hatali = [i for i, (_, durum) in enumerate(d) if durum != "ok"]
    ara = [(b[0] - a[0]).total_seconds() / 3600 for a, b in zip(d, d[1:])]
    return {"dongu": len(d), "hatasiz": len(d) - len(hatali), "hatali": len(hatali),
            "hatadan_donus": sum(any(durum == "ok" for _, durum in d[i + 1:]) for i in hatali),
            "en_uzun_ara_saat": round(max(ara), 1) if ara else None}


def donem(v, bas: date, son: date) -> dict:
    """bas ve son dahil dönemin raporu."""
    icinde = lambda g: g is not None and bas <= g <= son
    say = lambda gunler: sum(map(icinde, gunler))
    yeni = [b for b in v["bilgi"] if icinde(b["gun"])]
    onceki = [b for b in v["bilgi"] if b["gun"] and b["gun"] < bas]
    onceki_konu = set().union(*(b["konular"] for b in onceki)) if onceki else set()
    kendi = [b for b in yeni if b["kendi"]]
    # Sistemin kendi bulgusunun kaynağı kullandığı veridir, bulguyu destekleyen ayrı bir yayın değildir.
    disaridan = [b for b in yeni if not b["kendi"]]
    doi = {b["anahtar"] for b in disaridan if "doi.org" in _siteler(b["kaynaklar"])}
    cok = {b["anahtar"] for b in disaridan if len(_siteler(b["kaynaklar"])) >= 2}
    konu_bagi, yazili = sum(bool(b["konular"] & onceki_konu) for b in yeni), sum(b["iliski"] for b in yeni)
    ilk_okuma = {}
    for ad, g in v["okuma"]:
        ilk_okuma[ad] = min(g, ilk_okuma.get(ad, g))
    okuma_basi = min(ilk_okuma.values(), default=None)
    gunler = [g for g in [*v["belge"], *(b["gun"] for b in v["bilgi"])] if g]
    veri_basi = min(gunler, default=None)
    dogrulanan = lambda sinir: next((n for g, n in sorted(v["dogrulanan"].items(), reverse=True) if g <= sinir), None)
    d0, d1 = dogrulanan(bas - timedelta(days=1)), dogrulanan(son)
    r = {"bas": bas.isoformat(), "son": son.isoformat(), "gun": (son - bas).days + 1,
         "olculen_gun": max(0, (son - max(bas, veri_basi)).days + 1) if veri_basi else 0,
         "kaynak": {"okunan": len({ad for ad, g in v["okuma"] if icinde(g)}) if okuma_basi else None,
                    # Ölçümün ilk gününde her kaynak "ilk kez" görünür; o gün yeni sayılmaz.
                    "ilk_kez": sum(icinde(g) and g > okuma_basi for g in ilk_okuma.values()) if okuma_basi else None,
                    "yeni_belge": say(v["belge"])},
         "bilgi": {"yeni": len(yeni), "kendi_bulgusu": len(kendi), "haber": say(v["haber"]), "olculmus": sum(b["olculmus"] for b in yeni),
                   "oneri": say(v["oneri"]), "kunye": say(v["kunye"]), "geri_cekilen": say(v["cekilen"])},
         "destek": {"doi": len(doi), "cok_kaynak": len(cok), "destekli": len(doi | cok), "dogrulanan_toplam": d1,
                    "dogrulanan_artis": d1 - d0 if None not in (d0, d1) else None},
         "bulgu": {"dogrulanmis": say(v["dogrulama"]["gecen"]), "resmi_aciklama": sum(b["resmi"] for b in yeni),
                   "dogrulanamayan": say(v["dogrulama"]["kalan"]), "sinanamayan": say(v["dogrulama"]["bekleyen"]), "havuz_sonucu": say(v["havuz"]),
                   "ongoru_tuttu": say(v["dogrulama"]["ongoru_tuttu"]), "ongoru_tutmadi": say(v["dogrulama"]["ongoru_tutmadi"]),
                   "yanlislanan": say(v["dogrulama"]["kalan"]) + say(v["dogrulama"]["ongoru_tutmadi"]) + say(v["yanlis"])},
         "kalite": {**(sayim := {k: sum(b["kalite"] == k for b in disaridan) for k in KALITE}),
                    "guclu_yuzde": round(100 * sum(sayim[k] for k in GUCLU) / len(disaridan), 1) if disaridan else None},
         "iliski": {"konu_bagi": konu_bagi, "yazili": yazili},
         "sureklilik": _sureklilik(v["dongu"], icinde),
         "buyume": {"once": len(onceki), "sonra": len(onceki) + len(yeni)}}
    uretim = dict.fromkeys(CIKTILAR)
    uretim.update({"yeni bulgu": len(yeni), "ilişki keşfi": yazili + len(kendi), "çelişki raporu": sum(v["celiski"]) if v["celiski"] else None,
                   "bilgi boşluğu": say(v["bosluk"]), "neden analizi": say(v["cozum"])})
    if any(b["kendi"] for b in v["bilgi"]):
        uretim["yeni araştırma gündemi"] = sum(b["soru"] for b in kendi)
    r["uretim"] = uretim
    r["sonuc"] = ("doğrulanmış bulgu üretildi" if r["bulgu"]["dogrulanmis"] else "destekli bilgi eklendi" if r["destek"]["destekli"] else "bilgi eklendi, desteği zayıf" if yeni else
                  "yalnız ham kayıt eklendi" if r["kaynak"]["yeni_belge"] or r["bilgi"]["haber"] else "büyüme yok")
    return r


def kiyasla(simdi: dict, oncekiler: list[dict]) -> dict:
    """Dönem öncekilerden iyi mi? Sayı ile kalite birlikte bakılır: çoğalıp ölçülmüş oranı düşen dönem "ilerledi" sayılmaz."""
    oran = lambda ds: round(100 * sum(d["bilgi"]["olculmus"] for d in ds) / n) if (n := sum(d["bilgi"]["yeni"] for d in ds)) else None
    oncekiler = [d for d in oncekiler if d["olculen_gun"] == d["gun"]]
    k = {"kanitli": simdi["destek"]["destekli"], "onceki_kanitli": None, "onceki_dogrulanmis": None, "olculmus_yuzde": oran([simdi]), "onceki_olculmus_yuzde": None}
    if not oncekiler:
        return {**k, "sonuc": "kıyaslanacak dönem yok"}
    once = k["onceki_kanitli"] = median(d["destek"]["destekli"] for d in oncekiler)
    k["onceki_olculmus_yuzde"] = oran(oncekiler)
    k["onceki_dogrulanmis"] = median(d["bulgu"]["dogrulanmis"] for d in oncekiler)
    if not k["kanitli"] and not once:
        return {**k, "sonuc": "üretim yok"}
    dustu = None not in (k["olculmus_yuzde"], k["onceki_olculmus_yuzde"]) and k["olculmus_yuzde"] < k["onceki_olculmus_yuzde"]
    return {**k, "sonuc": "geriledi" if k["kanitli"] < once else "değişmedi" if k["kanitli"] == once else
            "çoğaldı, ölçülmüş oranı düştü" if dustu else "ilerledi"}


def rapor(arsiv, bugun: date | None = None) -> dict:
    """Biten son gün, son 7 gün, son 30 gün ve biten son hafta (pazartesi-pazar)."""
    bugun = bugun or datetime.now(timezone.utc).date()
    dun, pazar = bugun - timedelta(days=1), bugun - timedelta(days=bugun.isoweekday())
    with open_archive_db(str(arsiv), read_only=True) as db:
        db.execute("SET memory_limit='200MB'")
        db.execute("SET threads=1")
        v = _oku(db)
    r = {"hazirlandi": bugun.isoformat(), "okunmayi_bekleyen": len(v["kunye"])}
    for ad, son, gun, adet in (("gun", dun, 1, KIYAS_GUN), ("hafta", dun, 7, 1), ("ay", dun, 30, 1), ("biten_hafta", pazar, 7, 1)):
        d = lambda i: donem(v, son - timedelta(days=(i + 1) * gun - 1), son - timedelta(days=i * gun))
        r[ad] = d(0)
        r[ad]["kiyas"] = kiyasla(r[ad], [d(i) for i in range(1, adet + 1)])
    return {**r, "publish_enabled": False}


def yaz(arsiv, out, gecmis, bugun: date | None = None) -> dict:
    """Raporu yazar; biten haftayı bir kez geçmişe ekler (sonradan değişmez)."""
    r = rapor(arsiv, bugun)
    gecmis = Path(gecmis)
    haftalar = [h for h in yanit.kayitlar(json.loads(gecmis.read_text(encoding="utf-8"))) if h.get("bas")] if gecmis.exists() else []
    hafta = r.pop("biten_hafta")
    if hafta["olculen_gun"] and hafta["bas"] not in {h["bas"] for h in haftalar}:
        haftalar = [*haftalar, hafta][-SAKLANAN_HAFTA:]
        gecici = gecmis.with_suffix(".tmp")
        gecici.write_text(json.dumps(haftalar, ensure_ascii=False), encoding="utf-8")
        gecici.replace(gecmis)
    r["haftalar"] = haftalar
    Path(out, "hafiza-raporu.json").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("out")
    p.add_argument("--arsiv", required=True)
    p.add_argument("--gecmis", required=True)
    a = p.parse_args(argv)
    r = yaz(a.arsiv, a.out, a.gecmis)
    print(json.dumps({k: r[k]["sonuc"] for k in ("gun", "hafta", "ay")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
