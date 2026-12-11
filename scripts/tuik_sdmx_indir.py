"""TÜİK SDMX Web Servisi'nden tarım ve hayvancılık veri setlerini indirir (elle ya da aylık iş akışı).

Kimlik: TUIK_API_KEY ortam değişkeni (TÜİK Veri Portalı'nda SMS doğrulamasıyla üretilen kişisel anahtar; GitHub
secret). Anahtar giris.tuik.gov.tr'den kısa ömürlü erişim belirtecine çevrilir; veri nsiws.tuik.gov.tr/rest'ten
Bearer belirteçle çekilir. Anahtar, belirteç ve sunucu yanıt gövdesi hiçbir yere yazılmaz ya da yazdırılmaz.

Belirtecin ömrü kısadır (11 Aralık 2026 koşusunda yaklaşık 5 dakikada doldu, sonraki istekler 401 aldı). Bu yüzden
belirteç `YENILE_SN` saniyede bir ve her 401'de yenilenir; istek bir kez tekrarlanır.

Seçim:
1. `config/tuik_sdmx_setleri.json` içindeki kimlikler (editörün 9 tablolu listesi), her zaman ve önce.
2. Keşif: kimliği `kimlik_sozcukleri`nden birini içeren ve `dislanan_sozcukler`den hiçbirini içermeyen setler
   (`kesif_en_cok` ile sınırlı). Ad sözcüğüyle seçim yapılmaz: 11 Aralık'ta motorlu taşıt setlerini seçtirmişti.
Tam liste (`dataflows.csv`) her koşuda yazılır ve kayda dökülür, eksik kimlikler oradan bulunur.

Yanıt denetimi: HTML ya da virgülsüz ilk satır `gecersiz_yanit`, yalnız başlık satırı `bos` sayılır; bunlar indirilmiş
sayılmaz.

    TUIK_API_KEY=... python -m scripts.tuik_sdmx_indir --out tuik_sdmx [--baslangic 2019]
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

ROOT = Path(__file__).resolve().parents[1]
AYAR = ROOT / "config" / "tuik_sdmx_setleri.json"
TOKEN_URL = "https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token"
REST = "https://nsiws.tuik.gov.tr/rest"
KAYNAK = "https://veriportali.tuik.gov.tr/tr"
CSV_ACCEPT = "application/vnd.sdmx.data+csv;version=1.0.0;labels=both"
XML_ACCEPT = "application/vnd.sdmx.genericdata+xml;version=2.1"
YAPI_ACCEPT = "application/vnd.sdmx.structure+xml;version=2.1"
YENILE_SN = 180

# Konu etiketleri (yalnız etiket; seçim kimlikle yapılır).
KONULAR = {
    "hayvan_sayilari": ("hayvan sayı", "hayvan varlı", "büyükbaş", "küçükbaş", "sığır", "manda", "koyun", "keçi"),
    "hayvansal_uretim_sut": ("süt", "sağılan", "hayvansal ürün", "hayvansal üretim"),
    "kanatli_yumurta": ("kanatlı", "kümes", "tavuk", "yumurta", "hindi"),
    "uretici_fiyatlari": ("üretici fiyat", "tarım ürünleri fiyat", "tarımsal ürün fiyat"),
    "girdi_fiyatlari": ("girdi fiyat", "gübre", "mazot", "zirai ilaç", "tohum fiyat", "yem fiyat"),
    "tarim_alanlari": ("tarım alan", "tarımsal alan", "nadas", "sulanan"),
    "alet_makine": ("tarım alet", "tarımsal alet", "biçerdöver", "tarım makine"),
    "bitkisel_uretim_yem": ("bitkisel üretim", "bitkisel ürün", "yem bitki", "yonca", "fiğ", "silaj", "tahıl"),
}


def tr_kucuk(s):
    return (s or "").replace("I", "ı").replace("İ", "i").lower()


def konular(ad):
    a = tr_kucuk(ad)
    return [k for k, sozcukler in KONULAR.items() if any(s in a for s in sozcukler)]


def ayar():
    return json.loads(AYAR.read_text(encoding="utf-8"))


def _yerel(tag):
    return tag.rsplit("}", 1)[-1]


def dataflow_listesi(xml_bytes):
    """SDMX 2.1 yapı iletisinden [{'id','agency','version','ad_tr','ad_en'}]. Ad alanından bağımsız okunur;
    dil etiketi 'tr-TR' gibi olsa da ilk iki harfe bakılır, dil etiketsiz ad Türkçe sayılır."""
    kok = ET.fromstring(xml_bytes)
    out = []
    for el in kok.iter():
        if _yerel(el.tag) != "Dataflow" or "id" not in el.attrib:
            continue
        adlar = {}
        for c in el:
            if _yerel(c.tag) == "Name":
                dil = c.attrib.get("{http://www.w3.org/XML/1998/namespace}lang", "tr")[:2].lower()
                adlar.setdefault(dil, (c.text or "").strip())
        out.append({"id": el.attrib["id"], "agency": el.attrib.get("agencyID", "TR"),
                    "version": el.attrib.get("version", "latest"),
                    "ad_tr": adlar.get("tr", ""), "ad_en": adlar.get("en", "")})
    return out


def secim(akislar, cfg):
    """(istenen, kesif, listede_olmayan_istenen). İstenenler ayardaki sırayla; keşif kimlik sözcüğüyle."""
    by_id = {a["id"]: a for a in akislar}
    istenen_idler = [s["id"] for s in cfg["setler"]]
    istenen = [by_id[i] for i in istenen_idler if i in by_id]
    yok = [i for i in istenen_idler if i not in by_id]
    kesif = []
    for a in akislar:
        k = a["id"].upper()
        if a["id"] in istenen_idler:
            continue
        if any(s in k for s in cfg["kimlik_sozcukleri"]) and not any(s in k for s in cfg["dislanan_sozcukler"]):
            kesif.append(a)
    return istenen, kesif[: cfg["kesif_en_cok"]], yok


def yanit_denetimi(ham, tur, bicim):
    """('tamam' | 'bos' | 'gecersiz_yanit', CSV satır sayısı)."""
    if not ham or "html" in (tur or "").lower():
        return "gecersiz_yanit", None
    if bicim == "xml":
        return ("tamam" if b"Obs" in ham else "bos"), None
    if ham[:512].lstrip()[:1] == b"<":
        return "gecersiz_yanit", None
    ilk = ham.split(b"\n", 1)[0]
    if b"," not in ilk and b";" not in ilk:
        return "gecersiz_yanit", None
    satir = sum(1 for x in ham.split(b"\n")[1:] if x.strip())
    return ("tamam" if satir else "bos"), satir


def _http(url, headers, data=None, timeout=300):
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read(), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, b"", ""


class Oturum:
    """Belirteci tutar; YENILE_SN dolunca ve 401'de yeniler. Belirteç dışarı verilmez."""

    def __init__(self, saat=time.monotonic):
        self._saat = saat
        self._tok = None
        self._alindi = 0.0
        self.yenileme = 0

    def _yenile(self):
        anahtar = os.environ.get("TUIK_API_KEY", "").strip()
        if not anahtar:
            raise SystemExit("TUIK_API_KEY boş: GitHub secret adı TUIK_API_KEY, TUIK_SDMX_API_KEY, TUIK_KEY ya da "
                             "TUIK_API olmalı.")
        govde = urllib.parse.urlencode([("grant_type", "password"), ("client_id", "nsi-ws-consumer"),
                                        ("api_key", anahtar)]).encode()
        durum, ham, _ = _http(TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, govde, timeout=60)
        if durum != 200:
            raise SystemExit(f"TÜİK erişim belirteci alınamadı (HTTP {durum}). Anahtar geçersiz ya da süresi "
                             "dolmuş olabilir.")
        tok = json.loads(ham).get("access_token")
        if not tok:
            raise SystemExit("Belirteç yanıtında access_token yok.")
        self._tok, self._alindi = tok, self._saat()
        self.yenileme += 1

    def istek(self, url, accept, deneme=3):
        if self._tok is None or self._saat() - self._alindi > YENILE_SN:
            self._yenile()
        son = (0, b"", "")
        yenilendi = False
        for i in range(deneme + 1):
            try:
                son = _http(url, {"Authorization": f"Bearer {self._tok}", "Accept": accept})
            except OSError as e:
                son = (0, b"", f"ağ hatası: {type(e).__name__}")
            else:
                if son[0] == 401 and not yenilendi:
                    self._yenile()
                    yenilendi = True
                    continue
                if son[0] == 200 or son[0] < 500:
                    return son
            time.sleep(5 * (i + 1))
        return son


def belirtec():
    """Tek seferlik belirteç (test ve elle deneme için)."""
    o = Oturum()
    o._yenile()
    return o._tok


def indir(out, baslangic, en_cok=None, bekle=1.0, oturum=None, cfg=None):
    out = Path(out)
    (out / "veri").mkdir(parents=True, exist_ok=True)
    cfg = dict(cfg or ayar())
    if en_cok is not None:
        cfg["kesif_en_cok"] = en_cok
    ot = oturum or Oturum()
    zaman = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    liste_url = f"{REST}/dataflow/TR/all/latest"
    durum, ham, _ = ot.istek(liste_url, YAPI_ACCEPT)
    if durum != 200:
        liste_url = f"{REST}/dataflow"
        durum, ham, _ = ot.istek(liste_url, YAPI_ACCEPT)
    if durum != 200:
        raise SystemExit(f"Veri seti listesi alınamadı (HTTP {durum}).")
    (out / "dataflows.xml").write_bytes(ham)
    akislar = dataflow_listesi(ham)
    istenen, kesif, yok = secim(akislar, cfg)
    tablo_no = {s["id"]: s["tablo"] for s in cfg["setler"]}
    with open(out / "dataflows.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "agency", "version", "ad_tr", "ad_en", "konular"])
        w.writeheader()
        for a in akislar:
            w.writerow({**a, "konular": " ".join(konular(a["ad_tr"] + " " + a["ad_en"]))})
            print(f"LISTE {a['id']} | {a['ad_tr'] or a['ad_en']}", flush=True)
    for i in yok:
        print(f"::warning::Ayardaki kimlik TÜİK listesinde yok: {i}", flush=True)
    kayitlar = []
    for kaynak, a in [("istenen", x) for x in istenen] + [("kesif", x) for x in kesif]:
        q = urllib.parse.urlencode({"startPeriod": str(baslangic)})
        url = f"{REST}/data/{a['agency']},{a['id']},{a['version']}/all?{q}"
        durum, ham, tur = ot.istek(url, CSV_ACCEPT)
        bicim = "csv"
        if durum in (406, 415) or (durum == 200 and "csv" not in (tur or "").lower()):
            durum, ham, tur = ot.istek(url, XML_ACCEPT)
            bicim = "xml"
        sonuc, satir = yanit_denetimi(ham, tur, bicim) if durum == 200 else (f"http_{durum}", None)
        kayit = {**a, "secim": kaynak, "tablo": tablo_no.get(a["id"]),
                 "konular": konular(a["ad_tr"] + " " + a["ad_en"]), "istek": url, "http": durum, "bicim": bicim,
                 "sonuc": sonuc, "dosya": "", "bayt": len(ham or b""), "satir": satir, "sha256": ""}
        if sonuc == "tamam":
            ad = f"veri/{a['id']}.{bicim}"
            (out / ad).write_bytes(ham)
            kayit.update(dosya=ad, sha256=hashlib.sha256(ham).hexdigest())
        kayitlar.append(kayit)
        print(f"{a['id']} [{kaynak}]: HTTP {durum}, {sonuc}, {kayit['bayt']} bayt, satır {satir}", flush=True)
        time.sleep(bekle)
    manifest = {"kaynak": "TÜİK SDMX Web Servisi", "kaynak_url": KAYNAK, "rest": REST, "indirme_zamani": zaman,
                "baslangic_yili": baslangic, "dataflow_sayisi": len(akislar), "istenen": len(istenen),
                "istenen_listede_yok": yok, "kesif": len(kesif),
                "indirilen": sum(1 for k in kayitlar if k["sonuc"] == "tamam"),
                "istenen_indirilen": sum(1 for k in kayitlar if k["sonuc"] == "tamam" and k["secim"] == "istenen"),
                "belirtec_yenileme": ot.yenileme, "publish_enabled": False,
                "not": "Ham TÜİK verisi; kullanımda kaynak gösterilir. dataflows.csv tam listedir.",
                "veri_setleri": kayitlar}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", default="tuik_sdmx")
    p.add_argument("--baslangic", type=int, default=2019)
    p.add_argument("--en-cok", type=int, default=None, help="Keşif sınırı (ayardaki kesif_en_cok yerine)")
    a = p.parse_args(argv)
    m = indir(a.out, a.baslangic, a.en_cok)
    print(json.dumps({k: m[k] for k in ("dataflow_sayisi", "istenen", "istenen_indirilen", "kesif", "indirilen",
                                         "belirtec_yenileme")}, ensure_ascii=False))
    return 0 if m["istenen_indirilen"] else 1


if __name__ == "__main__":
    sys.exit(main())
