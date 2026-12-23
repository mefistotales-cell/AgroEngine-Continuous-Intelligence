"""Resmî belge okuyucu: nedeni bilinmeyen toplu değişimler için kanıtı sunucu kendisi arar (haftada bir; yapay zekâ yok, yayın yok).

Kanıt dosyasını (`config/cause_evidence.json`) editör ya da ajan elle doldurur. Tarım ve Orman Bakanlığı belgeleri ise yalnız
sunucudan okunabiliyor. Bu adım, Bakanlık taramasının (`app/tob_envanter.py`) bulduğu PDF bağlantılarından ürünü ve yılı uyanları
okur; cümle, nedeni yazan resmî belge kuralını (`cause_evidence.resmi_neden`) geçerse alıntıyı ve sayfasını saklar. Neden motoru
(`app/neden_motoru.py`) bu dosyayı elle girilen kanıtla birlikte değerlendirir.

Otomatik okumada kural daha sıkıdır, çünkü cümleyi kimse gözle okumamıştır:
  - neden bağı açık yazılmış olacak ("nedeniyle", "dolayı", "sonucu" …);
  - cümledeki yıl yalnız grubun yılı olacak; önceki yıl ancak karşılaştırma için geçebilir;
  - beklenti, öngörü, olumsuz etki cümlesi ve başka ülkeyi anlatan cümle alınmaz;
  - artış ve azalış aynı cümledeyse alınmaz (hangi ürüne ait olduğu belli olmaz).

robots.txt kapısı ve indirme kuralları Bakanlık belge okuyucusununkiyle aynıdır. Ham PDF saklanmaz.

Kullanım: python -m app.resmi_kanit <çıktı klasörü> --durum tob-erisim.sqlite3 --klasor <neden klasörü>
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import time
import urllib.parse

from app import cause_evidence as ce, cause_groups, tob_belge

V2_KATMAN = "Uzman araştırma motorları"
DOSYA = "resmi-kanit.json"
KAYNAK_ID = ce.OTOMATIK_KAYNAK
ALAN_SONEKI = ".tarimorman.gov.tr"
PARTI, BUTCE_SN, ALAN_ARALIGI_SN, YENIDEN_GUN, HATA_GUN = 8, 540, 5, 180, 14
IZIN_BAKILAN = 400  # izni bakılan aday üst sınırı; izin denetimi belge indirmez

# Sıralamadaki ürün kodu → (cümlede aranan ad, belge adında aranan ek ad). Ad yazılmayan ürün için belge aranmaz.
URUN = {
    "01_19_10_20_00": (["mısır"], []), "apple": (["elma"], []), "onion": (["soğan"], []), "grape": (["üzüm"], []),
    "01_11_93_00_00": (["kanola", "kolza"], ["yağlı tohum"]), "01_19_10_12_00": (["yonca"], ["yem bitki"]),
    "01_19_10_13_00": (["korunga"], ["yem bitki"]), "01_19_10_31_00": (["bezelye"], ["yem bitki"]),
    "barley": (["arpa"], ["hububat", "tahıl"]), "lentil": (["mercimek"], ["baklagil"]), "sunflower": (["ayçiçe"], ["yağlı tohum"]),
    "01_11_99_00_03": (["aspir"], ["yağlı tohum"]), "01_28_30_00_08": (["haşhaş"], []), "01_11_99_00_02": (["haşhaş"], []),
    "01_24_23_00_01": (["kayısı"], []), "01_24_23_00_02": (["zerdali"], ["kayısı"]), "01_25_35_00_00": (["ceviz"], ["sert kabuklu"]),
    "01_25_31_00_00": (["badem"], ["sert kabuklu"]), "01_28_30_00_19": (["lavanta"], ["tıbbi"]), "01_28_19_00_08": (["çörek otu"], ["tıbbi"]),
    "sugar_beet": (["şeker pancarı"], []), "olive": (["zeytin"], []), "01_24_21_00_00": (["armut"], []), "01_24_22_00_00": (["ayva"], []),
    "01_24_24_00_01": (["kiraz"], []), "01_24_24_00_02": (["vişne"], ["kiraz"]), "01_24_25_00_00": (["şeftali"], []),
    "01_24_26_00_00": (["nektarin"], ["şeftali"]), "01_24_27_00_00": (["erik"], []),
}
OLCU = {"crop_production": ["üretim", "rekolte"], "crop_yield": ["verim"], "harvested_area": ["ekim alan", "ekiliş", "hasat edilen alan"]}
_BAG = re.compile(r"neden(?:iyle|lerle|iyledir)|sebebiyle|sebeplerle|dolayı|yüzünden|sonucu|etkisiyle|bağlı olarak|kaynaklı", re.I)
_BEKLENTI = re.compile(r"öngör|beklen|tahmin ed|projeksiyon|olabilir|olacağı|muhtemel|etkilemedi|etkilenmedi|zarar görmedi|görülmedi", re.I)
_BASKA_ULKE = re.compile(r"\b(?:dünya|abd|amerika|ab(?:'|’|\b)|avrupa|ispanya|italya|yunanistan|fransa|çin|hindistan|iran|ırak|suriye|rusya|"
                         r"ukrayna|avustralya|kanada|arjantin|brezilya|özbekistan|şili|polonya)", re.I)
_YIL = re.compile(r"\b(?:19|20)\d{2}\b")
_ARTIS, _DUSUS = re.compile(r"\b(?:artmış|arttı|artış|artarak|yükselmiş|yükseldi)", re.I), re.compile(r"\b(?:azal|düşmüş|düştü|düşüş|düşerek|gerile)", re.I)


def gruplar(veri) -> list:
    """Elle girilen kanıtla açıklanmayan gruplar; kanıt dosyasındakiyle aynı biçimde."""
    acik = {g["group_key"] for g in ce.evaluate(veri)["groups"] if g["durum"] == "açıklandı"}
    out = []
    for r in cause_groups.load_ranking():
        ad = URUN.get(r["product_slug"])
        if ad and r["group_key"] not in acik:
            out.append({"group_key": r["group_key"], "year": r["year"], "tokens": ad[0], "metric_tokens": OLCU[r["metric"]], "_belge": ad[0] + ad[1]})
    return out


def _kucuk(metin):
    return (metin or "").replace("İ", "i").replace("I", "ı").lower()


def adaylar(durum, gruplar_, gecmis, gun: date, sinir=PARTI) -> list:
    """Adında ya da bağlantı metninde ürün ve uygun yıl geçen Bakanlık PDF'leri: önce ürün raporu, sonra olay yılına en yakın olan."""
    if not Path(durum).exists():
        return []
    db = sqlite3.connect(f"file:{durum}?mode=ro", uri=True)
    try:
        satirlar = db.execute("SELECT url, metin FROM belge WHERE uzanti = 'pdf'").fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        db.close()
    out = []
    for url, metin in satirlar:
        host = urllib.parse.urlsplit(url).hostname or ""
        onceki = gecmis.get(url)
        if not url.startswith("https://") or not host.endswith(ALAN_SONEKI) or (onceki and onceki["sonraki"] > gun.isoformat()):
            continue
        ad = _kucuk(urllib.parse.unquote(url.rsplit("/", 1)[-1]) + " " + (metin or ""))
        yillar = {int(y) for y in _YIL.findall(_kucuk(urllib.parse.unquote(url)) + " " + ad)}
        uyan = [(y - int(g["year"])) for g in gruplar_ for y in yillar if 0 <= y - int(g["year"]) <= 2 and any(b in ad for b in g["_belge"])]
        if uyan:
            out.append((0 if "tepge" in _kucuk(url) else 1, min(uyan), url))
    return [u for *_, u in sorted(out)[:sinir]]


def cumle_uygun(cumle, grup) -> bool:
    """Gözle okunmamış cümle için ek süzgeç; resmî belge kuralından önce uygulanır."""
    yil, yillar = grup["year"], set(_YIL.findall(cumle))
    onceki = str(int(yil) - 1)
    if yil not in yillar or not yillar <= {yil, onceki} or (onceki in yillar and not re.search(r"göre|kıyasla", cumle, re.I)):
        return False
    return bool(40 <= len(cumle) <= 400 and _BAG.search(cumle) and not _BEKLENTI.search(cumle) and not _BASKA_ULKE.search(cumle)
                and not (_ARTIS.search(cumle) and _DUSUS.search(cumle)))


def cumlelerden(bloklar, url, gruplar_, gun: date) -> list:
    """Belge metni → kural geçen kanıtlar: [(grup, kanıt satırı)]."""
    out, gorulen = [], set()
    for b in bloklar:
        for cumle in tob_belge.cumleler(ce.normalize(b.get("text"))):
            for g in gruplar_:
                if (g["group_key"], cumle) in gorulen or not cumle_uygun(cumle, g):
                    continue
                kimlik = hashlib.sha256((url + cumle).encode()).hexdigest()[:12]
                satir = {"id": f"e-oto-{kimlik}", "source_id": KAYNAK_ID, "source_url": url, "retrieved_at": gun.isoformat(), "doc_date": None,
                         "publisher": "Tarım ve Orman Bakanlığı", "origin_id": "tuik", "kanit_sinifi": "K3", "nedensellik": True, "primary": True,
                         "news": False, "locator": f"s. {b.get('page') or '?'}", "stance": "destekler", "quote": cumle}
                if ce.resmi_neden([satir], g, {KAYNAK_ID: ce.OTOMATIK_YAYIMCI}):
                    gorulen.add((g["group_key"], cumle))
                    out.append((g["group_key"], satir))
    return out


def yukle(klasor) -> dict:
    p = Path(klasor) / DOSYA
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"okunan": {}, "kanit": []}


def birlestir(veri, oto) -> dict:
    """Elle girilen kanıt + otomatik bulunan. Elle girilen dosya değişmez; aynı kimlik iki kez eklenmez."""
    if not oto.get("kanit"):
        return veri
    acik, tanim = {b["group_key"] for b in veri["batch"]}, {g["group_key"]: g for g in gruplar(veri)}
    out = {**veri, "batch": list(veri["batch"]), "evidence": list(veri["evidence"]), "links": list(veri["links"])}
    var = {e["id"] for e in out["evidence"]}
    for k in oto["kanit"]:
        anahtar, satir = k["grup"], k["kanit"]
        if anahtar not in tanim:  # bu arada elle açıklanmış
            continue
        if satir["id"] not in var:
            var.add(satir["id"])
            out["evidence"].append(satir)
        if anahtar not in acik:
            acik.add(anahtar)
            out["batch"].append({a: v for a, v in tanim[anahtar].items() if a != "_belge"})
            out["links"].append({"id": f"h-oto-{len(acik)}-veri", "group_key": anahtar, "category": "veri_tanim", "subtype": "aday", "evidence_ids": []})
        out["links"].append({"id": f"h-{satir['id']}-{len(out['links'])}", "group_key": anahtar, "category": "iklim", "subtype": "otomatik",
                             "evidence_ids": [satir["id"]]})
    return out


def _izinli(url, robots_for):
    try:
        return robots_for(url).can_fetch(tob_belge.AJAN, url)
    except Exception:  # noqa: BLE001 — izin öğrenilemiyorsa yok sayılır, belge istenmez
        return False


def _oku(url, cfg, indir, sure_sn):
    """(durum, bloklar). İstisna fırlatmaz; engel aşılmaz."""
    try:
        data = indir(url)["data"] or b""
        if not data.startswith(b"%PDF"):
            return "PDF değil", []
        if tob_belge.pdfplumber_var():  # yalnız cümle gerekir; tablo yapısı gerekmediği için hızlı yol yeter
            return "okundu", tob_belge.pdfplumber_cozumle(data, cfg)[0]
        return "okundu", tob_belge.cozumle(data, cfg, None, sure_sn)[0]
    except Exception as e:  # noqa: BLE001 — belge hatası adımı düşürmez, raporda görünür
        return f"hata: {type(e).__name__}", []


def calistir(out, durum, klasor, gun=None, veri=None, indir=None, robots_for=None, uyku=time.sleep) -> dict:
    from app import robots_gate, source_files, source_intake as si, tob_envanter as te
    gun, klasor = gun or datetime.now(timezone.utc).date(), Path(klasor)
    veri, oto = veri or ce.load(), yukle(klasor)
    b = te.yapilandirma()["belge_isleme"]
    indir = indir or (lambda u: source_files.fetch(u, None, agent=si.AGENT, max_bytes=b["en_buyuk_bayt"]))
    robots_for = robots_for or (lambda u: robots_gate.rules_for(f"https://{urllib.parse.urlsplit(u).hostname}/robots.txt", si.fetch_robots))
    aranan = gruplar(veri)
    secilen, t0, say, yeni = [], time.monotonic(), Counter(), 0
    # 22 Aralık 2026: partinin sekiz yeri de robots.txt'nin yasakladığı belgelere gitti, motor hiçbir şey okuyamadı. İzin partiden önce
    # bakılır; yasaklı belge yer tutmaz, HATA_GUN sonra yeniden bakılır (kural değişmiş olabilir).
    for url in adaylar(durum, aranan, oto["okunan"], gun, IZIN_BAKILAN):
        if len(secilen) >= PARTI:
            break
        if _izinli(url, robots_for):
            secilen.append(url)
            continue
        say["robots yasağı"] += 1
        oto["okunan"][url] = {"gun": gun.isoformat(), "durum": "robots yasağı",
                              "sonraki": date.fromordinal(gun.toordinal() + HATA_GUN).isoformat()}
    for i, url in enumerate(secilen):
        kalan = BUTCE_SN - (time.monotonic() - t0)
        if kalan < 30:
            say["süre yetmedi"] += len(secilen) - i
            break
        if i:
            uyku(ALAN_ARALIGI_SN)
        sonuc, bloklar = _oku(url, tob_belge._cfg(te.yapilandirma()), indir, min(kalan, 180))
        say[sonuc] += 1
        bekle = YENIDEN_GUN if sonuc == "okundu" else HATA_GUN
        oto["okunan"][url] = {"gun": gun.isoformat(), "durum": sonuc, "sonraki": date.fromordinal(gun.toordinal() + bekle).isoformat()}
        var = {(k["grup"], k["kanit"]["id"]) for k in oto["kanit"]}
        for grup, satir in cumlelerden(bloklar, url, aranan, gun):
            if (grup, satir["id"]) not in var:
                oto["kanit"].append({"grup": grup, "kanit": satir})
                yeni += 1
    klasor.mkdir(parents=True, exist_ok=True)
    (klasor / DOSYA).write_text(json.dumps(oto, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = {"gun": gun.isoformat(), "aranan_grup": len(aranan), "secilen_belge": len(secilen), "belge": dict(say), "yeni_kanit": yeni,
         "toplam_kanit": len(oto["kanit"]), "kanitli_grup": len({k["grup"] for k in oto["kanit"]}), "okunan_toplam": len(oto["okunan"]),
         "son_kanitlar": [{"grup": k["grup"], "kaynak": k["kanit"]["source_url"], "yer": k["kanit"]["locator"], "alinti": k["kanit"]["quote"]}
                          for k in oto["kanit"][-10:]], "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / DOSYA).write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Nedeni bilinmeyen toplu değişimler için Bakanlık belgelerinde neden cümlesi arar (yayın yok)")
    p.add_argument("out")
    p.add_argument("--durum", required=True, help="Bakanlık taramasının sqlite dosyası (belge bağlantıları; yalnız okunur)")
    p.add_argument("--klasor", required=True, help="neden motorunun klasörü; bulunan kanıt burada saklanır")
    a = p.parse_args(argv)
    r = calistir(a.out, a.durum, a.klasor)
    print("RESMI_KANIT " + json.dumps({k: v for k, v in r.items() if k != "son_kanitlar"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
