"""Küresel 1.000 kaynak hedefi: Aşama 1 envanteri.

Mevcut yapılandırmaları (kayıt, adaylar, maliyet, iklim, hayvancılık, su-toprak,
agtech, PDF, resmî tablolar, motorlar) tarar; config/kuresel_1000.json hedef
listesini bunlarla alan adı ve ad üzerinden eşler; her hedef kaynağı dört
duruma ayırır:

  okunuyor            kayıtta, etkin, sunucunun son turunda "ok" (ya da açık veri
                      kanalı bu adla kayıt üretiyor)
  kayitli_okunamiyor  kayıtta ama etkin değil ya da son turda "ok" değil
  yalniz_yapilandirma kayıtta yok, başka bir yapılandırmada geçiyor (okuyucusu kayıt değil)
  eksik               hiçbir yapılandırmada yok

--arsiv verilirse bilgi hazinesini besleme (knowledge_entries kaynak adresi
ve open_data_records kaynak adı) ayrıca sayılır. Türkiye kaynakları (kayıtta
region == "Türkiye") bu hedefin dışındadır. Ağ isteği yapmaz.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

KOK = Path(__file__).resolve().parents[1]
HEDEF = KOK / "config" / "kuresel_1000.json"
YAPILANDIRMALAR = (
    "global_sources", "source_inventory", "source_candidates", "kaynak_adaylari",
    "agris_pilot", "cost_source_catalog", "cost_open_sources", "bilim_tam_metin",
    "iklim_ham_veri", "hayvancilik", "su_toprak", "agtech", "pdf_sources",
    "official_tables", "engines", "bilgi_hazinesi_eksikleri",
)
AD_ALANLARI = ("name", "ad", "kurum", "provider", "source", "title")
# Hedef listesinde olmayan mevcut uluslararası kayıt kaynakları için kategori:
# kayıttaki "kind" alanından türetilir (tahmindir, md çıktısında belirtilir).
KIND_KATEGORI = {"media": "haber_sektorel", "industry": "uretici_kurulusu",
                 "research": "arastirma_enstitusu", "official": "ulusal_tarim_kurumu"}


def host(url: str) -> str:
    h = (urlsplit(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def adres_eslesir(adres: str, url: str) -> bool:
    """adres "alan.org" ya da "alan.org/yol"; alt alan adları da eşleşir."""
    alan, _, yol = adres.lower().partition("/")
    p = urlsplit(url if "://" in url else "https://" + url)
    h = (p.hostname or "").lower()
    if not (h == alan or h.endswith("." + alan)):
        return False
    return not yol or p.path.lower().lstrip("/").startswith(yol)


def _gez(dugum, yol, cikti):
    if isinstance(dugum, dict):
        ad = next((dugum[a] for a in AD_ALANLARI if isinstance(dugum.get(a), str)), None)
        urller = [v for v in dugum.values() if isinstance(v, str) and v.startswith(("http://", "https://"))]
        if ad or urller:
            cikti.append({"yol": yol, "ad": ad, "urller": urller})
        for k, v in dugum.items():
            _gez(v, f"{yol}.{k}", cikti)
    elif isinstance(dugum, list):
        for i, v in enumerate(dugum):
            _gez(v, f"{yol}[{i}]", cikti)
        if dugum and all(isinstance(v, str) and v.startswith(("http://", "https://")) for v in dugum):
            cikti.append({"yol": yol, "ad": None, "urller": list(dugum)})


def yapilandirma_ogeleri(kok: Path = KOK) -> dict[str, list[dict]]:
    sonuc = {}
    for ad in YAPILANDIRMALAR:
        p = kok / "config" / f"{ad}.json"
        if not p.exists():
            sonuc[ad] = None
            continue
        cikti: list[dict] = []
        _gez(json.loads(p.read_text(encoding="utf-8")), ad, cikti)
        sonuc[ad] = cikti
    return sonuc


def sunucu_durumu(server_status: dict | None, arsiv: str | None) -> dict[str, str]:
    """Kaynak adı -> son sunucu turundaki durum."""
    if arsiv:
        import duckdb
        c = duckdb.connect(arsiv, read_only=True)
        try:
            return dict(c.sql(
                "select name, status from server_source_status "
                "where ts = (select max(ts) from server_source_status)").fetchall())
        finally:
            c.close()
    if server_status:
        failed = set(server_status.get("server_sources", {}).get("failed", []))
        return {a: "failed" for a in failed}
    return {}


def besleme(arsiv: str | None) -> tuple[Counter, Counter]:
    """(alan adı -> bilgi kaydı sayısı, kaynak adı -> açık veri kaydı sayısı)."""
    alan, ad = Counter(), Counter()
    if not arsiv:
        return alan, ad
    import duckdb
    c = duckdb.connect(arsiv, read_only=True)
    try:
        for (kaynaklar,) in c.sql("select sources from knowledge_entries").fetchall():
            try:
                for u in json.loads(kaynaklar) if isinstance(kaynaklar, str) else (kaynaklar or []):
                    if isinstance(u, str) and u.startswith("http"):
                        alan[host(u)] += 1
            except ValueError:
                continue
        for kaynak, n in c.sql("select source, count(*) from open_data_records group by 1").fetchall():
            ad[kaynak] = n
    finally:
        c.close()
    return alan, ad


def _kayit_urlleri(s: dict) -> list[str]:
    u = [s.get(k) for k in ("homepage", "feed_url", "sitemap_url", "liste_url") if s.get(k)]
    return u + [x for x in s.get("sitemap_urls") or [] if x]


def say(hedef: dict, kayitlar: list[dict], ogeler: dict, durum: dict[str, str],
        alan_besleme: Counter | None = None, ad_besleme: Counter | None = None,
        sunucu_bilgisi: bool = True) -> dict:
    alan_besleme = alan_besleme or Counter()
    ad_besleme = ad_besleme or Counter()
    disari = [s for s in kayitlar if s.get("region") != "Türkiye"]
    kullanilan: set[str] = set()
    satirlar = []
    for k in hedef["kaynaklar"]:
        adk = k["ad"].casefold()
        eslesen = [s for s in disari
                   if s["name"].casefold() == adk
                   or (k["adres"] and any(adres_eslesir(k["adres"], u) for u in _kayit_urlleri(s)))]
        diger = sorted({c for c, liste in ogeler.items() if c != "global_sources" and liste
                        for o in liste
                        if (o["ad"] and o["ad"].casefold() == adk)
                        or (k["adres"] and any(adres_eslesir(k["adres"], u) for u in o["urller"]))})
        kullanilan.update(s["name"] for s in eslesen)
        satirlar.append(_satir(k, eslesen, diger, durum, alan_besleme, ad_besleme, sunucu_bilgisi))
    for s in disari:
        if s["name"] in kullanilan:
            continue
        k = {"ad": s["name"], "kategori": "dergi" if s.get("issn") or s.get("api") == "openalex_dergi"
             else KIND_KATEGORI.get(s.get("kind"), "arastirma_enstitusu"),
             "tur": "mevcut_kayit", "adres": host(s.get("homepage") or "") or None}
        satirlar.append(_satir(k, [s], [], durum, alan_besleme, ad_besleme, sunucu_bilgisi))

    kategoriler = {}
    for kat in hedef["kategoriler"]:
        ks = [r for r in satirlar if r["kategori"] == kat["id"]]
        c = Counter(r["durum"] for r in ks)
        kategoriler[kat["id"]] = {
            "ad": kat["ad"], "hedef": kat["hedef"], "listede": len(ks),
            **{d: c.get(d, 0) for d in ("okunuyor", "kayitli_okunamiyor", "yalniz_yapilandirma", "eksik")},
            "besliyor": sum(1 for r in ks if r["besleme"]),
        }
    toplam = {a: sum(v[a] for v in kategoriler.values())
              for a in ("hedef", "listede", "okunuyor", "kayitli_okunamiyor", "yalniz_yapilandirma", "eksik", "besliyor")}
    tur = defaultdict(Counter)
    for r in satirlar:
        tur[r["tur"]][r["durum"]] += 1
    return {"toplam": toplam, "kategoriler": kategoriler,
            "tur": {t: dict(c) for t, c in sorted(tur.items())}, "satirlar": satirlar}


def _satir(k, eslesen, diger, durum, alan_besleme, ad_besleme, sunucu_bilgisi):
    if eslesen:
        etkin = [s for s in eslesen if s.get("enabled", True)]
        if sunucu_bilgisi:  # arşiv: yalnız son turda "ok" olan sayılır
            ok = [s for s in etkin if durum.get(s["name"]) == "ok"]
        else:  # yalnız başarısız listesi var
            ok = [s for s in etkin if s["name"] not in durum]
        d = "okunuyor" if ok else "kayitli_okunamiyor"
    else:
        d = "yalniz_yapilandirma" if diger else "eksik"
    acik = sum(ad_besleme.get(s["name"], 0) for s in eslesen) or ad_besleme.get(k["ad"], 0)
    if d in ("yalniz_yapilandirma", "eksik") and acik:
        d = "okunuyor"  # kayıtta değil ama açık veri kanalı (app/open_data.py) kayıt üretiyor
    bilgi = 0
    if k["adres"]:
        alan = k["adres"].split("/")[0]
        bilgi = sum(n for h, n in alan_besleme.items() if h == alan or h.endswith("." + alan))
    return {"ad": k["ad"], "kategori": k["kategori"], "tur": k["tur"], "adres": k["adres"],
            "durum": d, "kayit": [s["name"] for s in eslesen],
            "sunucu": {s["name"]: durum.get(s["name"]) for s in eslesen},
            "yapilandirma": diger, "besleme": {"bilgi_kaydi": bilgi, "acik_veri": acik} if bilgi or acik else {}}


def motorlar(kok: Path = KOK) -> dict:
    d = json.loads((kok / "config" / "engines.json").read_text(encoding="utf-8"))
    return {"durum": dict(Counter(e.get("status") for e in d["engines"])),
            "motorlar": [(e["name"], e.get("status"), e.get("role")) for e in d["engines"]],
            "kurulmamis": [(e["name"], e.get("threshold")) for e in d.get("not_installed", [])]}


DURUM_AD = {"okunuyor": "okunuyor", "kayitli_okunamiyor": "kayıtlı, okunamıyor",
            "yalniz_yapilandirma": "yalnız yapılandırmada", "eksik": "eksik"}


def md(sonuc: dict, ogeler: dict, motor: dict, kaynak_notu: str) -> str:
    t = sonuc["toplam"]
    y = ["# Küresel 1.000 kaynak envanteri (Aşama 1)", "",
         "Bu belge `scripts/kuresel_1000_envanter.py` ile üretilir; elle düzenlenmez. "
         "Türkiye kaynakları (Türkiye 250, 754 ziraat odası) bu hedefin dışındadır.", "",
         f"Sunucu bilgisi: {kaynak_notu}", "",
         "## Toplam", "",
         "| Hedef | Listede | Okunuyor | Kayıtlı, okunamıyor | Yalnız yapılandırmada | Eksik | Hazineyi besliyor |",
         "|---|---|---|---|---|---|---|",
         f"| {t['hedef']} | {t['listede']} | {t['okunuyor']} | {t['kayitli_okunamiyor']} | "
         f"{t['yalniz_yapilandirma']} | {t['eksik']} | {t['besliyor']} |", "",
         "- **Okunuyor:** kayıtta, etkin ve sunucunun son turunda `ok`; ya da kayıtta olmasa da "
         "açık veri kanalı (`open_data_records`) bu adla kayıt üretiyor.",
         "- **Kayıtlı, okunamıyor:** kayıtta ama kapalı ya da son turda `ok` değil.",
         "- **Yalnız yapılandırmada:** kayıtta yok; maliyet, iklim, hayvancılık vb. bir yapılandırmada geçiyor.",
         "- **Hazineyi besliyor:** bilgi hazinesinde (`knowledge_entries`) bu alan adından kayıt ya da "
         "`open_data_records` içinde bu kaynak adıyla kayıt var.",
         "- Hedef listesinde olmayan mevcut uluslararası kayıt kaynakları da sayılır; kategorileri "
         "kayıttaki `kind` alanından türetilmiştir (tür: `mevcut_kayit`).", "",
         "## Kategoriler", "",
         "| Kategori | Hedef | Listede | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik | Besliyor |",
         "|---|---|---|---|---|---|---|---|"]
    for v in sonuc["kategoriler"].values():
        y.append(f"| {v['ad']} | {v['hedef']} | {v['listede']} | {v['okunuyor']} | {v['kayitli_okunamiyor']} | "
                 f"{v['yalniz_yapilandirma']} | {v['eksik']} | {v['besliyor']} |")
    y += ["", "## Kaynak türüne göre (kurum, veri seti ve kanal ayrı sayılır)", "",
          "| Tür | Okunuyor | Okunamıyor | Yalnız yapılandırma | Eksik |", "|---|---|---|---|---|"]
    for tur, c in sonuc["tur"].items():
        y.append(f"| {tur} | {c.get('okunuyor', 0)} | {c.get('kayitli_okunamiyor', 0)} | "
                 f"{c.get('yalniz_yapilandirma', 0)} | {c.get('eksik', 0)} |")
    y += ["", "## Yapılandırma dosyaları", "", "| Dosya | Kaynak/öğe | Farklı alan adı |", "|---|---|---|"]
    for ad, liste in ogeler.items():
        if liste is None:
            y.append(f"| `config/{ad}.json` | dosya yok | |")
            continue
        alanlar = {host(u) for o in liste for u in o["urller"]}
        y.append(f"| `config/{ad}.json` | {len(liste)} | {len(alanlar)} |")
    y += ["", "## Motorlar (`config/engines.json`)", "",
          "Durumlar: " + ", ".join(f"{k}: {v}" for k, v in motor["durum"].items()), "",
          "| Motor | Durum | Görev |", "|---|---|---|"]
    y += [f"| {a} | {d} | {r} |" for a, d, r in motor["motorlar"]]
    y += ["", "Kurulmamış (eşik dolunca değerlendirilecek):", ""]
    y += [f"- {a}: {e}" for a, e in motor["kurulmamis"]]
    for kat_id, v in sonuc["kategoriler"].items():
        y += ["", f"## {v['ad']}", "", "| Kaynak | Tür | Adres | Durum | Kayıt / yapılandırma |", "|---|---|---|---|---|"]
        for r in sonuc["satirlar"]:
            if r["kategori"] != kat_id:
                continue
            nerede = ", ".join(r["kayit"]) or ", ".join(f"`{c}`" for c in r["yapilandirma"])
            if r["besleme"]:
                nerede += f" (besliyor: {r['besleme'].get('bilgi_kaydi', 0)} bilgi, {r['besleme'].get('acik_veri', 0)} açık veri)"
            y.append(f"| {r['ad']} | {r['tur']} | {r['adres'] or 'doğrulanmadı'} | {DURUM_AD[r['durum']]} | {nerede} |")
    return "\n".join(y) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sunucu", help="data dalındaki archive/server-status.json")
    ap.add_argument("--arsiv", help="data dalındaki archive/research.duckdb (salt okunur)")
    ap.add_argument("--md", help="Markdown çıktı yolu")
    a = ap.parse_args(argv)
    hedef = json.loads(HEDEF.read_text(encoding="utf-8"))
    kayitlar = json.loads((KOK / "config" / "global_sources.json").read_text(encoding="utf-8"))
    ogeler = yapilandirma_ogeleri()
    ss = json.loads(Path(a.sunucu).read_text(encoding="utf-8")) if a.sunucu else None
    durum = sunucu_durumu(ss, a.arsiv)
    alan_b, ad_b = besleme(a.arsiv)
    sonuc = say(hedef, kayitlar, ogeler, durum, alan_b, ad_b, sunucu_bilgisi=bool(a.arsiv))
    if a.arsiv:
        not_ = "arşivdeki son sunucu turu (`server_source_status`) ve bilgi hazinesi beslemesi."
    elif ss:
        not_ = f"`server-status.json` başarısız listesi ({ss.get('exported_at', '?')}); besleme sayılmadı."
    else:
        not_ = "verilmedi; kayıtta etkin olan her kaynak okunuyor sayıldı, besleme sayılmadı."
    if a.md:
        Path(a.md).write_text(md(sonuc, ogeler, motorlar(), not_), encoding="utf-8")
    print(json.dumps({"toplam": sonuc["toplam"],
                      "kategoriler": {k: {x: v[x] for x in ("hedef", "okunuyor", "eksik")}
                                      for k, v in sonuc["kategoriler"].items()}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
