"""Neden motoru: TÜİK verisindeki 55 toplu değişimi betimler ve kaynaklı kanıtı değerlendirir (haftada bir; ağ yok, yapay zekâ yok).

Kurallar docs/NEDEN_ARASTIRMASI.md içindedir. Üç parça sırayla çalışır:
  app/cause_sources.py  kaynak kataloğu geçerli mi
  app/cause_groups.py   grubun illeri, sonraki yıl geri dönüp dönmediği (hazineden ölçülür, neden değildir)
  app/cause_evidence.py alıntılar yılı, ürünü ve ölçüyü karşılıyor mu; güven düzeyi (G0–G4)

Elle girilen kanıta, sunucunun Bakanlık belgelerinde bulduğu alıntılar (app/resmi_kanit.py) eklenir. Sonuç ayrı `cause.duckdb` dosyasındadır. Hafızaya yalnız "açıklandı" olan grup girer: ya güveni G3/G4 olacak ve neden-sonuç alıntısı
bulunacak ya da nedeni resmî bir belge yazacak (editör kararı, 22 Aralık 2026). Kayıt hangi yolla girdiğini taşır. Kanıtı sonradan yetersiz kalan açıklama silinmez, geri çekilir. Hafızaya giren açıklamayı çözüm üretici
(app/cozum_uretici.py) öteki araştırma kayıtları gibi kaynağıyla görür. `cause_evidence reverify` burada çağrılmaz: mgm.gov.tr'ye gider.

Kullanım: python -m app.neden_motoru <çıktı klasörü> --hazine research.duckdb --klasor <cause.duckdb'nin klasörü> [--tuik tuik.duckdb]
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path

from app import cause_evidence, cause_groups, cause_sources, knowledge, resmi_kanit

V2_KATMAN = "Uzman araştırma motorları"
ONEK = "neden:"
KARAR = "app/neden_motoru.py"


def aciklama_kaydi(grup, tanim):
    """Açıklanan grup → bilgi hazinesi kaydı. Cümleyi kanıt motoru kurar; burada sayı ya da neden eklenmez."""
    return knowledge.entry("research", ONEK + grup["group_key"], {
        "title": f"{tanim['product']} {tanim['year']}: {tanim['province_count']} ilde {tanim['direction']} ({tanim['metric']})",
        "subjects": [tanim["product"].split(" (")[0].lower()], "finding": grup["sentence"], "location": "Türkiye",
        "design": "toplu değişimin kaynaklı açıklaması", "confidence": grup["confidence"], "year": int(tanim["year"]),
        "verification": "resmî kaynakta yazılı" if grup["dayanak"] == "resmî kaynak" else "kaynakta doğrulandı"}, grup["kaynaklar"], origin="cause")


def hafizaya(hazine, gruplar, tanimlar, gun: date) -> dict:
    """Açıklananları yazar, artık açıklanmış sayılmayanı geri çeker."""
    yeni = [aciklama_kaydi(g, tanimlar[g["group_key"]]) for g in gruplar if g["durum"] == "açıklandı"]
    anahtar = {e["key"] for e in yeni}
    eski = {e["key"]: e for e in knowledge.latest(hazine, ["research"], include_withdrawn=True) if e["key"].startswith(ONEK)}
    # Geri çekilmiş açıklama yeniden kanıtlanırsa yeni sürümle döner.
    yazilacak = []
    for e in yeni:
        once = eski.get(e["key"])
        if once:
            ayni = {k: v for k, v in once["payload"].items() if k != "revision"} == e["payload"]
            if ayni:
                continue
            e = knowledge.entry(e["kind"], e["key"], {**e["payload"], "revision": knowledge.revision(once["payload"])}, e["sources"], origin=e["origin"])
        yazilacak.append(e)
    cekilen = [knowledge.geri_cekme_surumu(e, "kanıt artık yeterli değil", "nedeni yazan resmî belge ya da G3 düzeyinde kanıt yok",
                                           {"editor": "neden motoru (otomatik)", "tarih": gun.isoformat(), "yer": KARAR})
               for k, e in eski.items() if k not in anahtar and not e["payload"].get("geri_cekildi")]
    if yazilacak or cekilen:
        knowledge.store(hazine, yazilacak + cekilen, gun.isoformat())
    return {"aciklanan": len(yeni), "yazilan": len(yazilacak), "geri_cekilen": len(cekilen)}


def calistir(out, hazine, klasor, tuik=None, gun=None, veri=None) -> dict:
    gun = gun or datetime.now(timezone.utc).date()
    klasor = Path(klasor)
    veri = resmi_kanit.birlestir(veri or cause_evidence.load(), resmi_kanit.yukle(klasor))
    sorun = cause_sources.problems(cause_sources.load()) + cause_evidence.problems(veri)
    if sorun:
        raise SystemExit("neden motoru: " + "; ".join(sorun[:5]))
    dosya, tutarlilik = klasor / "cause.duckdb", klasor / "consistency.duckdb"
    tanim = cause_groups.from_archive(hazine, out=dosya, tuik=tuik, tutarlilik=tutarlilik)
    kanit = cause_evidence.write_evidence(dosya, veri)
    hafiza = hafizaya(hazine, kanit["groups"], {t["group_key"]: t for t in tanim}, gun)
    say = Counter(t["evidence"]["kalicilik"]["durum"] for t in tanim)
    r = {"gun": gun.isoformat(), "grup": len(tanim), "ili_bilinen": sum(t["evidence"]["hazine_il"] is not None for t in tanim),
         "sonraki_yil": dict(say), "kanitli_grup": len(kanit["groups"]), "guven": dict(sorted(Counter(g["confidence"] for g in kanit["groups"]).items())),
         "durum": dict(Counter(g["durum"] for g in kanit["groups"])),
         "dayanak": dict(Counter(g["dayanak"] for g in kanit["groups"] if g["dayanak"])), **hafiza,
         "eksik": [{"grup": g["group_key"], "guven": g["confidence"], "etiket": g["etiket"] or g["g3"]} for g in kanit["groups"] if g["durum"] != "açıklandı"],
         "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "neden-motoru.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Toplu değişimlerin nedenini kaynaklı kanıtla değerlendirir (ağ ve yayın yok)")
    p.add_argument("out")
    p.add_argument("--hazine", required=True)
    p.add_argument("--klasor", required=True, help="cause.duckdb'nin yazılacağı, varsa consistency.duckdb'nin okunacağı klasör")
    p.add_argument("--tuik")
    a = p.parse_args(argv)
    r = calistir(a.out, a.hazine, a.klasor, a.tuik)
    print("NEDEN_MOTORU " + json.dumps({k: v for k, v in r.items() if k != "eksik"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
