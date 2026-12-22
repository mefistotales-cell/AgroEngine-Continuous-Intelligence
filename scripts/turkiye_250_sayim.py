"""Türkiye 250 kaynak bilgi ağı: hedef listesi (config/turkiye_250.json) ile mevcut kayıt ve kanalların sayımı.

Durum elle yazılmaz; şu kaynaklardan hesaplanır:
- config/global_sources.json: hedefin `kayit` adları (source_intake okur, sunucu ve GitHub).
- `kanal`: kayıt dışı sürekli kanallar (app.open_data uyari adımı, app.tuik_sdmx). Borsa bültenleri Çukurova Defteri deposundadır.
- --sunucu archive/server-status.json (data dalı): sunucunun son döngüde okuyamadığı kayıtlar (`server_sources.failed`).

Sınıflar: "kanalda" (en az bir kaydı ya da kanalı var), "sunucuda okunamadı" (kayıtlı ama son döngüde hepsi başarısız),
"eksik" (hiç kaydı yok). Bir kurum, kaç kaydı olursa olsun bir benzersiz kaynaktır (ör. TarımTürk'ün 4 akışı).
Bu sayım erişim sayımıdır; kaynağın bilgi ürettiği ayrıca (source_yield, intake) ölçülür.

Ek hedef (250'ye girmez): config/ziraat_odalari.json, TZOB listesindeki her il ve ilçe ziraat odası (editör isteği,
13 Aralık 2026). Aynı kurallarla sayılır; envanterde il bazında özet olarak ayrı bölümdür.

Kullanım: python scripts/turkiye_250_sayim.py [--sunucu server-status.json] [--md docs/TURKIYE_250_ENVANTER.md]
"""
import argparse
import json
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
KANALLAR = {"mgm", "mgm_zirai", "tuik_sdmx"}


def odalari_yukle(yol=None):
    p = Path(yol or KOK / "config/ziraat_odalari.json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def say_odalar(odalar, kayitlar):
    """Ek hedef: ziraat odaları. → {"toplam": {...}, "iller": {il: {...}}}; bilinmeyen kayıt adı ValueError."""
    iller, toplam = {}, {"hedef": 0, "kanalda": 0, "eksik": 0}
    for o in (odalar or {}).get("odalar", []):
        bilinmeyen = [a for a in o["kayit"] if a not in kayitlar] + [c for c in o["kanal"] if c not in KANALLAR]
        if bilinmeyen:
            raise ValueError(f"{o['ad']}: kayıtta ya da kanallarda yok: {bilinmeyen}")
        durum = "kanalda" if o["kayit"] or o["kanal"] else "eksik"
        r = iller.setdefault(o["il"], {"hedef": 0, "kanalda": 0, "eksik": 0})
        for d in (r, toplam):
            d["hedef"] += 1
            d[durum] += 1
    return {"toplam": toplam, "iller": iller}


def yukle(hedef=None, kayit=None):
    h = json.loads(Path(hedef or KOK / "config/turkiye_250.json").read_text(encoding="utf-8"))
    k = json.loads(Path(kayit or KOK / "config/global_sources.json").read_text(encoding="utf-8"))
    return h, {s["name"]: s for s in k}


def say(hedef, kayitlar, basarisiz=None):
    basarisiz = set(basarisiz or ())
    sonuc, satirlar = {}, []
    for kat in hedef["kategoriler"]:
        sonuc[kat["id"]] = {"ad": kat["ad"], "hedef": kat["hedef"], "listede": 0, "kanalda": 0, "sunucuda_okunamadi": 0, "eksik": 0}
    for s in hedef["kaynaklar"]:
        r = sonuc[s["kategori"]]
        r["listede"] += 1
        bilinmeyen = [a for a in s["kayit"] if a not in kayitlar] + [c for c in s["kanal"] if c not in KANALLAR]
        if bilinmeyen:
            raise ValueError(f"{s['ad']}: kayıtta ya da kanallarda yok: {bilinmeyen}")
        if not s["kayit"] and not s["kanal"]:
            durum = "eksik"
        elif not s["kanal"] and basarisiz and all(a in basarisiz for a in s["kayit"]):
            durum = "sunucuda_okunamadi"
        else:
            durum = "kanalda"
        r[durum] += 1
        satirlar.append({**s, "durum": durum})
    hedefte = {a for s in hedef["kaynaklar"] for a in s["kayit"]}
    disarida = sorted(n for n, v in kayitlar.items() if v.get("region") == "Türkiye" and n not in hedefte)
    toplam = {k: sum(r[k] for r in sonuc.values()) for k in ("hedef", "listede", "kanalda", "sunucuda_okunamadi", "eksik")}
    return {"kategoriler": sonuc, "toplam": toplam, "kaynaklar": satirlar, "hedef_disi_kayitlar": disarida}


DURUM_AD = {"kanalda": "kanalda", "sunucuda_okunamadi": "sunucuda okunamadı", "eksik": "eksik"}


def md(rap, sunucu_zamani=None):
    t = rap["toplam"]
    out = ["# Türkiye 250 kaynak bilgi ağı: envanter (Aşama 1)", "",
           "Bu dosya `scripts/turkiye_250_sayim.py` ile üretilir; elle düzenlenmez. Hedef listesi `config/turkiye_250.json`.",
           "Sunucu durumu: " + (f"data dalı `archive/server-status.json`, {sunucu_zamani}." if sunucu_zamani else "verilmedi."), "",
           f"Hedef **{t['hedef']}**, talimatta adı geçen **{t['listede']}** kurum, kanalı olan **{t['kanalda']}**, "
           f"kayıtlı ama sunucuda okunamayan **{t['sunucuda_okunamadi']}**, kanalı olmayan **{t['eksik']}**. "
           f"Kalan {t['hedef'] - t['listede']} kurum resmî listelerden doğrulanarak seçilecek.", "",
           "| Kategori | Hedef | Listede | Kanalda | Sunucuda okunamadı | Eksik |", "|---|---|---|---|---|---|"]
    for r in rap["kategoriler"].values():
        out.append(f"| {r['ad']} | {r['hedef']} | {r['listede']} | {r['kanalda']} | {r['sunucuda_okunamadi']} | {r['eksik']} |")
    out.append(f"| **Toplam** | {t['hedef']} | {t['listede']} | {t['kanalda']} | {t['sunucuda_okunamadi']} | {t['eksik']} |")
    for kat in rap["kategoriler"]:
        out += ["", f"## {rap['kategoriler'][kat]['ad']}", "", "| Kurum | Durum | Kayıt / kanal |", "|---|---|---|"]
        for s in rap["kaynaklar"]:
            if s["kategori"] == kat:
                out.append(f"| {s['ad']} | {DURUM_AD[s['durum']]} | {', '.join(s['kayit'] + s['kanal']) or '-'} |")
    out += ["", "## Hedef listesi dışındaki Türkiye kayıtları", "",
            "Kayıtta Türkiye bölgesinde olup hedef listesinde karşılığı olmayanlar (sayıma girmez, silinmez):", ""]
    out += [f"- {n}" for n in rap["hedef_disi_kayitlar"]] or ["- yok"]
    oda = rap.get("ziraat_odalari")
    if oda:
        t = oda["toplam"]
        out += ["", "## Ek hedef: il ve ilçe ziraat odaları", "",
                "250'ye girmez. Liste `config/ziraat_odalari.json` (TZOB 'Ziraat Odaları İletişim Bilgileri'; yalnız il ve ilçe).",
                "", f"Hedef **{t['hedef']}** oda, kanalı olan **{t['kanalda']}**, kanalı olmayan **{t['eksik']}**.", "",
                "| İl | Oda | Kanalda | Eksik |", "|---|---|---|---|"]
        for il in sorted(oda["iller"], key=lambda x: x.replace("Ç", "C~").replace("İ", "I~").replace("Ş", "S~")):
            r = oda["iller"][il]
            out.append(f"| {il} | {r['hedef']} | {r['kanalda']} | {r['eksik']} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sunucu", help="data dalındaki archive/server-status.json")
    ap.add_argument("--md", help="Markdown çıktısı")
    a = ap.parse_args(argv)
    hedef, kayitlar = yukle()
    durum = json.loads(Path(a.sunucu).read_text(encoding="utf-8")) if a.sunucu else {}
    rap = say(hedef, kayitlar, (durum.get("server_sources") or {}).get("failed"))
    odalar = odalari_yukle()
    if odalar:
        rap["ziraat_odalari"] = say_odalar(odalar, kayitlar)
    if a.md:
        Path(a.md).write_text(md(rap, durum.get("exported_at")), encoding="utf-8")
    print(json.dumps({"toplam": rap["toplam"], "kategoriler": {k: {x: v[x] for x in ("hedef", "kanalda", "eksik")}
                                                               for k, v in rap["kategoriler"].items()},
                      "ziraat_odalari": (rap.get("ziraat_odalari") or {}).get("toplam")}, ensure_ascii=False))
    return rap


if __name__ == "__main__":
    main()
