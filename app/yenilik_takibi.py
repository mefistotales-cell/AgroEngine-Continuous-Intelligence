"""Yenilik takibi: bilgi hazinesindeki araştırmalardan yenilik (teknoloji/uygulama) kaydı.

Darboğaz (21 Aralık 2026 ölçümü): hazinede 20 bin haber ve araştırma var ama 40 teknoloji kaydı, 9 taslak ve 1 fizibilite
çıkmış. Nedenleri: (1) araştırma kayıtları yalnız künyedir ("bulgu metni okunmadı"), işlenecek metin yoktur; (2) taslak
üretimi editörün önceden incelediği alıntıları ister, insan hattın başında durur. Bu modül sırayı çevirir: metni kendisi
getirir, yapay zekâ çıkarımı yapar, insan denetimi sona (panelin doğrulama ve onay aşamalarına) kalır.

Akış (her çalışmada, bütçe içinde):
  1. Aday: hazinede DOI'li, henüz işlenmemiş araştırma kayıtları (en yenisi önce).
  2. Metin: makale özeti OpenAlex'ten (ücretsiz, açık; tam metne erişilmez, ücretli içerik okunmaz).
  3. Çıkarım (model_router: bütçe, günlük sınır, sağlayıcı geçişi): bu bir yenilik mi; öyleyse yapılandırılmış kayıt.
  4. Kaynak bağı: çıktıdaki HER sayı özette geçmelidir; geçmeyen çıktı reddedilir (kalite hatası, kuyrukta bekler).
  5. Hazineye `technology` kaydı (origin=yenilik_takibi): ne işe yaradığı, hangi soruna çözüm getirebileceği, nasıl uygulandığı.
     Türkçe araştırma yazısını bu kayıttan yazı masası yazar (app/yazi_masasi.py).

Kuyruk (app.analysis_queue): aynı özet için model ikinci kez çağrılmaz; hata/kota sonraki çalışmada yeniden denenir.
Hazinesinde `yenilik|<araştırma>` kaydı duruyorsa aday yeniden işlenmez; içerik değişmediyse yeni sürüm yazılmaz.
Yayın yoktur (publish_enabled=False). Sayı uydurulmaz.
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

from app import agtech_records, ai_kopru, knowledge
from app.hafiza import Hafiza
from app.analysis_queue import Queue
from app.comparison.draft import NUMBER, forms

V2_KATMAN = "Yapay zekâ analiz katmanı"

KAYNAK = "yenilik_takibi"
OPENALEX = "https://api.openalex.org/works/doi:{doi}?select=title,abstract_inverted_index,publication_year,is_retracted,authorships,primary_location"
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
    '"fayda": "çiftçiye ve üretime faydası", "cozdugu_sorunlar": ["bu yöntemin çözüm getirebileceği çiftçi sorunu"], '
    '"nasil_uygulanir": "özette yazan uygulama biçimi, zamanı ve koşulu", '
    '"turkiye_uygunlugu": "Türkiye\'nin hangi bölgelerinde, hangi ürün, koşul ve işletmede işe yarayabileceği; olasılık kipiyle '
    '(-abilir, -ebilir). Bilgi eksikliğinden söz etme", "belirsizlikler": "...", '
    '"arama": "aynı yöntemin başka yerlerdeki sonuçlarını bulmak için İngilizce 3-7 anahtar sözcük", '
    '"olumsuz_sonuclar": "özette varsa", "sonuclar": [{"iddia": "...", "sayi": "özette geçen sayı", "birim": "..."}], '
    '"onceki_ile_iliski": {"durum": "yeni|destekliyor|celisiyor|tekrar", "ilgili": ["onceki_bilgi içindeki anahtar"], '
    '"aciklama": "yeni bilgi öncekilerin üstüne ne koyuyor ya da neyle çelişiyor"}}\n'
    "Yenilik: yeni bir teknoloji, yöntem, uygulama, çeşit, ürün ya da yönetim biçimi; yalnız gözlem/tanım çalışması "
    "yenilik değildir. Bir sorunun nedenini açıklayıp çözüm yolu gösteren çalışma da yeniliktir; yalnız maliyet ya da "
    "fiyat tablosu veren çalışma yenilik değildir. arastirilan_sorun verilmişse çalışmanın o soruna katkısını değerlendir; "
    "katkısı yoksa yenilik false yaz. Bilinmeyen alan için \"bilinmiyor\" yaz. Türkçe yaz.\n"
    "onceki_bilgi: sistemin hafızasındaki ilgili eski kayıtlar ve editör düzeltmeleri. Yeni bilgiyi bunlarla karşılaştır; "
    "aynı yenilik zaten kayıtlıysa durum \"tekrar\" yaz. Editör düzeltmelerine uy. Önceki bilgideki sayıları yalnız "
    "aynen aktarabilirsin. duzeltmeler verilmişse onceki_cevap metnini bunlara göre düzelt.\nAlan listesi:\n%s"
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
                if k not in ("alan_no", "yenilik", "ilgili", "arama"):  # yapı alanları, kayıt anahtarları ve arama sözcükleri sayı iddiası değildir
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


class YayinGeriCekildi(ValueError):
    """Geri çekilen yayından bilgi üretilmez; yeniden denenmez."""


def ozet_getir(doi: str, opener=None, timeout: int = 30) -> dict:
    doi = str(doi or "").strip().removeprefix("https://doi.org/").removeprefix("http://doi.org/")
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        raise ValueError("geçersiz DOI")
    url = OPENALEX.format(doi=urllib.parse.quote(doi, safe="/:"))
    istek = urllib.request.Request(url, headers={"User-Agent": AJAN})
    with (opener or urllib.request.urlopen)(istek, timeout=timeout) as r:
        veri = json.loads(r.read().decode("utf-8"))
    if veri.get("is_retracted"):
        raise YayinGeriCekildi("yayın geri çekilmiş")
    kurum = [k for y in veri.get("authorships") or [] for k in y.get("institutions") or []]
    return {"baslik": veri.get("title") or "", "ozet": ozet_metni(veri.get("abstract_inverted_index"))[:EN_COK_OZET],
            "yil": veri.get("publication_year"), "dergi": ((veri.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
            "kurumlar": ", ".join(list(dict.fromkeys(k["display_name"] for k in kurum if k.get("display_name")))[:3]),
            "ulkeler": ", ".join(sorted({k["country_code"] for k in kurum if k.get("country_code")}))}


def _doi(e) -> str:
    return str((e["payload"] or {}).get("doi") or "").lower().removeprefix("https://doi.org/")


def yazilmis_arastirmalar(hazine_db) -> set[str]:
    """Hazinesinde yenilik kaydı duran araştırma anahtarları. Kuyruk unutulsa da aynı kayıt yeniden yazılmaz."""
    return {e["key"].removeprefix("yenilik|") for e in knowledge.latest(hazine_db, kinds=["technology"], include_withdrawn=True)
            if str(e["key"]).startswith("yenilik|")}


def _kanon_payload(payload) -> dict:
    """Yazım farkı yeni sürüm sayılmaz: boş sorun None ile '' aynıdır."""
    p = dict(payload or {})
    if p.get("sorun") in (None, ""):
        p["sorun"] = ""
    return p


def degismeyenleri_ayikla(hazine_db, kayitlar: list[dict]) -> list[dict]:
    """Son sürümle aynı içerik yeniden yazılmaz; gerçek alan değişince yeni sürüm kalır."""
    if not kayitlar:
        return []
    mevcut = {e["key"]: e for e in knowledge.latest(hazine_db, kinds=["technology"], include_withdrawn=True)}
    out = []
    for e in kayitlar:
        eski = mevcut.get(e["key"])
        if eski and _kanon_payload(eski.get("payload")) == _kanon_payload(e.get("payload")) and sorted(eski.get("sources") or []) == sorted(e.get("sources") or []):
            continue
        out.append(e)
    return out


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


def cikar(aday: dict, ozet: dict, rota, onceki: dict | None = None, duzeltme: dict | None = None) -> dict:
    alanlar = "\n".join(f"{i}. {a}" for i, a in enumerate(agtech_records.areas(), 1))
    sistem = SISTEM_CIKARIM % (agtech_records.AREA_COUNT, alanlar)
    yuk = json.dumps({"baslik": ozet["baslik"] or aday["payload"].get("title"), "ozet": ozet["ozet"],
                      "arastirilan_sorun": aday["payload"].get("sorun") or "",
                      "onceki_bilgi": onceki or {"kayitlar": [], "editor_duzeltmeleri": []}, **(duzeltme or {})}, ensure_ascii=False)
    sonuc = _json(rota(yuk, system=sistem, validate=lambda t: _json(t) is not None))
    if sonuc is None:
        raise RuntimeError("model JSON vermedi")
    return sonuc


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


def _denetle(aday: dict, cikti: dict, ozet: dict, kaynak_metin: str) -> dict | None:
    """Teknoloji kaydı; yenilik değilse None. Kaynakta geçmeyen sayı ya da şemaya uymayan kayıt ValueError."""
    if not cikti.get("yenilik"):
        return None
    disari = kaynaksiz_sayilar(cikti, kaynak_metin)
    if disari:
        raise ValueError(f"özette geçmeyen sayı: {', '.join(disari[:8])}")
    return kayit_olustur(aday, cikti, ozet)


def isle(aday: dict, ozet: dict, rota, hafiza: Hafiza | None = None, onceki: dict | None = None) -> dict:
    """Tek aday: hafıza + çıkarım + kaynak bağı. Hata fırlatırsa kuyruğa alınır. onceki verilmişse hafızaya yeniden bakılmaz."""
    onceki = onceki_bilgi(hafiza, aday, ozet) if onceki is None else onceki
    # Kaynak bağı: özet + hafızadan verilen kayıtların metni (onlar da kaynaklıdır)
    kaynak_metin = f"{ozet['baslik']} {ozet['ozet']} " + " ".join(k["ozet"] for k in onceki["kayitlar"])
    duzeltme = None
    for son in (False, True):  # geri çevrilen cevap nedeniyle birlikte bir kez düzelttirilir
        cikti = cikar(aday, ozet, rota, onceki, duzeltme)
        try:
            kayit = _denetle(aday, cikti, ozet, kaynak_metin)
        except ValueError as h:
            ai_kopru.bildir(rota, False, [str(h)])
            if son:
                raise
            duzeltme = {"onceki_cevap": cikti, "duzeltmeler": [str(h)]}
        else:
            ai_kopru.bildir(rota, True)
            break
    if kayit is None:
        return {"yenilik": False, "neden": str(cikti.get("neden") or "")[:300]}
    sonuclar = [s for s in (cikti.get("sonuclar") or []) if isinstance(s, dict)][:10]
    sorunlar = cikti.get("cozdugu_sorunlar") if isinstance(cikti.get("cozdugu_sorunlar"), list) else []
    sonuc = {"yenilik": True, "kayit": kayit, "sonuclar": sonuclar, "cukurova": cukurova_ilgili(cikti, ozet),
             "iliski": iliski(cikti, onceki), "fayda": str(cikti.get("fayda") or "")[:800], "nasil_uygulanir": str(cikti.get("nasil_uygulanir") or "")[:800],
             "cozdugu_sorunlar": [str(x)[:200] for x in sorunlar if x][:5], "arama": " ".join(str(cikti.get("arama") or "").split()[:8])}
    if sonuc["iliski"]["durum"] == "tekrar" and sonuc["iliski"]["ilgili"]:
        sonuc["cukurova"] = False  # aynı yenilik zaten kayıtlı: ilişki yazılır
    return sonuc


def hazine_kaydi(aday: dict, sonuc: dict) -> dict:
    k = sonuc["kayit"]
    payload = {"name": k["name"], "description": k["problem"], "countries": [k["country"]],
               "stage": "TRL bilinmiyor" if k["trl"] == agtech_records.UNKNOWN else f"TRL {k['trl']}",
               "record": k, "sonuclar": sonuc["sonuclar"], "kaynak_arastirma": aday["key"],
               "cukurova_ilgisi": sonuc["cukurova"], "sorun": str(aday["payload"].get("sorun") or ""), "onceki_ile_iliski": sonuc.get("iliski") or {},
               **{a: sonuc[a] for a in ("fayda", "nasil_uygulanir", "cozdugu_sorunlar", "arama") if sonuc.get(a)}}
    return knowledge.entry("technology", f"yenilik|{aday['key']}", payload, aday["sources"], KAYNAK)


def calistir(out, hazine_db, kuyruk_db=None, en_cok=30, butce_s=600, rota=None, opener=None, gun=None, isci=1):
    """Bir çalışma. Bütçe dolunca kalan adaylar sonraki çalışmaya kalır. isci: aynı anda değerlendirilen aday.

    Özet, hafıza ve kuyruk tek iş parçacığında okunur ve yazılır; aynı anda çalışan yalnız yapay zekâ çağrısıdır."""
    rota = ai_kopru.ac("yenilik_takibi", rota)
    kuyruk = Queue.load(kuyruk_db) if kuyruk_db else Queue()
    islenmis = {t["subject"] for t in kuyruk.tasks.values() if t.get("kind") == "yenilik" and t.get("status") in ("done", "needs_editor")}
    islenmis |= yazilmis_arastirmalar(hazine_db)
    secilen = adaylar(hazine_db, islenmis, en_cok)
    hafiza = Hafiza.ac(hazine_db) if secilen else None  # bir kez kurulur (~1 sn), her adayda çağrılır
    basla, kayitlar, rapor = time.monotonic(), [], {"aday": len(secilen), "yenilik": 0, "yenilik_degil": 0,
                                                     "ozet_yok": 0, "hata": 0, "bekleyen": 0, "sure_doldu": 0}
    dur, beklenmedik, ust_uste = False, None, 0

    def hazir():
        for aday in secilen:
            if dur:
                return  # sağlayıcı tanımlı değil ya da kesintide: kalan adaylara dokunulmaz
            if time.monotonic() - basla > butce_s:
                rapor["sure_doldu"] += 1
                continue
            try:
                ozet = ozet_getir(aday["payload"]["doi"], opener=opener)
            except YayinGeriCekildi as e:
                kuyruk.done("yenilik", aday["key"], "geri-cekildi", {"yenilik": False, "neden": str(e)})
                rapor["yenilik_degil"] += 1
                continue
            except Exception as e:  # ağ/OpenAlex: sonraki çalışmada yeniden denenir (kuyruğa girmez)
                rapor["hata"] += 1
                print(f"::warning::yenilik_takibi özet alınamadı {aday['key']}: {type(e).__name__}")
                continue
            girdi = hashlib.sha256(ozet["ozet"].encode("utf-8")).hexdigest()[:20]
            if len(ozet["ozet"]) < EN_AZ_OZET:
                kuyruk.done("yenilik", aday["key"], girdi, {"yenilik": False, "neden": "özet yok ya da çok kısa"})
                rapor["ozet_yok"] += 1
                continue
            if kuyruk.blocked("yenilik", aday["key"], girdi) or kuyruk.cooling("yenilik", aday["key"], girdi) is not None or not rota.yeter():
                rapor["bekleyen"] += 1
                continue
            yield aday, girdi, ozet, onceki_bilgi(hafiza, aday, ozet)

    def degerlendir(is_):
        aday, _, ozet, onceki = is_
        return isle(aday, ozet, rota.kopya() if isci > 1 else rota, onceki=onceki)

    for (aday, girdi, _, _), sonuc, h in ai_kopru.es_zamanli(hazir(), degerlendir, isci):
        ust_uste = ust_uste + 1 if isinstance(h, RuntimeError) else 0
        dur = dur or ust_uste >= ai_kopru.KESINTI
        if isinstance(h, ValueError):  # kaynak bağı ya da şema: kalite hatası
            kuyruk.fail("yenilik", aday["key"], girdi, str(h)[:300], error_kind="quality")
            rapor["hata"] += 1
        elif isinstance(h, RuntimeError):  # sağlayıcı/kota
            if kuyruk.fail("yenilik", aday["key"], girdi, str(h)[:300], error_kind="ai") is None:
                rapor["bekleyen"] += 1
                dur = True
            else:
                rapor["hata"] += 1
        elif h:  # beklenmedik hata yalnız bu adayı durdurur; ötekilerin sonucu kaybolmaz
            print(f"::warning::yenilik_takibi {aday['key']}: {type(h).__name__}: {str(h)[:200]}")
            kuyruk.fail("yenilik", aday["key"], girdi, f"{type(h).__name__}: {h}"[:300], error_kind="network")
            rapor["hata"], beklenmedik = rapor["hata"] + 1, h
        else:
            kuyruk.done("yenilik", aday["key"], girdi, sonuc)
            if sonuc["yenilik"]:
                kayitlar.append(hazine_kaydi(aday, sonuc))
                rapor["yenilik"] += 1
                rapor.setdefault("iliski", {}).setdefault(sonuc["iliski"]["durum"], 0)
                rapor["iliski"][sonuc["iliski"]["durum"]] += 1
            else:
                rapor["yenilik_degil"] += 1
    kayitlar = degismeyenleri_ayikla(hazine_db, kayitlar)
    if kayitlar:
        knowledge.store(hazine_db, kayitlar, (gun or date.today()).isoformat())
    if kuyruk_db:
        kuyruk.save()
    rapor.update({"publish_enabled": False, "ornekler": [{"ad": e["payload"]["name"], "kaynak": e["sources"][:1]} for e in kayitlar[:10]]})
    if out:
        Path(out).mkdir(parents=True, exist_ok=True)
        (Path(out) / "yenilik-takibi.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=2), encoding="utf-8")
    if beklenmedik and not (rapor["yenilik"] or rapor["yenilik_degil"]):
        raise beklenmedik  # hiç aday değerlendirilemediyse arıza geneldir: adım başarısız görünür
    return rapor


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out")
    ap.add_argument("--knowledge", required=True)
    ap.add_argument("--queue")
    ap.add_argument("--en-cok", type=int, default=30)
    ap.add_argument("--butce-sn", type=int, default=600)
    ap.add_argument("--isci", type=int, default=1, help="aynı anda değerlendirilen aday")
    a = ap.parse_args(argv)
    rapor = calistir(a.out, a.knowledge, a.queue, a.en_cok, a.butce_sn, isci=a.isci)
    print(json.dumps({k: v for k, v in rapor.items() if k != "ornekler"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
