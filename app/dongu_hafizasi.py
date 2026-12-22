"""Döngü hafızası: sunucunun kendi çalışma kayıtları bir döngüden ötekine kaybolmaz.

Sunucu her döngüye hazinenin data dalındaki taze kopyasıyla başlar. Toplayıcı tabloları giden kutusuyla hazineye döner
(app/toplama_paketi.py, TABLO_TURLERI). Yapay zekâ motorları 21 Aralık 2026'da sunucuya taşındı, tabloları taşınmadı; her
döngü onları sıfırdan başlattı. 22 Aralık 2026 ölçümü:

- `analysis_queue`: iki ardışık döngü aynı 15 yenilik adayını yeniden işledi (9 anahtar için 14 kayıt).
- `model_usage`: günlük yapay zekâ çağrı sınırı günde değil, döngü başına sayıldı.
- `erisim_hafizasi`: bilinen iyi adresle onarım hiç çalışmadı (arşivde 0 satır).
- `source_files`: dosya değişim kaydı güncellenemedi; değişmeyen dosya her döngüde yeniden indirildi.
- `source_yield`, `run_ledger`: sessiz kaynak alarmı ve motor katkısı geçmişsiz kaldı.
- `defect_log`: kusur geçmişi her çalışmada baştan yazıldı (aynı 21 kayıt her seferinde "yeni" sayıldı).

Bu adım arşiv tazelendikten hemen sonra, taban kopyasından önce çalışır: önceki döngünün kayıtları bu döngünün kopyasına
eklenir. Güncellenebilen satırda en yeni sürüm kazanır; kayıt defterlerinde yalnız eksik satır eklenir. Hiçbir satır silinmez.
Doğrusu arşivdeki hâli olan (ARSIVIN) ve her döngüde baştan hesaplanan (HESAPLANAN) tablolar taşınmaz. Listede olmayan yeni tablo varsayılan olarak taşınır ve raporda
`tanimsiz` diye görünür: sonradan eklenen motorun kaydı da kaybolmaz.

Bilgi kayıtlarının doğrusu arşivdedir ama arşive ulaşmaları eşitlemeyi bekler. Giden kutusunda bekleyen paketler (`--state`) bu yüzden döngünün
kopyasına işlenir; böylece bir döngünün topladığı bulguyu sonraki döngü okuyabilir.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.consistency import open_archive_db
from app.toplama_paketi import TABLO_TURLERI, TAZELENEN, bekleyenleri_isle

V2_KATMAN = "Ortak bilgi hazinesi"

# Sunucunun kendi çalışma hafızası. Değer: satır sonradan güncelleniyorsa "en yeni kazanır" sütunu, yoksa None.
SUNUCUNUN = {"analysis_queue": "updated_at", "erisim_hafizasi": "last_try", "model_usage": None, "source_yield": None,
             "run_ledger": None, "defect_log": None, "motor_olcum": None, "ai_cagri": None,
             "bilgi_onarim": None, "bilgi_olcum": None, "bilgi_yargi": None, **TAZELENEN}
# Doğrusu arşivdeki hâli olan tablolar: GitHub'daki birleştirme ve denetim işleri yazar.
ARSIVIN = frozenset({"audit_results", "comparisons", "cross_verifications", "decisions", "feasibility_studies",
                     "intake_sightings", "intake_versions", "kaynak_ortam_basari", "review_queue_listings", "search_engine_runs",
                     "server_packages", "server_runs", "server_source_status", "target_progress", "temizlik_kaydi", "turkey_candidates",
                     "world_candidates"}) | (frozenset(TABLO_TURLERI) - frozenset(SUNUCUNUN))

# Her döngüde sıfırdan hesaplanan özet tabloları (app/hazine_duzen.py, app/motor_bekcisi.py, app/bilgi_bekcisi.py): önceki döngünün satırı
# taşınırsa çift sayılır.
HESAPLANAN = frozenset({"hazine_indeks", "hazine_karantina", "bekci_raporu", "bilgi_raporu"})


def _tablolar(db, veritabani):
    return dict(db.execute("SELECT table_name, sql FROM duckdb_tables() WHERE database_name = ? AND NOT temporary",
                           [veritabani]).fetchall())


def _sutunlar(db, veritabani, tablo):
    return [r[0] for r in db.execute("SELECT column_name FROM duckdb_columns() WHERE database_name = ? AND table_name = ? "
                                     "ORDER BY column_index", [veritabani, tablo]).fetchall()]


def _anahtar(db, veritabani, tablo):
    r = db.execute("SELECT constraint_column_names FROM duckdb_constraints() WHERE database_name = ? AND table_name = ? "
                   "AND constraint_type = 'PRIMARY KEY'", [veritabani, tablo]).fetchone()
    return list(r[0]) if r else []


def _tasi(db, tablo, ddl, bu):
    """Bir tablonun önceki döngüdeki satırlarını bu döngünün kopyasına ekler. → {"yeni": n, "tazelenen": n} ya da None."""
    anahtar = _anahtar(db, "onceki", tablo)
    if not anahtar:
        return None  # anahtarsız tabloda mükerrer satır ayırt edilemez
    if tablo not in _tablolar(db, bu):
        db.execute(ddl)
    hedefte = set(_sutunlar(db, bu, tablo))
    sutun = [c for c in _sutunlar(db, "onceki", tablo) if c in hedefte]
    if not set(anahtar) <= hedefte:
        return None
    liste, kosul = ", ".join(f'"{c}"' for c in sutun), " AND ".join(f'h."{k}" = o."{k}"' for k in anahtar)
    tazelenen, zaman = 0, SUNUCUNUN.get(tablo)
    if zaman and zaman in sutun:
        yaz = ", ".join(f'"{c}" = o."{c}"' for c in sutun if c not in anahtar)
        tazelenen = db.execute(f'UPDATE "{tablo}" AS h SET {yaz} FROM onceki."{tablo}" AS o '
                               f'WHERE {kosul} AND o."{zaman}" > h."{zaman}"').fetchone()[0]
    yeni = db.execute(f'INSERT INTO "{tablo}" ({liste}) SELECT {liste} FROM onceki."{tablo}" AS o '
                      f'WHERE NOT EXISTS (SELECT 1 FROM "{tablo}" AS h WHERE {kosul})').fetchone()[0]
    return {"yeni": yeni, "tazelenen": tazelenen}


def devral(arsiv, oncekiler):
    """Önceki döngülerin veritabanlarından sunucunun hafızasını `arsiv` kopyasına taşır. Okunamayan kaynak atlanır, yazılır."""
    rapor = {"kaynaklar": [], "tablolar": {}, "tanimsiz": [], "anahtarsiz": [], "hatalar": []}
    for yol in dict.fromkeys(str(Path(o).resolve()) for o in oncekiler if o and Path(o).is_file()):
        if yol == str(Path(arsiv).resolve()):
            continue
        with open_archive_db(str(arsiv)) as db:
            bu = db.execute("SELECT current_database()").fetchone()[0]
            try:
                db.execute(f"ATTACH '{yol.replace(chr(39), chr(39) * 2)}' AS onceki (READ_ONLY)")
            except Exception as h:  # yarıda kesilmiş koşunun dosyası: öteki kaynakla sürer
                rapor["hatalar"].append(f"{Path(yol).parent.parent.name}/{Path(yol).name}: {type(h).__name__}: {str(h)[:160]}")
                continue
            db.execute("BEGIN TRANSACTION")
            try:
                sonuc = {}
                for t, ddl in sorted(_tablolar(db, "onceki").items()):
                    if t in ARSIVIN or t in HESAPLANAN:
                        continue
                    r = _tasi(db, t, ddl, bu)
                    if t not in SUNUCUNUN and t not in rapor["tanimsiz"]:
                        rapor["tanimsiz"].append(t)
                    if r is None:
                        rapor["anahtarsiz"].append(t)
                    else:
                        sonuc[t] = r
                db.execute("COMMIT")
            except Exception as h:
                db.execute("ROLLBACK")
                rapor["hatalar"].append(f"{Path(yol).name}: {type(h).__name__}: {str(h)[:200]}")
                continue
            for t, r in sonuc.items():
                toplam = rapor["tablolar"].setdefault(t, {"yeni": 0, "tazelenen": 0})
                for k in r:
                    toplam[k] += r[k]
            rapor["kaynaklar"].append(yol)
    return rapor


def son_kosu(kosular, bu_kosu):
    """Bu koşudan önceki en yeni koşunun veritabanı (döngü yarıda kalsa da yaptığı iş oradadır)."""
    adaylar = sorted((p for p in Path(kosular).glob("*/pilot-output/research.duckdb") if p.parents[1].name != Path(bu_kosu).name),
                     key=lambda p: p.parents[1].name, reverse=True)
    return adaylar[0] if adaylar else None


def main(argv=None):
    p = argparse.ArgumentParser(description="Önceki döngünün sunucu hafızasını bu döngünün kopyasına taşı (silmez)")
    p.add_argument("arsiv")
    p.add_argument("--onceki", help="son tamamlanan döngünün arşivi")
    p.add_argument("--kosular", help="koşu klasörü; en yeni koşunun veritabanı da okunur")
    p.add_argument("--kosu", default="", help="bu koşunun klasörü")
    p.add_argument("--state", help="sunucu klasörü; giden kutusunda bekleyen paketler de işlenir")
    p.add_argument("--rapor")
    a = p.parse_args(argv)
    kaynaklar = [a.onceki, son_kosu(a.kosular, a.kosu) if a.kosular else None]
    rapor = devral(a.arsiv, kaynaklar)
    if a.state:
        rapor["bekleyen_paket"] = bekleyenleri_isle(a.state, a.arsiv)
    if a.rapor:
        Path(a.rapor).write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("DONGU_HAFIZASI " + json.dumps(rapor, ensure_ascii=False))
    if rapor["hatalar"] and not rapor["kaynaklar"]:
        raise SystemExit("önceki döngünün hafızası okunamadı")


if __name__ == "__main__":
    main()
