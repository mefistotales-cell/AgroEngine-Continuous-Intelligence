"""Motor kaydı, motor başına hazine katkısı ve ortak kanıt sözleşmesi uyumu (run_ledger bunu çağırır).

- Kayıt: config/engines.json (görev, girdi, kalıcı çıktı, bağımlılık, yedek yol, çalıştığı yer, durum).
- Katkı: her çalışmada kalıcı tabloların sayımı (`store_counts`) alınır; önceki çalışmanın sayımıyla farkı, motorun
  `outputs` listesine göre o motorun bu çalışmadaki katkısıdır. Hazine yalnızca büyür; azalma "kayıp" olarak raporlanır.
- Kanıt sözleşmesi (docs/EVIDENCE_CONTRACT.md): kalıcı kayıtlarda kaynak izlenebilirliği ve doğrulama durumu ölçülür;
  uymayan kayıtların sayısı ve örnekleri raporlanır. Ölçüm salt okunurdur; kayıt değiştirilmez.
"""
import json
from pathlib import Path

REGISTRY = Path(__file__).resolve().parents[1] / "config/engines.json"
TABLES = ("intake_versions", "intake_sightings", "knowledge_entries", "indicator_observations", "indicator_verifications",
          "analysis_queue", "model_usage", "review_queue_listings", "run_ledger", "server_runs", "turkey_candidates", "cost_observations", "defect_log")
SOURCE_OPTIONAL = {"source_reliability", "editor_correction", "recommendation_outcome"}


def registry(path=REGISTRY):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    names = {e["name"] for e in data["engines"]}
    for e in data["engines"]:
        missing = [d for d in e["depends_on"] if d not in names]
        if missing:
            raise ValueError(f"{e['name']}: kayıtta olmayan bağımlılık {missing}")
    return data


def store_counts(db):
    """Kalıcı tabloların sayımı; filtreli anahtarlar: knowledge_entries:origin=X, analysis_queue:<tür>:<durum>."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    out = {t: db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in TABLES if t in names}
    if "knowledge_entries" in names:
        for origin, n in db.execute("SELECT origin, count(*) FROM knowledge_entries GROUP BY origin").fetchall():
            out[f"knowledge_entries:origin={origin}"] = n
    if "analysis_queue" in names:
        for kind, status, n in db.execute("SELECT kind, status, count(*) FROM analysis_queue GROUP BY kind, status").fetchall():
            out[f"analysis_queue:{kind}:{status}"] = n
    return out


def contributions(current, previous, reg=None):
    """Motor başına bu çalışmadaki yeni kalıcı kayıt (önceki sayım yoksa 'ilk ölçüm')."""
    reg = reg or registry()
    out = {}
    for e in reg["engines"]:
        if e["status"] != "aktif" or not e["outputs"]:
            continue
        if previous is None:
            out[e["name"]] = {"new_records": None, "note": "ilk ölçüm"}
            continue
        delta = {k: current.get(k, 0) - previous.get(k, 0) for k in e["outputs"]}
        out[e["name"]] = {"new_records": sum(v for v in delta.values() if v > 0), "by_output": delta,
                          **({"loss": {k: v for k, v in delta.items() if v < 0}} if any(v < 0 for v in delta.values()) else {})}
    return out


def _https(url):
    return isinstance(url, str) and url.startswith("https://")


def contract(db, sample=3):
    """Ortak kanıt sözleşmesi uyumu: tablo başına toplam, uyan, yüzde ve uymayan örnekler."""
    names = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
    checks = {}

    def run(table, rows, ok, label):
        bad = [label(r) for r in rows if not ok(r)]
        total = len(rows)
        checks[table] = {"total": total, "compliant": total - len(bad),
                         "percent": round(100 * (total - len(bad)) / total, 1) if total else 100.0, "violations": bad[:sample]}

    if "knowledge_entries" in names:
        rows = [(k, key, json.loads(s or "[]"), o, json.loads(p or "{}")) for k, key, s, o, p in
                db.execute("SELECT kind, key, sources, origin, payload FROM knowledge_entries").fetchall()]

        def ok(r):
            kind, _, sources, origin, payload = r
            if kind not in SOURCE_OPTIONAL and not sources:
                return False
            if any(not _https(s) for s in sources):
                return False
            # Bilimsel motorun kaydı yalnızca künyedir; kesin bulgu sayılmaz. "künye (Europe PMC)" gibi kaynak notlu
            # yazılış da künyedir (K-013); geri çekme kaydı bulgu iddia etmez (K-019). Başka her doğrulama düzeyi ihlaldir.
            v = str(payload.get("verification") or "")
            return not (origin == "science" and not (v == "künye" or v.startswith("künye (") or v == "geri_cekildi"))
        run("knowledge_entries", rows, ok, lambda r: f"{r[0]}:{r[1]}")
    if "intake_versions" in names:
        rows = db.execute("SELECT identity, json_extract_string(payload, '$.url') FROM intake_versions").fetchall()
        run("intake_versions", rows, lambda r: isinstance(r[1], str) and r[1].startswith(("https://", "http://")), lambda r: r[0])
    if "indicator_observations" in names:
        rows = [(i, json.loads(p)) for i, p in db.execute("SELECT identity, payload FROM indicator_observations").fetchall()]
        run("indicator_observations", rows,
            lambda r: _https(r[1].get("source")) and bool(str(r[1].get("source_record") or "").strip()) and bool(r[1].get("unit")),
            lambda r: r[0][:16])
    if "indicator_verifications" in names:
        rows = db.execute("SELECT source, period, source_record FROM indicator_verifications").fetchall()
        run("indicator_verifications", rows, lambda r: _https(r[0]) and bool(r[2]), lambda r: f"{r[0][-40:]}|{r[1]}")
    if "turkey_candidates" in names:
        rows = db.execute("SELECT gap_id, url FROM turkey_candidates").fetchall()
        run("turkey_candidates", rows, lambda r: str(r[1]).startswith(("https://", "http://")), lambda r: f"{r[0]}|{r[1][:60]}")
    if "cost_observations" in names:
        rows = db.execute("SELECT source, product, label, unit, status FROM cost_observations").fetchall()
        run("cost_observations", rows, lambda r: _https(r[0]) and bool(r[3]) and r[4] in ("aday", "onaylı", "reddedildi", "eski ayrıştırma"),
            lambda r: f"{r[1]}|{r[2][:40]}")
    if "analysis_queue" in names:
        rows = db.execute("SELECT task_id, status, result FROM analysis_queue WHERE status='done'").fetchall()
        run("analysis_queue", rows, lambda r: r[2] is not None, lambda r: r[0])
    total = sum(c["total"] for c in checks.values())
    compliant = sum(c["compliant"] for c in checks.values())
    return {"percent": round(100 * compliant / total, 1) if total else 100.0, "records": total, "tables": checks}


# --- Kod ile kayıt karşılaştırması (V2 §12: motor envanteri). Salt okunur, statik; run_ledger çağırmaz. ---

LAYERS = ("Kaynak keşfi", "Veri toplama", "Veri temizleme ve doğrulama", "Ortak bilgi hazinesi", "Uzman araştırma motorları",
          "Ortak orchestrator", "Yapay zekâ analiz katmanı", "Türkiye uyarlama katmanı", "Ekonomik hesaplama",
          "Raporlama ve görselleştirme", "Saha doğrulaması ve geri bildirim")


def _modules(root):
    root = Path(root)
    for p in sorted((root / "app").rglob("*.py")):
        if p.name == "__init__.py" or "__pycache__" in p.parts:
            continue
        rel = p.relative_to(root / "app").with_suffix("")
        yield ".".join(rel.parts), p


def _body_hashes(tree):
    """Fonksiyon adı → gövde özeti (adı ve belge dizesi hariç AST; birebir aynı gövdeler aynı özeti verir)."""
    import ast
    import hashlib
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body[1:] if (node.body and isinstance(node.body[0], ast.Expr)
                                     and isinstance(getattr(node.body[0], "value", None), ast.Constant)
                                     and isinstance(node.body[0].value.value, str)) else node.body
            if len(body) < 2:  # tek satırlık sarmalayıcılar tekrar sayılmaz
                continue
            dump = ast.dump(ast.Module(body=body, type_ignores=[]), annotate_fields=False)
            out.setdefault(hashlib.sha256((ast.dump(node.args) + dump).encode()).hexdigest()[:16], []).append(node.name)
    return out


def code_audit(root=None, reg=None):
    """Her app modülü için statik gerçekler ve kayıtla farklar. Değer üretmez, yalnız kodda yazanı sayar."""
    import ast
    import re
    root = Path(root or Path(__file__).resolve().parents[1])
    reg = reg or registry(root / "config" / "engines.json")
    names = {e["name"]: e for e in reg["engines"]}
    cycle = (root / "scripts" / "server" / "cycle.sh").read_text(encoding="utf-8") if (root / "scripts" / "server" / "cycle.sh").exists() else ""
    wfs = {p.name: p.read_text(encoding="utf-8") for p in sorted((root / ".github" / "workflows").glob("*.yml"))}
    mods, hashes = {}, {}
    for mod, path in _modules(root):
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        doc = (ast.get_docstring(tree) or "").strip().splitlines()
        declared = next((n.value.value for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1
                         and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "V2_KATMAN"
                         and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)), None)
        raw = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module and (n.module == "app" or n.module.startswith("app.")):
                base = n.module[4:]
                raw |= {f"{base}.{a.name}" if base else a.name for a in n.names} | ({base} if base else set())
            elif isinstance(n, ast.ImportFrom) and n.level and n.module is None:  # from . import x (paket içi)
                pkg = ".".join(mod.split(".")[:-1])
                raw |= {f"{pkg}.{a.name}" if pkg else a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom) and n.level and n.module:
                pkg = ".".join(mod.split(".")[:-1])
                raw.add(f"{pkg}.{n.module}" if pkg else n.module)
            elif isinstance(n, ast.Import):
                raw |= {a.name[4:] for a in n.names if a.name.startswith("app.")}
        imports = raw - {mod}
        short = mod.split(".")[-1]
        dotted = "app." + mod
        steps = sorted(set(re.findall(r"step (\w+) [^\n]*-m " + re.escape(dotted) + r"\b", cycle))
                       | ({"(adım dışı çağrı)"} if re.search(r"^(?!\s*step )[^\n#]*-m " + re.escape(dotted) + r"\b", cycle, re.M) else set()))
        runners = sorted(w for w, t in wfs.items() if re.search(r"(-m |\bfrom |import )" + re.escape(dotted) + r"\b|app/" + re.escape(mod.replace(".", "/")) + r"\.py", t))
        for h, fns in _body_hashes(tree).items():
            hashes.setdefault(h, []).extend(f"{mod}.{f}" for f in fns)
        mods[mod] = {
            "path": str(path.relative_to(root)), "declared_layer": declared, "lines": text.count("\n") + 1, "purpose": doc[0] if doc else "",
            "registered": short in names or mod in names, "imports": sorted(imports),
            "server_steps": steps, "workflows": runners, "cli": "__main__" in text,
            "configs": sorted(set(re.findall(r"config/([\w./-]+\.json)", text))),
            "datasets": sorted(set(re.findall(r"datasets/([\w./-]+)", text))),
            "duckdb": sorted(set(re.findall(r"([\w-]+\.duckdb)", text))),
            "hosts": sorted(set(re.findall(r"https?://([\w.-]+\.[a-z]{2,})", text)) - {"github.com", "example.org", "example.com"}),
            "env": sorted(set(re.findall(r"environ(?:\.get)?\(\s*[\"']([A-Z0-9_]+)", text) + re.findall(r"environ\[[\"']([A-Z0-9_]+)", text))),
            "broad_except": len(re.findall(r"except Exception|except BaseException|except:\s", text)),
            "writes": bool(re.search(r"write_text|write_bytes|open\([^)]*[\"'][wa]b?[\"']|INSERT|COPY .* TO|to_csv|to_parquet", text)),
        }
    for m in mods.values():
        m["imports"] = sorted(i for i in m["imports"] if i in mods)  # yalnız gerçek modüller (fonksiyon/sabit adları düşer)
    for mod, m in mods.items():
        m["imported_by"] = sorted(o for o, x in mods.items() if o != mod and mod in x["imports"])
    # betikler ve konteyner giriş noktaları da çalıştırıcıdır (scripts/*.py, Dockerfile, compose.yaml)
    extra = {p.name: p.read_text(encoding="utf-8") for p in sorted((root / "scripts").glob("*.py"))}
    for n in ("Dockerfile", "compose.yaml"):
        if (root / n).exists():
            extra[n] = (root / n).read_text(encoding="utf-8")
    for mod, m in mods.items():
        dotted = "app." + mod
        m["scripts"] = sorted(n for n, t in extra.items() if re.search(r"(from |import |-m )" + re.escape(dotted) + r"\b|from app(?:\.comparison)? import [^\n]*\b"
                                                                      + re.escape(mod.split(".")[-1]) + r"\b", t))

    def closure(direct):
        """Doğrudan çalışan modüllerin içe aktardığı modüller de aynı yerde çalışır (geçişli)."""
        seen, stack = set(), [m for m in mods if direct(mods[m])]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            stack += mods[x]["imports"]
        return seen
    on_server = closure(lambda m: m["server_steps"])
    on_github = closure(lambda m: m["workflows"])
    via_script = closure(lambda m: m["scripts"])
    for mod, m in mods.items():
        m["runs_on_server"] = mod in on_server
        m["runs_on_github"] = mod in on_github
        m["runs_via_script"] = mod in via_script
    dups = [sorted(v) for v in hashes.values() if len({x.rsplit(".", 1)[0] for x in v}) > 1]
    reg_issues, reg_notes = [], []
    for e in reg["engines"]:
        mod = next((m for m in mods if m.split(".")[-1] == e["name"] or m == e["name"]), None)
        if e["status"] == "aktif" and mod is None and e["name"] not in ("searxng", "agrovoc", "scrapy"):
            reg_issues.append(f"{e['name']}: kayıtta aktif ama app altında modülü yok")
        if "server" in e["runs_on"] and mod and not mods[mod]["runs_on_server"] and e["status"] == "aktif":
            reg_issues.append(f"{e['name']}: kayıtta sunucuda çalışır yazıyor, cycle.sh adımlarından erişilmiyor")
        if mod and mods[mod]["server_steps"] and "server" not in e["runs_on"] and e["status"] == "aktif":
            reg_issues.append(f"{e['name']}: cycle.sh adımı var, kayıtta sunucu yazmıyor")
        if mod and mods[mod]["runs_on_server"] and not mods[mod]["server_steps"] and "server" not in e["runs_on"] and e["status"] == "aktif":
            reg_notes.append(f"{e['name']}: sunucu döngüsünde yalnız içe aktarılarak yüklü (kendi adımı yok)")
    layers = reg.get("module_layers") or {}
    # katman config'te ya da modülün kendi `V2_KATMAN = "..."` sabitinde yazılır (yeni modül config'e dokunmadan bildirir);
    # ikisi birden yazılmış ve farklıysa çelişkidir
    for m, x in mods.items():
        d = x.get("declared_layer")
        if d and m in layers and layers[m] != d:
            reg_issues.append(f"{m}: config katmanı {layers[m]!r}, modül sabiti {d!r}")
        x["layer"] = layers.get(m) or d
    reg_issues += [f"{m}: katman yazılmamış" for m, x in mods.items() if not x["layer"]]
    reg_issues += [f"{m}: katman kaydında var, modülü yok" for m in layers if m not in mods]
    reg_issues += [f"{m}: bilinmeyen katman {x['layer']!r}" for m, x in mods.items() if x["layer"] and x["layer"] not in LAYERS]
    running_unregistered = sorted(m for m, x in mods.items() if not x["registered"] and (x["server_steps"] or x["workflows"]))
    unused = sorted(m for m, x in mods.items() if not (x["runs_on_server"] or x["runs_on_github"] or x["runs_via_script"] or x["imported_by"]))
    return {"modules": mods, "duplicate_bodies": sorted(dups), "registry_issues": reg_issues, "registry_notes": reg_notes,
            "running_unregistered": running_unregistered,
            "counts": {"modules": len(mods), "registered": sum(m["registered"] for m in mods.values()),
                       "server_step_modules": sum(bool(m["server_steps"]) for m in mods.values()),
                       "workflow_modules": sum(bool(m["workflows"]) for m in mods.values()),
                       "runs_on_server": sum(m["runs_on_server"] for m in mods.values()),
                       "runs_on_github": sum(m["runs_on_github"] for m in mods.values()),
                       "unreached": unused}}
