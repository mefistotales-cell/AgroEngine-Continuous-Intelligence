"""Yazı masası: hazinedeki araştırmalardan yayımlanabilir, bilimsel Türkçe makale.

Akış (her çalışmada, süre bütçesi içinde):
  1. Seçim: değeri yüksek araştırma önce (ürün Türkiye'de yetişiyor, tarlada denendi, etkisi ölçüldü, bir çiftçi
     sorununa bağlı). Yalnız laboratuvar düzeyinde kalan ve genetiği değiştirilmiş ürün anlatan araştırma yazı olmaz: ikisinin de
     çiftçinin bugün uygulayacağı bir karşılığı yoktur (GDO'lu ürün yetiştirmek Türkiye'de yasaktır, 5977 sayılı Kanun).
     Derleme, meta-analiz ve literatür taraması da yazı olmaz: yazar bunları olay gibi değil yayın özeti gibi anlatır.
     Editör düzeltme istediyse derleme ve Türkiye'ye uymayan konu elemesi bu yazıyı durdurmaz; istek cevapsız kalmaz.
  2. Uygulanabilirlik araştırması: benzer denemeler, hazinedeki ilgili bilgi, Türkiye üretimi ve iklimi (app/uygulanabilirlik.py).
  3. Yazı, kod süzgeci ve bağımsız denetim (app/makale.py). Geçmeyen yazı kuyrukta kalır, editöre gitmez.

Sistemin kendi hipotezinden doğan deneme önerisi (app/deneme_masasi.py) hazır araştırmadan önce yazılır (editör, 24 Aralık 2026).
Editörün alıntılarını onayladığı eksikler (kind=draft) de aynı biçimde yazıya döner; soru başlıklı karar notu panele gitmez.
Geçen yazıyı panel onay kuyruğuna alır (app/panel_besleme.py). Yayın yoktur (publish_enabled=False).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import time

from app import ai_kopru, deneme_masasi, duzeltme_istegi, editor_hafizasi, gelecek_motoru, kesif_motoru, knowledge, makale, uygulanabilirlik, yazi_suzgeci
from app.analysis_queue import Queue
from app.cozum_kesfi import _kucuk
from app.hafiza import Hafiza
from app.yenilik_takibi import EN_AZ_OZET, KAYNAK, ozet_getir

V2_KATMAN = "Yapay zekâ analiz katmanı"
TUR = "yazi"
YAZI_CAGRISI = 3  # bir yazının olağan yapay zekâ çağrısı: yazım ve düzeltmeleri (app/ai_kopru.py payı)
SENARYO = 2  # döngüde yazıya giren gelecek senaryosu
KENDI = ("kesif", "deneme", "senaryo")  # sistemin kendi ürettiği: yayınları başka yazıyla paylaşması yineleme değildir
AYNI_YAZI = 0.8  # ana yayınlarının bu kadarı bitmiş bir yazınınkiyle aynıysa yeni yazı aynı şeyi söyler
EN_AZ_DEGER, EN_COK_YAYIN, KESIF_PUANI, EN_COK_BAGLI, HAVUZ_YAYINI = 3, 3, 7, 4, 8
KESIF_MOTORLARI = ("kesif_motoru", "varsayim")
ALANLAR = ("name", "problem", "principle", "use_area", "species", "field_trial", "climate_land", "negative_results")
BILINMIYOR = re.compile(r"bilinmiyor|özette|belirtilm|yazmıyor|bilgi yok|kanıt gerek")
SAHA = re.compile(r"\bsaha|\btarla|\bsera(?:\b|da|lar)|\bparsel|\bçiftlik|\bbahçe|\bahır|\bişletme")
LABORATUVAR = re.compile(r"laboratuvar|in vitro|moleküler|\bgen ifade|heterolog|hücre kültür|petri|maya tek")
GDO = re.compile(r"\bgdo|\bgm\b|\bgm-|genetiği değiştiril|genetik olarak değiştiril|transgen|genetically (?:modified|engineered)|\bbt (?:maize|corn|cotton)|\btela\b")
HAYVAN = re.compile(r"\b(?:sığır|inek|süt|besi|buzağı|koyun|kuzu|keçi|oğlak|manda|tavuk|piliç|yumurta|hindi|arı|arıcılık|balık|cattle|dairy|sheep|goat|broiler|poultry|bee)")
# Derleme yazarı "bu derlemede, literatürde" kalıbına çeker; tarla olayı anlatılmaz. "peer-reviewed" eşleşmez.
DERLEME = re.compile(
    r"(?<!\w)(?:(?:systematic|literature|scoping|narrative|critical|umbrella)\s+review|review\s+(?:article|paper|of|on)|"
    r"meta-?analys[ie]s|derleme(?:si|nin|yi|ler|leri)?|meta-?analiz|literatür\s+tarama(?:sı)?|yazın\s+tarama(?:sı)?)(?!\w)",
    re.I)


def derleme_mi(*parcalar) -> bool:
    """Başlık, ad ya da not derleme / meta-analiz / literatür taraması mı?"""
    return bool(DERLEME.search(" ".join(str(p or "") for p in parcalar)))


def _editor_istedi(istekler, anahtar: str) -> bool:
    """Panel düzeltme istediği yazı: konu seçimi bu isteği elemez."""
    return bool(istekler) and f"{TUR}|{anahtar}" in istekler


def _dolu(kayit: dict) -> dict:
    """Yenilik kaydının bilgi taşıyan alanları ("özette yok", "bilinmiyor" yazıya taşınmaz)."""
    return {a: v for a in ALANLAR if (v := str(kayit.get(a) or "").strip()) and not BILINMIYOR.search(_kucuk(v))}


def haber_degeri(p: dict, derleme_izin: bool = False) -> int | None:
    """Yenilik kaydının yazı sırasındaki puanı; None: yazı olmaz. derleme_izin: editör düzeltmesi derlemeyi de alır."""
    r = p.get("record") or {}
    metin = _kucuk(" ".join(str(r.get(a) or "") for a in ("name", "principle", "species", "use_area", "problem")))
    if GDO.search(metin) or (not derleme_izin and derleme_mi(metin, r.get("evidence_level"), r.get("field_trial"), r.get("kanit_duzeyi"), r.get("saha_denemesi"))):
        return None
    deneme = _kucuk(f"{r.get('field_trial') or ''} {r.get('evidence_level') or ''}")
    saha = bool(SAHA.search(deneme)) and not re.search(r"saha (?:veya|ya da) sera denemesi belirtilm", deneme)
    puan = 2 * bool(uygulanabilirlik.urunler(metin) or HAYVAN.search(metin)) + 2 * saha
    puan += 2 * any(re.search(r"\d", str(s.get("sayi") or "")) for s in p.get("sonuclar") or [] if isinstance(s, dict))
    puan += bool(p.get("sorun"))
    if LABORATUVAR.search(deneme) and not saha:
        puan -= 3
    return puan if puan >= EN_AZ_DEGER else None


def _arastirma_konulari(kayitlar: list[dict], istekler=None) -> list[dict]:
    doi = {e["key"]: e["payload"].get("doi") for e in kayitlar if e["kind"] == "research"}
    out = []
    for e in kayitlar:
        p = e["payload"]
        if e["kind"] != "technology" or e["origin"] != KAYNAK or (puan := haber_degeri(p, derleme_izin=_editor_istedi(istekler, e["key"]))) is None:
            continue
        r = p.get("record") or {}
        notlar = {"yenilik": _dolu(r), "olculen_sonuclar": p.get("sonuclar") or [], "fayda": p.get("fayda"), "cozebilecegi_sorunlar": p.get("cozdugu_sorunlar"),
                  "nasil_uygulanir": p.get("nasil_uygulanir"), "ciftci_sorunu": p.get("sorun")}
        out.append({"anahtar": e["key"], "puan": puan, "tarih": str(e["recorded"]), "doi": [d for d in [doi.get(p.get("kaynak_arastirma"))] if d],
                    "notlar": {k: v for k, v in notlar.items() if v}, "arama": str(p.get("arama") or ""),
                    "urun_metni": " ".join(str(r.get(a) or "") for a in ("species", "name", "use_area")), "ad": str(r.get("name") or ""),
                    "ulke": r.get("country") if r.get("country") != "bilinmiyor" else "", "iliski": p.get("onceki_ile_iliski") or {}})
    return out


def _taslak_konulari(kuyruk: Queue, incelenen, istekler=None) -> list[dict]:
    """Editörün alıntılarını onayladığı eksikler: aynı yayınlardan karar notu değil araştırma yazısı yazılır."""
    out = []
    for t in kuyruk.tasks.values():
        yol = Path(incelenen or "") / f"{t['subject']}.json"
        if t["kind"] != "draft" or t["status"] != "done" or not incelenen or not yol.is_file():
            continue
        kanit = json.loads(yol.read_text(encoding="utf-8"))
        konu = str(kanit.get("gap") or "")
        alinti = [str(k.get("excerpt") or "") for k in kanit.get("sources") or []]
        doi = [k["url"].split("doi.org/", 1)[1] for k in kanit.get("sources") or [] if "doi.org/" in str(k.get("url"))]
        anahtar = f"taslak|{t['subject']}"
        if doi and not GDO.search(_kucuk(" ".join([konu, *alinti]))) and (not derleme_mi(konu, *alinti) or _editor_istedi(istekler, anahtar)):
            out.append({"anahtar": anahtar, "puan": EN_AZ_DEGER, "tarih": str(t["updated_at"])[:10], "doi": doi[:EN_COK_YAYIN],
                        "notlar": {"dunyadaki_gelisme": konu}, "arama": "", "urun_metni": " ".join([konu, *alinti]), "ulke": "", "iliski": {}})
    return out


def _ayni_iliski(a: dict, b: dict) -> bool:
    return a["olcu"] == b["olcu"] and a["r"] * b["r"] > 0 and bool(set(a["aylar"]) & set(b["aylar"]))


def _kesif_konulari(kayitlar: list[dict]) -> list[dict]:
    """Sistemin kendi bulguları: keşif ve varsayım motorunun veride bulduğu ilişkiler (app/kesif_motoru.py, app/varsayim.py). Aynı
    dönemin havasıyla aynı yönde değişen ürünler tek yazıda birbirine bağlanır (buğday, arpa ve çavdarda bahar yağışı): ilk
    bulunanların en çok ilde görüleni ana konudur, ötekiler bağlantılı araştırma olur. Yeni bilgi olduğu için sırada öndedir."""
    kumeler = []
    bulgular = [e for e in kayitlar if e["kind"] == "discovery" and e["origin"] in KESIF_MOTORLARI and (e["payload"].get("measures") or {}).get("aylar")]
    for e in sorted(bulgular, key=lambda e: (str(e["recorded"]), -e["payload"]["measures"]["il_sayisi"], e["key"])):
        b = e["payload"]["measures"]
        kume = next((k for k in kumeler if _ayni_iliski(k[0]["payload"]["measures"], b)), None)
        if kume is None:
            kumeler.append([e])
        elif b["urun"] not in {x["payload"]["measures"]["urun"] for x in kume}:  # aynı ürünün yakın dönemi aynı bulgudur
            kume.append(e)
    return [_kesif_konusu(k[0], k[1:][:EN_COK_BAGLI]) for k in kumeler]


def _kesif_konusu(ana: dict, bagli: list[dict]) -> dict:
    p, olcu, urunler = ana["payload"], ana["payload"]["measures"]["olcu"], [e["payload"]["measures"]["urun"] for e in [ana, *bagli]]

    def kaynak(e, tur):
        b, yillar = e["payload"]["measures"], e["payload"]["years"]
        return {"tur": tur, "baslik": f"{b['urun']} verimi ve {b['mevsim']} {b['olcu']} ilişkisi, AgroEngine çözümlemesi ({yillar[0]}-{yillar[1]} TÜİK il verimi)",
                "yil": yillar[1], "metin": kesif_motoru.anlat(b, yillar), "kaynak": kesif_motoru.KAYNAKLAR["tuik"]}
    kaynaklar = [kaynak(ana, "ana araştırma"), *(kaynak(e, "bağlantılı araştırma") for e in bagli),
                 {"tur": makale.ANA_VERI, "baslik": kesif_motoru.VERI_ADI[olcu], "yil": "-".join(map(str, p["years"])), "metin": f"Çözümlemede kullanılan {olcu} kayıtları", "kaynak": kesif_motoru.KAYNAKLAR[olcu]}]
    # Neden önerisi yapay zekânındır; yazara "öneri" etiketiyle gider: olasılık kipiyle yazılır, bulguya mal edilmez.
    neden = {"olasi_neden": "öneri: " + p["proposed_reason"]} if p.get("proposed_reason") else {}
    return {"anahtar": ana["key"], "plan": "kesif", "puan": KESIF_PUANI, "tarih": str(ana["recorded"]), "doi": [], "ana": kaynaklar,
            "notlar": {"bulgu": kaynaklar[0]["metin"], **neden}, "arama": kesif_motoru.arama_metni(urunler, olcu),
            "sart": kesif_motoru.BASLIKTA[olcu], "urun_metni": " ".join(urunler), "ulke": "Türkiye", "iliski": {}}


def _havuz_konulari(kayitlar: list[dict], istekler=None) -> list[dict]:
    """Araştırma havuzunun makale malzemesi (app/arastirma_havuzu.py): karşılaştırılan yayınlar kaynak, sayım ve öneriler not olur."""
    yayin = {str(e["payload"].get("doi") or "").lower(): e["payload"] for e in kayitlar if e["kind"] == "research"}
    out = []
    for e in kayitlar:
        p = e["payload"]
        if e["kind"] != "synthesis":
            continue
        etki = {s["doi"]: s for s in p["studies"]}
        for i, m in enumerate(x for x in p.get("material") or [] if x["tur"] == "makale"):
            doi = [d for d in (k.split("doi.org/", 1)[-1] for k in m["sources"]) if d in etki]
            doi += [d for d in etki if d not in doi]  # malzemenin dayandığı yayınlar önce, aynı konunun ötekileri sonra
            ana = [{"tur": "bağlantılı araştırma" if n else "ana araştırma", "baslik": y["title"], "yil": y.get("year"), "ulkeler": y.get("location") or "",
                    "metin": " ".join(y.get("sentences") or [y["finding"]]), "kaynak": "https://doi.org/" + d}
                   for n, (d, y) in enumerate([(d, yayin[d]) for d in doi if d in yayin and yayin[d].get("year")][:HAVUZ_YAYINI])]
            anahtar = f"havuz|{e['key']}|{i}"
            derleme = bool(ana) and (derleme_mi(m.get("baslik"), p.get("title"), ana[0]["baslik"]) or 2 * sum(derleme_mi(k["baslik"]) for k in ana) >= len(ana))
            if len(ana) < 2 or (derleme and not _editor_istedi(istekler, anahtar)):
                continue
            notlar = {"baslik_onerisi": m["baslik"], "sayim": p["finding"], "sonuc": p["result"], "nedenler": [x["metin"] for x in p["reasons"]],
                      "oneriler": [{a: x[a] for a in ("ne", "kim", "nasil", "kazanc")} for x in p["advice"]], "turkiye": p["turkey"]}
            if p.get("improvement"):  # yazara "öneri" etiketiyle gider: olasılık kipiyle yazılır, araştırmaya mal edilmez
                notlar["yeni_fikir"] = [{"dayanak": "öneri", **{a: x[a] for a in ("fikir", "neden_daha_iyi", "deneme")}} for x in p["improvement"]]
            if p.get("idea"):  # iki ayrı sonucun birleşmesinden doğan düşünce; dayanağı yayınlardır, sistemin yazıları değil
                notlar["birlesen_sonuclar"] = {"dayanak": "öneri", "fikir": p["idea"]["fikir"], "ne_oldu": p.get("novelty") or ""}
            out.append({"anahtar": anahtar, "puan": p["measures"]["yayin"], "tarih": str(e["recorded"]), "doi": [], "ana": ana, "notlar": notlar,
                        "arama": p.get("query") or "", "urun_metni": p["title"], "ulke": "", "iliski": {}})
    return out


def _donusumlu(*listeler) -> list[dict]:
    """Listelerden birer birer alır: havuz yazıları öteki araştırma yazılarını bekletmez, onlar da havuzu."""
    return [x[i] for i in range(max(map(len, listeler), default=0)) for x in listeler if i < len(x)]


def _ana_adresler(konu: dict) -> set[str]:
    return {str(k["kaynak"]).lower() for k in konu.get("ana") or [] if k["tur"] != makale.ANA_VERI} | {"https://doi.org/" + d.lower().removeprefix("https://doi.org/") for d in konu["doi"]}


def _ayni_yazi(konu: dict, yazilanlar: dict[str, set[str]]) -> bool:
    """Bitmiş başka bir yazı bu konunun yayınlarının çoğunu zaten anlattı mı? Veri çözümlemesi (kesif) aynı veriyi kullanır, sayılmaz."""
    ana = _ana_adresler(konu)
    return konu.get("plan") not in KENDI and bool(ana) and any(a != konu["anahtar"] and len(ana & k) >= AYNI_YAZI * len(ana) for a, k in yazilanlar.items())


def _bitmis_yazilar(kuyruk: Queue) -> dict[str, tuple[str, list]]:
    """Editöre giden yazı ve çözüm yazıları: görev → (başlık, kaynaklar)."""
    return {f"{t['kind']}|{t['subject']}": (str(r.get("baslik") or ""), r.get("kaynaklar") or []) for t in kuyruk.tasks.values()
            if t["kind"] in (TUR, "cozum") and (r := t.get("result") or {}).get("status") == "editor_review"}


def _cakisan(konu: dict, baslik: str, adresler, bitmis: dict) -> str | None:
    """Aynı konuda en az iki ortak yayını olan bitmiş yazı. Konunun kendi yazısı yenilenebilir; veri çözümlemesi (kesif) sayılmaz."""
    if konu.get("plan") in KENDI:
        return None
    return yazi_suzgeci.cakisan(baslik, adresler, [(a, b, k) for a, (b, k) in bitmis.items() if a != f"{TUR}|{konu['anahtar']}"])


def _anlatilan(konu: dict, bitmis: dict) -> set[str]:
    """Aynı ürünü anlatan ya da ana yayını paylaşan bitmiş yazıların yayınları: yeni yazıya bağlantılı araştırma olarak yeniden alınmaz."""
    ana, urun = yazi_suzgeci.doiler(_ana_adresler(konu)), yazi_suzgeci.konu_urunleri(konu["urun_metni"])
    return {d for a, (b, k) in bitmis.items() if a != f"{TUR}|{konu['anahtar']}"
            for u in [yazi_suzgeci.doiler(k)] if u & ana or urun & yazi_suzgeci.konu_urunleri(b) for d in u} - ana


def _uymayan(konu: dict) -> bool:
    """Konusu Türkiye'de bulunmayan bir canlı olan araştırma yazı olmaz (Bactrocera minax, moringa, manyok...). Kendi fikrimiz bakılmaz: yarının ürünü bugün burada olmayabilir."""
    return konu.get("plan") not in KENDI and bool(yazi_suzgeci.uymayan_konu(konu.get("ad") or konu["urun_metni"], [k["baslik"] for k in konu.get("ana") or []]))


def _derleme(konu: dict) -> bool:
    """Derleme, meta-analiz ya da literatür taraması yazı konusu olmaz; keşif yazısı kendi çözümlemesidir, bakılmaz."""
    if konu.get("plan") in KENDI:
        return False
    if derleme_mi(konu.get("ad"), konu.get("urun_metni"), konu.get("arama"), json.dumps(konu.get("notlar") or {}, ensure_ascii=False)):
        return True
    basliklar = [k.get("baslik") for k in konu.get("ana") or [] if k.get("baslik")]
    return bool(basliklar) and (derleme_mi(basliklar[0]) or 2 * sum(derleme_mi(b) for b in basliklar) >= len(basliklar))


def _ana_kaynaklar(konu: dict, opener, editor: bool = False) -> list[dict]:
    """Konunun kendi yayınları, özetiyle. Özeti, yılı ya da ölçülmüş sayısı yoksa ValueError (yapay zekâ çağrılmaz).
    editor: düzeltme isteği; derleme ve Türkiye'ye uymayan başlık bu yazıyı durdurmaz."""
    out = list(konu.get("ana") or [])
    for doi in konu["doi"]:
        ozet = ozet_getir(doi, opener=opener)
        if len(ozet["ozet"]) >= EN_AZ_OZET:
            out.append(uygulanabilirlik.ana_arastirma(ozet, "https://doi.org/" + doi.removeprefix("https://doi.org/")))
    if not out:
        raise ValueError("makale özeti yok ya da çok kısa")
    if konu.get("plan") != "kesif":
        out = yazi_suzgeci.tekil_yayinlar(out)
        if not out:
            raise ValueError("ana yayının yılı bilinmiyor")
        if not editor:
            if ad := yazi_suzgeci.uymayan_konu("", [k["baslik"] for k in out]):
                raise ValueError("Türkiye tarımına uymuyor: " + ", ".join(ad))
            if out and all(derleme_mi(k["baslik"]) for k in out):
                raise ValueError("derleme yayını yazı konusu olmaz")
        if not any(yazi_suzgeci.sayi_var(k["metin"]) for k in out):
            raise ValueError("ana yayınlarda ölçülmüş sayı yok")
    return out


def _bekler(kuyruk, anahtar: str, istekler: dict) -> bool:
    """Senaryo henüz yazılmadı mı, ya da editör düzeltme mi istedi? Editör kararı bekleyen ve hakkı biten sırayı tutmaz."""
    t = kuyruk.get(TUR, anahtar)
    return f"{TUR}|{anahtar}" in istekler or not t or t["status"] == "pending"


def calistir(out, hazine_db, kuyruk_db=None, en_cok=5, butce_s=500, rota=None, denetci=None, opener=None, istemci=None, incelenen=None,
             isci=1, istekler=None, kararlar=None, hazir: int | None = None) -> dict:
    """hazir: başkasının denediğini anlatan yeni yazı sayısı; 0 ise yalnız editörün düzeltme istediği yazılır (editör, 24 Aralık 2026: amaç denenmişi değil yeniyi bulmak).
    istekler: editörün panelden istediği düzeltmeler (app/duzeltme_istegi.py); bu yazılar öne geçer.
    kararlar: editörün geçmiş kararları (app/editor_hafizasi.py); yazar önceki uyarıları görür, reddedilen konu yeniden yazılmaz."""
    istekler = istekler or {}
    rota = ai_kopru.ac("yazi_masasi", rota)
    kuyruk = Queue.load(kuyruk_db)
    rapor = {"konu": 0, "aday": 0, "yazi": 0, "denetimden_gecmedi": 0, "hata": 0, "bekleyen": 0, "ayni_yazi": 0, "uymayan": 0, "derleme": 0, "duzeltme_istegi": 0,
             "reddedilen": 0, "geriye_dusen": 0, "yamalanan": 0, "deneme_yazisi": 0, "senaryo_yazisi": 0, "editor_hafizasi": editor_hafizasi.ozet(kararlar), "publish_enabled": False}
    kayitlar = knowledge.latest(hazine_db, kinds=["technology", "research", "discovery", "synthesis"])
    konular = _arastirma_konulari(kayitlar, istekler) + _taslak_konulari(kuyruk, incelenen, istekler) + _kesif_konulari(kayitlar)
    deger = lambda k: (k["puan"], k["tarih"], k["anahtar"])
    konular = _donusumlu(sorted(_havuz_konulari(kayitlar, istekler), key=deger, reverse=True), sorted(konular, key=deger, reverse=True))
    if hazir is not None:
        istenen, oteki = ([k for k in konular if ((f"{TUR}|{k['anahtar']}" in istekler) or k.get("plan") in KENDI) == x] for x in (True, False))
        rapor["yazilmayan_hazir"], konular = max(len(oteki) - hazir, 0), istenen + oteki[:hazir]
    denemeler = deneme_masasi.yazi_konulari(kuyruk)
    rapor["deneme_konusu"], konular = len(denemeler), sorted(denemeler, key=deger, reverse=True) + konular
    senaryolar = gelecek_motoru.yazi_konulari(kuyruk, kayitlar)
    rapor["senaryo_konusu"] = len(senaryolar)
    # Yüzlerce senaryo birikir: döngüde yalnız SENARYO kadarı sıraya girer, öteki yazılara yer kalır.
    konular = [k for k in senaryolar if _bekler(kuyruk, k["anahtar"], istekler)][:SENARYO] + konular
    reddedilen, retler = editor_hafizasi.reddedilen(kararlar), editor_hafizasi.konu_retleri(kararlar)
    for k in konular:
        k["geri"] = 0 if k.get("plan") in KENDI else editor_hafizasi.benzer_ret(k["urun_metni"], retler)  # hazır yazının reddi yeni fikri geriye atmaz
    rapor["geriye_dusen"] = sum(k["geri"] for k in konular)
    rapor["yeniden_acilan"] = makale.yeniden_ac(kuyruk, TUR)
    # Editörün istediği düzeltme, sonra kendi deneme önerilerimiz, sonra geri dönmüş yazılar (yalnız cümleleri düzelecek), sonra yeni yazılar.
    yarim = {t["subject"] for t in kuyruk.tasks.values() if t["kind"] == TUR and t["status"] == "pending" and (t.get("result") or {}).get("kalan")}
    konular.sort(key=lambda k: (f"{TUR}|{k['anahtar']}" not in istekler, k["geri"], ("deneme", "senaryo").index(k["plan"]) if k.get("plan") in ("deneme", "senaryo") else 2, k["anahtar"] not in yarim))
    rapor["konu"] = len(konular)
    hafiza, basla, beklenmedik = None, time.monotonic(), None
    yazilanlar = {t["subject"]: {str(u).lower() for u in (t.get("result") or {}).get("kaynaklar") or []} for t in kuyruk.tasks.values()
                  if t["kind"] == TUR and (t.get("result") or {}).get("status") == "editor_review"}
    suren, dur, bitmis, ust_uste = {}, False, _bitmis_yazilar(kuyruk), 0

    def adaylar():
        """Sıradaki yazılar, kaynağıyla. Süre, adet ve aynı yazı denetimi iş alınırken yapılır."""
        nonlocal hafiza
        for k in konular:
            temel = hashlib.sha256(json.dumps([makale.BICIM, k["doi"], k["notlar"]], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]
            istek = istekler.get(f"{TUR}|{k['anahtar']}")
            girdi = duzeltme_istegi.girdi(kuyruk, TUR, k["anahtar"], temel, istek)
            if girdi is None:
                rapor["bekleyen"] += 1
                continue
            k["istek"], k["ek"] = duzeltme_istegi.yazara(istek), {"temel_girdi": temel} if istek else {}
            if kuyruk.stored(TUR, k["anahtar"], girdi) is not None:
                continue
            if not istek and f"{TUR}|{k['anahtar']}" in reddedilen:
                rapor["reddedilen"] += 1
                continue
            if not istek and _uymayan(k):
                rapor["uymayan"] += 1
                continue
            if not istek and _derleme(k):
                rapor["derleme"] += 1
                continue
            if not istek and (_ayni_yazi(k, yazilanlar) or _cakisan(k, k["urun_metni"], _ana_adresler(k), bitmis)):
                rapor["ayni_yazi"] += 1
                continue
            if (dur or kuyruk.blocked(TUR, k["anahtar"], girdi) or kuyruk.cooling(TUR, k["anahtar"], girdi) is not None or _ayni_yazi(k, suren)
                    or rapor["aday"] >= en_cok or time.monotonic() - basla > butce_s or not rota.yeter(YAZI_CAGRISI)):
                rapor["bekleyen"] += 1
                continue
            rapor["aday"] += 1
            gorev = kuyruk.get(TUR, k["anahtar"])
            kalan = makale.kalan_yazi(gorev, girdi) or makale.istekten_kalan(gorev, k["istek"])
            rapor["yamalanan"] += bool(kalan)
            if kalan:  # önceki döngüde yarım kalan yazı aynı kaynaklarla sürer
                kaynaklar = kalan["kaynaklar"]
            else:
                try:
                    ana = _ana_kaynaklar(k, opener, editor=bool(k["istek"]))
                except Exception as h:  # ağ ya da özet: yapay zekâ çağrılmadı
                    kuyruk.fail(TUR, k["anahtar"], girdi, f"{type(h).__name__}: {h}"[:300], error_kind="quality" if isinstance(h, ValueError) else "network", partial=k["ek"] or None)
                    rapor["hata"] += 1
                    continue
                hafiza = hafiza or Hafiza.ac(hazine_db)
                kaynaklar = uygulanabilirlik.dosya(ana, k["urun_metni"], k["arama"] or uygulanabilirlik.arama_metni(ana[0]["baslik"]), hafiza, istemci,
                                                   k.get("sart"), hazine_db, haric=_anlatilan(k, bitmis))
            suren[k["anahtar"]] = {str(u["kaynak"]).lower() for u in kaynaklar}
            yield k, girdi, kaynaklar, kalan

    def yaz(is_):
        k, _, kaynaklar, kalan = is_
        editor = {**editor_hafizasi.yazara(kararlar, k["urun_metni"]), **(k["istek"] or {})}
        return makale.yaz(k.get("plan", "arastirma"), kaynaklar, k["notlar"], rota.kopya() if isci > 1 else rota, denetci, basla + butce_s, kalan, *([editor] if editor else []))

    for (k, girdi, kaynaklar, _), cikti, h in ai_kopru.es_zamanli(adaylar(), yaz, isci):
        adresler = suren.pop(k["anahtar"])
        # Sağlayıcı kesintisinde kalan yazılara dokunulmaz (24 Aralık 2026: 50 yazı aynı kesintide denenip bekletme cezası aldı).
        ust_uste = ust_uste + 1 if isinstance(h, RuntimeError) and getattr(h, "tur", "ai") == "ai" else 0
        dur = dur or ust_uste >= ai_kopru.KESINTI
        if isinstance(h, makale.YaziReddi):
            kuyruk.fail(TUR, k["anahtar"], girdi, str(h)[:300], error_kind="quality", partial={**k["ek"], "kalan": {**h.kalan, "kaynaklar": kaynaklar}})
            rapor["denetimden_gecmedi"] += 1
        elif isinstance(h, makale.YaziBekliyor):
            kuyruk.fail(TUR, k["anahtar"], girdi, str(h)[:300], error_kind=h.tur, partial={**k["ek"], "kalan": {**h.kalan, "kaynaklar": kaynaklar}})
            rapor["hata"] += h.tur == "ai"
            rapor["bekleyen"] += h.tur == "time"
        elif isinstance(h, RuntimeError):
            if kuyruk.fail(TUR, k["anahtar"], girdi, str(h)[:300], error_kind="ai", partial=k["ek"] or None) is None:
                rapor["bekleyen"] += 1
                dur = True  # sağlayıcı tanımlı değil
            else:
                rapor["hata"] += 1
        elif h:  # beklenmedik hata yalnız bu yazıyı durdurur; öteki yazılar kaybolmaz
            print(f"::warning::yazı masası, {k['anahtar']}: {type(h).__name__}: {str(h)[:200]}")
            kuyruk.fail(TUR, k["anahtar"], girdi, f"{type(h).__name__}: {h}"[:300], error_kind="network", partial=k["ek"] or None)
            rapor["hata"], beklenmedik = rapor["hata"] + 1, h
        else:
            sonuc = makale.sonuc_kaydi(cikti, kaynaklar, kategori="Deneme önerisi" if k.get("deneme_plani") else "Gelecek senaryosu" if k.get("senaryo") else "Araştırma yazısı", ulke=k["ulke"], yil=kaynaklar[0].get("yil"),
                                       iliski=k["iliski"], **({"deneme_plani": k["deneme_plani"]} if k.get("deneme_plani") else {}), **({"senaryo": k["senaryo"]} if k.get("senaryo") else {}), **k["ek"])
            if not k["istek"] and (ayni := _cakisan(k, sonuc["baslik"], sonuc["kaynaklar"], bitmis)):
                # Aynı anda yazılan iki yazı aynı yayınlara dayanmış: ikincisi editöre gitmez, yeniden de yazılmaz.
                kuyruk.done(TUR, k["anahtar"], girdi, {**sonuc, "status": "tekrar", "ayni_yazi": ayni})
                rapor["ayni_yazi"] += 1
                kuyruk.save()
                continue
            kuyruk.done(TUR, k["anahtar"], girdi, sonuc)
            bitmis[f"{TUR}|{k['anahtar']}"] = (sonuc["baslik"], sonuc["kaynaklar"])
            rapor["duzeltme_istegi"] += bool(k["ek"])
            rapor["deneme_yazisi"] += bool(k.get("deneme_plani"))
            rapor["senaryo_yazisi"] += bool(k.get("senaryo"))
            yazilanlar[k["anahtar"]] = adresler
            rapor["yazi"] += 1
        kuyruk.save()  # adım süre sınırında kesilirse yazılmış yazı ve yarım kalan taslak kaybolmaz
    kuyruk.save()
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "yazi-masasi.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    if beklenmedik and not rapor["yazi"]:
        raise beklenmedik  # hiç yazı çıkmadıysa arıza geneldir: adım başarısız görünür
    return rapor


def main(argv=None):
    p = argparse.ArgumentParser(description="Hazinedeki araştırmalardan denetimden geçmiş Türkçe araştırma yazısı (yayın yok)")
    p.add_argument("output")
    p.add_argument("--knowledge", required=True)
    p.add_argument("--queue", required=True)
    p.add_argument("--incelenen", help="editörün onayladığı alıntılar (reviewed-evidence)")
    p.add_argument("--en-cok", type=int, default=5)
    p.add_argument("--butce-sn", type=int, default=500)
    p.add_argument("--isci", type=int, default=1, help="aynı anda yazılan yazı")
    p.add_argument("--hazir", type=int, help="başkasının denediğini anlatan yeni yazı sayısı (verilmezse sınırsız)")
    a = p.parse_args(argv)
    print(json.dumps(calistir(a.output, a.knowledge, a.queue, a.en_cok, a.butce_sn, incelenen=a.incelenen, isci=a.isci, istekler=duzeltme_istegi.istekler(),
                                kararlar=editor_hafizasi.kararlar(), hazir=a.hazir), ensure_ascii=False))


if __name__ == "__main__":
    main()
