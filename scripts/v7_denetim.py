"""AgroEngine V7 denetimi: talimatın dört bilgi alanını mevcut envanter ve motorlarla karşılaştırır.

Yeni motor değildir. config/v7_gelistirme.json içindeki her maddeyi mevcut karşılığına bağlar ve ölçer:
  - dört alanın kaynak sayıları: kayıtlı (hedef listesinde), gerçekten okunan ve bilgi hazinesini besleyen ayrı
    sayılır (scripts/kuresel_1000_envanter.say); talimatta adı geçen kaynaklar başka kategoride kayıtlıysa
    o kategoride sayılır, mükerrer kayıt açılmaz;
  - kanıt eşlemesi (V7 B0-B5 -> mevcut bilim düzeyi ve doğrulama durumu; çakışma yok);
  - teknoloji ve patent kayıt standardı alanları (app.agtech_records.technology_record, app.agtech_ip.patent_record);
  - 23 ürünlük maliyet listesi ile maliyet motorunun ürün anahtarları (eksik ürün ayrı raporlanır, kayıt silinmez);
  - maliyet kayıt standardı, hayvancılık göstergeleri, teknoloji senaryoları, pilot araştırma soruları.
Ağ isteği yapmaz. --arsiv verilirse okuma ve besleme sunucunun son turundan sayılır.

    python scripts/v7_denetim.py [--arsiv archive/research.duckdb] [--md docs/V7_DENETIM.md] [--json çıktı.json]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app import agtech, hayvancilik_hesap  # noqa: E402
from app.agtech_ip import IPC_GENIS, IPC_TARIM, patent_record  # noqa: E402
from app.agtech_records import AREA_COUNT, areas, technology_record  # noqa: E402
from app.comparison.science_fulltext import LEVELS  # noqa: E402

YAPILANDIRMA = KOK / "config" / "v7_gelistirme.json"
DOGRULAMA = ("varsayım", "aday", "künye", "doğrulandı", "editör onaylı")
_spec = importlib.util.spec_from_file_location("kuresel_1000_envanter", KOK / "scripts" / "kuresel_1000_envanter.py")
envanter = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(envanter)


def _json(ad: str):
    return json.loads((KOK / "config" / f"{ad}.json").read_text(encoding="utf-8"))


def kaynak_durumu(cfg: dict, sayim: dict, kayitlar: list[dict], turkiye: dict) -> dict:
    """Talimattaki her kaynak adı için: nerede kayıtlı, durumu, hazineyi besliyor mu."""
    satir = {r["ad"].casefold(): r for r in sayim["satirlar"]}
    kayit = {s["name"].casefold(): s for s in kayitlar}
    tr = {k["ad"].casefold(): k for k in turkiye.get("kaynaklar", [])}
    sonuc = {}
    for alan, adlar in cfg["talimat_kaynaklari"].items():
        rows = []
        for ad in adlar:
            r = satir.get(ad.casefold())
            if r:
                rows.append({"ad": ad, "yer": "küresel 1000" if r["tur"] != "mevcut_kayit" else "kayıt (hedef listesi dışı)",
                             "kategori": r["kategori"], "durum": r["durum"], "besliyor": bool(r["besleme"])})
            elif ad.casefold() in tr:
                s = kayit.get(ad.casefold())
                rows.append({"ad": ad, "yer": "Türkiye 250", "kategori": tr[ad.casefold()]["kategori"],
                             "durum": "okunuyor" if s and s.get("enabled") else ("kayitli_okunamiyor" if s else "yalniz_yapilandirma"),
                             "besliyor": False})
            else:
                rows.append({"ad": ad, "yer": "yok", "kategori": None, "durum": "eksik", "besliyor": False})
        c = Counter(r["durum"] for r in rows)
        sonuc[alan] = {"talimat": len(rows), "baska_kategoride": sum(1 for r in rows if r["kategori"] not in (alan, None)),
                       **{d: c.get(d, 0) for d in ("okunuyor", "kayitli_okunamiyor", "yalniz_yapilandirma", "eksik")},
                       "besliyor": sum(r["besliyor"] for r in rows), "satirlar": rows}
    return sonuc


def dergi_durumu(cfg: dict, sayim: dict) -> dict:
    satir = {r["ad"].casefold(): r for r in sayim["satirlar"]}
    var = [d for d in cfg["talimat_dergileri"] if d.casefold() in satir]
    return {"talimat": len(cfg["talimat_dergileri"]), "agda": len(var),
            "eksik": [d for d in cfg["talimat_dergileri"] if d not in var]}


def kanit_denetimi(cfg: dict) -> list[str]:
    sorun = []
    v7 = [k["v7"] for k in cfg["kanit_eslemesi"]]
    if v7 != ["B0", "B1", "B2", "B3", "B4", "B5"]:
        sorun.append("V7 düzeyleri B0-B5 sırasıyla bir kez yazılmalı")
    gorulen: dict[str, str] = {}
    for k in cfg["kanit_eslemesi"]:
        for b in k["bilim"]:
            if b not in LEVELS:
                sorun.append(f"{k['v7']}: mevcut bilim düzeyi değil: {b}")
            if b in gorulen:
                sorun.append(f"bilim {b} iki V7 düzeyine eşlenmiş ({gorulen[b]}, {k['v7']}): çakışma")
            gorulen[b] = k["v7"]
        sorun += [f"{k['v7']}: doğrulama durumu tanımsız: {d}" for d in k["dogrulama"] if d not in DOGRULAMA]
    eksik = [b for b in LEVELS if b not in gorulen]
    if eksik:
        sorun.append(f"eşlenmeyen mevcut bilim düzeyi: {eksik}")
    return sorun


def v7_duzeyi(cfg: dict, bilim: str | None = None) -> str:
    """Mevcut bilim düzeyinin V7 karşılığı; bilinmiyorsa B0 (kaynak yok)."""
    for k in cfg["kanit_eslemesi"]:
        if bilim in k["bilim"]:
            return k["v7"]
    return "B0"


def standart_denetimi(cfg: dict) -> dict:
    src = "https://www.fao.org/"
    tek = technology_record({"name": "denetim", "problem": "denetim", "area_id": 1, "sources": [src]})
    pat = patent_record({"source": src, "publication_number": "X1", "patent_family": "F"})
    alanlar = set(areas())
    konular = []
    for k in cfg["teknoloji_konulari"]:
        gecersiz = [a for a in k["alanlar"] if not 1 <= a <= AREA_COUNT]
        konular.append({"konu": k["konu"], "alanlar": [areas()[a - 1] for a in k["alanlar"] if 1 <= a <= AREA_COUNT],
                        "sorun": gecersiz})
    return {
        "teknoloji": [{"alan": s["alan"], "karsilik": s["karsilik"], "var": s["karsilik"] in tek} for s in cfg["teknoloji_standardi"]],
        "patent": [{"alan": s["alan"], "karsilik": s["karsilik"], "var": s["karsilik"] in pat} for s in cfg["patent_standardi"]],
        "konular": konular, "alan_sayisi": len(alanlar),
        "patent_siniflari": {k: k in IPC_TARIM or k in IPC_GENIS for k in cfg["patent_siniflari"]},
    }


def urun_denetimi(cfg: dict) -> dict:
    # Maliyet motorunun ürün anahtarları (motorun kendi kaynağı: config/agrovoc_concepts.json); motor içe aktarılmaz.
    motor = set(_json("agrovoc_concepts").get("concepts", {}))
    satir = [{**u, "motorda": bool(u["anahtar"] and u["anahtar"] in motor)} for u in cfg["maliyet_urunleri"]]
    eslenen = {u["anahtar"] for u in satir if u["motorda"]}
    return {"satirlar": satir, "eksik": [u["urun"] for u in satir if not u["motorda"]],
            "motorda_talimat_disi": sorted(motor - eslenen), "motor_urun_sayisi": len(motor)}


def maliyet_kalemleri(cfg: dict) -> list[dict]:
    return [{"alan": s["alan"], "karsilik": s["karsilik"]} for s in cfg["maliyet_standardi"]]


def hayvancilik_denetimi(cfg: dict) -> list[dict]:
    return [{**g, "var": callable(getattr(hayvancilik_hesap, g["fonksiyon"], None))} for g in cfg["hayvancilik_gostergeleri"]]


def pilot_denetimi(cfg: dict) -> list[dict]:
    sorular = {s["id"] for s in _json("arastirma_sorulari")["sorular"]}
    return [{**p, "durum": "soru tanımlı" if p["soru_id"] in sorular else
             ("soru bulunamadı" if p["soru_id"] else "soru tanımı bekliyor")} for p in cfg["pilot_arastirmalar"]]


def denetle(arsiv: str | None = None) -> dict:
    cfg = json.loads(YAPILANDIRMA.read_text(encoding="utf-8"))
    hedef = _json("kuresel_1000")
    kayitlar = _json("global_sources")
    durum = envanter.sunucu_durumu(None, arsiv)
    alan_b, ad_b = envanter.besleme(arsiv)
    sayim = envanter.say(hedef, kayitlar, envanter.yapilandirma_ogeleri(), durum, alan_b, ad_b, sunucu_bilgisi=bool(arsiv))
    kategoriler = {a["id"]: {**{k: sayim["kategoriler"][a["id"]][k] for k in
                                ("hedef", "listede", "okunuyor", "kayitli_okunamiyor", "yalniz_yapilandirma", "eksik", "besliyor")},
                             "ad": a["ad"], "v7_hedef": a["hedef"], "son_bildirilen": a["son_bildirilen"]}
                   for a in cfg["alanlar"]}
    sonuc = {
        "sunucu_bilgisi": bool(arsiv),
        "kategoriler": kategoriler,
        "talimat_kaynaklari": kaynak_durumu(cfg, sayim, kayitlar, _json("turkiye_250")),
        "dergiler": dergi_durumu(cfg, sayim),
        "kanit_sorunlari": kanit_denetimi(cfg),
        "kesin_oneri_alt_siniri": cfg["kesin_oneri_alt_siniri"],
        "standartlar": standart_denetimi(cfg),
        "urunler": urun_denetimi(cfg),
        "maliyet_standardi": maliyet_kalemleri(cfg),
        "hayvancilik": hayvancilik_denetimi(cfg),
        "senaryolar": {"talimat": cfg["teknoloji_senaryolari"], "motor": list(agtech.V7_SCENARIOS),
                       "uyumlu": cfg["teknoloji_senaryolari"] == list(agtech.V7_SCENARIOS)},
        "pilotlar": pilot_denetimi(cfg),
        "program": cfg["derin_arastirma_programi"],
        "basari_gostergeleri": cfg["basari_gostergeleri"],
    }
    sonuc["kalan_eksikler"] = kalan_eksikler(sonuc)
    return sonuc


def kalan_eksikler(s: dict) -> list[str]:
    out = []
    for alan, v in s["kategoriler"].items():
        if v["okunuyor"] < v["v7_hedef"]:
            out.append(f"{v['ad']}: okunan {v['okunuyor']} / hedef {v['v7_hedef']} (listede {v['listede']}, besleyen {v['besliyor']})")
    for alan, v in s["talimat_kaynaklari"].items():
        yok = [r["ad"] for r in v["satirlar"] if r["durum"] in ("eksik", "yalniz_yapilandirma")]
        if yok:
            out.append(f"{s['kategoriler'][alan]['ad']}: talimattaki {len(yok)} kaynağın okuyucusu yok: " + ", ".join(yok))
    if s["dergiler"]["eksik"]:
        out.append("Talimat dergileri dergi ağında yok: " + ", ".join(s["dergiler"]["eksik"]))
    out += [f"Kanıt eşlemesi: {x}" for x in s["kanit_sorunlari"]]
    out += [f"Teknoloji standardı alanı yok: {x['alan']}" for x in s["standartlar"]["teknoloji"] if not x["var"]]
    out += [f"Patent standardı alanı yok: {x['alan']}" for x in s["standartlar"]["patent"] if not x["var"]]
    if s["urunler"]["eksik"]:
        out.append("Maliyet motorunda olmayan talimat ürünleri: " + ", ".join(s["urunler"]["eksik"])
                   + ". Altyapı hazır: anahtar ve AGROVOC terimi tanımlı (scripts/agrovoc_build.py), sunucu app.v7_dogrulama ile "
                   "kavramı haftalık ölçer; kavram dosyası yeniden üretilince motor ürünü tanır. Hesap için il bazında kaynaklı "
                   "kullanım miktarı (gübre, tohum, mazot, ilaç, işçilik, sulama) gerekli; kaynaksız miktar girilmez.")
    kalem = [x["alan"] for x in s["maliyet_standardi"] if not x["karsilik"]]
    if kalem:
        out.append("Maliyet motorunda ayrı bileşeni olmayan kalemler: " + ", ".join(kalem))
    out += [f"Hayvancılık göstergesi fonksiyonu yok: {g['gosterge']}" for g in s["hayvancilik"] if not g["var"]]
    if not s["senaryolar"]["uyumlu"]:
        out.append("Teknoloji senaryoları motorla uyumsuz")
    bekleyen = [str(p["no"]) for p in s["pilotlar"] if p["durum"] != "soru tanımlı"]
    if bekleyen:
        out.append("Araştırma sorusu tanımlanmamış pilotlar: " + ", ".join(bekleyen))
    out.append("Derin araştırma programı sunucu döngüsüne (scripts/server/cycle.sh, app.derin_arastirma) bağlandı; sunucuya dağıtım editör onayı ve süren döngünün bitişini bekler.")
    out.append("Patent kanalları (EPO OPS, Lens, USPTO ODP, PATENTSCOPE): okuyucu app.patent_kanallari hazır ve sunucu döngüsünde; "
               "kullanım koşulları editörce doğrulanıp anahtar sunucuya konana kadar kanallar kapalı (config/patent_kanallari.json). "
               "USPTO ve PATENTSCOPE için API adresi ve ayrıştırıcı koşul doğrulamasından sonra eklenir.")
    return out


def _tablo(basliklar, satirlar):
    out = ["| " + " | ".join(basliklar) + " |", "|" + "---|" * len(basliklar)]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in satirlar]
    return out


def md(s: dict) -> str:
    L = ["# AgroEngine V7 denetimi", "",
         "Bu belge `scripts/v7_denetim.py` ile üretilir; elle düzenlenmez. Eşleme: `config/v7_gelistirme.json`.",
         "Okuma ve besleme " + ("arşivdeki son sunucu turundan" if s["sunucu_bilgisi"] else
                                "sunucu bilgisi olmadan (kayıtta etkin kaynak okunuyor sayıldı, besleme sayılmadı)") + " ölçüldü.", "",
         "## 1. Dört alanın kaynak sayıları (Küresel 1000 kategorileri)", "",
         "Kayıtlı kaynak (listede) ile gerçekten okunan ve bilgi hazinesini besleyen kaynak ayrı sayılır.", ""]
    L += _tablo(["Alan", "Son bildirilen", "V7 hedefi", "Listede", "Okunuyor", "Kayıtlı, okunamıyor", "Yalnız yapılandırma", "Eksik", "Hazineyi besliyor"],
                [[v["ad"], v["son_bildirilen"], v["v7_hedef"], v["listede"], v["okunuyor"], v["kayitli_okunamiyor"],
                  v["yalniz_yapilandirma"], v["eksik"], v["besliyor"]] for v in s["kategoriler"].values()])
    t = s["kategoriler"].values()
    L += ["", f"Toplam: son bildirilen {sum(v['son_bildirilen'] for v in t)}, V7 hedefi {sum(v['v7_hedef'] for v in t)}, "
              f"okunan {sum(v['okunuyor'] for v in t)}, besleyen {sum(v['besliyor'] for v in t)}.", "",
          "## 2. Talimatta adı geçen kaynaklar", "",
          "Başka kategoride (üniversite, araştırma enstitüsü, haber) zaten kayıtlı kaynak yeniden açılmaz; bulunduğu kategoride sayılır.", ""]
    L += _tablo(["Alan", "Talimat", "Başka kategoride", "Okunuyor", "Okunamıyor", "Yalnız yapılandırma", "Eksik", "Besliyor"],
                [[s["kategoriler"][a]["ad"], v["talimat"], v["baska_kategoride"], v["okunuyor"], v["kayitli_okunamiyor"],
                  v["yalniz_yapilandirma"], v["eksik"], v["besliyor"]] for a, v in s["talimat_kaynaklari"].items()])
    for a, v in s["talimat_kaynaklari"].items():
        L += ["", f"### {s['kategoriler'][a]['ad']}", ""]
        L += _tablo(["Kaynak", "Yer", "Kategori", "Durum", "Besliyor"],
                    [[r["ad"], r["yer"], r["kategori"] or "—", r["durum"], "evet" if r["besliyor"] else "—"] for r in v["satirlar"]])
    d = s["dergiler"]
    L += ["", f"Talimattaki hayvancılık dergileri: {d['talimat']}; dergi ağında {d['agda']}"
              + (f"; ağda olmayan: {', '.join(d['eksik'])}." if d["eksik"] else " (mükerrer kayıt açılmadı)."), "",
          "## 3. Kanıt düzeyi eşlemesi (V7 B0-B5 → mevcut sınıflandırma)", "",
          f"Yeni sınıflandırma açılmadı. Kesin öneri için en az {s['kesin_oneri_alt_siniri']} gerekir.", ""]
    cfg = json.loads(YAPILANDIRMA.read_text(encoding="utf-8"))
    L += _tablo(["V7", "Tanım", "Mevcut bilim düzeyi", "Doğrulama durumu", "Karşılık"],
                [[k["v7"], k["tanim"], ", ".join(k["bilim"]) or "—", ", ".join(k["dogrulama"]) or "—", k["karsilik"]]
                 for k in cfg["kanit_eslemesi"]])
    L += ["", "Eşleme sorunu: " + ("; ".join(s["kanit_sorunlari"]) if s["kanit_sorunlari"] else "yok (her mevcut bilim düzeyi tek V7 düzeyine bağlı)."),
          "", "## 4. Teknoloji alanları ve kayıt standardı", "",
          f"Teknoloji alanı sayısı: {s['standartlar']['alan_sayisi']} (V7 ile 36-39 eklendi).", ""]
    L += _tablo(["V7 konusu", "Mevcut alan(lar)"], [[k["konu"], ", ".join(k["alanlar"])] for k in s["standartlar"]["konular"]])
    L += [""] + _tablo(["Standart alanı", "Kayıt alanı", "Var"],
                       [[x["alan"], f"`{x['karsilik']}`", "evet" if x["var"] else "YOK"] for x in s["standartlar"]["teknoloji"]])
    L += ["", "Teknoloji senaryoları (`app.agtech.v7_scenarios`): " + ", ".join(s["senaryolar"]["motor"])
          + ("" if s["senaryolar"]["uyumlu"] else " — UYUMSUZ") + ". Kanıtlanmış (bağımsız saha) ve varsayımsal tasarruf ayrı listelenir.",
          "", "## 5. Patent kayıt standardı", "",
          "Sınıflar: " + ", ".join(f"{k}{'' if v else ' (tanımsız)'}" for k, v in s["standartlar"]["patent_siniflari"].items())
          + ". Geniş sınıflar (G06V, G01N, G05D, B25J) yalnız tarım sözcüğüyle birlikte sayılır; aile tekrarları tek sayılır.", ""]
    L += _tablo(["Standart alanı", "Kayıt alanı", "Var"],
                [[x["alan"], f"`{x['karsilik']}`", "evet" if x["var"] else "YOK"] for x in s["standartlar"]["patent"]])
    u = s["urunler"]
    L += ["", "## 6. Ürün bazlı maliyet listesi (23 ürün) ve maliyet motoru", "",
          f"Maliyet motorunda {u['motor_urun_sayisi']} ürün anahtarı var. Mevcut kayıtlar silinmedi.", ""]
    L += _tablo(["Talimat ürünü", "Motor anahtarı", "Durum", "Not"],
                [[r["urun"], r["anahtar"] or "—", "motorda" if r["motorda"] else "EKSİK", r.get("not", "")] for r in u["satirlar"]])
    L += ["", "Motorda olup talimat listesinde olmayan ürünler (korunur): " + ", ".join(u["motorda_talimat_disi"]) + ".",
          "", "## 7. Üretim maliyeti kayıt standardı", "",
          "Kârlılık ve başabaş: maliyet motorunun `karlilik` fonksiyonu (gelir, brüt/net kâr, birim maliyet, başabaş fiyatı ve verimi; "
          "destekli ve desteksiz ayrı; karışık yıl ya da endeksli fiyatta 'hesaplanmış senaryo'). Girdi miktarı olmadan tam maliyet yoktur.", ""]
    L += _tablo(["Kalem", "Karşılık"], [[x["alan"], x["karsilik"] or "YOK"] for x in s["maliyet_standardi"]])
    L += ["", "## 8. Hayvancılık ekonomik performans göstergeleri", ""]
    L += _tablo(["Gösterge", "Fonksiyon (`app.hayvancilik_hesap`)", "Var"],
                [[g["gosterge"], f"`{g['fonksiyon']}`", "evet" if g["var"] else "YOK"] for g in s["hayvancilik"]])
    L += ["", "## 9. Öncelikli pilot araştırmalar", ""]
    L += _tablo(["No", "Başlık", "Soru (`config/arastirma_sorulari.json`)", "Durum", "Not"],
                [[p["no"], p["baslik"], p["soru_id"] or "—", p["durum"], p.get("not", "")] for p in s["pilotlar"]])
    L += ["", "## 10. Derin araştırma programı", ""]
    L += _tablo(["Gün", "Görev"], [[g, v] for g, v in s["program"].items() if g != "not"])
    L += ["", s["program"]["not"], "", "## 11. Kalan eksikler", ""]
    L += [f"- {x}" for x in s["kalan_eksikler"]]
    L += ["", "## 12. Haftalık başarı göstergeleri", "", "Haftalık raporda izlenecek göstergeler: "
          + "; ".join(s["basari_gostergeleri"]) + ".", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--arsiv", help="data dalındaki archive/research.duckdb (salt okunur)")
    ap.add_argument("--md", help="Markdown çıktı yolu")
    ap.add_argument("--json", help="JSON çıktı yolu")
    a = ap.parse_args(argv)
    s = denetle(a.arsiv)
    if a.md:
        Path(a.md).write_text(md(s), encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"kategoriler": s["kategoriler"], "kalan_eksik": len(s["kalan_eksikler"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
