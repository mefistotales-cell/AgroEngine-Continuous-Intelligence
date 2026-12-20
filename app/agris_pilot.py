"""AGRIS haftalık pilotu: seçilmiş sağlayıcıların yeni ve güncellenen künyeleri → bilimsel araştırma kuyruğu.

Akış (yeni motor ya da veritabanı yok):
  1. `config/agris_pilot.json` içindeki sağlayıcıların site haritaları `app.agris_kanali` ile okunur (robots kapısı,
     alan başına 1 sn, bot doğrulaması görülürse dur). Haritalar `lastmod`'a göre sıralı DEĞİLDİR; her harita taranır.
  2. Aday: `lastmod` > son koşu tarihi (ilk koşuda bugün − ilk_pencere_gun). Daha önce okunmuş ve `lastmod`'u
     değişmemiş kayıt yeniden okunmaz (hazinedeki AGRIS künyeleri + durum dosyasındaki ilgisiz kayıtlar).
  3. Koşu başına en çok `kosu_siniri` kayıt sayfası okunur (sağlayıcılar arasında sırayla, en yeni önce).
  4. Konu süzgeci (başlık + AGROVOC; config sözlüğü): ilgili kayıt `research` künyesi olur. İlgisiz kayıt
     yalnız sayılır ve kimliği durum dosyasına yazılır (yeniden okunmaz).
  5. Mükerrer: anahtar DOI varsa `doi:<doi>|agris`, yoksa `agris:<kayıt kimliği>`. Hazinede aynı DOI'yi taşıyan
     başka bir bilim kaydı varsa AGRIS künyesi yazılmaz (sayılır). Güncellenen kayıt aynı anahtarın yeni sürümüdür.
  6. Çıktı `agris-seed.json` (science-seed biçimi): `knowledge` adımı `origin=science` ile hazineye yazar. Sonraki
     koşularda mevcut zincir DOI'li künyeleri Crossref (künye, geri çekme), OpenAlex (açık erişim, lisans) ve
     `science_fulltext` (tam metin, tablo eşleşmesi) adımlarından geçirir.

Künye ADAYDIR: `finding` "künye: bulgu metni okunmadı"; sayı (girdi miktarı, dekara maliyet, verim artışı) künyeden
alınmaz. Maliyet motoruna yalnız tam metindeki tablo ve birim denetiminden ve editör onayından geçen değer gider.

Zamanlama: `haftalik_acik` false iken yalnız İLK koşu yapılır (doğrulama için); true olunca `aralik_gun`de bir.
Ölçüm (`olcum`): koşu raporları (`source_reliability`, kaynak "AGRIS pilotu") ve künyelerin güncel sürümlerinden
haftalık yeni kayıt, konuyla ilgili, kullanılabilir tam metin, doğrulanmış veri sayıları.

    python -m app.agris_pilot kos --state DURUM_KLASORU --cikti pilot-output --arsiv pilot-output/research.duckdb [--zorla]
    python -m app.agris_pilot olcum --arsiv research.duckdb
"""
from app.consistency import open_archive_db
import argparse
import json
import re
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from app import agris_kanali as ak

V2_KATMAN = "Veri toplama"
CONFIG = Path(__file__).resolve().parents[1] / "config" / "agris_pilot.json"
DURUM = "agris-pilot.json"
KAYNAK = "AGRIS pilotu"
ILGISIZ_UST = 20_000  # durum dosyasında tutulan ilgisiz kayıt kimliği sınırı (en eskiler düşer)


def ayar(path=CONFIG):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _norm(s):
    return " " + re.sub(r"[^\wçğıöşüâêîôûãõáéíóúàèñ]+", " ", (s or "").lower()) + " "


def konular(kayit, sozluk):
    """Başlık ve AGROVOC anahtar kelimelerinde geçen konular (kelime sınırıyla). Boşsa ilgisiz.

    Özet bilerek dışarıda: ilk koşuda (13 Ara 2026) özetteki genel sözcükler ("remote sensing", "concentrate",
    "fertilizer") 16 eşleşmenin 7'sini konu dışından getirdi."""
    metin = _norm(" ".join([kayit.get("baslik") or "", " ".join(kayit.get("agrovoc") or [])]))
    return sorted(k for k, terimler in sozluk.items() if any(_norm(t) in metin for t in terimler))


def anahtar(kayit):
    return f"doi:{kayit['doi'].lower()}|agris" if kayit.get("doi") else f"agris:{kayit['kayit_kimligi']}"


def hazinedeki(arsiv):
    """({AGRIS kayıt kimliği: lastmod}, {hazinedeki AGRIS dışı bilim kayıtlarının DOI'leri})."""
    agris, doi = {}, set()
    if not arsiv or not Path(arsiv).exists():
        return agris, doi
    import duckdb
    with open_archive_db(str(arsiv), read_only=True) as db:
        if "knowledge_entries" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
            return agris, doi
        for key, kimlik, lastmod, d in db.execute(
                "SELECT key, payload->>'agris_kimligi', payload->>'lastmod', lower(payload->>'doi') FROM knowledge_entries "
                "WHERE kind = 'research'").fetchall():
            if kimlik:
                agris[kimlik] = max(agris.get(kimlik) or "", lastmod or "")
            elif d:
                doi.add(d)
    return agris, doi


def durum_oku(state):
    p = Path(state) / DURUM
    return json.loads(p.read_text()) if p.exists() else {"kosular": [], "ilgisiz": {}}


def durum_yaz(state, d):
    p = Path(state) / DURUM
    p.parent.mkdir(parents=True, exist_ok=True)
    ilgisiz = d.get("ilgisiz", {})
    if len(ilgisiz) > ILGISIZ_UST:
        d["ilgisiz"] = dict(sorted(ilgisiz.items(), key=lambda kv: kv[1])[-ILGISIZ_UST:])
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False))
    tmp.replace(p)


def zamani_mi(d, cfg, bugun, zorla=False):
    """(çalışsın mı, neden)."""
    if zorla:
        return True, "elle"
    if not d["kosular"]:
        return True, "ilk koşu"
    if not cfg.get("haftalik_acik"):
        return False, "haftalık zamanlama kapalı (ilk koşu yapıldı; doğrulama bekleniyor)"
    son = date.fromisoformat(d["kosular"][-1]["tarih"])
    if (bugun - son).days < cfg.get("aralik_gun", 7):
        return False, f"son koşu {son}; {cfg.get('aralik_gun', 7)} gün dolmadı"
    return True, "haftalık"


def adaylar(ist, haritalar, saglayicilar, esik, bilinen, ilgisiz):
    """{sağlayıcı: [(lastmod, url, kimlik), ...] en yeni önce}; okunmuş ve değişmemiş kayıtlar çıkarılır."""
    out, hatalar = {}, []
    for s in saglayicilar:
        pid = s["kimlik"]
        liste = []
        for harita in haritalar.get(pid, []):
            try:
                kayitlar = ak.harita_kayitlari(ist.getir(harita, ak.SITEMAP_SINIR))
            except ak.Engellendi:
                raise
            except Exception as e:  # noqa: BLE001 — tek harita ötekileri düşürmez
                hatalar.append({"harita": harita, "hata": f"{type(e).__name__}: {str(e)[:100]}"})
                continue
            for url, lastmod in kayitlar:
                m = ak.KAYIT_YOLU.match(url)
                if not m or lastmod[:10] <= esik:
                    continue
                kimlik = m.group(2)
                if bilinen.get(kimlik, "") >= lastmod or ilgisiz.get(kimlik, "") >= lastmod:
                    continue
                liste.append((lastmod, url, kimlik))
        out[pid] = sorted(set(liste), reverse=True)
    return out, hatalar


def sirayla(aday, sinir):
    """Sağlayıcılar arasında sırayla (her birinden en yeni), toplam en çok `sinir`."""
    sec, kuyruklar = [], {k: list(v) for k, v in aday.items() if v}
    while len(sec) < sinir and kuyruklar:
        for pid in list(kuyruklar):
            if len(sec) >= sinir:
                break
            sec.append((pid, *kuyruklar[pid].pop(0)))
            if not kuyruklar[pid]:
                del kuyruklar[pid]
    return sec


def kunye(k, konu, bugun):
    """AGRIS kaydı → research künyesi (aday; bulgu yok)."""
    return {
        "title": k["baslik"], "subjects": konu,
        "finding": "künye: bulgu metni okunmadı; tam metin ve tablo/birim denetimi gerekir",
        "location": "belirtilmedi", "design": "AGRIS künyesi (sağlayıcı kurum kaydı)",
        "doi": k.get("doi"), "venue": k.get("dergi"), "year": (k.get("yil") or "")[:4] or None,
        # `authors` bilerek yok: mevcut zincir (science.complete_citations) yazarı olmayan DOI'li künyeyi Crossref'te
        # denetler (başlık eşleşmesi, geri çekme) ve yazarları oradan ekler. AGRIS yazarları ayrı alanda kalır.
        "agris_yazarlar": list(k.get("yazarlar") or []), "agrovoc": k.get("agrovoc") or [], "abstract": k.get("ozet"),
        "language": k.get("dil"), "type": k.get("tur"), "verification": "künye", "durum": "aday",
        "kaynak": "agris", "agris_kimligi": k["kayit_kimligi"], "agris_saglayici": k.get("saglayici"),
        "agris_saglayici_kimligi": k.get("saglayici_kimligi"), "lastmod": k.get("lastmod"), "agris_hasat": bugun,
    }


def kos(state, cikti, arsiv, cfg=None, ist=None, bugun=None, zorla=False):
    cfg = cfg or ayar()
    bugun = bugun or datetime.now(timezone.utc).date()
    d = durum_oku(state)
    calis, neden = zamani_mi(d, cfg, bugun, zorla)
    rapor = {"tarih": bugun.isoformat(), "calisti": calis, "neden": neden, "publish_enabled": False}
    if not calis:
        print(json.dumps(rapor, ensure_ascii=False))
        return rapor
    son = d["kosular"][-1]["tarih"] if d["kosular"] else None
    esik = (date.fromisoformat(son) - timedelta(days=1)).isoformat() if son else \
        (bugun - timedelta(days=cfg.get("ilk_pencere_gun", 90))).isoformat()
    ist = ist or ak.Istemci()
    bilinen, doi_var = hazinedeki(arsiv)
    sayac = {"okunan": 0, "yeni": 0, "guncellenen": 0, "ilgili": 0, "ilgisiz": 0, "doi_li": 0, "mukerrer_doi": 0,
             "hata": 0, "aday": 0}
    girdiler, hatalar, engel = [], [], None
    try:
        haritalar = ak.site_haritalari(ist)
        aday, hatalar = adaylar(ist, haritalar, cfg["saglayicilar"], esik, bilinen, d["ilgisiz"])
        sayac["aday"] = sum(map(len, aday.values()))
        for pid, lastmod, url, kimlik in sirayla(aday, cfg.get("kosu_siniri", 100)):
            try:
                k = ak.kayit_oku(ist, url)
            except ak.Engellendi:
                raise
            except Exception as e:  # noqa: BLE001
                sayac["hata"] += 1
                hatalar.append({"url": url, "hata": f"{type(e).__name__}: {str(e)[:100]}"})
                continue
            sayac["okunan"] += 1
            k["lastmod"] = lastmod
            konu = konular(k, cfg["konular"])
            if not konu or not k.get("baslik"):
                sayac["ilgisiz"] += 1
                d["ilgisiz"][kimlik] = lastmod
                continue
            sayac["ilgili"] += 1
            if k.get("doi"):
                sayac["doi_li"] += 1
                if k["doi"].lower() in doi_var:
                    sayac["mukerrer_doi"] += 1
                    d["ilgisiz"][kimlik] = lastmod  # aynı yayın hazinede başka kaynaktan var: yeniden okunmaz
                    continue
            sayac["guncellenen" if kimlik in bilinen else "yeni"] += 1
            girdiler.append({"kind": "research", "key": anahtar(k), "origin": "science", "sources": [url],
                             "payload": kunye(k, konu, bugun.isoformat())})
    except ak.Engellendi as e:
        engel = str(e)[:160]  # bot doğrulaması: dur, aşma yok; okunanlar yine yazılır
    sayac["girdi"] = len(girdiler)
    olcum = {"source": KAYNAK, "observed": bugun.isoformat(), "fetch": "engel" if engel else "ok", **sayac,
             "saglayici": len(cfg["saglayicilar"]), "esik": esik}
    girdiler.append({"kind": "source_reliability", "key": f"{KAYNAK}|{bugun.isoformat()}", "origin": "system",
                     "sources": [], "payload": olcum})
    Path(cikti).mkdir(parents=True, exist_ok=True)
    (Path(cikti) / "agris-seed.json").write_text(json.dumps({"entries": girdiler}, ensure_ascii=False, indent=1))
    d["kosular"].append({"tarih": bugun.isoformat(), **sayac, "engel": engel})
    d["kosular"] = d["kosular"][-60:]
    durum_yaz(state, d)
    rapor.update(sayac, esik=esik, engel=engel, hatalar=hatalar[:10], istek=ist.istek)
    (Path(cikti) / "agris-report.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in rapor.items() if k != "hatalar"}, ensure_ascii=False))
    return rapor


def olcum(arsiv):
    """Haftalık sonuç: koşu raporları + AGRIS künyelerinin güncel sürümleri (tam metin, bilimsel düzey)."""
    import duckdb
    out = {"haftalar": {}, "publish_enabled": False}
    with open_archive_db(str(arsiv), read_only=True) as db:
        for (p,) in db.execute("SELECT payload FROM knowledge_entries WHERE kind = 'source_reliability' AND "
                               "json_extract_string(payload, '$.source') = ? ORDER BY recorded", [KAYNAK]).fetchall():
            p = json.loads(p) if isinstance(p, str) else p
            out["haftalar"].setdefault(p["observed"], {}).update(
                {k: p.get(k, 0) for k in ("okunan", "yeni", "guncellenen", "ilgili", "ilgisiz", "doi_li", "mukerrer_doi")})
        rows = db.execute(
            "SELECT payload FROM (SELECT *, row_number() OVER (PARTITION BY kind, key ORDER BY recorded DESC, "
            "TRY_CAST(payload->>'revision' AS INTEGER) DESC NULLS LAST, digest) rn FROM knowledge_entries "
            "WHERE kind = 'research' AND json_extract_string(payload, '$.kaynak') = 'agris') WHERE rn = 1").fetchall()
    for (p,) in rows:
        p = json.loads(p) if isinstance(p, str) else p
        h = out["haftalar"].setdefault(p.get("agris_hasat") or "?", {})
        ft = p.get("fulltext") or {}
        h["hazinede"] = h.get("hazinede", 0) + 1
        h["tam_metin_denetlendi"] = h.get("tam_metin_denetlendi", 0) + bool(ft)
        h["kullanilabilir_tam_metin"] = h.get("kullanilabilir_tam_metin", 0) + bool(ft.get("processable"))
        h["dogrulanmis_veri"] = h.get("dogrulanmis_veri", 0) + (p.get("science_level") in ("B3", "B4", "B5", "B6"))
        for k in p.get("subjects") or []:
            h.setdefault("konu", {})
            h["konu"][k] = h["konu"].get(k, 0) + 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    alt = ap.add_subparsers(dest="komut", required=True)
    a = alt.add_parser("kos")
    a.add_argument("--state", required=True)
    a.add_argument("--cikti", required=True)
    a.add_argument("--arsiv")
    a.add_argument("--zorla", action="store_true")
    b = alt.add_parser("olcum")
    b.add_argument("--arsiv", required=True)
    x = ap.parse_args(argv)
    if x.komut == "kos":
        kos(x.state, x.cikti, x.arsiv, zorla=x.zorla)
    else:
        print(json.dumps(olcum(x.arsiv), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
