"""Döngü adımlarından 23 motorun sayımı. Ölçülmeyen çıktı `olculemedi` kalır.

Adım → motor eşlemesi `scripts/server/cycle.sh` ile aynı addır. Eşlemesi olmayan adım
raporda `adim_motor_eslemesi_yok` diye durur, bir motora yazılmaz.
"""
from __future__ import annotations

V2_KATMAN = "Raporlama ve görselleştirme"

import argparse
import json
from pathlib import Path

from app.stres_yurutucu import MOTORLAR

# cycle.sh adım adı → motorlar. Bir adım birden çok motora yazılırsa sayım paylaşılır.
ADIM_MOTOR = {
    "archive_refresh": ["arsivleme"],
    "baseline": ["arsivleme"],
    "dongu_hafizasi": ["kalici_hafiza"],
    "outbox_ack": ["arsivleme"],
    "source_intake": ["turkiye_kaynak", "dunya_kaynak"],
    "content_intake": ["turkiye_kaynak"],
    "corroboration": ["bilgi_dogrulama"],
    "research_scoring": ["bilgi_dogrulama"],
    "research_memory": ["kalici_hafiza"],
    "match": ["turkiye_uyarlama"],
    "events": ["turkiye_kaynak"],
    "faostat": ["tarim_istatistik"],
    "gaps": ["turkiye_uyarlama"],
    "indicators": ["tarim_istatistik"],
    "turkey_search": ["cok_dilli", "turkiye_uyarlama"],
    "science": ["bilimsel"],
    "science_fulltext": ["bilimsel", "pdf_belge", "bilim_tablo"],
    "agris": ["bilimsel"],
    "recommend": ["turkiye_uyarlama"],
    "knowledge": ["kalici_hafiza", "ortak_ogrenme"],
    "kaynak_kesfi": ["turkiye_kaynak", "dunya_kaynak"],
    "kuresel_kesif": ["dunya_kaynak", "cok_dilli"],
    "onarim_kesfi": ["dunya_kaynak"],
    "onarim_adaylari": ["turkiye_kaynak"],
    "borsa": ["tarim_istatistik"],
    "uyari": ["iklim"],
    "piyasa": ["tarim_istatistik"],
    "hedef_tazeleme": ["turkiye_kaynak"],
    "derin_arastirma": ["bilimsel", "arge_proje", "ortak_ogrenme"],
    "kuyruk_uret": ["gorev_yonetimi"],
    "kuyruk_kesfi": ["cok_dilli", "arge_proje", "ortak_ogrenme", "gorev_yonetimi"],
    "acik_veri": ["tarim_istatistik"],
    "agtech": ["tarim_teknoloji"],
    "bes_soru": ["tarim_teknoloji"],
    "kaynak_arama": ["dunya_kaynak"],
    "v7_dogrulama": ["bilgi_dogrulama"],
    "patent_kanallari": ["patent"],
    "tob_erisim": ["pdf_belge", "turkiye_kaynak"],
    "tob_belge": ["pdf_belge", "bilim_tablo"],
    "hazine_duzen": ["gorev_yonetimi"],
    "motor_hatti": ["gorev_yonetimi"],
    "agroengine_orchestrator": ["gorev_yonetimi"],
    "run_ledger": ["gorev_yonetimi"],
    "motor_sayim": ["gorev_yonetimi"],
    "github_watch": ["gorev_yonetimi"],
    "tuik_sdmx": ["tarim_istatistik"],
}


def adim_satirlari(metin):
    out = []
    for satir in (metin or "").splitlines():
        parca = satir.split()
        if len(parca) >= 2 and parca[0] in ("ok", "FAIL", "skip"):
            out.append((parca[0], parca[1]))
    return out


def _cikti(cikti_dizini, adim):
    """Bilinen dosyadan ölçülen çıktı. Dosya yoksa ya da alan yoksa (None, olculemedi)."""
    if adim != "science_fulltext":
        return None
    yol = Path(cikti_dizini) / "science-fulltext.json"
    try:
        veri = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(veri.get("processed"), int):
        return veri["processed"]
    return None


def say(adimlar, cikti_dizini=".", kosu=""):
    """23 motor satırı ve eşlenmemiş adımlar. Boş alan yok."""
    kosu = kosu or "kosu_yok"
    birikim = {m: {"kosu": 0, "hata": 0, "atlandi": 0, "cikti": [], "adim": []} for m in MOTORLAR}
    eslesmeyen = []
    for durum, ad in adimlar:
        motorlar = ADIM_MOTOR.get(ad)
        if not motorlar:
            eslesmeyen.append({"adim": ad, "durum": durum, "neden": "adim_motor_eslemesi_yok"})
            continue
        cikti = _cikti(cikti_dizini, ad)
        for m in motorlar:
            if m not in birikim:
                eslesmeyen.append({"adim": ad, "durum": durum, "neden": f"motor_listede_yok:{m}"})
                continue
            birikim[m]["adim"].append(ad)
            if durum == "skip":
                birikim[m]["atlandi"] += 1
            else:
                birikim[m]["kosu"] += 1
                if durum == "FAIL":
                    birikim[m]["hata"] += 1
                if cikti is not None:
                    birikim[m]["cikti"].append(cikti)
    satirlar = []
    for m in MOTORLAR:
        b = birikim[m]
        if b["cikti"]:
            cikti, olcum = sum(b["cikti"]), "olculdu"
        else:
            cikti, olcum = "olculemedi", "olculemedi"
        neden = "olculdu" if (b["kosu"] or b["atlandi"]) else "bu_dongude_adim_yok"
        satirlar.append({
            "motor": m, "kosu": b["kosu"], "hata": b["hata"], "atlandi": b["atlandi"],
            "cikti": cikti, "cikti_olcum": olcum, "dogrulama": "olculemedi", "dogrulama_olcum": "olculemedi",
            "neden": neden, "kosu_id": kosu, "publish_enabled": False,
        })
    return {"kosu": kosu, "motorlar": satirlar, "eslesmeyen_adim": eslesmeyen, "publish_enabled": False}


def yaz(cikti_dizini, adim_metni, kosu=""):
    paket = say(adim_satirlari(adim_metni), cikti_dizini, kosu)
    yol = Path(cikti_dizini) / "motor-sayim.json"
    yol.write_text(json.dumps(paket, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("MOTOR_SAYIM " + json.dumps({"kosu": paket["kosu"], "motor": len(paket["motorlar"]),
                                        "eslesmeyen": len(paket["eslesmeyen_adim"])}, ensure_ascii=False))
    return paket


def main(argv=None):
    p = argparse.ArgumentParser(description="Döngü adımlarından motor sayımı (yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--adimlar", required=True)
    p.add_argument("--kosu", default="")
    a = p.parse_args(argv)
    metin = Path(a.adimlar).read_text(encoding="utf-8")
    yaz(a.cikti, metin, a.kosu)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
