"""Kayıpsız çalışma kaydı: her sunucu çalışmasının kaydı, hazineye yazıldığı görülene kadar sunucuda bekler.

Kök neden (22 Aralık 2026 otonomi incelemesi): sunucu paketi yalnız son 6 çalışmayı taşıyordu. Aktarma (`server-sync.yml`) 8 saatten
uzun durunca aradaki çalışmaların kaydı, Türkiye karşılığı adayları ve arama motoru ölçümü hazineye hiç ulaşmıyordu.

Düzen, giden kutusununkiyle aynıdır (app/toplama_paketi.py). Kayıt `<state>/calisma-kaydi/<ts>.json` dosyasında durur; ancak `data`
dalından inen hazinenin `server_runs` tablosunda aynı `ts` görülünce silinir. Hazine okunamıyorsa hiçbir kayıt silinmez. Yeniden
gönderilen çalışma hazinede çoğalmaz (`ts` birincil anahtar).

- Kayıt, çalışma klasörü silinmeden döngünün sonunda alınır; klasörü çoktan silinmiş eski çalışma `uptime.log` satırından kurulur
  (adım listesi boş kalır, uydurulmaz).
- Yarıda kesilen çalışma `uptime.log`'a yazılamaz; kendisinden sonra biten bir çalışma varsa `yarida_kesildi` olarak kaydedilir.
- Doğrulamadan geçmeyen arama sonucu kaydı kilitlemez: çalışmanın kendisi kalır, sorun `kayit_sorunu` alanına yazılır.

Yapay zekâ ve yayın yok; hazineye yazmaz.
"""
import json
import os
import re
from pathlib import Path

from app.consistency import open_archive_db

V2_KATMAN = "Ortak bilgi hazinesi"
KLASOR = "calisma-kaydi"
BUTCE = 20_000_000  # bir pakette bekleyen kayıtların toplam JSON boyutu; sığmayan sonraki pakete kalır
YARIM = "yarida_kesildi"
TS = re.compile(r"\d{8}T\d{6}Z")


def nabizlar(state) -> list[dict]:
    """`uptime.log` içindeki bütün çalışmalar (eskiden yeniye); bozuk satır atlanır, aynı `ts` bir kez alınır."""
    try:
        satirlar = (Path(state) / "uptime.log").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    out = {}
    for s in satirlar:
        try:
            b = json.loads(s)
        except ValueError:
            continue
        if isinstance(b, dict) and TS.fullmatch(str(b.get("ts", ""))):
            out[b["ts"]] = b
    return [out[t] for t in sorted(out)]


def hazinedekiler(arsiv) -> set[str] | None:
    """Hazineye ulaşmış çalışmalar. Hazine okunamıyorsa None: ulaşıp ulaşmadığı bilinmiyor demektir."""
    if not arsiv or not Path(arsiv).exists():
        return None
    try:
        with open_archive_db(str(arsiv), read_only=True) as db:
            if "server_runs" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
                return None
            return {r[0] for r in db.execute("SELECT ts FROM server_runs").fetchall()}
    except Exception as h:  # noqa: BLE001 — okunamayan hazine onay sayılmaz
        print(f"CALISMA_KAYDI hazine okunamadı, kayıt silinmedi: {type(h).__name__}: {str(h)[:160]}")
        return None


def _yaz(yol: Path, kayit: dict):
    yol.parent.mkdir(parents=True, exist_ok=True)
    gecici = yol.with_suffix(".tmp")
    gecici.write_text(json.dumps(kayit, ensure_ascii=False), encoding="utf-8")
    os.replace(gecici, yol)


def _oku(yol: Path) -> dict | None:
    try:
        k = json.loads(yol.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return k if isinstance(k, dict) and k.get("ts") == yol.stem else None


def _saglam(kayit: dict, dogrula) -> dict:
    """Bozuk bir arama sonucu bütün paketi geri çevirtir; kayıt beklediği için de bunu her seferinde yapardı."""
    if kayit.get("status") not in ("ok", "degraded"):
        kayit = {**kayit, "status": "degraded", "kayit_sorunu": f"bilinmeyen durum: {str(kayit.get('status'))[:40]}"}
    try:
        dogrula(kayit)
        return kayit
    except (ValueError, TypeError, KeyError, AttributeError) as h:
        return {**kayit, "turkey_search": None, "kayit_sorunu": f"arama sonucu geçersiz: {str(h)[:120]}"}


def bekleyenler(state, arsiv, kayit_al, dogrula, son: int, surum=None, kaynaklar=None) -> tuple[list[dict], dict]:
    """(pakete girecek çalışmalar, özet). Hazineye ulaşmamış her çalışma ve durum özeti için son `son` çalışma pakete girer.

    `kayit_al(klasör, nabız)` çalışma kaydını kurar, `dogrula(kayıt)` geçersizse hata verir (app/server_sync.py)."""
    state = Path(state)
    d = state / KLASOR
    nabiz = nabizlar(state)
    son_ts = nabiz[-1]["ts"] if nabiz else None
    tamam = {b["ts"] for b in nabiz}
    # Yarıda kesilen: klasörü var, günlük satırı yok ve sonrasında biten bir çalışma var. Süren çalışma buna girmez.
    yarim = [{"ts": p.name, "status": "degraded", "failed": YARIM, "news_items": None, "run": str(p)}
             for p in (state / "runs").glob("*") if p.is_dir() and TS.fullmatch(p.name) and p.name not in tamam and son_ts and p.name < son_ts]
    hepsi = sorted([*nabiz, *yarim], key=lambda b: b["ts"])
    ulasan = hazinedekiler(arsiv)
    yeni = {b["ts"] for b in hepsi[-son:]}
    secilen, toplam, bekleyen, ertelenen, en_eski = [], 0, 0, 0, None
    for b in hepsi:
        ts, yol = b["ts"], d / f"{b['ts']}.json"
        ulasti = ulasan is not None and ts in ulasan
        if ulasti:
            yol.unlink(missing_ok=True)
            if ts not in yeni:
                continue
        if ulasan is None and not yol.exists() and ts not in yeni and not Path(b.get("run") or "").is_dir():
            continue  # hazine okunamadı: eski günlük satırının ulaşıp ulaşmadığı bilinmiyor; okununca bakılır
        kayit = _oku(yol)
        if kayit is None:
            kayit = _saglam(kayit_al(b.get("run") or state / "runs" / ts, b), dogrula)
            # Sürüm ve kaynak ölçüsü yalnız az önce biten çalışma için bilinir; eski kayda bugünkü değer yazılmaz.
            kayit |= {"code_version": surum if ts == son_ts else None, "resources": kaynaklar if ts == son_ts else None}
            if not ulasti:
                _yaz(yol, kayit)
        if not ulasti:
            bekleyen += 1
            en_eski = en_eski or ts
        boy = len(json.dumps(kayit, ensure_ascii=False))
        if ts not in yeni and secilen and toplam + boy > BUTCE:
            ertelenen += 1  # dosyası durur; öndekiler onaylanınca sırası gelir
            continue
        secilen.append(kayit)
        toplam += boy
    return secilen, {"bekleyen": bekleyen, "ertelenen": ertelenen, "en_eski": en_eski, "hazine_okundu": ulasan is not None}
