"""Verisi henüz olmayan resmî kaynaklar için DuckDB staging tabloları (`config/staging_tablolari.json`).

Tablolar boş başlar. Satır yalnız `denetle` kurallarından geçerse yüklenir; kurallar uydurma ya da tutarsız
satırı reddeder, düzeltmez. DuckDB yalnız `olustur` ve `yukle` için gerekir (sunucu bağımlılığı).
"""
import json
from pathlib import Path

V2_KATMAN = "Veri temizleme ve doğrulama"  # motor envanteri (V2 §12) katmanı
AYAR = Path(__file__).resolve().parents[1] / "config" / "staging_tablolari.json"
TOLERANS = 0.01  # %1: kaynak tablolardaki yuvarlama


def tablolar(yol=AYAR):
    return {t["ad"]: t for t in json.loads(Path(yol).read_text(encoding="utf-8"))["tablolar"]}


def ddl(tablo):
    sutun = [f'{s["ad"]} {s["tur"]}{" NOT NULL" if s.get("zorunlu") else ""}' for s in tablo["sutunlar"]]
    sutun.append(f'PRIMARY KEY ({", ".join(tablo["anahtar"])})')
    return f'CREATE TABLE IF NOT EXISTS {tablo["ad"]} ({", ".join(sutun)})'


def _yakin(a, b):
    return abs(a - b) <= TOLERANS * max(abs(a), abs(b), 1e-9)


def denetle(tablo, satirlar):
    """Satır sorunları listesi [(sıra, neden)]. Boş liste: hepsi geçti."""
    adlar = {s["ad"] for s in tablo["sutunlar"]}
    zorunlu = [s["ad"] for s in tablo["sutunlar"] if s.get("zorunlu")]
    sayisal = [s["ad"] for s in tablo["sutunlar"] if s["tur"] in ("INTEGER", "BIGINT", "DOUBLE")]
    sorun, anahtarlar = [], set()
    for i, r in enumerate(satirlar):
        fazla = set(r) - adlar
        if fazla:
            sorun.append((i, f"bilinmeyen sütun: {sorted(fazla)}"))
        eksik = [a for a in zorunlu if r.get(a) in (None, "")]
        if eksik:
            sorun.append((i, f"zorunlu boş: {eksik}"))
        anahtar = tuple(r.get(a) for a in tablo["anahtar"])
        if anahtar in anahtarlar:
            sorun.append((i, f"yinelenen anahtar: {anahtar}"))
        anahtarlar.add(anahtar)
        k = tablo["kurallar"]
        if "plaka" in k and r.get("il_kodu") is not None and not 1 <= int(r["il_kodu"]) <= 81:
            sorun.append((i, "il_kodu 1–81 dışında"))
        if "negatif_yok" in k:
            neg = [a for a in sayisal if a not in ("yil",) and isinstance(r.get(a), (int, float)) and r[a] < 0]
            if neg:
                sorun.append((i, f"negatif değer: {neg}"))
        d, s, t = (r.get(a) for a in ("degisen_masraf_tl_da", "sabit_masraf_tl_da", "toplam_masraf_tl_da"))
        if "toplam_masraf" in k and None not in (d, s, t) and not _yakin(d + s, t):
            sorun.append((i, "değişen + sabit masraf toplamı tutmuyor"))
        v, b = r.get("verim_kg_da"), r.get("birim_maliyet_tl_kg")
        if "birim_maliyet" in k and None not in (t, v, b) and v > 0 and not _yakin(t / v, b):
            sorun.append((i, "birim maliyet ≠ toplam masraf / verim"))
        lo, ort, hi = r.get("min_deger"), r.get("ortalama"), r.get("max_deger")
        if "min_ort_max" in k and None not in (lo, ort, hi) and not lo <= ort <= hi:
            sorun.append((i, "min ≤ ortalama ≤ max değil"))
    return sorun


def olustur(con, yol=AYAR):
    for t in tablolar(yol).values():
        con.execute(ddl(t))


def yukle(con, ad, satirlar, yol=AYAR):
    """Kurallardan geçmeyen tek satır bile varsa hiçbir şey yüklenmez."""
    tablo = tablolar(yol)[ad]
    sorun = denetle(tablo, satirlar)
    if sorun:
        raise ValueError(f"{ad}: {len(sorun)} sorun, ilk: {sorun[0]}")
    adlar = [s["ad"] for s in tablo["sutunlar"]]
    con.executemany(f'INSERT INTO {ad} ({", ".join(adlar)}) VALUES ({", ".join("?" * len(adlar))})',
                    [[r.get(a) for a in adlar] for r in satirlar])
    return len(satirlar)
