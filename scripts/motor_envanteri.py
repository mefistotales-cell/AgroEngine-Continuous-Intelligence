"""Motor envanteri belgesi (V2 §12): `docs/MOTOR_ENVANTERI.md`. Yeni kayıt sistemi değildir: mevcut motor kaydı
(`config/engines.json`) ile kodun statik denetimini (`app.engine_registry.code_audit`) yan yana yazar.

Kaynak tüketimi yalnız ölçülmüş değerlerle yazılır (`OLCUMLER`, her biri ölçüm yeri ve tarihiyle); ölçülmeyen motor
"ölçülmedi" kalır, tahmin edilmez.

    python scripts/motor_envanteri.py [--out docs/MOTOR_ENVANTERI.md]
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import engine_registry as er  # noqa: E402

# Ölçülmüş kaynak tüketimi (11 Aralık 2026). Kaynak: bu oturumdaki gerçek çalıştırmalar ve GitHub Actions iş adımı süreleri.
OLCUMLER = {
    "consistency": "22,1 sn, en yüksek bellek 1.364 MB (`consistency.run`, data e60dbeb kopyası, 305.119 eşleşme)",
    "agroengine_hesap": "çağrı başına 17 ms (`calculate`, 20 çağrı ortalaması); 81 il × 36 ürün matrisi 28,5 sn",
    "source_intake": "52 sn (GitHub, source-intake 48707878959 adımı)",
    "comparison.match": "545 sn ortak adımın parçası (GitHub 'Dünya–Türkiye eşleştirme ve eksik tespiti'; match, events, faostat, gaps, "
                        "indicators, science, recommend, knowledge birlikte)",
    "review_queue": "11 sn (GitHub 'İnceleme kuyruğu önizlemesi')",
}
OLCUM_DISI = [
    ("scripts/backup_verify.py (yedek doğrulama)", "0,8 sn, en yüksek bellek 209 MB (3 veritabanı, 32 tablo, 1.155.516 satır)"),
    ("Sunucu (4 GB / 4 CPU)", "döngü sonrası kullanılabilir bellek 3.037 / 3.915 MB, yük 0,09 (server-status.json, 20261211T041951Z)"),
    ("Sunucu döngüsü adım süreleri", "kaydedilmiyor: cycle.sh yalnız 'ok/FAIL ad' yazıyor; süre kaydı dondurma (14 Aralık 13.50 TSİ) sonrasına öneri"),
]


def yer(m):
    return " ".join(x for x, ok in (("sunucu", m["runs_on_server"]), ("GitHub", m["runs_on_github"]), ("betik", m["runs_via_script"])) if ok) or "otomatik çalıştırıcı yok"


def modules_md(mods, root=ROOT):
    """MODULES.md ile kod: hiç anılmayan app modülleri ve tablo satırı adı kodda (app, scripts, config) bulunmayanlar.

    Yalnız metin eşleşmesidir: bir modülün adının geçmesi, açıklamasının doğru olduğu anlamına gelmez.
    """
    import re
    text = (root / "MODULES.md").read_text(encoding="utf-8")
    anilmayan = sorted(m for m in mods if not any(re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", text)
                                                   for x in {m, m.split(".")[-1]}))
    adlar = set()
    for satir in text.splitlines():
        if satir.startswith("| ") and not satir.startswith(("| Modül", "|---")):
            for t in re.split(r"/|,|\+| ve ", satir.split("|")[1]):
                t = re.sub(r"\(.*?\)", "", t).strip().strip("`")
                if t:
                    adlar.add(t)
    kisa = {m.split(".")[-1] for m in mods}
    # app modülü değilse belge, betik, test, yapılandırma ya da veri dosyası adında geçiyor mu (büyük/küçük harf duyarsız)
    dosyalar = [p.relative_to(root).as_posix().lower() for d in ("scripts", "config", "docs", "tests", "datasets")
                if (root / d).is_dir() for p in (root / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    var = lambda t: t in mods or t in kisa or any(t.lower() in f for f in dosyalar)  # noqa: E731
    return anilmayan, sorted(t for t in adlar if not var(t))


def render(audit, reg):
    mods = audit["modules"]
    eng = {e["name"]: e for e in reg["engines"]}
    by_layer = defaultdict(list)
    for name, m in mods.items():
        by_layer[m["layer"]].append(name)
    c = audit["counts"]
    out = ["# Motor envanteri (V2 §12, 11 Aralık 2026)", "",
           "Bu belge `scripts/motor_envanteri.py` ile üretilir. Yeni bir kayıt sistemi kurulmadı: mevcut motor kaydı `config/engines.json` "
           "genişletildi (`module_layers`) ve kodun statik denetimi (`app.engine_registry.code_audit`) eklendi. Denetim salt okurdur, "
           "üretim döngüsünden çağrılmaz.", "",
           "Katman ataması bir öneridir; editör onayı bekliyor. Katmanlar yeni servis ya da mikroservis demek değildir: mevcut modüller "
           "yalnız sınıflanır (4 GB RAM / 4 CPU tek sunucu korunur).", "",
           "## Özet (ölçülen)", "", "| Ölçü | Değer |", "|---|---|",
           f"| app modülü | {c['modules']} |", f"| Motor kaydında olan | {c['registered']} (kayıtta {len(reg['engines'])} motor) |",
           f"| Sunucu döngüsünde doğrudan çağrılan | {c['server_step_modules']} |",
           f"| Sunucuda yüklü (doğrudan ya da içe aktarılarak) | {c['runs_on_server']} |",
           f"| GitHub iş akışında yüklü | {c['runs_on_github']} |",
           f"| Hiçbir otomatik çalıştırıcıya ulaşmayan | {len(c['unreached'])} |",
           f"| Birebir aynı gövdeli işlev grubu | {len(audit['duplicate_bodies'])} |",
           f"| Kayıt ile kod çelişkisi | {len(audit['registry_issues'])} |", "",
           "## Katman dağılımı", "", "| Katman | Modül |", "|---|---|"]
    for lay in er.LAYERS:
        out.append(f"| {lay} | {len(by_layer.get(lay, []))} |")
    out += ["", "## Modüller (katmana göre)", "",
            "Sütunlar kodda yazandan çıkarılır. *Yer*: sunucu döngüsü, GitHub iş akışı ya da betik (içe aktarma dahil). *Girdi*: kodda adı geçen "
            "config dosyaları ve veritabanları. *Ağ*: kodda yazılı alan adları. *Hata*: geniş `except` sayısı (statik ipucu; kayıttaki yedek yol "
            "ayrı sütunda). *Kaynak*: yalnız ölçülmüş değer.", ""]
    for lay in er.LAYERS:
        names = sorted(by_layer.get(lay, []))
        if not names:
            continue
        out += [f"### {lay}", "", "| Modül | Kayıt | Yer | Sunucu adımı | Girdi | Bağımlı olduğu | Ağ | Ortam değişkeni | Hata | Yedek yol (kayıt) | Kaynak | Görev |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for n in names:
            m = mods[n]
            e = eng.get(n.split(".")[-1]) or eng.get(n)
            girdi = ", ".join(m["configs"][:4] + m["duckdb"][:2]) + (" …" if len(m["configs"]) > 4 else "")
            out.append("| " + " | ".join([
                f"`{n}`", (e["status"] if e else "yok"), yer(m), ", ".join(m["server_steps"]) or "—", girdi or "—",
                ", ".join(m["imports"][:5]) + (" …" if len(m["imports"]) > 5 else "") or "—",
                ", ".join(m["hosts"][:3]) + (" …" if len(m["hosts"]) > 3 else "") or "—", ", ".join(m["env"][:3]) or "—",
                str(m["broad_except"]), (e["fallback"].replace("|", "/") if e else "kayıtta yok"), OLCUMLER.get(n, "ölçülmedi"),
                m["purpose"].replace("|", "/")[:110] or "—"]) + " |")
        out.append("")
    out += ["## Kayıt ile kod karşılaştırması", ""]
    out += [f"- {x}" for x in audit["registry_issues"]] or ["- Çelişki yok."]
    out += [f"- Bilgi: {x}" for x in audit["registry_notes"]]
    out += ["", f"Çalıştığı hâlde motor kaydında olmayan {len(audit['running_unregistered'])} modül: "
            + ", ".join(f"`{x}`" for x in audit["running_unregistered"]) + ". Kayda eklenmeleri için rol, kalıcı çıktı ve yedek yol "
            "modül sahibinin onayıyla yazılmalı; bu belge uydurmaz.", "", "## Aynı işi yapan kod", "",
            "Birebir aynı gövdeli işlevler (AST karşılaştırması):", ""]
    out += [f"- {', '.join('`' + x + '`' for x in g)}" for g in audit["duplicate_bodies"]] or ["- Yok."]
    out += ["", "Öneri: dört modüldeki `sha256_file` tek yardımcıya taşınabilir; çalışan kod gerekçesiz yeniden yazılmadı.", "",
            "## Otomatik çalıştırıcısı olmayan modüller", "",
            "Sunucu döngüsü, GitHub iş akışı, betik ya da başka bir modül tarafından çağrılmayanlar. Bir kısmı elle çalıştırılan komut "
            "satırı araçlarıdır (`python -m app.…`); bir kısmı kayıtta `pilot-arşivi` durumundadır. Silinmedi.", "",
            "| Modül | Kayıt | Komut satırı | Görev |", "|---|---|---|---|"]
    for n in c["unreached"]:
        m = mods[n]
        e = eng.get(n.split(".")[-1])
        out.append(f"| `{n}` | {e['status'] if e else 'yok'} | {'var' if m['cli'] else 'yok'} | {m['purpose'].replace('|', '/')[:110] or '—'} |")
    anilmayan, kodsuz = modules_md(mods)
    out += ["", "## MODULES.md ile kod", "",
            "Metin eşleşmesi (ad geçiyor mu); açıklamanın doğruluğunu denetlemez.", "",
            f"MODULES.md'de adı hiç geçmeyen {len(anilmayan)} app modülü: " + (", ".join(f"`{x}`" for x in anilmayan) or "yok") + ".", "",
            f"Tablo satır adı app modülü olmayan ve scripts, config, docs, tests, datasets altında hiçbir dosya adında geçmeyen {len(kodsuz)} kayıt (belge başlığı, "
            "eski ad ya da başka yerdeki dosya olabilir; silinmedi): " + (", ".join(f"`{x}`" for x in kodsuz) or "yok") + "."]
    out += ["", "## Ölçülmüş kaynak tüketimi", "", "| Bileşen | Ölçüm |", "|---|---|"]
    out += [f"| `{k}` | {v} |" for k, v in OLCUMLER.items()] + [f"| {k} | {v} |" for k, v in OLCUM_DISI]
    out += ["", "En yüksek ölçülen bellek 1.364 MB (`consistency`); 4 GB sunucu sınırının altında. Ölçülmeyen motorlar için değer yazılmadı.", ""]
    return "\n".join(out)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("--out", default=str(ROOT / "docs" / "MOTOR_ENVANTERI.md"))
    args = a.parse_args(argv)
    reg = er.registry(ROOT / "config" / "engines.json")
    Path(args.out).write_text(render(er.code_audit(ROOT, reg), reg), encoding="utf-8")
    print(f"yazıldı: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
