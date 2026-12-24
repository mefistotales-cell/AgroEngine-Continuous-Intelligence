"""Öğrenme defteri: sistemin denediği her şeyin biriken hafızası. Yeni iş taramadan değil buradan başlar (yapay zekâsız, yayın yok).

Editör, 24 Aralık 2026: "Her işin başını hafızaya bağlayarak ve her denemenin sonucunu aynı hafızaya geri yazarak kazandırırsın … Yeni iş, birikmiş
hafızadan başlar … elle çalışmasın, otonom ve bitişik; hafıza sürekli tazelenmesin, birike birike gitsin."

  1 başlangıç : ilgili(metin, yer) → bu konuda daha önce ne denendi, ne çıktı; senaryo, hipotez ve deneme planı yazılmadan önce sorulur
  2 tek biçim : her kayıtta hipotez, koşul (ürün, hayvan, il, iklim, yıl), kaynak, sonuç ve sonucun nedeni vardır; tutmayan da yazılır
  3 bağ       : kayıt sorun, ürün, il, iklim, teknoloji, kaynak ve doğduğu önceki kayıtla bağlanır. "Kurak yılda buğdayda ne denedik" tek sorgudur
  4 karşıtlık : aynı bağları taşıyan tutan ve tutmayan sonuçlar yan yana verilir; yeni hipotez aradaki farktan kurulur
  5 birikim   : satır silinemez ve değiştirilemez (sqlite tetikleyicisi). Yeni sonuç eklenir, eskisine "sürüyor" ya da "geçersiz" işareti düşer
  6 sınav     : hafızasında karşılığı olan yeni işlerin kaçı ona dayandı, kaç iddia yeniden okunmadan hafızadan geldi (sinav)

Kayıt, sistemin kendi sınama sonucudur; yayın bulgusu değildir ve yazıya kaynak olmaz.

Defter hipotez motorlarına bağlı değildir (editör, 24 Aralık 2026: hipotez işleri kapandı, hafıza sürer): her döngüde araştırma havuzunun, varsayım
motorunun ve daha önce biten hipotezlerin sonuçlarıyla beslenir; araştırma konusu ve çözüm yazılmadan önce okunur.

Kullanım: python -m app.ogrenme_defteri "$STATE/hipotezler.sqlite3" "kurak yılda buğdayda ne denedik"
          python -m app.ogrenme_defteri "$STATE/hipotezler.sqlite3" --besle <çıktı> --hazine research.duckdb --varsayim varsayimlar.json
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import sqlite3

from app import hipotez_kesfi as hk, hipotez_motoru as hm, knowledge, saha_denemesi, varsayim
from app.cozum_kesfi import _kokler, _kucuk

V2_KATMAN = "Ortak bilgi hazinesi"
ILLER = Path(__file__).resolve().parents[1] / "config" / "il_merkezleri.json"
HAVUZ = "havuz:"  # araştırma havuzunun sonucu
HIPOTEZLER = ("hip-", "kayit:", "kesif:")
KENDI = ("hip-", "saha:", "kayit:", "varsayim:", "kesif:")  # sistemin kendi sonucunun kimliği
TUTTU, TUTMADI, KOSULLU, OLCULMEMIS, ZAYIF, OLCULDU = "tuttu", "tutmadı", "koşula bağlı", "ölçülmemiş; deneme gerekli", "kanıt yetersiz", "tarlada ölçüldü"
KAYIT_HUKMU = {hk.DOGRU: TUTTU, hk.DESTEK: ZAYIF, hk.CURUK: TUTMADI, hk.YETERSIZ: ZAYIF}
YENI_YAYIN_DESTEK = "yeni yayınlar destekliyor"  # hipotez_kesfi.yayinla_sina
VARSAYIM_HUKMU = {varsayim.DESTEK: TUTTU, varsayim.TERS: TUTMADI, varsayim.DESTEK_YOK: ZAYIF}
SURUYOR, GECERSIZ = "sürüyor", "geçersiz: yeni sonuç farklı"
EK = r"[ıiuü]|[ıiuü]n|n[ıiuü]n?|y[ıiuüae]|n?[dt][ae]n?|s[ıiuü]n?|l[ae]r\w*"  # kısa adın alabileceği ekler
CANLI, KAYNAK, ONCEKI = ("urun", "hayvan"), "kaynak", "onceki"  # ürün ya da hayvan bağı ötekilerden ağırdır
PUAN = {"urun": 3, "hayvan": 3, "il": 1, "iklim": 2, "sorun": 2, "teknoloji": 2, "gidis": 1, "is": 2, "kosul": 1}
EN_AZ_PUAN, TASIMA, EN_COK = 3, 4, 3  # aynı ürün ya da hayvan yeter; ürünü ayrı kayıtta en az iki ayrı türden bağ ortak olmalı


# --- 3 bağ ------------------------------------------------------------------------------------------------------------------------
@lru_cache(maxsize=1)
def sozluk() -> list[tuple[str, str, frozenset, list[re.Pattern]]]:
    """(tür, ad, kökler, kısa sözcük desenleri): kayıtları birbirine bağlayan adlar. Beş harften kısa sözcük kökle bulunmaz ("arpa", "arpada"
    başka kök verir); ekiyle birlikte aranır. Uzun adın üç harften kısa parçasına bakılmaz."""
    e = hm.evren()
    adlar = [(tur, ad) for tur in ("urun", "hayvan", "teknoloji", "iklim", "sorun") for ad, _ in e[tur]] + [("il", x["ad"]) for x in json.loads(ILLER.read_text(encoding="utf-8"))["iller"]]
    out = []
    for tur, ad in adlar:
        soz = re.findall(r"[^\W\d_]+", _kucuk(ad))
        k = frozenset(_kokler([w for w in soz if len(w) >= 5]))
        kisa = [w for w in soz if len(w) == 4 or len(w) < 4 and max(map(len, soz)) < 4]
        out.append((tur, ad, k, [re.compile(rf"(?<!\w){re.escape(w)}(?:{EK})?(?!\w)") for w in kisa]))
    return out


def baglar(metin: str) -> set[tuple[str, str]]:
    """Metnin bağlandığı adlar: ürün, hayvan, teknoloji, iklim olayı, sorun ve il."""
    kucuk = _kucuk(metin)
    kok = _kokler([kucuk])
    return {(tur, ad) for tur, ad, k, desen in sozluk() if k <= kok and all(x.search(kucuk) for x in desen)}


# --- 2 tek biçim ------------------------------------------------------------------------------------------------------------------
def _kayit(kimlik, tur, hukum, umut, hipotez, neden, kaynaklar, yer=None, dayanak=(), yillar=None, il=None, fikir="") -> dict:
    yer = yer or {}
    b = baglar(" ".join([hipotez, fikir, yer.get("alan", ""), yer.get("kosul", ""), il or ""])) | {(a, yer[a]) for a in ("gidis", "is", "kosul") if yer.get(a)}
    return {"kimlik": kimlik, "tur": tur, "hipotez": hipotez, "kosul": {**{t: sorted(ad for x, ad in b if x == t) for t in ("urun", "hayvan", "il", "iklim")}, "yillar": yillar, **yer},
            "kaynaklar": list(kaynaklar), "hukum": hukum, "neden": neden, "umut": bool(umut), "onceki_kayitlar": list(dayanak), "fikir": fikir, "bag": sorted(map(list, b))}


def yayin_hukmu(durum: str) -> str | None:
    """Hipotezin durumundan hüküm; bitmemiş ya da okunamamışsa None. İşlev içinde: hipotez motoru bu modülden önce yarım yüklenmiş olabilir."""
    return {hm.DESTEKLI: TUTTU, hm.CURUTULDU: TUTMADI, hm.KOSULLU: KOSULLU, hm.BOSLUK: OLCULMEMIS}.get(durum)


def hipotez_kaydi(k: str, h: dict, senaryolar: dict) -> dict | None:
    """Biten hipotezin kaydı; hüküm verilememişse None."""
    if not (hukum := yayin_hukmu(h["durum"])):
        return None
    ad = next((a.split(":", 1)[1] for a in h["dayanak"] if a.startswith(f"{hm.GELECEK}:")), None)
    s = senaryolar.get(ad) or {}
    zayif = [x for x in h["halkalar"] if x.get("sonuc") not in (hm.DESTEK, None)] or h["halkalar"]
    return _kayit(k, "yayın", hukum, h["durum"] == hm.DESTEKLI or h.get("deger"), h["hipotez"], "; ".join(f"{x['iddia']} ({x.get('sonuc') or 'okunmadı'})" for x in zayif),
                  dict.fromkeys(y["doi"] for x in h["halkalar"] for y in x.get("kanit") or []), {a: s[a] for a in ("gidis", "alan", "is", "kosul") if s.get(a)},
                  [a for a in h["dayanak"] if a.startswith(KENDI)], fikir=s.get("fikir") or h["uygulama"])


def bitenler(senaryolar: dict[str, dict], hipotezler: dict[str, dict], varsayimlar: list[dict] = (), saha: list[dict] = ()) -> list[dict]:
    """Sistemin bütün sınanmış sonuçları tek biçimde: yayınla sınanan hipotez, il kayıtlarıyla sınanan iddia, tarlada biten deneme."""
    out = [d for k, h in hipotezler.items() if (d := hipotez_kaydi(k, h, senaryolar))]
    for ad, s in senaryolar.items():
        x = s.get("kayit_sonuc")
        if x and x["durum"] in KAYIT_HUKMU:
            k, hukum = s["kayit"], KAYIT_HUKMU[x["durum"]]
            out.append(_kayit(f"kayit:{ad}", "kayıt", hukum, hukum == TUTTU, iddia_cumlesi(k), x["neden"] or "ilişki ayrı dönemde ve ikinci iklim kaynağında tekrarlandı", ["TÜİK il verimi", "il iklim kayıtları"],
                              {a: s[a] for a in ("gidis", "alan", "is", "kosul")}, yillar=x.get("yillar")))
    for v in varsayimlar:
        if v.get("durum") in VARSAYIM_HUKMU:
            hukum = VARSAYIM_HUKMU[v["durum"]]
            out.append(_kayit(f"varsayim:{varsayim.cumle(v)}", "kayıt", hukum, hukum == TUTTU, varsayim.cumle(v), v.get("neden_yok") or v.get("neden") or "", ["TÜİK il verimi", "il iklim kayıtları"]))
    for x in saha:
        out.append(_kayit(x["kimlik"], "saha", OLCULDU, True, x["metin"], "tarlada ölçüldü", ["saha denemesi"], dayanak=[x["hipotez"]] if x.get("hipotez") else []))
    return out


def kesif_kayitlari(hipotezler: list[dict]) -> list[dict]:
    """Yapay zekâsız hipotez keşfinin (app/hipotez_kesfi.py) biten sınamaları. Bekleyen, verisi olmayan ve yeni yayın bekleyen yazılmaz."""
    out = []
    for h in hipotezler:
        hukum, s = {**KAYIT_HUKMU, YENI_YAYIN_DESTEK: TUTTU}.get(h["durum"]), h.get("sonuc") or {}
        if hukum and h.get("sinama"):
            neden = s.get("neden") or "ilişki ayrı dönemde ve ikinci iklim kaynağında tekrarlandı"
            out.append(_kayit(f"kesif:{h['kimlik']}", "kayıt", hukum, hukum == TUTTU, h["hipotez"], neden, ["TÜİK il verimi", "il iklim kayıtları"],
                              dayanak=[f"kesif:{h['ata']}"] if h.get("ata") else [], yillar=s.get("yillar")))
        elif hukum:
            out.append(_kayit(f"kesif:{h['kimlik']}", "yayın", hukum, hukum == TUTTU, h["hipotez"], f"sonradan çıkan {s['yeni_yayin']} yayının {s['ayni_yon']} tanesi beklenen yönde", s["doi"]))
    return out


HAVUZ_HUKMU = {"tutarlı": TUTTU, "faydasız": TUTMADI, "koşula bağlı": KOSULLU}


def arastirma_kayitlari(sentezler: list[dict]) -> list[dict]:
    """Araştırma havuzunun sonuçları (app/arastirma_havuzu.py): konu, yayınların ortak hükmü ve nedeni."""
    out = []
    for e in sentezler:
        p = e["payload"]
        if hukum := HAVUZ_HUKMU.get((p.get("measures") or {}).get("karar")):
            neden = " ".join(str(p.get("result") or p.get("finding") or "").split())[:400]
            out.append(_kayit(f"{HAVUZ}{e['key']}", "yayın", hukum, hukum == TUTTU, str(p["title"]), neden, dict.fromkeys(s["doi"] for s in p.get("studies") or [] if s.get("doi"))))
    return out


def besle(yol, hazine_db, varsayim_yolu=None, out=None, gun: date | None = None) -> dict:
    """Döngünün hafıza adımı: biten bütün sonuçlar deftere girer. Yapay zekâ ve ağ yok; satır silinmez, değişmez."""
    _, ilk = biriktir(yol, {}, varsayim_yolu, gun)
    son = ekle(yol, arastirma_kayitlari(knowledge.latest(hazine_db, kinds=["synthesis"])), gun)
    kayitlar = oku(yol)
    r = {**son, "yeni": ilk["yeni"] + son["yeni"], "gecerli": len(kayitlar), "hukum": dict(Counter(d["hukum"] for d in kayitlar)), "son": [cumle(d)[:300] for d in kayitlar[:5]], "publish_enabled": False}
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "ogrenme-defteri.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


def hatirla(metin: str, kayitlar: list[dict], n: int = EN_COK) -> list[str]:
    """Yeni işin yazarına giden hafıza: bu konuda ne sınandı, ne çıktı, neden. Ortak ürün ya da hayvan adı yoksa ("damla sulama neden tıkanıyor",
    "süt sıcakta neden düşüyor") konunun sözcüklerine bakılır: kayıt adının seyrek geçen en az iki sözcüğü metinde de olmalı."""
    aday = eski_duzen(kayitlar)
    return [cumle(d)[:500] for d in ilgili(metin, aday, n=n) or _sozle(metin, aday, n)]


def _sozle(metin: str, kayitlar: list[dict], n: int) -> list[dict]:
    kokler = [(d, _kokler(re.findall(r"[^\W\d_]{4,}", _kucuk(d["hipotez"])))) for d in kayitlar if d["hukum"] != ZAYIF]
    sik = Counter(k for _, ks in kokler for k in ks)
    canli = {b for b in baglar(metin) if b[0] in CANLI}
    aranan = {k for k in _kokler(re.findall(r"[^\W\d_]{4,}", _kucuk(metin))) if sik[k] <= max(3, len(kokler) // 10)}
    puanli = [(-len(ks & aranan), i, d) for i, (d, ks) in enumerate(kokler)
              if len(ks & aranan) >= 2 and not (canli and any(b[0] in CANLI and tuple(b) not in canli for b in d["bag"]))]
    return [d for *_, d in sorted(puanli, key=lambda x: x[:2])[:n]]


def eski_duzen(kayitlar: list[dict]) -> list[dict]:
    """Hipotez kayıtları defterde durur ama araştırma ve çözüm yazılarına taşınmaz (editör kararı, 24 Aralık 2026)."""
    return [d for d in kayitlar if not d["kimlik"].startswith(HIPOTEZLER)]


def ekle(yol, kayitlar: list[dict], gun: date | None = None) -> dict:
    """Başka bir motorun biten sonuçlarını deftere ekler; dönüş: {"satir", "bag", "gecersiz", "yeni"}."""
    d = Defter(yol)
    try:
        yeni = d.ekle(kayitlar, gun or date.today())
        return {**d.sayi(), "yeni": yeni}
    finally:
        d.kapat()


def iddia_cumlesi(k: dict) -> str:
    return f"{k['urun']}: {hk.donem(k['kayma'], k['aylar'])} {k['olcu']} artınca verim {hk.YON_ADI[k['yon']]}"


def cumle(d: dict) -> str:
    """Kaydın yapay zekâya ve editöre görünen hâli."""
    nasil = {"yayın": "Yayınlarla sınandı", "kayıt": "İl kayıtlarıyla sınandı", "saha": "Tarlada denendi"}[d["tur"]]
    return f"{d['hipotez'].rstrip('.')}. {nasil}, sonuç: {d['hukum']}. Neden: {d['neden']}" + (f" (önceki sonuç: {', '.join(d['eski'])})" if d.get("eski") else "")


# --- 5 birikim --------------------------------------------------------------------------------------------------------------------
class Defter:
    """Yalnız eklenir; satırın değiştirilmesini ve silinmesini veritabanı reddeder."""

    def __init__(self, yol):
        Path(yol).parent.mkdir(parents=True, exist_ok=True)
        self.c = sqlite3.connect(yol, timeout=60)
        with self.c:
            self.c.execute("CREATE TABLE IF NOT EXISTS defter (sira INTEGER PRIMARY KEY AUTOINCREMENT, kimlik TEXT, gun TEXT, hukum TEXT, ozet TEXT UNIQUE, veri TEXT)")
            self.c.execute("CREATE TABLE IF NOT EXISTS defter_bag (sira INTEGER, tur TEXT, ad TEXT, PRIMARY KEY (tur, ad, sira))")
            self.c.execute("CREATE TABLE IF NOT EXISTS defter_isaret (eski INTEGER, yeni INTEGER, gun TEXT, durum TEXT, PRIMARY KEY (eski, yeni))")
            for t in ("defter", "defter_bag", "defter_isaret"):
                for is_ in ("UPDATE", "DELETE"):
                    self.c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{is_.lower()} BEFORE {is_} ON {t} BEGIN SELECT RAISE(ABORT, 'öğrenme defteri yalnız eklenir'); END")

    def ekle(self, kayitlar: list[dict], gun: date) -> int:
        """Son sonucuyla aynı olan yeniden yazılmaz; değişen sonuç yeni satırdır ve önceki satıra işaret düşer."""
        n, son = 0, {k: (s, h, o) for k, s, h, o in self.c.execute("SELECT kimlik, sira, hukum, ozet FROM defter ORDER BY sira")}
        with self.c:
            for d in kayitlar:
                eski = son.get(d["kimlik"])
                imza = hashlib.sha256(json.dumps([d["kimlik"], d["hukum"], d["neden"], sorted(d["kaynaklar"])], ensure_ascii=False).encode()).hexdigest()[:16]
                if eski and eski[2].split("-")[0] == imza:
                    continue
                ozet = f"{imza}-{eski[0] if eski else 0}"  # sonuç A, B, sonra yine A olursa üçü de kalır
                sira = self.c.execute("INSERT INTO defter (kimlik, gun, hukum, ozet, veri) VALUES (?, ?, ?, ?, ?)", (d["kimlik"], gun.isoformat(), d["hukum"], ozet, json.dumps(d, ensure_ascii=False))).lastrowid
                bag = {tuple(b) for b in d["bag"]} | {(KAYNAK, k) for k in d["kaynaklar"]} | {(ONCEKI, k) for k in d["onceki_kayitlar"]}
                self.c.executemany("INSERT INTO defter_bag VALUES (?, ?, ?)", [(sira, *b) for b in sorted(bag)])
                if eski:
                    self.c.execute("INSERT INTO defter_isaret VALUES (?, ?, ?, ?)", (eski[0], sira, gun.isoformat(), SURUYOR if eski[1] == d["hukum"] else GECERSIZ))
                son[d["kimlik"]], n = (sira, d["hukum"], ozet), n + 1
        return n

    def oku(self) -> list[dict]:
        """Her işin geçerli (son) sonucu, en yenisi önce; geçersiz kalan önceki hükümler `eski` listesindedir."""
        son: dict[str, dict] = {}
        for sira, kimlik, gun, veri in self.c.execute("SELECT sira, kimlik, gun, veri FROM defter ORDER BY sira"):
            once, d = son.pop(kimlik, None), json.loads(veri) | {"sira": sira, "gun": gun}
            d["eski"] = [*(once["eski"] if once else []), *([once["hukum"]] if once and once["hukum"] != d["hukum"] else [])]
            son[kimlik] = d
        return list(son.values())[::-1]

    def sayi(self) -> dict:
        say = lambda t: self.c.execute(f"SELECT count(*) FROM {t}").fetchone()[0]
        return {"satir": say("defter"), "bag": say("defter_bag"), "gecersiz": self.c.execute("SELECT count(*) FROM defter_isaret WHERE durum = ?", (GECERSIZ,)).fetchone()[0]}

    def kapat(self) -> None:
        self.c.close()


def biriktir(yol, senaryolar: dict[str, dict], varsayim_yolu=None, gun: date | None = None) -> tuple[list[dict], dict]:
    """Biten her sonucu deftere ekler ve defteri döndürür: (geçerli kayıtlar, {"satir", "bag", "gecersiz", "yeni"}). Her motorun ilk işidir."""
    p = Path(varsayim_yolu) if varsayim_yolu else None
    varsayimlar = json.loads(p.read_text(encoding="utf-8")).get("varsayimlar", []) if p and p.exists() else []
    d = Defter(yol)
    try:
        yeni = d.ekle(bitenler(senaryolar, hm.oku(yol) if _hipotez_var(d.c) else {}, varsayimlar, saha_denemesi.sonuclar()), gun or date.today())
        return d.oku(), {**d.sayi(), "yeni": yeni}
    finally:
        d.kapat()


def _hipotez_var(c) -> bool:
    return bool(c.execute("SELECT 1 FROM sqlite_master WHERE name = 'hipotez'").fetchone())


def oku(yol) -> list[dict]:
    """Defter, yalnız okunarak; yoksa boş."""
    if not yol or not Path(yol).exists():
        return []
    d = Defter(yol)
    try:
        return d.oku()
    finally:
        d.kapat()


def yakinlik(a: set[tuple[str, str]], b: set[tuple[str, str]]) -> int:
    """İki işin yakınlığı; ilgisizse 0. Her bağ türü bir kez sayılır: "kurak" sözcüğünün iki adı birden tutması iki ayrı bağ değildir.
    Bitki sonucu hayvana, hayvan sonucu bitkiye taşınmaz."""
    turler = {t for t, _ in a & b}
    puan = sum(PUAN[t] for t in turler)
    if turler & set(CANLI):
        return puan
    x, y = ({t for t, _ in k} & set(CANLI) for k in (a, b))
    return puan if puan >= TASIMA and not (x and y and not x & y) else 0


# --- 1 başlangıç ------------------------------------------------------------------------------------------------------------------
def ilgili(metin: str, kayitlar: list[dict], yer: dict | None = None, n: int = EN_COK, zayif: bool = False) -> list[dict]:
    """Yeni işle aynı bağları taşıyan sonuçlar, en yakını önce. "Kanıt yetersiz" bir ders değildir; yalnız sorulunca (zayif) gelir. Ürünü ayrı olan kayıt, iki ayrı türden bağı ortaksa yine gelir (yakinlik): ders taşınabilir."""
    b = baglar(metin) | {(a, yer[a]) for a in ("gidis", "is", "kosul") if yer and yer.get(a)}
    puanli = []
    for i, d in enumerate(kayitlar):
        if d["hukum"] == ZAYIF and not zayif:
            continue
        puan = yakinlik(b, {tuple(x) for x in d["bag"]})
        if puan >= EN_AZ_PUAN:
            puanli.append((-puan, d["tur"] != "saha", d["hukum"] == ZAYIF, i, d))
    return [x[-1] for x in sorted(puanli, key=lambda x: x[:4])[:n]]


# --- 4 karşıtlık ------------------------------------------------------------------------------------------------------------------
def karsitlar(kayitlar: list[dict], n: int = 3) -> list[tuple[dict, dict, list[str]]]:
    """(tutan, tutmayan ya da ölçülmemiş, ortak bağlar): aynı yerde ayrı sonuç veren çiftler. Aradaki fark yeni hipotezin yeridir."""
    tutan = [d for d in kayitlar if d["hukum"] in (TUTTU, OLCULDU)]
    oteki = [d for d in kayitlar if d["hukum"] in (TUTMADI, KOSULLU, OLCULMEMIS)]
    out = []
    for a in tutan:
        ab = {tuple(x) for x in a["bag"]}
        for b in oteki:
            bb = {tuple(x) for x in b["bag"]}
            ortak, puan = ab & bb, yakinlik(ab, bb)
            if puan >= TASIMA:  # yalnız ürünün aynı olması karşıtlık kurmaya yetmez
                out.append((-puan, b["hukum"] != TUTMADI, a["kimlik"], b["kimlik"], a, b, sorted(ad for _, ad in ortak)))
    secilen, gorulen = [], set()
    for *_, a, b, ortak in sorted(out, key=lambda x: x[:4]):
        if not {a["kimlik"], b["kimlik"]} & gorulen:
            gorulen |= {a["kimlik"], b["kimlik"]}
            secilen.append((a, b, ortak))
        if len(secilen) == n:
            break
    return secilen


def umut_veren(kayitlar: list[dict]) -> set[tuple[str, str]]:
    """Tutan ya da denemeye değer çıkan sonuçların (gidiş, alan) ve (alan, iş) çiftleri: sonraki senaryolar bunların komşusuna iner."""
    return {c for d in kayitlar if d["umut"] and d["kosul"].get("alan") for c in ((d["kosul"]["gidis"], d["kosul"]["alan"]), (d["kosul"]["alan"], d["kosul"]["is"]))}


# --- 6 sınav ----------------------------------------------------------------------------------------------------------------------
def sinav(hipotezler: dict[str, dict], kayitlar: list[dict]) -> dict:
    """Motor hafızayı kullanıyor mu? Defterde daha önce ilgili sonucu olan hipotezlerin kaçı ona dayandı; kaç halka yeniden okunmadan hafızadan geldi.
    Yalnız kurulduğu gün defterde bulunan kayıt sayılır: sonradan gelen sonuca bakmamış olmak kusur değildir."""
    var = kullanan = 0
    for k, h in hipotezler.items():
        once = [d for d in kayitlar if d["kimlik"] != k and d["gun"] < h["kuruldu"]]
        if once and ilgili(h["hipotez"], once, n=1):
            var += 1
            kullanan += any(a.startswith(KENDI) for a in h["dayanak"])
    halka = [x for h in hipotezler.values() for x in h["halkalar"] if x.get("sonuc")]
    return {"hafizasi_olan_is": var, "hafizayi_kullanan": kullanan, "sinanan_iddia": len(halka), "hafizadan_gelen_iddia": sum(bool(x.get("hafizadan")) for x in halka)}


def main(argv=None):
    a = argparse.ArgumentParser(description="Öğrenme defterine sor: bu konuda ne denedik, ne çıktı?")
    a.add_argument("defter")
    a.add_argument("soru", nargs="*")
    a.add_argument("--en-cok", type=int, default=20)
    a.add_argument("--besle", metavar="ÇIKTI", help="biten sonuçları deftere ekle, raporu bu klasöre yaz")
    a.add_argument("--hazine")
    a.add_argument("--varsayim")
    p, a = a, a.parse_args(argv)
    if a.besle:
        if not a.hazine:
            p.error("--besle için --hazine gerekir")
        print(json.dumps(besle(a.defter, a.hazine, a.varsayim, a.besle), ensure_ascii=False))
        return
    if not a.soru:
        p.error("soru ya da --besle gerekir")
    kayitlar = oku(a.defter)
    soru = " ".join(a.soru)
    canli = {b for b in baglar(soru) if b[0] in CANLI}  # ürün ya da hayvan sorulduysa yalnız onun kayıtları
    bulunan = ilgili(soru, [d for d in kayitlar if not canli or canli & {tuple(b) for b in d["bag"]}], n=a.en_cok, zayif=True)
    print(f"{len(kayitlar)} kayıttan {len(bulunan)} ilgili sonuç: {dict(Counter(d['hukum'] for d in bulunan))}")
    for d in bulunan:
        print(f"- [{d['gun']}] {cumle(d)}")


if __name__ == "__main__":
    main()
