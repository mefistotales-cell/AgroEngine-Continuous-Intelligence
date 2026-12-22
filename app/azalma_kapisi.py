"""Kayıt azalması kapısı: önceki hazinedeki kaydı taşımayan arşiv `data` dalına yazılmaz.

Neden (22 Aralık 2026 otonomi incelemesi): yazım denetimi yeni arşivin kendi içinde sağlam olduğuna bakıyordu, öncekinden eksik
olup olmadığına bakmıyordu. Motor bekçisi azalmayı görür ama arşiv yazıldıktan sonra (app/motor_bekcisi.py `arsiv_azaldi`).

Çalıştığı yer: `app.hazine_store data-kapisi`; `data` dalına hazine yazan her iş, commit'ten hemen önce bunu çağırır. Önceki arşiv
git HEAD'den okunur. İçeriği değişmeyen tablo atlanır.

Kural: önceki arşivdeki her kaydın anahtarı yenisinde de bulunmalıdır. Satır sayısına bakmak yetmez; 10 kayıt silinip 20 kayıt
eklenince sayı artar. Anahtarı olmayan ya da anahtar sütunu değişen tabloda satır sayısı karşılaştırılır. Azalma üç durumda geçer:

- Temizlik: silinen satır aynı yazımda `temizlik_kaydi` tablosuna gerekçesiyle yazılmıştır (app/hazine_temizligi.py).
- Yeniden kurulan tablo (YENIDEN_KURULAN): başka kayıttan her seferinde hesaplanır; en çok YENIDEN_KURULAN_PAY kadar azalabilir.
- Editör izni: `config/arsiv_azalma_izni.json` (tablo, en çok kaç kayıt, neden, karar, son gün). Süresi geçen izin sayılmaz.

Kapı kapanınca iş durur ve önceki arşiv yerinde kalır. Bekleyen veri kaybolmaz: sunucu paketi onaylanmadığı için giden kutusunda
durur (app/toplama_paketi.py, app/calisma_kaydi.py). Kapı hiçbir dosyayı değiştirmez.
"""
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Veri temizleme ve doğrulama"
IZIN = Path(__file__).resolve().parents[1] / "config" / "arsiv_azalma_izni.json"
TEMIZLIK = "temizlik_kaydi"
YENIDEN_KURULAN = frozenset({
    "research.cross_verifications", "research.decisions", "research.cause_evidence", "research.cause_hypotheses", "research.cause_groups",
    "consistency.consistency_checks", "consistency.consistency_counts", "consistency.consistency_untested_cells",
    "consistency.consistency_untested_reasons", "tuik.regional_statistics"})
YENIDEN_KURULAN_PAY = 0.20
ORNEK = 3


def _git(dizin, *a):
    return subprocess.run(["git", "-C", str(dizin), *a], capture_output=True)


def _duz(manifest):
    return {f"{ad}.{t}": k for ad, v in manifest["veritabanlari"].items() for t, k in v["tablolar"].items()}


def onceki_manifest(hazine):
    """`data` dalındaki (git HEAD) manifest. Git deposu değilse ya da ilk yazımsa None; okunamayan manifest hatadır."""
    hazine = Path(hazine)
    if _git(hazine, "rev-parse", "--verify", "HEAD").returncode or _git(hazine, "cat-file", "-e", "HEAD:./MANIFEST.json").returncode:
        return None
    return json.loads(_git(hazine, "show", "HEAD:./MANIFEST.json").stdout.decode("utf-8"))


def _onceki_dosya(hazine, kayit, hedef):
    r = _git(hazine, "show", "HEAD:./" + kayit["dosya"])
    if r.returncode:
        raise ValueError(f"önceki arşiv okunamadı: {kayit['dosya']}")
    p = Path(hedef) / kayit["dosya"].replace("/", "_")
    p.write_bytes(r.stdout)
    return p


def _oku(p):
    return "read_parquet('" + str(p).replace("'", "''") + "')"


def _anahtar(ddl):
    from app.consistency import connect_archive_db
    from app.hazine_store import anahtarlar, tablolar
    with connect_archive_db(":memory:") as db:
        db.execute(ddl)
        a = anahtarlar(db, tablolar(db)[0][0])
    return a[0] if a else []


def eksilen(db, eski, yeni, eski_kayit, yeni_kayit):
    """(eksilen kayıt sayısı, örnek anahtarlar). Eklenen kayıt eksileni gizlemez."""
    k = _anahtar(eski_kayit["ddl"])
    sutunlar = {r[0] for r in db.execute(f"DESCRIBE SELECT * FROM {_oku(yeni)}").fetchall()}
    if not k or not set(k) <= sutunlar:
        return max(0, eski_kayit["satir"] - yeni_kayit["satir"]), []
    kosul = " AND ".join(f'e."{s}" IS NOT DISTINCT FROM y."{s}"' for s in k)
    govde = f"FROM {_oku(eski)} e ANTI JOIN {_oku(yeni)} y ON {kosul}"
    n = db.execute(f"SELECT count(*) {govde}").fetchone()[0]
    if not n:
        return 0, []
    return n, [[str(x)[:80] for x in r] for r in db.execute(
        "SELECT " + ", ".join(f'e."{s}"' for s in k) + f" {govde} ORDER BY ALL LIMIT {ORNEK}").fetchall()]


def _temizlenen(db, p):
    return dict(db.execute(f"SELECT tablo, sum(satir)::BIGINT FROM {_oku(p)} GROUP BY tablo").fetchall()) if p else {}


def izinler(yol=IZIN, bugun=None):
    """{tablo: izin verilen en çok kayıp}; süresi geçen izin yoktur."""
    if not Path(yol).exists():
        return {}
    bugun = bugun or datetime.now(timezone.utc).date().isoformat()
    out = {}
    for i in json.loads(Path(yol).read_text(encoding="utf-8"))["izinler"]:
        if i["son_gun"] >= bugun:
            out[i["tablo"]] = max(out.get(i["tablo"], 0), i["en_cok"])
    return out


def denetle(hazine, izin=None):
    """{"durum": "ilk_yazim" | "tamam" | "azaldi", "azalan": [...]}. Eksilen her tablo, geçse de neden geçtiğiyle listelenir."""
    from app.consistency import connect_archive_db
    from app.hazine_store import manifest_oku
    hazine = Path(hazine)
    m = onceki_manifest(hazine)
    if m is None:
        return {"durum": "ilk_yazim", "bakilan": 0, "azalan": []}
    eski, yeni = _duz(m), _duz(manifest_oku(hazine))
    izin = izinler() if izin is None else izin
    degisen = [t for t, k in sorted(eski.items()) if yeni.get(t, {}).get("ozet") != k["ozet"]]
    azalan = []
    with tempfile.TemporaryDirectory() as g, connect_archive_db(":memory:") as db:
        temiz = {}
        for ad in {t.split(".")[0] for t in degisen}:
            t = f"{ad}.{TEMIZLIK}"
            once = _temizlenen(db, _onceki_dosya(hazine, eski[t], g) if t in eski else None)
            sonra = _temizlenen(db, hazine / yeni[t]["dosya"] if t in yeni else None)
            temiz |= {f"{ad}.{x}": n - once.get(x, 0) for x, n in sonra.items()}
        for t in degisen:
            e, y = eski[t], yeni.get(t)
            if y is None:
                n, ornek = e["satir"], []
            else:
                p = _onceki_dosya(hazine, e, g)
                n, ornek = eksilen(db, p, hazine / y["dosya"], e, y)
                p.unlink()
            if not n and y is not None:
                continue
            if n <= izin.get(t, -1):
                neden = "editör izni"
            elif y is not None and n <= temiz.get(t, 0):
                neden = "temizlik kaydı"
            elif y is not None and t in YENIDEN_KURULAN and n <= YENIDEN_KURULAN_PAY * e["satir"]:
                neden = "yeniden kurulan tablo"
            else:
                neden = None
            azalan.append({"tablo": t, "eksilen": n, "onceki": e["satir"], "yeni": y["satir"] if y else None, "gecti": neden,
                           "temizlik": temiz.get(t, 0), "ornek": ornek})
    return {"durum": "azaldi" if any(a["gecti"] is None for a in azalan) else "tamam", "bakilan": len(degisen), "azalan": azalan}


def ihlaller(sonuc):
    return [f"tablo={a['tablo']} eksilen={a['eksilen']} onceki={a['onceki']} yeni={'yok' if a['yeni'] is None else a['yeni']} "
            f"temizlik_kaydi={a['temizlik']} ornek={json.dumps(a['ornek'], ensure_ascii=False)} status=KAYIT_AZALDI"
            for a in sonuc["azalan"] if a["gecti"] is None]
