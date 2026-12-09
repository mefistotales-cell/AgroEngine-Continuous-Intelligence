"""İnceleme kayıtlarının olgunluk, bağımsız kanıt ve aile kimliği kontrolleri."""

import unicodedata
from app.comparison.gaps import valid_source

STUDY_TYPES = {
    "şirket beyanı",
    "haber",
    "laboratuvar",
    "saha denemesi",
    "saha karşılaştırması",
    "derleme",
    "patent",
    "kurum projesi",
    "modelleme",
    "işletme kaydı",
}


def evidence(record):
    if record["type"] not in STUDY_TYPES or not valid_source(record["source"]):
        raise ValueError("Kaynak türü veya adresi geçersiz")
    trl = record.get("trl")
    if trl is not None:
        if type(trl) is not int or not 1 <= trl <= 9 or not record.get("trl_basis"):
            raise ValueError("TRL ve dayanak birlikte girilmeli")
        if trl >= 6 and record["type"] not in {
            "saha denemesi",
            "saha karşılaştırması",
            "işletme kaydı",
        }:
            raise ValueError("Saha düzeyi için saha kanıtı gerekli")
        if trl >= 8 and not record.get("operational_evidence"):
            raise ValueError("Operasyonel kullanımı belgeleyin")
    independent = record.get("independence") == "doğrulandı" and record["type"] in {
        "saha denemesi",
        "saha karşılaştırması",
        "işletme kaydı",
        "laboratuvar",
        "derleme",
    }
    return {**record, "independent_evidence": independent}


def identity(record):
    # Belgesiz aile veya çalışma ilişkisi kurulmaz. Benzer başlık ayrı inceleme gerektirir.
    for field in ("patent_family", "study_group", "doi", "canonical_url", "source"):
        if record.get(field):
            key = unicodedata.normalize("NFC", record[field].strip())
            if field == "doi":
                key = key.lower().removeprefix("https://doi.org/").removeprefix("doi:")
            return field, key
    raise ValueError("Kaynak kimliği eksik")


def group(records):
    groups = {}
    for record in records:
        groups.setdefault(identity(record), []).append(evidence(record))
    return list(groups.values())
