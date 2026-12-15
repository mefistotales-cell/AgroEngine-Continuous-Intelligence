"""Beş soruluk teknoloji zinciri. Kaynaklı alan yazılır; yoksa kanıt gerekli.

Karar dosyası değildir. Sayı üretilmez. Yayın kapalı.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

V2_KATMAN = "Uzman araştırma motorları"
KANIT = "kanıt gerekli"
BILINMIYOR = "bilinmiyor"
SORULAR = ("dunya", "turkiye", "neden", "maliyet_getiri", "adimlar")


def _metin(value):
    return isinstance(value, str) and value.strip() not in ("", BILINMIYOR)


def _acik(status):
    s = str(status or "")
    return bool(s) and s != "kanıt_gerekli" and not s.startswith(("eksik", "zayıf"))


def _kaynakli(cevap, kaynak, notu):
    return {"durum": "kaynaklı", "cevap": cevap, "kaynak": list(kaynak), "not": notu}


def _gerekli(gerekce, kaynak, **ek):
    out = {"durum": KANIT, "cevap": None, "gerekce": gerekce, "kaynak": list(kaynak)}
    out.update(ek)
    return out


def zincir(rec, gap, adapt):
    """Tek teknoloji. Eksik soru atlanmaz."""
    kaynak = list(rec.get("sources") or [])
    ad = rec.get("name")
    dunya = _kaynakli(
        rec.get("problem"),
        kaynak,
        "Kaynak metninin anlattığı teknolojidir. Dünya genelinde uygulandığı bu metinden çıkarılmaz.",
    ) if _metin(rec.get("problem")) and kaynak else _gerekli(
        "Teknolojiyi ve uygulandığı yeri söyleyen kaynak yok.", kaynak)
    ticari, deneme = rec.get("commercial_use"), rec.get("field_trial")
    arastirma = (gap or {}).get("dimensions", {}).get("turkiye_arastirma", {})
    if _metin(ticari):
        turkiye = _kaynakli(ticari, kaynak, "Kayıttaki ticari kullanım metni. Yaygın kullanım iddiası değildir.")
    elif _metin(deneme):
        turkiye = _kaynakli(deneme, kaynak, "Saha denemesi ticari kullanım değildir.")
    else:
        turkiye = _gerekli(
            "Türkiye'de kullanıldığına veya kullanılmadığına dair kayıt yok. Yayın sayımı kullanım değildir.",
            kaynak, arastirma_durumu=arastirma.get("status"), kanit_duzeyi="B0")
    sinir = []
    for alan, etiket in (
        ("uncertainties", "belirsizlik"),
        ("negative_results", "olumsuz sonuç"),
        ("commercialisation_limits", "ticarileşme sınırı"),
        ("turkey_fit", "Türkiye uyumu"),
    ):
        if _metin(rec.get(alan)):
            sinir.append({"alan": etiket, "metin": rec[alan]})
    neden = {
        "durum": KANIT,
        "cevap": None,
        "gerekce": "Türkiye'de kullanılmamanın nedenini gösteren kaynak yok.",
        "kaynakta_sinir": sinir,
        "not": "Kaynak metnindeki sınır, kullanılmama nedeni olarak kanıtlanmış sayılmaz.",
        "kaynak": kaynak,
    }
    boyut = (gap or {}).get("dimensions") or {}
    maliyet_b, etki_b = boyut.get("turkiye_maliyet") or {}, boyut.get("ekonomik_etki") or {}
    birlesik = f"{maliyet_b.get('status') or ''} {etki_b.get('status') or ''}"
    yabanci = "Türkiye dışı" in birlesik or "yabancı" in birlesik.lower()
    if (_acik(maliyet_b.get("status")) or _acik(etki_b.get("status"))) and not yabanci:
        maliyet = {
            "durum": "kaynaklı",
            "maliyet": maliyet_b.get("status"),
            "getiri": etki_b.get("status"),
            "ayrinti": {"maliyet": maliyet_b.get("detail"), "getiri": etki_b.get("detail")},
            "not": "Kayıttaki ölçü. Yeni tutar üretilmez.",
            "kaynak": kaynak,
        }
    else:
        maliyet = _gerekli(
            "Türkiye kaynaklı üretici maliyeti ve ekonomik getiri yok.",
            kaynak, maliyet=maliyet_b.get("status"), getiri=etki_b.get("status"),
            yabanci_olcu=yabanci)
    adim = (adapt or {}).get("sonraki_adim")
    ihtiyac = [n.get("gereken") for n in (gap or {}).get("needs") or [] if n.get("gereken")]
    if adim or ihtiyac:
        adimlar = {
            "durum": "kaynaklı",
            "cevap": adim,
            "gereken": ihtiyac,
            "not": "Sıradaki adım kanıt adımıdır. Uygulama planı uydurulmaz.",
            "kaynak": kaynak,
        }
    else:
        adimlar = _gerekli("Sıradaki kanıt adımı tanımsız.", kaynak)
    return {
        "pilot_id": rec.get("pilot_id"),
        "ad": ad,
        "sorular": {"dunya": dunya, "turkiye": turkiye, "neden": neden, "maliyet_getiri": maliyet, "adimlar": adimlar},
    }


def uret(cikti, snapshot=None):
    from app.agtech_records import pilot_records
    from app.agtech_turkiye import SNAPSHOT, adaptability, config, gaps
    kayit = pilot_records()
    snap_path = Path(snapshot) if snapshot else SNAPSHOT
    snap = json.loads(snap_path.read_text(encoding="utf-8")) if snap_path.exists() else None
    cfg = config()
    satir = gaps(kayit, snap, cfg)
    uyar = {a["pilot_id"]: a for a in adaptability(satir)}
    by_id = {r["pilot_id"]: r for r in satir}
    zincirler = [zincir(rec, by_id.get(rec["pilot_id"]), uyar.get(rec["pilot_id"])) for rec in kayit]
    paket = {"publish_enabled": False, "teknoloji": len(zincirler), "sorular": list(SORULAR), "kayitlar": zincirler}
    out = Path(cikti)
    out.mkdir(parents=True, exist_ok=True)
    (out / "bes-soru.json").write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return paket


def main(argv=None):
    p = argparse.ArgumentParser(description="Beş soru zinciri (ağsız; yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--snapshot")
    a = p.parse_args(argv)
    paket = uret(a.cikti, a.snapshot)
    print(json.dumps({"bes_soru": paket["teknoloji"], "publish_enabled": False}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
