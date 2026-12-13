"""#421 pilotları — bilgi hazinesinde bulunamayanı açık kaynaklarda araştırma (app.cozum_kesfi).

Her pilot için yürütücü eksiklerinden üretilen görev kuyruğundaki (app.arastirma_kuyrugu) en yüksek puanlı, ürünü belli
eksik seçilir ve `cozum_kesfi.kesfet` ile 6 dilde açık kaynaklarda (OpenAlex, Europe PMC, Crossref, DOAJ, Semantic
Scholar; robots kapısı, hız sınırı) aranır. Çağrılar sıralıdır.

Çıktı her pilot klasöründe `acik-kesif.json` (görev, özet sayılar, en çok 8 aday: künye + en çok 3 kısa alıntı; özet
metni saklanmaz) ve rapor.md sonuna "Açık kaynak keşfi" bölümü. Adaylar doğrulanacak bilgi adayıdır: hazineye ve
siteye yazılmaz, konu ilgisi otomatik ölçülmüştür ve zayıf olabilir.

    python scripts/pilot20_kesif.py --kuyruk KUYRUK.sqlite [--ham HAM_DIZIN] [--yalniz 1,5]
    python scripts/pilot20_kesif.py --hamdan HAM_DIZIN  # alınmış ham sonuçlardan
    python scripts/pilot20_kesif.py --birlestir      # yalnız acik-kesif.json → rapor.md bölümü
"""
import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import pilot20 as p20  # noqa: E402

OUT = ROOT / "reports" / "pilot-20"
ISARET = "## Açık kaynak keşfi (hazinede bulunamayanı araştırma)"
EN_COK_ADAY = 8
ALINTI = 300
# Pilotun konusu: kuyruktaki görev bu motor konularından seçilir (yoksa soruya özgü eksik, en son öteki konular).
TERCIH = {1: ("hayvancilik", "ekonomi"), 2: ("yem", "hayvancilik"), 3: ("yem",), 4: ("hayvancilik", "yem"),
          5: ("ekonomi",), 6: ("su", "ekonomi"), 7: ("ekonomi", "don"), 8: ("uretim", "ekonomi"), 9: ("su",),
          10: ("su", "iklim"), 11: ("don",), 12: ("toprak",), 13: ("teknoloji", "bilim"), 14: ("teknoloji",),
          15: ("teknoloji", "su"), 16: ("bilim", "teknoloji"), 17: ("bilim",), 18: ("politika", "ekonomi"),
          19: ("pazar", "uretim"), 20: ("teknoloji", "bilim", "politika")}
STANDART = {"iklim", "don", "toprak", "su", "uretim", "ekonomi", "pazar", "bilim", "teknoloji", "hayvancilik", "yem",
            "thi", "politika"}


def soru_kimligi(soru):
    return soru if isinstance(soru, str) else soru["id"]


GENEL_EKSIK = ("uzman motor ya da veri yok",)


def arama_sorunu(g):
    """Eksik metni genel bir cümleyse ("bu konu için uzman motor ya da veri yok") asıl konu metni aranır."""
    eksik = g.get("eksik") or ""
    return g["konu"] if any(x in eksik for x in GENEL_EKSIK) else eksik


def imza(g):
    """Arama imzası: keşif sorgusu konu + ürün (+ motoru olmayan konuda aranan metin) ile kurulur; kapsam sorguyu değiştirmez."""
    return ("imza", g["konu"], g["urun"], arama_sorunu(g) if g["konu"] not in STANDART else "")


def gorev_sec(db, sid, haric=(), tercih=()):
    """Pilot sorusunun talep ettiği görevlerden: önce pilot konusundaki (`tercih`), sonra soruya özgü (standart motor
    konusu dışı), en son öteki; her grupta ürünü belli ve puanı yüksek olan. Başka pilotun aldığı görev (`haric`)
    atlanır; aynı eksik iki kez aranmaz."""
    c = sqlite3.connect(db)
    c.row_factory = sqlite3.Row
    try:
        rows = [r for r in map(dict, c.execute("SELECT * FROM gorevler WHERE talep_edenler LIKE ?", (f'%"{sid}"%',)))
                if r["gorev_id"] not in haric and imza(r) not in haric]
    finally:
        c.close()

    def anahtar(r):
        grup = 0 if r["konu"] in tercih else (1 if r["konu"] not in STANDART else 2)
        return (grup, r["urun"] is None, -(r["puan"] or 0), r["gorev_id"])
    if not rows:
        return None
    en = min(rows, key=anahtar)
    return en if anahtar(en)[0] < 2 or not tercih else None  # konu dışı göreve düşülmez


def konu_gorevi(no, baslik):
    """Kuyrukta pilot konusuna uygun görev yoksa pilotun kendi konusu aranır (kuyruk dışı arama)."""
    # konu serbest metin (pilot başlığı): motor konusunun genel terimiyle başka pilotun aramasını yinelemez
    return {"gorev_id": f"pilot20-{no:02d}-konu", "konu": baslik, "urun": None, "kapsam": "Türkiye",
            "eksik": baslik, "oncelik": "—", "puan": None}


def sadelestir(gorev, sonuc, sure_sn):
    """Raporlanacak alanlar: özet metni ve ham denemeler atılır, alıntılar kısaltılır."""
    def puan(a):
        p = (a.get("cozumler") and a.get("puan")) or a.get("puan") or {}
        return (bool(p.get("turkiye")), p.get("olculmus", 0), p.get("cozum_cumlesi", 0), p.get("sorun_terimi", 0))

    adaylar = [a for a in sonuc.get("adaylar") or [] if a.get("cozumler")]
    adaylar.sort(key=puan, reverse=True)
    return {
        "gorev": {k: gorev.get(k) for k in ("gorev_id", "konu", "urun", "kapsam", "eksik", "oncelik", "puan")},
        "sure_sn": sure_sn,
        "ozet": {k: (sonuc.get("ozet") or {}).get(k) for k in
                 ("deneme", "erisilemedi", "ham_sonuc", "ilgili_yayin", "cozum_cumlesi_olan", "olculmus_etki_olan",
                  "acik_erisim", "turkiye_adresli", "dil_basina")},
        "robots_reddi": sonuc.get("robots_reddi"),
        "editor_bakabilir": sonuc.get("editor_bakabilir"),
        "adaylar": [{"baslik": a.get("baslik"), "yil": a.get("yil"), "doi": a.get("doi"), "url": a.get("url"),
                     "dergi": a.get("dergi"), "dil": a.get("dil"), "ulkeler": a.get("ulkeler"),
                     "acik_erisim": a.get("acik_erisim"), "bulan": a.get("bulan"),
                     "alintilar": [{"cumle": (c.get("cumle") or "")[:ALINTI], "tur": c.get("tur")}
                                   for c in (a.get("cozumler") or [])[:3]]}
                    for a in adaylar[:EN_COK_ADAY]],
        "uyari": "Aday çözüm cümleleri yayın özetinden seçilmiştir; tam metin, konu ilgisi ve Türkiye uygunluğu "
                 "denetlenmedi. Doğrulanacak bilgi adayıdır, hazineye ve siteye yazılmaz.",
        "publish_enabled": False,
    }


def bolum(k):
    g, o = k["gorev"], k["ozet"]
    sat = [ISARET, "",
           f"Hazinede kapanmayan eksik (kuyruk görevi `{g['gorev_id']}`, {g.get('oncelik') or '—'}, puan {g.get('puan')}): "
           f"**{g['eksik']}** — konu `{g['konu']}`, ürün `{g.get('urun') or '—'}`, kapsam {g.get('kapsam') or '—'}.", "",
           f"Arama: {o.get('deneme')} kaynak × dil, {o.get('erisilemedi')} erişilemedi; {o.get('ham_sonuc')} ham sonuç, "
           f"{o.get('ilgili_yayin')} ilgili yayın, {o.get('cozum_cumlesi_olan')} yayında aday cümle, "
           f"{o.get('olculmus_etki_olan')} yayında ölçülmüş etki; Türkiye adresli {o.get('turkiye_adresli')}. "
           f"Süre {k['sure_sn']} sn.", "",
           "> " + k["uyari"], ""]
    if not k["adaylar"]:
        sat += ["Aday bulunamadı; görev kuyrukta yeniden deneme bekler (başka kaynak ve dil).", ""]
    for i, a in enumerate(k["adaylar"], 1):
        bag = f"https://doi.org/{a['doi']}" if a.get("doi") else (a.get("url") or "")
        ulke = ", ".join(a.get("ulkeler") or []) or "ülke bilgisi yok"
        sat.append(f"{i}. {a.get('baslik') or '—'} ({a.get('yil') or '—'}; {a.get('dergi') or '—'}; {ulke}; dil "
                   f"{a.get('dil') or '—'}) — {bag}")
        sat += [f"   - *{c.get('tur') or 'aday'}:* {c['cumle']}" for c in a["alintilar"]]
    if k.get("editor_bakabilir"):
        sat += ["", "Otomatik aranamayan kaynaklar (editör tarayıcıyla bakabilir): "
                + ", ".join(f"[{ad}]({u.get('tr') or u.get('en')})" if isinstance(u, dict) else f"[{ad}]({u})"
                          for ad, u in k["editor_bakabilir"].items())]
    return "\n".join(sat) + "\n"


def birlestir():
    n = 0
    for j in sorted(OUT.glob("[0-9][0-9]-*/acik-kesif.json")):
        k = json.loads(j.read_text(encoding="utf-8"))
        r = j.parent / "rapor.md"
        metin = r.read_text(encoding="utf-8").split(ISARET)[0].rstrip() + "\n\n"
        r.write_text(metin + bolum(k), encoding="utf-8")
        n += 1
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kuyruk")
    ap.add_argument("--ham", help="ham cozum_kesfi sonuçlarının da yazılacağı dizin (depoya girmez)")
    ap.add_argument("--yalniz")
    ap.add_argument("--birlestir", action="store_true")
    ap.add_argument("--hamdan", help="önceden alınmış ham sonuçlardan (<dizin>/<NN-slug>/kesif.json) acik-kesif.json üret")
    a = ap.parse_args(argv)
    if a.hamdan:
        for h in sorted(Path(a.hamdan).glob("[0-9][0-9]-*/kesif.json")):
            r = json.loads(h.read_text(encoding="utf-8"))
            d = OUT / h.parent.name
            if d.is_dir():
                (d / "acik-kesif.json").write_text(json.dumps(sadelestir(r["gorev"], r["sonuc"], r["sure_sn"]),
                                                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    elif not a.birlestir:
        if not a.kuyruk:
            ap.error("--kuyruk gerekli (ya da --birlestir)")
        from app import cozum_kesfi as ck
        t = ck.terimler()
        sec = {int(x) for x in a.yalniz.split(",")} if a.yalniz else None
        alinan = set()
        for j in OUT.glob("*/acik-kesif.json"):
            eg = json.loads(j.read_text(encoding="utf-8"))["gorev"]
            if not sec or int(j.parent.name[:2]) not in sec:  # yeniden aranan pilotun eski imzası serbest
                alinan |= {eg["gorev_id"], imza(eg)}
            else:
                alinan.add(eg["gorev_id"])
        for no, slug, baslik, soru, *_ in p20.PILOTLAR:
            if sec and no not in sec:
                continue
            d = OUT / f"{no:02d}-{slug}"
            eski = d / "acik-kesif.json"
            if not sec and eski.exists() and json.loads(eski.read_text(encoding="utf-8"))["gorev"]["konu"] in TERCIH[no]:
                continue  # konusu uygun sonuç var
            g = gorev_sec(a.kuyruk, soru_kimligi(soru), alinan, TERCIH[no]) or konu_gorevi(no, baslik)
            bas = time.time()
            s = ck.kesfet(arama_sorunu(g), g["konu"], g["urun"], t=t, il=g["kapsam"], n=5, metin_ust=2)
            sure = round(time.time() - bas, 1)
            alinan |= {g["gorev_id"], imza(g)}
            if a.ham:
                h = Path(a.ham) / d.name
                h.mkdir(parents=True, exist_ok=True)
                (h / "kesif.json").write_text(json.dumps({"gorev": g, "sure_sn": sure, "sonuc": s}, ensure_ascii=False),
                                              encoding="utf-8")
            (d / "acik-kesif.json").write_text(json.dumps(sadelestir(g, s, sure), ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8")
            print(no, slug, s["ozet"].get("ilgili_yayin"), s["ozet"].get("cozum_cumlesi_olan"), sure, flush=True)
    print("rapor bölümü:", birlestir())
    return 0


if __name__ == "__main__":
    sys.exit(main())
