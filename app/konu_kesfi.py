"""Konu keşfi: hafızadaki yayınlardan, 12 araştırma alanında kaynaklı ve tekrarsız araştırma konusu çıkarır.

Editör isteği (23 Aralık 2026): 1.000 araştırma konusu ve 300 hipotez. Yazı üretmez; araştırma kapasitesini büyütür.

Konu = ürün ya da hayvan × etken × sonuç (config/kesif_alanlari.json). Yapay zekâsızdır: aynı hafızayla aynı sonuç çıkar.
  kaynak : ürün yayının başlığında, etken ile sonuç aynı başlıkta ya da aynı cümlede geçmelidir. Kaynağı olmayan konu açılmaz.
  tekrar : aynı kimlik, çok benzer soru ve aynı kanıta dayanan konu ikinci kez açılmaz; hafızadaki sorular da sayılır.
  boşluk : yayın sayısı, Türkiye ölçümü, son yayın yılı ve sonuçların yönünden hesaplanır.
Yön, cümledeki artma ve azalma sözcüklerinden okunur; kanıt hükmü değildir, araştırılacak çelişkiyi işaret eder.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re

from app import knowledge

KOK = Path(__file__).resolve().parents[1]
AYAR = KOK / "config" / "kesif_alanlari.json"
EN_COK_CIFT = 2          # aynı ürün × etken için en çok konu
NESNE_PAYI, ETKEN_PAYI = 0.12, 0.15  # bir alanda tek ürünün ve tek etkenin en büyük payı
BENZER, KANIT_BENZER = 0.8, 0.8
ESKI_YIL = 8
YAKIN = 40               # yön sözcüğü ile sonuç arasındaki en çok harf
ARTI = r"increas\w*|improv\w*|enhanc\w*|higher|greater|rais\w+|rose|promot\w*|boost\w*|highest|gains?"
EKSI = r"decreas\w*|reduc\w*|lower\w*|declin\w*|less|fewer|loss(?:es)?|suppress\w*|diminish\w*|lowest|drop\w*|impair\w*|inhibit\w*"
# "Kuraklık altında verim arttı" cümlesinde artışı yapan kuraklık değildir; böyle cümlenin yönü okunmaz.
ORTAM = re.compile(r"\b(?:under|during|against|despite|tolerance to|resistance to|alleviat\w*|mitigat\w*|combined with|with|and)(?: \w+){0,2} $")
YON = re.compile(rf"\b(?:(?P<arti>{ARTI})|(?P<eksi>{EKSI}))\b")
ETKISIZ = re.compile(r"\b(?:no|not|non)[- ](?:a )?(?:significant\w*|differ\w*|affect\w*|effect)|did not (?:affect|differ|change|influence)|unaffected")
ATLA = re.compile(r"\b(?:correction|corrigendum|erratum|retract(?:ed|ion)|protocol for|editorial)\b")


def ayar(yol=AYAR) -> dict:
    return json.loads(Path(yol).read_text(encoding="utf-8"))


def _dizi(v) -> list:
    return v if isinstance(v, list) else [v] if v else []


def yayinlar(kayitlar) -> dict[str, dict]:
    """DOI başına tek yayın: başlık, özgün cümleler, yıl, Türkiye ölçümü. Geri çekilen ve düzeltme notu olan alınmaz."""
    out = {}
    for p in kayitlar:
        doi, baslik = str(p.get("doi") or "").lower().strip(), str(p.get("title") or "")
        if not doi or not baslik or ATLA.search(baslik.lower()) or p.get("geri_cekildi") or (p.get("fulltext") or {}).get("retracted"):
            continue
        y = out.setdefault(doi, {"baslik": baslik, "cumle": [baslik.lower()], "yil": None, "tr": False})
        for c in [p.get("finding"), *_dizi(p.get("sentences"))]:
            if isinstance(c, str) and c.lower() not in y["cumle"]:
                y["cumle"].append(c.lower())
        yil = str(p.get("year") or "")[:4]
        y["yil"] = max(y["yil"] or 0, int(yil)) if yil.isdigit() else y["yil"]
        y["tr"] = y["tr"] or "türkiye" in str(p.get("location") or "").lower() or bool(re.search(r"\bt[uü]rk(?:ey|iye|ish)", baslik.lower()))
    return out


def yayin_oku(hazine_db) -> dict[str, dict]:
    return yayinlar(r["payload"] for r in knowledge.latest(hazine_db) if r["kind"] == "research")


def yon(cumle: str, desen) -> int | None:
    """Sonuç sözcüğüne en yakın artma/azalma sözcüğü: +1, -1; açıkça etkisizse 0. İki yön birbirine yakınsa okunmaz (None)."""
    if ETKISIZ.search(cumle):
        return 0
    uzak = {1: [], -1: []}
    for s in desen.finditer(cumle):
        for y in YON.finditer(cumle):
            uzak[1 if y["arti"] else -1].append(max(y.start() - s.end(), s.start() - y.end()))
    ar, ek = min(uzak[1], default=999), min(uzak[-1], default=999)
    if min(ar, ek) > YAKIN or abs(ar - ek) < YAKIN / 2:
        return None
    return 1 if ar < ek else -1


def kokler(metin: str) -> frozenset:
    """Benzerlik için sözcüklerin ilk 5 harfi; üç harfli ürün adları (nar, muz) da sayılır, soru sözcükleri sayılmaz."""
    bos = {"nasıl", "etkil", "neden", "hangi", "ile", "için", "ne", "kadar", "mı", "mi", "ve", "bir", "olur", "daha"}
    return frozenset(k for w in re.findall(r"[^\W\d_]{3,}", metin.replace("İ", "i").replace("I", "ı").lower()) if (k := w[:5]) not in bos)


def _oran(a, b) -> float:
    return len(a & b) / len(a | b) if a or b else 0.0


def soru(etken: str, nesne: list, sonuc: str) -> str:
    return f"{'İ' + etken[1:] if etken[0] == 'i' else etken[0].upper() + etken[1:]} {nesne[0]} {sonuc} nasıl etkiler?"


def kimlik(nesne: str, etken: str, sonuc: str) -> str:
    return "konu-" + hashlib.sha256("|".join([nesne, etken, sonuc]).encode()).hexdigest()[:12]


def bosluk(kaynak: list[dict], bugun_yil: int) -> tuple[str, list[str]]:
    """Araştırma boşluğu kaynaklardan hesaplanır; dönüş: (cümle, etiketler)."""
    e, c = [], []
    yonler = Counter(k["yon"] for k in kaynak if k["yon"] is not None)
    if yonler[1] and yonler[-1]:
        e.append("celiski")
        c.append(f"sonuçlar aynı yönde değil ({yonler[1]} artış, {yonler[-1]} azalış)")
    if not any(k["tr"] for k in kaynak):
        e.append("turkiye_yok")
        c.append("hafızada Türkiye'de yapılmış ölçüm yok")
    if len(kaynak) == 1:
        e.append("tek_yayin")
        c.append("tek yayına dayanıyor, bağımsız tekrar görülmedi")
    son = max((k["yil"] or 0 for k in kaynak), default=0)
    if son and bugun_yil - son >= ESKI_YIL:
        e.append("eski")
        c.append(f"son yayın {son} yılından")
    if not e:
        e.append("kosul")
        c.append("birden çok yayın aynı yönü gösteriyor; hangi koşulda değiştiği bilinmiyor")
    return "; ".join(c), e


def veri_gereksinimi(nesne: str, etken: str, sonuc: str, alan: str, ilde_var: set) -> dict:
    """Konuyu sınamak için gereken veri ve elde olup olmadığı."""
    if alan == "iklim" and sonuc == "verimi" and nesne in ilde_var:
        return {"durum": "elde var", "tanim": "TÜİK il verimi ile il düzeyinde aylık yağış ve sıcaklık kayıtları (2004 sonrası)"}
    olcum = {"ekonomi": "Aynı bölgede iki grup çiftliğin gelir, gider ve üretim kaydı", "uzaktan": "Görüntü ya da sensör kaydıyla aynı gün alınmış yer ölçümü",
             "hayvan": "Benzer iki hayvan grubunda aynı dönem ölçümü"}.get(alan, "Tekrarlı parsellerde, uygulama yapılan ve yapılmayan bölümün ölçümü")
    return {"durum": "yeni ölçüm gerekli" , "tanim": f"{olcum}; etken: {etken}, ölçülecek: {sonuc}"}


def adaylar(yay: dict, a: dict, bugun_yil: int, ilde_var: set = frozenset()) -> list[dict]:
    """Kaynağı olan bütün ürün × etken × sonuç üçlüleri."""
    birim = [(d, i, c) for d in sorted(yay) for i, c in enumerate(yay[d]["cumle"])]
    bellek = {}

    def yer(desen):
        if desen not in bellek:
            r = re.compile(desen)
            bellek[desen] = {(d, i): [m.span() for m in r.finditer(c)] for d, i, c in birim if r.search(c)}
        return bellek[desen]

    nesneler = {k: {d for d, i in yer(v[2]) if i == 0} for k, v in a["nesneler"].items()}
    out = []
    for al in a["alanlar"]:
        for etken, ed in al["etkenler"]:
            ey = yer(ed)
            for sonuc, sd in al["sonuclar"]:
                sy, sr, bag = yer(sd), re.compile(sd), defaultdict(list)
                for k in ey.keys() & sy.keys():
                    # Aynı sözcük hem etken hem sonuç sayılmaz ("kuraklık" → "kuraklığa dayanım").
                    ciftler = [(e, s) for e in ey[k] for s in sy[k] if e[1] <= s[0] or s[1] <= e[0]]
                    if ciftler:
                        bag[k[0]].append((k[1], *min(ciftler, key=lambda x: (abs(x[0][0] - x[1][0]), x))))
                for n in al["nesneler"]:
                    dl = sorted(set(bag) & nesneler[n])
                    if not dl:
                        continue
                    kaynak, kanit = [], set()
                    for d in dl:
                        y = yay[d]
                        yl = [v for i, e, _ in sorted(bag[d]) if not ORTAM.search(y["cumle"][i][:e[0]]) and (v := yon(y["cumle"][i], sr)) is not None]
                        i0 = sorted(bag[d])[-1][0]
                        kaynak.append({"doi": d, "baslik": y["baslik"], "yil": y["yil"], "tr": y["tr"], "yon": yl[-1] if yl else None, "cumle": y["cumle"][i0][:400]})
                        kanit |= {(d, i, e[0], s[0]) for i, e, s in bag[d]}
                    ac, et = bosluk(kaynak, bugun_yil)
                    veri = veri_gereksinimi(n, etken, sonuc, al["id"], ilde_var)
                    puan = (2 * math.log1p(len(kaynak)) + 1.5 * ("celiski" in et) + 1.0 * any(k["tr"] for k in kaynak) + 1.0 * (veri["durum"] == "elde var")
                            + 0.5 * (max((k["yil"] or 0) for k in kaynak) >= bugun_yil - 3))
                    out.append({"kimlik": kimlik(n, etken, sonuc), "alan": al["id"], "nesne": n, "etken": etken, "sonuc": sonuc, "soru": soru(etken, a["nesneler"][n], sonuc),
                                "ayirt": f"{a['nesneler'][n][1]} {etken} {sonuc}", "kaynaklar": kaynak, "bosluk": ac, "bosluk_turu": et, "veri": veri,
                                "puan": round(puan, 3), "_kanit": kanit})
    return out


def sec(aday: list[dict], a: dict, bilinen=(), mevcut=()) -> tuple[list[dict], dict]:
    """Alan hedeflerine göre seçim. bilinen: hafızadaki soruların metni; mevcut: daha önce açılmış konular (kanıtlarıyla), hedefe
    ve tekrar denetimine sayılır. Dönüş: (yeni konular, sayaç)."""
    hafiza = [k for m in bilinen if len(k := kokler(m)) >= 3]
    ters = defaultdict(set)
    for i, k in enumerate(hafiza):
        for w in k:
            ters[w].add(i)
    sayac, secilen, gorulen, kok_ters, kanit_ters = Counter(), [], set(), defaultdict(set), defaultdict(set)
    secilen_kok, secilen_kanit, elenen = [], [], set()

    def tekrar(t):
        if (t["nesne"], t["etken"], t["sonuc"]) in gorulen:
            return "ayni_kimlik"
        k = kokler(t["ayirt"])
        for i in Counter(i for w in k for i in ters.get(w, ())):
            if _oran(k, hafiza[i]) >= BENZER:
                return "hafizada_var"
        for i in {i for w in k for i in kok_ters.get(w, ())}:
            if _oran(k, secilen_kok[i]) >= BENZER:
                return "benzer_soru"
        for i in {i for x in t["_kanit"] for i in kanit_ters.get(x, ())}:
            if _oran(t["_kanit"], secilen_kanit[i]) >= KANIT_BENZER:
                return "ayni_kanit"
        return None

    def isle(t):
        j = len(secilen_kok)
        gorulen.add((t["nesne"], t["etken"], t["sonuc"]))
        secilen_kok.append(kokler(t["ayirt"]))
        secilen_kanit.append(t.get("_kanit") or set())
        for w in secilen_kok[j]:
            kok_ters[w].add(j)
        for x in secilen_kanit[j]:
            kanit_ters[x].add(j)

    for t in mevcut:
        isle(t)
    acik = {t["kimlik"] for t in mevcut}
    for al in a["alanlar"]:
        liste = sorted((t for t in aday if t["alan"] == al["id"] and t["kimlik"] not in acik), key=lambda t: (-t["puan"], t["kimlik"]))
        hedef, alinan = al["hedef"], [t for t in mevcut if t["alan"] == al["id"]]
        for kat in (1, 2, 4):  # paylar hedef dolmadıkça gevşer; tekrar denetimi hiç gevşemez
            cift, nes, etk = Counter((t["nesne"], t["etken"]) for t in alinan), Counter(t["nesne"] for t in alinan), Counter(t["etken"] for t in alinan)
            for t in liste:
                if len(alinan) >= hedef:
                    break
                if t["kimlik"] in elenen or t in alinan:
                    continue
                if cift[t["nesne"], t["etken"]] >= EN_COK_CIFT * kat or nes[t["nesne"]] >= max(3, NESNE_PAYI * hedef) * kat or etk[t["etken"]] >= max(3, ETKEN_PAYI * hedef) * kat:
                    continue
                if neden := tekrar(t):
                    sayac[neden] += 1
                    elenen.add(t["kimlik"])
                    continue
                isle(t)
                alinan.append(t)
                cift[t["nesne"], t["etken"]] += 1
                nes[t["nesne"]] += 1
                etk[t["etken"]] += 1
        secilen += [t for t in alinan if t["kimlik"] not in acik]
        sayac[f"alan:{al['id']}"] = len(alinan)
    return [{k: v for k, v in t.items() if k != "_kanit"} for t in secilen], dict(sayac)
