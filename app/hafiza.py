"""Hafıza: bilgi hazinesindeki her kaydı serbest metinle çağırma (unutmayan sistem).

Vizyon (VISION_AND_TARGETS): "Her araştırma sonraki araştırmaları besler; sistem geçmiş çalışmalarını unutmamalıdır."
Hazine kayıt silmez (her değişiklik yeni sürüm). Bu modül, kayıtların en son sürümünü bellekte tam metin dizinine alır
ve her bilgiyi kaynağıyla birlikte, ilgiye göre sıralı döndürür; yeni üretim (yenilik takibi, taslaklar) önce hafızaya
bakar, sonra üstüne koyar.

- Dizin: Python'un SQLite FTS5'i (ek bağımlılık yok), BM25 sıralaması, aksan duyarsız (unicode61, remove_diacritics).
- Çok dilli: sorgu FAO AGROVOC sözlüğüyle (config/agrovoc_hafiza.json; 30 dil, 83 kavram) genişletilir; bir kavramın
  herhangi bir dildeki adı bütün dillerdeki adlarıyla aranır ("pamuk" → cotton, algodón, Baumwolle, coton, cotone ...).
  AGROVOC'ta olmayan sık terimler için küçük Türkçe ↔ İngilizce yedek sözlük kalır. Uzun terimler önekle aranır
  (Almanca/Flemenkçe bileşik kelimeler: "Baumwolle" → "Baumwollanbau").
- Geri çekilen kayıtlar varsayılan olarak çağrılmaz (silinmez; `geri_cekilenler=True` ile çağrılır).
- Salt okur: hazineye yazmaz. Yayın yoktur.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sqlite3
from typing import Any, Iterable

from app import knowledge

V2_KATMAN = "Ortak bilgi hazinesi"

# Türkçe ↔ İngilizce: tarım ve hayvancılıkta sık geçen ürün ve konular (sorgu genişletme; çeviri değil).
SOZLUK: dict[str, tuple[str, ...]] = {
    "pamuk": ("cotton",), "mısır": ("maize", "corn"), "buğday": ("wheat",), "arpa": ("barley",), "pirinç": ("rice",),
    "çeltik": ("rice", "paddy"), "soya": ("soy", "soybean"), "ayçiçeği": ("sunflower",), "yerfıstığı": ("peanut", "groundnut"),
    "narenciye": ("citrus",), "portakal": ("orange", "citrus"), "limon": ("lemon",), "mandalina": ("mandarin", "tangerine"),
    "domates": ("tomato",), "biber": ("pepper",), "karpuz": ("watermelon",), "patates": ("potato",), "soğan": ("onion",),
    "zeytin": ("olive",), "üzüm": ("grape", "vine"), "fındık": ("hazelnut",), "kayısı": ("apricot",), "çay": ("tea",),
    "nohut": ("chickpea",), "mercimek": ("lentil",), "fasulye": ("bean",), "şekerpancarı": ("sugar", "beet"),
    "süt": ("milk", "dairy"), "sığır": ("cattle", "cow", "beef"), "koyun": ("sheep", "ewe"), "keçi": ("goat",),
    "tavuk": ("poultry", "chicken", "broiler"), "yumurta": ("egg",), "arı": ("bee", "honey"), "bal": ("honey",),
    "balık": ("fish", "aquaculture"), "yem": ("feed", "fodder"), "rasyon": ("ration", "diet"), "mera": ("pasture", "grazing"),
    "sulama": ("irrigation",), "damla": ("drip",), "kuraklık": ("drought",), "tuzluluk": ("salinity",),
    "gübre": ("fertilizer", "fertiliser"), "toprak": ("soil",), "sera": ("greenhouse",), "hastalık": ("disease",),
    "zararlı": ("pest",), "verim": ("yield",), "maliyet": ("cost",), "fiyat": ("price",), "iklim": ("climate",),
    "don": ("frost",), "sıcaklık": ("heat", "temperature"), "tohum": ("seed",), "ıslah": ("breeding",),
    "makine": ("machinery",), "dron": ("drone",), "uydu": ("satellite", "remote", "sensing"), "sensör": ("sensor",),
    "yapay": ("artificial",), "zeka": ("intelligence",), "robot": ("robot", "robotic"), "biyolojik": ("biological",),
    "organik": ("organic",), "tüketim": ("consumption",), "ihracat": ("export",), "ithalat": ("import",),
}
_TERS: dict[str, tuple[str, ...]] = {}
for _tr, _enler in SOZLUK.items():
    for _en in _enler:
        _TERS[_en] = tuple(sorted(set(_TERS.get(_en, ())) | {_tr}))

AGROVOC_DOSYA = Path(__file__).resolve().parents[1] / "config" / "agrovoc_hafiza.json"
ONEK_UZUNLUK = 5  # bu uzunluk ve üstündeki terimler önekle aranır


def _sade(metin: str) -> str:
    return " ".join(k.lower() for k in _KELIME.findall(metin or ""))


def agrovoc_esleri(dosya: Path = AGROVOC_DOSYA) -> dict[str, tuple[str, ...]]:
    """Terim (herhangi bir dilde, küçük harf) → aynı kavramın bütün dillerdeki adları. Dosya yoksa boş."""
    try:
        veri = json.loads(Path(dosya).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    esler: dict[str, set[str]] = {}
    for kavram in (veri.get("concepts") or {}).values():
        adlar: set[str] = set()
        for dil in (kavram.get("labels") or {}).values():
            for ad in [dil.get("pref"), *(dil.get("alt") or [])]:
                if ad and _sade(ad):
                    adlar.add(_sade(ad))
        for ad in adlar:
            esler.setdefault(ad, set()).update(adlar)
    return {k: tuple(sorted(v)) for k, v in esler.items()}


_AGROVOC: dict[str, tuple[str, ...]] | None = None


def _agrovoc() -> dict[str, tuple[str, ...]]:
    global _AGROVOC
    if _AGROVOC is None:
        _AGROVOC = agrovoc_esleri()
    return _AGROVOC

_KELIME = re.compile(r"[^\W_]+")  # tüm alfabeler (Latin, Kiril, Arap, Çin, Hint ...)
METIN_SINIRI = 4000  # kayıt başına dizine giren karakter (künye ve özetler için yeterli)
OZET_SINIRI = 400    # çağrı sonucunda döndürülen kısa metin


def _metin(deger: Any) -> str:
    """Kayıt yükünü düz metne çevirir (yalnız metin ve sayı değerleri; anahtar adları değil)."""
    parcalar: list[str] = []

    def gez(v):
        if isinstance(v, dict):
            for x in v.values():
                gez(x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                gez(x)
        elif isinstance(v, (str, int, float)) and not isinstance(v, bool):
            parcalar.append(str(v))

    gez(deger)
    return " ".join(parcalar)[:METIN_SINIRI]


def _kisa(payload: dict) -> str:
    for alan in ("title", "name", "description", "finding", "problem", "text", "summary"):
        v = payload.get(alan)
        if isinstance(v, str) and v.strip():
            ek = payload.get("description") if alan == "name" else ""
            return (v.strip() + (f" — {ek.strip()}" if isinstance(ek, str) and ek.strip() else ""))[:OZET_SINIRI]
    return _metin(payload)[:OZET_SINIRI]


def sorgu_terimleri(sorgu: str) -> list[str]:
    """Sorguyu terimlere ayırır; AGROVOC (30 dil) ve yedek sözlükle genişletir. Çok kelimeli ad bir öbek olarak kalır."""
    kelimeler = [k.lower() for k in _KELIME.findall(sorgu or "")]
    terimler: list[str] = []

    def ekle(t):
        if t and t not in terimler:
            terimler.append(t)

    av = _agrovoc()
    # İki kelimelik AGROVOC adları (ör. "damla sulama", "drip irrigation") önce öbek olarak aranır
    for a, b in zip(kelimeler, kelimeler[1:]):
        for t in av.get(f"{a} {b}", ()):
            ekle(t)
    for k in kelimeler:
        if len(k) < 3 and not k.isdigit():
            continue
        ekle(k)
        for t in (*av.get(k, ()), *SOZLUK.get(k, ()), *_TERS.get(k, ())):
            ekle(t)
    return terimler


def _fts_ifadesi(terimler: list[str]) -> str:
    parcalar = []
    for t in terimler:
        t = t.replace('"', "")
        if " " in t:
            parcalar.append(f'"{t}"')
        elif len(t) >= ONEK_UZUNLUK and not t.isdigit():
            parcalar.append(f'"{t}"*')
        else:
            parcalar.append(f'"{t}"')
    return " OR ".join(parcalar)


class Hafiza:
    """Bellek içi tam metin dizini. Bir kez kurulur, çok kez çağrılır."""

    def __init__(self, kayitlar: Iterable[dict]):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE VIRTUAL TABLE dizin USING fts5(metin, tokenize='unicode61 remove_diacritics 2')")
        self.kayitlar: list[dict] = []
        for e in kayitlar:
            self.kayitlar.append(e)
            metin = f"{e['key']} {_metin(e.get('payload'))}"
            self.db.execute("INSERT INTO dizin(rowid, metin) VALUES (?, ?)", (len(self.kayitlar), metin))
        self.db.commit()

    @classmethod
    def ac(cls, hazine_db, geri_cekilenler: bool = False) -> "Hafiza":
        return cls(knowledge.latest(hazine_db, include_withdrawn=geri_cekilenler))

    def __len__(self) -> int:
        return len(self.kayitlar)

    def cagir(self, sorgu: str, turler: Iterable[str] | None = None, limit: int = 8,
              haric: Iterable[str] = ()) -> list[dict[str, Any]]:
        """Sorguyla en ilgili kayıtlar (kaynaklarıyla). Terim yoksa boş liste."""
        terimler = sorgu_terimleri(sorgu)
        if not terimler:
            return []
        ifade = _fts_ifadesi(terimler)
        turler = set(turler or ())
        haric = set(haric)
        out: list[dict[str, Any]] = []
        gorulen: set[str] = set()
        for rowid, skor in self.db.execute(
            "SELECT rowid, bm25(dizin) FROM dizin WHERE dizin MATCH ? ORDER BY bm25(dizin) LIMIT ?", (ifade, limit * 20)
        ):
            e = self.kayitlar[rowid - 1]
            if (turler and e["kind"] not in turler) or e["key"] in haric:
                continue
            ozet = _kisa(e.get("payload") or {})
            if ozet in gorulen:  # aynı içerikli kayıt (ör. iki kez yayımlanan ilan) bir kez döner
                continue
            gorulen.add(ozet)
            out.append({"tur": e["kind"], "tur_adi": knowledge.KIND_TR.get(e["kind"], e["kind"]), "anahtar": e["key"],
                        "ozet": ozet, "baslik": str((e.get("payload") or {}).get("title") or (e.get("payload") or {}).get("name") or ""), "yil": (e.get("payload") or {}).get("year"), "kaynaklar": list(e.get("sources") or [])[:3],
                        "kayit_tarihi": str(e.get("recorded") or ""), "skor": round(-float(skor), 3)})
            if len(out) >= limit:
                break
        return out

    def duzeltmeler(self, limit: int = 20) -> list[dict[str, Any]]:
        """Editör düzeltmeleri (sistemin öğrenmesi için): en yenisi önce."""
        d = [e for e in self.kayitlar if e["kind"] == "editor_correction"]
        d.sort(key=lambda e: str(e.get("recorded") or ""), reverse=True)
        return [{"anahtar": e["key"], "ozet": _kisa(e.get("payload") or {})} for e in d[:limit]]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Hafızadan bilgi çağır")
    ap.add_argument("sorgu")
    ap.add_argument("--knowledge", required=True)
    ap.add_argument("--tur", action="append", default=[])
    ap.add_argument("--limit", type=int, default=10)
    a = ap.parse_args(argv)
    h = Hafiza.ac(a.knowledge)
    print(json.dumps({"kayit_sayisi": len(h), "sonuclar": h.cagir(a.sorgu, a.tur or None, a.limit)},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
