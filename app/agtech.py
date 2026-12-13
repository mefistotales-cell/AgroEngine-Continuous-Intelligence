"""Tarımsal teknoloji araştırma katmanı. Çıktılar editör incelemesine gider."""

import argparse
import csv
import gzip
import json
from datetime import date
from pathlib import Path

from app import economics, knowledge, research_network
from app.agtech_discovery import ROOT, save
from app.agtech_records import UNKNOWN, load_config, pilot_records
from app.comparison.gaps import valid_source

DATA = ROOT / "datasets/agtech"
WEIGHTS = load_config()["weights"]
CLAIM_CLASSES = ("üretici beyanı", "bağımsız saha sonucu", "model varsayımı")
SCALES = ("küçük", "orta", "büyük")
SCENARIOS = ("kötümser", "temel", "iyimser")
PHYSICAL = ("labor_saving", "water_saving", "energy_saving", "production_cost_change")
IRRIGATION = {1, 2, 8, 17}
ANIMAL = {13, 14, 15}
PRODUCT = {
    1: "lemon",
    3: "maize",
    4: "wheat",
    5: "orange",
    6: "sugar_beet",
    7: "tomato",
    8: "sugar_beet",
    9: "wheat",
    10: "tomato",
    11: "olive",
    12: "tomato",
    17: "lemon",
    18: "orange",
}
BASE_FIELDS = (
    "country developer research_date problem principle use species trl capex opex "
    "labor water energy inputs yield_change quality payback scale climate_land "
    "turkey_fit evidence patent license maintenance restrictions uncertainties"
).split()


def pilots():
    return json.loads((DATA / "pilots.json").read_text())


def score(criteria):
    unknown = set(criteria) - WEIGHTS.keys()
    if unknown:
        raise ValueError(f"Bilinmeyen ölçüt: {unknown}")
    values = {}
    for key, item in criteria.items():
        val = item["points"]
        if type(val) not in (int, float) or not 0 <= val <= WEIGHTS[key]:
            raise ValueError(key)
        if not valid_source(item["source"]) or not item.get("reason"):
            raise ValueError("Puan için kaynak ve gerekçe gerekli")
        values[key] = val
    missing = [k for k in WEIGHTS if k not in values]
    return {
        "total": None if missing else sum(values.values()),
        "known": sum(values.values()),
        "missing": missing,
        "coverage": sum(WEIGHTS[k] for k in values),
    }


def scenario(case):
    # Yıllık girdiler aynı işletmenin toplamı ve aynı fiyat yılı olmalı.
    claim = case.get("claim_class")
    if claim not in CLAIM_CLASSES:
        raise ValueError(
            "Talep sınıfı üretici beyanı, bağımsız saha sonucu veya model varsayımı olmalı"
        )
    if (
        not case.get("price_year")
        or not case.get("scope_source")
        or not valid_source(case["scope_source"])
    ):
        raise ValueError("Fiyat yılı ve işletme ölçeği kaynağı gerekli")
    size = case["size"]
    if not isinstance(size, (float, int)) or not 0 < size < float("inf"):
        raise ValueError("Ölçek pozitif olmalı")
    params = economics.validate(case)
    if any(params[k] is None for k in ["opex_change", "cost_saving"]):
        raise ValueError("Yıllık gider ve tasarruf belgelenmeli")
    v = {k: p["value"] for k, p in params.items() if p}
    if v["capex"] <= 0 or not v["years"].is_integer():
        raise ValueError("Pozitif yatırım ve tam yıl gerekli")
    res = economics.evaluate(v)
    res.update(
        capex_per_unit=v["capex"] / size,
        saving_per_unit=v["cost_saving"] / size,
        net_per_unit=res["annual_benefit"] / size,
        annual_roi=res["annual_benefit"] / v["capex"],
    )
    if any(k in case["params"] for k in ("loan_amount", "loan_rate", "loan_years")):
        res.update(financing(case))
    if any(k in case["params"] for k in ("unit_contribution", "annual_fixed_cost")):
        res["break_even_size"] = break_even(case, v)
    res["claim_class"] = claim
    res["yatirim_tavsiyesi"] = "verilmez"
    for name in PHYSICAL:
        item = economics.param(case, name, False)
        if item:
            res[name] = item["value"]
            res[name + "_kind"] = item["kind"]
        else:
            res[name] = UNKNOWN
    return res


def matrix(cases):
    """Üç ölçek ve üç senaryo. Sınıflar birbirine eklenmez."""
    if len(cases) != 9:
        raise ValueError("3 ölçek ve 3 senaryo gerekir")
    expected = {(scale, name) for scale in SCALES for name in SCENARIOS}
    got = {(case.get("scale"), case.get("scenario")) for case in cases}
    if got != expected:
        raise ValueError("Ölçek küçük, orta, büyük ve senaryo kötümser, temel, iyimser olmalı")
    rows = [scenario(case) for case in cases]
    classes = sorted({case["claim_class"] for case in cases})
    return {
        "rows": rows,
        "claim_classes": classes,
        "karisik_talep": len(classes) > 1,
        "yatirim_tavsiyesi": "verilmez",
        "not": "Üretici beyanı ile bağımsız saha sonucu aynı toplamda birleştirilmez.",
    }


def blend(rows):
    """Yalnız aynı bağımsız saha sınıfının NBD listesi. Tavsiye üretilmez."""
    classes = {row["claim_class"] for row in rows}
    if len(classes) != 1:
        raise ValueError("Farklı talep sınıflarının NBD'si toplanamaz")
    if classes != {"bağımsız saha sonucu"}:
        raise ValueError("Yalnız bağımsız saha sonuçları birlikte okunur")
    return {"npv": [row["npv"] for row in rows], "yatirim_tavsiyesi": "verilmez"}


# V7 §22: teknoloji başına ekonomik senaryolar. "mevcut" yatırımsız karşılaştırma tabanıdır; diğerleri scenario() ile hesaplanır.
V7_SCENARIOS = ("mevcut", "teknoloji", "dusuk_yatirim", "orta_yatirim", "kooperatif", "olumsuz_piyasa")


def v7_scenarios(cases):
    """Mevcut yöntem + beş yatırım senaryosu. Kanıtlanmış (bağımsız saha) ve varsayımsal tasarruf ayrı listelenir.

    cases: {senaryo_adı: scenario() girdisi}; "mevcut" verilmez (yatırım yok, fark 0). Eksik senaryo hesaplanmaz,
    "eksik" listesine yazılır. Farklı talep sınıfları toplanmaz; tavsiye üretilmez.
    """
    unknown = set(cases) - set(V7_SCENARIOS[1:])
    if unknown:
        raise ValueError(f"Tanımsız senaryo: {sorted(unknown)}")
    rows = [{"senaryo": "mevcut", "yatirim": 0, "yillik_net_fark": 0, "kanit": "taban"}]
    for name in V7_SCENARIOS[1:]:
        if name not in cases:
            continue
        res = scenario(cases[name])
        rows.append({"senaryo": name, "yatirim": res["capex_per_unit"] * cases[name]["size"],
                     "yillik_net_fark": res["annual_benefit"], "geri_odeme_yil": res["payback_years"], "npv": res["npv"],
                     "kanit": "kanıtlanmış" if res["claim_class"] == "bağımsız saha sonucu" else "varsayımsal",
                     "claim_class": res["claim_class"]})
    return {
        "rows": rows,
        "eksik": [n for n in V7_SCENARIOS[1:] if n not in cases],
        "kanitlanmis": [r["senaryo"] for r in rows if r["kanit"] == "kanıtlanmış"],
        "varsayimsal": [r["senaryo"] for r in rows if r["kanit"] == "varsayımsal"],
        "yatirim_tavsiyesi": "verilmez",
        "not": "Kanıtlanmış ve varsayımsal tasarruf birbirine eklenmez.",
    }


def financing(case):
    """Eşit yıllık taksit; ücret ve vergiler teklifte ayrıca gösterilmelidir."""
    loan = economics.param(case, "loan_amount", True)["value"]
    rate = economics.param(case, "loan_rate", True)["value"]
    term = economics.param(case, "loan_years", True)["value"]
    if loan < 0 or not 0 <= rate < 1 or not term.is_integer() or not 1 <= term <= 30:
        raise ValueError("Kredi girdileri geçersiz")
    annuity = loan / term if rate == 0 else loan * rate / (1 - (1 + rate) ** (-term))
    return {"annual_debt_service": annuity, "total_interest": annuity * term - loan}


def break_even(case, v):
    """Sabit gider ve birim katkı marjıyla yıllık eşdeğer maliyet hesabı."""
    margin = economics.param(case, "unit_contribution", True)["value"]
    fixed = economics.param(case, "annual_fixed_cost", True)["value"]
    if fixed < 0:
        raise ValueError("Sabit gider negatif olamaz")
    rate, term = v["discount_rate"], v["years"]
    recovery = 1 / term if rate == 0 else rate / (1 - (1 + rate) ** (-term))
    return (v["capex"] * recovery + fixed) / margin if margin > 0 else None


def province_matrix():
    def rows(path):
        with gzip.open(ROOT / "datasets" / path, "rt", encoding="utf8") as f:
            yield from csv.DictReader(f)

    climates = {}
    for row in rows("iklim/agera5_il_yillik.csv.gz"):
        climates[row["il"]] = max(
            climates.get(row["il"], {}), row, key=lambda r: r.get("yil", "")
        )
    soil = {r["il"] for r in rows("su_toprak/soilgrids_il.csv.gz") if r["deger"]}
    water = {
        r["il"] for r in rows("su_toprak/tuik_sulama_il_2001.csv.gz") if r["deger"]
    }
    thi = {}
    for r in rows("iklim/thi_il_aylik.csv.gz"):
        if r["yontem"] == "tek_hucre" and r["ay"] == "7" and r["deger"]:
            if r["il"] not in thi or r["yil"] > thi[r["il"]]["yil"]:
                thi[r["il"]] = r
    crops = {}
    for r in rows("official/medas_il.csv.gz"):
        if r["metric"] != "crop_production" or r["product"] not in PRODUCT.values():
            continue
        key = (r["province"], r["product"])
        if r["value"] and float(r["value"]) > 0:
            crops[key] = max(int(r["year"]), crops.get(key, 0))
    et0 = {}
    for row in rows("iklim/agera5_et0_il_yillik.csv.gz"):
        if (
            row["gosterge"] != "et0_toplam_mm"
            or row["yontem"] != "il_ortalamasi"
            or row["ay"]
            or not row["deger"]
        ):
            continue
        if row["il"] not in et0 or row["yil"] > et0[row["il"]]["yil"]:
            et0[row["il"]] = row
    research = pilots()
    for il in json.loads((ROOT / "config/il_merkezleri.json").read_text())["iller"]:
        name = il["ad"]
        climate = climates.get(name, {})
        for p in research:
            product = PRODUCT.get(p["id"])
            year = crops.get((name, product))
            animal = p["id"] in ANIMAL
            if animal:
                yeter = "kısmi" if climate else "yetersiz"
            else:
                yeter = "kısmi" if year and climate else "yetersiz"
            evap = et0.get(name, {}) if p["id"] in IRRIGATION else {}
            yield {
                "pilot": p["id"],
                "il": name,
                "plaka": il["plaka"],
                "urun": product,
                "son_pozitif_uretim_yili": year,
                "iklim_yili": climate.get("yil"),
                "yagis_mm": climate.get("yagis_toplam_mm"),
                "tmean_ort_c": climate.get("tmean_ort_c"),
                "iklim_notu": "AgERA5 model türevi; uygunluk kararı değildir"
                if climate
                else "iklim kaydı yok",
                "et0_yili": evap.get("yil"),
                "et0_mm": evap.get("deger"),
                "temmuz_THI_yili": thi.get(name, {}).get("yil")
                if p["id"] == 15
                else None,
                "temmuz_THI_model": thi.get(name, {}).get("deger")
                if p["id"] == 15
                else None,
                "toprak_verisi": name in soil,
                "toprak_notu": "SoilGrids model tahmini var"
                if name in soil
                else UNKNOWN,
                "tarihsel_sulama_2001": name in water,
                "su_mevcudiyeti": UNKNOWN,
                "hayvan_varligi": UNKNOWN if animal else "bitkisel pilot",
                "kucuk_uretici": UNKNOWN,
                "kooperatif": "protokol önerisi" if p["id"] == 16 else UNKNOWN,
                "yerli_uretim": UNKNOWN,
                "ithal_bagimliligi": UNKNOWN,
                "mevcut_ekipman": UNKNOWN,
                "servis_egitim": UNKNOWN,
                "mevzuat": UNKNOWN,
                "olcek_finans": UNKNOWN,
                "basarisizlik": p["risk"],
                "veri_yeterliligi": yeter,
                "uygunluk": "ön eleme" if yeter == "kısmi" else "veri yetersiz",
                "on_eleme": "ürün ve iklim kaydı eşleşti"
                if year and climate
                else "yerel veri gerekli",
                "hukum": "Saha ve ekonomi doğrulaması bekleniyor",
                "eksik": p["risk"],
            }


def cards():
    for rec in pilot_records():
        stage = "TRL bilinmiyor" if rec["trl"] == UNKNOWN else f"TRL {rec['trl']}"
        payload = {
            "name": rec["name"],
            "description": rec["problem"],
            "countries": [rec["country"]],
            "stage": stage,
            "record": rec,
        }
        yield knowledge.entry(
            "technology",
            f"agtech-pilot-{rec['pilot_id']:02}",
            payload,
            rec["sources"],
            "agtech",
        )


def csvout(path, rows):
    rows = iter(rows)
    first = next(rows)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=first)
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(rows)


def report(out, day, database=None):
    out.mkdir(parents=True, exist_ok=True)
    entries = list(cards())
    save(out / "teknoloji_kartlari.json", entries)
    if database:
        knowledge.store(database, entries, day)
    csvout(out / "il_pilot_on_elemesi.csv", province_matrix())
    plan = research_network.plan(day, topics=("technology",))
    queries = {
        "tr": "tarım teknolojisi saha denemesi",
        "en": "agricultural technology field trial",
        "de": "Agrartechnik Feldversuch",
        "fr": "technologie agricole essai au champ",
        "es": "tecnología agrícola ensayo de campo",
        "pt": "tecnologia agrícola ensaio de campo",
        "zh": "农业技术 田间试验",
        "ja": "農業技術 圃場試験",
        "ko": "농업 기술 현장 실증",
    }
    save(
        out / "kesif_plani.json",
        {"router": plan, "languages": queries, "publish_enabled": False},
    )
    from app.agtech_records import counts

    save(out / "sayim.json", counts())
    from app import agtech_turkiye as tk

    snap = json.loads(tk.SNAPSHOT.read_text()) if tk.SNAPSHOT.exists() else None
    cfg = tk.config()
    rows = tk.gaps(pilot_records(), snap, cfg)
    tk.write(out, rows, tk.summary(rows, snap), cfg, tk.adapt_for(rows, database), tk.feasibility_for(database))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--db", type=Path)
    parser.add_argument(
        "--economic-case", type=Path, help="Kaynaklı senaryoların JSON listesi"
    )
    args = parser.parse_args()
    report(args.output, args.date, args.db)
    if args.economic_case:
        cases = json.loads(args.economic_case.read_text())
        save(
            args.output / "ekonomi.json", [{**c, "results": scenario(c)} for c in cases]
        )
