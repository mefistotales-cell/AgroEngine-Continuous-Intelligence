"""Kaynak nöbeti: hangi kaynak gerçekten okundu, hangisi okunup bilgi vermiyor, yeni bilgi gelince hangi motor çalışacak.

23 Aralık 2026 taraması: 1.101 açık kaynağın 277'si hafızaya hiç kayıt koymamıştı ve bunu kimse görmüyordu. "ok" yazan kaynakların bir
bölümünde sıra hiç gelmemişti (haftalık kaynak, eklendiği günden sonra günü gelmeden "ok" sayılıyordu), bir bölümünde akış okunuyor
ama bütün maddeleri eleniyordu. Burada her kaynağın son gerçek okuması, son haberi ve elenme nedeni tutulur.

  1. sırası gelen   Hiç okunmamış ya da günü kaçmış haftalık kaynak gününü beklemez (döngü başına ERKEN_SINIR). Günlük kaynak o gün
                    okunmadıysa hangi saatte olursa olsun okunur; başarısızsa günde en çok GUNLUK_DENEME kez.
  2. boş dönen      Akışı okunup hiç işe yarar madde vermeyen kaynak günde bir kez onarım yollarından geçirilir (app/erisim_onarim.py).
  3. kapalı kapı    DINLENME_HATA kez üst üste okunamayan site günde bir, yedi günü geçince üç günde bir denenir. Her döngüde dokuza kadar yolla
                    yeniden denemek engeli büyütür: 15 Aralık'ta değişen sunucu adresini on beş site o günden beri geri çeviriyordu. Dinlenen
                    kaynak son hatasıyla "okunamıyor" sayılmayı sürdürür; açılınca o gün olağan düzene döner. Engel aşılmaz.
  4. tetikleyici    Yeni haber, okunamayan belge ya da çoğalan sessiz kaynak, saatini bekleyen motoru aynı döngüde çalıştırır:
                    `$STATE/talepler/<motor>` dosyası, talep masasıyla aynı yol (scripts/server/cycle.sh `periyot`).

Sessiz yayıncı arıza değildir: maddeleri okunuyor ama hepsi eskiyse yayıncı yeni şey yazmamış olabilir. Ama hiç haber vermemiş ya da OLU_GUN
gündür susan akış terk edilmiş sayılır (çok sitede kayıtlı adres genel `/rss.xml`, haberler başka yerdedir); onun da öteki yolları denenir. Yayın yok, yapay zekâ yok.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

V2_KATMAN = "Veri toplama"
ERKEN_SINIR, GUNLUK_DENEME, HAFTA = 15, 3, 8  # OpenAlex'in ücretsiz günlük hakkı ortaktır; ilk okumalar döngülere yayılır
GORULEN_GUN, OLU_GUN, OLU_OKUMA = 40, 30, 3
YENI_HABER, HABER_ARA_SAAT, KANIT_ARA_SAAT, SESSIZ_ESIK, ARAMA_ARA_SAAT = 10, 3, 24, 25, 72
DINLENME_HATA, DINLENME_UZUN, DINLENME_ARA = 12, 7, 3  # üst üste hata (yaklaşık bir gün); gün; gün
ARIZA_NEDENLERI = ("boş akış", "tarihsiz", "adres", "diğer")


def oku(yol) -> dict:
    try:
        d = json.loads(Path(yol).read_text(encoding="utf-8")) if yol else {}
    except (OSError, ValueError):
        d = {}
    return {"kaynak": d.get("kaynak") or {}, "gorulen": d.get("gorulen") or {}, "tetik": d.get("tetik") or {}, "kanit": d.get("kanit")}


def yaz(yol, durum):
    gecici = Path(str(yol) + ".yeni")
    gecici.parent.mkdir(parents=True, exist_ok=True)
    gecici.write_text(json.dumps(durum, ensure_ascii=False), encoding="utf-8")
    gecici.replace(yol)


def sirasi_gelen(sources, durum, day) -> tuple[set, set]:
    """(bugün takvimini beklemeden okunacaklar, bugün artık okunmayacak günlük kaynaklar)."""
    bugun, hic, geciken, gunluk, bitti = date.fromisoformat(day), [], [], set(), set()
    for s in sources:
        g, k = s.get("okuma_gunu"), durum["kaynak"].get(s["name"], {})
        if not g:
            continue
        if g == "gunluk":
            denenen = k.get("deneme", 0) if k.get("deneme_gun") == day else 0
            (bitti if k.get("son") == day or denenen >= GUNLUK_DENEME else gunluk).add(s["name"])
        elif k.get("deneme_gun") == day:
            continue
        elif not k.get("son"):
            hic.append(s["name"])
        elif bugun - date.fromisoformat(k["son"]) >= timedelta(days=HAFTA):
            geciken.append(s["name"])
    return gunluk | set((hic + geciken)[:ERKEN_SINIR]), bitti


def dinleniyor(durum, source, day) -> dict | None:
    """Üst üste okunamayan sitenin bu döngüde denenmeyecek hâli (son durumu ve hatasıyla); denenecekse None.
    OpenAlex kanalları dışarıdadır: hataları sitenin değil ortak günlük hakkın hatasıdır ve gün içinde düzelir."""
    k = durum["kaynak"].get(source["name"], {})
    if k.get("hata", 0) < DINLENME_HATA or str(source.get("api") or "").startswith("openalex"):
        return None
    gun = date.fromisoformat(day)
    ara = DINLENME_ARA if gun - date.fromisoformat(k["hata_ilk"]) >= timedelta(days=DINLENME_UZUN) else 1
    if gun - date.fromisoformat(k["deneme_gun"]) >= timedelta(days=ara):
        return None
    return {"name": source["name"], "status": k["hata_durum"], "error": k.get("hata_metni"), "dinleniyor": True, "items": []}


def sayfalari_oku(yol, day) -> dict:
    """Okunmuş haber sayfaları (app/liste_okuyucu.py); listede uzun süredir görünmeyenler unutulur. Dosya bozuksa boş."""
    from app.liste_okuyucu import HAFIZA_GUN
    d, sinir = _json(yol) if yol else {}, (date.fromisoformat(day) - timedelta(days=HAFIZA_GUN)).isoformat()
    return {u: s for u, s in d.items() if isinstance(s, dict) and s.get("t") and s.get("b") and str(s.get("g") or "") >= sinir}


def _olu(k, day) -> bool:
    """Üç ayrı günde okundu, bütün maddeleri eskiydi ve ya hiç haber vermedi ya da OLU_GUN gündür vermiyor."""
    return (k.get("neden") == "eski" and k.get("okuma", 0) >= OLU_OKUMA
            and (not k.get("haber") or date.fromisoformat(day) - date.fromisoformat(k["haber"]) >= timedelta(days=OLU_GUN)))


def onarilacak(durum, ad, day) -> str:
    """"" | "bos" | "olu": boş dönen akış her gün, ölü akış yol bulunana dek haftada bir, bulunduktan sonra her gün onarılır."""
    k = durum["kaynak"].get(ad, {})
    if k.get("onarim") == day:
        return ""
    if k.get("onarildi") or _olu(k, day):
        if k.get("onarildi") or not k.get("onarim") or date.fromisoformat(day) - date.fromisoformat(k["onarim"]) >= timedelta(days=7):
            return "olu"
    return "bos"


def neden(sayac) -> str:
    """Okunan ama madde vermeyen kaynağın baskın nedeni."""
    if not sayac or not sayac.get("gorulen"):
        return "boş akış"
    e = sayac.get("elenen") or {}
    return max(e, key=e.get) if e else "diğer"


def isle(durum, results, day) -> dict:
    """Bu döngünün okumalarını kayda geçirir; döner: rapor özeti."""
    r = {"gun": day, "okunan": 0, "atlanan": 0, "haber_veren": 0, "okunamayan": 0, "dinlenen": 0, "bos_onarilan": []}
    for s in results:
        if s.get("status") == "sunucuda" or s.get("onbellek"):
            continue
        if s.get("atlandi"):
            r["atlanan"] += 1
            continue
        if s.get("dinleniyor"):
            r["dinlenen"] += 1
            continue
        k = durum["kaynak"].setdefault(s["name"], {})
        k["deneme"] = k.get("deneme", 0) + 1 if k.get("deneme_gun") == day else 1
        k["deneme_gun"] = day
        if s.get("bos_onarim"):
            k["onarim"], k["onarildi"] = day, bool(s["status"] == "ok" and s.get("item_count"))
        if s["status"] != "ok":
            r["okunamayan"] += 1
            k["hata"] = k.get("hata", 0) + 1
            k.setdefault("hata_ilk", day)
            k["hata_durum"], k["hata_metni"] = s["status"], str(s.get("error") or "")[:200]
            continue
        r["okunan"] += 1
        for a in ("hata", "hata_ilk", "hata_durum", "hata_metni"):
            k.pop(a, None)
        if k.get("son") != day:
            k["okuma"] = k.get("okuma", 0) + 1  # okunan gün sayısı
        k.setdefault("ilk", day)
        k["son"] = day
        if s.get("item_count"):
            r["haber_veren"] += 1
            if not s.get("bos_onarim"):  # kayıtlı adres kendi haber verdi
                k["onarildi"] = False
            k["haber"] = day
            k.pop("neden", None)
            if s.get("bos_onarim"):
                r["bos_onarilan"].append(s["name"])
        else:
            k["neden"] = neden(s.get("sayac"))
    return r


def susanlar(durum, day, gun=3) -> list:
    """Üç ayrı günde okunup madde veremeyen ve nedeni yayıncının suskunluğu olmayan kaynaklar ile ölü akışlar."""
    sinir = (date.fromisoformat(day) - timedelta(days=gun)).isoformat()
    return sorted(({"ad": ad, "neden": k["neden"], "son_haber": k.get("haber"), "okunan_gun": k.get("okuma", 0)}
                   for ad, k in durum["kaynak"].items() if (k.get("neden") in ARIZA_NEDENLERI or _olu(k, day)) and k.get("okuma", 0) >= gun
                   and (k.get("haber") or k.get("ilk") or day) <= sinir), key=lambda x: x["ad"])


def yeni_haber(durum, adaylar, day) -> list:
    """Daha önce görülmemiş adaylar; görülenler GORULEN_GUN gün saklanır."""
    yeni, ilk_kurulum = [], not durum["gorulen"]
    for c in adaylar:
        iz = hashlib.sha256(str(c.get("url", "")).encode()).hexdigest()[:12]
        if iz not in durum["gorulen"]:
            yeni.append(c)
        durum["gorulen"][iz] = day
    sinir = (date.fromisoformat(day) - timedelta(days=GORULEN_GUN)).isoformat()
    durum["gorulen"] = {k: v for k, v in durum["gorulen"].items() if v >= sinir}
    return [] if ilk_kurulum else yeni  # ilk kurulumda her şey yeni görünür; motor boşuna çalışmaz


def _json(yol):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def tetikle(durum, haber, susan, kanit, talepler, simdi) -> list:
    """Koşulu oluşan motor için istek bırakır. Aynı motor kendi ara süresinden sık tetiklenmez."""
    kosul = []
    turkiye = [c for c in haber if c.get("region") == "Türkiye" and not str(c.get("url", "")).startswith(("https://doi.org", "https://openalex.org"))]
    if len(turkiye) >= YENI_HABER:
        kosul.append(("sorun_avcisi", HABER_ARA_SAAT, f"{len(turkiye)} yeni Türkiye haberi geldi"))
    belge = (kanit.get("okunan") or {}).values()
    son_tur = [b.get("durum") for b in belge if b.get("gun") == max(x.get("gun", "") for x in belge)]
    if son_tur and "okundu" not in son_tur:
        kosul.append(("resmi_kanit", KANIT_ARA_SAAT, "son turda hiçbir belge okunamadı, sıradaki belgeler denenecek"))
    toplam = len(kanit.get("kanit") or [])
    if durum.get("kanit") is not None and toplam > durum["kanit"]:
        kosul.append(("neden_motoru", 0, f"{toplam - durum['kanit']} yeni resmî kanıt bulundu"))
    durum["kanit"] = toplam
    if len(susan) >= SESSIZ_ESIK:
        kosul.append(("kaynak_arama", ARAMA_ARA_SAAT, f"{len(susan)} kaynak bilgi vermiyor, yerine kaynak aranacak"))
    out = []
    for motor, ara, ne in kosul:
        son = durum["tetik"].get(motor)
        yol = Path(talepler) / motor
        if yol.exists() or (son and simdi - datetime.fromisoformat(son) < timedelta(hours=ara)):
            continue
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(ne, encoding="utf-8")
        durum["tetik"][motor] = simdi.isoformat(timespec="seconds")
        out.append({"motor": motor, "neden": ne})
    return out


def calistir(out, yol, talepler, kanit=None, simdi=None) -> dict:
    """Okuma turunun raporundan (source-intake.json) nöbet raporu ve tetikler. kanit: resmî kanıt motorunun kalıcı kaydı."""
    simdi, out = simdi or datetime.now(timezone.utc), Path(out)
    tur = _json(out / "source-intake.json")
    day = tur.get("date") or simdi.date().isoformat()
    durum = oku(yol)
    haber = yeni_haber(durum, tur.get("candidates") or [], day)
    susan = susanlar(durum, day)
    r = {**(tur.get("nobet") or {"gun": day}), "yeni_haber": len(haber), "susan": susan,
         "hic_okunmayan": sum(not k.get("son") for k in durum["kaynak"].values())}
    r["tetiklenen"] = tetikle(durum, haber, susan, _json(kanit) if kanit else {}, talepler, simdi)
    yaz(yol, durum)
    (out / "kaynak-nobeti.json").write_text(json.dumps({**r, "publish_enabled": False}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Kaynak nöbeti: susan kaynağı bulur, yeni bilgi gelince motoru tetikler (yayın yok)")
    p.add_argument("out")
    p.add_argument("--durum", required=True, help="source_intake'in de yazdığı nöbet kaydı")
    p.add_argument("--talepler", required=True, help="motor istekleri klasörü ($STATE/talepler)")
    p.add_argument("--resmi-kanit", help="resmî kanıt motorunun kalıcı kaydı ($STATE/neden/resmi-kanit.json)")
    a = p.parse_args(argv)
    r = calistir(a.out, a.durum, a.talepler, a.resmi_kanit)
    print("KAYNAK_NOBETI " + json.dumps({**r, "susan": len(r["susan"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
