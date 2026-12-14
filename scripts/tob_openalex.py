"""Tarım ve Orman Bakanlığı, TAGEM ve bağlı kuruluşların bilimsel yayın künyeleri (OpenAlex; kodla üretilir).

Kurum listesi elle yazılmaz. OpenAlex'teki Türkiye kurumları (country_code:TR) taranır; şu kurallardan birine uyan
kurum alınır (kurallar `config/tob_openalex.json` → `kural`):
  1. Ana sayfasının alan adı Bakanlık ya da bağlı kuruluş alan adıdır (tarimorman.gov.tr, tarim.gov.tr, ogm.gov.tr, ...).
  2. OpenAlex soy ağacında (`lineage`) kök kurum (Bakanlık) vardır.
  3. Kök kurumun OpenAlex kaydında `predecessor` / `successor` olarak geçer (eski bakanlık adları).
Eski adlar (Tarım ve Köyişleri Bakanlığı vb.) ayrıca kurum aramasıyla sorulur; Türkiye kaydı yoksa "kayıt yok" yazılır,
tahminle eşleştirilmez.

Adres aramaları (`kural.adres_aramalari`): OpenAlex'te kurum kaydı olmayan kuruluşlar (TMO, TİGEM, ESK) ve kurum
kimliği atanmamış adresler için yazar adres metni (`raw_affiliation_strings.search`, yalnız Türkiye yazarlı) aranır;
bulunan yayın `adres_eslesmesi` ile işaretlenir. Adres metni eşleşmesi kurum kimliği kadar kesin değildir.

Yayınlar: OpenAlex works, `authorships.institutions.id` filtresi (yazarlardan birinin kurumu listedeki kurumlardan
biri). Tek sorguda birden çok kurum verildiği için aynı yayın bir kez gelir; künyede kurumları listelenir. Ayrıca DOI ile
tekillik uygulanır. Tekilleştirme oranı = 1 - benzersiz / kurum başına yayın toplamı.

Nazik erişim: saniyede en çok 1 istek, 429/5xx'te Retry-After ya da artan bekleme; User-Agent "AgroEngineResearch";
e-posta ya da kişisel bilgi gönderilmez. Künyeler OpenAlex'in CC0 üst verisidir; özet metni depoya yazılmaz.

Çıktı:
  config/tob_openalex.json              kurumlar (kimlik, ad, ana sayfa, grup, yayın sayısı), kaynak, tarih, özet sayılar
  datasets/bilim/tob_kunyeler.jsonl.gz  künyeler (DOI, başlık, yıl, dergi, lisans, açık erişim, PDF adresi, kurumlar,
                                        yazar adları, konular)

    python scripts/tob_openalex.py [--tarih YYYY-AA-GG]
"""
import argparse
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "tob_openalex.json"
KUNYE = ROOT / "datasets" / "bilim" / "tob_kunyeler.jsonl.gz"
API = "https://api.openalex.org"
AJAN = "AgroEngineResearch"
YAZAR_SINIRI = 10
KONU_SINIRI = 3


class Istemci:
    """Saniyede en çok 1 istek; 429/5xx → Retry-After ya da 2, 4, 8… sn (en çok 5 deneme)."""

    def __init__(self, aralik=1.0, opener=None, uyku=time.sleep):
        self.aralik, self.son, self.opener, self.uyku, self.istek = aralik, 0.0, opener, uyku, 0

    def json(self, yol, **params):
        url = f"{API}/{yol}?" + urllib.parse.urlencode(params, safe=":|,")
        for deneme in range(5):
            bekle = self.aralik - (time.monotonic() - self.son)
            if bekle > 0:
                self.uyku(bekle)
            self.son = time.monotonic()
            self.istek += 1
            try:
                if self.opener:
                    return self.opener(url)
                from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY yalnız api.openalex.org'a
                req = urllib.request.Request(openalex_url(url), headers={"User-Agent": AJAN, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                if e.code != 429 and e.code < 500:
                    raise
                ra = (e.headers or {}).get("Retry-After")
                self.uyku(float(ra) if ra and str(ra).isdigit() else 2 ** (deneme + 1))
        raise RuntimeError(f"OpenAlex yanıt vermedi: {url}")


def _kisa(oa_id):
    return str(oa_id or "").rsplit("/", 1)[-1]


def _host(url):
    return (urllib.parse.urlsplit(url or "").hostname or "").lower().removeprefix("www.")


def kurum_sec(turkiye, kok, kural):
    """Türkiye kurumlarından Bakanlık ve bağlı kuruluşlar. `kok`: kök kurumun tam OpenAlex kaydı."""
    alanlar = tuple(kural["alan_adlari"])
    iliskili = {_kisa(a["id"]) for a in kok.get("associated_institutions", [])
                if a.get("relationship") in kural["iliski_turleri"] and a.get("country_code") == "TR"}
    kok_id = _kisa(kok["id"])
    out = []
    for x in turkiye:
        i = _kisa(x["id"])
        h = _host(x.get("homepage_url"))
        nedenler = []
        if h and any(h == a or h.endswith("." + a) for a in alanlar):
            nedenler.append("alan_adi")
        if kok_id in {_kisa(lid) for lid in (x.get("lineage") or [])[1:]}:
            nedenler.append("soy_agaci")
        if i in iliskili:
            nedenler.append("iliskili_kurum")
        if i == kok_id:
            nedenler.append("kok")
        if nedenler:
            out.append({"openalex": i, "ad": x["display_name"], "ana_sayfa": x.get("homepage_url") or "",
                        "ror": x.get("ror") or "", "tur": x.get("type") or "", "yayin": x.get("works_count", 0),
                        "secim": nedenler, "grup": grup(x, kural)})
    return sorted(out, key=lambda k: -k["yayin"])


def grup(x, kural):
    """Raporlama grubu: ana sayfa adresinden (tagem / veteriner / bagli_kurulus / bakanlik)."""
    url = (x.get("homepage_url") or "").lower()
    for g, desenler in kural["gruplar"].items():
        if any(d in url for d in desenler):
            return g
    return "bakanlik"


def kunye(w, secili):
    """OpenAlex work → künye (özet metni yok)."""
    best = w.get("best_oa_location") or {}
    oa = w.get("open_access") or {}
    kaynak = ((w.get("primary_location") or {}).get("source") or {})
    kurumlar = sorted({_kisa(i.get("id")) for a in w.get("authorships") or [] for i in a.get("institutions") or []} & secili)
    yazarlar = [((a.get("author") or {}).get("display_name") or "") for a in (w.get("authorships") or [])[:YAZAR_SINIRI]]
    konular = [t.get("display_name") for t in (w.get("topics") or [])[:KONU_SINIRI] if t.get("display_name")]
    return {"openalex": _kisa(w.get("id")), "doi": (w.get("doi") or "").removeprefix("https://doi.org/") or None,
            "baslik": (w.get("title") or "")[:400], "yil": w.get("publication_year"), "tur": w.get("type"),
            "dergi": kaynak.get("display_name"), "dil": w.get("language"),
            "acik_erisim": bool(oa.get("is_oa")), "oa_durumu": oa.get("oa_status"),
            "lisans": best.get("license"), "pdf": best.get("pdf_url"), "sayfa": best.get("landing_page_url"),
            "kurumlar": kurumlar, "yazarlar": [y for y in yazarlar if y], "konular": konular,
            "geri_cekildi": bool(w.get("is_retracted"))}


SECIM = ("id,doi,title,publication_year,type,language,primary_location,open_access,best_oa_location,"
         "authorships,topics,is_retracted")


YIL_ARALIKLARI = ["-1999", "2000-2009", *[str(y) for y in range(2010, 2027)], "2027-"]


def yayinlar(ist, kimlikler, parca=40):
    """Kurum kimliklerine bağlı bütün yayınlar. Döner: {openalex: work}.
    İmleçle sayfalama OpenAlex'te API anahtarı (kullanıcı e-postası) ister; anahtar alınmaz. Bunun yerine sorgu yıl
    aralıklarına bölünür ve sayfa numarasıyla (`page`) okunur; her aralığın `meta.count` değeri kadar kayıt beklenir."""
    out, eksik = {}, []
    for i in range(0, len(kimlikler), parca):
        for yil in YIL_ARALIKLARI:
            filtre = "authorships.institutions.id:" + "|".join(kimlikler[i:i + parca]) + ",publication_year:" + yil
            sayfa, gelen, beklenen = 1, 0, None
            while True:
                d = ist.json("works", filter=filtre, per_page=200, page=sayfa, select=SECIM)
                beklenen = (d.get("meta") or {}).get("count", 0)
                for w in d.get("results", []):
                    out[_kisa(w["id"])] = w
                gelen += len(d.get("results", []))
                if len(d.get("results", [])) < 200 or gelen >= beklenen:
                    break
                sayfa += 1
            if gelen < beklenen:
                eksik.append({"yil": yil, "beklenen": beklenen, "gelen": gelen})
    yayinlar.eksik = eksik
    return out


def adres_aramasi(ist, ifade):
    """Yazar adres metninde (raw_affiliation_strings) ifadeyi geçen Türkiye yayınları. OpenAlex'te kurum kaydı olmayan
    kuruluşlar (TMO, TİGEM, ESK) ve kurum kimliği atanmamış adresler içindir. Döner: {openalex: work}."""
    out, sayfa = {}, 1
    filtre = f'raw_affiliation_strings.search:"{ifade}",authorships.countries:tr'
    while True:
        d = ist.json("works", filter=filtre, per_page=200, page=sayfa, select=SECIM)
        for w in d.get("results", []):
            out[_kisa(w["id"])] = w
        if len(d.get("results", [])) < 200 or len(out) >= (d.get("meta") or {}).get("count", 0):
            return out
        sayfa += 1


def tekillestir(kunyeler):
    """DOI ile ikinci tekillik (OpenAlex'te aynı DOI iki kayıt olabilir); kurumlar birleştirilir."""
    gor, out = {}, []
    for k in sorted(kunyeler, key=lambda x: x["openalex"]):
        anahtar = (k["doi"] or "").lower() or k["openalex"]
        if anahtar in gor:
            onceki = gor[anahtar]
            onceki["kurumlar"] = sorted(set(onceki["kurumlar"]) | set(k["kurumlar"]))
            onceki["adres_eslesmesi"] = sorted(set(onceki.get("adres_eslesmesi", [])) | set(k.get("adres_eslesmesi", [])))
            onceki.setdefault("ek_openalex", []).append(k["openalex"])
            continue
        gor[anahtar] = k
        out.append(k)
    return out


def ozet(kurumlar, kunyeler, ham):
    cc = re.compile(r"^(cc|public-domain)")
    toplam = sum(k["yayin"] for k in kurumlar)
    yillar = [k["yil"] for k in kunyeler if k["yil"]]
    return {
        "kurum": len(kurumlar), "kurum_basina_yayin_toplami": toplam, "openalex_kaydi": ham,
        "benzersiz_kunye": len(kunyeler),
        "tekillestirme_orani_yuzde": round(100 * (1 - len(kunyeler) / toplam), 2) if toplam else None,
        "yil_2010_2026": sum(1 for y in yillar if 2010 <= y <= 2026),
        "acik_erisim": sum(k["acik_erisim"] for k in kunyeler),
        "pdf_adresi": sum(1 for k in kunyeler if k["pdf"]),
        "cc_lisansli_pdf": sum(1 for k in kunyeler if k["pdf"] and cc.match(k["lisans"] or "")),
        "lisanssiz_acik_pdf": sum(1 for k in kunyeler if k["pdf"] and k["acik_erisim"] and not k["lisans"]),
        "acik_pdf": sum(1 for k in kunyeler if k["pdf"] and k["acik_erisim"]),
        "kapali": sum(1 for k in kunyeler if not k["acik_erisim"]),
        "yalniz_adres_eslesmesi": sum(1 for k in kunyeler if not k["kurumlar"]),
        "grup": {g: sum(1 for k in kurumlar if k["grup"] == g) for g in sorted({k["grup"] for k in kurumlar})},
    }


def uret(ist, c, tarih):
    kural = c["kural"]
    kok = ist.json(f"institutions/{kural['kok_kurum']}")
    turkiye, sayfa = [], 1
    while True:
        d = ist.json("institutions", filter="country_code:TR", per_page=200, page=sayfa,
                     select="id,display_name,works_count,homepage_url,lineage,ror,type")
        turkiye += d.get("results", [])
        if len(d.get("results", [])) < 200:
            break
        sayfa += 1
    kurumlar = kurum_sec(turkiye, kok, kural)
    eski = []
    for ad in kural["eski_adlar"]:
        d = ist.json("institutions", search=ad, select="id,display_name,country_code,works_count")
        tr = [x for x in d.get("results", []) if x.get("country_code") == "TR"]
        eski.append({"ad": ad, "sonuc": [{"openalex": _kisa(x["id"]), "ad": x["display_name"]} for x in tr] or "kayıt yok"})
    secili = {k["openalex"] for k in kurumlar}
    ham = yayinlar(ist, sorted(secili))
    eslesme, adres_sayilari = {}, []
    for g in kural["adres_aramalari"]:
        bulunan = {}
        for ifade in g["ifadeler"]:
            bulunan.update(adres_aramasi(ist, ifade))
        adres_sayilari.append({"grup": g["grup"], "ad": g["ad"], "yayin": len(bulunan),
                               "kurum_kaydinda_olmayan": len(set(bulunan) - set(ham))})
        for i, w in bulunan.items():
            ham.setdefault(i, w)
            eslesme.setdefault(i, set()).add(g["grup"])
    kunyeler = tekillestir([{**kunye(w, secili), "adres_eslesmesi": sorted(eslesme.get(i, ()))} for i, w in ham.items()])
    for k in kurumlar:
        k["kunyede"] = sum(1 for x in kunyeler if k["openalex"] in x["kurumlar"])
    yeni = {**c, "uretildi": tarih, "kaynak": f"{API}/institutions ve {API}/works (CC0 üst veri)",
            "istek_sayisi": ist.istek, "eksik_aralik": getattr(yayinlar, "eksik", []), "adres_aramalari_sonucu": adres_sayilari, "kurumlar": kurumlar, "eski_adlar_sonucu": eski,
            "ozet": ozet(kurumlar, kunyeler, len(ham))}
    return yeni, sorted(kunyeler, key=lambda x: (-(x["yil"] or 0), x["openalex"]))


def yaz(c, kunyeler, config=CONFIG, kunye_yolu=KUNYE):
    Path(config).write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    Path(kunye_yolu).parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(kunye_yolu, "wb", mtime=0) as f:
        for k in kunyeler:
            f.write((json.dumps(k, ensure_ascii=False, sort_keys=True) + "\n").encode())


def oku(kunye_yolu=KUNYE):
    with gzip.open(kunye_yolu, "rt", encoding="utf-8") as f:
        return [json.loads(s) for s in f if s.strip()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tarih", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    x = ap.parse_args(argv)
    c = json.loads(CONFIG.read_text(encoding="utf-8"))
    yeni, kunyeler = uret(Istemci(), c, x.tarih)
    yaz(yeni, kunyeler)
    print(json.dumps(yeni["ozet"], ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
