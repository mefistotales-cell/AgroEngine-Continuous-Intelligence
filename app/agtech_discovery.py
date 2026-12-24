"""OpenAlex bibliyografik keşfi. Tam metin ve sağlayıcı siteleri indirilmez."""

import argparse
import json
import os
import sys
import tempfile
import time
from datetime import date
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app import robots_gate
from app.dis_kaynak_erisim import openalex_url  # OPENALEX_API_KEY/OPENALEX_MAILTO yalnız api.openalex.org'a
from app.yanit import kayitlar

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


RETRY_429_MAX_SN = 60  # OpenAlex hız sınırı: Retry-After en çok bu kadar beklenir, tek yeniden deneme
ART_ARDA_429 = 2  # bekleyip yeniden denenen sorguların art arda bu kadarı 429 alırsa kota dolmuştur; kalanı beklemek boşunadır


class ErisimEngeli(PermissionError):
    """Sağlayıcının 401/403/429 cevabı. HTTP kodu `http` alanındadır; `.code` bilerek yoktur (bkz. fetch)."""

    def __init__(self, kod):
        super().__init__(f"HTTP {kod} erişim veya kota engeli")
        self.http = kod


def _zaman_asimi(exc):
    return isinstance(exc, TimeoutError) or isinstance(getattr(exc, "reason", None), TimeoutError)


def _retry_after(exc):
    try:
        return max(0, min(RETRY_429_MAX_SN, int(exc.headers.get("Retry-After", "5"))))
    except (TypeError, ValueError, AttributeError):
        return 5


def fetch(url, sleep=time.sleep):
    """api.openalex.org isteği. Geçici hatada (429, 5xx, zaman aşımı) bekleyip bir kez yeniden dener; 401/403/429 PermissionError olur
    ve mesajda HTTP kodu bulunur (stres günlüğü hata sınıfını buradan çıkarır). Anahtar mesaja yazılmaz.
    OPENALEX_MAILTO varsa User-Agent'a eklenir (kibar havuz). Adres günlüğe yazılmaz."""
    from app.dis_kaynak_erisim import anahtar
    ua = AGENT
    mail = anahtar("OPENALEX_MAILTO")
    if mail:
        ua = f"{AGENT} (mailto:{mail})"
    request = Request(openalex_url(url), headers={"User-Agent": ua})
    for deneme in (1, 2):
        try:
            with build_opener(NoRedirect()).open(request, timeout=30) as response:
                return response.read()
        except HTTPError as exc:
            if deneme == 1 and (exc.code == 429 or exc.code >= 500):
                sleep(_retry_after(exc))
                continue
            if exc.code in (401, 403, 429):
                # .code bilerek eklenmez: robots.txt isteğinde 429/403 "erişilemez" (tümü yasak) kalır, 4xx serbestliğine dönmez.
                raise ErisimEngeli(exc.code) from exc
            raise
        except (URLError, TimeoutError) as exc:
            if deneme == 1 and _zaman_asimi(exc):
                sleep(_retry_after(exc))
                continue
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
    """Her sorguyu tek tek arar; bir sorgunun hatası ötekileri durdurmaz. Erişim ya da kota engelinde (401, 403, robots,
    art arda 429) durur. Her durumda o ana kadarki kayıtlar ve hatalar dosyaya yazılır."""
    if not 1 <= limit <= 100:
        raise ValueError("limit 1–100")
    terms = list(QUERIES if terms is None else terms)
    if not terms:
        raise ValueError("sorgu yok")
    results, errors, kota = {}, [], 0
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
        rules = robots_gate.rules_for(url, fetch)
        if not rules.can_fetch(AGENT, url):
            neden = getattr(rules, "detail", None) or getattr(rules, "reason", None)
            errors.append([index, "robots erişimi doğrulanamadı" + (f" ({neden})" if neden else "")])
            break
        try:
            ham = fetch(url)
            try:
                payload = json.loads(ham)
            except (ValueError, TypeError) as exc:
                errors.append([index, f"{type(exc).__name__}: openalex_yanit_json_degil"])
                continue
            if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
                msg = ""
                if isinstance(payload, dict):
                    msg = str(payload.get("message") or payload.get("error") or "sonuc_alani_yok")[:160]
                kod = ""
                dusuk = msg.lower()
                if any(k in dusuk for k in ("429", "rate", "quota", "too many")):
                    kod = "HTTP 429 "
                elif any(k in dusuk for k in ("401", "403", "unauthor", "forbidden", "api key")):
                    kod = "HTTP 403 "
                errors.append([index, f"{kod}openalex_yanit: {msg or type(payload).__name__}"])
                if kod:
                    break
                continue
            works = kayitlar(payload, "results")
        except PermissionError as exc:
            errors.append([index, str(exc)])
            kota = kota + 1 if getattr(exc, "http", None) == 429 else ART_ARDA_429
            if kota >= ART_ARDA_429:
                break
            continue
        except (OSError, ValueError, KeyError) as exc:
            code = getattr(exc, "code", None)
            errors.append([index, type(exc).__name__ + (f" HTTP {code}" if isinstance(code, int) else "")])
            continue
        kota = 0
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
                    openalex=work.get("id"),
                    publication_date=work.get("publication_date"),
                    venue=source.get("display_name"),
                    venue_id=source.get("id"),
                    work_type=work.get("type"),
                    license=loc.get("license"),
                    institutions=sorted(
                        {
                            inst["display_name"]
                            for a in kayitlar(work, "authorships")
                            for inst in kayitlar(a, "institutions")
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
            "queries": len(terms),
            "errors": errors,
            "records": list(results.values()),
        },
    )
    return errors


def report(errors, out, stream=None):
    """Hataları günlüğe yazar (stres yürütücüsü sınıfı günlükten çıkarır); kısmi hatada çıkış 0,
    hatayla birlikte hiç kayıt yoksa 1. Kısmi hata dosyada da kalır; üst üste gelirse motor bekçisi bildirir."""
    stream = stream or sys.stderr
    try:
        kayit = len(json.loads(Path(out).read_text(encoding="utf8")).get("records", []))
    except (OSError, ValueError):
        kayit = 0
    for index, metin in errors:
        print(f"agtech_discovery: sorgu {index}: {metin}", file=stream)
    from app.dis_kaynak_erisim import openalex_anahtar_var
    print(
        f"agtech_discovery: {kayit} kayıt, {len(errors)} hata; anahtar {'var' if openalex_anahtar_var() else 'yok'}",
        file=stream,
    )
    return 1 if errors and not kayit else 0


def main(args):
    return report(discover(args.output, args.limit, args.since), args.output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--since", help="Yayın tarihinin alt sınırı (ISO)")
    args = parser.parse_args()
    raise SystemExit(main(args))
