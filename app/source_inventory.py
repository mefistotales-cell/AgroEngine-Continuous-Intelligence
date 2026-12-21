"""Kaynak sınıflandırma envanteri (salt okunur).

config/global_sources.json içindeki kaynakları tür, bölge, konu (çoklu etiket),
veri çekim kanalı, dil ve durum kırılımlarına ayırır; çapraz özet üretir.
Dosyaya yazmak yalnız CLI ile ve açıkça verilen yollara yapılır. Kişisel veri,
anahtar, e-posta ya da maliyet alanı okunmaz/yazılmaz; yalnız sınıflandırma
alanları sayılır. publish_enabled ile ilgisi yoktur, hiçbir şey yayımlamaz.

Kullanım:
    python -m app.source_inventory --json-out reports/kaynak_siniflandirma.json \
        --md-out docs/KAYNAK_SINIFLANDIRMA.md
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCES = REPO_ROOT / "config" / "global_sources.json"

DIMENSIONS = ("kind", "region", "topics", "discovery_method", "language", "status")
UNSPECIFIED = "belirtilmemiş"

KIND_TR = {"research": "Araştırma / akademik", "official": "Resmi kurum", "media": "Tarım medyası", "industry": "Sektör / birlik"}
METHOD_TR = {"api": "API", "rss": "RSS", "listing": "Liste / sayfa akışı", "news_sitemap": "Haber site haritası"}
STATUS_TR = {"active": "Aktif", "manual_review": "Manuel inceleme"}
DIM_TR = {
    "kind": "Kaynak türü",
    "region": "Bölge",
    "topics": "Konu alanı (çoklu etiket)",
    "discovery_method": "Veri çekim kanalı",
    "language": "Dil",
    "status": "Durum",
}


def load_sources(path: Path | str | None = None) -> list[dict[str, Any]]:
    p = Path(path) if path else DEFAULT_SOURCES
    data = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("sources", [])
    if not isinstance(data, list):
        raise ValueError("kaynak listesi bir JSON dizisi olmalı")
    return [s for s in data if isinstance(s, dict)]


def _clean(value: Any) -> str:
    text = str(value).strip() if value is not None else ""
    return text[:80] if text else UNSPECIFIED


def classify(src: dict[str, Any]) -> dict[str, Any]:
    """Tek kaynağın sınıflandırma alanları (yalnız izinli alanlar)."""
    topics = sorted({_clean(t) for t in (src.get("topics") or []) if str(t).strip()}) if isinstance(src.get("topics"), list) else []
    return {
        "kind": _clean(src.get("kind")),
        "region": _clean(src.get("region")),
        "topics": topics or [UNSPECIFIED],
        "discovery_method": _clean(src.get("discovery_method")),
        "language": _clean(src.get("language")),
        "status": "active" if src.get("enabled") is True else "manual_review",
    }


def _values(row: dict[str, Any], dim: str) -> list[str]:
    v = row[dim]
    return list(v) if isinstance(v, list) else [v]


def build_inventory(sources: list[dict[str, Any]]) -> dict[str, Any]:
    rows = [classify(s) for s in sources]
    total = len(rows)
    active = sum(1 for r in rows if r["status"] == "active")
    breakdowns: dict[str, list[dict[str, Any]]] = {}
    for dim in DIMENSIONS:
        tot: Counter[str] = Counter()
        act: Counter[str] = Counter()
        for r in rows:
            for v in _values(r, dim):
                tot[v] += 1
                if r["status"] == "active":
                    act[v] += 1
        breakdowns[dim] = [
            {"value": k, "total": n, "active": act[k], "manual_review": n - act[k]}
            for k, n in sorted(tot.items(), key=lambda kv: (-kv[1], kv[0]))
        ]
    cross: dict[str, dict[str, dict[str, int]]] = {}
    for a, b in (("kind", "region"), ("kind", "discovery_method"), ("region", "status")):
        table: dict[str, Counter[str]] = {}
        for r in rows:
            for va in _values(r, a):
                for vb in _values(r, b):
                    table.setdefault(va, Counter())[vb] += 1
        cross[f"{a}_x_{b}"] = {k: dict(sorted(v.items())) for k, v in sorted(table.items())}
    return {
        "total": total,
        "active": active,
        "manual_review": total - active,
        "dimensions": list(DIMENSIONS),
        "breakdowns": breakdowns,
        "cross": cross,
        "publish_enabled": False,
    }


def filter_sources(sources: list[dict[str, Any]], **filters: str) -> list[dict[str, Any]]:
    """Boyut filtreleri (büyük/küçük harf duyarsız) + q serbest arama."""
    q = (filters.pop("q", "") or "").strip().lower()
    out = []
    for s in sources:
        c = classify(s)
        ok = True
        for dim, want in filters.items():
            if dim not in DIMENSIONS or not want:
                continue
            if want.lower() not in [v.lower() for v in _values(c, dim)]:
                ok = False
                break
        if ok and q:
            blob = " ".join([str(s.get("name") or ""), str(s.get("homepage") or ""), " ".join(c["topics"]), c["region"]]).lower()
            ok = q in blob
        if ok:
            out.append(s)
    return out


def _label(dim: str, value: str) -> str:
    table = {"kind": KIND_TR, "discovery_method": METHOD_TR, "status": STATUS_TR}.get(dim, {})
    tr = table.get(value)
    return f"{tr} (`{value}`)" if tr else value


def render_markdown(inv: dict[str, Any]) -> str:
    lines = [
        "# Kaynak sınıflandırma envanteri",
        "",
        "Bu belge `config/global_sources.json` dosyasından `python -m app.source_inventory` ile üretilir; elle düzenlenmez.",
        "Sayılar üretim anına aittir; güncel değerler panelin Kaynaklar sekmesinde ve CLI çıktısında dinamik hesaplanır.",
        "Aktif = `enabled: true`, Manuel inceleme = `enabled: false`. Yayın kapalıdır (publish_enabled=false).",
        "",
        "## Özet",
        "",
        f"- Toplam kaynak: **{inv['total']}**",
        f"- Aktif: **{inv['active']}**",
        f"- Manuel inceleme: **{inv['manual_review']}**",
    ]
    for dim in DIMENSIONS:
        lines += ["", f"## {DIM_TR[dim]}", "", "| Değer | Toplam | Aktif | Manuel inceleme |", "|---|---:|---:|---:|"]
        for row in inv["breakdowns"][dim]:
            lines.append(f"| {_label(dim, row['value'])} | {row['total']} | {row['active']} | {row['manual_review']} |")
    lines += ["", "## Çapraz özet: tür × bölge", ""]
    regions = sorted({r for v in inv["cross"]["kind_x_region"].values() for r in v})
    lines.append("| Tür | " + " | ".join(regions) + " |")
    lines.append("|---|" + "---:|" * len(regions))
    for k, v in inv["cross"]["kind_x_region"].items():
        lines.append(f"| {k} | " + " | ".join(str(v.get(r, 0)) for r in regions) + " |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kaynak sınıflandırma envanteri")
    ap.add_argument("--sources", default=str(DEFAULT_SOURCES))
    ap.add_argument("--json-out")
    ap.add_argument("--md-out")
    args = ap.parse_args(argv)
    inv = build_inventory(load_sources(args.sources))
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(inv, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.md_out:
        Path(args.md_out).write_text(render_markdown(inv), encoding="utf-8")
    if not args.json_out and not args.md_out:
        print(json.dumps({k: inv[k] for k in ("total", "active", "manual_review")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
V2_KATMAN = "Raporlama ve görselleştirme"
