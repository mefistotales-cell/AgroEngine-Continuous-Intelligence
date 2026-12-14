"""Araştırma ders kaydı — bütün araştırma motorlarının ortak kuralları.

`config/arastirma_dersleri.json` hata defteridir: her ders bir çalışmada görülen hatadan çıkar. Yalnız `durum: etkin`
dersler uygulanır; `aday` dersler editör onayı bekler, `emekli` dersler uygulanmaz. Bu modül ağ ya da dosya yazımı yapmaz.

Kullanan motorlar: app.cozum_kesfi (ortak dışlama, D01), app.comparison.science (başlıkta ortak dışlama),
app.comparison.science_fulltext (alıntıda e-posta maskesi), scripts/global_cozumler20.py (dışlama, arka plan, D08 cümle
sınıfı, e-posta maskesi). D08 bulgu tanımı yalnız global_cozumler20'de: öğrenme sınavı 50'de yeni konularda doğru
bulguları eledi, başka motora bağlanmadı.

Kural türleri:
- dislama            : yayın başlık+özetinde terim geçerse konu dışıdır (`gorev` verilirse yalnız o göreve).
- arka_plan_kalibi   : cümle bulgu değil arka plan bilgisidir (dünya nüfusu, pazar büyüklüğü...).
- bulgu_tanimi (D08) : bulgu = sayı + karşılaştırma + birim; birimsiz sayı "zayıf bulgu".
Diğer türler (istemci, zamanlama, tam metin önceliği...) ilgili motorun kodunda uygulanır; burada yalnız listelenir.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

V2_KATMAN = "Veri temizleme ve doğrulama"
YOL = Path(__file__).resolve().parents[1] / "config" / "arastirma_dersleri.json"

KARSILASTIRMA = re.compile(r"compared|than\b|control|versus|\bvs\.?|relative to|untreated|baseline|kontrol|göre|karşı|"
                           r"gegenüber|im vergleich|kontroll|par rapport|témoin|comparad|respecto|em relação|testemunha|对照|比", re.I)
ARKA_PLAN = re.compile(r"\b(worldwide|globally|global(ly)? |world'?s|by 20[3-9]0|projected|population (growth|will)|"
                       r"since (19|20)\d\d|accounts? for|(?:is|are) responsible for|market|billion|million (people|tonnes|ha)|"
                       r"dünya genelinde|küresel|dünyada|mondial|mundial|weltweit|is estimated|estimated to)\b", re.I)
SIFIR = re.compile(r"\b(no significant|not significant\w*|did not (affect|differ|change|improve|increase|reduce|prevent)|"
                   r"no (effect|difference|benefit)|non-?significant|unaffected|failed to|ineffective|not effective|"
                   r"anlamlı (bir )?(fark|etki) (bulunmadı|yok|görülmedi)|etkisiz|sin efecto|sin diferencias|sem efeito|"
                   r"keine signifikant|pas d'effet|aucun effet)\b", re.I)
# Birim tanıma (14 Aralık 2026, benchmark-100 görev 26): Unicode eksi (−, –, ⁻), önde yüzde (%12,5), ppb ve µg.
BIRIM = re.compile(r"%\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s*(?:%|°C|℃|t\s?ha[-−–⁻ ]?1|t/ha|kg\s?ha[-−–⁻ ]?1|kg/ha|kg/da|mg\s?(?:kg|L|l)[-−–⁻ ]?1|mg/(?:kg|L|l)|"
                   r"g\s?(?:kg|d|L)[-−–⁻ ]?1|g/(?:d|day|kg|L)|dS\s?m[-−–⁻ ]?1|dS/m|mm\b|m3|m³|L\b|kWh|kg\b|days?\b|d\b|h\b|"
                   r"cows|animals|plants|plots|farms|trees|calves|ha\b|da\b|ppm|ppb|µg|μg|μmol|µmol|cells/mL|×\s?10)", re.I)
# Nicel değişim (aşırı filtreleme düzeltmesi, 14 Aralık 2026): "yields increased by 50%", "enhanced shoot weight by 11%",
# "%42 tasarruf", "reduced N input by up to 49.6%" karşılaştırma sözcüğü olmadan da karşılaştırmalı sonuçtur (sınav 100:
# 12 gerçek bulgunun 6'sı yalnız bu yüzden kaçırılıyordu).
DEGISIM = re.compile(r"(?:increas|decreas|reduc|enhanc|improv|rais|lower|boost|declin|drop|gain|sav|cut|aument|disminu|reduj|"
                     r"reduz|diminu|augment|erhöh|verringer|senk|art(?:ır|ar|tı)|azal|düş)\w*\b[^.;]{0,80}?\b(?:by|en|em|de|um|of|"
                     r"de hasta|até|up to)\s*(?:up to\s*|about\s*|around\s*|~\s*)?[−-]?\d|"
                     r"\d+(?:[.,]\d+)?\s*%\s*(?:higher|lower|more|less|greater|increase|decrease|reduction|gain|saving|improvement|"
                     r"daha|artış|azalma|tasarruf|más|menos|maior|menor|mehr|weniger|plus|moins)|"
                     r"(?:ahorro|economia|economía|tasarruf|saving)\w*\s+(?:\w+\s+){0,6}?(?:del?|of|da|do)?\s*\d+(?:[.,]\d+)?\s*%|"
                     r"(?:%\s?\d+(?:[.,]\d+)?|\d+(?:[.,]\d+)?\s*%)\s*(?:oranında\s*|kadar\s*)?(?:art|azal|düş|yüksel|geril)\w*|"
                     r"significantly (?:higher|lower|greater|increased|decreased|reduced|enhanced|improved|differ\w*)|"
                     r"diferen\w+ significativ\w+|signifikant (?:höher|niedriger)|anlamlı (?:düzeyde|şekilde) (?:art|azal|yüksek|düşük)", re.I)
# Ders kaydı öncesi en dar arka plan kalıbı (ölçümde karşılaştırma tabanı olarak kullanılır).
TEMEL_ARKA_PLAN = r"\b(worldwide|globally|by 20[3-9]0|population (?:growth|will))"
EPOSTA = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b")


def kucuk(m):
    return (m or "").replace("İ", "i").replace("I", "ı").lower()


def kisisel_temizle(metin):
    """Yazar e-postası gibi kişisel verileri maskeler ("mAP@0.5" gibi ölçüler e-posta sayılmaz)."""
    return EPOSTA.sub("[e-posta silindi]", metin) if metin else metin


def desen(terimler):
    """Sözcük başında eşleşme (CJK için alt dize). Sonunda boşluk olan terim ("hasta ") tam sözcüktür:
    "hastalık" ile eşleşmez (ders D11)."""
    lat, cjk = [], []
    for t in terimler:
        if not t or not t.strip():
            continue
        if re.search(r"[a-zçğıöşüéèáíóúãõâêôàäß]", t.lower()):
            x = re.escape(t.strip().lower())
            lat.append(x + r"(?![^\W\d_])" if t.endswith(" ") else x)
        else:
            cjk.append(re.escape(t.strip()))
    parca = []
    if lat:
        parca.append(r"(?<![^\W\d_])(?:" + "|".join(lat) + ")")
    if cjk:
        parca.append("(?:" + "|".join(cjk) + ")")
    return re.compile("|".join(parca), re.I) if parca else None


def yukle(path=YOL):
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8"))["dersler"] if p.exists() else []


def etkin(path=YOL):
    return [d for d in yukle(path) if d.get("durum") == "etkin"]


@lru_cache(maxsize=8)
def _etkin_onbellek(path):
    return tuple(json.dumps(d, sort_keys=True) for d in etkin(path))


def _dersler(path=YOL):
    return [json.loads(x) for x in _etkin_onbellek(str(path))]


def dislama_terimleri(gorev=None, path=YOL):
    """Ortak dışlama terimleri; `gorev` verilirse o göreve özel terimler de eklenir."""
    out = set()
    for d in _dersler(path):
        k = d.get("kural") or {}
        if k.get("tur") == "dislama" and (not k.get("gorev") or k.get("gorev") == gorev):
            out |= set(k.get("terimler") or [])
    return sorted(out)


def dislama_eslesmesi(metin, gorev=None, ek=(), path=YOL):
    """Konu dışı terim (yoksa None)."""
    d = desen(list(dislama_terimleri(gorev, path)) + list(ek))
    m = d.search(kucuk(metin)) if d else None
    return m.group(0).strip() if m else None


def arka_plan_deseni(path=YOL):
    kal = [x for d in _dersler(path) if (d.get("kural") or {}).get("tur") == "arka_plan_kalibi" for x in d["kural"]["kaliplar"]]
    return re.compile(ARKA_PLAN.pattern + ("|" + "|".join(re.escape(x) for x in kal) if kal else ""), re.I)


def birim_sarti(path=YOL):
    return any((d.get("kural") or {}).get("tur") == "bulgu_tanimi" for d in _dersler(path))


def cumle_ilgisi_devralinir(path=YOL):
    """D10 etkinse: yayın düzeyi ilgi denetimini geçen yayının özet cümlesi, görev terimi içermese de soruyla ilişkili sayılır."""
    return any((d.get("kural") or {}).get("tur") == "cumle_baglami" for d in _dersler(path))


def gorev_ust_sn(path=YOL):
    """Etkin zamanlama derslerinin görev başına üst süresi (D06); yoksa None."""
    ust = [d["kural"]["gorev_basina_ust_sn"] for d in _dersler(path)
           if (d.get("kural") or {}).get("tur") == "zamanlama" and d["kural"].get("gorev_basina_ust_sn")]
    return min(ust) if ust else None


def karsilastirmali(c):
    """Karşılaştırma sözcüğü ya da nicel değişim ("increased by 12%") içeren cümle."""
    return bool(KARSILASTIRMA.search(c) or DEGISIM.search(c))


def etkisiz(c):
    """Etkisizlik cümlesi. Nicel bir değişim bildiren cümledeki ikincil "verime anlamlı etkisi yok" kaydı cümleyi
    etkisiz yapmaz: "VR-N reduced N input by 49.6% ... with no significant impact on yield" bir bulgudur."""
    return bool(SIFIR.search(c)) and not DEGISIM.search(c)


def cumle_sinifi(c, ilgi_desen=None, path=YOL):
    """etkisiz/başarısız · arka plan · soruyla ilişkisiz (ilgi deseni verilirse) · bulgu · zayıf bulgu · nitel."""
    if etkisiz(c):
        return "etkisiz/başarısız"
    if arka_plan_deseni(path).search(c):
        return "arka plan"
    if ilgi_desen is not None and not ilgi_desen.search(kucuk(c)):
        return "soruyla ilişkisiz"
    from app import cozum_kesfi as ck
    sayi = ck.SAYI.search(ck.ATIF_NO.sub(" ", c))
    if sayi and karsilastirmali(c) and (BIRIM.search(c) or not birim_sarti(path)):
        return "bulgu"
    return "zayıf bulgu" if sayi else "nitel"


def dersleri_uygula(cfg, ders_listesi=None):
    """Görev ayarına etkin dışlama derslerini ekler (ortak ya da göreve özel); uygulanan ders kimliklerini yazar."""
    uygulanan = []
    for d in etkin() if ders_listesi is None else ders_listesi:
        k = d.get("kural") or {}
        if k.get("tur") == "zamanlama" and k.get("gorev_basina_ust_sn"):
            cfg["gorev_ust_sn"] = min(k["gorev_basina_ust_sn"], cfg.get("gorev_ust_sn") or k["gorev_basina_ust_sn"])
            uygulanan.append(d["id"])
            continue
        if k.get("tur") != "dislama":
            if k.get("tur") in ("arka_plan_kalibi", "bulgu_tanimi"):
                uygulanan.append(d["id"])
            continue
        if k.get("gorev"):
            for g in cfg.get("gorevler") or []:
                if g["no"] == k["gorev"]:
                    g["dislama"] = sorted(set(g.get("dislama") or []) | set(k["terimler"]))
        else:
            cfg["ortak_dislama"] = sorted(set(cfg.get("ortak_dislama") or []) | set(k["terimler"]))
        uygulanan.append(d["id"])
    cfg["uygulanan_dersler"] = uygulanan
    return cfg
