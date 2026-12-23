"""Sorundan çözüme çok dilli keşif (V7 CLC Aşama 4): bir tarım/hayvancılık sorunu için o an dünyadaki bilgiye ulaşır.

Akış:
  1. Sorun → konu + ürün (+ il) → 6 dilde sorgu (`config/kesif_terimleri.json`; terimler çeviridir, veri değildir).
  2. Erişilebilir her kaynakta arama (`multilingual_pilot.SAGLAYICILAR`: OpenAlex, Europe PMC, Crossref, DOAJ,
     Semantic Scholar). Her istek robots kapısından geçer; ret aşılmaz, "erişilemedi" olarak kaydedilir.
  3. Aynı yayın tekilleştirilir (DOI, yoksa başlık); konu ilgisi ürün + sorun terimiyle ölçülür.
  4. Özetten aday çözüm cümleleri: etki fiili (artırdı/azalttı/önledi…) + sayı ya da öneri kalıbı, özgün dilde alıntı.
  5. Türkçe rapor: sorun → dünyada denenmiş aday çözümler (kaynak, yıl, ülke, dil, açık erişim) → eksikler →
     otomatik erişilemeyen kaynaklar için editörün tarayıcıyla bakabileceği arama adresleri.
  6. İsteğe bağlı: görev kuyruğuna (arastirma_kuyrugu) denenen kaynak × dil, aday ve deneyim kaydı.

Sınırlar: Aday çözüm kanıtlanmış gerçek değildir (özetten seçilmiş cümle; tam metin ve Türkiye uygunluğu denetlenmedi).
Yapay zekâ kullanılmaz, çeviri ya da yorum eklenmez, yayın yapılmaz, ortak hazineye yazılmaz.

    python -m app.cozum_kesfi --konu don --urun citrus --sorun "Narenciyede don zararı" --out CIKTI [--il Adana]
    python -m app.cozum_kesfi --kuyruk KUYRUK.sqlite --en-cok 2 --sahip kesif-1 --out CIKTI
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from app import arastirma_dersleri as dersler, bulgu_kapisi
from app import multilingual_pilot as mp

V2_KATMAN = "Uzman araştırma motorları"  # motor envanteri (V2 §12) katmanı
TERIM_DOSYASI = Path(__file__).resolve().parents[1] / "config" / "kesif_terimleri.json"
EN_COK_CUMLE = 3
# Otomatik aranamayan kaynaklar (robots ya da bot doğrulaması; neden: mp.ROBOTS_RET): editör tarayıcıyla bakabilir.
EDITOR_ARAMA = {
    "SciELO": "https://search.scielo.org/?q={q}",
    "DergiPark": "https://dergipark.org.tr/tr/search?q={q}",
    "HAL": "https://hal.science/search/index/?q={q}",
    "AGRIS": "https://agris.fao.org/search/en?query={q}",
}


def terimler(path=TERIM_DOSYASI):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sorun_anahtari(konu, t):
    konu = (konu or "").strip()
    konu = t["konu_esleme"].get(konu, konu)
    return konu if konu in t["sorunlar"] else None


def sorgular(konu, urun, t, serbest=None, diller=None):
    """[(dil, sorgu)]: ürün adı + sorun terimi her dilde. Sözlükte olmayan konu için yalnız Türkçe serbest metin."""
    diller = diller or t["diller"]
    s = sorun_anahtari(konu, t)
    u = t["urunler"].get(urun or "", {})
    out = []
    for d in diller:
        parca = [u.get(d, "")] if u else []
        if s:
            parca.append(t["sorunlar"][s][d])
        elif d == "tr" and (serbest or konu):
            parca.append(serbest or konu)
        q = " ".join(p for p in parca if p).strip()
        if q and (s or d == "tr"):
            out.append((d, q))
    return out


def _kokler(metinler):
    """Eşleşme için sözcük kökleri (ilk 5 harf, en az 4 harfli sözcükler)."""
    return {w[:5] for m in metinler for w in re.findall(r"[^\W\d_]{4,}", (m or "").lower())}


_GENEL = _kokler(["management practices damage control reduction improving adoption benefits manejo prácticas "
                  "práticas pratiques gestion uygulamaları azaltma Maßnahmen Management"])


def cekirdek_desen(terimler_):
    """Sözcük başında eşleşen çekirdek terim deseni (büyük/küçük harf duyarsız; Türkçe İ/ı dahil)."""
    if not terimler_:
        return None
    return re.compile(r"(?<![^\W\d_])(" + "|".join(re.escape(x.strip().lower()) for x in terimler_) + ")", re.I)


def _kucuk(m):
    return (m or "").replace("İ", "i").replace("I", "ı").lower()


def ilgi(kayit, urun_kok, sorun_kok, cekirdek=None):
    """Konu ilgisi: ürün kökü (varsa zorunlu), sorunun çekirdek terimi (varsa zorunlu) ve sorun kökü sayısı."""
    ham = (kayit["baslik"] or "") + " " + (kayit["ozet"] or "")
    metin = _kokler([ham])
    u = bool(urun_kok & metin) if urun_kok else True
    c = bool(cekirdek.search(_kucuk(ham)) or cekirdek.search(ham.lower())) if cekirdek else True
    s = len((sorun_kok - _GENEL) & metin)
    return {"urun": u, "cekirdek": c, "sorun_terimi": s, "ilgili": u and c and s >= 1}


ETIKET = re.compile(r"</?[A-Za-z][A-Za-z0-9]*(?:\s[^<>]*)?/?>")


def duz_metin(metin):
    """Özet metnindeki HTML/JATS kalıntısı: varlıklar (iki kez kodlanmış `&amp;nbsp;`, `&#8722;` dahil) çözülür,
    etiketler satır sonu olur. `p < 0.05` gibi karşılaştırmalar etiket sayılmaz (sınav 100: 32 bulgunun 4'ünde kalıntı)."""
    m = metin or ""
    for _ in range(2):
        m = html.unescape(m)
    return ETIKET.sub("\n", m).replace("\xa0", " ")


def cumleler(metin):
    """Cümleler; paragraf/başlık satır sonları da sınırdır (\"Figure 1\" gibi başlık bir sonraki cümleye yapışmaz)."""
    parcalar = []
    for satir in re.split(r"\s*\n\s*", duz_metin(metin)):
        for p in re.split(r"(?<=[.!?])\s+(?=[^\W\d_]|\d)", satir):
            # "R. solani", "cv. Grande Naine", "36.7% vs. 12%": kısaltmanın noktası cümle sonu değildir.
            if parcalar and parcalar[-1] is not None and bulgu_kapisi.kisaltmada_kesildi(parcalar[-1], p):
                parcalar[-1] += " " + p
            else:
                parcalar.append(p)
        parcalar.append(None)  # satır sonu her zaman cümle sınırıdır
    return [c.strip() for c in parcalar if c and len(c.strip()) > 25]


# Şekil/tablo/kaynak numarası ölçüm değildir.
ATIF_NO = re.compile(r"\b(?:fig(?:ure|ura)?s?|tab(?:le|la|ela|lo)?s?|şekil|cuadro|abb(?:ildung)?|eq(?:uation)?)\.?\s*"
                     r"\d+[a-z]?|\[\d+(?:\s*[,–-]\s*\d+)*\]", re.I)


# Ölçüm sayısı: yıl (1900–2099) sayılmaz; yüzde, ondalık ya da birimli sayı ya da yıl olmayan tam sayı.
SAYI = re.compile(r"(?<![\w.,])(?!(?:19|20)\d{2}(?!\d|[.,]\d|\s*%))\d+(?:[.,]\d+)?\s*(?:%|°|‰)?")


# Nitel etki yalnız sonuç bildiren cümlede sayılır (amaç/giriş cümlesi değil).
SONUC = re.compile(r"\b(result\w*|show\w*|found|indicat\w*|demonstrat\w*|conclu\w*|resultad\w*|mostr\w*|demostr\w*|"
                   r"indic\w*|conclu\w*|résultat\w*|montr\w*|Ergebnis\w*|zeigt\w*|sonuç\w*|göster\w*|bulun\w*|"
                   r"was|were|fue|foi|ont|wurde\w*)\b", re.I)


EN_UZUN_CUMLE = 600


def cozum_cumleleri(metin, t, en_cok=EN_COK_CUMLE):
    """Özetteki aday çözüm cümleleri: (etki fiili VE sayı) ya da öneri kalıbı; dil fark etmeksizin tüm kalıplar denenir."""
    etki = [re.compile(p, re.I) for p in t["etki_kaliplari"].values()]
    oneri = [re.compile(p, re.I) for p in t["oneri_kaliplari"].values()]
    out = []
    for c in cumleler(metin):
        sinif, _ = bulgu_kapisi.sinifla(c)
        if sinif is None or len(c) > EN_UZUN_CUMLE:  # kesilen cümle yarım cümledir; uzun olan atlanır
            continue
        sayi = SAYI.search(ATIF_NO.sub(" ", c))
        etkili = any(p.search(c) for p in etki)
        # "Results suggest that X increased Y" öneri değil sonuçtur; öneri olup olmadığına kapı karar verir.
        tur = "oneri" if sinif == "öneri" else "olculmus_etki" if sayi and etkili else \
              "nitel_etki" if (etkili and SONUC.search(c)) or any(p.search(c) for p in oneri) else None
        if tur:
            out.append({"cumle": c, "tur": tur})
    sira = {"olculmus_etki": 0, "oneri": 1, "nitel_etki": 2}
    return sorted(out, key=lambda x: sira[x["tur"]])[:en_cok]


META_OZET = ("citation_abstract", "dc.description", "dcterms.abstract", "eprints.abstract")


BOS_ETIKET = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
OZET_SINIFI = re.compile(r"(?:^|[\s_-])abstract(?:[\s_-]|text|content|$)", re.I)


def meta_ozetleri(html):
    """Yayıncının sayfada beyan ettiği özetler, dilleriyle: (1) özet meta etiketleri (OJS/DergiPark/Highwire/Dublin
    Core); (2) sınıfı ya da kimliği "abstract" olan öğe (ör. DergiPark `abstract-text`: ikinci dildeki özet yalnız
    gövdede). Genel `description`/`og:description` alınmaz (site tanıtımı ya da kısaltılmış metin olabilir)."""
    from html.parser import HTMLParser

    class _M(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.out, self.derin, self.parca, self.dil = [], 0, [], ""

        def handle_starttag(self, tag, attrs):
            d = {k.lower(): v or "" for k, v in attrs}
            if tag == "meta":
                if d.get("name", "").lower() in META_OZET and len(d.get("content", "").split()) >= 30:
                    self.out.append({"dil": (d.get("xml:lang") or d.get("lang") or "")[:2].lower() or "bilinmiyor",
                                     "metin": " ".join(d["content"].split())})
                return
            if tag in BOS_ETIKET:
                return
            if self.derin:
                self.derin += 1
            elif tag in ("div", "section", "p", "blockquote") and OZET_SINIFI.search(f"{d.get('class', '')} {d.get('id', '')}"):
                self.derin, self.parca, self.dil = 1, [], (d.get("lang") or d.get("xml:lang") or "")[:2].lower()

        def handle_endtag(self, tag):
            if not self.derin or tag in BOS_ETIKET:
                return
            self.derin -= 1
            if not self.derin:
                metin = " ".join(" ".join(self.parca).split())
                if len(metin.split()) >= 30:
                    self.out.append({"dil": self.dil or "bilinmiyor", "metin": metin})

        def handle_data(self, data):
            if self.derin:
                self.parca.append(data)
    m = _M()
    m.feed(html)
    tekil = {}
    for o in m.out:
        tekil.setdefault(re.sub(r"\W+", "", o["metin"].lower())[:200], o)
    return list(tekil.values())


PMC_URL = re.compile(r"^https://(?:europepmc\.org/(?:article/PMC/|articles/)|www\.ncbi\.nlm\.nih\.gov/pmc/articles/)(PMC\d+)", re.I)


def europepmc_tam_metin(ist, pmcid):
    """Europe PMC resmî REST tam metni (JATS XML; açık erişim alt kümesi). Kaynakça (ref-list) alınmaz."""
    from defusedxml import ElementTree as ET
    raw = ist.ham(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML")
    kok = ET.fromstring(raw)
    parca = []
    for bolum in (kok.find(".//abstract"), kok.find(".//body")):
        if bolum is None:
            continue
        for p in bolum.iter("p"):
            parca.append(" ".join("".join(p.itertext()).split()))
    return "\n".join(x for x in parca if x)


def acik_metinden(ist, adaylar, t, en_cok=10):
    """Özetinde çözüm cümlesi olmayan adaylar için açık erişimli kopyadan metin (robots kapısı, https, boyut sınırı).

    Sıra: (1) PMC kopyası → Europe PMC resmî tam metin API'si (HTML sayfası bot korumalı olduğundan);
    (2) HTML kopya → yayıncı meta özetleri (tüm diller) + Trafilatura ana metni. Metin saklanmaz; yalnız en çok
    EN_COK_CUMLE kısa alıntı tutulur. PDF kopyalar burada okunmaz (tam metin katmanı: science_fulltext + Docling).
    Ölçüm (13 sayfa, 13 Aralık 2026): Crawl4AI canlı tarayıcı ile ham HTML aynı metni verdi (JS gerekmedi); farkın
    yararlı kısmı ikinci dildeki özetti, gerisi kaynakça/menü — bu yüzden tarayıcı yerine meta özetleri okunur."""
    from app.content_intake import trafilatura_text
    say = {"denenen": 0, "metin": 0, "cozum": 0, "erisilemedi": 0, "metin_yok": 0, "pmc_api": 0, "meta_ozet": 0}
    for a in adaylar:
        if a["cozumler"] or say["denenen"] >= en_cok:
            continue
        kopyalar = [u for u in a["acik_kopyalar"] if u and u.startswith("https://") and not u.lower().endswith(".pdf")]
        pmc = next((m.group(1).upper() for u in kopyalar for m in [PMC_URL.match(u)] if m), None)
        url = next(iter(kopyalar), None)
        if not (pmc or url):
            continue
        say["denenen"] += 1
        try:
            if pmc:
                metin, yol, kaynak = europepmc_tam_metin(ist, pmc), "Europe PMC tam metin API", pmc
                say["pmc_api"] += 1
            else:
                raw = ist.ham(url)
                if raw[:5] == b"%PDF-":
                    a["metin_durumu"] = "PDF (tam metin katmanına bırakıldı)"
                    continue
                html = raw[:2_000_000].decode("utf-8", errors="replace")
                meta = meta_ozetleri(html)
                govde = trafilatura_text(html) or ""
                metin = "\n".join([o["metin"] for o in meta] + [govde])
                yol = "meta özet " + "/".join(o["dil"] for o in meta) + " + Trafilatura" if meta else "Trafilatura"
                kaynak = url
                if meta:
                    say["meta_ozet"] += 1
                    a["meta_ozet_dilleri"] = [o["dil"] for o in meta]
        except mp.Erisilemedi as e:
            a["metin_durumu"] = f"erişilemedi: {e.neden}"
            say["erisilemedi"] += 1
            continue
        except Exception as e:  # noqa: BLE001 — bozuk XML/HTML: kayda geçer, keşif sürer
            a["metin_durumu"] = f"metin ayrıştırılamadı: {type(e).__name__}"
            say["metin_yok"] += 1
            continue
        if len(metin.split()) < 150:
            a["metin_durumu"] = f"yeterli metin çıkarılamadı ({yol}, {len(metin.split())} sözcük)"
            say["metin_yok"] += 1
            continue
        say["metin"] += 1
        a["cozumler"] = cozum_cumleleri(metin, t)
        a["metin_durumu"] = f"açık kopya okundu ({yol}, {len(metin.split())} sözcük)"
        if a["cozumler"]:
            a["metin_kaynagi"] = f"açık kopya ({yol}): {kaynak}"
            say["cozum"] += 1
    return say


def kesfet(sorun, konu, urun, istemci=None, saglayicilar=None, diller=None, n=8, t=None, il=None, metin_ust=10, ders_dislama=True,
           atla=None, arama=None):
    """Sorun için çok dilli keşif. Ağa yalnız `istemci` (multilingual_pilot.Istemci) üzerinden çıkar.

    `atla`: {(sağlayıcı, dil): neden} — deneyim hafızasına göre verimsiz birleşimler istenmez; denemede
    `atlandi` durumuyla kayda geçer (sessizce düşmez).

    `arama`: çözüm üreticinin İngilizce arama metni; sözlük sorgusunun yerine geçer, en az iki kök eşleşmesi istenir.

    `ders_dislama`: ders kaydının etkin ortak dışlama dersleri (D01) başlık + özete uygulanır; elenen yayın sayısı
    denemede `ders_dislanan` olarak yazılır. Ham adayları kendi denetimiyle süzen ölçüm betikleri False geçer."""
    t = t or terimler()
    ist = istemci or mp.Istemci()
    saglayicilar = saglayicilar or list(mp.SAGLAYICILAR)
    qs = sorgular(konu, urun, t, serbest=sorun, diller=diller)
    s = sorun_anahtari(konu, t)
    urun_kok = _kokler((t["urunler"].get(urun or "") or {}).values())
    # Narenciye yayınları çoğu zaman citrus yerine orange/lemon/mandarin yazar; kök eşleşmesi bunları da alsın.
    if urun == "citrus":
        urun_kok |= _kokler(["orange", "lemon", "mandarin", "grapefruit", "portakal", "limon", "mandalina"])
    sorun_kok = _kokler((t["sorunlar"].get(s) or {}).values()) if s else _kokler([sorun or konu])
    cekirdek = cekirdek_desen((t.get("cekirdek") or {}).get(s)) if s else None
    if arama:
        qs, urun_kok, sorun_kok, cekirdek = [("en", arama)], set(), _kokler([arama]), None
    en_az_terim = min(2, len(sorun_kok - _GENEL)) if arama else 1
    denemeler, adaylar, basliklar = [], {}, {}
    for dil, q in qs:
        for ad in saglayicilar:
            fn = mp.SAGLAYICILAR[ad]
            # OpenAlex dil süzgeci gerçek dili seçer; diğerleri sorgu diliyle arar. Semantic Scholar yalnız İngilizce.
            if ad == "semanticscholar" and dil != "en":
                continue
            if (ad, dil) in (atla or {}):
                denemeler.append({"saglayici": ad, "dil": dil, "sorgu": q, "durum": "atlandi", "sayi": 0, "neden": atla[(ad, dil)]})
                continue
            try:
                kayitlar = fn(ist, q, n=n, dil=(dil if ad == "openalex" and dil != "en" else None))
                d = {"saglayici": ad, "dil": dil, "sorgu": q, "durum": "sonuc_var" if kayitlar else "sonuc_yok",
                     "sayi": len(kayitlar), "neden": None}
            except mp.Erisilemedi as e:
                kayitlar, d = [], {"saglayici": ad, "dil": dil, "sorgu": q, "durum": "erisilemedi", "sayi": 0, "neden": e.neden}
            except (ValueError, KeyError, TypeError) as e:
                kayitlar, d = [], {"saglayici": ad, "dil": dil, "sorgu": q, "durum": "hata", "sayi": 0,
                                   "neden": f"yanıt biçimi: {type(e).__name__}"}
            ilgili = 0
            for k in kayitlar:
                if not k["baslik"]:
                    continue
                bkey = "baslik:" + re.sub(r"\W+", " ", k["baslik"].lower()).strip()
                # DOI'li ve DOI'siz aynı yayın: başlık ikinci anahtardır (önce görülen anahtar korunur)
                anahtar = basliklar.get(bkey) or (k["kimlik"] if k["doi"] else bkey)
                basliklar.setdefault(bkey, anahtar)
                g = ilgi(k, urun_kok, sorun_kok, cekirdek)
                if not g["ilgili"] or g["sorun_terimi"] < en_az_terim:
                    continue
                if ders_dislama and dersler.dislama_eslesmesi(k["baslik"] + " " + (k.get("ozet") or "")):
                    d["ders_dislanan"] = d.get("ders_dislanan", 0) + 1
                    continue
                ilgili += 1
                var = adaylar.get(anahtar)
                if var:
                    var["bulan"].append(f"{ad}:{dil}")
                    for alan in ("ozet", "dil", "yil", "dergi", "lisans", "doi"):
                        var[alan] = var[alan] or k[alan]
                    var["ulkeler"] = sorted(set(var["ulkeler"]) | set(k["ulkeler"]))
                    var["acik_kopyalar"] = sorted(set(var["acik_kopyalar"]) | set(k["acik_kopyalar"]))
                    var["acik_erisim"] = var["acik_erisim"] or k["acik_erisim"]
                else:
                    adaylar[anahtar] = {**k, "anahtar": anahtar, "bulan": [f"{ad}:{dil}"], "ilgi": g}
            d["ilgili"] = ilgili
            denemeler.append(d)
    eksik_ozet = [a["doi"] for a in adaylar.values() if a["doi"] and not a["ozet"]]
    tamamlanan = 0
    if eksik_ozet and "openalex" in saglayicilar:
        try:
            ek = mp.openalex_doi(ist, eksik_ozet)
        except mp.Erisilemedi as e:
            ek = {}
            denemeler.append({"saglayici": "openalex", "dil": "doi", "sorgu": f"{len(eksik_ozet)} DOI özeti", "durum": "erisilemedi",
                              "sayi": 0, "ilgili": 0, "neden": e.neden})
        for a in adaylar.values():
            k = ek.get(a["doi"] or "")
            if k and not a["ozet"] and k["ozet"]:
                tamamlanan += 1
            if k:
                for alan in ("ozet", "dil", "yil", "dergi", "lisans"):
                    a[alan] = a[alan] or k[alan]
                a["ulkeler"] = sorted(set(a["ulkeler"]) | set(k["ulkeler"]))
                a["acik_kopyalar"] = sorted(set(a["acik_kopyalar"]) | set(k["acik_kopyalar"]))
                a["acik_erisim"] = a["acik_erisim"] or k["acik_erisim"]
    for a in adaylar.values():
        a["cozumler"] = cozum_cumleleri(a["ozet"], t)
        a["metin_kaynagi"] = "özet" if a["cozumler"] else None
    metin_say = acik_metinden(ist, adaylar.values(), t, en_cok=metin_ust) if metin_ust else {}
    for a in adaylar.values():
        a["puan"] = {"cozum_cumlesi": len(a["cozumler"]), "olculmus": sum(c["tur"] == "olculmus_etki" for c in a["cozumler"]),
                     "sorun_terimi": a["ilgi"]["sorun_terimi"], "acik_erisim": bool(a["acik_erisim"]),
                     "turkiye": "TR" in a["ulkeler"], "kaynak_sayisi": len(set(b.split(":")[0] for b in a["bulan"]))}
    sirali = sorted(adaylar.values(), key=lambda a: (-a["puan"]["olculmus"], -a["puan"]["cozum_cumlesi"],
                                                    -a["puan"]["sorun_terimi"], -a["puan"]["kaynak_sayisi"],
                                                    -(a["yil"] or 0), a["anahtar"]))
    editor = {ad: {dil: u.format(q=urllib.parse.quote(q)) for dil, q in qs} for ad, u in EDITOR_ARAMA.items()}
    return {"sorun": sorun, "konu": konu, "urun": urun, "il": il, "sorun_anahtari": s, "sorgular": qs,
            "denemeler": denemeler, "adaylar": sirali,
            "ozet": {"deneme": sum(d["durum"] != "atlandi" for d in denemeler), "atlandi": sum(d["durum"] == "atlandi" for d in denemeler),
                     "erisilemedi": sum(d["durum"] == "erisilemedi" for d in denemeler),
                     "ham_sonuc": sum(d["sayi"] for d in denemeler), "ilgili_yayin": len(sirali),
                     "cozum_cumlesi_olan": sum(1 for a in sirali if a["cozumler"]),
                     "olculmus_etki_olan": sum(1 for a in sirali if a["puan"]["olculmus"]),
                     "dil_basina": _say(sirali, "dil"), "acik_erisim": sum(1 for a in sirali if a["acik_erisim"]),
                     "turkiye_adresli": sum(1 for a in sirali if a["puan"]["turkiye"]),
                     "ozet_tamamlanan": tamamlanan, "ozetsiz": sum(1 for a in sirali if not a["ozet"]),
                     "acik_metin": metin_say},
            "editor_bakabilir": editor, "robots_reddi": mp.ROBOTS_RET,
            "uyari": "Aday çözümler yayın özetinden seçilmiş cümlelerdir; tam metin, deney koşulu ve Türkiye uygunluğu "
                     "denetlenmedi. Kanıtlanmış gerçek değildir; uygulama öncesi uzman ve saha doğrulaması gerekir.",
            "publish_enabled": False}


def _say(kayitlar, alan):
    out = {}
    for k in kayitlar:
        out[k.get(alan) or "bilinmiyor"] = out.get(k.get(alan) or "bilinmiyor", 0) + 1
    return dict(sorted(out.items(), key=lambda x: -x[1]))


def rapor(sonuc, en_cok=15):
    """Türkçe Markdown rapor: sorun → aday çözümler → erişim ve eksikler."""
    o = sonuc["ozet"]
    sat = [f"# Çözüm keşfi: {sonuc['sorun']}", "",
           f"Konu `{sonuc['konu']}` · ürün `{sonuc['urun'] or '—'}` · il {sonuc['il'] or '—'} · "
           f"{datetime.now(timezone.utc):%Y-%m-%d}", "",
           f"> {sonuc['uyari']}", "",
           "## Özet", "",
           f"- {o['deneme']} arama (kaynak × dil), {o['erisilemedi']} erişilemedi; {o['ham_sonuc']} ham sonuç",
           f"- {o['ilgili_yayin']} ilgili yayın; {o['cozum_cumlesi_olan']} yayında aday çözüm cümlesi, "
           f"{o['olculmus_etki_olan']} yayında ölçülmüş etki",
           "- Dil: " + ", ".join(f"{k} {v}" for k, v in o["dil_basina"].items()),
           f"- Açık erişim {o['acik_erisim']}; Türkiye adresli {o['turkiye_adresli']}", "",
           "## Dünyada denenmiş aday çözümler", ""]
    n = 0
    for a in sonuc["adaylar"]:
        if not a["cozumler"]:
            continue
        n += 1
        if n > en_cok:
            break
        ulke = ", ".join(a["ulkeler"]) or "ülke bilgisi yok"
        sat += [f"### {n}. {a['baslik']}", "",
                f"{a['yil'] or '—'} · {a['dergi'] or '—'} · dil {a['dil'] or '—'} · {ulke} · "
                f"{'açık erişim' if a['acik_erisim'] else 'açık erişim değil/bilinmiyor'} · bulan: {', '.join(a['bulan'])}",
                f"Kaynak: {a['url'] or a['anahtar']}" + (f" · cümleler: {a['metin_kaynagi']}" if a.get("metin_kaynagi") else ""), ""]
        for c in a["cozumler"]:
            etiket = {"olculmus_etki": "ölçülmüş etki", "oneri": "öneri", "nitel_etki": "nitel etki"}[c["tur"]]
            sat.append(f"- *({etiket}, özgün dil)* {c['cumle']}")
        sat.append("")
    if n == 0:
        sat += ["Aday çözüm cümlesi bulunamadı.", ""]
    diger = [a for a in sonuc["adaylar"] if not a["cozumler"]]
    if diger:
        sat += ["## Diğer ilgili yayınlar (özette çözüm cümlesi seçilemedi)", "",
                "Başlık konuyla ilgili; özet yok ya da sonuç cümlesi kalıba uymadı. Açık kopyadan okunabilir.", ""]
        for a in diger:
            kop = (a["acik_kopyalar"] or [a["url"] or a["anahtar"]])[0]
            durum_ = a.get("metin_durumu") or ("özet yok" if not a["ozet"] else "özette kalıba uyan cümle yok")
            sat.append(f"- {a['yil'] or '—'} · {', '.join(a['ulkeler']) or '—'} · {a['baslik']} — {durum_} · {kop}")
        sat.append("")
    sat += ["## Erişim kaydı", "", "| Kaynak | Dil | Durum | Sonuç | İlgili | Neden |", "|---|---|---|---|---|---|"]
    for d in sonuc["denemeler"]:
        sat.append(f"| {d['saglayici']} | {d['dil']} | {d['durum']} | {d['sayi']} | {d.get('ilgili', 0)} | {d['neden'] or ''} |")
    sat += ["", "## Otomatik erişilemeyen kaynaklar (editör tarayıcıyla bakabilir)", "",
            "Bu kaynaklar otomatik aramaya izin vermiyor (robots.txt kuralı ya da sunucunun bot doğrulaması); "
            "aşılmadı. Nedenler: " + "; ".join(f"{k}: {v}" for k, v in sonuc["robots_reddi"].items()) + ". "
            "Yayınlarının bir kısmı yukarıdaki "
            "dizinlerde (özellikle OpenAlex) zaten yer alır. Gerekirse editör aşağıdaki adreslerden bakabilir ve "
            "bulduğunu kaynağıyla `config/knowledge_entries.json` yolundan ekler.", ""]
    for ad, diller in sonuc["editor_bakabilir"].items():
        sat.append(f"- **{ad}**: " + " · ".join(f"[{d}]({u})" for d, u in diller.items()))
    sat += ["", "## Eksikler", "",
            "- Tam metin okunmadı; deney koşulu, örneklem ve istatistik denetlenmedi (açık erişimli olanlar "
            "science_fulltext ile incelenebilir).",
            "- Türkiye iklim, ölçek, fiyat ve mevzuat uygunluğu değerlendirilmedi.",
            "- Ülke bilgisi yalnız OpenAlex/DOAJ künyesinden; diğer kaynaklarda boş."]
    return "\n".join(sat) + "\n"


GENEL_EKSIK = ("uzman motor ya da veri yok",)  # arastirma_yurutucu.adim_eksikler: motoru olmayan konu


def gorev_sorunu(g):
    """Aranacak sorun metni: eksik genel bir cümleyse ("bu konu için uzman motor ya da veri yok") asıl konu metni,
    yoksa eksik metni. Genel cümleyle yapılan arama her görevde aynı ve anlamsız sonuç verir."""
    eksik = g.get("eksik") or ""
    return g["konu"] if any(x in eksik for x in GENEL_EKSIK) else eksik


def gorev_aramasi(g):
    """Çözüm üreticinin görevindeki özel arama metni; yoksa None."""
    from app.arastirma_kuyrugu import ARAMA_ONEKI
    k = g.get("onerilen_kaynaklar") or []
    k = json.loads(k) if isinstance(k, str) else k
    return next((x[len(ARAMA_ONEKI):] for x in k if isinstance(x, str) and x.startswith(ARAMA_ONEKI)), None)


def kuyruktan(db, sahip, en_cok, out, istemci=None, simdi=None, butce_sn=None, saat=time.monotonic, **kw):
    """Kuyruktan en çok `en_cok` görev alır, keşfeder, kaydeder ve durumunu ilerletir. `butce_sn` verilirse süre
    dolunca yeni görev alınmaz (alınmış görev yarıda kesilmez; sunucu döngüsü bütçesi). Bu çalıştırmadaki en uzun
    görev süresi kalan bütçeye sığmıyorsa da yeni görev alınmaz: bütçenin sonunda başlayan görev adımın zaman aşımını
    (cycle.sh `timeout`) geçip adımı öldürmesin, kirası açık kalmasın."""
    from app import arastirma_kuyrugu as aq
    t = terimler()
    sonuclar = []
    bas = onceki = saat()
    en_uzun = 0.0
    for _ in range(en_cok):
        if butce_sn is not None:
            simdi_sn = saat()
            if sonuclar:
                en_uzun = max(en_uzun, simdi_sn - onceki)
            onceki = simdi_sn
            if simdi_sn - bas >= butce_sn or simdi_sn - bas + en_uzun > butce_sn:
                break
        g = aq.al(db, sahip, simdi)
        if not g:
            break
        sonuc = kesfet(gorev_sorunu(g), g["konu"], g["urun"], istemci=istemci, t=t, il=g["kapsam"], arama=gorev_aramasi(g), **kw)
        kayit = aq.kesif_kaydet(db, g["gorev_id"], sahip, sonuc, simdi=simdi)
        d = Path(out) / g["gorev_id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "cozum-kesfi.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
        (d / "cozum-kesfi.md").write_text(rapor(sonuc), encoding="utf-8")
        sonuclar.append({"gorev_id": g["gorev_id"], **kayit, **{k: sonuc["ozet"][k] for k in
                                                                ("ilgili_yayin", "cozum_cumlesi_olan", "erisilemedi")}})
    return sonuclar


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--out", required=True)
    p.add_argument("--sorun")
    p.add_argument("--konu")
    p.add_argument("--urun")
    p.add_argument("--il")
    p.add_argument("--kuyruk", help="arastirma_kuyrugu SQLite: görevleri kuyruktan al")
    p.add_argument("--sahip", default="cozum-kesfi")
    p.add_argument("--en-cok", type=int, default=1)
    p.add_argument("--butce-sn", type=float, help="kuyruk kipinde süre bütçesi: dolunca yeni görev alınmaz")
    p.add_argument("--diller", help="virgülle (ör. en,es,pt)")
    p.add_argument("--saglayicilar", help="virgülle (ör. openalex,europepmc)")
    p.add_argument("-n", type=int, default=8, help="kaynak × dil başına en çok sonuç")
    p.add_argument("--metin-ust", type=int, default=10, help="açık erişimli HTML kopyası okunacak en çok aday")
    a = p.parse_args(argv)
    kw = {"diller": a.diller.split(",") if a.diller else None,
          "saglayicilar": a.saglayicilar.split(",") if a.saglayicilar else None, "n": a.n,
          "metin_ust": a.metin_ust}
    if a.kuyruk:
        print(json.dumps(kuyruktan(a.kuyruk, a.sahip, a.en_cok, a.out, butce_sn=a.butce_sn, **kw), ensure_ascii=False, indent=1))
        return 0
    if not (a.sorun and a.konu):
        p.error("--sorun ve --konu gerekli (ya da --kuyruk)")
    sonuc = kesfet(a.sorun, a.konu, a.urun, il=a.il, **kw)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cozum-kesfi.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "cozum-kesfi.md").write_text(rapor(sonuc), encoding="utf-8")
    print(json.dumps(sonuc["ozet"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
