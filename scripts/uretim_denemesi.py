#!/usr/bin/env python3
"""Üretim denemesi: üç yazı motorunu gerçek yapay zekâyla, hazinenin kopyası üzerinde çalıştırır ve ürettiği yazıları gösterir.

Neden: süzgeç ve yönerge değişikliği sahte modelle sınanınca sonuç görünmüyordu; gerçek verim ancak sunucuya kurulumdan saatler sonra
anlaşılıyordu. Bu betik hiçbir yere yazmaz: hazine, kuyruk ve durum dosyası geçici kopyadır, yayın yoktur. Günlük yapay zekâ sınırı
kopyadaki `model_usage` ile sayılır, bugünkü harcama aşılmaz.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import time

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("hazine", help="hazinenin geçici kopyası (duckdb)")
    p.add_argument("cikti")
    p.add_argument("--motorlar", default="talep,havuz,cozum,yazi")
    p.add_argument("--en-cok", type=int, default=3)
    p.add_argument("--butce-sn", type=int, default=480)
    p.add_argument("--isci", type=int, default=1)
    a = p.parse_args(argv)
    os.environ["MODEL_USAGE_DB"] = a.hazine
    from app import model_draft as md
    asil, harcanan = md._post, Counter()

    def olc(url, body, headers, *ek, **kw):
        d = asil(url, body, headers, *ek, **kw)
        u, ad = d.get("usage") or {}, str(body.get("model"))
        harcanan[ad + " çağrı"] += 1
        harcanan[ad + " giden"] += u.get("prompt_tokens") or 0
        harcanan[ad + " gelen"] += u.get("completion_tokens") or 0
        return d
    md._post = olc
    from app import ai_kopru, arastirma_havuzu, cozum_uretici, model_router, talep_masasi, yazi_masasi
    from app.analysis_queue import Queue
    from contextlib import closing
    out = Path(a.cikti)
    out.mkdir(parents=True, exist_ok=True)
    onceki = {k: t.get("updated_at") for k, t in Queue.load(a.hazine).tasks.items()}
    isler = {"talep": lambda: talep_masasi.calistir(out, a.hazine, out / "talep-durum.json", out / "havuz-durum.json", out / "gorevler.sqlite3", out / "talepler",
                                                    out / "sorunlar.json"),
             "havuz": lambda: arastirma_havuzu.calistir(out, a.hazine, a.hazine, out / "havuz-durum.json", en_cok_toplama=min(a.en_cok, 12), en_cok_konu=a.en_cok, butce_s=a.butce_sn),
             "cozum": lambda: cozum_uretici.calistir(out, a.hazine, a.hazine, None, en_cok=a.en_cok, butce_s=a.butce_sn, isci=a.isci),
             "yazi": lambda: yazi_masasi.calistir(out, a.hazine, a.hazine, en_cok=a.en_cok, butce_s=a.butce_sn, isci=a.isci)}
    rapor = {}
    for ad in a.motorlar.split(","):
        basla = time.monotonic()
        rapor[ad] = isler[ad]() | {"sure_sn": round(time.monotonic() - basla)}
        print(f"\n===== {ad} =====\n" + json.dumps(rapor[ad], ensure_ascii=False, indent=1), flush=True)
    yazilar = []
    for k, t in Queue.load(a.hazine).tasks.items():
        if t["kind"] not in ("yazi", "cozum", "havuz") or onceki.get(k) == t.get("updated_at"):
            continue
        s = t.get("result") or {}
        if t["status"] == "done" and s.get("govde"):
            yazilar.append({"gorev": k, **s})
        elif t["status"] != "done":
            print(f"\n--- geçmeyen: {k} ({t['error_kind']})\n{t['last_error']}", flush=True)
    for y in yazilar:
        print(f"\n########## {y['gorev']} (yinelenen {len(y.get('yinelenen_cumleler') or [])}, tur {y['duzeltme_turu']}, çıkarılan cümle {len(y['cikarilan_cumleler'])})\n{y['baslik']}\n\n{y['govde']}\n"
              f"\nÇıkarılan: {y['cikarilan_cumleler']}\nÜslup: {y['uslup_notu']}\nDenetim: {json.dumps(y['denetim'], ensure_ascii=False)}", flush=True)
    db = model_router._db()
    with closing(db):
        db.execute(ai_kopru.DDL)
        rapor["yapay_zeka"] = ai_kopru.ozet(db)
    rapor["yazi_sayisi"] = len(yazilar)
    print("\n===== yapay zekâ =====\n" + json.dumps(rapor["yapay_zeka"], ensure_ascii=False, indent=1))
    print("TOKEN " + json.dumps(harcanan, ensure_ascii=False))
    print("SAĞLAYICI " + json.dumps(model_router.report(), ensure_ascii=False))
    # Cevap vermeyen sağlayıcının nedeni (anahtar içermez): 22 Aralık 2026'da Gemini 28 çağrının 28'inde sustu, neden çıktıda yoktu.
    for (ad, hata), n in Counter((u["provider"], u["error"]) for u in model_router.USAGE if not u["ok"]).most_common(10):
        print(f"SAĞLAYICI HATASI {ad} x{n}: {hata}")
    (out / "uretim-denemesi.json").write_text(json.dumps({**rapor, "yazilar": yazilar}, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
