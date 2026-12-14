"""Patent veri tabanı kanalları (V7 §14): lisans kapılı okuyucu, yalnız sunucuda.

Bir kanal ancak `config/patent_kanallari.json` içinde `etkin` ve `lisans_dogrulandi` birlikte doğruysa ve anahtar
dosyası sunucuda okunabiliyorsa sorgulanır. Koşul doğrulanana kadar sunucu yalnız kanalın koşul sayfasına erişimi
ölçer (robots izinliyse tek GET; durum kodu ve sayfa başlığı). Anahtar depoya konmaz, ücretli hizmet açılmaz.

Yanıtlar `app.agtech_ip.patent_record` ile §14 kaydına çevrilir: aile ülke tekrarlarını tekilleştirir, ihlal önerisi
üretilmez, yayın yok. Ayrıştırıcılar (`epo_ops`, `lens`) örnek yanıtla doğrulanmadı; ilk gerçek yanıt editör
incelemesinden geçer. Çıktı `<out>/patent-kanallari.json` (küçük; sunucu paketine `son_kesif` ile girer).
"""
from __future__ import annotations

import argparse
import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import agtech_ip, robots_gate
from app.agtech_records import UNKNOWN

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
AGENT = "AgroEngineResearch"
DOSYA = "patent-kanallari.json"
ARALIK_SAAT = 24 * 7
_TITLE = re.compile(rb"<title[^>]*>(.*?)</title>", re.I | re.S)


def yukle(path=None):
    return json.loads(Path(path or ROOT / "config" / "patent_kanallari.json").read_text(encoding="utf-8"))


def acik_mi(kanal, anahtar_var=None):
    """(açık mı, neden). Üç koşul birlikte: etkin, lisans doğrulandı, anahtar sunucuda; biçim ve adres tanımlı."""
    if not kanal.get("etkin"):
        return False, "kapalı (etkin değil)"
    if not kanal.get("lisans_dogrulandi"):
        return False, "kapalı (kullanım koşulları editörce doğrulanmadı)"
    if not kanal.get("bicim") or not kanal.get("api_adresi"):
        return False, "kapalı (API adresi ya da ayrıştırıcı yok)"
    yol = kanal.get("anahtar_dosyasi")
    var = anahtar_var(yol) if anahtar_var else bool(yol and Path(yol).is_file())
    if yol and not var:
        return False, "kapalı (anahtar sunucuda yok)"
    return True, ""


def _ipc4(kod):
    k = re.sub(r"\s+", "", str(kod or "")).upper()
    return k[:4] if re.match(r"^[A-H]\d{2}[A-Z]", k) else None


def _tarih(s):
    s = str(s or "").strip()
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}" if re.fullmatch(r"\d{8}", s) else (s[:10] if re.match(r"\d{4}-\d{2}-\d{2}", s) else UNKNOWN)


def _liste(v):
    return v if isinstance(v, list) else ([v] if v else [])


def _deger(v):
    return v.get("$") if isinstance(v, dict) else v


def epo_ops_kayitlari(veri):
    """OPS 'published-data/search/biblio' JSON'u → patent_record girdileri."""
    belgeler = _liste(((((veri or {}).get("ops:world-patent-data") or {}).get("ops:biblio-search") or {})
                       .get("ops:search-result") or {}).get("exchange-documents"))
    out = []
    for b in belgeler:
        d = (b or {}).get("exchange-document") or {}
        for doc in _liste(d):
            bib = doc.get("bibliographic-data") or {}
            ulke, no, tur = doc.get("@country"), doc.get("@doc-number"), doc.get("@kind")
            if not (ulke and no):
                continue
            ids = _liste((bib.get("publication-reference") or {}).get("document-id"))
            docdb = next((i for i in ids if i.get("@document-id-type") == "docdb"), ids[0] if ids else {})
            basliklar = _liste(bib.get("invention-title"))
            baslik = next((_deger(t) for t in basliklar if t.get("@lang") == "en"), _deger(basliklar[0]) if basliklar else "")
            ipc = [_ipc4(_deger(c.get("text"))) for c in _liste((bib.get("classifications-ipcr") or {}).get("classification-ipcr"))]
            basv = [((a.get("applicant-name") or {}).get("name") or {}) for a in
                    _liste(((bib.get("parties") or {}).get("applicants") or {}).get("applicant")) if a.get("@data-format") == "epodoc"]
            numara = f"{ulke}{no}{tur or ''}"
            out.append({"publication_number": numara, "patent_family": str(doc.get("@family-id") or ""),
                        "country": ulke, "publication_date": _tarih(_deger(docdb.get("date"))), "title": baslik or "",
                        "ipc": [k for k in ipc if k], "applicants": [_deger(n) for n in basv if _deger(n)],
                        "source": f"https://worldwide.espacenet.com/patent/search?q=pn%3D{numara}"})
    return out


def lens_kayitlari(veri):
    """Lens patent arama JSON'u → patent_record girdileri."""
    out = []
    for r in (veri or {}).get("data") or []:
        bib = r.get("biblio") or {}
        pub = bib.get("publication_reference") or {}
        ulke, no, tur = pub.get("jurisdiction"), pub.get("doc_number"), pub.get("kind")
        aile = ((r.get("families") or {}).get("simple_family") or {}).get("id")
        if not (ulke and no and r.get("lens_id")):
            continue
        basliklar = _liste(bib.get("invention_title"))
        baslik = next((t.get("text") for t in basliklar if t.get("lang") == "en"), basliklar[0].get("text") if basliklar else "")
        ipc = [_ipc4(c.get("symbol")) for c in _liste((bib.get("classifications_ipcr") or {}).get("classifications"))]
        basv = [((a.get("extracted_name") or {}).get("value")) for a in _liste((bib.get("parties") or {}).get("applicants"))]
        durum = {"ACTIVE": "tescil", "PENDING": "başvuru", "EXPIRED": "süresi doldu", "DISCONTINUED": "düştü",
                 "WITHDRAWN": "geri çekildi", "REJECTED": "reddedildi"}.get(str((r.get("legal_status") or {}).get("patent_status") or "").upper(), UNKNOWN)
        out.append({"publication_number": f"{ulke}{no}{tur or ''}", "patent_family": str(aile or r["lens_id"]),
                    "country": ulke, "publication_date": _tarih(r.get("date_published")), "title": baslik or "",
                    "abstract": " ".join(a.get("text", "") for a in _liste(r.get("abstract")))[:2000],
                    "ipc": [k for k in ipc if k], "applicants": [b for b in basv if b], "legal_status": durum,
                    "source": f"https://www.lens.org/lens/patent/{r['lens_id']}"})
    return out


AYRISTIRICILAR = {"epo_ops": epo_ops_kayitlari, "lens": lens_kayitlari}


def kayitlara_cevir(bicim, veri):
    """Ayrıştır ve §14 kaydına çevir; geçersiz kayıt sayılır, atlanır."""
    kayit, gecersiz = [], 0
    for raw in AYRISTIRICILAR[bicim](veri):
        try:
            kayit.append(agtech_ip.patent_record(raw))
        except ValueError:
            gecersiz += 1
    return kayit, gecersiz


def _get(url, accept="text/html"):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read(400_000)


def kosul_olc(url, get=None, robots_fetch=None):
    """Koşul sayfasına robots izinliyse tek istek: durum kodu ve başlık. Lisans kararı editördedir."""
    if not url:
        return {"durum": "adres_yok"}
    get = get or _get
    try:
        kural = robots_gate.rules_for(url, robots_fetch) if robots_fetch is not None else None
        if kural is not None and not kural.can_fetch(AGENT, url):
            # robots.txt'ye ulaşılamaması da izin yok sayılır; neden ayrımı için robots_gate gerekçesi yazılır
            return {"durum": "robots_izin_yok", "adres": url, "neden": str(getattr(kural, "reason", "") or "")[:160] or None}
        kod, govde = get(url)
        m = _TITLE.search(govde or b"")
        return {"durum": "erisildi" if 200 <= kod < 300 else "hata", "kod": kod, "adres": url,
                "baslik": m.group(1).decode("utf-8", "replace").strip()[:200] if m else None}
    except Exception as e:
        return {"durum": "hata", "adres": url, "hata": str(e)[:160]}


def calistir(out, cfg=None, simdi=None, get=None, robots_fetch=None, anahtar_var=None, sorgula=None):
    """Kapalı kanalda koşul sayfası ölçülür; açık kanalda `sorgula(kanal, sorgu)` ham yanıt döndürür (sunucu istemcisi)."""
    cfg = cfg or yukle()
    simdi = simdi or datetime.now(timezone.utc)
    rapor = {"ts": simdi.strftime("%Y%m%dT%H%M%SZ"), "yayin": False, "ihlal_onerisi": "üretilmez", "kanallar": []}
    tum = []
    for k in cfg["kanallar"]:
        acik, neden = acik_mi(k, anahtar_var)
        satir = {"ad": k["ad"], "acik": acik, "neden": neden or None}
        if not acik:
            satir["kosul_sayfasi"] = kosul_olc(k.get("kosullar_adresi"), get=get, robots_fetch=robots_fetch)
        elif sorgula is None:
            satir["neden"] = "açık ama sunucu istemcisi bağlı değil"
        else:
            try:
                kayit, gecersiz = kayitlara_cevir(k["bicim"], sorgula(k, cfg["sorgu"]))
                kayit = kayit[:cfg["sorgu"]["kanal_basina_en_cok"]]
                tum += kayit
                satir.update({"kayit": len(kayit), "gecersiz": gecersiz})
            except Exception as e:
                satir.update({"hata": str(e)[:160]})
        rapor["kanallar"].append(satir)
    rapor["aile"] = agtech_ip.aile_sayimi(tum)
    rapor["kayitlar"] = tum
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / DOSYA).write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rapor


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--son", help="son ölçüm damgası; haftada bir")
    a = ap.parse_args(argv)
    simdi = datetime.now(timezone.utc)
    if a.son:
        try:
            if simdi - datetime.fromisoformat(json.loads(Path(a.son).read_text())["ts"]) < timedelta(hours=ARALIK_SAAT):
                print("PATENT_KANALLARI atlandi (son ölçüm bir haftadan yeni)")
                return 0
        except (OSError, ValueError, KeyError, TypeError):
            pass
    from app.source_intake import fetch_robots
    rapor = calistir(a.out, simdi=simdi, robots_fetch=fetch_robots)
    print("PATENT_KANALLARI " + json.dumps([{k: s.get(k) for k in ("ad", "acik", "neden")} for s in rapor["kanallar"]], ensure_ascii=False))
    if a.son:
        Path(a.son).parent.mkdir(parents=True, exist_ok=True)
        Path(a.son).write_text(json.dumps({"ts": simdi.isoformat(timespec="seconds")}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
