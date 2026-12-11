"""NASA POWER günlük nokta verisinden nokta × ay özeti → `datasets/iklim/nasa_power_nokta_aylik.csv.gz`.

Girdi: `veri-nasa-power` Release ekindeki `nasa_power_gunluk_*.csv.gz` ve `nasa_power_manifest.json`
(`scripts/nasa_power_indir.py` çıktısı). Ağa çıkmaz. Günlük ham dosya (53 MB) depoya konmaz; özet ve künye konur.

Kurallar:
- Veri model ve uydu türevidir (MERRA-2, CERES), ölçüm değildir: `kaynak_turu = model_yeniden_analiz_turevi`.
- Bir değişkenin ayın herhangi bir gününde değeri yoksa o ayın o değişken özeti boş kalır (eksik gün tahmin edilmez;
  ışınım 1981–1983'te büyük ölçüde boştur).
- `don_gunu`: T2M_MIN < 0 °C olan gün sayısı (suyun donma noktası; ürüne özgü zarar eşiği değildir).
- `thi_gunluk_ort_*`: günlük ortalama sıcaklık (T2M) ve günlük ortalama bağıl nemle (RH2M) NRC (1971) THI
  (`app.iklim_thi.thi`). Öğle THI'si değildir, ondan düşük kalır; stres eşiği ve sınıfı yazılmaz.
- İl noktası ilin ağırlık merkezidir (dağlık illerde ovayı temsil etmeyebilir); istasyon noktası NOAA GHCN
  istasyonunun konumudur, değer yine NASA POWER modelidir.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

from app.iklim_thi import thi

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "datasets" / "iklim" / "nasa_power_nokta_aylik.csv.gz"
NOKTA = ("nokta_turu", "nokta_id", "ad", "il", "enlem", "boylam", "power_rakim_m")
SUTUNLAR = list(NOKTA) + ["yil", "ay", "gun", "t2m_ort", "t2m_max_ort", "t2m_min_ort", "t2m_min_en_dusuk",
                          "t2m_max_en_yuksek", "don_gunu", "t2mdew_ort", "rh2m_ort", "ws2m_ort", "isinim_mj_ort",
                          "yagis_mm_top", "thi_gunluk_ort_ort", "thi_gunluk_ort_max", "kaynak_turu"]
DEGISKEN = ("T2M", "T2M_MAX", "T2M_MIN", "T2MDEW", "RH2M", "WS2M", "ALLSKY_SFC_SW_DWN", "PRECTOTCORR")


def _f(x):
    x = (x or "").strip()
    if not x:
        return None
    v = float(x)
    return None if v <= -999 else v  # NASA POWER eksik değer işareti


def _ozet(gunler):
    n = len(gunler)
    tam = {k: [g[k] for g in gunler] for k in DEGISKEN}
    tam = {k: v for k, v in tam.items() if all(x is not None for x in v)}  # eksik günlü değişken boş kalır

    def ort(k):
        return round(sum(tam[k]) / n, 2) if k in tam else ""
    thi_g = [thi(t, rh) for t, rh in zip(tam["T2M"], tam["RH2M"])] if "T2M" in tam and "RH2M" in tam else []
    return {"gun": n, "t2m_ort": ort("T2M"), "t2m_max_ort": ort("T2M_MAX"), "t2m_min_ort": ort("T2M_MIN"),
            "t2m_min_en_dusuk": min(tam["T2M_MIN"]) if "T2M_MIN" in tam else "",
            "t2m_max_en_yuksek": max(tam["T2M_MAX"]) if "T2M_MAX" in tam else "",
            "don_gunu": sum(1 for x in tam["T2M_MIN"] if x < 0) if "T2M_MIN" in tam else "",
            "t2mdew_ort": ort("T2MDEW"), "rh2m_ort": ort("RH2M"), "ws2m_ort": ort("WS2M"),
            "isinim_mj_ort": ort("ALLSKY_SFC_SW_DWN"),
            "yagis_mm_top": round(sum(tam["PRECTOTCORR"]), 2) if "PRECTOTCORR" in tam else "",
            "thi_gunluk_ort_ort": round(sum(thi_g) / n, 2) if thi_g else "",
            "thi_gunluk_ort_max": round(max(thi_g), 2) if thi_g else "",
            "kaynak_turu": "model_yeniden_analiz_turevi"}


def ozetle(gunluk_yolu):
    grup = {}
    with gzip.open(gunluk_yolu, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            anahtar = tuple(r[k] for k in NOKTA) + (int(r["tarih"][:4]), int(r["tarih"][5:7]))
            grup.setdefault(anahtar, {})
            if r["tarih"] in grup[anahtar]:
                raise SystemExit(f"mükerrer gün {r['nokta_id']} {r['tarih']}")
            grup[anahtar][r["tarih"]] = {k: _f(r[k]) for k in DEGISKEN}
    satirlar = []
    for anahtar in sorted(grup, key=lambda a: (a[1], a[-2], a[-1])):
        d = dict(zip(NOKTA + ("yil", "ay"), anahtar))
        d.update(_ozet(list(grup[anahtar].values())))
        satirlar.append(d)
    return satirlar


def yaz(satirlar, kunye, out=OUT):
    out.parent.mkdir(parents=True, exist_ok=True)
    tampon = io.StringIO()
    w = csv.DictWriter(tampon, fieldnames=SUTUNLAR, lineterminator="\n")
    w.writeheader()
    w.writerows(satirlar)
    with gzip.GzipFile(out, "wb", mtime=0) as g:  # mtime=0: aynı girdi aynı bayt
        g.write(tampon.getvalue().encode("utf-8"))
    out.with_name("nasa_power_nokta_aylik_manifest.json").write_text(
        json.dumps(kunye, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def kunye_olustur(satirlar, gunluk_yolu, manifest):
    sha = hashlib.sha256(Path(gunluk_yolu).read_bytes()).hexdigest()
    if manifest.get("sha256") and manifest["sha256"] != sha:
        raise SystemExit(f"SHA-256 uyuşmuyor: {sha} ≠ {manifest['sha256']}")
    yillar = sorted({r["yil"] for r in satirlar})
    return {"kaynak": manifest.get("kaynak"), "api": manifest.get("api"), "atif": manifest.get("atif"),
            "kaynak_dosya": manifest.get("dosya"), "kaynak_sha256": sha, "indirme_zamani": manifest.get("indirme_zamani"),
            "release_eki": "veri-nasa-power", "donem": [yillar[0], yillar[-1]] if yillar else None,
            "nokta": len({r["nokta_id"] for r in satirlar}), "satir": len(satirlar),
            "kaynak_turu": "model_yeniden_analiz_turevi",
            "not": "Model ve uydu türevi, ölçüm değil. Eksik günü olan değişkenin o ay özeti boş. don_gunu: T2M_MIN < 0 °C "
                   "(ürün zarar eşiği değil). THI günlük ortalama T ve RH ile (öğle THI'si değil); eşik yazılmaz.",
            "editor_karari": "docs/IKLIM_KATMANI.md NASA POWER robots /api/ satırı hâlâ 'editör onayı bekliyor' diyor; "
                             "indirme #303 birleştirildikten sonra iş akışıyla yapıldı. Belge güncellemesi editörde.",
            "publish_enabled": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--gunluk", required=True, help="nasa_power_gunluk_*.csv.gz (veri-nasa-power Release eki)")
    p.add_argument("--manifest", required=True, help="nasa_power_manifest.json")
    p.add_argument("--out", default=str(OUT))
    a = p.parse_args(argv)
    man = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    s = ozetle(a.gunluk)
    yaz(s, kunye_olustur(s, a.gunluk, man), Path(a.out))
    print(f"{len(s)} nokta-ay satırı → {a.out}")


if __name__ == "__main__":
    main()
