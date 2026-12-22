"""Yenilik takibi: bilgi hazinesindeki araştırmalardan yenilik (teknoloji/uygulama) kaydı ve öneri taslağı.

Darboğaz (21 Aralık 2026 ölçümü): hazinede 20 bin haber ve araştırma var ama 40 teknoloji kaydı, 9 taslak ve 1 fizibilite
çıkmış. Nedenleri: (1) araştırma kayıtları yalnız künyedir ("bulgu metni okunmadı"), işlenecek metin yoktur; (2) taslak
üretimi editörün önceden incelediği alıntıları ister, insan hattın başında durur. Bu modül sırayı çevirir: metni kendisi
getirir, yapay zekâ çıkarımı yapar, insan denetimi sona (panelin doğrulama ve onay aşamalarına) kalır.

Akış (her çalışmada, bütçe içinde):
  1. Aday: hazinede DOI'li, henüz işlenmemiş araştırma kayıtları (en yenisi önce).
  2. Metin: makale özeti OpenAlex'ten (ücretsiz, açık; tam metne erişilmez, ücretli içerik okunmaz).
  3. Çıkarım (model_router: bütçe, günlük sınır, sağlayıcı geçişi): bu bir yenilik mi; öyleyse yapılandırılmış kayıt.
  4. Kaynak bağı: çıktıdaki HER sayı özette geçmelidir; geçmeyen çıktı reddedilir (kalite hatası, kuyrukta bekler).
  5. Çukurova ilgisi yüksek yeniliğe altı soruluk öneri taslağı (AGENTS kural 11). Kanıt yoksa "kanıt gerekli".
  6. Hazineye `technology` kaydı (origin=yenilik_takibi). Öneri kaydın içinde, durum "editör onayı bekliyor".

Kuyruk (app.analysis_queue): aynı özet için model ikinci kez çağrılmaz; hata/kota sonraki çalışmada yeniden denenir.
Yayın yoktur (publish_enabled=False); öneri taslağıdır, karar değildir. Sayı uydurulmaz.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request

from app import agtech_records, knowledge
from app.hafiza import Hafiza
from app.analysis_queue import Queue
from app.comparison.draft import NUMBER, forms
from app.comparison.decision import QUESTIONS

V2_KATMAN = "Yapay zekâ analiz katmanı"

KAYNAK = "yenilik_takibi"
OPENALEX = "https://api.openalex.org/works/doi:{doi}?select=title,abstract_inverted_index,publication_year"
AJAN = "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
EN_AZ_OZET = 200          # karakter; daha kısa özetten çıkarım yapılmaz
EN_COK_OZET = 6000
CUKUROVA_URUNLERI = ("pamuk", "cotton", "mısır", "maize", "corn", "buğday", "wheat", "narenciye", "citrus", "portakal",
                     "orange", "limon", "lemon", "mandalina", "yer fıstığı", "peanut", "soya", "soy", "ayçiçeği",
                     "sunflower", "domates", "tomato", "karpuz", "watermelon", "biber", "pepper", "patates", "potato",
                     "sera", "greenhouse", "sulama", "irrigation", "süt", "dairy", "sığır", "cattle", "koyun", "sheep")

SISTEM_CIKARIM = (
    "Sen tarım ve hayvancılık araştırmalarını Türkiye için değerlendiren bir analistsin. Sana bir makale başlığı ve "
    "özeti verilecek. Yalnız özette yazanı kullan; tahmin, dış bilgi ya da uydurma sayı yazma. Özette geçmeyen hiçbir "
    "sayı yazma. Cevabı yalnız JSON olarak ver:\n"
    '{"yenilik": true|false, "neden": "kısa gerekçe", "ad": "yeniliğin kısa Türkçe adı", '
    '"alan_no": 1-%d arası tam sayı (alan listesinden), "problem": "çözdüğü çiftçi sorunu ve özette yazıyorsa bu sorunun nedeni", "ilke": "nasıl çalışır", '
    '"ulke": "denendiği ülke ya da bilinmiyor", "kullanim_alani": "...", "tur_urun": "bitki ya da hayvan türü", '
    '"saha_denemesi": "saha/sera/laboratuvar; özette yazıyorsa", "kanit_duzeyi": "...", '
    '"turkiye_uygunlugu": "Türkiye ve Çukurova koşullarına uygunluk; dayanağı özetteyse", "belirsizlikler": "...", '
    '"olumsuz_sonuclar": "özette varsa", "sonuclar": [{"iddia": "...", "sayi": "özette geçen sayı", "birim": "..."}], '
    '"onceki_ile_iliski": {"durum": "yeni|destekliyor|celisiyor|tekrar", "ilgili": ["onceki_bilgi içindeki anahtar"], '
    '"aciklama": "yeni bilgi öncekilerin üstüne ne koyuyor ya da neyle çelişiyor"}}\n'
    "Yenilik: yeni bir teknoloji, yöntem, uygulama, çeşit, ürün ya da yönetim biçimi; yalnız gözlem/tanım çalışması "
    "yenilik değildir. Bir sorunun nedenini açıklayıp çözüm yolu gösteren çalışma da yeniliktir; yalnız maliyet ya da "
    "fiyat tablosu veren çalışma yenilik değildir. arastirilan_sorun verilmişse çalışmanın o soruna katkısını değerlendir; "
    "katkısı yoksa yenilik false yaz. Bilinmeyen alan için \"bilinmiyor\" yaz. Türkçe yaz.\n"
    "onceki_bilgi: sistemin hafızasındaki ilgili eski kayıtlar ve editör düzeltmeleri. Yeni bilgiyi bunlarla karşılaştır; "
    "aynı yenilik zaten kayıtlıysa durum \"tekrar\" yaz. Editör düzeltmelerine uy. Önceki bilgideki sayıları yalnız "
    "aynen aktarabilirsin.\nAlan listesi:\n%s"
)
SISTEM_ONERI = (
    "Sen Türkiye tarımı için karar destek taslağı hazırlıyorsun. Sana bir yenilik kaydı ve kaynak özeti verilecek. "
    "Altı soruyu yalnız kaynak özetine dayanarak cevapla; özette dayanağı yoksa o soruya tam olarak \"kanıt gerekli\" "
    "yaz ve hangi bilginin gerektiğini \"gerekli\" alanına yaz. Özette geçmeyen hiçbir sayı yazma. Odak: sorunun nedeni, çözümü ve denenebilir proje. Maliyet rakamı arama; maliyetin "
    "bilinmemesi öneriyi zayıflatmaz. Başarısızlık "
    "ihtimalini sayısal olasılık olarak verme. Cevabı yalnız JSON olarak ver:\n"
    '{"cevaplar": {%s}, "cukurova_pilot_onerisi": "kısa, uygulanabilir deneme önerisi ya da kanıt gerekli", '
    '"proje": {"ad": "...", "amac": "çözülecek sorun", "adimlar": ["..."], "olculecek": ["..."]}}\n'
    'Her cevap: {"cevap": "metin ya da kanıt gerekli", "gerekli": "eksik bilgi (yoksa boş)"}. Türkçe yaz.'
)


def _sayilar(metin: str) -> set[str]:
    return {f for n in NUMBER.findall(metin or "") for f in forms(n)}


def kaynaksiz_sayilar(cikti, kaynak_metin: str) -> list[str]:
    """Çıktıdaki, kaynak metinde geçmeyen sayılar (alan no ve ilgili kayıt anahtarları gibi yapı alanları hariç)."""
    izinli = _sayilar(kaynak_metin)
    bulunan: set[str] = set()

    def gez(d, anahtar=""):
        if isinstance(d, dict):
            for k, v in d.items():
                if k not in ("alan_no", "yenilik", "ilgili"):  # yapı alanları ve kayıt anahtarları sayı değildir
                    gez(v, k)
        elif isinstance(d, list):
            for v in d:
                gez(v, anahtar)
        elif isinstance(d, str):
            bulunan.update(_sayilar(d))
        elif isinstance(d, (int, float)) and not isinstance(d, bool):
            bulunan.update(forms(str(d)))

    gez(cikti)
    return sorted(bulunan - izinli)


def ozet_metni(ters_dizin) -> str:
    """OpenAlex abstract_inverted_index → düz metin."""
    if not isinstance(ters_dizin, dict):
        return ""
    yer = {}
    for kelime, konumlar in ters_dizin.items():
        for k in konumlar or []:
            yer[int(k)] = kelime
    return " ".join(yer[i] for i in sorted(yer))


def ozet_getir(doi: str, opener=None, timeout: int = 30) -> dict:
    doi = str(doi or "").strip().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise ValueError("geçersiz DOI")
    url = OPENALEX.format(doi=urllib.parse.quote(doi, safe="/:"))
    istek = urllib.request.Request(url, headers={"User-Agent": AJAN})
    with (opener or urllib.request.urlopen)(istek, timeout=timeout) as r:
        veri = json.loads(r.read().decode("utf-8"))
    return {"baslik": veri.get("title") or "", "ozet": ozet_metni(veri.get("abstract_inverted_index"))[:EN_COK_OZET],
            "yil": veri.get("publication_year")}


def _doi(e) -> str:
    return str((e["payload"] or {}).get("doi") or "").lower().removeprefix("https://doi.org/")


def adaylar(hazine_db, islenmis: set[str], en_cok: int) -> list[dict]:
    """DOI'li, henüz yenilik takibinden geçmemiş araştırma kayıtları; çiftçi sorunu için bulunanlar, sonra en yenisi."""
    out = []
    kayitlar = knowledge.latest(hazine_db, kinds=["research"])
    kayitlar.sort(key=lambda e: (bool(e["payload"].get("sorun")), str(e.get("recorded") or ""), e["key"]), reverse=True)
    gorulen = {_doi(e) for e in kayitlar if e["key"] in islenmis}
    for e in kayitlar:
        doi = _doi(e)
        if not doi or e["key"] in islenmis or doi in gorulen:
            continue
        gorulen.add(doi)
        out.append(e)
        if len(out) >= en_cok:
            break
    return out


def _json(metin: str):
    try:
        v = json.loads(metin)
    except (TypeError, ValueError):
        return None
    return v if isinstance(v, dict) else None


ONCEKI_TURLER = ("technology", "research", "recommendation_outcome", "production_cost", "market_price", "investment",
                 "institutional_gap", "gap_closure", "development")


def onceki_bilgi(hafiza: Hafiza | None, aday: dict, ozet: dict, limit: int = 6) -> dict:
    """Hafızadan ilgili eski kayıtlar ve editör düzeltmeleri (yeni bilgi bunların üstüne konur)."""
    if hafiza is None:
        return {"kayitlar": [], "editor_duzeltmeleri": []}
    p = aday.get("payload") or {}
    sorgu = " ".join([ozet.get("baslik") or p.get("title") or "", " ".join(p.get("subjects") or [])])
    kayitlar = hafiza.cagir(sorgu, ONCEKI_TURLER, limit=limit, haric=[aday["key"], f"yenilik|{aday['key']}"])
    return {"kayitlar": [{k: x[k] for k in ("anahtar", "tur_adi", "ozet", "kaynaklar")} for x in kayitlar],
            "editor_duzeltmeleri": hafiza.duzeltmeler(limit=8)}


def cikar(aday: dict, ozet: dict, rota, onceki: dict | None = None) -> dict:
    alanlar = "\n".join(f"{i}. {a}" for i, a in enumerate(agtech_records.areas(), 1))
    sistem = SISTEM_CIKARIM % (agtech_records.AREA_COUNT, alanlar)
    yuk = json.dumps({"baslik": ozet["baslik"] or aday["payload"].get("title"), "ozet": ozet["ozet"],
                      "arastirilan_sorun": aday["payload"].get("sorun") or "",
                      "onceki_bilgi": onceki or {"kayitlar": [], "editor_duzeltmeleri": []}}, ensure_ascii=False)
    sonuc = _json(rota(yuk, system=sistem, validate=lambda t: _json(t) is not None))
    if sonuc is None:
        raise RuntimeError("model JSON vermedi")
    return sonuc


def oneri_uret(kayit: dict, ozet: dict, rota, sorun: str = "") -> dict:
    alanlar = ", ".join(f'"{k}": {{"cevap": "...", "gerekli": "..."}}' for k, _ in QUESTIONS)
    sistem = SISTEM_ONERI % alanlar
    sorular = {k: s for k, s in QUESTIONS}
    yuk = json.dumps({"arastirilan_sorun": sorun, "sorular": sorular, "yenilik": kayit, "kaynak_ozeti": ozet["ozet"]}, ensure_ascii=False)
    sonuc = _json(rota(yuk, system=sistem, validate=lambda t: _json(t) is not None))
    if sonuc is None or not isinstance(sonuc.get("cevaplar"), dict):
        raise RuntimeError("model öneri JSON'u vermedi")
    cevaplar = {}
    for k, soru in QUESTIONS:  # soru atlanmaz: cevap yoksa "kanıt gerekli"
        c = sonuc["cevaplar"].get(k) or {}
        metin = str(c.get("cevap") or "").strip() or "kanıt gerekli"
        cevaplar[k] = {"soru": soru, "cevap": metin, "gerekli": str(c.get("gerekli") or "").strip()}
    p = sonuc.get("proje") if isinstance(sonuc.get("proje"), dict) else {}
    proje = {"ad": str(p.get("ad") or "")[:200], "amac": str(p.get("amac") or "")[:500],
             **{k: [str(x)[:300] for x in p.get(k) if x][:8] if isinstance(p.get(k), list) else [] for k in ("adimlar", "olculecek")}}
    return {"cevaplar": cevaplar, "proje": proje, "cukurova_pilot_onerisi": str(sonuc.get("cukurova_pilot_onerisi") or "kanıt gerekli"),
            "durum": "editör onayı bekliyor", "publish_enabled": False}


def cukurova_ilgili(cikti: dict, ozet: dict) -> bool:
    metin = " ".join(str(cikti.get(k) or "") for k in ("tur_urun", "kullanim_alani", "problem", "turkiye_uygunlugu"))
    metin = (metin + " " + ozet.get("baslik", "")).lower()
    return any(u in metin for u in CUKUROVA_URUNLERI)


def kayit_olustur(aday: dict, cikti: dict, ozet: dict) -> dict:
    """Model çıktısını teknoloji kayıt şemasından geçirir (agtech_records.technology_record)."""
    ham = {
        "name": cikti.get("ad"), "area_id": cikti.get("alan_no"), "problem": cikti.get("problem"),
        "principle": cikti.get("ilke"), "country": cikti.get("ulke"), "use_area": cikti.get("kullanim_alani"),
        "species": cikti.get("tur_urun"), "field_trial": cikti.get("saha_denemesi"),
        "evidence_level": cikti.get("kanit_duzeyi"), "turkey_fit": cikti.get("turkiye_uygunlugu"),
        "uncertainties": cikti.get("belirsizlikler"), "negative_results": cikti.get("olumsuz_sonuclar"),
        "research_date": str(ozet.get("yil") or aday["payload"].get("year") or ""),
        "claim_class": "yapay zekâ özeti (kaynak özetine bağlı)", "source_check": "özet okundu",
        "layer": "teknoloji", "sources": aday["sources"],
    }
    return agtech_records.technology_record(ham)


ILISKI_DURUMLARI = ("yeni", "destekliyor", "celisiyor", "tekrar")


def iliski(cikti: dict, onceki: dict) -> dict:
    """Modelin söylediği önceki bilgiyle ilişki; yalnız hafızadan verilen anahtarlar kabul edilir."""
    ham = cikti.get("onceki_ile_iliski") if isinstance(cikti.get("onceki_ile_iliski"), dict) else {}
    durum = str(ham.get("durum") or "").strip().lower()
    verilen = {k["anahtar"] for k in onceki.get("kayitlar", [])}
    ilgili = [str(a) for a in (ham.get("ilgili") or []) if str(a) in verilen][:6]
    return {"durum": durum if durum in ILISKI_DURUMLARI else "yeni", "ilgili": ilgili,
            "aciklama": str(ham.get("aciklama") or "")[:500], "hafizadan_bakilan": len(verilen)}


def isle(aday: dict, ozet: dict, rota, oneri: bool = True, hafiza: Hafiza | None = None) -> dict:
    """Tek aday: hafıza + çıkarım + kaynak bağı + (uygunsa) öneri. Hata fırlatırsa kuyruğa alınır."""
    onceki = onceki_bilgi(hafiza, aday, ozet)
    cikti = cikar(aday, ozet, rota, onceki)
    # Kaynak bağı: özet + hafızadan verilen kayıtların metni (onlar da kaynaklıdır)
    kaynak_metin = f"{ozet['baslik']} {ozet['ozet']} " + " ".join(k["ozet"] for k in onceki["kayitlar"])
    if not cikti.get("yenilik"):
        return {"yenilik": False, "neden": str(cikti.get("neden") or "")[:300]}
    disari = kaynaksiz_sayilar(cikti, kaynak_metin)
    if disari:
        raise ValueError(f"özette geçmeyen sayı: {', '.join(disari[:8])}")
    kayit = kayit_olustur(aday, cikti, ozet)
    sonuclar = [s for s in (cikti.get("sonuclar") or []) if isinstance(s, dict)][:10]
    sonuc = {"yenilik": True, "kayit": kayit, "sonuclar": sonuclar, "cukurova": cukurova_ilgili(cikti, ozet),
             "iliski": iliski(cikti, onceki)}
    if sonuc["iliski"]["durum"] == "tekrar" and sonuc["iliski"]["ilgili"]:
        sonuc["cukurova"] = False  # aynı yenilik zaten kayıtlı: yeni öneri üretilmez, ilişki yazılır
    tekrar = sonuc["iliski"]["durum"] == "tekrar" and sonuc["iliski"]["ilgili"]
    sorun = str(aday["payload"].get("sorun") or "")
    if oneri and (sonuc["cukurova"] or (sorun and not tekrar)):
        o = oneri_uret(kayit, ozet, rota, sorun)
        disari = kaynaksiz_sayilar(o, kaynak_metin)
        if disari:
            raise ValueError(f"öneride özette geçmeyen sayı: {', '.join(disari[:8])}")
        sonuc["oneri"] = o
    return sonuc


def hazine_kaydi(aday: dict, sonuc: dict) -> dict:
    k = sonuc["kayit"]
    payload = {"name": k["name"], "description": k["problem"], "countries": [k["country"]],
               "stage": "TRL bilinmiyor" if k["trl"] == agtech_records.UNKNOWN else f"TRL {k['trl']}",
               "record": k, "sonuclar": sonuc["sonuclar"], "kaynak_arastirma": aday["key"],
               "cukurova_ilgisi": sonuc["cukurova"], "sorun": str(aday["payload"].get("sorun") or ""), "onceki_ile_iliski": sonuc.get("iliski") or {}}
    if sonuc.get("oneri"):
        payload["oneri_taslagi"] = sonuc["oneri"]
    return knowledge.entry("technology", f"yenilik|{aday['key']}", payload, aday["sources"], KAYNAK)


def calistir(out, hazine_db, kuyruk_db=None, en_cok=30, butce_s=600, rota=None, opener=None, gun=None):
    """Bir çalışma. Bütçe dolunca kalan adaylar sonraki çalışmaya kalır."""
    from app import model_router
    rota = rota or model_router.route
    kuyruk = Queue.load(kuyruk_db) if kuyruk_db else Queue()
    islenmis = {t["subject"] for t in kuyruk.tasks.values() if t.get("kind") == "yenilik" and t.get("status") in ("done", "needs_editor")}
    secilen = adaylar(hazine_db, islenmis, en_cok)
    hafiza = Hafiza.ac(hazine_db) if secilen else None  # bir kez kurulur (~1 sn), her adayda çağrılır
    basla, kayitlar, rapor = time.monotonic(), [], {"aday": len(secilen), "yenilik": 0, "yenilik_degil": 0, "oneri": 0,
                                                     "ozet_yok": 0, "hata": 0, "bekleyen": 0, "sure_doldu": 0}
    for aday in secilen:
        if time.monotonic() - basla > butce_s:
            rapor["sure_doldu"] += 1
            continue
        try:
            ozet = ozet_getir(aday["payload"]["doi"], opener=opener)
        except Exception as e:  # ağ/OpenAlex: sonraki çalışmada yeniden denenir (kuyruğa girmez)
            rapor["hata"] += 1
            print(f"::warning::yenilik_takibi özet alınamadı {aday['key']}: {type(e).__name__}")
            continue
        girdi = hashlib.sha256(ozet["ozet"].encode("utf-8")).hexdigest()[:20]
        if len(ozet["ozet"]) < EN_AZ_OZET:
            kuyruk.done("yenilik", aday["key"], girdi, {"yenilik": False, "neden": "özet yok ya da çok kısa"})
            rapor["ozet_yok"] += 1
            continue
        if kuyruk.blocked("yenilik", aday["key"], girdi) or kuyruk.cooling("yenilik", aday["key"], girdi) is not None:
            rapor["bekleyen"] += 1
            continue
        try:
            sonuc = isle(aday, ozet, rota, hafiza=hafiza)
        except ValueError as e:  # kaynak bağı ya da şema: kalite hatası
            kuyruk.fail("yenilik", aday["key"], girdi, str(e)[:300], error_kind="quality")
            rapor["hata"] += 1
            continue
        except RuntimeError as e:  # sağlayıcı/kota
            if kuyruk.fail("yenilik", aday["key"], girdi, str(e)[:300], error_kind="ai") is None:
                rapor["bekleyen"] += 1
                break  # sağlayıcı tanımlı değil: bu çalışmada model yok
            rapor["hata"] += 1
            continue
        kuyruk.done("yenilik", aday["key"], girdi, sonuc)
        if sonuc["yenilik"]:
            kayitlar.append(hazine_kaydi(aday, sonuc))
            rapor["yenilik"] += 1
            rapor["oneri"] += 1 if sonuc.get("oneri") else 0
            rapor.setdefault("iliski", {}).setdefault(sonuc["iliski"]["durum"], 0)
            rapor["iliski"][sonuc["iliski"]["durum"]] += 1
        else:
            rapor["yenilik_degil"] += 1
    if kayitlar:
        knowledge.store(hazine_db, kayitlar, (gun or date.today()).isoformat())
    if kuyruk_db:
        kuyruk.save()
    rapor.update({"publish_enabled": False, "ornekler": [{"ad": e["payload"]["name"], "kaynak": e["sources"][:1],
                                                          "oneri": bool(e["payload"].get("oneri_taslagi"))}
                                                         for e in kayitlar[:10]]})
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "yenilik-takibi.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    return rapor


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--knowledge", required=True)
    ap.add_argument("--queue")
    ap.add_argument("--en-cok", type=int, default=30)
    ap.add_argument("--butce-sn", type=int, default=600)
    a = ap.parse_args(argv)
    rapor = calistir(a.out, a.knowledge, a.queue, a.en_cok, a.butce_sn)
    print(json.dumps({k: v for k, v in rapor.items() if k != "ornekler"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
