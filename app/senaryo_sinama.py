"""Senaryonun kayıt sınavı: iklim ve verim iddiası, tarlaya çıkmadan 81 ilin 2004'ten beri kayıtlarıyla sınanır (yapay zekâsız, yayın yok).

Editör, 24 Aralık 2026: "Senaryoları yazmak bu açığı kapatmaz. Açığı kapatan, senaryonun sınanıp sonucunun sisteme dönmesidir."

Ölçü app/hipotez_kesfi.sina'nındır: tesadüf sınırı bugüne kadarki bütün iddialara göre konur, hasattan sonraki havayla sahte sınama yapılır, ilişki
2015 sonrasında ve ikinci iklim kaynağında aranır. Sonuç öğrenme defterine yazılır (app/ogrenme_defteri.py). Senaryonun çözümü ise hipotez motorunda
yayınlarla sınanır (hipotez_motoru.senaryodan). Kayıt sınavı ilişkiyi gösterir, nedeni kanıtlamaz; "kanıt yetersiz" tutmadı demek değildir.
"""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path

from app import hipotez_kesfi as hk, kesif_motoru as km, ogrenme_defteri as od, varsayim
from app import hipotez_motoru as hm

V2_KATMAN = "Uzman araştırma motorları"
OLCULER = ("yağış", "yağış düzensizliği", "sıcaklık", "en yüksek sıcaklık", "en düşük sıcaklık", "don günü")
SINANIYOR = "sınanıyor"


def iddia(v, urunler) -> dict | None:
    """Yapay zekânın yazdığı iddia, sınanabilir biçimde; uymuyorsa None (senaryo yine de yayınlarla sınanır)."""
    if not isinstance(v, dict) or v.get("urun") not in urunler or v.get("olcu") not in OLCULER or v.get("yon") not in varsayim.YON:
        return None
    p = varsayim.pencere(v.get("ilk_ay"), v.get("son_ay"), v.get("onceki_yil", False))
    return None if p is None else {"urun": v["urun"], "olcu": v["olcu"], "kayma": p[0], "aylar": list(p[1]), "yon": varsayim.YON[v["yon"]]}


def urunler(tuik_db) -> list[str]:
    """İl verimi sınamaya yeten ürünler; TÜİK dosyası yoksa boş."""
    if not tuik_db or not Path(tuik_db).exists():
        return []
    n = Counter(u for u, _ in km.verim_oku(tuik_db)[0])
    return sorted(u for u, k in n.items() if k >= hk.EN_AZ_IL)


def sina(senaryolar: dict[str, dict], tuik_db, iklim_dizin=km.IKLIM, karistirma=hk.KARISTIRMA) -> list[str]:
    """Kayıt iddiası olup sonucu olmayan senaryoları sınar, `kayit_sonuc` yazar; dönüş: sınananların adı. Verilmiş hüküm değişmez."""
    aile = {ad: s for ad, s in senaryolar.items() if s.get("kayit")}
    yeni = [ad for ad, s in aile.items() if "kayit_sonuc" not in s]
    if not yeni or not tuik_db or not Path(tuik_db).exists():
        return []
    seri, _ = km.verim_oku(tuik_db)
    bir, iki = hk.iklim_oku(iklim_dizin)
    anahtar = lambda s: json.dumps(s["kayit"], ensure_ascii=False, sort_keys=True)
    h = {anahtar(s): {"yon": s["kayit"]["yon"], "sinama": {k: s["kayit"][k] for k in ("urun", "olcu", "kayma", "aylar")}} for s in aile.values()}
    hk.sina(list(h.values()), seri, bir, iki, karistirma)
    for ad in yeni:
        x = h[anahtar(aile[ad])]
        aile[ad]["kayit_sonuc"] = {"durum": x["durum"], "neden": x["sonuc"].get("neden") or "", "iller": x["sonuc"].get("iller"), "yillar": x["sonuc"].get("yillar")}
    return yeni


def sonuc(ad: str, defter: dict[str, dict]) -> dict:
    """Senaryonun bugünkü sonucu. defter: {kimlik: kayıt}. Biri tutmadıysa senaryo tutmamıştır; çözümü yayınlarla sınanmadan hüküm verilmez."""
    var = [d for d in (defter.get(hm.senaryo_kimligi(ad)), defter.get(f"kayit:{ad}")) if d]
    yayin = next((d["hukum"] for d in var if d["tur"] == "yayın"), SINANIYOR)
    return {"hukum": od.TUTMADI if any(d["hukum"] == od.TUTMADI for d in var) else yayin, "metin": " ".join(od.cumle(d) for d in var)}
