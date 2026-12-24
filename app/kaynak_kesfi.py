"""Sunucuda kaynak keşfi (hedef 150/168): akışı bulunamayan kaynakların haber listesi adaylarını ölçer.

Türkiye kamu kaynakları (TÜİK, TMO, TCMB, Tarım ve Orman Bakanlığı; 13 Ara 2026'da eklenen TAGEM ve DSİ) GitHub ve bulut IP'lerinden açılmaz; sunucudan
açılır ama akış/haber site haritası vermez (13 Aralık 2026 sunucu ölçümü). Bu modül liste okuyucusunun
(`app.liste_okuyucu`) kayıt alanlarını (`liste_url`, `liste_deseni`) belirlemek için veri toplar; kaynağı okumaz,
hazineye yazmaz.

Her kaynak için (robots izniyle, kaynak başına en çok 1 + SAYFA_SINIRI istek):
  1. Ana sayfa (ve kayıtlıysa `kesif_adresleri`) okunur; aynı kuruma ait bağlantılar yol önekine göre gruplanır.
     Haber/duyuru/bülten sözcüğü geçen gruplar öne alınır.
  2. Öndeki grupların ilk bağlantıları açılır: açık yayın tarihi (JSON-LD `datePublished`, `article:published_time`,
     `<time datetime>`, adresteki /YYYY/MM/DD/) ve başlık var mı, kaydedilir.
  3. Tarihli örneği çıkan ilk DENEME_SINIRI grup için liste okuyucu denenir (`source_intake.read_once`, kayıttaki
     okuma hattının aynısı: robots, süzgeç, tarih penceresi): liste adresi, desen, tarihli öğe sayısı ve ilk başlıklar
     yazılır. Bu yalnız ölçümdür; kayda ekleme insan incelemesiyle PR'dadır.
Kayıttaki kaynaklara ek olarak `config/kaynak_adaylari.json` (kayıtta olmayan, buluttan açılmayan Türkiye kurumları)
aynı yoldan keşfedilir; sonuçta `aday: true` ile ayrılır. Alan adı doğrulanmamış adaylar kayda kendiliğinden girmez.
Sonuç `kaynak-kesfi.json`; sunucu paketiyle GitHub'a gelir (`server-status.json` → `kaynak_kesfi`). Engel aşılmaz:
robots yasağı, 403 ve zaman aşımı olduğu gibi yazılır.

    python -m app.kaynak_kesfi CIKTI_KLASORU [--kaynak TÜİK --kaynak TMO ...] [--son DURUM/kaynak-kesfi-son.json]
    python -m app.kaynak_kesfi CIKTI_KLASORU --adaylar config/kuresel_kesif.json --dosya kuresel-kesif.json --okuma

Küresel 1000 (13 Ara 2026): `--adaylar` başka bir aday dosyası verir ve varsayılan Türkiye kaynaklarını bırakır
(yalnız o dosyadaki adaylar); `--dosya` çıktı adını değiştirir (sunucu paketinde ayrı anahtar). `--okuma` her aday için
üretim okuyucusunun (`source_intake.read_once`: akış, haber site haritası) sonucunu da yazar: bulut makinesinden
açılmayan kaynağın sunucudan okunup okunamadığı ölçülür. Okunan öğe hazineye yazılmaz; yalnız sayı ve ilk başlıklar.

`--son` verilirse keşif en çok ARALIK_SAAT (24 saat) bir çalışır: dosyadaki son çalışma zamanı daha yeniyse adım
hiç istek göndermeden "atlandı" der ve çıktı yazmaz (`server_sync.son_kesif` önceki çalışmanın sonucunu bulur).
Damga yalnız keşif tamamlanınca yazılır; yarıda kalan çalışma bir sonraki döngüde yinelenir.
"""
from app.consistency import open_archive_db
import argparse
import json
import re
import urllib.parse
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app import liste_okuyucu as lo
from app import robots_gate
from app.yanit import birlestir

V2_KATMAN = "Kaynak keşfi"
VARSAYILAN = ("TÜİK", "TMO", "TCMB", "Tarım ve Orman Bakanlığı", "TAGEM", "DSİ")
SAYFA_SINIRI = 8
GRUP_SINIRI = 6
DENEME_SINIRI = 2
PARALEL = 4
ADAYLAR = Path(__file__).resolve().parents[1] / "config" / "kaynak_adaylari.json"
ARALIK_SAAT = 24
HABER = re.compile(r"haber|duyuru|bulten|bülten|basin|basın|news|press|aktuel|duyurular|etkinlik", re.I)


def gruplar(govde, son, hosts):
    """{yol öneki: [bağlantı, ...]}; önek ilk bir ya da iki yol parçası."""
    out = {}
    for h in re.findall(r'href="([^"#]+)"', govde):
        u = birlestir(son, h.replace("&amp;", "&"))
        p = urllib.parse.urlsplit(u)
        if p.scheme != "https" or p.hostname not in hosts:
            continue
        parca = [x for x in p.path.split("/") if x]
        if not parca or re.search(r"\.(css|js|png|jpe?g|gif|svg|ico|woff2?)$", p.path, re.I):
            continue
        # /kurum-haber/1351/baslik: kimlik numarası grup değil (TMO); yıl klasörü (/Haberler/2026/) grup kalır
        iki = len(parca) > 2 and not (parca[1].isdigit() and not re.fullmatch(r"(19|20)\d\d", parca[1]))
        iki = iki and not (len(parca) == 3 and parca[2].isdigit())  # /haber/<başlık>/793: başlık grup değil (İKA, BAKA)
        onek = "/" + "/".join(parca[:2 if iki else 1]) + "/"
        out.setdefault(onek, [])
        if u not in out[onek]:
            out[onek].append(u)
    return out


def dis_alanlar(govde, son, hosts):
    """Sayfanın kayıt dışı alan adlarına (ya da http'ye) giden bağlantıları: {alan adı: [ilk yollar]}. Yalnız kayıt;
    okunmaz. TAGEM ana sayfası 106 KB okunuyor ama haber bağlantıları başka alan adında (13 Ara 2026): gerçek adres
    buradan görülür."""
    out = {}
    for h in re.findall(r'href="([^"#]+)"', govde):
        p = urllib.parse.urlsplit(birlestir(son, h.replace("&amp;", "&")))
        if p.scheme not in ("http", "https") or not p.hostname or (p.scheme == "https" and p.hostname in hosts):
            continue
        anahtar = p.hostname if p.scheme == "https" else "http://" + p.hostname
        yollar = out.setdefault(anahtar, [])
        if p.path not in yollar and len(yollar) < 5:
            yollar.append(p.path)
    return dict(sorted(out.items(), key=lambda kv: -len(kv[1]))[:DIS_SINIRI])


DIS_SINIRI = 8
ADAY_SINIRI = 5
_TARIH_BENZERI = re.compile(r"(?<![\d.])\d{1,2}[./-]\d{1,2}[./-]20\d\d(?![\d.])|20\d\d-\d{2}-\d{2}|(?<!\d)\d{1,2}\s+[A-ZÇĞİÖŞÜa-zçğıöşü]{3,8}\s+20\d\d(?!\d)")


def tarih_adaylari(govde):
    """Tarihi bulunamayan örnek sayfada tarihe benzeyen ilk ifadeler, çevresindeki ham HTML ile (en çok 5 × 160 karakter).
    Yalnız teşhis: hangi etiket ya da alanda yazıldığı görülür ve kurum sistemine özgü tarih okuyucu buna göre yazılır
    (Bakanlık il müdürlükleri, TEPGE: /Haber/<numara>/<başlık>, 13 Ara 2026). Kayda ya da hazineye gitmez."""
    out = []
    for m in _TARIH_BENZERI.finditer(govde):
        bas = max(0, m.start() - 100)
        out.append({"ifade": m.group(0), "cevre": re.sub(r"\s+", " ", govde[bas:m.end() + 60])[:160]})
        if len(out) >= ADAY_SINIRI:
            break
    return out


def sirala(gr):
    return sorted(gr.items(), key=lambda kv: (not HABER.search(kv[0]), -len(kv[1])))


KURAL_SINIRI = 40


def robots_ozeti(rp, agent):
    """Ajanımıza uygulanan robots kuralları ve site haritaları (yalnız kayıt). Ana sayfa yasak olsa da hangi yolların
    serbest olduğu görülür (Tarım ve Orman Bakanlığı; 13 Ara 2026 buluttan robots okunamıyor). Kural uygulanmaz,
    yalnız raporlanır: izin denetimi yine rp.can_fetch ile yapılır."""
    out = {"tur": getattr(rp, "kind", None), "neden": str(getattr(rp, "reason", ""))[:160]}
    ayr = getattr(rp, "parser", None)
    if ayr is not None and hasattr(ayr, "_rules_for"):
        out["kurallar"] = [("Allow: " if izin else "Disallow: ") + yol for izin, yol in ayr._rules_for(agent)][:KURAL_SINIRI]
    if hasattr(rp, "site_maps"):
        out["site_haritalari"] = [u for u in rp.site_maps()][:10]
    return out


def kesfet(source, fetch, robots_for, accept, agent):
    home = source["homepage"]
    host = urllib.parse.urlsplit(home).hostname
    hosts = {host, host.removeprefix("www."), "www." + host.removeprefix("www.")}
    # Kalıcı taşınmış eş ad (data.tuik.gov.tr → veriportali.tuik.gov.tr) onaylı yayıncı sayılır; robots kuralı hedef addan
    hosts = set(robots_gate.hosts_with_aliases(sorted(hosts)))
    out = {"name": source["name"], "homepage": home, "sayfalar": [], "gruplar": [], "ornekler": []}
    try:
        rp = robots_for("https://" + host + "/robots.txt")
    except Exception as e:  # noqa: BLE001
        out["hata"] = f"robots: {type(e).__name__}: {str(e)[:120]}"
        return out
    out["robots"] = robots_ozeti(rp, agent)
    toplam, sayfasi = {}, {}
    for adres in [home, *source.get("kesif_adresleri", [])]:
        izin = rp.can_fetch(agent, adres)
        kayit = {"adres": adres, "robots": izin}
        out["sayfalar"].append(kayit)
        if not izin:
            continue
        try:
            raw, son = fetch(adres, hosts, accept=accept, truncate=True)
        except Exception as e:  # noqa: BLE001
            kayit["hata"] = f"{type(e).__name__}: {str(e)[:120]}"
            continue
        kayit["bayt"] = len(raw)
        govde = raw.decode("utf-8", "replace")
        kayit["dis_alanlar"] = dis_alanlar(govde, son, hosts)
        for k, v in gruplar(govde, son, hosts).items():
            sayfasi.setdefault(k, adres)
            toplam.setdefault(k, [])
            toplam[k] += [u for u in v if u not in toplam[k]]
    secili = sirala(toplam)[:GRUP_SINIRI]
    out["gruplar"] = [{"onek": k, "baglanti": len(v), "ilk": v[:3], "sayfa": sayfasi[k]} for k, v in secili]
    okunan = 0
    for k, v in secili:
        for u in v[:2]:
            if okunan >= SAYFA_SINIRI:
                break
            ornek = {"adres": u, "onek": k, "robots": rp.can_fetch(agent, u)}
            out["ornekler"].append(ornek)
            if not ornek["robots"]:
                continue
            okunan += 1
            try:
                g = fetch(u, hosts, accept=accept, truncate=True)[0].decode("utf-8", "replace")
            except Exception as e:  # noqa: BLE001
                ornek["hata"] = f"{type(e).__name__}: {str(e)[:120]}"
                continue
            ornek.update(tarih=lo.adres_tarihi(u) or lo.sayfa_tarihi(g) or lo.gorunur_tarih(g), baslik=lo.baslik(g)[:120],
                         ic_baglanti=sum(len(x) for x in gruplar(g, u, hosts).values()))
            if not ornek["tarih"]:
                ornek["tarih_adaylari"] = tarih_adaylari(g)
    out["tarihli_ornek"] = sum(1 for o in out["ornekler"] if o.get("tarih"))
    return out


def liste_denemesi(source, kesif, okur):
    """Tarihli örneği olan ilk DENEME_SINIRI grup: liste okuyucu (kayıt hattı) o grubun bulunduğu sayfadan denenir."""
    sayfa = {g["onek"]: g.get("sayfa") or source["homepage"] for g in kesif.get("gruplar", [])}
    out = []
    for onek in dict.fromkeys(o["onek"] for o in kesif.get("ornekler", []) if o.get("tarih")):
        if len(out) >= DENEME_SINIRI:
            break
        deneme = {"liste_url": sayfa.get(onek, source["homepage"]), "liste_deseni": "^" + re.escape(onek) + r"[^?]+$"}
        try:
            r = okur({**source, **deneme})
        except Exception as e:  # noqa: BLE001
            r = {"status": "hata", "error": f"{type(e).__name__}: {str(e)[:120]}", "items": []}
        out.append({**deneme, "durum": r.get("status"), "tarihli": r.get("tarihli"), "oge": len(r.get("items") or []),
                    "basliklar": [str(i.get("title", ""))[:100] for i in (r.get("items") or [])[:3]],
                    **({"hata": str(r["error"])[:160]} if r.get("error") else {})})
    return out


def adaylar(yol=ADAYLAR):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8")).get("adaylar", [])
    except (OSError, ValueError):
        return []


def okuma_ozeti(r):
    """read_once sonucunun ölçüm özeti (öğelerin kendisi yazılmaz)."""
    its = r.get("items") or []
    return {"durum": r.get("status"), "yontem": r.get("method"), "akis": r.get("feed_url"),
            "site_haritalari": r.get("sitemaps_read"), "oge": len(its), "hata": (r.get("error") or "")[:160] or None,
            "ilk_basliklar": [str(i.get("title") or "")[:120] for i in its[:3]]}


def run(cikti, adlar=VARSAYILAN, aday_listesi=None, dosya="kaynak-kesfi.json", okuma=False):
    from app import robots_gate
    from app import source_intake as si
    from app.research_network import registry
    kayit = {s["name"]: s for s in registry()}
    gun = datetime.now(timezone.utc).date().isoformat()
    varsayilan = {"region": "Türkiye", "language": "tr", "kind": "official", "topics": ["policy"]}

    def okur(s):
        return si.read_once({**varsayilan, **s}, gun)

    def tek(source, aday=False):
        r = kesfet(source, si.fetch, lambda u: robots_gate.rules_for(u, si.fetch_robots), si.ACCEPT_HTML, si.AGENT)
        if r.get("tarihli_ornek"):
            r["liste_denemesi"] = liste_denemesi({**varsayilan, **source}, r, okur)
        if okuma:
            try:
                r["okuma"] = okuma_ozeti(okur({k: v for k, v in source.items() if k not in ("kategori", "bulut_hatasi", "onarim_icin")}))
            except Exception as e:  # noqa: BLE001
                r["okuma"] = {"durum": "istisna", "hata": f"{type(e).__name__}: {str(e)[:120]}"}
            if source.get("bulut_hatasi"):
                r["bulut_hatasi"] = source["bulut_hatasi"]
        if source.get("onarim_icin"):  # resmî alternatif kanal: hangi kayıt kaynağını onarır
            r["onarim_icin"] = source["onarim_icin"]
        return {**r, "aday": True, "kategori": source.get("kategori")} if aday else r
    from concurrent.futures import ThreadPoolExecutor
    isler = [(kayit[ad], False) if ad in kayit else ad for ad in adlar]
    isler += [(a, True) for a in (adaylar() if aday_listesi is None else aday_listesi) if a["name"] not in kayit]
    with ThreadPoolExecutor(PARALEL) as ex:  # farklı kurumlar; kurum başına istekler sıralı ve sınırlı kalır
        sonuc = list(ex.map(lambda i: {"name": i, "hata": "kayıtta yok"} if isinstance(i, str) else tek(*i), isler))
    rapor = {"kaynaklar": sonuc, "ozet": dict(Counter("tarihli" if r.get("tarihli_ornek") else "tarihsiz" for r in sonuc)),
             "publish_enabled": False}
    Path(cikti).mkdir(parents=True, exist_ok=True)
    (Path(cikti) / dosya).write_text(json.dumps(rapor, ensure_ascii=False, indent=1))
    print(json.dumps(rapor["ozet"], ensure_ascii=False))
    return rapor


def zamani_geldi(son_dosya, simdi=None):
    """Son keşiften bu yana ARALIK_SAAT geçtiyse (ya da kayıt yoksa/bozuksa) True."""
    simdi = simdi or datetime.now(timezone.utc)
    try:
        son = datetime.fromisoformat(json.loads(Path(son_dosya).read_text())["ts"])
    except (OSError, ValueError, KeyError, TypeError):
        return True
    return simdi - son >= timedelta(hours=ARALIK_SAAT)


def damgala(son_dosya, simdi=None):
    simdi = simdi or datetime.now(timezone.utc)
    p = Path(son_dosya)
    p.parent.mkdir(parents=True, exist_ok=True)
    gecici = p.with_suffix(".tmp")
    gecici.write_text(json.dumps({"ts": simdi.isoformat(timespec="seconds")}))
    gecici.replace(p)


GERCEK_YASAK = "robots.txt okundu"  # robots yasağı: yeniden keşif istek göndermez, engel aşılmaz
ONARIM_SINIRI = 40


def kapalilar(kayit=None):
    """Kayıtta kapalı duran, onarılabilir kaynaklar. OpenAlex'ten zaten okunan (mükerrer), 403/402 veren ve robots
    yasağı olan kaynak denenmez: engel aşılmaz."""
    if kayit is None:
        from app.research_network import registry
        kayit = registry()
    disla = re.compile(r"zaten aktif|\b40[23]\b|robots[^|]*(engel|yasa)", re.I)
    return [s["name"] for s in kayit if s.get("enabled") is False and not disla.search(s.get("access_note") or "")]


def gunun_dilimi(adlar, gun, sinir=ONARIM_SINIRI):
    """Her gün sıradaki `sinir` ad. Önceden hep alfabedeki ilk 40 deneniyordu; sonrakilere sıra gelmiyordu."""
    adlar = sorted(set(adlar))
    if len(adlar) <= sinir:
        return adlar
    bas = gun.toordinal() * sinir % len(adlar)
    return (adlar + adlar)[bas:bas + sinir]


def basarisizlar(arsiv, gun_sayisi=3, sinir=None):
    """Sunucuda son `gun_sayisi` günde hiç başarılı okunmamış kayıt kaynakları (onarım keşfi için). Gerçek robots
    yasağı olanlar dışarıda kalır; sonuç ada göre sıralıdır (`gunun_dilimi` günlük parçayı seçer)."""
    import duckdb
    try:
        with open_archive_db(str(arsiv), read_only=True) as db:
            rows = db.execute(
                "SELECT name, arg_max(son_hata, gun) FROM kaynak_ortam_basari WHERE ortam = 'sunucu' "
                "AND gun >= current_date - ?::INTEGER GROUP BY 1 HAVING sum(basari) = 0 AND sum(deneme) > 0 ORDER BY 1",
                [gun_sayisi]).fetchall()
    except Exception:  # noqa: BLE001 — tablo yoksa onarım listesi boştur
        return []
    return [n for n, hata in rows if GERCEK_YASAK not in str(hata or "")][:sinir]


def main(argv=None, simdi=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cikti")
    ap.add_argument("--kaynak", action="append")
    ap.add_argument("--son", help="son çalışma damgası; verilirse keşif en çok 24 saatte bir çalışır")
    ap.add_argument("--adaylar", help="başka aday dosyası ({\"adaylar\": [...]}); verilirse varsayılan kaynaklar bırakılır")
    ap.add_argument("--dosya", default="kaynak-kesfi.json", help="çıktı dosyasının adı")
    ap.add_argument("--okuma", action="store_true", help="her aday için üretim okuyucusunun sonucunu da yaz")
    ap.add_argument("--basarisiz", metavar="ARSIV", help="sunucuda son 3 gün hiç okunamamış kayıt kaynaklarını keşfet (onarım)")
    x = ap.parse_args(argv)
    if x.son and not zamani_geldi(x.son, simdi):
        print(json.dumps({"atlandi": f"son keşif {ARALIK_SAAT} saatten yeni"}, ensure_ascii=False))
        return None
    ek = {k: v for k, v in (("dosya", x.dosya), ("okuma", x.okuma)) if v != {"dosya": "kaynak-kesfi.json", "okuma": False}[k]}
    if x.basarisiz:
        gun = (simdi or datetime.now(timezone.utc)).date()
        adlar = tuple(gunun_dilimi(basarisizlar(x.basarisiz) + kapalilar(), gun))
        rapor = run(x.cikti, adlar, [], **ek) if adlar else None
        if rapor is None:
            print(json.dumps({"atlandi": "onarım bekleyen kaynak yok"}, ensure_ascii=False))
    elif x.adaylar:
        rapor = run(x.cikti, tuple(x.kaynak or ()), adaylar(x.adaylar), **ek)
    else:
        rapor = run(x.cikti, tuple(x.kaynak) if x.kaynak else VARSAYILAN, **ek)
    if x.son:
        damgala(x.son, simdi)
    return rapor


if __name__ == "__main__":
    main()
