"""Öğrenme başarısı ölçümü: aynı araştırma soruları, aynı çekilen adaylar, üç kural seti.

K0  #432 kuralları   : yayın düzeyinde ilgi denetimi yok; sayı içeren çözüm cümlesi bulgu sayılır.
K1  kalite katmanı   : konu + çözüm + tarım bağlamı denetimi, cümle-soru ilişkisi ve karşılaştırma; ders kaydı uygulanmaz
                       (dışlama terimi yok, arka plan kalıbı yalnız temel hâliyle, birim şartı yok).
K2  etkin dersler    : config/arastirma_dersleri.json'daki etkin derslerin hepsi (bugünkü davranış).
K3  K2 + D10 adayı   : ilgili yayının özetindeki cümle, görev terimi içermese de soruyla ilişkili sayılır.

Adaylar bir kez çekilir (önbellek, depo dışında; özet metni depoya yazılmaz) ve üç kural seti aynı adaylara uygulanır;
böylece fark yalnız kurallardan gelir. Doğruluk, kural kararları görülmeden etiketlenen rastgele örneklemle ölçülür.

Komutlar:
  cek      --onbellek DIZIN [--yalniz 1,2] [--paralel N]   adayları çeker (robots, host başına <=1 istek/sn)
  orneklem --onbellek DIZIN [--yayin 8] [--cumle 5]       etiketleme dosyası (kural kararı içermez)
  olc      --onbellek DIZIN --etiket DOSYA                 K0/K1/K2 ölçütleri -> reports/ders-olcumu/
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import random
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIKTI = ROOT / "reports" / "ders-olcumu"
TOHUM = 433


def _gc():
    spec = importlib.util.spec_from_file_location("global_cozumler20", ROOT / "scripts" / "global_cozumler20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


gc = _gc()
TEMEL_ARKA_PLAN = gc.ARKA_PLAN  # dersler uygulanmadan önceki kalıp
HAM_CFG = json.loads(gc.GOREV.read_text(encoding="utf-8"))


def kural_setleri():
    """(ad, cfg, arka_plan, birim_sarti, yayin_denetimi)"""
    k1 = json.loads(json.dumps(HAM_CFG))
    k1["ortak_dislama"] = []
    for g in k1["gorevler"]:
        g["dislama"] = []
    gc.ARKA_PLAN = TEMEL_ARKA_PLAN
    k2 = gc.ayar()
    k2_arka = gc.ARKA_PLAN
    gc.ARKA_PLAN = TEMEL_ARKA_PLAN
    return {"K0": {"cfg": k1, "arka": None, "birim": False, "yayin": False},
            "K1": {"cfg": k1, "arka": TEMEL_ARKA_PLAN, "birim": False, "yayin": True},
            "K2": {"cfg": k2, "arka": k2_arka, "birim": True, "yayin": True, "dersler": k2.get("uygulanan_dersler")},
            "K3": {"cfg": k2, "arka": k2_arka, "birim": True, "yayin": True, "devral": True,
                   "dersler": (k2.get("uygulanan_dersler") or []) + ["D10 (aday: cümle ilgisi yayından devralınır)"]}}


def sayi_var(c):
    return bool(gc.ck.SAYI.search(gc.ck.ATIF_NO.sub(" ", c)))


def cumle_bulgu_mu(c, g, ks, yayin_ilgili=False):
    """yayin_ilgili: cümle konu + çözüm + tarım bağlamı denetimini geçmiş yayının özetinden gelir; ilgi yayından devralınır."""
    if not ks["yayin"]:  # K0: sayı içeren çözüm cümlesi
        return sayi_var(c)
    if gc.ad.etkisiz(c) or ks["arka"].search(c):
        return False
    if not yayin_ilgili and not gc.desen(g["konu"] + g["cozum"]).search(gc.kucuk(c)):
        return False
    return sayi_var(c) and gc.ad.karsilastirmali(c) and (bool(gc.BIRIM.search(c)) or not ks["birim"])


def ks_devral(ks):
    return bool(ks.get("devral"))


def yayin_karari(a, g, ks):
    if not ks["yayin"]:
        return "ilgili"
    gg = next(x for x in ks["cfg"]["gorevler"] if x["no"] == g["no"])
    return gc.denetle({"baslik": a.get("baslik"), "ozet": a.get("ozet"), "cozumler": []}, gg, ks["cfg"])["karar"]


def cek(onbellek, sec, paralel):
    gc.hiz_siniri(paralel)
    ist = gc.istemci()
    onbellek.mkdir(parents=True, exist_ok=True)
    for g in HAM_CFG["gorevler"]:
        hedef = onbellek / f"{g['no']:02d}.json"
        if (sec and g["no"] not in sec) or hedef.exists():
            continue
        t0 = time.monotonic()
        t, anahtar = gc.terim_sozlugu(g)
        try:
            sonuc = gc.ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=gc.SAGLAYICI, diller=gc.DILLER, n=12, t=t, metin_ust=0,
                                 ders_dislama=False)  # K0/K1/K2 aynı ham adaylara uygulanır
            adaylar = sonuc["adaylar"]
            epmc = gc.epmc_ekle(ist, g, t, adaylar)
        except Exception as e:  # noqa: BLE001
            print(f"{g['no']:02d} hata: {type(e).__name__}: {e}"[:200], flush=True)
            continue
        kayit = [{"doi": a.get("doi"), "baslik": a.get("baslik"), "ozet": a.get("ozet"), "yil": a.get("yil"),
                  "cumleler": [c["cumle"] for c in a.get("cozumler") or []]} for a in adaylar]
        hedef.write_text(gc.kisisel_temizle(json.dumps({"no": g["no"], "adaylar": kayit, "ham": sonuc["ozet"]["ham_sonuc"] + epmc.get("sayi", 0)},
                                                       ensure_ascii=False)), encoding="utf-8")
        print(f"{g['no']:02d} aday {len(kayit)} · {round(time.monotonic() - t0)} sn", flush=True)


def yukle(onbellek):
    return {int(p.stem): json.loads(p.read_text(encoding="utf-8")) for p in sorted(onbellek.glob("[0-9][0-9].json"))}


def orneklem(onbellek, n_yayin, n_cumle):
    """Görev başına rastgele yayın ve sayı içeren cümle; kural kararı yazılmaz (kör etiketleme)."""
    rnd = random.Random(TOHUM)
    gorev = {g["no"]: g for g in HAM_CFG["gorevler"]}
    yay, cum = [], []
    for no, v in yukle(onbellek).items():
        ad = v["adaylar"]
        for i in rnd.sample(range(len(ad)), min(n_yayin, len(ad))):
            yay.append({"id": f"y{no:02d}-{i}", "gorev": no, "soru": gorev[no]["soru"], "baslik": ad[i]["baslik"],
                        "ozet_basi": (ad[i].get("ozet") or "")[:400], "ilgili": None})
        havuz = [(i, j) for i, a in enumerate(ad) for j, c in enumerate(a["cumleler"]) if sayi_var(c)]
        for i, j in rnd.sample(havuz, min(n_cumle, len(havuz))):
            cum.append({"id": f"c{no:02d}-{i}-{j}", "gorev": no, "soru": gorev[no]["soru"], "cumle": ad[i]["cumleler"][j], "bulgu": None})
    p = onbellek / "etiket.json"
    p.write_text(json.dumps({"not": "ilgili: yayın soruyla ilgili mi (true/false). bulgu: cümle soruyla ilgili, karşılaştırmalı, "
                                     "nicel bir sonuç mu (true/false). Kural kararları bu dosyada yok.", "yayinlar": yay, "cumleler": cum},
                            ensure_ascii=False, indent=1), encoding="utf-8")
    return p


def oran(pay, payda):
    return round(pay / payda, 3) if payda else None


def olc(onbellek, etiket_yolu):
    veri = yukle(onbellek)
    gorev = {g["no"]: g for g in HAM_CFG["gorevler"]}
    et = json.loads(Path(etiket_yolu).read_text(encoding="utf-8"))
    ks = kural_setleri()
    sonuc = {}
    for ad, k in ks.items():
        top_il = top_bul = 0
        for no, v in veri.items():
            for a in v["adaylar"]:
                if yayin_karari(a, gorev[no], k) == "ilgili":
                    top_il += 1
                    top_bul += sum(cumle_bulgu_mu(c, gorev[no], k, ks_devral(k)) for c in a["cumleler"])
        # örneklem: yayın düzeyi
        yp = yn = fp = fn = 0
        for y in et["yayinlar"]:
            if y["ilgili"] is None:
                continue
            a = veri[y["gorev"]]["adaylar"][int(y["id"].split("-")[1])]
            kabul = yayin_karari(a, gorev[y["gorev"]], k) == "ilgili"
            yp += kabul and y["ilgili"]
            fp += kabul and not y["ilgili"]
            fn += (not kabul) and y["ilgili"]
            yn += (not kabul) and not y["ilgili"]
        cp = cf = cn = 0
        for c in et["cumleler"]:
            if c["bulgu"] is None:
                continue
            no, i = c["gorev"], int(c["id"].split("-")[1])
            b = cumle_bulgu_mu(c["cumle"], gorev[no], k, ks_devral(k) and yayin_karari(veri[no]["adaylar"][i], gorev[no], k) == "ilgili")
            cp += b and c["bulgu"]
            cf += b and not c["bulgu"]
            cn += (not b) and c["bulgu"]
        sonuc[ad] = {"ilgili_yayin": top_il, "bulgu_cumlesi": top_bul,
                     "yayin_kesinlik": oran(yp, yp + fp), "yayin_duyarlilik": oran(yp, yp + fn),
                     "yayin_konu_disi_orani": oran(fp, yp + fp), "yayin_karisiklik": {"dp": yp, "yp": fp, "yn": fn, "dn": yn},
                     "bulgu_kesinlik": oran(cp, cp + cf), "bulgu_duyarlilik": oran(cp, cp + cn),
                     "bulgu_karisiklik": {"dp": cp, "yp": cf, "yn": cn}, "dersler": k.get("dersler")}
    ozet = {"gorev": len(veri), "aday": sum(len(v["adaylar"]) for v in veri.values()),
            "etiketli_yayin": sum(y["ilgili"] is not None for y in et["yayinlar"]),
            "etiketli_cumle": sum(c["bulgu"] is not None for c in et["cumleler"]), "kural_setleri": sonuc}
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "OLCUM.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("komut", choices=["cek", "orneklem", "olc"])
    p.add_argument("--onbellek", required=True)
    p.add_argument("--yalniz")
    p.add_argument("--paralel", type=int, default=1)
    p.add_argument("--yayin", type=int, default=8)
    p.add_argument("--cumle", type=int, default=5)
    p.add_argument("--etiket")
    a = p.parse_args(argv)
    ob = Path(a.onbellek)
    if a.komut == "cek":
        cek(ob, {int(x) for x in a.yalniz.split(",")} if a.yalniz else None, a.paralel)
    elif a.komut == "orneklem":
        print(orneklem(ob, a.yayin, a.cumle))
    else:
        print(json.dumps(olc(ob, a.etiket), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
