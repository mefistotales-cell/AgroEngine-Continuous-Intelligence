"""Araştırma gündemi (config/arastirma_gundemi.json) → görev kuyruğu seçicisi.

Yeni motor değildir. Kuyruktaki her görev, konusundan (ve eksik metninden) gündemin beş alanından birine ve beş
programdan birine eşlenir; alanın ağırlığı (%25/%25/%25/%15/%10) görevde saklanır ve yalnız **eşit öncelik puanlı
görevler arasında** sıralama ölçütüdür. app.arastirma_kuyrugu.puanla ve puan_bilesenleri değişmez; gündem puanı
hiçbir görevi daha yüksek puanlı görevin önüne geçirmez. Eşleşmeyen görevde alan boş, gündem puanı 0'dır
(uygunluk iddiası üretilmez). Hasat sonrası ayrı ağırlık almaz; yalnız etiket olarak döner.
"""
import json
from functools import lru_cache
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"  # motor envanteri (V2 §12) katmanı
CONFIG = Path(__file__).resolve().parents[1] / "config" / "arastirma_gundemi.json"


@lru_cache(maxsize=1)
def yukle(yol=None):
    return json.loads(Path(yol or CONFIG).read_text(encoding="utf-8"))


def _norm(s):
    return (s or "").casefold().replace("İ", "i").replace("ı", "i")


def alan_bul(konu, metin="", cfg=None):
    """(alan kaydı | None). Önce kuyruk konusu eşlemesi, yoksa metindeki anahtar kelimeler (en çok isabet; eşitlikte
    ağırlığı yüksek olan; isabet yoksa None)."""
    cfg = cfg or yukle()
    k = _norm(konu).strip()
    for a in cfg["alanlar"]:
        if k and k in [_norm(x) for x in a.get("kuyruk_konulari", [])]:
            return a
    t = _norm(metin)
    en = None
    for a in cfg["alanlar"]:
        n = sum(1 for w in a.get("anahtar_kelimeler", []) if _norm(w) in t)
        if n and (en is None or (n, a["agirlik_yuzde"]) > (en[0], en[1]["agirlik_yuzde"])):
            en = (n, a)
    return en[1] if en else None


def program_bul(metin, cfg=None):
    """Beş programdan en çok anahtar kelime isabeti alan; isabet yoksa None."""
    cfg = cfg or yukle()
    t = _norm(metin)
    en = None
    for p in cfg["programlar"]:
        n = sum(1 for w in p.get("anahtar_kelimeler", []) if _norm(w) in t)
        if n and (en is None or n > en[0]):
            en = (n, p)
    return en[1]["id"] if en else None


def hasat_sonrasi_mi(metin, cfg=None):
    cfg = cfg or yukle()
    t = _norm(metin)
    return any(_norm(w) in t for y in cfg["yatay_konular"] for w in y.get("anahtar_kelimeler", []))


def siniflandir(konu, eksik="", cfg=None):
    """Kuyruk görevi için {'alan', 'gundem_puani', 'program', 'hasat_sonrasi'}; hepsi eşleşmeye bağlı, tahmin yok."""
    cfg = cfg or yukle()
    metin = f"{konu or ''} {eksik or ''}"
    a = alan_bul(konu, eksik, cfg)
    return {"alan": a["id"] if a else None, "gundem_puani": a["agirlik_yuzde"] if a else 0,
            "program": program_bul(metin, cfg), "hasat_sonrasi": hasat_sonrasi_mi(metin, cfg)}


# --- Gündem alanı etiketi: sabit liste (boş ya da serbest metin yok) ---------------------------------------------
ETIKET_DIGER = "diger"
ETIKET_BELIRSIZ = "belirsiz"


def etiketler(cfg=None):
    """Geçerli gündem alanı etiketleri: beş alan kimliği + 'diger' + 'belirsiz'."""
    cfg = cfg or yukle()
    return [a["id"] for a in cfg["alanlar"]] + [ETIKET_DIGER, ETIKET_BELIRSIZ]


def hedef_yuzdeleri(cfg=None):
    cfg = cfg or yukle()
    return {a["id"]: a["agirlik_yuzde"] for a in cfg["alanlar"]}


def alan_etiketi(konu, metin="", cfg=None):
    """Görev için daima sabit listeden bir etiket. Alan eşleşirse alan kimliği; eşleşmez ama konu 'diger_konulari'nda
    bildirilmişse 'diger'; hiçbiri değilse 'belirsiz' (alan tahmin edilmez, sayımda ayrı görünür)."""
    cfg = cfg or yukle()
    a = alan_bul(konu, metin, cfg)
    if a:
        return a["id"]
    k = _norm(konu).strip()
    if k and k in [_norm(d["konu"]) for d in cfg.get("diger_konulari", [])]:
        return ETIKET_DIGER
    return ETIKET_BELIRSIZ


def etiket_gecerli(etiket, cfg=None):
    return etiket in etiketler(cfg)
