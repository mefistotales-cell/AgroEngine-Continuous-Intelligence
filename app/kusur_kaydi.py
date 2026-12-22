"""Kusur ve doğrulama hazinesi (V4 §18): yeni veritabanı yok, research.duckdb içinde ekleme-yalnız `defect_log`.

İki kaynak:
- Editör kaydı: `config/kusurlar.json` (V4 §18'in 19 alanı). Değişiklik yalnız PR ile yapılır; şema, düzeltme PR'ı,
  regresyon testi, geçen yeniden doğrulama, editör onayı ve kapanış tarihi olmadan "kapandı" durumunu kabul etmez.
- Sistemin kendi tespiti: `run_ledger` her çalışmada deterministik kurallarla kusur ADAYI yazar (`adaylar`), motor bekçisi
  (app/motor_bekcisi.py) döngünün sonunda motorların kusurunu yazar. Aday kod, yapılandırma ya da doğrulanmış bilgi
  değiştirmez; editör onaylarsa `config/kusurlar.json`'a PR ile alınır.

Geçmiş korunur: bir kaydın içeriği değiştiğinde yeni sürüm satırı eklenir, eski satırlar silinmez ya da güncellenmez.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

V2_KATMAN = "Veri temizleme ve doğrulama"  # motor envanteri (V2 §12) katmanı
PATH = Path(__file__).resolve().parents[1] / "config" / "kusurlar.json"
DDL = ("CREATE TABLE IF NOT EXISTS defect_log (kimlik VARCHAR, surum INTEGER, kaynak VARCHAR, kayit JSON, ozet VARCHAR, "
       "kaydedildi TIMESTAMP, PRIMARY KEY(kimlik, surum))")
ACIK = ("açık", "düzeltiliyor", "doğrulama bekliyor", "tekrarladı")
# Aday kuralları (V4 §19 önceliği). Eşikler mevcut panel ve hedeflerden gelir: kaynak hedefi %95 (V3 §3), kuyruk sınırı 48 sa.
KAYNAK_HEDEF = 0.95
BOS_CAGRI_ESIK = 5


def load(path=PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _ozet(kayit):
    return hashlib.sha256(json.dumps(kayit, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def adaylar(summary):
    """Çalışma özetinden kusur adayları (deterministik; tahmin yok). Dönen: [{kimlik, kural, konu, oncelik, kanit}]."""
    out = []
    for prov, s in sorted((summary.get("model_usage") or {}).items()):
        if not isinstance(s, dict):
            continue
        ok, failed = int(s.get("ok") or 0), int(s.get("failed") or 0)
        if ok == 0 and failed >= BOS_CAGRI_ESIK:
            out.append({"kimlik": f"A-bos-cagri-{prov}", "kural": "başarısız sağlayıcı çağrısı", "konu": prov, "oncelik": "P2",
                        "kanit": f"bu çalışmada {failed} çağrı, 0 başarılı"})
    reg, ok_src = summary.get("sources_registered") or 0, summary.get("sources_ok") or 0
    if reg and ok_src / reg < KAYNAK_HEDEF:
        out.append({"kimlik": "A-kaynak-kapsami", "kural": "kaynak erişimi hedefin altında", "konu": "source_intake",
                    "oncelik": "P2", "kanit": f"{ok_src}/{reg} kaynak çalıştı (hedef %{KAYNAK_HEDEF * 100:.0f}); "
                                              f"nedenler: {json.dumps(summary.get('failure_kinds') or {}, ensure_ascii=False)}"})
    q = summary.get("analysis_queue") or {}
    if (q.get("stale_pending") or 0) > 0:
        out.append({"kimlik": "A-kuyruk-bekleme", "kural": "analiz kuyruğunda 48 saati aşan görev", "konu": "analysis_queue",
                    "oncelik": "P2", "kanit": f"{q['stale_pending']} görev bekliyor"})
    contract = summary.get("evidence_contract") or {}
    for table, t in sorted((contract.get("tables") or {}).items()):
        if t.get("total") and t.get("compliant", 0) < t["total"]:
            out.append({"kimlik": f"A-kanit-sozlesmesi-{table}", "kural": "kanıt sözleşmesine uymayan kayıt", "konu": table,
                        "oncelik": "P2", "kanit": f"{t['total'] - t['compliant']}/{t['total']} kayıt uymuyor"})
    return out


def _son(db, kimlik):
    return db.execute("SELECT surum, ozet FROM defect_log WHERE kimlik=? ORDER BY surum DESC LIMIT 1", [kimlik]).fetchone()


def _ekle(db, kimlik, kaynak, kayit, simdi):
    ozet = _ozet(kayit)
    son = _son(db, kimlik)
    if son and son[1] == ozet:
        return False
    db.execute("INSERT INTO defect_log VALUES (?, ?, ?, ?, ?, ?)",
               [kimlik, (son[0] + 1) if son else 1, kaynak, json.dumps(kayit, ensure_ascii=False), ozet, simdi])
    return True


def gecmis(db, kaynak):
    """{kimlik: [(zaman, durum), ...]} eskiden yeniye: kusur ne zaman açıldı, düzeldi mi, yeniden mi oluştu."""
    db.execute(DDL)
    out = {}
    for kimlik, zaman, kayit in db.execute("SELECT kimlik, kaydedildi, kayit FROM defect_log WHERE kaynak=? ORDER BY kimlik, surum",
                                           [kaynak]).fetchall():
        out.setdefault(kimlik, []).append((zaman, json.loads(kayit).get("durum")))
    return out


def otomatik_yaz(db, bulunan, kaynak="otomatik", simdi=None):
    """Bir denetçinin bu çalışmadaki bulgularını yazar; aynı denetçinin artık görmediği kayıt silinmez, "artık gözlenmiyor"
    durumuyla yeni sürüm alır (kapanış değildir). Değişmeyen kayıt yeni sürüm almaz: ölçüm sayısı kayda yazılmaz."""
    simdi = simdi or datetime.now(timezone.utc).replace(tzinfo=None)
    db.execute(DDL)
    bulunan = {a["kimlik"]: a for a in bulunan}
    yeni = sum(_ekle(db, k, kaynak, {x: v for x, v in a.items() if x != "kanit"} | {"durum": "gözleniyor"}, simdi) for k, a in bulunan.items())
    duzelen = []
    for kimlik, kayit in db.execute("SELECT kimlik, kayit FROM defect_log d WHERE kaynak=? AND surum = "
                                    "(SELECT max(surum) FROM defect_log e WHERE e.kimlik = d.kimlik) ORDER BY kimlik", [kaynak]).fetchall():
        son = json.loads(kayit)
        if kimlik not in bulunan and son.get("durum") != "artık gözlenmiyor":
            yeni += _ekle(db, kimlik, kaynak, son | {"durum": "artık gözlenmiyor"}, simdi)
            duzelen.append(kimlik)
    return {"yeni_surum": yeni, "duzelen": duzelen}


def esitle(db, summary=None, kusurlar=None, simdi=None):
    """Editör kaydını ve bu çalışmanın adaylarını defect_log'a yazar; yalnız değişen kayıt yeni sürüm alır."""
    simdi = simdi or datetime.now(timezone.utc).replace(tzinfo=None)
    db.execute(DDL)
    kusurlar = load()["kusurlar"] if kusurlar is None else kusurlar
    yeni = sum(_ekle(db, k["kimlik"], "editör", k, simdi) for k in kusurlar)
    bulunan = adaylar(summary or {})
    yeni += otomatik_yaz(db, bulunan, simdi=simdi)["yeni_surum"]
    return {"yeni_surum": yeni, "adaylar": [{"kimlik": a["kimlik"], "oncelik": a["oncelik"], "kanit": a["kanit"]} for a in bulunan]}


def durum(db):
    """Her kaydın son sürümü: öncelik ve duruma göre sayım (panel ve günlük rapor için)."""
    db.execute(DDL)
    rows = db.execute("SELECT kimlik, kaynak, kayit FROM defect_log d WHERE surum = "
                      "(SELECT max(surum) FROM defect_log e WHERE e.kimlik = d.kimlik)").fetchall()
    sayim = {}
    for kimlik, kaynak, kayit in rows:
        k = json.loads(kayit)
        acik = k.get("durum") in ACIK if kaynak == "editör" else k.get("durum") == "gözleniyor"
        anahtar = f"{kaynak}:{k.get('oncelik')}:{'açık' if acik else 'kapalı'}"
        sayim[anahtar] = sayim.get(anahtar, 0) + 1
    return dict(sorted(sayim.items()))


def problems(data):
    """Şema dışı kurallar: kimlik tekil; kapandıysa yeniden doğrulama geçti; düzeltme PR'ı biçimi."""
    out, seen = [], set()
    for k in data.get("kusurlar", []):
        if k["kimlik"] in seen:
            out.append(f"{k['kimlik']}: kimlik tekrar ediyor")
        seen.add(k["kimlik"])
        if k["durum"] == "kapandı" and (k.get("tekrar_durumu") == "tekrarladı"):
            out.append(f"{k['kimlik']}: tekrarlayan kusur kapalı olamaz")
    return out
