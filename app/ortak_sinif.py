"""Orchestrator ortak sınıflandırma hizmeti. Yeni bir uzman motor değildir.

Beş araştırma motoru aynı sınıflandırma standardını buradan kullanır. `app.hazine_duzen.siniflandir`
yerinde kalır; bu hizmet onun yanında çalışır ve önce yalnız ayrı test veritabanına yazar.

Akış (her kayıt):
  0. Kapsam: operasyonel kayıt (Actions koşusu, sürüm varlığı…) ve kod dosyası araştırma motoruna atanmaz,
     ayrı sayılır.
  1-4. Normalizasyon ve sözlük: tam, normalize, kök/ek, TR/EN eş anlamlı (`app.sinif_normal`, config/sinif_sozlugu.json).
  5-8. Alan ağırlıkları: başlık, etiket, kaynak konusu (tema/özne), açıklama, yol, içerik; kaynak ipucu.
  9. İlişki: aynı koşudaki kayıtlarla ortak kavram (yalnız işaret; eski kaydı geçersiz kılmaz).
  10. Yapay zekâ: yüksek güvenli tek motorlu kural eşleşmesi dışında her kayıt kuyruğa girer;
      eşzamanlı, zaman sınırlı, önbellekli, yeniden denemeli. Yanıt beklenirken kural sonucu yazılmış olur.
  11. Güven ve çakışma: kural ve yapay zekâ birleşir; çelişki ve düşük güven insan incelemesine gider.
  12. Yönlendirme: birincil motor + yardımcı motorlar; tekil `sinif` ve `motor` alanı geriye dönük kalır.

`siniflanamadi` açıklamasız sonuç değildir; her zaman bir neden kodu taşır.
Sayı uydurmaz: ölçülmeyen (ör. etiketli örneklem yoksa doğruluk) "olculmedi" yazılır.
Kaynak güvenilirliği sınıflandırma güveninden ayrı tutulur.
Bu modül üretim veritabanına yazmaz; kaynak veritabanı yalnız okunur.
"""
from __future__ import annotations

V2_KATMAN = "Ortak orchestrator"

import argparse
import csv
import hashlib
import json
import math
import random
import sqlite3
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from datetime import datetime, timezone
from pathlib import Path

from app import sinif_normal as sn

ROOT = Path(__file__).resolve().parents[1]
SOZLUK = ROOT / "config" / "sinif_sozlugu.json"
MOTORLAR = ("ortak_muhakeme", "agtech_arastirma", "hayvancilik_arastirmasi", "ekonomik_veri", "bolgesel_urun_takvimleri")
NEDEN_KODLARI = ("bilinmeyen_kavram", "eksik_baslik", "eksik_aciklama", "yetersiz_baglam", "celiskili_kategoriler",
                 "kaynak_bilgisi_eksik", "ai_degerlendirmesi_bekliyor", "insan_incelemesi_gerekli", "teknik_isleme_hatasi")
ALANLAR = ("baslik", "etiket", "kaynak_konu", "aciklama", "yol", "icerik")
URETIM_YASAK = (Path("/var/lib/agroengine"), Path("/opt/agroengine/app"))


def simdi():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ozet(*parca):
    return hashlib.sha256("\x1f".join(str(p) for p in parca).encode("utf-8")).hexdigest()[:24]


# ---------------------------------------------------------------- sözlük

class Sozluk:
    def __init__(self, veri):
        self.veri = veri
        self.surum = veri["surum"]
        self.esik = veri["esik"]
        self.ai = veri["yapay_zeka"]
        self.alan_agirligi = veri["alan_agirligi"]
        self.konular = veri["konular"]
        self.terimler = []  # (konu, derli)
        for kid, k in self.konular.items():
            gorulen = set()
            for t in list(k["tr"]) + list(k["en"]):
                d = sn.terim_derle(t)
                if d and (d[0], d[1]) not in gorulen:
                    gorulen.add((d[0], d[1]))
                    self.terimler.append((kid, d))
        self.ipuclari = [dict(i, desen_n=sn.normalize(i["desen"])) for i in veri.get("kaynak_ipucu") or []]
        self.kapsam = veri["kapsam"]
        self.tablolar = veri.get("tablolar") or {}
        self.kesin = set(veri.get("kesin_eski_siniflar") or [])

    @classmethod
    def yukle(cls, yol=None):
        return cls(json.loads(Path(yol or SOZLUK).read_text(encoding="utf-8")))


# ---------------------------------------------------------------- kayıt

def _liste(v):
    if v is None:
        return []
    if isinstance(v, str):
        try:
            j = json.loads(v)
            if isinstance(j, list):
                return [str(x) for x in j]
        except ValueError:
            pass
        return [p.strip() for p in v.replace(";", ",").split(",") if p.strip()]
    if isinstance(v, (list, tuple, set)):
        return [str(x.get("name") if isinstance(x, dict) else x) for x in v]
    return [str(v)]


def _ilk(d, *adlar):
    for a in adlar:
        v = d.get(a)
        if v not in (None, "", [], {}):
            return v
    return None


def kayit_hazirla(ham):
    """Esnek girdiyi (hazine payload'ı, GitHub kaydı, JSONL satırı) ortak biçime çevirir. Girdiyi değiştirmez."""
    p = ham.get("payload") if isinstance(ham.get("payload"), dict) else {}
    d = {**p, **{k: v for k, v in ham.items() if k != "payload"}}
    if isinstance(ham.get("payload"), str):  # tablo sütunu olarak JSON metni (intake_versions, livestock_records…)
        try:
            ic = json.loads(ham["payload"])
            if isinstance(ic, dict):
                d = {**ic, **{k: v for k, v in d.items() if k != "payload"}}
        except ValueError:
            pass
    konu = _liste(d.get("themes")) + _liste(d.get("subjects")) + _liste(d.get("kaynak_konu"))
    if d.get("topic"):
        konu.append(str(d["topic"]))
    icerik = str(_ilk(d, "icerik", "content", "text", "body_text", "_ham") or "")
    eski = ham.get("eski") or {}
    if not eski and (d.get("eski_sinif") or d.get("sinif")):
        eski = {"sinif": d.get("eski_sinif") or d.get("sinif"), "motor": d.get("eski_motor") or d.get("motor"),
                "neden": d.get("eski_neden") or d.get("neden")}
    return {
        "anahtar": str(_ilk(d, "anahtar", "key", "id", "kimlik") or ozet(json.dumps(d, sort_keys=True, default=str))),
        "depo": str(_ilk(d, "depo", "repo", "repository", "tablo") or "depo_yok"),
        "tur": str(_ilk(d, "tur", "kayit_turu", "kind", "type") or "tur_yok"),
        "baslik": str(_ilk(d, "baslik", "title", "name", "ad") or ""),
        "aciklama": str(_ilk(d, "aciklama", "description", "summary", "finding", "body", "ozet") or ""),
        "etiket": _liste(_ilk(d, "etiketler", "labels", "tags", "etiket")),
        "kaynak_konu": konu,
        "yol": str(_ilk(d, "yol", "path", "dosya") or ""),
        "icerik": icerik,
        "kaynak": str(_ilk(d, "kaynak", "source", "publisher", "kaynak_adi") or ""),
        "url": str(_ilk(d, "url", "source_url", "html_url", "link") or ""),
        "doi": str(_ilk(d, "doi") or ""),
        "tarih": str(_ilk(d, "tarih", "date", "published", "created_at") or ""),
        "tablo_metni": " ; ".join(str(d.get(a) or "") for a in (ham.get("_metin_alanlari") or []) if d.get(a)),
        "eski": {"sinif": eski.get("sinif") or "eski_yok", "motor": eski.get("motor") or "eski_yok",
                 "neden": eski.get("neden") or "eski_yok"},
    }


def icerik_ozeti(kayit, sozluk):
    """Aynı metin = aynı özet. Yapay zekâ önbelleği ve sürüm karşılaştırması buna dayanır."""
    parca = [sn.normalize(kayit[a]) if isinstance(kayit[a], str) else sn.normalize(" ".join(kayit[a])) for a in ALANLAR]
    return ozet(sozluk.surum, sozluk.ai["istem_surumu"], *parca)


def kaynak_niteligi(kayit):
    """Kaynak türü ve tür temelli ön güven. Sınıflandırma güveninden ayrıdır; doğrulama yerine geçmez."""
    u = (kayit.get("url") or "").lower()
    if kayit.get("doi") or "doi.org/" in u:
        tur, guven = "akademik", "tur_temelli_yuksek"
    elif any(x in u for x in (".gov.tr", ".gov/", ".gov", "europa.eu", "fao.org", "worldbank.org", "oecd.org")):
        tur, guven = "kamu_raporu", "tur_temelli_yuksek"
    elif any(x in u for x in (".edu", ".edu.tr", ".ac.uk", "cgiar.org")):
        tur, guven = "akademik_kurum", "tur_temelli_orta"
    elif "github.com" in u or kayit.get("tur") in ("pr", "issue", "issue_yorumu", "pr_yorumu", "dosya", "dosya_ici_kayit", "wiki"):
        tur, guven = "proje_kaydi", "degerlendirilmedi"
    elif u:
        tur, guven = "haber_veya_sektor", "degerlendirilmedi"
    else:
        tur, guven = "bilinmiyor", "degerlendirilmedi"
    return {"kaynak_turu": tur, "kaynak_guveni": guven, "kaynak_adi": kayit.get("kaynak") or "kaynak_yok",
            "url": kayit.get("url") or "", "doi": kayit.get("doi") or "", "yayin_tarihi": kayit.get("tarih") or ""}


# ---------------------------------------------------------------- kural aşaması

def kapsam(kayit, sozluk):
    k = sozluk.kapsam
    if kayit["tur"] in k["operasyonel_turler"]:
        return "operasyonel_kayit"
    yol = kayit["yol"].lower()
    if kayit["tur"] in ("dosya", "dosya_ici_kayit") and any(yol.endswith(u) for u in k["kod_uzantilari"]):
        return "kod_dosyasi"
    return None


def kural_degerlendir(kayit, sozluk):
    agir = sozluk.alan_agirligi
    sinir = sozluk.esik["icerik_karakter"]
    alanlar = {
        "baslik": sn.AlanMetni(kayit["baslik"]), "etiket": sn.AlanMetni(" , ".join(kayit["etiket"])),
        "kaynak_konu": sn.AlanMetni(" , ".join(kayit["kaynak_konu"])), "aciklama": sn.AlanMetni(kayit["aciklama"][:sinir]),
        "yol": sn.AlanMetni(kayit["yol"]), "icerik": sn.AlanMetni(kayit["icerik"][:sinir]),
    }
    aday = defaultdict(list)
    for kid, d in sozluk.terimler:
        en_iyi, alan_adi = 0.0, None
        for a, m in alanlar.items():
            w = agir.get(a, 0)
            if w > en_iyi and m.var_mi(d):
                en_iyi, alan_adi = w, a
        if alan_adi:
            aday[kid].append((sn.normalize(d[2].lstrip("=")), en_iyi, {"konu": kid, "terim": d[2], "alan": alan_adi, "yontem": d[0]}))
    puan, kanit = defaultdict(float), []
    for kid, liste in aday.items():
        # Aynı sözcük iki kez kanıt olmaz: eşleşen daha uzun terimin içinde kalan terim sayılmaz
        # (aynı alanda kurak ⊂ kuraklık, sulama ⊂ damla sulama).
        for govde, w, k in liste:
            if any(g != govde and kk["alan"] == k["alan"] and (" " + g).find(" " + govde) >= 0 for g, _, kk in liste):
                continue
            puan[kid] += w * sozluk.konular[kid]["agirlik"]
            kanit.append(k)
    kaynak_n = sn.normalize(" ".join((kayit["depo"], kayit["kaynak"], kayit["url"])))
    for ip in sozluk.ipuclari:
        if ip["desen_n"] and ip["desen_n"] in kaynak_n and ip["konu"] in sozluk.konular:
            puan[ip["konu"]] += ip["puan"]
            kanit.append({"konu": ip["konu"], "terim": ip["desen"], "alan": "kaynak", "yontem": "kaynak_ipucu"})
    return dict(puan), kanit


def _karar_kur(puan, kanit, sozluk):
    e = sozluk.esik
    asil = {k: v for k, v in puan.items() if not sozluk.konular[k]["yalniz_yardimci"]}
    yardimci_cog = sorted(k for k in puan if sozluk.konular[k]["yalniz_yardimci"])
    if not asil:
        return {"birincil_konu": None, "motor": None, "guven": 0.0, "ikincil_konular": [], "ikincil_motorlar": [],
                "cografya": yardimci_cog, "kanit_sayisi": 0, "motor_puan": {}}
    mp = defaultdict(float)
    for k, v in asil.items():
        mp[sozluk.konular[k]["motor"]] += v
    sirali_m = sorted(mp.items(), key=lambda x: (-x[1], x[0]))
    motor, ust = sirali_m[0]
    ikinci = sirali_m[1][1] if len(sirali_m) > 1 else 0.0
    sirali_k = sorted(((k, v) for k, v in asil.items() if sozluk.konular[k]["motor"] == motor), key=lambda x: (-x[1], x[0]))
    birincil = sirali_k[0][0]
    tepe_k = max(asil.values())
    ikincil = sorted((k for k, v in asil.items() if k != birincil and v >= e["ikincil_oran"] * tepe_k), key=lambda k: -asil[k])
    ikincil_m = [m for m, v in sirali_m[1:] if v >= e["ikincil_oran"] * ust]
    marj = (ust - ikinci) / ust if ust > 0 else 0.0
    guven = min(1.0, ust / e["doyma_puani"]) * (0.5 + 0.5 * marj)
    # Tek kanıta (ör. başlıktaki tek sözcük) dayanarak atama yapılmaz.
    ayri = {(x["terim"], x["alan"]) for x in kanit if x["konu"] in asil and sozluk.konular[x["konu"]]["motor"] == motor}
    if len(ayri) < e["en_az_kanit"]:
        guven = min(guven, e["atama"] - 0.01)
    return {"birincil_konu": birincil, "motor": motor, "guven": round(guven, 3), "ikincil_konular": ikincil,
            "ikincil_motorlar": ikincil_m, "cografya": yardimci_cog, "kanit_sayisi": len(ayri),
            "motor_puan": {m: round(v, 2) for m, v in sirali_m}}


def _sozlesme_karari(kayit, sozluk, motor, sinif, varsayilan, yontem, ek_metin):
    """Sınıfı ve motoru sözleşme (tablo kuralı ya da kesin eski sınıf) belirler; konu metinden zenginleşir.
    Yapay zekâ çağrılmaz; sözleşme değişmez, yalnız anlam (konu, yardımcı konu, coğrafya) eklenir."""
    k = dict(kayit)
    if ek_metin:
        k["kaynak_konu"] = list(kayit["kaynak_konu"]) + [ek_metin]
    puan, kanit = kural_degerlendir(k, sozluk)
    asil = {a: v for a, v in puan.items() if not sozluk.konular[a]["yalniz_yardimci"]}
    ayni = sorted(((a, v) for a, v in asil.items() if sozluk.konular[a]["motor"] == motor), key=lambda x: (-x[1], x[0]))
    birincil = ayni[0][0] if ayni else (varsayilan if varsayilan in sozluk.konular else None)
    tepe = max(asil.values()) if asil else 0
    ikincil = sorted((a for a, v in asil.items() if a != birincil and v >= sozluk.esik["ikincil_oran"] * tepe), key=lambda a: -asil[a])
    mp = defaultdict(float)
    for a, v in asil.items():
        mp[sozluk.konular[a]["motor"]] += v
    ust = mp.get(motor, 0) or (max(mp.values()) if mp else 0)
    ikincil_m = sorted(m for m, v in mp.items() if m != motor and ust and v >= sozluk.esik["ikincil_oran"] * ust)
    return {"durum": "atandi", "sinif": sinif, "motor": motor, "birincil_konu": birincil, "ikincil_konular": ikincil[:8],
            "ikincil_motorlar": ikincil_m, "cografya": sorted(a for a in puan if sozluk.konular[a]["yalniz_yardimci"]),
            "guven": 1.0, "yontem": yontem, "neden": yontem, "kanit": kanit[:40], "ai_gerekli": False,
            "kanit_sayisi": len(kanit), "motor_puan": {m: round(v, 2) for m, v in mp.items()},
            "konu_durumu": "metinden" if ayni else ("varsayilan" if birincil else "konu_yok"), "_kayit": kayit}


def siniflandir(ham, sozluk=None):
    """Tek kayıt, yalnız deterministik aşama. Ağ yok, bekleme yok. `ai_gerekli` yapay zekâ kuyruğu içindir."""
    sozluk = sozluk or Sozluk.yukle()
    kayit = ham if "eski" in ham and "kaynak_konu" in ham else kayit_hazirla(ham)
    taban = {"anahtar": kayit["anahtar"], "depo": kayit["depo"], "tur": kayit["tur"], "eski": kayit["eski"],
             "dil": sn.dil(" ".join((kayit["baslik"], kayit["aciklama"][:1000]))), "nitelik": kaynak_niteligi(kayit),
             "sozluk_surumu": sozluk.surum, "icerik_ozeti": icerik_ozeti(kayit, sozluk)}
    tablo = sozluk.tablolar.get(kayit["depo"].split(":")[0])
    if tablo and tablo["kapsam"] in ("operasyonel", "gozlem_kaydi", "surum_kaydi"):
        return {**taban, "durum": "kapsam_disi", "sinif": tablo["kapsam"], "motor": None, "birincil_konu": None,
                "ikincil_konular": [], "ikincil_motorlar": [], "cografya": [], "guven": None, "yontem": "tablo_kapsami",
                "neden": tablo.get("neden") or tablo["kapsam"], "ana_tablo": tablo.get("ana_tablo"), "kanit": [],
                "ai_gerekli": False, "kanit_sayisi": 0, "motor_puan": {}}
    if tablo and tablo["kapsam"] == "veri":
        return {**taban, **_sozlesme_karari(kayit, sozluk, tablo["motor"], tablo["hazine_sinif"], tablo["varsayilan_konu"],
                                             "tablo_sozlesmesi", kayit["tablo_metni"])}
    if kayit["eski"]["sinif"] in sozluk.kesin and kayit["eski"]["motor"] in MOTORLAR:
        return {**taban, **_sozlesme_karari(kayit, sozluk, kayit["eski"]["motor"], kayit["eski"]["sinif"], None,
                                             "sozlesme_kurali", None)}
    k = kapsam(kayit, sozluk)
    if k:
        return {**taban, "durum": "kapsam_disi", "sinif": k, "motor": None, "birincil_konu": None, "ikincil_konular": [],
                "ikincil_motorlar": [], "cografya": [], "guven": None, "yontem": "kapsam", "neden": k,
                "kanit": [], "ai_gerekli": False, "kanit_sayisi": 0, "motor_puan": {}}
    metin_var = any(kayit[a] for a in ("baslik", "aciklama", "icerik")) or kayit["etiket"] or kayit["kaynak_konu"]
    if not metin_var:
        neden = "kaynak_bilgisi_eksik" if not (kayit["kaynak"] or kayit["url"]) else "eksik_baslik"
        return {**taban, "durum": "siniflanamadi", "sinif": "siniflanamadi", "motor": None, "birincil_konu": None,
                "ikincil_konular": [], "ikincil_motorlar": [], "cografya": [], "guven": 0.0, "yontem": "kural",
                "neden": neden, "kanit": [], "ai_gerekli": False, "kanit_sayisi": 0, "motor_puan": {}}
    puan, kanit = kural_degerlendir(kayit, sozluk)
    k = _karar_kur(puan, kanit, sozluk)
    e = sozluk.esik
    if k["motor"] is None:
        neden = "eksik_baslik" if not kayit["baslik"] else "eksik_aciklama" if not kayit["aciklama"] else "bilinmeyen_kavram"
        durum = "inceleme"
    elif k["guven"] >= e["atama"]:
        neden, durum = "kural_eslesti", "atandi"
    elif k["kanit_sayisi"] < e["en_az_kanit"]:
        neden, durum = "yetersiz_baglam", "inceleme"
    elif len(k["ikincil_motorlar"]) and k["guven"] < e["atama"]:
        neden, durum = "celiskili_kategoriler", "inceleme"
    else:
        neden, durum = "insan_incelemesi_gerekli", "inceleme"
    # Yapay zekâ yalnız kural yetersizse değil; çoklu motor ihtimali ve yüksek olmayan güvende de değerlendirir.
    ai_gerekli = not (durum == "atandi" and k["guven"] >= e["yuksek"] and not k["ikincil_motorlar"])
    sinif = sozluk.konular[k["birincil_konu"]]["hazine_sinif"] if (durum == "atandi" and k["birincil_konu"]) else (
        "siniflanamadi" if durum != "atandi" else "siniflanamadi")
    return {**taban, **k, "durum": durum, "sinif": sinif, "yontem": "kural", "neden": neden,
            "kanit": kanit[:40], "ai_gerekli": bool(ai_gerekli and sozluk.ai["acik"]),
            "_kayit": kayit}


# ---------------------------------------------------------------- yapay zekâ

SISTEM = (
    "Sen AgroEngine bilgi hazinesi sınıflandırma yardımcısısın. Yalnız verilen kayıt metnine dayan. "
    "Metinde olmayan bilgiyi gerçek gibi yazma. Kategori kimliklerini yalnız verilen listeden seç; "
    "listede karşılığı olmayan kavramı yeni_kavramlar alanına yaz. Yanıt yalnız JSON nesnesidir: "
    '{"ana_kategori": str, "alt_kategori": str|null, "yardimci_kategoriler": [str], "onerilen_motor": str, '
    '"gerekce": str, "guven": 0..1, "kavramlar": [metinde geçen terimler], "eksik_bilgiler": [str], '
    '"insan_incelemesi": bool, "yeni_kavramlar": [str], "celiski": str|null}'
)


def istem(kayit, karar, sozluk):
    kat = {k: f'{v["ad"]} → {v["motor"]}' for k, v in sozluk.konular.items()}
    return {
        "gorev": "kategori_ve_motor_yonlendirme",
        "kayit": {"baslik": kayit["baslik"][:300], "aciklama": kayit["aciklama"][:1200], "etiketler": kayit["etiket"][:20],
                  "kaynak_konu": kayit["kaynak_konu"][:20], "tur": kayit["tur"], "kaynak": kayit["kaynak"][:120],
                  "yol": kayit["yol"][:200], "icerik": kayit["icerik"][:800]},
        "kural_onerisi": {"birincil": karar.get("birincil_konu"), "motor": karar.get("motor"),
                          "ikincil": karar.get("ikincil_konular"), "guven": karar.get("guven")},
        "kategoriler": kat, "motorlar": list(MOTORLAR),
    }


def ai_dogrula(metin, sozluk):
    """Yanıtı yapılandırılmış kayda çevirir; geçersizse None. Bilinmeyen kategori atanmaz, öneriye düşer."""
    try:
        y = json.loads(metin) if isinstance(metin, str) else metin
    except (TypeError, ValueError):
        return None
    if not isinstance(y, dict):
        return None
    try:
        guven = float(y.get("guven"))
    except (TypeError, ValueError):
        return None
    if not 0 <= guven <= 1 or y.get("onerilen_motor") not in MOTORLAR or not str(y.get("gerekce") or "").strip():
        return None
    bilinen = sozluk.konular
    ana = y.get("ana_kategori")
    yeni = [str(x) for x in (y.get("yeni_kavramlar") or [])][:10]
    if ana not in bilinen:
        yeni.append(str(ana))
        ana = None
    yard = [k for k in (y.get("yardimci_kategoriler") or []) if k in bilinen and k != ana][:6]
    return {"ana_kategori": ana, "alt_kategori": y.get("alt_kategori") if y.get("alt_kategori") in bilinen else None,
            "yardimci_kategoriler": yard, "onerilen_motor": y["onerilen_motor"], "gerekce": str(y["gerekce"])[:600],
            "guven": round(guven, 3), "kavramlar": [str(x) for x in (y.get("kavramlar") or [])][:15],
            "eksik_bilgiler": [str(x) for x in (y.get("eksik_bilgiler") or [])][:8],
            "insan_incelemesi": bool(y.get("insan_incelemesi")), "yeni_kavramlar": yeni,
            "celiski": y.get("celiski") or None}


def _kavram_metinde(ai, kayit):
    """Yapay zekânın gösterdiği kavramlardan en az biri kayıt metninde geçmeli; yoksa kanıtsız sayılır."""
    metin = " " + sn.normalize(" ".join([kayit["baslik"], kayit["aciklama"], kayit["icerik"]] + kayit["etiket"] + kayit["kaynak_konu"])) + " "
    return [k for k in ai["kavramlar"] if sn.normalize(k) and (" " + sn.normalize(k)) in metin]


def birlestir(karar, ai, sozluk):
    """Kural + yapay zekâ. Yapay zekâ yanıtı doğrulanmış gerçek sayılmaz; kanıt ve tutarlılık aranır."""
    kayit = karar["_kayit"]
    e, ust = sozluk.esik, sozluk.ai["ai_tek_basina_ust_guven"]
    yeni = dict(karar)
    yeni["ai"] = ai
    kanitli = _kavram_metinde(ai, kayit)
    yeni["ai_kanitli_kavramlar"] = kanitli
    ai_ana = ai["ana_kategori"]
    if karar.get("motor") and ai["onerilen_motor"] == karar["motor"]:
        g = min(0.95, max(karar["guven"] or 0, ai["guven"]) + 0.1) if kanitli or karar["kanit_sayisi"] >= e["en_az_kanit"] else karar["guven"]
        yeni.update(guven=round(g, 3), yontem="kural+yapay_zeka")
    elif karar.get("motor") and karar["durum"] == "atandi":
        yeni.update(yontem="kural+yapay_zeka", durum="inceleme", neden="celiskili_kategoriler",
                    guven=round(min(karar["guven"], e["atama"] - 0.01), 3))
    elif kanitli and ai["guven"] >= e["atama"] and ai_ana:
        yeni.update(motor=ai["onerilen_motor"], birincil_konu=ai_ana, guven=round(min(ai["guven"], ust), 3),
                    yontem="yapay_zeka_kanitli")
    else:
        yeni.update(yontem="kural+yapay_zeka", guven=round(min(karar.get("guven") or 0, e["atama"] - 0.01), 3))
    for k in ai["yardimci_kategoriler"]:
        if k not in yeni["ikincil_konular"] and k != yeni.get("birincil_konu"):
            yeni["ikincil_konular"] = yeni["ikincil_konular"] + [k]
    if yeni.get("motor"):
        im = sorted({sozluk.konular[k]["motor"] for k in yeni["ikincil_konular"] if not sozluk.konular[k]["yalniz_yardimci"]} - {yeni["motor"]})
        yeni["ikincil_motorlar"] = sorted(set(yeni["ikincil_motorlar"]) | set(im))
    if yeni["guven"] is not None and yeni["guven"] >= e["atama"] and yeni.get("motor") and not ai["insan_incelemesi"] \
            and yeni.get("neden") != "celiskili_kategoriler":
        bk = yeni.get("birincil_konu")
        yeni.update(durum="atandi", neden="kural_ve_yapay_zeka" if yeni["yontem"] != "yapay_zeka_kanitli" else "yapay_zeka_kanitli",
                    sinif=sozluk.konular[bk]["hazine_sinif"] if bk in sozluk.konular else "siniflanamadi")
    elif yeni["durum"] != "atandi" or ai["insan_incelemesi"]:
        yeni.update(durum="inceleme", sinif="siniflanamadi",
                    neden=yeni["neden"] if yeni["neden"] in NEDEN_KODLARI else "insan_incelemesi_gerekli")
    yeni["ai_gerekli"] = False
    return yeni


def varsayilan_cagir():
    """app.model_router üzerinden; sıra, kota, ZERO_SPEND ve devre kesici orada uygulanır."""
    from app import model_router

    def cagir(payload):
        sozluk_kontrol = lambda t: _gecerli_json(t)
        metin = model_router.route(payload, system=SISTEM, validate=sozluk_kontrol)
        return metin, model_router.LAST_PROVIDER.get("name") or "bilinmiyor"
    return cagir


def _gecerli_json(t):
    try:
        y = json.loads(t)
    except (TypeError, ValueError):
        return False
    return isinstance(y, dict) and "onerilen_motor" in y and "guven" in y


def hata_turu(e):
    m = str(e).lower()
    if isinstance(e, TimeoutError) or "timeout" in m or "zaman aşımı" in m or "timed out" in m:
        return "zaman_asimi"
    if "kota" in m or "quota" in m or "429" in m or "rate limit" in m or "bütçe" in m:
        return "kota"
    return "api_hatasi"


# ---------------------------------------------------------------- test deposu (SQLite, sürümlü)

SEMA = """
CREATE TABLE IF NOT EXISTS kosu (kosu TEXT PRIMARY KEY, baslangic TEXT, bitis TEXT, sozluk_surumu TEXT, girdi TEXT, ozet TEXT);
CREATE TABLE IF NOT EXISTS sinif_gecmisi (
  anahtar TEXT, surum INTEGER, kosu TEXT, tarih TEXT, icerik_ozeti TEXT, karar_ozeti TEXT,
  onceki_sinif TEXT, onceki_motor TEXT, sinif TEXT, motor TEXT, birincil_konu TEXT, ikincil_konular TEXT,
  ikincil_motorlar TEXT, cografya TEXT, durum TEXT, guven REAL, yontem TEXT, neden TEXT, gerekce TEXT,
  depo TEXT, tur TEXT, dil TEXT, nitelik TEXT, eski_sinif TEXT, eski_motor TEXT, iliskili TEXT,
  PRIMARY KEY (anahtar, surum));
CREATE TABLE IF NOT EXISTS ai_onbellek (icerik_ozeti TEXT PRIMARY KEY, yanit TEXT, saglayici TEXT, tarih TEXT);
CREATE TABLE IF NOT EXISTS ai_is (icerik_ozeti TEXT PRIMARY KEY, anahtarlar TEXT, istem TEXT, durum TEXT,
  deneme INTEGER, son_hata TEXT, sonraki_deneme REAL, guncelleme TEXT);
CREATE TABLE IF NOT EXISTS ai_olcum (kosu TEXT, icerik_ozeti TEXT, deneme INTEGER, saglayici TEXT, sonuc TEXT,
  sure_ms INTEGER, tahmini_girdi_token INTEGER, tahmini_cikti_token INTEGER, maliyet_usd REAL, tarih TEXT);
CREATE TABLE IF NOT EXISTS inceleme_kuyrugu (anahtar TEXT PRIMARY KEY, kosu TEXT, neden TEXT, aday_motor TEXT,
  aday_konu TEXT, guven REAL, ai_gerekce TEXT, yeni_kavramlar TEXT, durum TEXT, tarih TEXT);
CREATE TABLE IF NOT EXISTS sozluk_onerisi (kavram TEXT PRIMARY KEY, sayi INTEGER, ornek_anahtar TEXT, durum TEXT);
"""


def yol_guvenli(yol):
    p = Path(yol).resolve()
    for y in URETIM_YASAK:
        if p == y or y in p.parents:
            raise ValueError(f"üretim yolu seçilemez: {p}")
    return p


class Depo:
    """Ayrı test veritabanı. Kaynak kayıtlara dokunmaz; sınıflandırma sürümleri eklenir, silinmez."""

    def __init__(self, yol):
        self.yol = yol_guvenli(yol)
        self.yol.parent.mkdir(parents=True, exist_ok=True)
        self._kilit = threading.Lock()
        con = self._ac()
        con.executescript(SEMA)
        con.close()

    def _ac(self):
        con = sqlite3.connect(self.yol, timeout=30, isolation_level=None)
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA busy_timeout=30000")
        return con

    def islem(self, fn):
        """Tek işlem: BEGIN IMMEDIATE … COMMIT; hata olursa ROLLBACK ve hata yükselir (yutulmaz)."""
        with self._kilit:
            con = self._ac()
            try:
                con.execute("BEGIN IMMEDIATE")
                sonuc = fn(con)
                con.execute("COMMIT")
                return sonuc
            except BaseException:
                con.execute("ROLLBACK")
                raise
            finally:
                con.close()

    def oku(self, sql, arg=()):
        con = self._ac()
        try:
            return con.execute(sql, arg).fetchall()
        finally:
            con.close()

    def kararlari_yaz(self, kosu, kararlar, _hata_sonra=None):
        """Sürümlü yazım. Aynı karar (aynı içerik ve sonuç) yeniden gelirse yeni sürüm açılmaz: idempotent."""
        def yaz(con):
            yeni = ayni = 0
            for i, k in enumerate(kararlar):
                if _hata_sonra is not None and i == _hata_sonra:
                    raise RuntimeError("deneme amaçlı yazım hatası")
                kozet = ozet(k["icerik_ozeti"], k.get("sinif"), k.get("motor"), k.get("birincil_konu"),
                             json.dumps(k.get("ikincil_konular") or []), k.get("durum"), k.get("yontem"))
                son = con.execute("SELECT surum, karar_ozeti, sinif, motor FROM sinif_gecmisi WHERE anahtar=? "
                                  "ORDER BY surum DESC LIMIT 1", (k["anahtar"],)).fetchone()
                if son and son[1] == kozet:
                    ayni += 1
                    continue
                onceki_s, onceki_m = (son[2], son[3]) if son else (k["eski"]["sinif"], k["eski"]["motor"])
                gerekce = {"kanit": k.get("kanit") or [], "motor_puan": k.get("motor_puan") or {},
                           "ai": k.get("ai"), "ai_kanitli_kavramlar": k.get("ai_kanitli_kavramlar")}
                con.execute("INSERT INTO sinif_gecmisi VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    k["anahtar"], (son[0] + 1) if son else 1, kosu, simdi(), k["icerik_ozeti"], kozet, onceki_s, onceki_m,
                    k.get("sinif"), k.get("motor"), k.get("birincil_konu"), json.dumps(k.get("ikincil_konular") or [], ensure_ascii=False),
                    json.dumps(k.get("ikincil_motorlar") or []), json.dumps(k.get("cografya") or []), k["durum"], k.get("guven"),
                    k.get("yontem"), k.get("neden"), json.dumps(gerekce, ensure_ascii=False, default=str), k["depo"], k["tur"],
                    k.get("dil"), json.dumps(k.get("nitelik") or {}, ensure_ascii=False), k["eski"]["sinif"], k["eski"]["motor"],
                    json.dumps(k.get("iliskili") or [])))
                yeni += 1
                if k["durum"] == "inceleme":
                    ai = k.get("ai") or {}
                    con.execute("INSERT OR REPLACE INTO inceleme_kuyrugu VALUES (?,?,?,?,?,?,?,?,?,?)", (
                        k["anahtar"], kosu, k.get("neden"), k.get("motor"), k.get("birincil_konu"), k.get("guven"),
                        ai.get("gerekce"), json.dumps(ai.get("yeni_kavramlar") or [], ensure_ascii=False), "bekliyor", simdi()))
                else:
                    con.execute("DELETE FROM inceleme_kuyrugu WHERE anahtar=? AND durum='bekliyor'", (k["anahtar"],))
                for kv in (k.get("ai") or {}).get("yeni_kavramlar") or []:
                    kv = str(kv).strip()[:80]
                    if kv:
                        con.execute("INSERT INTO sozluk_onerisi VALUES (?,1,?,'oneri') ON CONFLICT(kavram) DO UPDATE SET sayi=sayi+1",
                                    (kv, k["anahtar"]))
            return {"yeni_surum": yeni, "ayni": ayni}
        return self.islem(yaz)

    def son_kararlar(self):
        satir = self.oku("SELECT g.* FROM sinif_gecmisi g JOIN (SELECT anahtar, MAX(surum) s FROM sinif_gecmisi GROUP BY anahtar) m "
                         "ON g.anahtar=m.anahtar AND g.surum=m.s")
        kol = [r[1] for r in self.oku("PRAGMA table_info(sinif_gecmisi)")]
        return [dict(zip(kol, r)) for r in satir]


# ---------------------------------------------------------------- yapay zekâ kuyruğu

class AIKuyrugu:
    """Kuyruk tabanlı, eşzamanlı, zaman sınırlı yapay zekâ değerlendirmesi.

    - Önbellek: aynı içerik özeti için ikinci çağrı yapılmaz (kalıcı, ai_onbellek).
    - Tekilleştirme: aynı içerikli kayıtlar tek iştir (ai_is.anahtarlar).
    - Hata: zaman aşımı, kota, API hatası işi düşürmez; iş 'bekliyor' kalır, sonraki_deneme ileri alınır.
    - Devre kesici: ardışık hata eşiğinde bu koşuda yeni çağrı açılmaz; işler kaybolmaz.
    - Son tarih: çağıran en çok `sure_sn` bekler; biten işler uygulanır, kalanlar sonraki koşuya kalır.
    - Bütçe: koşu başına en çok `butce` gerçek çağrı (önbellek isabeti sayılmaz).
    """

    def __init__(self, depo, sozluk, cagir=None, butce=None, kosu="kosu_yok"):
        self.depo, self.sozluk, self.kosu = depo, sozluk, kosu
        self.ayar = sozluk.ai
        self.cagir = cagir
        self.butce = self.ayar["kosu_butcesi"] if butce is None else int(butce)
        self.sayac = Counter()
        self.sureler = []
        self._kilit = threading.Lock()

    def ekle(self, kararlar):
        """Kayıtları kuyruğa yazar. Önbellekte olanlar hemen döner: {anahtar: ai_yaniti}."""
        hemen, gruplar = {}, defaultdict(list)
        for k in kararlar:
            if k.get("ai_gerekli"):
                gruplar[k["icerik_ozeti"]].append(k)
        if not gruplar:
            return hemen
        onbellek = {}
        ozetler = list(gruplar)
        for i in range(0, len(ozetler), 500):
            parca = ozetler[i:i + 500]
            for oz, yanit in self.depo.oku(f"SELECT icerik_ozeti, yanit FROM ai_onbellek WHERE icerik_ozeti IN ({','.join('?' * len(parca))})", parca):
                onbellek[oz] = json.loads(yanit)

        def yaz(con):
            for oz, grup in gruplar.items():
                if oz in onbellek:
                    for k in grup:
                        hemen[k["anahtar"]] = onbellek[oz]
                    self.sayac["onbellek_isabet"] += len(grup)
                    continue
                anahtarlar = sorted({k["anahtar"] for k in grup})
                if len(grup) > 1:
                    self.sayac["tekillestirilen"] += len(grup) - 1
                eski = con.execute("SELECT anahtarlar, durum FROM ai_is WHERE icerik_ozeti=?", (oz,)).fetchone()
                if eski:
                    birlesik = sorted(set(json.loads(eski[0])) | set(anahtarlar))
                    con.execute("UPDATE ai_is SET anahtarlar=?, guncelleme=? WHERE icerik_ozeti=?", (json.dumps(birlesik), simdi(), oz))
                else:
                    con.execute("INSERT INTO ai_is VALUES (?,?,?,?,?,?,?,?)", (
                        oz, json.dumps(anahtarlar), json.dumps(istem(grup[0]["_kayit"], grup[0], self.sozluk), ensure_ascii=False),
                        "bekliyor", 0, None, 0.0, simdi()))
        self.depo.islem(yaz)
        return hemen

    def bekleyen(self):
        return self.depo.oku("SELECT COUNT(*) FROM ai_is WHERE durum='bekliyor'")[0][0]

    def isle(self, sure_sn=None, simdi_ts=None):
        """Sırası gelen işleri çalıştırır; en çok sure_sn bekler. Hiçbir durumda istisna yükseltmez.

        Döner: {icerik_ozeti: dogrulanmis_ai_yaniti}"""
        sonuc = {}
        if not self.ayar["acik"] or self.butce <= 0 or self.cagir is None:
            self.sayac["atlandi_ai_kapali_veya_butce_0"] += 1
            return sonuc
        t0 = time.monotonic()
        son_tarih = t0 + (sure_sn if sure_sn is not None else 10 * self.ayar["zaman_asimi_sn"])
        an = simdi_ts if simdi_ts is not None else time.time()
        isler = self.depo.oku("SELECT icerik_ozeti, istem, deneme FROM ai_is WHERE durum='bekliyor' AND sonraki_deneme<=? "
                              "ORDER BY deneme, guncelleme LIMIT ?", (an, self.butce))
        if not isler:
            return sonuc
        havuz = ThreadPoolExecutor(max_workers=self.ayar["es_zamanli"], thread_name_prefix="ortak-sinif-ai")
        bekleyen, baslama, ardisik_hata, sira = {}, {}, 0, list(isler)
        kesildi = False

        def calis(oz, payload):
            baslama[oz] = time.monotonic()
            return self.cagir(payload)

        try:
            while (sira or bekleyen) and time.monotonic() < son_tarih:
                while sira and len(bekleyen) < self.ayar["es_zamanli"] and not kesildi:
                    oz, ist, den = sira.pop(0)
                    self.sayac["cagri"] += 1
                    bekleyen[havuz.submit(calis, oz, json.loads(ist))] = (oz, den, len(ist))
                if not bekleyen:
                    break
                bitti, _ = wait(list(bekleyen), timeout=0.2, return_when=FIRST_COMPLETED)
                an_m = time.monotonic()
                for f in list(bekleyen):
                    oz, den, boy = bekleyen[f]
                    bas = baslama.get(oz)
                    if f in bitti:
                        del bekleyen[f]
                        sure = int(((an_m - bas) if bas else 0) * 1000)
                        try:
                            ham = f.result()
                            metin, saglayici = ham if isinstance(ham, tuple) else (ham, "bilinmiyor")
                            dogru = ai_dogrula(metin, self.sozluk)
                            if dogru is None:
                                raise ValueError("gecersiz_yanit")
                        except Exception as e:  # noqa: BLE001 — sağlayıcı hatası işi düşürmez, kuyrukta kalır
                            tur = "gecersiz_yanit" if str(e) == "gecersiz_yanit" else hata_turu(e)
                            ardisik_hata += 1
                            self._hata(oz, den, tur, str(e)[:200], sure, boy)
                            if ardisik_hata >= self.ayar["ardisik_hata_kesici"]:
                                kesildi = True
                                self.sayac["devre_kesici"] += 1
                            continue
                        ardisik_hata = 0
                        self._basari(oz, den, dogru, saglayici, sure, boy, len(metin or ""))
                        sonuc[oz] = dogru
                    elif bas is not None and an_m - bas > self.ayar["zaman_asimi_sn"]:
                        del bekleyen[f]
                        f.cancel()
                        ardisik_hata += 1
                        self._hata(oz, den, "zaman_asimi", "zaman aşımı", int((an_m - bas) * 1000), boy)
                        if ardisik_hata >= self.ayar["ardisik_hata_kesici"]:
                            kesildi = True
                            self.sayac["devre_kesici"] += 1
                if kesildi and not bekleyen:
                    break
            # Son tarih: biten işler uygulandı; kalanlar bekliyor durumunda, kayıp yok.
            for f, (oz, den, boy) in bekleyen.items():
                f.cancel()
                self.sayac["son_tarihte_birakilan"] += 1
        except Exception as e:  # noqa: BLE001 — koordinatör hatası da akışı durdurmaz; neden sayılır
            self.sayac["teknik_isleme_hatasi"] += 1
            self.sayac["son_hata"] = 0
            self._not = f"{type(e).__name__}: {str(e)[:120]}"
        finally:
            havuz.shutdown(wait=False, cancel_futures=True)
        self.sayac["kalan_sira"] += len(sira)
        return sonuc

    def _basari(self, oz, den, yanit, saglayici, sure, boy_girdi, boy_cikti):
        with self._kilit:
            self.sayac["basarili"] += 1
            self.sureler.append(sure)

        def yaz(con):
            con.execute("INSERT OR REPLACE INTO ai_onbellek VALUES (?,?,?,?)", (oz, json.dumps(yanit, ensure_ascii=False), saglayici, simdi()))
            con.execute("UPDATE ai_is SET durum='bitti', deneme=?, son_hata=NULL, guncelleme=? WHERE icerik_ozeti=?", (den + 1, simdi(), oz))
            con.execute("INSERT INTO ai_olcum VALUES (?,?,?,?,?,?,?,?,?,?)", (self.kosu, oz, den + 1, saglayici, "basarili", sure,
                                                                             boy_girdi // 4, boy_cikti // 4, None, simdi()))
        self.depo.islem(yaz)

    def _hata(self, oz, den, tur, mesaj, sure, boy):
        with self._kilit:
            self.sayac[tur] += 1
            self.sureler.append(sure)
        bekle = self.ayar["bekleme_sn"]
        yeni_den = den + 1
        durum = "bekliyor" if yeni_den < self.ayar["en_cok_deneme"] else "insan_incelemesi"
        sonraki = time.time() + bekle[min(den, len(bekle) - 1)]

        def yaz(con):
            con.execute("UPDATE ai_is SET durum=?, deneme=?, son_hata=?, sonraki_deneme=?, guncelleme=? WHERE icerik_ozeti=?",
                        (durum, yeni_den, f"{tur}: {mesaj}", sonraki, simdi(), oz))
            con.execute("INSERT INTO ai_olcum VALUES (?,?,?,?,?,?,?,?,?,?)", (self.kosu, oz, yeni_den, "bilinmiyor", tur, sure,
                                                                             boy // 4, 0, None, simdi()))
        self.depo.islem(yaz)

    def olcum(self):
        s = sorted(self.sureler)
        cagri = self.sayac["cagri"]
        hata = sum(self.sayac[t] for t in ("zaman_asimi", "kota", "api_hatasi", "gecersiz_yanit"))
        return {
            "butce": self.butce, "cagri": cagri, "basarili": self.sayac["basarili"], "hata": hata,
            "zaman_asimi": self.sayac["zaman_asimi"], "kota": self.sayac["kota"], "api_hatasi": self.sayac["api_hatasi"],
            "gecersiz_yanit": self.sayac["gecersiz_yanit"], "onbellek_isabet": self.sayac["onbellek_isabet"],
            "tekillestirilen": self.sayac["tekillestirilen"], "devre_kesici": self.sayac["devre_kesici"],
            "son_tarihte_birakilan": self.sayac["son_tarihte_birakilan"], "bekleyen_is": self.bekleyen(),
            "basari_orani": round(self.sayac["basarili"] / cagri, 4) if cagri else "olculmedi",
            "hata_orani": round(hata / cagri, 4) if cagri else "olculmedi",
            "sure_ms_ort": round(sum(s) / len(s)) if s else "olculmedi",
            "sure_ms_p95": s[min(len(s) - 1, int(math.ceil(0.95 * len(s))) - 1)] if s else "olculmedi",
            "maliyet_usd": "olculmedi",
            "maliyet_notu": "Sağlayıcı fiyatı bu hizmette ölçülmez; token sayısı karakter/4 tahminidir. "
                            "Harcama sınırı app.model_router (ZERO_SPEND, günlük kota) ile uygulanır.",
        }


# ---------------------------------------------------------------- ilişkilendirme ve yönlendirme

def iliskilendir(kararlar, en_cok=5, en_az_ortak=2):
    """Aynı koşudaki kayıtlarla ortak kavram. Eski kaydı geçersiz kılmaz; yalnız işaret ve aday listesi."""
    dizin = defaultdict(list)
    imza = {}
    for k in kararlar:
        t = {(x["konu"], sn.normalize(x["terim"])) for x in k.get("kanit") or [] if x["yontem"] != "kaynak_ipucu"}
        imza[k["anahtar"]] = t
        for x in t:
            if len(dizin[x]) < 200:
                dizin[x].append(k["anahtar"])
    for k in kararlar:
        sayim = Counter()
        for x in imza.get(k["anahtar"], ()):
            for diger in dizin[x]:
                if diger != k["anahtar"]:
                    sayim[diger] += 1
        k["iliskili"] = [a for a, n in sayim.most_common(en_cok) if n >= en_az_ortak]
    return kararlar


def yonlendir(karar, sozluk=None):
    """Orchestrator için görevler: birincil motor + yardımcı motorlar. Atanmamış kayıt göreve dönüşmez."""
    if karar.get("durum") != "atandi" or not karar.get("motor"):
        return []
    sozluk = sozluk or Sozluk.yukle()
    alt = sozluk.konular.get(karar.get("birincil_konu"), {}).get("alt_modul", "modul_yok")
    gorev = [{"anahtar": karar["anahtar"], "motor": karar["motor"], "rol": "birincil", "sinif": karar["sinif"],
              "alt_modul": alt, "gerekce": karar.get("neden"), "guven": karar.get("guven")}]
    for m in karar.get("ikincil_motorlar") or []:
        gorev.append({"anahtar": karar["anahtar"], "motor": m, "rol": "yardimci", "sinif": karar["sinif"],
                      "alt_modul": "", "gerekce": "ikincil_kategori", "guven": karar.get("guven")})
    return gorev


# ---------------------------------------------------------------- eksik haritası

def eksik_haritasi(kararlar, sozluk, az_esik=10, en_cok_terim=60):
    """Hazinede ne var, ne yok. Kategori, alan ve motor kapsamı; boş ve zayıf kategoriler; inceleme nedenleri;
    sözlükte karşılığı olmayan sık terimler (yalnız öneri; sözlüğe otomatik eklenmez)."""
    birincil, ikincil, cog = Counter(), Counter(), Counter()
    for k in kararlar:
        if k["durum"] == "atandi" and k.get("birincil_konu"):
            birincil[k["birincil_konu"]] += 1
        for x in k.get("ikincil_konular") or []:
            ikincil[x] += 1
        for x in k.get("cografya") or []:
            cog[x] += 1
    kategori = {}
    for kid, t in sozluk.konular.items():
        kategori[kid] = {"alan": t["alan"], "ad": t["ad"], "motor": t["motor"], "birincil": birincil[kid], "ikincil": ikincil[kid],
                         "cografya": cog[kid] if t["yalniz_yardimci"] else None}
    def toplam(kid):
        v = kategori[kid]
        return v["birincil"] + v["ikincil"] + (v["cografya"] or 0)
    alan = defaultdict(lambda: {"kategori": 0, "bos": 0, "zayif": 0, "kayit": 0})
    for kid, v in kategori.items():
        a = alan[f'{v["alan"]} {sozluk.veri["alanlar"].get(v["alan"], "")}']
        a["kategori"] += 1
        a["kayit"] += toplam(kid)
        if toplam(kid) == 0:
            a["bos"] += 1
        elif toplam(kid) < az_esik:
            a["zayif"] += 1
    bos = sorted(kid for kid in kategori if toplam(kid) == 0)
    zayif = sorted((kid for kid in kategori if 0 < toplam(kid) < az_esik), key=toplam)
    motor = Counter(k["motor"] for k in kararlar if k["durum"] == "atandi")
    motor_eksik = [m for m in MOTORLAR if motor[m] == 0]
    terim = Counter()
    durak = sn.TR_DURAK | sn.EN_DURAK
    for k in kararlar:
        if k["durum"] == "inceleme" and k.get("neden") in ("bilinmeyen_kavram", "yetersiz_baglam") and k.get("_kayit"):
            kk = k["_kayit"]
            for w in set(sn.sozcukler(" ".join((kk["baslik"], kk["aciklama"][:500])))):
                if len(w) >= 4 and not w.isdigit() and w not in durak:
                    terim[w] += 1
    inceleme = defaultdict(Counter)
    for k in kararlar:
        if k["durum"] in ("inceleme", "siniflanamadi"):
            inceleme[k["depo"].split(":")[0]][k.get("neden")] += 1
    bos_konu = [k for k in kararlar if k["durum"] == "atandi" and not k.get("birincil_konu")]
    return {
        "ozet": {"kategori": len(kategori), "bos_kategori": len(bos), "zayif_kategori": len(zayif),
                 "motor_kaydi_olmayan": motor_eksik, "konusuz_atanan": len(bos_konu),
                 "inceleme_ve_siniflanamadi": sum(sum(c.values()) for c in inceleme.values())},
        "alan": dict(sorted(alan.items())), "bos_kategoriler": [f'{k} ({kategori[k]["ad"]})' for k in bos],
        "zayif_kategoriler": {f'{k} ({kategori[k]["ad"]})': toplam(k) for k in zayif},
        "kategori": kategori, "motor": dict(motor), "inceleme_nedeni_tablo": {d: dict(c) for d, c in inceleme.items()},
        "sozlukte_olmayan_sik_terimler": dict(terim.most_common(en_cok_terim)),
        "not": "Boş kategori, hazinede o konuda kayıt olmadığını gösterir; eksik araştırma alanıdır. Terim listesi yalnız öneridir.",
    }


# ---------------------------------------------------------------- toplu koşu

def calistir(kayitlar, cikti_db, sozluk=None, cagir=None, ai_butce=None, ai_sure_sn=None, kosu=""):
    """Kural sonucu önce yazılır; yapay zekâ ardından gelir ve süre dolarsa kalanlar kuyrukta bekler."""
    sozluk = sozluk or Sozluk.yukle()
    kosu = kosu or simdi().replace(":", "").replace("-", "")
    depo = Depo(cikti_db)
    t0 = time.monotonic()
    kararlar, atlanan = [], []
    for ham in kayitlar:
        try:
            kararlar.append(siniflandir(ham, sozluk))
        except Exception as e:  # noqa: BLE001 — kayıt kaybolmaz; teknik hata nedeniyle sayılır
            atlanan.append({"anahtar": str((ham or {}).get("anahtar") or (ham or {}).get("key") or "anahtar_yok"),
                            "neden": "teknik_isleme_hatasi", "ayrinti": f"{type(e).__name__}: {str(e)[:120]}"})
    iliskilendir(kararlar)
    t_kural = time.monotonic() - t0
    yaz1 = depo.kararlari_yaz(kosu, kararlar)
    kuyruk = AIKuyrugu(depo, sozluk, cagir=cagir, butce=ai_butce, kosu=kosu)
    hemen = kuyruk.ekle(kararlar)
    yanit = kuyruk.isle(sure_sn=ai_sure_sn)
    t_ai = time.monotonic() - t0 - t_kural
    son = []
    for k in kararlar:
        ai = hemen.get(k["anahtar"]) or yanit.get(k["icerik_ozeti"])
        if ai and k.get("_kayit"):
            son.append(birlestir(k, ai, sozluk))
        else:
            if k.get("ai_gerekli") and k["durum"] != "atandi":
                k = dict(k, neden="ai_degerlendirmesi_bekliyor" if kuyruk.bekleyen() else k["neden"])
            son.append(k)
    yaz2 = depo.kararlari_yaz(kosu, son)
    eksik = eksik_haritasi(son, sozluk)
    for k in son:
        k.pop("_kayit", None)
    return {"kosu": kosu, "kararlar": son, "atlanan": atlanan, "yazim": {"kural": yaz1, "son": yaz2},
            "ai": kuyruk.olcum(), "sure_sn": {"kural": round(t_kural, 3), "ai": round(t_ai, 3),
                                              "toplam": round(time.monotonic() - t0, 3)},
            "kayit_basi_ms": round(1000 * t_kural / max(1, len(kararlar)), 3), "sozluk_surumu": sozluk.surum,
            "eksikler": eksik}


# ---------------------------------------------------------------- girdi

def hazine_kayitlari(db_yol, kok=None, sozluk=None):
    """Bilgi hazinesi (DuckDB) yalnız okunur. Eski karar hazine_duzen ile aynı yoldan hesaplanır."""
    from app import hazine_duzen as hd
    cfg = hd.yukle()
    iller, geri = hd._iller(), hd._geri_cekilen()
    sayac = Counter()
    sozluk_tablolar = (sozluk or Sozluk.yukle()).tablolar

    def eski_karar(kayit):
        z = kayit.get("_zorunlu")
        if z:
            return {"sinif": z["sinif"], "motor": z["motor"], "neden": z["neden"]}
        k = hd.siniflandir(kayit, cfg, iller)
        return {"sinif": k["sinif"], "motor": k["motor"], "neden": k["neden"]}

    def kayit_ver(kayit):
        neden, _ = hd._karantina_mi(kayit, geri)
        if neden:
            sayac[f"karantina:{neden}"] += 1
            return None
        p = kayit.get("payload") or {}
        tablo = sozluk_tablolar.get(str(kayit["depo"]).split(":")[0]) or {}
        return {**{k: (v if isinstance(v, (str, int, float, list, dict, type(None))) else str(v)) for k, v in p.items()
                   if not isinstance(v, (bytes, bytearray))}, "_metin_alanlari": tablo.get("metin_alanlari") or [],
                "anahtar": f'{kayit["depo"]}|{kayit["key"]}', "depo": kayit["depo"], "tur": kayit.get("kind") or "",
                "kaynak": (kayit.get("sources") or [""])[0], "eski": eski_karar(kayit)}

    if db_yol and Path(db_yol).is_file():
        from app.db_kilit import duckdb_ac
        db, _ = duckdb_ac(db_yol, read_only=True, motor="ortak_sinif", islem="oku")
        try:
            for ham in hd._tablo_satirlari(db):
                if ham.get("_hata"):
                    sayac["tablo_okunamadi"] += 1
                    continue
                kayit = hd._kayit_from_tablo(ham, cfg)
                if kayit is None:
                    sayac["satir_ayristirilamadi"] += 1
                    continue
                r = kayit_ver(kayit)
                if r:
                    yield r
        finally:
            db.close()
    atl = []
    for kayit in hd._dosya_kayitlari(cfg, Path(kok or ROOT), atl):
        r = kayit_ver(kayit)
        if r:
            yield r
    hazine_kayitlari.sayac = dict(sayac, dosya_atlanan=len(atl))


def jsonl_kayitlari(yollar):
    for y in yollar:
        with open(y, encoding="utf-8") as fh:
            for i, satir in enumerate(fh):
                satir = satir.strip()
                if not satir:
                    continue
                try:
                    d = json.loads(satir)
                except ValueError:
                    yield {"anahtar": f"{Path(y).name}:{i}", "baslik": "", "_bozuk": True}
                    continue
                if isinstance(d, dict):
                    yield d


# ---------------------------------------------------------------- rapor

def _oran(a, b):
    return round(a / b, 4) if b else "olculmedi"


def karsilastirma(kararlar):
    """Eski (hazine_duzen) ve yeni sonuç. Başarı yalnız belirsiz sayısıyla ölçülmez; doğruluk ayrı ölçülür."""
    n = len(kararlar)
    arastirma = [k for k in kararlar if k["durum"] != "kapsam_disi"]
    eski_belirsiz = sum(1 for k in kararlar if k["eski"]["sinif"] == "siniflanamadi")
    yeni_atandi = sum(1 for k in arastirma if k["durum"] == "atandi")

    def kirilim(alan):
        g = defaultdict(Counter)
        for k in kararlar:
            g[k.get(alan) or "yok"][k["durum"]] += 1
        return {a: dict(c, atama_orani=_oran(c["atandi"], sum(v for kk, v in c.items() if kk != "kapsam_disi")))
                for a, c in sorted(g.items(), key=lambda x: -sum(x[1].values()))}

    gecis = Counter((k["eski"]["motor"] or "eski_yok", k.get("motor") or k["durum"]) for k in kararlar)
    eski_belirsizden = Counter(k["durum"] for k in kararlar if k["eski"]["sinif"] == "siniflanamadi")
    degisen_motor = sum(1 for k in kararlar if k["durum"] == "atandi" and k["eski"]["sinif"] not in ("siniflanamadi", "eski_yok")
                        and k["eski"]["motor"] != k["motor"])
    return {
        "toplam": n, "kapsam_disi": n - len(arastirma), "arastirma_kapsami": len(arastirma),
        "eski": {"siniflanamadi": eski_belirsiz, "siniflanmis": n - eski_belirsiz,
                 "motor": dict(Counter(k["eski"]["motor"] for k in kararlar).most_common())},
        "yeni": {"durum": dict(Counter(k["durum"] for k in kararlar).most_common()),
                 "atama_orani_arastirma": _oran(yeni_atandi, len(arastirma)),
                 "motor": dict(Counter(k.get("motor") for k in kararlar if k["durum"] == "atandi").most_common()),
                 "yontem": dict(Counter(k.get("yontem") for k in kararlar).most_common()),
                 "neden": dict(Counter(k.get("neden") for k in kararlar if k["durum"] != "atandi").most_common()),
                 "coklu_kategori": sum(1 for k in kararlar if k["durum"] == "atandi" and k.get("ikincil_konular")),
                 "coklu_motor": sum(1 for k in kararlar if k["durum"] == "atandi" and k.get("ikincil_motorlar")),
                 "birincil_konu": dict(Counter(k.get("birincil_konu") for k in kararlar if k["durum"] == "atandi").most_common(40))},
        "eski_siniflanamadi_yeni_durum": dict(eski_belirsizden),
        "eski_siniflanmis_motor_degisen": degisen_motor,
        "gecis_eski_motor_yeni": {f"{a} -> {b}": c for (a, b), c in gecis.most_common(40)},
        "kaynak_bazinda": kirilim("depo"), "dil_bazinda": kirilim("dil"), "tur_bazinda": kirilim("tur"),
        "dogruluk": "olculmedi",
        "dogruluk_notu": "Bağımsız etiketli örneklem gelmeden doğruluk, yanlış sınıflandırma, precision/recall/F1 yazılmaz.",
    }


def ornek_sec(kararlar, n=300, tohum=20261216, katman_en_az=5):
    """Tabakalı rastgele örneklem (durum × motor). Tohum sabit: aynı veri aynı örneği verir."""
    rnd = random.Random(tohum)
    gruplar = defaultdict(list)
    for k in sorted(kararlar, key=lambda x: x["anahtar"]):
        if k["durum"] == "kapsam_disi":
            continue
        gruplar[(k["durum"], k.get("motor") or "-")].append(k)
    toplam = sum(len(g) for g in gruplar.values())
    secim = []
    for anahtar in sorted(gruplar):
        g = gruplar[anahtar]
        pay = max(min(katman_en_az, len(g)), round(n * len(g) / toplam)) if toplam else 0
        secim.extend(rnd.sample(g, min(pay, len(g))))
    return secim


def ornek_yaz(cikti, secim, kayit_metin):
    """İki dosya: kör etiketleme (tahmin yok) ve anahtar (tahminler). Editör yalnız ilkini görür."""
    kor = Path(cikti) / "ornek_etiketleme.csv"
    gizli = Path(cikti) / "ornek_anahtar.csv"
    with kor.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["anahtar", "depo", "tur", "baslik", "aciklama", "editor_motor", "editor_birincil_konu",
                    "editor_ikincil_konular", "editor_not"])
        for k in secim:
            m = kayit_metin.get(k["anahtar"], {})
            w.writerow([k["anahtar"], k["depo"], k["tur"], (m.get("baslik") or "")[:200], (m.get("aciklama") or "")[:400], "", "", "", ""])
    with gizli.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["anahtar", "durum", "yeni_motor", "yeni_birincil_konu", "yeni_ikincil_konular", "guven", "yontem",
                    "eski_sinif", "eski_motor", "dil"])
        for k in secim:
            w.writerow([k["anahtar"], k["durum"], k.get("motor") or "", k.get("birincil_konu") or "",
                        ";".join(k.get("ikincil_konular") or []), k.get("guven"), k.get("yontem"), k["eski"]["sinif"],
                        k["eski"]["motor"], k.get("dil")])
    return kor, gizli


def wilson(dogru, n, z=1.96):
    if not n:
        return None
    p = dogru / n
    pay = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    alt = (p + z * z / (2 * n) - pay) / (1 + z * z / n)
    ust = (p + z * z / (2 * n) + pay) / (1 + z * z / n)
    return [round(alt, 4), round(ust, 4)]


def dogruluk(etiketli_csv, anahtar_csv):
    """Editör etiketi ile karşılaştırma. Etiketsiz satır sayılmaz. 30'dan az etikette 'yetersiz_ornek' yazılır."""
    tahmin = {r["anahtar"]: r for r in csv.DictReader(open(anahtar_csv, encoding="utf-8"))}
    satir = [r for r in csv.DictReader(open(etiketli_csv, encoding="utf-8")) if (r.get("editor_motor") or "").strip()]
    n = len(satir)
    sonuc = {"etiketli": n}
    if not n:
        return dict(sonuc, durum="olculmedi", neden="etiketli satır yok")
    yeni_dogru = eski_dogru = atandi = atandi_dogru = 0
    tp, fp, fn = Counter(), Counter(), Counter()
    yanlis = []
    for r in satir:
        t = tahmin.get(r["anahtar"])
        gercek = r["editor_motor"].strip()
        if not t:
            continue
        ym = t["yeni_motor"] if t["durum"] == "atandi" else ""
        if ym == gercek:
            yeni_dogru += 1
        if t["eski_motor"] == gercek and t["eski_sinif"] != "siniflanamadi":
            eski_dogru += 1
        if t["durum"] == "atandi":
            atandi += 1
            if ym == gercek:
                atandi_dogru += 1
                tp[gercek] += 1
            else:
                fp[ym] += 1
                fn[gercek] += 1
                yanlis.append({"anahtar": r["anahtar"], "yeni": ym, "editor": gercek, "yontem": t["yontem"], "guven": t["guven"]})
        else:
            fn[gercek] += 1
    motor = {}
    for m in sorted(set(tp) | set(fp) | set(fn)):
        p = tp[m] / (tp[m] + fp[m]) if tp[m] + fp[m] else None
        rc = tp[m] / (tp[m] + fn[m]) if tp[m] + fn[m] else None
        f1 = 2 * p * rc / (p + rc) if p and rc else None
        motor[m] = {"precision": None if p is None else round(p, 4), "recall": None if rc is None else round(rc, 4),
                    "f1": None if f1 is None else round(f1, 4), "tp": tp[m], "fp": fp[m], "fn": fn[m]}
    return dict(sonuc, durum="olculdu" if n >= 30 else "yetersiz_ornek",
                yeni_dogruluk=round(yeni_dogru / n, 4), yeni_dogruluk_ci95=wilson(yeni_dogru, n),
                eski_dogruluk=round(eski_dogru / n, 4), eski_dogruluk_ci95=wilson(eski_dogru, n),
                atananlarda_dogruluk=_oran(atandi_dogru, atandi),
                yanlis_siniflandirma_orani=_oran(atandi - atandi_dogru, atandi),
                motor=motor, yanlis_yonlendirme=yanlis[:200])


def rapor_md(r):
    k = r["karsilastirma"]
    s = [f"# Ortak sınıflandırma — test koşusu {r['kosu']}", "",
         "Üretim verisine yazılmadı. Kaynak veritabanı yalnız okundu. publish_enabled: false.", "",
         "## Sayım", "", f"- Giren: {r['giren']}; işlenen: {r['islenen']}; atlanan: {r['atlanan_sayi']}; tutar: {r['tutar']}",
         f"- Kapsam dışı (operasyonel/kod): {k['kapsam_disi']}; araştırma kapsamı: {k['arastirma_kapsami']}",
         f"- Eski: sınıflanamadı {k['eski']['siniflanamadi']}, sınıflanmış {k['eski']['siniflanmis']}",
         f"- Yeni durum: {json.dumps(k['yeni']['durum'], ensure_ascii=False)}",
         f"- Araştırma kapsamında atama oranı: {k['yeni']['atama_orani_arastirma']}",
         f"- Eski 'siniflanamadi' kayıtların yeni durumu: {json.dumps(k['eski_siniflanamadi_yeni_durum'], ensure_ascii=False)}",
         f"- Eskiden sınıflanmış olup motoru değişen: {k['eski_siniflanmis_motor_degisen']}",
         f"- Çoklu kategori: {k['yeni']['coklu_kategori']}; çoklu motor: {k['yeni']['coklu_motor']}", "",
         "## Eksik haritası", "", f"- {json.dumps(r['eksikler']['ozet'], ensure_ascii=False)}"] + [
         f"- {a}: {json.dumps(v, ensure_ascii=False)}" for a, v in r["eksikler"]["alan"].items()] + [
         f"- Boş kategoriler: {', '.join(r['eksikler']['bos_kategoriler']) or 'yok'}",
         f"- Zayıf kategoriler (<10 kayıt): {json.dumps(r['eksikler']['zayif_kategoriler'], ensure_ascii=False)}",
         f"- Sözlükte olmayan sık terimler (öneri): {', '.join(list(r['eksikler']['sozlukte_olmayan_sik_terimler'])[:40])}", "",
         "## Doğruluk", "", f"- {k['dogruluk']} — {k['dogruluk_notu']}", "",
         "## Yapay zekâ", ""] + [f"- {a}: {v}" for a, v in r["ai"].items()] + [
         "", "## Süre", "", f"- {json.dumps(r['sure_sn'], ensure_ascii=False)}; kayıt başı kural süresi {r['kayit_basi_ms']} ms", "",
         "## Atlananlar", ""]
    s += [f"- {a['anahtar']}: {a['neden']}" for a in r["atlanan"][:50]] or ["yok, 0"]
    s += ["", "## Geri alma", "", "Bu koşu yalnız test veritabanına yazar; geri alma için koşu dizini kullanılmaz bırakılır. "
          "Üretim tablosu (hazine_indeks) değişmedi.", ""]
    return "\n".join(s)


def karsilastir(cikti, db=None, jsonl=(), cagir=None, ai_butce=None, ai_sure_sn=None, ornek=300, tohum=20261216,
                kosu="", sozluk_yolu=None):
    cikti = yol_guvenli(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    test_db = cikti / "ortak_sinif_test.sqlite"
    sozluk = Sozluk.yukle(sozluk_yolu)
    kayitlar, metin = [], {}
    kaynaklar = []
    if db:
        kaynaklar.append(hazine_kayitlari(db, sozluk=sozluk))
    if jsonl:
        kaynaklar.append(jsonl_kayitlari(jsonl))
    for kaynak in kaynaklar:
        for ham in kaynak:
            kayitlar.append(ham)
    r = calistir(kayitlar, test_db, sozluk=sozluk, cagir=cagir, ai_butce=ai_butce, ai_sure_sn=ai_sure_sn, kosu=kosu)
    for ham in kayitlar:
        h = kayit_hazirla(ham)
        metin[h["anahtar"]] = {"baslik": h["baslik"], "aciklama": h["aciklama"]}
    r["giren"] = len(kayitlar)
    r["islenen"] = len(r["kararlar"])
    r["atlanan_sayi"] = len(r["atlanan"])
    r["tutar"] = r["giren"] == r["islenen"] + r["atlanan_sayi"]
    r["hazine_okuma"] = getattr(hazine_kayitlari, "sayac", None) if db else None
    r["karsilastirma"] = karsilastirma(r["kararlar"])
    secim = ornek_sec(r["kararlar"], n=ornek, tohum=tohum)
    ornek_yaz(cikti, secim, metin)
    r["ornek"] = {"sayi": len(secim), "tohum": tohum, "dosya": "ornek_etiketleme.csv", "anahtar": "ornek_anahtar.csv"}
    govde = {k: v for k, v in r.items() if k != "kararlar"}
    govde["publish_enabled"] = False
    (cikti / "rapor.json").write_text(json.dumps(govde, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    (cikti / "RAPOR.md").write_text(rapor_md(r), encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Ortak sınıflandırma hizmeti (test koşusu; üretime yazmaz)")
    alt = p.add_subparsers(dest="komut", required=True)
    k = alt.add_parser("karsilastir")
    k.add_argument("--cikti", required=True)
    k.add_argument("--db", help="bilgi hazinesi DuckDB (yalnız okunur)")
    k.add_argument("--jsonl", nargs="*", default=[])
    k.add_argument("--ai-butce", type=int, default=None, help="koşu başına en çok gerçek yapay zekâ çağrısı")
    k.add_argument("--ai-sure-sn", type=float, default=None)
    k.add_argument("--ornek", type=int, default=300)
    k.add_argument("--tohum", type=int, default=20261216)
    k.add_argument("--kosu", default="")
    d = alt.add_parser("dogruluk")
    d.add_argument("--etiketli", required=True)
    d.add_argument("--anahtar", required=True)
    a = p.parse_args(argv)
    if a.komut == "dogruluk":
        print(json.dumps(dogruluk(a.etiketli, a.anahtar), ensure_ascii=False, indent=1))
        return 0
    butce = a.ai_butce
    cagir = varsayilan_cagir() if (butce or 0) > 0 else None
    r = karsilastir(a.cikti, db=a.db, jsonl=a.jsonl, cagir=cagir, ai_butce=butce, ai_sure_sn=a.ai_sure_sn,
                    ornek=a.ornek, tohum=a.tohum, kosu=a.kosu)
    print(json.dumps({"kosu": r["kosu"], "giren": r["giren"], "islenen": r["islenen"], "atlanan": r["atlanan_sayi"],
                      "tutar": r["tutar"], "yeni_durum": r["karsilastirma"]["yeni"]["durum"], "ai": {k: r["ai"][k] for k in ("cagri", "basarili", "hata", "bekleyen_is")},
                      "publish_enabled": False}, ensure_ascii=False))
    return 0 if r["tutar"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
