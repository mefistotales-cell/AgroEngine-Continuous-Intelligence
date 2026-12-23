"""Patent ve açık kaynak takibi. Anahtar isteyen servis çağrılmaz. Yayın yok."""

import json
import re
from collections import Counter
from urllib.parse import quote, urlencode

from app import robots_gate
from app.agtech_discovery import AGENT, fetch as default_fetch
from app.agtech_evidence import evidence
from app.agtech_records import UNKNOWN, load_config
from app.comparison.gaps import valid_source
from app.yanit import kayitlar

FAMILY_FIELDS = ("patent_family", "study_group", "version_of", "doi", "canonical_url")


def providers():
    return load_config()["providers"]


def provider(name):
    for row in providers():
        if row["name"] == name:
            return row
    raise KeyError(name)


def _fail(reason):
    return {"ok": False, "reason": reason, "records": []}


def _allowed(url, fetch):
    rules = robots_gate.rules_for(url, fetch)
    if not rules.can_fetch(AGENT, url):
        return False
    return True


def _load(url, fetch):
    if not _allowed(url, fetch):
        return None, "robots erişimi yok"
    try:
        raw = fetch(url)
    except PermissionError as exc:
        return None, str(exc)
    except (OSError, ValueError) as exc:
        return None, type(exc).__name__
    try:
        return json.loads(raw), ""
    except (TypeError, ValueError):
        return None, "yanıt ayrışmadı"


def _blank_ip(**fields):
    base = {
        "patent_status": UNKNOWN,
        "license": UNKNOWN,
        "hardware_cost": UNKNOWN,
        "maintenance": UNKNOWN,
        "commercialisation_limits": UNKNOWN,
        "status": "aday",
    }
    base.update(fields)
    return base


def github_search(query, fetch=None, per_page=5):
    """Herkese açık depo araması. Lisans boşsa bilinmiyor."""
    fetch = fetch or default_fetch
    if not str(query).strip():
        raise ValueError("Sorgu boş olamaz")
    if not 1 <= per_page <= 10:
        raise ValueError("per_page 1-10")
    row = provider("GitHub")
    if row["access"] != "genel_api":
        return _fail(row["reason"])
    url = row["endpoint"] + "?" + urlencode({"q": query, "per_page": per_page, "sort": "updated"})
    payload, reason = _load(url, fetch)
    if payload is None:
        return _fail(reason)
    records = []
    for item in payload.get("items") or []:
        html = item.get("html_url") or ""
        if not valid_source(html):
            continue
        license_info = item.get("license") or {}
        spdx = license_info.get("spdx_id") if isinstance(license_info, dict) else None
        records.append(
            _blank_ip(
                name=item.get("full_name") or UNKNOWN,
                url=html,
                description=item.get("description") or "",
                license=spdx or UNKNOWN,
                updated=item.get("updated_at") or UNKNOWN,
                provider="GitHub",
                kind="acik_kaynak",
            )
        )
    return {"ok": True, "reason": "", "records": records}


def zenodo_search(query, fetch=None, size=5):
    """Zenodo salt okuma. Kayıt gönderilmez."""
    fetch = fetch or default_fetch
    if not str(query).strip():
        raise ValueError("Sorgu boş olamaz")
    row = provider("Zenodo")
    url = row["endpoint"] + "?" + urlencode({"q": query, "size": size})
    payload, reason = _load(url, fetch)
    if payload is None:
        return _fail(reason)
    records = []
    for hit in kayitlar(payload, "hits", "hits"):
        meta = hit.get("metadata") or {}
        doi = meta.get("doi") or ""
        link = "https://doi.org/" + doi if doi and not doi.startswith("http") else doi
        if not valid_source(link):
            continue
        license_id = (meta.get("license") or {}).get("id") if isinstance(meta.get("license"), dict) else None
        records.append(
            _blank_ip(
                name=meta.get("title") or UNKNOWN,
                url=link,
                license=license_id or UNKNOWN,
                provider="Zenodo",
                kind="acik_kaynak",
                description="",
            )
        )
    return {"ok": True, "reason": "", "records": records}


def crossref_search(query, fetch=None, rows=5):
    fetch = fetch or default_fetch
    row = provider("Crossref")
    url = row["endpoint"] + "?" + urlencode({"query": query, "rows": rows})
    payload, reason = _load(url, fetch)
    if payload is None:
        return _fail(reason)
    records = []
    for item in kayitlar(payload, "message", "items"):
        doi = item.get("DOI") or ""
        link = item.get("URL") or ("https://doi.org/" + doi if doi else "")
        if not valid_source(link):
            continue
        title = item.get("title") or []
        records.append(
            {
                "name": title[0] if title else UNKNOWN,
                "url": link,
                "doi": doi.lower() if doi else UNKNOWN,
                "provider": "Crossref",
                "kind": "literatur",
                "status": "bibliyografik_aday",
            }
        )
    return {"ok": True, "reason": "", "records": records}


def doaj_search(query, fetch=None, page_size=5):
    fetch = fetch or default_fetch
    row = provider("DOAJ")
    url = row["endpoint"] + quote(query) + "?" + urlencode({"page": 1, "pageSize": page_size})
    payload, reason = _load(url, fetch)
    if payload is None:
        return _fail(reason)
    records = []
    for item in payload.get("results") or []:
        bib = item.get("bibjson") or {}
        link = ""
        for ident in bib.get("identifier") or []:
            if ident.get("type") == "doi" and ident.get("id"):
                link = "https://doi.org/" + ident["id"]
                break
        if not link:
            for ref in bib.get("link") or []:
                if valid_source(ref.get("url", "")):
                    link = ref["url"]
                    break
        if not valid_source(link):
            continue
        records.append(
            {
                "name": bib.get("title") or UNKNOWN,
                "url": link,
                "provider": "DOAJ",
                "kind": "literatur",
                "status": "bibliyografik_aday",
            }
        )
    return {"ok": True, "reason": "", "records": records}


def semantic_scholar_search(query, fetch=None, limit=5):
    fetch = fetch or default_fetch
    row = provider("Semantic Scholar")
    url = row["endpoint"] + "?" + urlencode(
        {"query": query, "limit": limit, "fields": "title,externalIds,url"}
    )
    payload, reason = _load(url, fetch)
    if payload is None:
        return _fail(reason)
    records = []
    for item in payload.get("data") or []:
        ids = item.get("externalIds") or {}
        doi = ids.get("DOI") or ""
        link = item.get("url") or ("https://doi.org/" + doi if doi else "")
        if not valid_source(link):
            continue
        records.append(
            {
                "name": item.get("title") or UNKNOWN,
                "url": link,
                "doi": doi.lower() if doi else UNKNOWN,
                "provider": "Semantic Scholar",
                "kind": "literatur",
                "status": "bibliyografik_aday",
            }
        )
    return {"ok": True, "reason": "", "records": records}


SEARCHERS = {
    "GitHub": github_search,
    "Zenodo": zenodo_search,
    "Crossref": crossref_search,
    "DOAJ": doaj_search,
    "Semantic Scholar": semantic_scholar_search,
}


def search(name, query, fetch=None):
    """Açık sağlayıcıyı çağırır. Kapalı sağlayıcıda ağa çıkılmaz."""
    row = provider(name)
    if row["access"] != "genel_api" or name not in SEARCHERS:
        return _fail(row["reason"])
    if row.get("publish") is not False:
        raise ValueError("Yayın kapalı olmalı")
    return SEARCHERS[name](query, fetch=fetch)


def _key_text(value):
    return " ".join(str(value).strip().casefold().split())


def _doi(value):
    key = _key_text(value)
    return key.removeprefix("https://doi.org/").removeprefix("doi:")


def family_key(record):
    """Aile ve çalışma sürümü belgeyle birleşir. Benzer başlık tek başına birleşmez."""
    if record.get("patent_family"):
        return ("patent_ailesi", _key_text(record["patent_family"]))
    if record.get("study_group"):
        return ("calisma", _key_text(record["study_group"]))
    if record.get("version_of"):
        return ("doi", _doi(record["version_of"]))
    if record.get("doi"):
        return ("doi", _doi(record["doi"]))
    if record.get("type") == "haber":
        if record.get("canonical_url"):
            return ("haber", _key_text(record["canonical_url"]))
        if record.get("title"):
            return ("haber_baslik", _key_text(record["title"]))
    for field in FAMILY_FIELDS:
        if record.get(field):
            return (field, _key_text(record[field]))
    return None


def collapse(records):
    """Patent ailesi, çalışma sürümü ve haber adresini teke indirir."""
    groups = {}
    order = []
    removed = Counter()
    for record in records:
        checked = evidence(record)
        key = family_key(checked)
        if key is None:
            key = ("tekil", str(id(checked)))
        if key not in groups:
            groups[key] = []
            order.append(key)
        else:
            removed[key[0]] += 1
        groups[key].append(checked)
    return {
        "groups": [groups[key] for key in order],
        "removed": dict(removed),
        "kept": len(order),
    }


def cost_change(before, after):
    """Aynı birim ve para biriminde iki kaynaklı değer. Eksik değer hesaplanmaz."""
    for row in (before, after):
        if not valid_source(row.get("source", "")):
            raise ValueError("Maliyet değişimi kaynak ister")
        if row.get("unit") in (None, "") or row.get("currency") in (None, ""):
            raise ValueError("Birim ve para birimi gerekli")
        if row.get("value") in (None, UNKNOWN):
            return {"durum": UNKNOWN, "fark": None}
    if before["unit"] != after["unit"] or before["currency"] != after["currency"]:
        return {"durum": "karşılaştırılamaz", "fark": None, "neden": "birim veya para birimi farklı"}
    return {
        "durum": "hesaplanan",
        "fark": after["value"] - before["value"],
        "unit": before["unit"],
        "currency": before["currency"],
        "sources": [before["source"], after["source"]],
    }


def failed_trials(records):
    """Yalnız açıkça başarısız diye işaretlenmiş saha kayıtları."""
    out = []
    for record in records:
        if record.get("type") not in {"saha denemesi", "saha karşılaştırması"}:
            continue
        if record.get("outcome") != "başarısız":
            continue
        if not valid_source(record.get("source", "")):
            continue
        out.append(evidence(record))
    return out


# ---------------------------------------------------------------------------
# V7 §13-14: patent kayıt standardı. Yalnız künye ve kaynaklı kanıt tutulur; ihlale yönelik öneri üretilmez.
# Başvuru, tescil, prototip ve çalışan ticari ürün ayrı alanlardır; patent kaydı tek başına ürün ya da başarı sayılmaz.
IPC_TARIM = {"A01B": "Toprak işleme", "A01C": "Ekim ve gübreleme", "A01D": "Hasat", "A01F": "Hasat sonrası işlemler",
             "A01G": "Bitki yetiştirme ve bahçecilik", "A01J": "Süt üretim ekipmanları", "A01K": "Hayvan yetiştiriciliği",
             "A23K": "Hayvan yemleri", "C05": "Gübreler"}
IPC_GENIS = {"G06V": "Görüntü tanıma", "G01N": "Madde ve numune analizleri", "G05D": "Otomatik kontrol sistemleri",
             "B25J": "Robotik sistemler"}
HUKUKI_DURUM = {"başvuru", "tescil", "geri çekildi", "reddedildi", "süresi doldu", "düştü", UNKNOWN}
TARIM_SOZCUKLERI = ("agri", "farm", "crop", "plant", "soil", "harvest", "livestock", "cattle", "dairy", "milk", "poultry",
                    "animal", "feed", "greenhouse", "irrigat", "seed", "fruit", "tarım", "hayvan", "bitki", "toprak", "sera")
_IPC = re.compile(r"^[A-H]\d{2}[A-Z](?: ?\d{1,4}/\d{1,6})?$")


def ipc_sinifi(kod):
    """'A01B 79/00' → 'A01B'; C05 ailesinde üç karakter. Geçersiz kod ValueError."""
    kod = " ".join(str(kod).split()).upper()
    if not _IPC.match(kod):
        raise ValueError(f"IPC/CPC kodu geçersiz: {kod}")
    return "C05" if kod.startswith("C05") else kod[:4]


def tarimla_ilgili(siniflar, metin=""):
    """Tarım sınıfı varsa evet; yalnız geniş sınıf (G06V, G01N, G05D, B25J) varsa başlık/özette tarım sözcüğü aranır."""
    if any(s in IPC_TARIM for s in siniflar):
        return True
    if any(s in IPC_GENIS for s in siniflar):
        m = str(metin).casefold()
        return any(w in m for w in TARIM_SOZCUKLERI)
    return False


def patent_record(raw):
    """V7 §14 patent kaydı. Bilinmeyen alan 'bilinmiyor' kalır; kaynak ve aile zorunlu."""
    if not valid_source(raw.get("source") or ""):
        raise ValueError("Patent kaydı https kaynak adresi ister")
    numara = str(raw.get("publication_number") or "").strip()
    aile = str(raw.get("patent_family") or "").strip()
    if not numara or not aile:
        raise ValueError("Yayın numarası ve patent ailesi zorunlu (aile, ülke tekrarlarını tekilleştirir)")
    durum = raw.get("legal_status") or UNKNOWN
    if durum not in HUKUKI_DURUM:
        raise ValueError("Hukuki durum tanımsız")
    siniflar = sorted({ipc_sinifi(k) for k in (raw.get("ipc") or []) + (raw.get("cpc") or [])})
    metin = f"{raw.get('title', '')} {raw.get('abstract', '')}"
    kanit = {}
    for alan in ("prototype_evidence", "commercial_evidence", "publication_link"):
        v = raw.get(alan)
        if v in (None, "", UNKNOWN):
            kanit[alan] = UNKNOWN
        elif not valid_source(v):
            raise ValueError(f"{alan}: https kaynak olmalı")
        else:
            kanit[alan] = v
    rec = {"publication_number": numara, "application_number": raw.get("application_number") or UNKNOWN,
           "patent_family": aile, "applicants": list(raw.get("applicants") or []), "inventors": list(raw.get("inventors") or []),
           "country": raw.get("country") or UNKNOWN, "filing_date": raw.get("filing_date") or UNKNOWN,
           "publication_date": raw.get("publication_date") or UNKNOWN, "legal_status": durum,
           "ipc_cpc": siniflar, "siniflar": {s: IPC_TARIM.get(s) or IPC_GENIS.get(s) for s in siniflar if s in IPC_TARIM or s in IPC_GENIS},
           "tarimla_ilgili": tarimla_ilgili(siniflar, metin),
           "problem": raw.get("problem") or UNKNOWN, "innovation": raw.get("innovation") or UNKNOWN,
           "subject": raw.get("subject") or UNKNOWN, "turkey_link": raw.get("turkey_link") or UNKNOWN,
           **kanit, "source": raw["source"], "type": "patent", "status": "aday",
           "asama": ("ticari ürün kanıtı" if kanit["commercial_evidence"] != UNKNOWN else
                     "prototip kanıtı" if kanit["prototype_evidence"] != UNKNOWN else
                     "tescil" if durum == "tescil" else "başvuru" if durum == "başvuru" else UNKNOWN),
           "ihlal_onerisi": "üretilmez"}
    return rec


def aile_sayimi(records):
    """Aynı patent ailesinin farklı ülke yayınları tek sayılır; tarımla ilgisiz kayıt ayrı sayılır."""
    aileler, ilgisiz = {}, set()
    for r in records:
        key = _key_text(r["patent_family"])
        if r.get("tarimla_ilgili"):
            aileler.setdefault(key, []).append(r["publication_number"])
        else:
            ilgisiz.add(key)
    ilgisiz -= set(aileler)
    return {"aile": len(aileler), "yayin": sum(len(v) for v in aileler.values()), "tarimla_ilgisiz_aile": len(ilgisiz),
            "not": "Patent sayısındaki artış tek başına teknoloji başarısı değildir."}
