"""Motor bekçisi: sistem kendi kusurunu her döngüde kendisi arar, güvenli olanı onarır, kalanını raporlar.

Neden (editör isteği, 22 Aralık 2026: "hatalar tekrar olmasın, oluşuyorsa sistem raporlasın"). Uçtan uca motor incelemesi,
adımların hepsi "ok" yazarken aylarca fark edilmeyecek kusurlar buldu: sunucu kendi kuyruğunu her döngü unutuyordu, tarım
teknolojisi taraması 60 döngüde 3 kez başarılıydı, bazı kaynaklar sessizdi. Adımın hatasız bitmesi işin yapıldığını
göstermez. Bekçi bu yüzden adımın sonucuna değil, bıraktığı ize bakar.

Kurallar (KURALLAR) yalnız ölçüme dayanır, tahmin yoktur. Her bulgu: ne bozuk, kanıtı (sayı), ne yapılmalı.
- Onarır: önceki döngüden kopan hafıza satırlarını geri taşır (app/dongu_hafizasi). Başka hiçbir şeyi değiştirmez.
- Yazar: `defect_log` (geçmişiyle; düzelen kusur silinmez, "artık gözlenmiyor" olur), `motor_olcum` (döngü başına üretim,
  arşiv sayımı, süre) ve son raporu `bekci_raporu` tablosuna (panel okur), `motor-bekcisi.json` dosyasına (sunucu paketiyle
  GitHub'a gelir; scripts/health_check.py tek uyarı kaydına yazar).
- Daha önce düzelmiş kusur yeniden görülürse `tekrar` işaretlenir ve önceliği yükselir.
- Kural kendisi hata verirse bu da bulgudur (`bekci_hatasi`): bekçi sessizce körleşmez.

Veri silmez, adım kapatmaz, kod değiştirmez, yayın yapmaz.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from app import ai_kopru, dongu_hafizasi, hazine_temizligi, kusur_kaydi
from app.consistency import open_archive_db
from app.motor_sayim import ADIM_ADI, adim_satirlari

V2_KATMAN = "Ortak orchestrator"
KAYNAK = "bekçi"
DONGU = Path(__file__).resolve().parents[1] / "scripts" / "server" / "cycle.sh"
OLCUM_DDL = "CREATE TABLE IF NOT EXISTS motor_olcum (kosu VARCHAR PRIMARY KEY, olcum JSON)"
RAPOR_DDL = "CREATE TABLE IF NOT EXISTS bekci_raporu (kosu VARCHAR PRIMARY KEY, rapor JSON)"

SON_KOSU = 60            # adım başarısı bu kadar döngüde ölçülür (saatlik döngüde ~2,5 gün)
KIRILGAN_ORAN, KIRILGAN_HATA = 0.4, 2
ART_ARDA = 3
UYKU_PAYI_SAAT = 6
AI_EN_AZ = 5              # bir günde bu kadar istek gidip hiç cevap gelmediyse kesintidir
TEKRAR_GUN, TEKRAR_ORAN, TEKRAR_EN_AZ = 2, 0.2, 20
AGIR_SN, UZUN_DONGU_SN = 300, 3 * 3600  # döngü servisi 4 saatte kesilir (deploy/systemd/agroengine-cycle.service)

# Üretim ölçüsü: adım → (rapor dosyası, girdi alanı, çıktı alanları, sıfır üretim sayılması için en az deneme, en az gün).
URETIM = {
    "source_intake": ("source-intake.json", "registered_sources", ("candidates",), 6, 0.5),
    "science_fulltext": ("science-fulltext.json", "selected", ("processed",), 12, 1),
    "turkey_search": ("turkey-search.json", "searched", ("candidates",), 12, 1),
    "sorun_avcisi": ("sorun-avcisi.json", "haber", ("yeni", "elenen"), 8, 3),
    "soru_taramasi": ("soru-taramasi.json", "aranan", ("yeni_bulgu",), 3, 2),
    "kunye_okuyucu": ("kunye-okuma.json", "istenen", ("yanitlanan",), 6, 1),
    "yenilik_takibi": ("yenilik-takibi.json", "aday", ("yenilik", "yenilik_degil", "ozet_yok"), 6, 0.5),
    "cozum_uretici": ("cozum-uretici.json", "aday", ("cozum",), 8, 1),
    "yazi_masasi": ("yazi-masasi.json", "aday", ("yazi",), 8, 1),
    "arastirma_havuzu": ("arastirma-havuzu.json", "okunan_konu", ("yeni_sonuc",), 8, 1),
    "tob_belge": ("tob-belge.json", "calisma.secilen", ("calisma.islenen",), 12, 1),
    "varsayim": ("varsayim.json", "oneri", ("yeni",), 4, 4),
}
# İşi bitiren ama bir bölümü hata veren adımlar: adım → (rapor dosyası, hata listesi, toplam iş).
KISMI = {"agtech": ("agtech/discovery.json", "errors", "queries")}
# Hafızaya düzenli yazması beklenen bilgi türleri ve en uzun sessizlik (gün). Listede olmayan tür kendi geçmişiyle ölçülür.
BEKLENEN_GUN = {"development": 2, "research": 2, "technology": 3}
# Yalnız değer değişince yeni satır yazan türler: tür → (ölçümü yenileyen adım, raporu, liste alanı). Adım çalışıyor ve rapor doluysa sessizlik
# arıza değildir (23 Aralık 2026: 11 ölçülmüş eksik değişmediği için "yeni kurumsal eksik gelmiyor" alarmı verildi).
DEGISINCE = {"institutional_gap": ("gaps", "gaps-report.json", "gaps")}
TUR_ADI = {"development": "haber ve gelişme", "research": "araştırma", "technology": "yenilik",
           "source_reliability": "kaynak güvenilirliği", "institutional_gap": "kurumsal eksik",
           "recommendation_outcome": "öneri sonucu"}
# Açık veri kaynağı → son başarılı okumadan sonra beklenen en uzun süre (gün), yayın sıklığına göre. app/open_data.HOSTS
# içindeki her kaynağın burada karşılığı olur (tests/test_motor_bekcisi.py).
SESSIZLIK_GUN = {"psd": 3, "fao": 10, "eurostat": 35, "ab_piyasa": 10, "ticaret": 5, "mgm": 2, "mgm_zirai": 3}
KAYNAK_ADI = {"psd": "ABD Tarım Bakanlığı dünya üretim verisi", "fao": "FAO istatistikleri", "eurostat": "Eurostat",
              "ab_piyasa": "Avrupa Birliği tarım fiyatları", "ticaret": "BM ve AB dış ticaret kayıtları", "mgm": "MGM uyarı bülteni", "mgm_zirai": "MGM zirai bülten"}
# Yalnız büyüyen tablolar: satırı azalırsa kayıt kaybolmuştur (yeniden hesaplanan tablolar burada olmaz).
BUYUYEN = ("knowledge_entries", "indicator_observations", "open_data_records", "cost_observations", "livestock_versions",
           "intake_versions", "turkey_candidates", "world_candidates", "run_ledger", "defect_log", "model_usage")
# Kural → config/kusurlar.json kaydı: düzeltilmiş kusur geri gelirse raporda numarasıyla görünür.
KUSUR = {"hafiza_kaybi": "K-021", "tekrar_is:technology": "K-021"}
PANEL_KLASORU = Path("/var/lib/agroengine-panel")  # yalnız panelin kurulu olduğu sunucuda vardır


def _naif(t):
    return t.astimezone(timezone.utc).replace(tzinfo=None) if t.tzinfo else t


def _zaman(ts):
    return datetime.strptime(ts, "%Y%m%dT%H%M%SZ")


def _oku(yol):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _say(veri, yol):
    """Rapor alanı → sayı: liste uzunluğu, sayı ya da None (ölçülemedi)."""
    for parca in yol.split("."):
        veri = veri.get(parca) if isinstance(veri, dict) else None
    if isinstance(veri, bool) or veri is None:
        return None
    return len(veri) if isinstance(veri, (list, dict)) else int(veri) if isinstance(veri, (int, float)) else None


def dongu_adimlari(metin):
    """cycle.sh içindeki adımlar → {ad: periyot saati ya da None}. Yeni adım listeye elle eklenmez."""
    adimlar = {}
    for ad, saat in re.findall(r"^\s*periyot (\w+) (\d+) ", metin, re.M):
        adimlar[ad] = int(saat)
    for ad in re.findall(r'^\s*step (\w+) |echo "ok (\w+)"', metin, re.M):
        adimlar.setdefault(ad[0] or ad[1], None)
    return adimlar


class Baglam:
    """Bir döngünün izleri: adımlar, rapor dosyaları, arşiv ve geçmiş."""

    def __init__(self, db, out, kosu, *, arsiv=None, onceki=None, kosular=None, dongu=DONGU, simdi=None):
        self.db, self.out, self.arsiv, self.onceki = db, Path(out), arsiv, onceki
        self.kosu_dizini = Path(kosu)
        self.kosu = self.kosu_dizini.name
        self.simdi = _naif(simdi) if simdi else _zaman(self.kosu)
        self.adimlar = dongu_adimlari(Path(dongu).read_text(encoding="utf-8"))
        self.tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        self.gecmis = self._gecmis(kosular)
        self.bu_kosu = dict((ad, durum) for durum, ad in self.gecmis.get(self.kosu, []))
        self.hatalar = self._hatalar()
        self.olcum = self._olc()
        self.olcumler = self._olcum_gecmisi()
        self.hafiza = None

    def ad(self, adim):
        return ADIM_ADI.get(adim, adim)

    def _gecmis(self, kosular):
        """{koşu: [(durum, adım)]}: GitHub'a işlenmiş koşular + sunucuda duran son koşu klasörleri + bu koşu."""
        out = {}
        if "server_runs" in self.tablolar:
            for ts, adimlar in self.db.execute("SELECT ts, steps FROM server_runs ORDER BY ts DESC LIMIT ?", [SON_KOSU * 4]).fetchall():
                out[ts] = adim_satirlari("\n".join(json.loads(adimlar or "[]")))
        klasorler = [self.kosu_dizini] + (sorted(Path(kosular).glob("*/")) if kosular else [])
        for k in klasorler:
            if re.fullmatch(r"\d{8}T\d{6}Z", k.name) and (k / "steps.txt").is_file():
                out[k.name] = adim_satirlari((k / "steps.txt").read_text(encoding="utf-8"))
        return dict(sorted(((k, v) for k, v in out.items() if k <= self.kosu), reverse=True))

    def _hatalar(self):
        """{adım: {"deneme", "kod", "hata"}}: bu döngüde düşen adımın son denemesi (cycle.sh hata_yaz). İkinci denemede geçen adımda
        kod 0'dır, hata ilk denemeninkidir."""
        yol, out = self.kosu_dizini / "hatalar.txt", {}
        for satir in yol.read_text(encoding="utf-8", errors="replace").splitlines() if yol.is_file() else []:
            ad, deneme, kod, hata = (satir.split("\t", 3) + ["", "", ""])[:4]
            if not (deneme.isdigit() and kod.lstrip("-").isdigit()):
                continue
            hata = temiz_hata(hata) or ("süre sınırına takıldı" if kod == "124" else f"çıkış kodu {kod}" if kod != "0" else "")
            out[ad] = {"deneme": int(deneme), "kod": int(kod), "hata": hata or out.get(ad, {}).get("hata", "")}
        return out

    def _olc(self):
        """Bu döngünün ölçümü: motor başına girdi/çıktı, büyüyen tabloların satır sayısı, ağır adımların süresi."""
        uretim = {}
        for adim, (dosya, girdi, ciktilar, _, _) in URETIM.items():
            if self.bu_kosu.get(adim) != "ok" or (r := _oku(self.out / dosya)) is None:
                continue
            g, c = _say(r, girdi), [_say(r, y) for y in ciktilar]
            if g is not None and any(x is not None for x in c):
                uretim[adim] = [g, sum(x or 0 for x in c)]
        sure = {}
        yol = self.kosu_dizini / "sureler.txt"
        for satir in yol.read_text(encoding="utf-8").splitlines() if yol.is_file() else []:
            ad, _, sn = satir.partition(" ")
            if sn.strip().isdigit() and int(sn) >= 30:
                sure[ad] = sure.get(ad, 0) + int(sn)
        kismi = {}
        for adim, (dosya, hata, toplam) in KISMI.items():
            if self.bu_kosu.get(adim) == "ok" and (r := _oku(self.out / dosya)) is not None and (h := _say(r, hata)) is not None:
                kismi[adim] = [h, _say(r, toplam) or 0]
        return {"uretim": uretim, "arsiv": self._taban_sayimi(), "sure": sure, **({"kismi": kismi} if kismi else {})}

    def _taban_sayimi(self):
        """Döngü başındaki hazineye bugüne kadar girmiş satır (duran + temizlenen, app/hazine_temizligi.py): yalnız büyür.
        Hazine tazelenemediyse boş (yerel kopya karşılaştırılmaz)."""
        taban = self.kosu_dizini / "baseline.duckdb"
        if self.bu_kosu.get("archive_refresh") != "ok" or not taban.is_file():
            return {}
        with open_archive_db(str(taban), read_only=True) as t:
            var = {r[0] for r in t.execute("SHOW TABLES").fetchall()}
            temiz = hazine_temizligi.temizlenen(t)
            return {x: t.execute(f'SELECT count(*) FROM "{x}"').fetchone()[0] + temiz.get(x, 0) for x in BUYUYEN if x in var}

    def _olcum_gecmisi(self):
        """En yeniden eskiye [(koşu, ölçüm)], bu koşu başta."""
        onceki = []
        if "motor_olcum" in self.tablolar:
            onceki = [(k, json.loads(o)) for k, o in self.db.execute(
                "SELECT kosu, olcum FROM motor_olcum WHERE kosu < ? ORDER BY kosu DESC LIMIT 400", [self.kosu]).fetchall()]
        return [(self.kosu, self.olcum)] + onceki


def temiz_hata(metin):
    """Hata satırı herkese açık durum dosyasına gider: adresin yolu, e-posta, IP ve anahtara benzeyen uzun diziler çıkarılır."""
    from app.server_sync import _public_error
    metin = re.sub(r"(https?://[^/\s?#'\"]+)[^\s'\"]*", r"\1", metin)
    metin = re.sub(r"[\w.+-]+@[\w.-]+", "***", metin)
    metin = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b|[A-Za-z0-9_\-]{28,}", "***", metin)
    return _public_error(metin)


def bulgu(kural, konu, oncelik, ne, kanit, yapilacak, onarildi=False):
    return {"kimlik": f"M-{kural}-{konu}" if konu else f"M-{kural}", "kural": kural, "konu": konu, "oncelik": oncelik, "ne": ne,
            "kanit": kanit, "yapilacak": yapilacak, "onarildi": onarildi,
            "kusur": KUSUR.get(f"{kural}:{konu}") or KUSUR.get(kural)}


# --- Kurallar ----------------------------------------------------------------------------------------------------------

def hafiza_kaybi(b):
    """Döngü boyunca önceki kayıtlardan kopan ya da eski hâline dönen satır: geri taşınır ve raporlanır."""
    r = b.hafiza or {}
    kayip = {t: s["yeni"] + s["tazelenen"] for t, s in r.get("tablolar", {}).items() if s["yeni"] or s["tazelenen"]}
    out = []
    if kayip:
        out.append(bulgu("hafiza_kaybi", "", "P1", "Sunucu bu döngüde kendi eski kayıtlarının bir bölümünü unutmuştu.",
                         ", ".join(f"{t}: {n} satır" for t, n in sorted(kayip.items())) + " geri taşındı",
                         "Kayıtlar yerine kondu; tekrarlarsa döngü başındaki hafıza adımı incelenmeli.", onarildi=True))
    if r.get("hatalar") and not r.get("kaynaklar"):
        out.append(bulgu("hafiza_kaybi", "okunamadi", "P1", "Önceki döngünün kayıtları okunamadı; eksik olup olmadığı bilinmiyor.",
                         "; ".join(r["hatalar"])[:300], "Sunucudaki arşiv dosyası denetlenmeli."))
    return out


def tanimsiz_tablo(b):
    r = _oku(b.out / "dongu-hafizasi.json") or {}
    out = [bulgu("tanimsiz_tablo", t, "P3", f"Yeni '{t}' tablosunun kalıcı olup olmayacağı yazılmamış.",
                 "Tablo şimdilik taşınıyor, kayıp yok", "app/dongu_hafizasi.py içinde sınıfı yazılmalı.")
           for t in r.get("tanimsiz") or []]
    out += [bulgu("tanimsiz_tablo", f"{t}-anahtarsiz", "P2", f"'{t}' tablosu döngüler arasında taşınamıyor.",
                  "Tabloda birincil anahtar yok", "Tabloya birincil anahtar eklenmeli.") for t in r.get("anahtarsiz") or []]
    return out


def arsiv_azaldi(b):
    """Hazine yalnız büyür. Bir tablonun satırı (temizlenenler dahil) önceki döngüdekinden azsa kayıt kaybolmuştur."""
    onceki = next((o["arsiv"] for k, o in b.olcumler[1:] if o.get("arsiv")), None)
    if not onceki or not b.olcum["arsiv"]:
        return []
    out = []
    for t, n in sorted(onceki.items()):
        simdi = b.olcum["arsiv"].get(t)
        if simdi is None or simdi < n:
            out.append(bulgu("arsiv_azaldi", t, "P0", f"Hazinede '{t}' tablosunun kaydı azaldı.",
                             f"{n} satırdan {simdi if simdi is not None else 0} satıra indi",
                             "Son yedekle karşılaştırılmalı; yazan iş durdurulup kayıp satırlar geri alınmalı."))
    return out


def temizlik_durdu(b):
    """Hazine temizliği GitHub'daki arşiv yazımında çalışır; durduğunu ya da hata verdiğini kendi kaydından okuruz."""
    if "temizlik_kaydi" not in b.tablolar:
        return []
    return [bulgu("temizlik_durdu", sinif, "P2", "Bilgi hazinesinin gereksiz kayıt temizliği yapılamadı.", neden,
                  "app/konu_kapisi.py kuralı ve son eklenen kaynaklar incelenmeli.") for sinif, neden in b.db.execute(
                      "SELECT sinif, any_value(neden) FROM temizlik_kaydi WHERE durum <> 'tamam' AND gun >= ? GROUP BY sinif ORDER BY sinif",
                      [b.simdi.date() - timedelta(days=2)]).fetchall()]


def tekrar_is(b):
    """Aynı kaydın iki gün içinde yeniden yeniden yazılması: iş boşa tekrarlanıyor. Yeni alan ekleyen sürüm (yazar, tam metin, bulgu)
    tekrar değildir: 23 Aralık 2026'da 2.484 araştırma kaydı bu yüzden yanlış uyarı verdi, hiçbiri boşa yazılmamıştı."""
    if "knowledge_entries" not in b.tablolar:
        return []
    basla = (b.simdi - timedelta(days=TEKRAR_GUN - 1)).date()
    out = []
    for tur, n, iki, uc in b.db.execute(
            "SELECT kind, count(*), sum(CASE WHEN n >= 2 THEN 1 ELSE 0 END), sum(CASE WHEN n >= 3 THEN 1 ELSE 0 END) FROM "
            "(SELECT kind, key, max(s) n FROM (SELECT kind, key, count(*) s FROM knowledge_entries WHERE recorded >= ? AND recorded <= ? "
            "GROUP BY kind, key, list_sort(json_keys(payload))) GROUP BY kind, key) "
            "GROUP BY kind ORDER BY kind", [basla, b.simdi.date()]).fetchall():
        # Yapay zekâ kaydı (yenilik) bir kez üretilir: iki sürüm bile aynı işin yeniden ödendiğini gösterir.
        if (tur == "technology" and iki >= 3) or (uc >= TEKRAR_EN_AZ and uc / n >= TEKRAR_ORAN):
            kac = iki if tur == "technology" else uc
            out.append(bulgu("tekrar_is", tur, "P1" if tur == "technology" else "P2",
                             f"Aynı {TUR_ADI.get(tur, tur)} kayıtları kısa sürede defalarca yeniden yazılıyor.",
                             f"son {TEKRAR_GUN} günde {n} kaydın {kac} tanesi en az {2 if tur == 'technology' else 3} kez yazıldı",
                             "Motorun yaptığı işi hatırlayıp hatırlamadığı ve kaydı neyin değiştirdiği incelenmeli."))
    return out


def gunluk_sinir(b):
    """Yapay zekâ çağrısı günlük sınırı aşamaz; aşıyorsa sayaç çalışmıyordur."""
    if "model_usage" not in b.tablolar:
        return []
    from app.model_router import limits
    sinir = limits()
    out = []
    for saglayici, n in b.db.execute("SELECT provider, count(*) FROM model_usage WHERE day = ? GROUP BY provider ORDER BY provider",
                                     [b.simdi.date()]).fetchall():
        if saglayici in sinir and n > sinir[saglayici]:
            out.append(bulgu("gunluk_sinir", saglayici, "P1", f"Yapay zekâ ({saglayici}) günlük çağrı sınırı aşıldı.",
                             f"bugün {n} çağrı, sınır {sinir[saglayici]}", "Çağrı sayacının döngüler arasında taşındığı doğrulanmalı."))
    return out


def yapay_zeka(b):
    """Motorla yapay zekânın birlikte işi: cevapların çoğu geri çevriliyorsa ya da yapay zekâ hiç cevap vermiyorsa."""
    if "ai_cagri" not in b.tablolar:
        return []
    out = []
    son_gun = ai_kopru.ozet(b.db, b.simdi, 1)["motorlar"].values()
    istek, cevapsiz = sum(m["cagri"] for m in son_gun), sum(m["cevapsiz"] for m in son_gun)
    if istek >= AI_EN_AZ and cevapsiz == istek:
        out.append(bulgu("yapay_zeka", "kesinti", "P1", "Yapay zekâ bir gündür cevap vermiyor; yazı ve yorum işleri bekliyor, veri motorları çalışıyor.",
                         f"son 24 saatte {istek} istek, hiç cevap yok", "Sağlayıcı anahtarı, bakiye ve günlük sınır denetlenmeli."))
    for motor, m in ai_kopru.ozet(b.db, b.simdi)["motorlar"].items():
        if ai_kopru.dusuk_verim(m["kabul"], m["ret"]):
            out.append(bulgu("yapay_zeka", motor, "P2", f"{b.ad(motor)}: yapay zekâ cevaplarının çoğu denetimden geçmiyor.",
                             f"son {ai_kopru.VERIM_GUN} günde {m['kabul'] + m['ret']} cevabın {m['ret']} tanesi geri çevrildi"
                             + (f"; en sık neden: {m['sik_hata'][0]}" if m["sik_hata"] else ""),
                             "Motorun günlük payı kendiliğinden yarıya indi ve sık hata yönergeye eklendi; düzelmezse yönerge incelenmeli."))
    return out


def adim_dustu(b):
    """Bu döngüde düşen ve ikinci denemede de geçmeyen adım, hatasıyla. Sürekli düşen adımı `adim_kirilgan` ayrıca söyler."""
    return [bulgu("adim_dustu", ad, "P2", f"{b.ad(ad)} bu döngüde düştü.", f"{h['deneme']} deneme, son hata: {h['hata']}", "Hata düzeltilmeli.")
            for ad, h in b.hatalar.items() if h["kod"] and b.bu_kosu.get(ad) == "FAIL"]


def adim_kirilgan(b):
    """Denendiğinde sık düşen adım. Döngü 'ok' görünse de o motor çalışmıyordur. Son denemeleri art arda başarılı olan adım düzelmiştir;
    eski hataları sayılmaz (günde bir çalışan adımda bir akşamlık arıza bir hafta alarm verirdi)."""
    out = []
    for adim in b.adimlar:
        deneme = [d for v in list(b.gecmis.values())[:SON_KOSU] for d, a in v if a == adim and d != "skip"]
        hata = deneme.count("FAIL")
        art_arda = next((i for i, d in enumerate(deneme) if d != "FAIL"), len(deneme))
        if "FAIL" not in deneme[:ART_ARDA]:
            continue
        if art_arda >= ART_ARDA:
            out.append(bulgu("adim_kirilgan", adim, "P1", f"{b.ad(adim)} sürekli düşüyor.", f"son {art_arda} deneme de hatayla bitti",
                             "Çalışma günlüğündeki hata düzeltilmeli."))
        elif hata >= KIRILGAN_HATA and hata / len(deneme) >= KIRILGAN_ORAN:
            out.append(bulgu("adim_kirilgan", adim, "P2", f"{b.ad(adim)} sık düşüyor.",
                             f"son {len(deneme)} denemenin {hata} tanesi hatayla bitti", "Çalışma günlüğündeki hata düzeltilmeli."))
    return out


def adim_uykuda(b):
    """Beklenen süre içinde hiç başarıyla bitmeyen adım. Hiç görülmemiş yeni adım, geçmişi o kadar uzayınca denetlenir."""
    out = []
    for adim, saat in b.adimlar.items():
        izin = timedelta(hours=(2 * saat if saat else 24) + UYKU_PAYI_SAAT)
        gorulen = [(k, d) for k, v in b.gecmis.items() for d, a in v if a == adim]
        if not gorulen or b.simdi - _zaman(gorulen[-1][0]) < izin:
            continue
        son = next((k for k, d in gorulen if d == "ok"), None)
        if son is None or b.simdi - _zaman(son) > izin:
            out.append(bulgu("adim_uykuda", adim, "P2", f"{b.ad(adim)} uzun süredir başarıyla çalışmadı.",
                             f"son başarılı çalışma: {_zaman(son):%d.%m.%Y %H:%M} UTC" if son else "kayıtlarda başarılı çalışma yok",
                             "Adımın neden atlandığı ya da düştüğü incelenmeli."))
    return out


def sifir_uretim(b):
    """Adım 'ok' yazıyor, iş alıyor ama hiçbir şey üretmiyor."""
    out = []
    for adim, (_, _, _, deneme, gun) in URETIM.items():
        seri = []
        for kosu, o in b.olcumler:
            g, c = (o.get("uretim") or {}).get(adim) or (0, None)
            if not g:
                continue
            if c:
                break
            seri.append(kosu)
        if len(seri) >= deneme and _zaman(seri[0]) - _zaman(seri[-1]) >= timedelta(days=gun):
            out.append(bulgu("sifir_uretim", adim, "P1", f"{b.ad(adim)} çalışıyor ama hiçbir şey üretmiyor.",
                             f"üst üste {len(seri)} denemede çıktı 0", "Girdi alıp neden sonuç vermediği incelenmeli."))
    return out


def eksik_hazine(b):
    """Havuz yayın topladı ama kayıt okuyucuya ulaşmadı: arama kötü değil, kayıt yolda kaybolmuş."""
    r = (_oku(b.out / "arastirma-havuzu.json") or {}).get("eksik_hazine") or []
    if not r:
        return []
    return [bulgu("eksik_hazine", "arastirma_havuzu", "P1", "Araştırma havuzunun topladığı yayınlar hazinede bulunamadı.",
                  "; ".join(f"{x['konu']}: {x['kayitli']} kayıtlı, {x['ulasan']} ulaştı" for x in r)[:300],
                  "Konular aynı aramayla yeniden toplanır; tekrarlarsa giden kutusu ve döngü hafızası adımı incelenmeli.")]


def bozuk_durum(b):
    """Bir motorun kalıcı hafıza dosyası bozulmuştu (app/durum_bekcisi.py). Onarıldıysa bilgi, kopyası yoksa uyarı."""
    r = _oku(b.out / "durum-bekcisi.json") or {}
    out = []
    if r.get("disk_dolu"):
        out.append(bulgu("bozuk_durum", "disk", "P1", "Sunucunun diski dolu; motorlar hafızalarına yazamıyor.",
                         "boş yer 32 MB'ın altında, hafıza dosyalarına dokunulmadı", "Sunucuda yer açılmalı; yer açılınca döngü kendiliğinden toparlanır."))
    for alan, oncelik, cumle, ne in (
            ("onarilan", "P2", "Bozulan hafıza dosyası son sağlam kopyayla değiştirildi.", "Tekrarlarsa sunucunun diski ve ani kapanmalar incelenmeli."),
            ("yedeksiz", "P1", "Bozulan hafıza dosyasının sağlam kopyası yoktu; motor baştan kuruyor.",
             "Bozuk dosya bozuk-dosyalar klasöründe duruyor; içindeki bilgi oradan kurtarılabilir."),
            ("kopya_hatasi", "P2", "Hafıza dosyasının sağlam kopyası alınamadı.", "Sunucuda boş yer olup olmadığı denetlenmeli.")):
        if x := r.get(alan):
            out.append(bulgu("bozuk_durum", alan, oncelik, cumle, "; ".join(f"{y['dosya']}: {y['neden']}" for y in x)[:300], ne))
    return out


def kismi_hata(b):
    """Adım 'ok' bitiyor ama işinin bir bölümü üst üste hata veriyor."""
    out = []
    for adim in KISMI:
        seri = []
        for _, o in b.olcumler:
            h, toplam = (o.get("kismi") or {}).get(adim) or (None, 0)
            if h is None:
                continue
            if not h:
                break
            seri.append((h, toplam))
        if len(seri) >= ART_ARDA:
            out.append(bulgu("kismi_hata", adim, "P2", f"{b.ad(adim)} her çalışmada eksik kalıyor.",
                             f"üst üste {len(seri)} çalışmada hata var; sonuncuda {seri[0][1]} sorgudan {seri[0][0]} tanesi hata verdi",
                             "Çalışma günlüğündeki sorgu hataları incelenmeli."))
    return out


def _degisince_yazilir(b, tur):
    """Tür yalnız değişince yazılıyor ve ölçümü bu döngüde yenilendi mi?"""
    if tur not in DEGISINCE:
        return False
    adim, dosya, alan = DEGISINCE[tur]
    return b.bu_kosu.get(adim) == "ok" and bool(_say(_oku(b.out / dosya) or {}, alan))


def uretim_durdu(b):
    """Hafızaya düzenli giren bilgi türü sustu mu?"""
    if "knowledge_entries" not in b.tablolar:
        return []
    out = []
    for tur, son, gun_sayisi, bosluk in b.db.execute(
            "WITH g AS (SELECT DISTINCT kind, recorded AS d FROM knowledge_entries WHERE recorded <= ?), "
            "f AS (SELECT kind, d, date_diff('day', lag(d) OVER (PARTITION BY kind ORDER BY d), d) AS b FROM g) "
            "SELECT kind, max(d), count(*), max(b) FROM f GROUP BY kind ORDER BY kind", [b.simdi.date()]).fetchall():
        izin = BEKLENEN_GUN.get(tur) or (max(3, 3 * bosluk) if gun_sayisi >= 5 and bosluk else None)
        sessiz = (b.simdi.date() - son).days
        if izin and sessiz > izin and not _degisince_yazilir(b, tur):
            out.append(bulgu("uretim_durdu", tur, "P1" if tur in BEKLENEN_GUN else "P2",
                             f"Hafızaya yeni {TUR_ADI.get(tur, tur)} kaydı girmiyor.",
                             f"son kayıt {son:%d.%m.%Y}, {sessiz} gündür yeni kayıt yok (beklenen en çok {izin} gün)",
                             "Bu bilgiyi üreten motorun çıktısı ve kaynağı incelenmeli."))
    return out


def sessiz_kaynak(b):
    if "source_yield" not in b.tablolar:
        return []
    from app.open_data import HOSTS
    out = []
    for kaynak, ilk, son in b.db.execute("SELECT source, min(run_at), max(CASE WHEN status = 'ok' THEN run_at END) "
                                         "FROM source_yield GROUP BY source ORDER BY source").fetchall():
        izin = SESSIZLIK_GUN.get(kaynak)
        if kaynak not in HOSTS or izin is None or b.simdi - _zaman(ilk) < timedelta(days=izin):
            continue
        if son is None or b.simdi - _zaman(son) > timedelta(days=izin):
            out.append(bulgu("sessiz_kaynak", kaynak, "P2", f"{KAYNAK_ADI.get(kaynak, kaynak)} okunamıyor.",
                             (f"son başarılı okuma {_zaman(son):%d.%m.%Y}" if son else "hiç başarılı okuma yok") + f", sınır {izin} gün",
                             "Kaynağın adresi ve biçimi denetlenmeli."))
    return out


def susan_kaynak(b):
    """Haber kaynağı okunuyor ama bilgi vermiyor (app/kaynak_nobeti.py). Yalnız yeni yazmayan yayıncı burada sayılmaz."""
    r = _oku(b.out / "kaynak-nobeti.json") or {}
    s = r.get("susan") or []
    if not s:
        return []
    say = {}
    for x in s:
        say[x["neden"]] = say.get(x["neden"], 0) + 1
    return [bulgu("susan_kaynak", "kaynaklar", "P2", f"{len(s)} kaynak okunuyor ama bilgi vermiyor.",
                  ", ".join(f"{n}: {a}" for n, a in sorted(say.items())) + ". " + "; ".join(x["ad"] for x in s[:12]),
                  "Kaynağın akış adresi ya da biçimi değişmiş olabilir; izinli başka yolu aranmalı.")]


def donmus_veri(b):
    """Yenilenmesi gereken gün geçtiği hâlde yenilenmeyen veri (config/veri_takvimi.json). Okuma hatası olmasa da görünür."""
    from app import veri_tazele
    if "server_runs" not in b.tablolar:  # yalnız gerçek arşivde anlamlı
        return []
    return [bulgu("donmus_veri", x["id"], "P2", f"{x['ad']} yenilenmiyor.",
                  (f"son veri {x['son'][8:]}.{x['son'][5:7]}.{x['son'][:4]}, {x['gun']} gün geçti" if x["son"] else "veri yok")
                  + f", sınır {x['izin']} gün", x["yapilacak"])
            for x in veri_tazele.gecikenler(b.simdi.date(), b.kosu_dizini.parent.parent)]


def kuyruk(b):
    """Yapay zekâ kuyruğu: sunucunun kendi kuyruğu (GitHub'daki kopya sunucunun işini görmez)."""
    from app.analysis_queue import problems
    r = _oku(b.out / "analysis-queue.json") or {}
    out = []
    if r.get("stale_pending"):
        out.append(bulgu("kuyruk", "bekleyen", "P2", "Yapay zekâ bekleyen işler birikiyor.", problems({**r, "needs_editor": 0})[0],
                         "Sağlayıcı anahtarı, bakiye ve günlük sınır denetlenmeli."))
    if r.get("needs_editor"):
        out.append(bulgu("kuyruk", "editor", "P3", "Yapay zekânın geçemediği işler editör bekliyor.",
                         problems({**r, "stale_pending": 0})[0], "Listedeki işlerin girdisi incelenmeli."))
    return out


def yavas_adim(b):
    out = []
    toplam = sum(b.olcum["sure"].values())
    if toplam > UZUN_DONGU_SN:
        agir = sorted(b.olcum["sure"].items(), key=lambda x: -x[1])[:3]
        out.append(bulgu("yavas_adim", "dongu", "P1", "Döngü çok uzun sürüyor; dört saatte kesilir ve son adımlar çalışmaz.",
                         f"{toplam // 60} dakika; en ağırları: " + ", ".join(f"{b.ad(a)} {s // 60} dk" for a, s in agir),
                         "En ağır adımların iş miktarı azaltılmalı."))
    for adim, sn in sorted(b.olcum["sure"].items()):
        eski = [o["sure"][adim] for _, o in b.olcumler[1:25] if (o.get("sure") or {}).get(adim)]
        if sn >= AGIR_SN and len(eski) >= 5 and sn > 3 * statistics.median(eski):
            out.append(bulgu("yavas_adim", adim, "P3", f"{b.ad(adim)} eskisinden çok daha uzun sürdü.",
                             f"bu kez {sn // 60} dakika, olağan süresi {int(statistics.median(eski)) // 60} dakika",
                             "Tekrarlarsa iş miktarı ve ağ yanıtı incelenmeli."))
    return out


def panel_onayi(b):
    """Editörün paneldeki onayı hedef sayacına ulaşıyor mu? 23 Aralık 2026'ya kadar hiç ulaşmıyordu ve kimse fark etmedi."""
    from app import server_sync
    if not PANEL_KLASORU.exists() or server_sync.panel_onay():
        return []
    return [bulgu("panel_onayi", "", "P1", "Panelde verilen onaylar hedefe sayılamıyor.", "panel onay sayısını vermedi",
                  "Panelin çalıştığı ve güncel sürümde olduğu denetlenmeli.")]


KURALLAR = (hafiza_kaybi, tanimsiz_tablo, arsiv_azaldi, temizlik_durdu, tekrar_is, gunluk_sinir, yapay_zeka, adim_dustu, adim_kirilgan, adim_uykuda, sifir_uretim, eksik_hazine, bozuk_durum, kismi_hata,
            uretim_durdu, sessiz_kaynak, susan_kaynak, donmus_veri, kuyruk, yavas_adim, panel_onayi)


# --- Çalıştırma --------------------------------------------------------------------------------------------------------

def denetle(b, kurallar=KURALLAR):
    out = []
    for kural in kurallar:
        try:
            out += kural(b)
        except Exception as h:  # noqa: BLE001 — bir kuralın hatası ötekileri susturmaz, kendisi raporlanır
            out.append(bulgu("bekci_hatasi", kural.__name__, "P1", f"Bekçinin '{kural.__name__}' denetimi çalışmadı; bu konu şu an izlenmiyor.",
                             f"{type(h).__name__}: {str(h)[:200]}", "Denetim kuralı düzeltilmeli."))
    return sorted(out, key=lambda x: (x["oncelik"], x["kimlik"]))


def cumle(x):
    """Bulgunun insan için cümlesi; panel ve uyarı kaydı aynı metni gösterir."""
    return " ".join([x["ne"], f"{x['kanit'][:1].upper()}{x['kanit'][1:]}.", *(["Daha önce düzelmişti, yeniden oluştu."] if x["tekrar"] else []),
                     "Sistem onardı." if x["onarildi"] else f"Yapılacak: {x['yapilacak']}"])


def _isle(db, bulgular, kosu, olcum, simdi):
    """Geçmişe yazar; her bulguya ne zamandır açık olduğunu ve yeniden oluşup oluşmadığını ekler."""
    gecmis = kusur_kaydi.gecmis(db, KAYNAK)
    for x in bulgular:
        ilk = simdi
        for zaman, durum in reversed(gecmis.get(x["kimlik"], [])):
            if durum != "gözleniyor":
                break
            ilk = zaman
        x["ilk"] = ilk.isoformat(timespec="minutes")
        x["tekrar"] = any(durum != "gözleniyor" for _, durum in gecmis.get(x["kimlik"], []))
        if x["tekrar"] and x["oncelik"] in ("P2", "P3"):
            x["oncelik"] = f"P{int(x['oncelik'][1]) - 1}"
        x["cumle"] = cumle(x)
    ozet = kusur_kaydi.otomatik_yaz(db, [{k: x[k] for k in ("kimlik", "kural", "konu", "oncelik", "ne", "yapilacak", "kusur")}
                                         for x in bulgular], KAYNAK, simdi)
    db.execute(OLCUM_DDL)
    db.execute("INSERT OR REPLACE INTO motor_olcum VALUES (?, ?)", [kosu, json.dumps(olcum, ensure_ascii=False)])
    return ozet


def calistir(out, arsiv, kosu, onceki=None, kosular=None, dongu=DONGU, simdi=None, kurallar=KURALLAR):
    hafiza = dongu_hafizasi.devral(arsiv, [onceki]) if onceki and Path(onceki).is_file() else None
    with open_archive_db(str(arsiv)) as db:
        b = Baglam(db, out, kosu, arsiv=arsiv, onceki=onceki, kosular=kosular, dongu=dongu, simdi=simdi)
        b.hafiza = hafiza
        bulgular = denetle(b, kurallar)
        ozet = _isle(db, bulgular, b.kosu, b.olcum, b.simdi)
        rapor = {"ts": b.simdi.strftime("%Y%m%dT%H%M%SZ"), "kosu": b.kosu, "denetlenen_kural": len(kurallar), "denetlenen_adim": len(b.adimlar),
                 "bulgular": bulgular, "duzelen": ozet["duzelen"], "olcum": b.olcum, "yapay_zeka": ai_kopru.ozet(db, b.simdi),
                 "ikinci_denemede_duzelen": {ad: h["hata"] for ad, h in b.hatalar.items() if not h["kod"]}, "publish_enabled": False}
        db.execute(RAPOR_DDL)
        db.execute("DELETE FROM bekci_raporu")  # yalnız son rapor; geçmiş defect_log içindedir
        db.execute("INSERT INTO bekci_raporu VALUES (?, ?)", [b.kosu, json.dumps(rapor, ensure_ascii=False)])
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "motor-bekcisi.json").write_text(json.dumps(rapor, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return rapor


def main(argv=None):
    p = argparse.ArgumentParser(description="Motorların kusurunu ara, güvenli olanı onar, raporla (veri silmez, yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--arsiv", required=True)
    p.add_argument("--kosu", required=True, help="bu koşunun klasörü (steps.txt, baseline.duckdb)")
    p.add_argument("--onceki", help="önceki döngünün arşivi: kopan hafıza satırları buradan geri taşınır")
    p.add_argument("--kosular", help="koşu klasörleri (henüz GitHub'a işlenmemiş geçmiş)")
    a = p.parse_args(argv)
    r = calistir(a.cikti, a.arsiv, a.kosu, a.onceki, a.kosular)
    print("MOTOR_BEKCISI " + json.dumps({"bulgu": len(r["bulgular"]), "duzelen": len(r["duzelen"]),
                                         "liste": [f"{x['oncelik']} {x['kimlik']}" for x in r["bulgular"]]}, ensure_ascii=False))
    return r


if __name__ == "__main__":
    main()
