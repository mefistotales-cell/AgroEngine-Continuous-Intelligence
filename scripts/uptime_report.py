"""Sunucu kesintisiz çalışma raporu (salt okunur): 72 sa ara hedef, 168 sa pilot hedefi.

Kaynak: hazinedeki server_runs tablosu (archive/research.duckdb) ve archive/server-status.json.
Kural: her başarılı döngü kendinden önceki döngü aralığını doğrular; bir bölümün ilk döngüsü bir döngü aralığı
(CYCLE_H) sayılır. İki döngü arasındaki boşluk GAP_OK_H'yi aşarsa ya da döngü başarısızsa pencere orada kesilir.
Böylece 18 ardışık başarılı 4 saatlik döngü = 72 saat. Veri yoksa "ölçülmedi" yazılır; tahmin yapılmaz.

GitHub tarafı (zamanlanmış çalışmalar, bekçinin başlattıkları) AYRI bölümdedir ve sunucu penceresine karışmaz.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.schedule_limits import CYCLE_H, GAP_OK_H, UPTIME_TARGETS_H  # noqa: E402

NOT_MEASURED = "ölçülmedi"


def parse_ts(value):
    s = str(value).strip()
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y%m%dT%H%M%S"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def load_runs(db_path):
    """[(zaman, durum)] eskiden yeniye; tablo yoksa boş."""
    if not db_path or not Path(db_path).exists():
        return []
    import duckdb
    with duckdb.connect(str(db_path), read_only=True) as con:
        if "server_runs" not in {r[0] for r in con.execute("SHOW TABLES").fetchall()}:
            return []
        rows = con.execute("SELECT ts, status FROM server_runs").fetchall()
    return sorted((parse_ts(ts), (status or "").lower()) for ts, status in rows if ts)


def windows(runs):
    """Kesintisiz bölümler: [(başlangıç, bitiş, saat, döngü sayısı)]."""
    out, cur = [], None
    prev = None
    for ts, status in runs:
        gap = (ts - prev).total_seconds() / 3600 if prev else None
        prev = ts
        if status != "ok":
            if cur:
                out.append(cur)
            cur = None
            continue
        if cur is None or gap is None or gap > GAP_OK_H:
            if cur:
                out.append(cur)
            cur = {"start": ts, "end": ts, "hours": float(CYCLE_H), "cycles": 1}
        else:
            cur["end"], cur["hours"], cur["cycles"] = ts, cur["hours"] + gap, cur["cycles"] + 1
    if cur:
        out.append(cur)
    return out


def server_section(runs, now, service_start=None):
    if not runs:
        return {"status": NOT_MEASURED, "reason": "server_runs tablosunda kayıt yok"}
    gaps = [(b[0] - a[0]).total_seconds() / 3600 for a, b in zip(runs, runs[1:])]
    segs = windows(runs)
    best = max(segs, key=lambda s: s["hours"]) if segs else None
    last = runs[-1][0]
    current = segs[-1] if segs and segs[-1]["end"] == last and (now - last).total_seconds() / 3600 <= GAP_OK_H else None
    valid = round(best["hours"], 1) if best else 0.0
    out = {
        "status": "ölçüldü",
        "window_start": (service_start or runs[0][0].isoformat()),
        "window_start_label": "servis başlangıcı" if service_start else "tahmini başlangıç (ilk server_runs kaydı)",
        "last_run": last.isoformat(),
        "cycles": len(runs),
        "failed_cycles": sum(1 for _, s in runs if s != "ok"),
        "max_gap_h": round(max(gaps), 2) if gaps else None,
        "since_last_h": round((now - last).total_seconds() / 3600, 2),
        "valid_window_h": valid,
        "current_window_h": round(current["hours"], 1) if current else 0.0,
        "cycle_h": CYCLE_H,
        "gap_ok_h": GAP_OK_H,
    }
    for target in UPTIME_TARGETS_H:
        out[f"target_{target}h"] = "evet" if valid >= target else "hayır"
    return out


def github_section(status, runs_info=None):
    """GitHub tarafı: sunucu penceresinden bağımsız."""
    sched = (status or {}).get("github_schedule") or (status or {}).get("github_watch") or {}
    out = {"status": sched.get("status", NOT_MEASURED), "workflows": {}, "kicked_last_watch": sched.get("kicked"),
           "kick_errors": sched.get("kick_errors")}
    for name, w in (sched.get("workflows") or {}).items():
        out["workflows"][name] = {"last_success": w.get("last"), "age_h": w.get("age_h"), "limit_h": w.get("limit_h")}
    if runs_info:
        out["scheduled_runs"] = runs_info.get("schedule")
        out["dispatched_runs"] = runs_info.get("workflow_dispatch")
        out["counted_since"] = runs_info.get("since")
    return out


def render(server, github):
    lines = ["## Sunucu kesintisiz çalışma", ""]
    if server["status"] == NOT_MEASURED:
        lines += [f"- {NOT_MEASURED}: {server['reason']}"]
    else:
        lines += [
            f"- Pencere başı: {server['window_start']} ({server['window_start_label']})",
            f"- Son döngü: {server['last_run']} ({server['since_last_h']} sa önce)",
            f"- Döngü: {server['cycles']}, başarısız: {server['failed_cycles']}, en uzun boşluk: {server['max_gap_h']} sa "
            f"(kabul: ≤ {server['gap_ok_h']} sa, döngü {server['cycle_h']} sa)",
            f"- Geçerli pencere (en uzun kesintisiz): **{server['valid_window_h']} sa**; süren pencere: {server['current_window_h']} sa",
        ]
        lines += [f"- {t} saat: **{server[f'target_{t}h']}**" for t in UPTIME_TARGETS_H]
    lines += ["", "## GitHub tarafı (sunucu kesintisizliğine karışmaz)", "", f"- Zamanlayıcı durumu: {github['status']}"]
    for name, w in github["workflows"].items():
        age = f"yaş {w['age_h']} sa, " if w.get("age_h") is not None else ""
        lines.append(f"- {name}: son başarılı {w['last_success'] or 'yok'} ({age}sınır {w['limit_h']} sa)")
    if github.get("scheduled_runs") is not None:
        lines.append(f"- {github['counted_since']} sonrası zamanlanmış çalışma: {github['scheduled_runs']}, "
                     f"elle/bekçi başlatılan (workflow_dispatch): {github['dispatched_runs']}")
    if github.get("kicked_last_watch") is not None:
        lines.append(f"- Son bekçi çalışmasında başlatılan: {', '.join(github['kicked_last_watch']) or 'yok'}")
    if github.get("kick_errors"):
        lines.append(f"- Başlatma hataları: {github['kick_errors']}")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sunucu kesintisiz çalışma raporu (salt okunur)")
    ap.add_argument("--db", required=True)
    ap.add_argument("--status", default=None, help="archive/server-status.json")
    ap.add_argument("--github-runs", default=None, help='{"since":..,"schedule":n,"workflow_dispatch":n}')
    ap.add_argument("--service-start", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    status = json.loads(Path(a.status).read_text(encoding="utf-8")) if a.status and Path(a.status).exists() else {}
    gh = json.loads(Path(a.github_runs).read_text(encoding="utf-8")) if a.github_runs and Path(a.github_runs).exists() else None
    server = server_section(load_runs(a.db), now, a.service_start or None)
    github = github_section(status, gh)
    text = render(server, github)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps({"server": server, "github": github}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(text)
    print("UPTIME " + json.dumps({k: server.get(k) for k in ("status", "valid_window_h", "target_72h", "target_168h")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
