"""TÜİK SDMX Web Servisi'nden tarım ve hayvancılık veri setlerini indirir (yalnız elle başlatılan iş akışı).

Kimlik: TUIK_API_KEY ortam değişkeni (TÜİK Veri Portalı'nda SMS doğrulamasıyla üretilen kişisel anahtar; GitHub
secret). Anahtar giris.tuik.gov.tr'den kısa ömürlü erişim belirtecine çevrilir; veri nsiws.tuik.gov.tr/rest'ten
Bearer belirteçle çekilir. Anahtar, belirteç ve sunucu yanıt gövdesi hiçbir yere yazılmaz ya da yazdırılmaz.

Adımlar:
1. Bütün veri seti listesi (dataflow) çekilir: `dataflows.csv`.
2. Adı tarım/hayvancılık anahtar sözcüklerinden birini içeren setler seçilir (`KONULAR`).
3. Seçilen her setin verisi (başlangıç yılı `--baslangic`) CSV olarak indirilir; CSV verilmezse SDMX-ML saklanır.
4. `manifest.json`: set kimliği, adı, sürüm, istek adresi (belirteçsiz), HTTP durumu, satır sayısı, SHA-256.

Kaynak: TÜİK (https://veriportali.tuik.gov.tr). Kullanımda kaynak gösterilir; publish_enabled false.

    TUIK_API_KEY=... python -m scripts.tuik_sdmx_indir --out tuik_sdmx [--baslangic 2019] [--en-cok 80]
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
REST = "https://nsiws.tuik.gov.tr/rest"
KAYNAK = "https://veriportali.tuik.gov.tr/tr"
CSV_ACCEPT = "application/vnd.sdmx.data+csv;version=1.0.0;labels=both"
XML_ACCEPT = "application/vnd.sdmx.genericdata+xml;version=2.1"

# Konu -> ad içinde aranan sözcükler (küçük harf, Türkçe). Kullanıcının istediği 9 tabloyu kapsar.
KONULAR = {
    "hayvan_sayilari": ("hayvan sayı", "hayvan varlı", "büyükbaş", "küçükbaş", "sığır", "manda", "koyun", "keçi"),
    "hayvansal_uretim_sut": ("süt", "sağılan", "hayvansal ürün", "hayvansal üretim"),
    "kanatli_yumurta": ("kanatlı", "kümes", "tavuk", "yumurta", "hindi"),
    "uretici_fiyatlari": ("üretici fiyat", "tarım ürünleri fiyat", "tarımsal ürün fiyat"),
    "girdi_fiyatlari": ("girdi fiyat", "tarım-gfe", "gübre", "mazot", "zirai ilaç", "tohum fiyat", "yem fiyat"),
    "tarim_alanlari": ("tarım alan", "tarımsal alan", "nadas", "sulanan", "arazi"),
    "alet_makine": ("alet", "makine", "traktör", "biçerdöver"),
    "bitkisel_uretim_yem": ("bitkisel üretim", "bitkisel ürün", "yem bitki", "yonca", "fiğ", "silaj", "tahıl",
                            "sebze", "meyve"),
    "genel_tarim": ("tarım", "tarımsal", "hayvancılık", "hayvansal"),
}


def tr_kucuk(s):
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


def konular(ad):
    """Ad hangi konulara düşüyor (boş liste: ilgisiz)."""
    a = tr_kucuk(ad)
    return [k for k, sozcukler in KONULAR.items() if any(s in a for s in sozcukler)]


def _yerel(tag):
    return tag.rsplit("}", 1)[-1]


def dataflow_listesi(xml_bytes):
    """SDMX 2.1 yapı iletisinden [{'id','agency','version','ad_tr','ad_en'}]. Ad alanından bağımsız okunur."""
    kok = ET.fromstring(xml_bytes)
    out = []
    for el in kok.iter():
        if _yerel(el.tag) != "Dataflow" or "id" not in el.attrib:
            continue
        adlar = {}
        for c in el:
            if _yerel(c.tag) == "Name":
                dil = c.attrib.get("{http://www.w3.org/XML/1998/namespace}lang", "")
                adlar[dil] = (c.text or "").strip()
        out.append({"id": el.attrib["id"], "agency": el.attrib.get("agencyID", "TR"),
                    "version": el.attrib.get("version", "latest"),
                    "ad_tr": adlar.get("tr", ""), "ad_en": adlar.get("en", "")})
    return out


def _http(url, headers, data=None, timeout=180):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""


def belirtec():
    anahtar = os.environ.get("TUIK_API_KEY", "").strip()
    if not anahtar:
        raise SystemExit("TUIK_API_KEY boş: GitHub secret adı TUIK_API_KEY, TUIK_SDMX_API_KEY, TUIK_KEY ya da TUIK_API olmalı.")
    govde = urllib.parse.urlencode([("grant_type", "password"), ("client_id", "nsi-ws-consumer"),
                                    ("api_key", anahtar)]).encode()
    durum, ham, _ = _http(TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, govde, timeout=60)
    if durum != 200:
        raise SystemExit(f"TÜİK erişim belirteci alınamadı (HTTP {durum}). Anahtar geçersiz ya da süresi dolmuş olabilir.")
    tok = json.loads(ham).get("access_token")
    if not tok:
        raise SystemExit("Belirteç yanıtında access_token yok.")
    return tok


def _istek(url, tok, accept, deneme=3):
    son = None
    for i in range(deneme):
        try:
            durum, ham, tur = _http(url, {"Authorization": f"Bearer {tok}", "Accept": accept})
        except OSError as e:
            son = (0, b"", f"ağ hatası: {type(e).__name__}")
        else:
            son = (durum, ham, tur)
            if durum == 200 or durum < 500:
                return son
        time.sleep(5 * (i + 1))
    return son


def indir(out, baslangic, en_cok, bekle=1.0):
    out = Path(out)
    (out / "veri").mkdir(parents=True, exist_ok=True)
    tok = belirtec()
    zaman = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    liste_url = f"{REST}/dataflow/TR/all/latest"
    durum, ham, _ = _istek(liste_url, tok, "application/vnd.sdmx.structure+xml;version=2.1")
    if durum != 200:
        liste_url = f"{REST}/dataflow"
        durum, ham, _ = _istek(liste_url, tok, "application/vnd.sdmx.structure+xml;version=2.1")
    if durum != 200:
        raise SystemExit(f"Veri seti listesi alınamadı (HTTP {durum}).")
    (out / "dataflows.xml").write_bytes(ham)
    akislar = dataflow_listesi(ham)
    with open(out / "dataflows.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "agency", "version", "ad_tr", "ad_en", "konular"])
        w.writeheader()
        for a in akislar:
            w.writerow({**a, "konular": " ".join(konular(a["ad_tr"] + " " + a["ad_en"]))})
    secilen = [a for a in akislar if konular(a["ad_tr"] + " " + a["ad_en"])][:en_cok]
    kayitlar = []
    for a in secilen:
        q = urllib.parse.urlencode({"startPeriod": str(baslangic)})
        url = f"{REST}/data/{a['agency']},{a['id']},{a['version']}/all?{q}"
        durum, ham, tur = _istek(url, tok, CSV_ACCEPT)
        bicim = "csv"
        if durum in (406, 415) or (durum == 200 and "csv" not in tur.lower()):
            durum, ham, tur = _istek(url, tok, XML_ACCEPT)
            bicim = "xml"
        kayit = {**a, "konular": konular(a["ad_tr"] + " " + a["ad_en"]), "istek": url, "http": durum,
                 "bicim": bicim, "dosya": "", "bayt": 0, "satir": None, "sha256": ""}
        if durum == 200 and ham:
            ad = f"veri/{a['id']}.{bicim}"
            (out / ad).write_bytes(ham)
            kayit.update(dosya=ad, bayt=len(ham), sha256=hashlib.sha256(ham).hexdigest(),
                         satir=(ham.count(b"\n") - 1) if bicim == "csv" else None)
        kayitlar.append(kayit)
        print(f"{a['id']}: HTTP {durum}, {kayit['bayt']} bayt", flush=True)
        time.sleep(bekle)
    manifest = {"kaynak": "TÜİK SDMX Web Servisi", "kaynak_url": KAYNAK, "rest": REST, "indirme_zamani": zaman,
                "baslangic_yili": baslangic, "dataflow_sayisi": len(akislar), "secilen": len(secilen),
                "indirilen": sum(1 for k in kayitlar if k["dosya"]), "publish_enabled": False,
                "not": "Ham TÜİK verisi; kullanımda kaynak gösterilir. Seçim veri seti adındaki sözcüklere göre "
                       "yapıldı, dataflows.csv tam listedir.", "veri_setleri": kayitlar}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="tuik_sdmx")
    p.add_argument("--baslangic", type=int, default=2019)
    p.add_argument("--en-cok", type=int, default=80)
    a = p.parse_args(argv)
    m = indir(a.out, a.baslangic, a.en_cok)
    print(json.dumps({k: m[k] for k in ("dataflow_sayisi", "secilen", "indirilen")}, ensure_ascii=False))
    return 0 if m["dataflow_sayisi"] else 1


if __name__ == "__main__":
    sys.exit(main())
