"""Birleşim eleği: milyonlarca ürün × iş × iş × sorun birleşimini yapay zekâsız tarar, hiç birlikte denenmemiş umutlu olanı seçer.

Editör yönü (24 Aralık 2026): "Bizim amacımız yeni şeyler bulmak bulunanlardan … sunucuda milyonlarca kez denesin." Yapay zekâ günde birkaç
yüz hipotez kurabilir; milyonlarca birleşime bakamaz. Elek hazinede şu birleşimi arar:

  - A işi ve B işi aynı soruna (kuraklık, tuzluluk, kalıntı…) karşı ayrı ayrı ölçülmüş,
  - ikisi de o üründe ya da benzer koşulda ayrı ayrı çalışılmış,
  - ama ikisini o üründe birlikte ele alan tek yayın yok.

Kalan birleşimler kanıtının gücüne göre sıralanır; en üsttekiler hipotez motoruna (app/hipotez_motoru.py) yayınlarıyla malzeme olur. Yapay zekâ
anlamsız olanı atlar, anlamlı olandan hipotez kurar; hipotezin son halkası (birleşimin kendisi) akademik dizinlerde ayrıca aranır.

"Birlikte yayını yok" yalnız hazinedeki yayınlar içindir; dünyada hiç denenmediği anlamına gelmez. Eleğin seçimi bilgi değildir, hazineye yazılmaz.
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re

from app import uygulanabilirlik

V2_KATMAN = "Uzman araştırma motorları"
EVREN = Path(__file__).resolve().parents[1] / "config" / "uygulama_evreni.json"
HEDEF_AZ, URUN_AZ = 2, 1        # işin soruna karşı ölçüldüğü ve üründe çalışıldığı en az yayın
URUN_TEKRAR, IS_TEKRAR = 2, 3   # bir seçimde aynı ürünün ve aynı işin en çok kaç kez geleceği: seçim yayılsın
KANIT_TAVAN = 12                # çok yayını olan iş ötekileri ezmesin


@lru_cache(maxsize=1)
def isler() -> list[tuple[str, str, str]]:
    return [tuple(x) for x in json.loads(EVREN.read_text(encoding="utf-8"))["uygulama"]]


def gidisler() -> list[tuple[str, str]]:
    """Gelecek motorunun gezdiği gidişler (config/gelecek_evreni.json): elek yarının sorununa karşı da birleşim arar."""
    return [tuple(x) for x in json.loads((EVREN.parent / "gelecek_evreni.json").read_text(encoding="utf-8"))["gidisler"]]


class Dizin:
    """Sözcük → yayın kümesi (tamsayı bit dizisi): bir konunun yayınları birkaç VE işlemiyle bulunur."""

    def __init__(self, yayinlar: dict[str, dict]):
        self.doi = sorted(k for k, y in yayinlar.items() if y["olcum"])
        self.sozcuk: dict[str, int] = {}
        for i, k in enumerate(self.doi):
            y = yayinlar[k]
            for s in set(re.findall(r"[a-z0-9]+", " ".join([y["baslik"], *y["cumleler"]]).lower())):
                self.sozcuk[s] = self.sozcuk.get(s, 0) | 1 << i
        self.bellek: dict[str, int] = {}

    def __call__(self, en: str) -> int:
        """Adın bütün sözcüklerini taşıyan yayınlar. Sözcük başı eşleşir (irrigat → irrigation); kısa adın yalnız çoğulu alınır."""
        if en not in self.bellek:
            sonuc = -1
            for s in re.findall(r"[a-z0-9]+", en.lower()):
                bit = 0
                for x, b in self.sozcuk.items():
                    if x == s or (x in (s + "s", s + "es") if len(s) < 5 else x.startswith(s)):
                        bit |= b
                sonuc &= bit
            self.bellek[en] = max(sonuc, 0)
        return self.bellek[en]

    def yayin(self, bit: int, en_cok: int) -> list[str]:
        out = []
        while bit and len(out) < en_cok:
            i = bit & -bit
            out.append(self.doi[i.bit_length() - 1])
            bit ^= i
        return out


def ele(yayinlar: dict[str, dict], hedefler: list[tuple[str, str]], en_cok: int = 12, gorulen: set = frozenset(), tur: int = 0) -> dict:
    """{"taranan": sayı, "aday": sayı, "secilen": [...]}. hedefler: [(Türkçe, İngilizce)] sorun, iklim olayı ve gelecek ihtiyaçları.
    gorulen: daha önce verilen birleşimlerin kimlikleri. tur: eşit güçteki adayların sırasını değiştirir."""
    d, urunler = Dizin(yayinlar), [(tr, en) for tr, en, _ in uygulanabilirlik._urun_listesi()]
    is_bit = [(a, d(a[1])) for a in isler()]
    urun_bit = [(u, b) for u in urunler if (b := d(u[1]))]
    taranan, adaylar = len(hedefler) * len(urunler) * sum(a[2] != b[2] for a, b in combinations(isler(), 2)), {}
    for h_tr, h_en in hedefler:
        hb = d(h_en)
        guclu = [(a, b, n) for a, b in is_bit if (n := (b & hb).bit_count()) >= HEDEF_AZ] if hb else []
        for (a, ab, an), (b, bb, bn) in combinations(guclu, 2):
            if a[2] == b[2]:
                continue
            birlikte = ab & bb
            for u, ub in urun_bit:
                ua, ubb = (ub & ab).bit_count(), (ub & bb).bit_count()
                if ua < URUN_AZ or ubb < URUN_AZ or birlikte & ub:
                    continue
                # Güç: zayıf olan işin kanıtı belirler; ikisi başka ürünlerde birlikte denendiyse yenilik azalır.
                puan = min(an, bn, KANIT_TAVAN) + min(ua, ubb, KANIT_TAVAN) - min(birlikte.bit_count(), KANIT_TAVAN)
                kimlik = f"birlesim:{u[0]}|{a[0]}|{b[0]}"
                if kimlik not in gorulen and puan > adaylar.get(kimlik, (0,))[0]:
                    adaylar[kimlik] = (puan, (h_tr, h_en), u, a, b, (ab & hb, ab & ub, bb & hb, bb & ub))
    sira = sorted(adaylar.items(), key=lambda i: (-i[1][0], hashlib.sha256(f"{tur}|{i[0]}".encode()).hexdigest()))
    secilen, kullanim = [], {}
    for kimlik, (puan, hedef, u, a, b, bitler) in sira:
        if len(secilen) >= en_cok:
            break
        if kullanim.get(u[0], 0) >= URUN_TEKRAR or max(kullanim.get(a[0], 0), kullanim.get(b[0], 0)) >= IS_TEKRAR:
            continue
        for ad in (u[0], a[0], b[0]):
            kullanim[ad] = kullanim.get(ad, 0) + 1
        ah, au, bh, bu = bitler
        yayin = [y for hb, ub in ((ah, au), (bh, bu)) for y in (d.yayin(hb & ub, 1) or d.yayin(hb, 1)) + d.yayin(ub, 1)]
        secilen.append({"kimlik": kimlik, "puan": puan, "hedef": hedef[0], "urun": u[0], "a": a[0], "b": b[0], "arama": f"{u[1]} {a[1]} {b[1]}", "adlar": [u[1], a[1], b[1]], "yayinlar": list(dict.fromkeys(yayin))})
    return {"taranan": taranan, "aday": len(adaylar), "secilen": secilen}
