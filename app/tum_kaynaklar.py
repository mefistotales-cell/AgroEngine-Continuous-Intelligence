"""Birleşik tüm tarım kaynakları tarama, sıkı veri sınırı ve öğrenme hattı köprüsü.

Kurallar:
  1. Maliyetlendirme (cost_*, maliyet, gelir-gider, fiyat listesi) kaynakları hariç tutulur.
  2. Giren her kayıt alan adı beyaz listesi, tarımsal konu kapsamı ve sıfır PII sınırından geçer.
  3. Çekilemeyen her kaynak app/alt_sistem_onarim.py üzerinden teşhis edilir; Seviye-1/2 güvenli
     onarım uygulanır, kalanlar Seviye-3 onarım kuyruğuna (onarim_kuyrugu) yazılır.
  4. Doğrulanan kayıtlar ve kaynak güvenilirlik ölçümleri app/knowledge.py öğrenme hattına
     (development + source_reliability) doğrudan aktarılır.
  5. publish_enabled=false; dışa yayın, veri silme veya sır değişikliği yoktur.
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

from app import alt_sistem_onarim as aso
from app import knowledge
from app.category_map import is_agricultural

V2_KATMAN = "Veri toplama"

ROOT = Path(__file__).resolve().parents[1]
GLOBAL_SOURCES_DOSYASI = ROOT / "config" / "global_sources.json"

_MALIYET_KALIP = re.compile(r"\b(cost_|maliyet|gelir[- ]?gider|kârlılık|karlilik|fiyat listesi)\b", re.I)

_GIZLI_KALIP = re.compile(
    r"(?i)(?:api[_-]?key=|bearer\s+[A-Za-z0-9._\-]{8,}|password=|secret=|token=[A-Za-z0-9._\-]{8,})"
)

IZINLI_KONULAR = frozenset({
    "crops", "livestock", "feed", "inputs", "finance", "market",
    "machinery", "technology", "production", "consumption",
    "trade", "economics", "policy", "science",
})


def maliyet_kaynagi_mi(metin: str | None) -> bool:
    return bool(_MALIYET_KALIP.search(str(metin or "")))


def izinli_alan_adlari(kaynaklar: list[dict[str, Any]]) -> set[str]:
    """Kayıtlı kaynaklardan (global_sources) onaylı alan adları beyaz listesini çıkarır."""
    izinli: set[str] = set()
    for s in kaynaklar:
        for alan_anahtari in ("homepage", "feed_url", "sitemap_url", "liste_url"):
            h = aso.alan_adi_cikar(s.get(alan_anahtari))
            if h:
                izinli.add(h)
                izinli.add(h[4:] if h.startswith("www.") else f"www.{h}")
    return izinli


def kaynak_sinir_denetle(kaynak: dict[str, Any]) -> tuple[bool, str]:
    """Tek bir kaynak tanımının sıkı veri sınırı kurallarına uyup uymadığını denetler."""
    ad = str(kaynak.get("name") or "").strip()
    if len(ad) < 2:
        return False, "gecersiz_ad"
    if maliyet_kaynagi_mi(ad) or maliyet_kaynagi_mi(kaynak.get("access_note")):
        return False, "maliyet_kaynagi_haric"
    alan = aso.alan_adi_cikar(kaynak.get("homepage"))
    if not alan:
        return False, "gecersiz_https_alan_adi"
    konular = kaynak.get("topics") or []
    if not konular or not set(konular).issubset(IZINLI_KONULAR):
        return False, "konu_kapsami_disi"
    if kaynak.get("enabled"):
        if kaynak.get("status") != "ok":
            return False, "etkin_kaynak_ok_degil"
        uc_var = any([
            bool(kaynak.get("feed_url")),
            bool(kaynak.get("sitemap_url")),
            bool(kaynak.get("sitemap_urls")),
            bool(kaynak.get("api")),
            bool(kaynak.get("liste_url") and kaynak.get("liste_deseni")),
        ])
        if not uc_var:
            return False, "etkin_kaynak_uc_noktasiz"
    return True, "ok"


def aday_sinir_denetle(
    aday: dict[str, Any],
    izinli_alanlar: set[str],
    *,
    tarim_zorunlu: bool = True,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Gelen tek bir içerik adayını alan adı, tarım kapsamı ve sıfır PII süzgecinden geçirir."""
    url = str(aday.get("url") or "").strip()
    alan = aso.alan_adi_cikar(url)
    if not alan:
        return False, "gecersiz_url", None
    if _GIZLI_KALIP.search(url):
        return False, "gizli_parametre_engeli", None
    doi_veya_oa = alan in ("doi.org", "dx.doi.org", "openalex.org", "api.openalex.org")
    if not doi_veya_oa and alan not in izinli_alanlar:
        return False, "alan_adi_beyaz_liste_disi", None

    baslik = aso.pii_temizle(aday.get("title"), sinir=300)
    ozet = aso.pii_temizle(aday.get("summary"), sinir=600)
    if not baslik:
        return False, "baslik_eksik", None
    if maliyet_kaynagi_mi(baslik):
        return False, "maliyet_icerigi_haric", None

    if tarim_zorunlu and not is_agricultural(f"{baslik} {ozet}"):
        konu = str(aday.get("topic") or "").lower()
        if konu not in ("crops", "livestock", "feed", "inputs", "machinery", "technology", "production", "science"):
            return False, "tarim_kapsami_disi", None

    temiz = {
        **aday,
        "url": url,
        "title": baslik,
        "summary": ozet,
    }
    return True, "ok", temiz


def pasif_envanter_analizi(kaynaklar: list[dict[str, Any]]) -> dict[str, Any]:
    """global_sources içindeki aktif/pasif dağılımını ve pasif kalma kök nedenlerini çıkarır."""
    aktif = [s for s in kaynaklar if s.get("enabled")]
    pasif = [s for s in kaynaklar if not s.get("enabled")]
    nedenler: dict[str, int] = {}
    for s in pasif:
        kok = aso.kok_neden_sinifla(s.get("access_note") or s.get("last_error"), s.get("status"))
        nedenler[kok] = nedenler.get(kok, 0) + 1
    return {
        "toplam": len(kaynaklar),
        "aktif": len(aktif),
        "pasif": len(pasif),
        "pasif_kok_nedenleri": nedenler,
    }


def donguyu_calistir(
    kaynaklar: list[dict[str, Any]],
    tarama_sonuclari: list[dict[str, Any]],
    *,
    db_path: Path | None = None,
    alternatif_kanallar: dict[str, dict[str, Any]] | None = None,
    deneyici: Any = None,
    gun: str | None = None,
) -> dict[str, Any]:
    """Birleşik tarama + alt-sistem onarım + öğrenme hattı (knowledge.py) döngüsü."""
    bugun = gun or date.today().isoformat()
    by_name = {s["name"]: s for s in kaynaklar if s.get("name")}
    beyaz_liste = izinli_alan_adlari(kaynaklar)

    gecerli_adaylar: list[dict[str, Any]] = []
    reddedilen_adaylar: list[dict[str, str]] = []
    onarilanlar: list[dict[str, Any]] = []
    kuyruk_girdileri: list[tuple[dict[str, Any], str]] = []
    kaynak_durumlari: list[dict[str, Any]] = []

    for sonuc in tarama_sonuclari:
        ad = str(sonuc.get("name") or "")
        kaynak = by_name.get(
            ad,
            {"name": ad, "homepage": sonuc.get("homepage", ""), "status": sonuc.get("status", "manual_review")},
        )
        durum = sonuc.get("status")

        if durum == "ok":
            kabul_sayisi = 0
            for aday in sonuc.get("items") or []:
                ok, neden, temiz = aday_sinir_denetle(aday, beyaz_liste)
                if ok and temiz is not None:
                    gecerli_adaylar.append(temiz)
                    kabul_sayisi += 1
                else:
                    reddedilen_adaylar.append({"kaynak": ad, "neden": neden})
            kaynak_durumlari.append({
                "name": ad,
                "status": "ok",
                "count": kabul_sayisi,
            })
        else:
            hata = str(sonuc.get("error") or durum or "bilinmeyen_hata")
            onarim = aso.seviye12_onar(
                kaynak,
                hata,
                alternatif_kanallar=alternatif_kanallar,
                deneyici=deneyici,
            )
            if onarim["onarildi"]:
                onarilanlar.append({
                    "name": ad,
                    "seviye": onarim["seviye"],
                    "yol": onarim["uygulanan_yol"],
                    "kanit": onarim["kanit"],
                })
                kaynak_durumlari.append({"name": ad, "status": "ok", "count": 0})
            else:
                kuyruk_girdileri.append((kaynak, hata))
                kaynak_durumlari.append({"name": ad, "status": "failed", "error": aso.pii_temizle(hata), "count": 0})

    taranan_adlar = {str(r.get("name") or "") for r in tarama_sonuclari}
    for s in kaynaklar:
        if not s.get("enabled") and s["name"] not in taranan_adlar:
            kuyruk_girdileri.append((s, str(s.get("access_note") or s.get("last_error") or "manual_review")))

    kuyruk = aso.onarim_kuyrugu_uret(kuyruk_girdileri, tarih=bugun)

    intake_belgesi = {
        "candidates": gecerli_adaylar,
        "sources": kaynak_durumlari,
    }
    gelisme_kayitlari = knowledge.from_intake(intake_belgesi)
    guvenilirlik_kayitlari = knowledge.from_sources(intake_belgesi, {}, bugun)
    tum_ogrenme = gelisme_kayitlari + guvenilirlik_kayitlari

    yazilan = 0
    if db_path is not None and tum_ogrenme:
        depo_sonuc = knowledge.store(str(db_path), tum_ogrenme, bugun)
        yazilan = int(depo_sonuc.get("added_versions", 0)) if isinstance(depo_sonuc, dict) else int(depo_sonuc)

    return {
        "publish_enabled": False,
        "gun": bugun,
        "gecerli_aday_sayisi": len(gecerli_adaylar),
        "reddedilen_aday_sayisi": len(reddedilen_adaylar),
        "reddedilen_ozet": reddedilen_adaylar,
        "otomatik_onarilanlar": onarilanlar,
        "onarim_kuyrugu": kuyruk,
        "ogrenme_gelisme_sayisi": len(gelisme_kayitlari),
        "ogrenme_guvenilirlik_sayisi": len(guvenilirlik_kayitlari),
        "arsive_yazilan_kayit": yazilan,
    }
