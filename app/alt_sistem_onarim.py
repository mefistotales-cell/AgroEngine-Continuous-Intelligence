"""Alt-sistem kaynak onarımı: otomatik teşhis, güvenli Seviye-1/2 onarım ve Seviye-3 onarım kuyruğu.

Çekilemeyen veya pasif kalan hiçbir kaynak sessizce geçilmez:
  1. Kök neden sınıflandırılır (dns_hata, ssl_hata, robots_engeli, rate_limit_429, http_403,
     http_404, http_5xx, tasinmis_url, ayristirici_hatasi, bos_icerik, zaman_asimi,
     akis_bulunamadi, manuel_inceleme_bekliyor, bilinmeyen_hata).
  2. Güvenli Seviye-1/2 onarım denenir:
     - Seviye 1: geçici hatalarda kademeli bekleme/devre kesici kontrolü, www↔kök alan adı
       https geçişi, güvenli karakter kodlama yedeği (utf-8/windows-1254/latin-1).
     - Seviye 2: kurumun doğrulanmış açık alternatif kanalına geçiş (openalex_kurum field:11,
       wp_json, aynı alan adında doğrulanmış RSS/Atom).
  3. Kod/yapılandırma değişikliği gerektiren Seviye-3 hatalarda yapılandırılmış alt-sistem onarım
     görevi (onarim_kuyrugu) üretilir.

Güvenlik ve veri sınırı:
  - Asla otomatik veri silme, sunucu ayarı/sır değişikliği veya yayın (publish_enabled=false) yok.
  - Kişisel veri (e-posta, telefon, kimlik bilgisi, token/anahtar) kanıt metinlerinden temizlenir.
  - Yalnız https:// ve onaylı alan adları kabul edilir.
"""
from __future__ import annotations

import json
import re
import urllib.parse
from datetime import date
from pathlib import Path
from typing import Any

V2_KATMAN = "Veri toplama"

ROOT = Path(__file__).resolve().parents[1]
KUYRUK_DOSYASI = ROOT / "config" / "onarim_kuyrugu.json"

KOK_NEDEN_HARITASI: dict[str, tuple[str, str, str]] = {
    "dns_hata": (
        "config/global_sources.json",
        "yuksek",
        "Alan adı çözümlenemedi: kurumun yeni resmî alan adını doğrulayın veya www/kök geçişini kontrol edin.",
    ),
    "ssl_hata": (
        "app/tls.py",
        "yuksek",
        "TLS/sertifika doğrulama hatası: doğrulamayı kapatmadan eksik ara sertifikayı certs/intermediates.pem "
        "dosyasına ekleyin veya kurumun geçerli www/OpenAlex kanalını kullanın.",
    ),
    "robots_engeli": (
        "app/robots_gate.py",
        "orta",
        "robots.txt taramayı yasaklıyor: site kuralına uyulur; kurumun açık OpenAlex, OAI-PMH, API veya "
        "izinli RSS alt alanını araştırın.",
    ),
    "rate_limit_429": (
        "app/source_intake.py",
        "yuksek",
        "HTTP 429 hız sınırı: istek aralığını artırın, ortak devre kesici soğuma süresini uygulayın ve "
        "haftalık/günlük okuma penceresine dağıtın.",
    ),
    "http_403": (
        "app/api_kanallari.py",
        "orta",
        "HTTP 403 erişim reddi (WAF/coğrafi kısıt olası): koruma atlatılmaz; kurumun açık API, OpenAlex "
        "veya sunucu (Hetzner) erişim kanalını doğrulayın.",
    ),
    "http_404": (
        "config/global_sources.json",
        "yuksek",
        "HTTP 404 adres bulunamadı: taşınmış akış veya ana sayfa adresini güncelleyin ya da kaynağı arşive ayırın.",
    ),
    "http_5xx": (
        "app/oz_onarim.py",
        "orta",
        "Karşı sunucu 5xx hatası: geçici soğuma ve devre kesici uygula; süreklilik gösterirse alternatif kanala geç.",
    ),
    "tasinmis_url": (
        "app/erisim_onarim.py",
        "yuksek",
        "Kaynak başka bir alan adına yönleniyor: yeni alan adının aynı kuruma ait olduğunu doğrulayıp "
        "global_sources.json kaydını güncelleyin.",
    ),
    "ayristirici_hatasi": (
        "app/source_intake.py",
        "yuksek",
        "RSS/Atom/HTML ayrıştırma hatası: karakter kodlaması (windows-1254/utf-8) ve XML temizleme "
        "kurallarını app/source_intake.py içinde doğrulayın.",
    ),
    "bos_icerik": (
        "app/source_intake.py",
        "dusuk",
        "Yanıt boş veya tarihli öğe üretmedi: sitemap_intake / liste_url / OpenAlex kurum kanalı ile değiştirin.",
    ),
    "zaman_asimi": (
        "app/source_intake.py",
        "orta",
        "Bağlantı zaman aşımı: yavaş resmî sunucuyu sunucu (Hetzner) kanalından deneyin veya OpenAlex "
        "kurum/dergi kanalına geçirin.",
    ),
    "akis_bulunamadi": (
        "app/api_kanallari.py",
        "orta",
        "Ana sayfada RSS/Atom/WP-JSON bulunamadı: kurum için sitemap_intake, liste_deseni veya OpenAlex "
        "kurum kanalı (topics.field.id:11) tanımlayın.",
    ),
    "manuel_inceleme_bekliyor": (
        "app/source_discovery.py",
        "orta",
        "Toplu ekleme sonrası kanal keşfi tamamlanmamış: source_discovery + OpenAlex taraması ile "
        "doğrulanmış akış/API tanımlayın.",
    ),
    "bilinmeyen_hata": (
        "app/erisim_onarim.py",
        "dusuk",
        "Sınıflandırılmamış erişim hatası: hata imzasını inceleyip alt-sistem kuralına ekleyin.",
    ),
}

GECICI_NEDENLER = frozenset({"rate_limit_429", "http_5xx", "zaman_asimi"})

_PII_KALIPLAR = (
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[EMAIL_GIZLENDI]"),
    (re.compile(r"(?i)(bearer\s+|token=|api[_-]?key=|password=|secret=)[A-Za-z0-9._\-+/=]{6,}"), r"\1[SIR_GIZLENDI]"),
    (re.compile(r"https?://[^/\s:@]+:[^/\s@]+@"), "https://[KIMLIK_GIZLENDI]@"),
    (re.compile(r"\b(?:\+?\d[\d\s\-]{8,14}\d)\b"), "[TEL_GIZLENDI]"),
)

_SINIF_KURALLARI: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("robots_engeli", re.compile(r"robots[_ ]?(engeli|disallow|yasak|forbidden)|disallows homepage", re.I)),
    ("rate_limit_429", re.compile(r"\b429\b|too many requests|rate[_ ]?limit", re.I)),
    ("dns_hata", re.compile(r"dns|gaierror|name or service not known|no address associated|nodename|could not resolve", re.I)),
    ("ssl_hata", re.compile(r"ssl|tls|certificate|handshake|wrong_version_number|hostname mismatch", re.I)),
    ("tasinmis_url", re.compile(r"redirect outside|tasinmis|moved permanently|\b301\b|\b302\b", re.I)),
    ("http_403", re.compile(r"http[_ ]?(?:error )?403|\b403\b|forbidden|access denied", re.I)),
    ("http_404", re.compile(r"http[_ ]?(?:error )?404|\b404\b|not found", re.I)),
    ("http_5xx", re.compile(r"http[_ ]?(?:error )?5\d\d|\b50[0234]\b|bad gateway|service unavailable", re.I)),
    ("zaman_asimi", re.compile(r"timed? ?out|timeout|zaman[_ ]?asimi|read operation timed out", re.I)),
    ("ayristirici_hatasi", re.compile(r"invalid xml|parseerror|ayristir|xmlsyntax|jsondecode|unicodedecode|bozuk_xml", re.I)),
    ("bos_icerik", re.compile(r"bos_icerik|empty|no_dated_news|sitemap_no_dated_news|0 items", re.I)),
    ("akis_bulunamadi", re.compile(r"akis_bulunamadi|no_feed|feed not found|no rss", re.I)),
    ("manuel_inceleme_bekliyor", re.compile(r"manual_review|toplu_manuel|manuel_inceleme", re.I)),
)


def pii_temizle(metin: str | None, sinir: int = 240) -> str:
    """Kanıt/hata metnindeki e-posta, telefon, kimlik bilgisi ve anahtarları temizler."""
    s = str(metin or "").strip()
    for kalip, yedek in _PII_KALIPLAR:
        s = kalip.sub(yedek, s)
    s = re.sub(r"\s+", " ", s)
    return s[:sinir]


def alan_adi_cikar(url: str | None) -> str:
    """Yalnız güvenli https:// adresinden küçük harfli alan adını çıkarır."""
    try:
        u = urllib.parse.urlsplit(str(url or "").strip())
    except ValueError:
        return ""
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        return ""
    return u.hostname.lower()


def kok_neden_sinifla(hata: str | None, durum: str | None = None) -> str:
    """Hata metni ve durum kodundan kanonik kök neden sınıfını döndürür."""
    birlesik = f"{durum or ''} {hata or ''}".strip()
    if not birlesik:
        return "bilinmeyen_hata"
    for sinif, kalip in _SINIF_KURALLARI:
        if kalip.search(birlesik):
            return sinif
    return "bilinmeyen_hata"


def guvenli_kodlama_coz(ham: bytes) -> str:
    """Seviye-1 karakter kodlama yedeği: utf-8 → windows-1254 → latin-1."""
    for enc in ("utf-8", "windows-1254", "latin-1"):
        try:
            return ham.decode(enc)
        except UnicodeDecodeError:
            continue
    return ham.decode("utf-8", errors="replace")


def www_alternatifi(url: str) -> str | None:
    """Seviye-1 güvenli https www↔kök alan adı alternatifi üretir."""
    try:
        u = urllib.parse.urlsplit(url)
    except ValueError:
        return None
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        return None
    host = u.hostname.lower()
    alt_host = host[4:] if host.startswith("www.") else f"www.{host}"
    return urllib.parse.urlunsplit(("https", alt_host, u.path or "/", u.query, ""))


def seviye12_onar(
    kaynak: dict[str, Any],
    hata: str,
    *,
    alternatif_kanallar: dict[str, dict[str, Any]] | None = None,
    deneyici: Any = None,
    devre_durumu: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Başarısız kaynak için Seviye-1/2 güvenli otomatik onarım dener."""
    ad = str(kaynak.get("name") or "")
    kok = kok_neden_sinifla(hata, kaynak.get("status"))
    temiz_hata = pii_temizle(hata)

    if devre_durumu is not None and kok in GECICI_NEDENLER:
        hata_sayisi = int(devre_durumu.get(ad, {}).get("ardisik_hata", 0))
        if hata_sayisi >= 3:
            return {
                "onarildi": False,
                "seviye": "seviye_3",
                "kok_neden": kok,
                "uygulanan_yol": "devre_kesici_acik",
                "guncel_kaynak": None,
                "kanit": pii_temizle(f"Devre kesici açık ({hata_sayisi} ardışık hata): {temiz_hata}"),
            }

    if deneyici is not None and kok in ("dns_hata", "ssl_hata", "zaman_asimi", "http_403", "tasinmis_url"):
        alt_url = www_alternatifi(str(kaynak.get("homepage") or ""))
        if alt_url:
            alt_kaynak = {**kaynak, "homepage": alt_url}
            sonuc = deneyici(alt_kaynak)
            if isinstance(sonuc, dict) and sonuc.get("status") == "ok":
                guncel = {**alt_kaynak, "status": "ok", "enabled": True}
                if sonuc.get("feed_url"):
                    guncel["feed_url"] = sonuc["feed_url"]
                return {
                    "onarildi": True,
                    "seviye": "seviye_1",
                    "kok_neden": kok,
                    "uygulanan_yol": "www_gecisi",
                    "guncel_kaynak": guncel,
                    "kanit": pii_temizle(f"Güvenli www geçişi doğrulandı: {alt_url}"),
                }

    if deneyici is not None and kok in GECICI_NEDENLER:
        sonuc = deneyici(kaynak)
        if isinstance(sonuc, dict) and sonuc.get("status") == "ok":
            return {
                "onarildi": True,
                "seviye": "seviye_1",
                "kok_neden": kok,
                "uygulanan_yol": "gecici_yeniden_deneme",
                "guncel_kaynak": {**kaynak, "status": "ok", "enabled": True},
                "kanit": "Geçici hata kontrollü yeniden denemede düzeldi.",
            }

    if alternatif_kanallar and ad in alternatif_kanallar:
        alt = alternatif_kanallar[ad]
        guncel = {**kaynak, "status": "ok", "enabled": True}
        if alt.get("api") == "openalex_kurum" and re.match(r"^I\d{1,12}$", str(alt.get("openalex_kurum") or "")):
            guncel["api"] = "openalex_kurum"
            guncel["openalex_kurum"] = alt["openalex_kurum"]
            guncel["homepage"] = f"https://openalex.org/{alt['openalex_kurum']}"
            guncel["okuma_gunu"] = str(alt.get("okuma_gunu") or "pazartesi")
            guncel["discovery_method"] = "api"
            guncel["feed_url"] = None
            return {
                "onarildi": True,
                "seviye": "seviye_2",
                "kok_neden": kok,
                "uygulanan_yol": "openalex_kurum_gecisi",
                "guncel_kaynak": guncel,
                "kanit": pii_temizle(f"Doğrulanmış OpenAlex kurum kanalı (field:11): {alt['openalex_kurum']}"),
            }
        if alt.get("api") == "wp_json":
            guncel["api"] = "wp_json"
            guncel["discovery_method"] = "api"
            guncel["feed_url"] = None
            return {
                "onarildi": True,
                "seviye": "seviye_2",
                "kok_neden": kok,
                "uygulanan_yol": "wp_json_gecisi",
                "guncel_kaynak": guncel,
                "kanit": "Doğrulanmış WordPress JSON kanalı etkinleştirildi.",
            }
        if alt.get("feed_url") and alan_adi_cikar(alt["feed_url"]):
            guncel["feed_url"] = alt["feed_url"]
            guncel["discovery_method"] = "rss"
            return {
                "onarildi": True,
                "seviye": "seviye_2",
                "kok_neden": kok,
                "uygulanan_yol": "rss_kanali_gecisi",
                "guncel_kaynak": guncel,
                "kanit": pii_temizle(f"Doğrulanmış RSS/Atom akışı bağlandı: {alt['feed_url']}"),
            }

    return {
        "onarildi": False,
        "seviye": "seviye_3",
        "kok_neden": kok,
        "uygulanan_yol": None,
        "guncel_kaynak": None,
        "kanit": temiz_hata or f"Kaynak okunamadı ({kok}).",
    }


def onarim_gorevi_olustur(
    kaynak: dict[str, Any],
    hata: str,
    *,
    tarih: str | None = None,
    seviye: str = "seviye_3",
) -> dict[str, Any]:
    """Çekilemeyen bir kaynak için şema uyumlu, sıfır PII alt-sistem onarım görevi üretir."""
    kok = kok_neden_sinifla(hata, kaynak.get("status"))
    hedef_modul, oncelik, oneri = KOK_NEDEN_HARITASI.get(kok, KOK_NEDEN_HARITASI["bilinmeyen_hata"])
    alan = alan_adi_cikar(kaynak.get("homepage")) or "bilinmeyen-alan"
    return {
        "kaynak_adi": str(kaynak.get("name") or "Bilinmeyen Kaynak"),
        "alan_adi": alan,
        "region": str(kaynak.get("region") or "Dünya"),
        "kind": str(kaynak.get("kind") or "official"),
        "kok_neden": kok,
        "seviye": seviye,
        "hedef_modul": hedef_modul,
        "oncelik": oncelik,
        "kanit": pii_temizle(hata or kaynak.get("access_note") or kok),
        "onerilen_duzeltme": oneri,
        "durum": "acik" if seviye == "seviye_3" else "otomatik_onarildi",
        "tespit_tarihi": tarih or date.today().isoformat(),
    }


def onarim_kuyrugu_uret(
    basarisiz_kayitlar: list[tuple[dict[str, Any], str]],
    *,
    tarih: str | None = None,
) -> dict[str, Any]:
    """Tüm başarısız/pasif kaynaklar için eksiksiz alt-sistem onarım kuyruğu belgesi oluşturur."""
    gun = tarih or date.today().isoformat()
    gorevler = []
    seen = set()
    for kaynak, hata in basarisiz_kayitlar:
        ad = str(kaynak.get("name") or "")
        if not ad or ad in seen:
            continue
        seen.add(ad)
        gorevler.append(onarim_gorevi_olustur(kaynak, hata, tarih=gun))
    gorevler.sort(key=lambda g: ({"yuksek": 0, "orta": 1, "dusuk": 2}.get(g["oncelik"], 3), g["kaynak_adi"]))
    ozet: dict[str, int] = {}
    for g in gorevler:
        ozet[g["kok_neden"]] = ozet.get(g["kok_neden"], 0) + 1
    return {
        "aciklama": "AgroEngine alt-sistem kaynak onarım kuyruğu: çekilemeyen veya pasif kalan her kaynak "
                    "kök nedeni, hedef modülü ve güvenli düzeltme önerisiyle kaydedilir (sıfır PII).",
        "publish_enabled": False,
        "guncelleme_tarihi": gun,
        "toplam_gorev": len(gorevler),
        "kok_neden_ozeti": ozet,
        "gorevler": gorevler,
    }


def kuyrugu_yaz(belge: dict[str, Any], yol: Path = KUYRUK_DOSYASI) -> Path:
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(belge, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return yol


def kuyrugu_oku(yol: Path = KUYRUK_DOSYASI) -> dict[str, Any]:
    return json.loads(yol.read_text(encoding="utf-8"))
