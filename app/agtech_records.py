"""Teknoloji kayıt şeması. Eksik ölçüler 'bilinmiyor' kalır; sayı uydurulmaz."""

import json
import math
from pathlib import Path

from app.comparison.decision import answers
from app.comparison.gaps import valid_source

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/agtech"
UNKNOWN = "bilinmiyor"
ORIGINS = {"bağımsız saha", "üretici beyanı", "model", "kurum kaydı"}
ADVICE = "verilmez"
# 1-35 ilk kapsam; 36-39 V7 talimatı §3 (hassas ekim, dijital ikiz, gıda işleme otomasyonu, karar destek yazılımı).
AREA_COUNT = 39
# V7 §5 ve §14: prototip, saha denemesi ve ticari kullanım ayrı tutulur; patent başvurusu ürün sayılmaz.
PROTOTYPE_STATES = {"kavram", "laboratuvar prototipi", "saha prototipi", "ön seri", "ticari ürün", UNKNOWN}

# Birincil alan ve ek alanlar. Ekonomik sayı içermez.
PILOT_AREA = {
    1: (7, (2,)),
    2: (8, (35,)),
    3: (5, ()),
    4: (12, (4,)),
    5: (11, ()),
    6: (3, ()),
    7: (14, ()),
    8: (20, (7,)),
    9: (21, ()),
    10: (29, ()),
    11: (23, ()),
    12: (13, (2,)),
    13: (25, ()),
    14: (24, ()),
    15: (34, ()),
    16: (31, ()),
    17: (35, (7,)),
    18: (28, ()),
    19: (34, ()),
    20: (32, ()),
}
SPECIES = {
    1: "narenciye",
    4: "buğday",
    5: "portakal",
    6: "şeker pancarı",
    7: "domates",
    8: "şeker pancarı",
    10: "domates",
    11: "zeytin",
    12: "domates",
    13: "süt sığırı",
    14: "süt sığırı",
    15: "süt sığırı",
    19: "kiraz",
}
LIVESTOCK_PILOTS = {13, 14, 15}
AREA_NOTE = {
    15: "Sıcaklık stresi erken uyarı alanına bağlandı. Hastalık tanısı değildir.",
    16: "Ortak makine havuzu dijital yönetim alanına bağlandı.",
    13: "Teknoloji katmanı kaydıdır. Yemleme ekonomisi ayrı hayvancılık işindedir.",
    14: "Teknoloji katmanı kaydıdır. Sağım ekonomisi ayrı hayvancılık işindedir.",
}
TEXT_FIELDS = (
    "country",
    "developer",
    "research_date",
    "principle",
    "climate_land",
    "turkey_fit",
    "patent_status",
    "license",
    "maintenance",
    "commercialisation_limits",
    "labour_need",
    "quality_effect",
    "farm_scale",
    "uncertainties",
    "field_trial",
    "commercial_use",
)
MEASURES = (
    "capex",
    "opex",
    "water_saving",
    "energy_saving",
    "input_saving",
    "yield_gain",
    "payback",
    "labour_saving",
)


def load_config():
    data = json.loads((ROOT / "config/agtech.json").read_text())
    if data.get("publish_enabled") is not False:
        raise ValueError("Yayın kapalı olmalı")
    weights = data["weights"]
    if sum(weights.values()) != 100:
        raise ValueError("Puan ağırlıkları 100 olmalı")
    if len(data["areas"]) != AREA_COUNT or len(set(data["areas"])) != AREA_COUNT:
        raise ValueError(f"{AREA_COUNT} teknoloji alanı gerekli")
    return data


def areas():
    return list(load_config()["areas"])


def _text(value):
    if value in (None, "", UNKNOWN):
        return UNKNOWN
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Metin alanı boş olamaz")
    return value.strip()


def measure(value, field):
    """Kaynaklı ölçü ya da bilinmiyor. Çıplak sayı kabul edilmez."""
    if value in (None, "", UNKNOWN):
        return UNKNOWN
    if not isinstance(value, dict):
        raise ValueError(f"{field}: kaynaklı ölçü ya da bilinmiyor olmalı")
    for key in ("value", "unit", "source", "origin"):
        if value.get(key) in (None, ""):
            raise ValueError(f"{field}: {key} gerekli")
    number = value["value"]
    if isinstance(number, bool) or not isinstance(number, (int, float)) or not math.isfinite(number):
        raise ValueError(f"{field}: sonlu sayı gerekli")
    if value["origin"] not in ORIGINS:
        raise ValueError(f"{field}: köken tanımsız")
    if not valid_source(value["source"]):
        raise ValueError(f"{field}: geçerli https kaynak gerekli")
    return {
        "value": number,
        "unit": str(value["unit"]),
        "source": value["source"],
        "origin": value["origin"],
    }


def trl_value(trl, basis=None, source=None):
    """1-9 tam sayı ve dayanak, ya da bilinmiyor."""
    if trl in (None, "", UNKNOWN):
        return UNKNOWN
    if type(trl) is not int or not 1 <= trl <= 9:
        raise ValueError("TRL 1-9 tam sayı ya da bilinmiyor olmalı")
    if not basis or not valid_source(source or ""):
        raise ValueError("TRL dayanağı ve kaynağı birlikte girilmeli")
    return trl


def market_guard(trl, market_product, study_type=None):
    """Kağıt üzerindeki prototip pazar ürünü olarak yazılamaz."""
    if not market_product:
        return False
    early = trl == UNKNOWN or trl < 8
    weak = study_type in {
        "laboratuvar",
        "derleme",
        "haber",
        "şirket beyanı",
        "modelleme",
        "patent",
    }
    if early or weak:
        raise ValueError("Bu kayıt pazar ürünü olarak yazılamaz")
    return True


def investment_gate(scored, trl):
    """Eksik kanıtta bağlayıcı tavsiye yok. Tam puanda da karar editördedir."""
    if scored.get("total") is None or trl == UNKNOWN:
        reason = "Eksik ölçüt veya TRL bilinmiyor. Yatırım tavsiyesi verilmez."
    else:
        reason = "Puan göstergedir. Bağlayıcı yatırım kararı editördedir."
    return {"yatirim_tavsiyesi": ADVICE, "gerekce": reason}


def olgunluk_from_trl(trl, source, basis):
    """Doğrusal TRL ölçeği: puan = yuvarlak(TRL * 10 / 9). Bilinmiyorsa boş."""
    checked = trl_value(trl, basis, source)
    if checked == UNKNOWN:
        return None
    points = round(checked * 10 / 9)
    return {
        "points": points,
        "source": source,
        "reason": f"TRL {checked} için doğrusal ölçek {points}/10. Dayanak: {basis}",
    }


def technology_record(raw):
    sources = sorted(set(raw.get("sources") or []))
    if not sources or any(not valid_source(s) for s in sources):
        raise ValueError("Teknoloji kaydı en az bir https kaynak ister")
    name = _text(raw.get("name"))
    if name == UNKNOWN:
        raise ValueError("Teknoloji adı gerekli")
    area_id = raw.get("area_id")
    names = areas()
    if type(area_id) is not int or not 1 <= area_id <= AREA_COUNT:
        raise ValueError(f"Alan 1-{AREA_COUNT} olmalı")
    trl = trl_value(raw.get("trl"), raw.get("trl_basis"), raw.get("trl_source"))
    study_type = raw.get("study_type")
    market = market_guard(trl, bool(raw.get("market_product")), study_type)
    prototype = raw.get("prototype_status") or UNKNOWN
    if prototype not in PROTOTYPE_STATES:
        raise ValueError("prototype_status tanımsız")
    if prototype == "ticari ürün" and not market:
        raise ValueError("Ticari ürün yalnız pazar ürünü koşulu (TRL 8+, güçlü çalışma) sağlanınca yazılır")
    record = {
        "name": name,
        "area_id": area_id,
        "area": names[area_id - 1],
        "extra_areas": [names[i - 1] for i in raw.get("extra_areas") or []],
        "area_note": raw.get("area_note") or "",
        "pilot_id": raw.get("pilot_id"),
        "country": _text(raw.get("country")),
        "developer": _text(raw.get("developer")),
        "research_date": _text(raw.get("research_date")),
        "problem": _text(raw.get("problem")),
        "principle": _text(raw.get("principle")),
        "use_area": _text(raw.get("use_area")),
        "species": _text(raw.get("species")),
        "trl": trl,
        "trl_basis": raw.get("trl_basis") or "",
        "market_product": market,
        "prototype_status": prototype,
        "field_trial": _text(raw.get("field_trial")),
        "commercial_use": _text(raw.get("commercial_use")),
        "climate_land": _text(raw.get("climate_land")),
        "turkey_fit": _text(raw.get("turkey_fit")),
        "evidence_level": _text(raw.get("evidence_level")),
        "patent_status": _text(raw.get("patent_status")),
        "license": _text(raw.get("license")),
        "maintenance": _text(raw.get("maintenance")),
        "commercialisation_limits": _text(raw.get("commercialisation_limits")),
        "labour_need": _text(raw.get("labour_need")),
        "quality_effect": _text(raw.get("quality_effect")),
        "farm_scale": _text(raw.get("farm_scale")),
        "uncertainties": _text(raw.get("uncertainties")),
        "negative_results": _text(raw.get("negative_results")),
        "pilot_region": _text(raw.get("pilot_region")),
        "claim_class": raw.get("claim_class") or UNKNOWN,
        "source_check": raw.get("source_check") or "yeniden_okunmadi",
        "layer": raw.get("layer") or "teknoloji",
        "sources": sources,
        "yatirim_tavsiyesi": ADVICE,
    }
    for field in MEASURES:
        record[field] = measure(raw.get(field), field)
    if record["problem"] == UNKNOWN:
        raise ValueError("Çözülen problem yazılmalı ya da kaydın adı problem alanına konmamalı")
    return record


def source_reviews():
    """Yeniden okunmuş pilot kaynakları (`kaynak_dogrulama.json`). Ölçü ve TRL yalnız buradan gelir."""
    path = DATA / "kaynak_dogrulama.json"
    if not path.exists():
        return {}
    rows = json.loads(path.read_text(encoding="utf-8"))["pilotlar"]
    out = {}
    for row in rows:
        if row["pilot_id"] in out:
            raise ValueError(f"Pilot {row['pilot_id']} iki kez doğrulanmış")
        if row["pilot_metniyle"] not in {"tutuyor", "kismen", "tutmuyor"}:
            raise ValueError("pilot_metniyle: tutuyor, kismen ya da tutmuyor")
        if not row.get("okunan") or any(not valid_source(u) for u in row["okunan"]):
            raise ValueError("Okunan adres gerekli")
        out[row["pilot_id"]] = row
    return out


def pilot_records():
    """20 pilot protokolünden şemalı kayıt. Ekonomik alanlar, kaynağı yeniden okunmadıkça bilinmiyor kalır."""
    pilots = json.loads((DATA / "pilots.json").read_text())
    reviews = source_reviews()
    out = []
    for pilot in pilots:
        pid = pilot["id"]
        area_id, extra = PILOT_AREA[pid]
        negative = UNKNOWN
        if pid == 14:
            negative = "Kaynak metninde genel kârlılık göstergelerinde sistemler arası anlamlı fark bulunmadığı yazılı."
        raw = {
            "name": pilot["name"],
            "area_id": area_id,
            "extra_areas": extra,
            "area_note": AREA_NOTE.get(pid, ""),
            "pilot_id": pid,
            "problem": pilot["finding"],
            "use_area": pilot["design"],
            "species": SPECIES.get(pid, UNKNOWN),
            "evidence_level": "kaynaklı ön inceleme",
            "uncertainties": pilot["risk"],
            "negative_results": negative,
            "pilot_region": pilot["region"],
            "sources": [pilot["source"]],
            "layer": "teknoloji",
            "source_check": "yeniden_okunmadi",
            "claim_class": UNKNOWN,
        }
        review = reviews.get(pid)
        if review:
            if review["kaynak"] != pilot["source"]:
                raise ValueError(f"Pilot {pid}: doğrulanan kaynak pilot kaynağı değil")
            raw.update({
                "source_check": "yeniden_okundu",
                "sources": sorted({pilot["source"], *review["okunan"]}),
                "trl": review.get("trl"),
                "trl_basis": review.get("trl_dayanagi"),
                "trl_source": review["okunan"][0],
                "study_type": review.get("calisma_turu"),
                "evidence_level": f"kaynak yeniden okundu ({review['calisma_turu']}); pilot metniyle {review['pilot_metniyle']}",
                **review.get("olculer", {}),
            })
        out.append(technology_record(raw))
    return out


def quoted_claims():
    rows = json.loads((DATA / "quoted_claims.json").read_text())
    for row in rows:
        if row.get("reverified") is not False or row.get("counts_as_measurement") is not False:
            raise ValueError("Yeniden okunmamış alıntı ölçüm sayılmaz")
        if not valid_source(row["source"]):
            raise ValueError("Alıntı kaynağı geçersiz")
        if row["value"] is not None and not isinstance(row["value"], (int, float)):
            raise ValueError("Alıntı değeri sayı ya da boş olmalı")
        if isinstance(row["value"], bool):
            raise ValueError("Alıntı değeri sayı ya da boş olmalı")
    return rows


def decision_sheet(project):
    """Altı soru. Kanıtsız yatırım ve Çukurova hedefi 'kanıt gerekli' kalır."""
    gap = {"topic": "technology", "confidence": "düşük"}
    failure = {"text": project["risk"], "source": project["source"]}
    return answers(gap, {"failure_note": failure}, None, None, project["experts"], None, False)


def format_questions(sheet):
    lines = ["## Altı soru", ""]
    for item in sheet["questions"]:
        detail = item.get("needed") or item.get("answer") or ""
        lines.append(f"- {item['question']} Durum: {item['status']}. {detail}")
    lines.append("")
    lines.append(
        f"Kanıtla cevaplanan soru: {sheet['answered']}/{sheet['total']}. "
        "Sayısal olasılık yazılmaz."
    )
    return "\n".join(lines)


def institution_channels(entry):
    """Kurum alt bölümleri eşleştirilmeden bilinmiyor kalır."""
    config = load_config()
    return {
        "name": entry["name"],
        "group": entry["group"],
        "status": entry["status"],
        "aday_sayfalar": entry.get("pages") or [],
        "bolumler": {name: UNKNOWN for name in config["channels"]},
    }


def turkey_tracks(readings):
    """Tez adayı ticari ürün sayılmaz."""
    config = load_config()
    buckets = {name: [] for name in config["turkey_tracks"]}
    for row in readings:
        url = row.get("url") or ""
        if "tezara.org/theses/" in url or "tez.yok.gov.tr" in url:
            buckets["ticarilesmemis_arastirma"].append(
                {
                    "title": row["title"],
                    "url": url,
                    "ticari_durum": UNKNOWN,
                    "durum": "tez adayı",
                }
            )
    return buckets


def counts():
    """Doğrulanmış kayıt ile adayı ayırır. Hedef tutmasa da sayı şişirilmez."""
    from app.agtech_catalog import shortlist

    records = pilot_records()
    claims = quoted_claims()
    snapshot = json.loads((DATA / "openalex_snapshot.json").read_text())
    queue = list(shortlist(snapshot["records"], "2026-12-09"))
    venues = json.loads((DATA / "openalex_venues.json").read_text())
    discovery = json.loads((DATA / "source_discovery.json").read_text())
    projects = json.loads((DATA / "projects.json").read_text())
    # Yalnız bu turda gerçekten açılıp okunan adresler sayılır; açılamayan pilot adresi sayılmaz.
    verified_sources = {u for row in source_reviews().values() for u in row["okunan"]}
    measured = sum(1 for rec in records for field in MEASURES if rec[field] != UNKNOWN)
    known_trl = sum(1 for rec in records if rec["trl"] != UNKNOWN)
    return {
        "teknoloji_kaydi": len(records),
        "olculmus_alan": measured,
        "trl_bilinen": known_trl,
        "dogrulanmis_teknoloji_kaynagi": len(verified_sources),
        "yeniden_okunmamis_alinti": len(claims),
        "bibliyografik_aday": len(queue),
        "openalex_doi": len(snapshot["records"]),
        "mecra_kimligi": len(venues),
        "kesif_satiri": len(discovery),
        "pilot_protokolu": len(records),
        "proje_fisi": len(projects),
        "il_on_eleme_satiri": 81 * len(records),
        "hedef_kaynak": 300,
        "hedef_konu": 500,
        "hedef_kayit": 1000,
        "hedef_pilot": 20,
        "hedef_il": 81,
        "hedef_proje": 10,
        "publish_enabled": False,
    }


if __name__ == "__main__":
    print(json.dumps(counts(), ensure_ascii=False, indent=2))
