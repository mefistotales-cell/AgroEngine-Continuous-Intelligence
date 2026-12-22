"""Alan sınıflama: sisteme giren her bilgi hangi alana ait? Envanter ve talep masası aynı sınıfı kullanır.

Editör yönü (22 Aralık 2026): "Her giren bilgi envantere girecek ve sınıflanacak"; alanlar tarım, hayvancılık, bunların teknolojisi,
ekipmanı, AR-GE'si, finansmanı ve iklimin ikisine etkisi. Tanım: config/alanlar.json. Ağ ve yapay zekâ yok; aynı metin aynı sınıfa düşer.
Hiçbir alana düşmeyen kayıt gizlenmez, "sınıflanmadı" olarak sayılır.
"""
from __future__ import annotations

from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata

V2_KATMAN = "Veri temizleme ve doğrulama"
TANIM = Path(__file__).resolve().parents[1] / "config" / "alanlar.json"
YOK = "sınıflanmadı"
IKLIM_TARIM, IKLIM_HAYVAN = "İklimin tarıma etkisi", "İklimin hayvancılığa etkisi"
METIN = ("title", "name", "baslik", "finding", "query", "subjects", "themes", "topics", "metric", "product", "group",
         "tur", "kalem", "gosterge", "dataset", "subject", "measure", "item", "label")


@lru_cache(1)
def _desenler() -> dict:
    alanlar = json.loads(TANIM.read_text(encoding="utf-8"))["alanlar"]
    # Kök de metin gibi sadeleşir. Sözcük arası boşluk kullanmayan yazılarda (Çince, Japonca) sözcük başı aranmaz.
    def desen(kokler):
        bas, ic = [], []
        for kok in kokler:
            s = sade(kok.rstrip("$"))
            (ic if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s) else bas).append(re.escape(s) + (r"\b" if kok.endswith("$") else ""))
        return re.compile(r"\b(?:" + "|".join(bas) + ")" + "".join("|" + x for x in ic))
    return {k: (a["ad"], desen(a["kokler"])) for k, a in alanlar.items()}


def sade(metin) -> str:
    """Küçük harf, aksansız: "Sığırlarda" ve "sigirlarda" aynı sayılır."""
    m = unicodedata.normalize("NFKD", str(metin or "").replace("ı", "i").replace("İ", "i").casefold())
    return "".join(c for c in m if not unicodedata.combining(c)).replace("_", " ")


def adlar() -> list[str]:
    return [ad for k, (ad, _) in _desenler().items() if k != "iklim"] + [IKLIM_TARIM, IKLIM_HAYVAN]


def alanlar(metin) -> list[str]:
    return list(_alanlar(sade(metin)))


@lru_cache(200_000)  # gösterge satırlarının metni aynıdır; 126 bin kayıtta aynı arama yinelenmez
def _alanlar(m: str) -> tuple[str, ...]:
    tutan = {k for k, (_, d) in _desenler().items() if d.search(m)}
    out = [ad for k, (ad, _) in _desenler().items() if k in tutan and k != "iklim"]
    if "iklim" in tutan:
        out += [IKLIM_HAYVAN] if "hayvancilik" in tutan else []
        out += [IKLIM_TARIM] if "tarim" in tutan or "hayvancilik" not in tutan else []
    return tuple(out or [YOK])


def kayit_alanlari(*kayitlar: dict) -> list[str]:
    """Kaydın başlık, bulgu ve konu alanlarından sınıf; kayıt içindeki payload da verilebilir."""
    parca = []
    for k in kayitlar:
        for a in METIN:
            v = (k or {}).get(a)
            parca += [str(x) for x in v] if isinstance(v, (list, tuple, set)) else [str(v)] if v else []
    return alanlar(" ".join(parca))
