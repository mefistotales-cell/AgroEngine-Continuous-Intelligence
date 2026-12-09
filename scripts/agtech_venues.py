"""Çalışma kaydında karşılaşılan yayın mecrasını OpenAlex kaynak sicilinden doğrula."""

import json
from urllib.parse import urlencode
from datetime import date
from time import sleep
from app.agtech_discovery import ROOT, fetch, save, AGENT
from app.robots_gate import rules_for


def main():
    data = ROOT / "datasets/agtech"
    works = json.loads((data / "openalex_snapshot.json").read_text())["records"]
    ids = sorted({w["venue_id"].rsplit("/", 1)[-1] for w in works if w["venue_id"]})
    venues = []
    for i in range(0, len(ids), 40):
        url = "https://api.openalex.org/sources?" + urlencode(
            {
                "filter": "openalex_id:" + "|".join(ids[i : i + 40]),
                "per_page": 40,
                "select": "id,display_name,issn_l,type,homepage_url",
            }
        )
        if not rules_for(url, fetch).can_fetch(AGENT, url):
            raise PermissionError("robots")
        for source in json.loads(fetch(url))["results"]:
            linked = [w for w in works if w["venue_id"] == source["id"]]
            if linked:
                venues.append(
                    {
                        **source,
                        "example_doi": linked[0]["doi"],
                        "works_in_sample": len(linked),
                        "checked": date.today().isoformat(),
                        "verified_scope": "OpenAlex mecra kimliği ve örnek DOI ilişkisi",
                        "publisher_access": "ayrıca incelenmeli",
                    }
                )
        sleep(1)
    save(data / "openalex_venues.json", venues)


if __name__ == "__main__":
    main()
