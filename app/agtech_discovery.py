"""OpenAlex bibliyografik keşfi. Tam metin ve sağlayıcı siteleri indirilmez."""

import argparse
import json
import os
import tempfile
import time
from datetime import date
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app import robots_gate
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a

ROOT = Path(__file__).resolve().parents[1]
AGENT = "AgroEngine-Technology/1.0"
QUERIES = [
    "irrigation scheduling",
    "soil moisture sensor",
    "weed detection",
    "variable rate nitrogen",
    "citrus harvesting",
    "robotic weeding",
    "greenhouse energy",
    "solar irrigation",
    "agrivoltaic",
    "tomato postharvest",
    "olive pruning residues",
    "plant disease detection",
    "precision feeding dairy",
    "automatic milking",
    "cooling dairy cows",
    "machinery sharing",
    "open source irrigation",
    "cold chain monitoring",
    "orchard frost",
    "farm management information system",
]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url):
    request = Request(openalex_url(url), headers={"User-Agent": AGENT})
    try:
        with build_opener(NoRedirect()).open(request, timeout=30) as response:
            return response.read()
    except HTTPError as exc:
        if exc.code in (401, 403, 429):
            raise PermissionError("Erişim veya kota engeli") from exc
        raise


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf8", dir=path.parent, delete=False
    ) as tmp:
        json.dump(data, tmp, ensure_ascii=False, indent=1)
        tmp.write("\n")
    os.replace(tmp.name, path)


def discover(out, limit=100, since=None, terms=None, pause=1, fetch=fetch):
    if not 1 <= limit <= 100:
        raise ValueError("limit 1–100")
    terms = list(QUERIES if terms is None else terms)
    if not terms:
        raise ValueError("sorgu yok")
    results, errors = {}, []
    for index, term in enumerate(terms, 1):
        params = {
            "filter": "title.search:" + term,
            "per_page": limit,
            "select": "id,doi,title,publication_date,primary_location,authorships,is_retracted,type",
        }
        if since:
            params["filter"] += (
                ",from_publication_date:" + date.fromisoformat(since).isoformat()
            )
            params["sort"] = "publication_date:desc"
        url = "https://api.openalex.org/works?" + urlencode(params)
        if not robots_gate.rules_for(url, fetch).can_fetch(AGENT, url):
            errors.append([index, "robots erişimi doğrulanamadı"])
            break
        try:
            works = json.loads(fetch(url))["results"]
        except PermissionError as exc:
            errors.append([index, str(exc)])
            break
        except (OSError, ValueError, KeyError) as exc:
            errors.append([index, type(exc).__name__])
            continue
        for work in works:
            if work.get("is_retracted") or not work.get("doi") or not work.get("title"):
                continue
            key = work["doi"].lower()
            if key not in results:
                loc = work.get("primary_location") or {}
                source = loc.get("source") or {}
                results[key] = dict(
                    title=work["title"],
                    doi=key,
                    openalex=work["id"],
                    publication_date=work["publication_date"],
                    venue=source.get("display_name"),
                    venue_id=source.get("id"),
                    work_type=work.get("type"),
                    license=loc.get("license"),
                    institutions=sorted(
                        {
                            inst["display_name"]
                            for a in work["authorships"]
                            for inst in a["institutions"]
                            if inst.get("display_name")
                        }
                    ),
                    status="bibliyografik_aday",
                    pilot_ids=[],
                )
            results[key]["pilot_ids"].append(index)
        if pause:
            time.sleep(pause)
    save(
        out,
        {
            "date": date.today().isoformat(),
            "api": "https://api.openalex.org/works",
            "metadata_license": "CC0",
            "errors": errors,
            "records": list(results.values()),
        },
    )
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--since", help="Yayın tarihinin alt sınırı (ISO)")
    args = parser.parse_args()
    raise SystemExit(bool(discover(args.output, args.limit, args.since)))
