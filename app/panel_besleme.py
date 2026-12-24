"""Son halka: yapay zekânın yazdığı ve denetimden geçen yazılar panelin onay kuyruğuna kendiliğinden düşer.

Panel süreci, döngünün arşivinden 15 dakikada bir alınan salt okunur anlık görüntüyü okur (döngü kullanıcısı panel
veritabanına yazamaz; yetki ayrımı korunur). Kuyruğa yalnız güncel biçimdeki yazı girer (app/makale.py):

- yazi: hazinedeki bir araştırmanın yazısı (app/yazi_masasi.py);
- cozum: bir çiftçi sorununun yazısı (app/cozum_uretici.py).

Kurallar: kayıt her zaman "onay_bekliyor" ve kaynak doğrulaması "bekliyor" (çelişki varsa "uyari") girer; hiçbir kayıt
kendiliğinden onaylanmaz ya da yayımlanmaz. Aynı kayıt bir kez girer: editör reddetse ya da silse de geri gelmez.
Bekleyen, onaylanan ya da yayımlanan bir yazıyla aynı konuda en az iki ortak yayını olan yazı girmez (23 Aralık 2026).
Onay bekleyen otomatik kayıt sayısı sınırlıdır; kalanlar editör kuyruğu boşalttıkça girer (kayıt kaybolmaz). Editörün istediği düzeltme beklemez.
Eski soru-cevap biçimindeki otomatik yazılar panelden silinir (editör isteği, 22 Aralık 2026). Onaylanan, yayımlanan ya da editörün
düzelttiği yazıya ve elle eklenen kayda ilişilmez; silinen metnin kopyası `silinen_yazilar` tablosunda kalır, panelde görünmez.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import difflib
from functools import lru_cache
import hashlib
import json
import logging
import os
import re
import threading
from urllib.parse import urlsplit

from app import hafiza_raporu, makale, model_router, panel_backend, panel_rbac, yazi_suzgeci
from app.arastirma_kuyrugu import SORUN_DOSYASI
from app.comparison.draft import sentences
from app.consistency import open_archive_db

BOT = panel_rbac.Actor(user_id="sistem", username="agroengine-otomatik", full_name="AgroEngine (otomatik)",
                       role="sistem", auth_type="internal")
ACIK_SINIR = 50
DENEME, DENEME_SINIR = ("yazi|deneme|", "yazi|gelecek|"), 10  # kendi deneme önerilerimizin ayrı yeri: panel hazır araştırma yazılarıyla doluyken de editöre ulaşır
ARALIK_SN = 300
KAYNAK_SATIRI = re.compile(r"https?://\S+")
log = logging.getLogger("agroengine.panel_besleme")

SILME_NEDENI = "Editör isteği (22 ve 23 Aralık 2026): eski biçimdeki yazılar (soru-cevap; öz, anahtar kelime ve yöntem bölümlü) panelden silindi"
DDL = ("CREATE TABLE IF NOT EXISTS otomatik_besleme (icerik_id TEXT PRIMARY KEY, konu TEXT NOT NULL, "
       "tur TEXT NOT NULL, eklendi TEXT NOT NULL, bicim TEXT NOT NULL DEFAULT '')",
       "CREATE TABLE IF NOT EXISTS silinen_yazilar (icerik_id TEXT PRIMARY KEY, silindi TEXT NOT NULL, icerik TEXT NOT NULL)")


def etkin() -> bool:
    return os.environ.get("PANEL_OTOMATIK_BESLEME", "0").strip() == "1"


def _json(deger):
    try:
        return json.loads(deger) if isinstance(deger, str) else deger
    except json.JSONDecodeError:
        return None


def _denetim_notu(denetim) -> str:
    d = denetim or {}
    sorunlar = "; ".join(str(x) for x in d.get("issues") or [])
    ad = "Yapay zekâ denetimi (yazan sağlayıcının ikinci bakışı, bağımsız değil)" if d.get("bagimsiz") is False else "Bağımsız yapay zekâ denetimi"
    yedek = " Asıl denetçi cevap vermediği için yedek model denetledi; dikkatle okuyun." if d.get("reviewer") == model_router.YEDEK else ""
    if "ikinci_denetci" in d:
        yedek = " İki ayrı model denetledi." if d["ikinci_denetci"] else " İkinci denetçi cevap vermedi; bir model denetledi."
    return f"{ad}: {d.get('verdict') or 'yapılmadı'}" + (f" ({sorunlar})" if sorunlar else "") + "." + yedek


def _icerik(tur, konu, surum, **alanlar) -> dict:
    kimlik = "oto_" + hashlib.sha256(f"{tur}|{konu}|{surum}".encode()).hexdigest()[:20]
    return {"id": kimlik, "tur": tur, "konu": f"{tur}|{konu}", **alanlar}


def _kurum(kaynaklar) -> str:
    return ", ".join(sorted({urlsplit(k).hostname or "" for k in kaynaklar} - {""}))[:240]


def _akici(metin: str) -> str:
    """Ara başlıksız metin; en sondaki kaynakça olduğu gibi kalır."""
    govde, ayrac, kaynakca = metin.partition("\n\nKaynaklar\n")
    return makale.basliksiz(govde) + ayrac + kaynakca


def yazi_icerigi(anahtar: str, girdi: str, sonuc: dict, tarih: str, tur: str = "yazi") -> dict | None:
    """Süzgeç ve bağımsız denetimden geçen yazı. Başka biçimdeki sonuç panele girmez."""
    kaynaklar = [k for k in sonuc.get("kaynaklar") or [] if isinstance(k, str)]
    if (sonuc.get("bicim") != makale.BICIM or sonuc.get("status") != "editor_review"
            or not sonuc.get("govde") or not sonuc.get("baslik") or not kaynaklar):
        return None
    iliski = sonuc.get("iliski") or {}
    celiski = iliski.get("durum") == "celisiyor"
    notlar = [f"Hazinedeki önceki bilgiyle çelişiyor: {iliski.get('aciklama') or 'ayrıntı yok'}."] if celiski else []
    notlar += [_denetim_notu(sonuc.get("denetim")), makale.OZET_NOTU]
    if sonuc.get("temel_girdi"):
        notlar.insert(0, "Düzeltme isteğiniz üzerine yeniden yazıldı.")
    if sonuc.get("deneme_plani"):
        notlar.insert(0, "Kendi hipotezimizden doğan deneme önerisidir; fikir henüz sınanmadı. Sahada uygulanacak plan Çukurova değerlendirmesi alanındadır.")
    if sonuc.get("senaryo"):
        notlar.insert(0, "Sistemin kendi yazdığı gelecek senaryosudur; olasılıktır, tahmin ya da bulgu değildir.")
    if sonuc.get("cikarilan_cumleler"):
        notlar.append(f"Denetimden geçmediği için çıkarılan cümle: {len(sonuc['cikarilan_cumleler'])}; geçişleri okurken kontrol edin.")
    notlar += [f"Üslup: {x}." for x in sonuc.get("uslup_notu") or []] + [f"{x.rstrip('.')}." for x in sonuc.get("editor_notlari") or []]
    if sonuc.get("oneriler"):
        notlar.append("Araştırmaya dayanmayan, yapay zekânın önerdiği maddeler: " + "; ".join(map(str, sonuc["oneriler"])) + ".")
    bolum = [f"{b} {', '.join(map(str, k))}" for b, k in sonuc.get("bolum_kaynaklari") or [] if k]
    if bolum:
        notlar.append("Bölümlerin kaynak numaraları: " + "; ".join(bolum) + ".")
    return _icerik(tur, anahtar, girdi, title=str(sonuc["baslik"])[:300], country=yazi_suzgeci.ulke_adi(sonuc.get("ulke")),
                   source_org=_kurum(kaynaklar), source_url=kaynaklar[0], published_date=str(sonuc.get("yil") or ""),
                   category=str(sonuc.get("kategori") or "Araştırma yazısı"), screen="research", summary=_akici(sonuc["govde"]),
                   tr_cukurova_eval=str(sonuc.get("deneme_plani") or sonuc.get("senaryo") or sonuc.get("turkiye") or ""), source_verification="uyari" if celiski else "bekliyor",
                   source_verification_note=" ".join(notlar), ingested_at=tarih, bicim=sonuc["bicim"], duzeltme=bool(sonuc.get("temel_girdi")))


def _yer(konu) -> str:
    """Kaydın panelde sayıldığı yer: deneme önerisi ve gelecek senaryosu ayrı ayrı, kalan her şey birlikte."""
    return next((d for d in DENEME if str(konu or "").startswith(d)), "")


def adaylar(arsiv) -> list[dict]:
    """Anlık görüntüdeki onaya hazır kayıtlar, en yenisi önce. Arşiv yalnız okunur."""
    cikti = []
    with open_archive_db(arsiv, read_only=True) as db:
        db.execute("SET memory_limit='200MB'")
        db.execute("SET threads=1")
        tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if "analysis_queue" in tablolar:
            for tur, konu, girdi, sonuc, tarih in db.execute(
                    "SELECT kind, subject, input_key, result, updated_at FROM analysis_queue "
                    "WHERE kind IN ('yazi', 'cozum') AND status='done'").fetchall():
                sonuc = _json(sonuc)
                if isinstance(sonuc, dict):
                    cikti.append(yazi_icerigi(konu, girdi, sonuc, str(tarih), tur))
    return sorted((c for c in cikti if c), key=lambda c: (c["ingested_at"], c["id"]), reverse=True)


ALANLAR = ("id", "title", "country", "source_org", "source_url", "published_date", "ingested_at", "category", "screen",
           "summary", "tr_cukurova_eval", "source_verification", "source_verification_note")


def _hazirla(con) -> None:
    for komut in DDL:
        con.execute(komut)
    if "bicim" not in {r[1] for r in con.execute("PRAGMA table_info(otomatik_besleme)")}:  # 22 Aralık 2026 öncesi panel
        con.execute("ALTER TABLE otomatik_besleme ADD COLUMN bicim TEXT NOT NULL DEFAULT ''")


def _eskileri_sil(con) -> int:
    """Bugünkü biçimde olmayan otomatik yazılar silinir (soru-cevap; "Öz, Anahtar kelimeler, Materyal ve yöntem" bölümlü makale); kopyası ve denetim kaydı kalır. Metni değiştirilen (version > 1), onaylanan ve
    yayımlanan yazı kalır. Silinen yazı `otomatik_besleme` kaydı durduğu için geri gelmez."""
    eski = con.execute("SELECT c.* FROM otomatik_besleme b JOIN contents c ON c.id = b.icerik_id WHERE b.bicim != ? AND c.version = 1 "
                       "AND c.status NOT IN ('onaylandi', 'yayimlandi')", [makale.BICIM]).fetchall()
    for r in eski:
        con.execute("INSERT OR IGNORE INTO silinen_yazilar VALUES (?, ?, ?)", (r["id"], panel_rbac._iso_utc(), json.dumps(dict(r), ensure_ascii=False)))
        con.execute("DELETE FROM contents WHERE id = ?", (r["id"],))
        panel_rbac._record_audit(con, actor=BOT, action_type="content_delete", content_id=r["id"], previous_state=r["status"],
                                 new_state="deleted", reason=SILME_NEDENI)
    return len(eski)


def _basliklari_sil(con) -> int:
    """Onay bekleyen, elle düzenlenmemiş otomatik yazının ara başlıkları silinir (editör, 23 Aralık 2026). Önceki metin sürüm geçmişinde kalır."""
    n = 0
    for r in con.execute("SELECT c.* FROM otomatik_besleme b JOIN contents c ON c.id = b.icerik_id WHERE b.bicim = ? AND c.version = 1 "
                         "AND c.status = 'onay_bekliyor'", [makale.BICIM]).fetchall():
        yeni = _akici(r["summary"])
        if yeni == r["summary"]:
            continue
        con.execute("UPDATE contents SET summary = ?, version = 2, updated_at = ? WHERE id = ?", (yeni, panel_rbac._iso_utc(), r["id"]))
        panel_rbac._save_version(con, con.execute("SELECT * FROM contents WHERE id = ?", (r["id"],)).fetchone(), BOT, "Ara başlıklar silindi; cümleler değişmedi")
        panel_rbac._record_audit(con, actor=BOT, action_type="content_edit", content_id=r["id"], previous_state=r["status"], new_state=r["status"],
                                 reason="Ara başlıklar silindi (editör isteği, 23 Aralık 2026)")
        n += 1
    return n


def _oncekini_arsivle(con, konu: str, simdi: str) -> None:
    """Düzeltme istenen eski sürüm, yenisi kuyruğa girince arşive kalkar; metni ve geçmişi durur. Elle düzeltilmekte olana dokunulmaz."""
    for r in con.execute("SELECT c.id FROM otomatik_besleme b JOIN contents c ON c.id = b.icerik_id WHERE b.konu = ? AND c.status = 'duzeltme_istendi'", [konu]).fetchall():
        neden = "Düzeltme isteği üzerine yazılan yeni sürüm onay kuyruğuna girdi"
        con.execute("UPDATE contents SET status = 'arsivlendi', last_reason = ?, updated_at = ? WHERE id = ?", (neden, simdi, r["id"]))
        panel_rbac._record_audit(con, actor=BOT, action_type="content_archive", content_id=r["id"], previous_state="duzeltme_istendi", new_state="arsivlendi", reason=neden)


def besle(arsiv=None, acik_sinir: int = ACIK_SINIR) -> dict:
    """Yeni kayıtları onay kuyruğuna ekler. Tekrar çalıştırmak güvenlidir."""
    arsiv = arsiv or panel_backend._research_db_path()
    rapor = {"eklenen": 0, "zaten_var": 0, "sirada": 0, "tekrar": 0, "silinen": 0, "basliksiz": 0, "publish_enabled": False}
    if not os.path.isfile(arsiv):
        return {**rapor, "durum": "arşiv yok"}
    hazir = adaylar(arsiv)
    with panel_rbac.rbac_db() as con:
        _hazirla(con)
        con.execute("BEGIN IMMEDIATE")
        rapor["silinen"], rapor["basliksiz"] = _eskileri_sil(con), _basliklari_sil(con)
        gorulen = {r[0] for r in con.execute("SELECT icerik_id FROM otomatik_besleme")}
        # Aynı konunun önceki sürümü hâlâ karar bekliyorsa yenisi sırada kalır.
        acik = [r[0] for r in con.execute("SELECT b.konu FROM otomatik_besleme b JOIN contents c ON c.id = b.icerik_id "
                                          "WHERE c.status = 'onay_bekliyor'")]
        yazilar = [(r["id"], r["title"], KAYNAK_SATIRI.findall(r["summary"] or ""), r["konu"]) for r in con.execute(
            "SELECT c.id, c.title, c.summary, b.konu FROM contents c LEFT JOIN otomatik_besleme b ON b.icerik_id = c.id "
            "WHERE c.status NOT IN ('reddedildi', 'arsivlendi')").fetchall()]
        for c in hazir:
            if c["id"] in gorulen:
                rapor["zaten_var"] += 1
                continue
            # Editörün istediği düzeltme yeni iş değildir, eski sürümün yerine geçer: sınır doluyken de girer (24 Aralık 2026).
            deneme = _yer(c["konu"])
            dolu = sum(_yer(k) == deneme for k in acik) >= (DENEME_SINIR if deneme else acik_sinir)
            if c["konu"] in acik or (dolu and not c["duzeltme"]):
                rapor["sirada"] += 1
                continue
            # Editörün istediği düzeltme kendi eski sürümüyle çakışmaz.
            oteki = [y[:3] for y in yazilar if not (c["duzeltme"] and y[3] == c["konu"]) and _yer(y[3]) == deneme]
            if yazi_suzgeci.cakisan(c["title"], KAYNAK_SATIRI.findall(c["summary"]), oteki):
                rapor["tekrar"] += 1
                continue
            simdi = panel_rbac._iso_utc()
            con.execute(
                f"INSERT INTO contents ({', '.join(ALANLAR)}, status, created_by, editor_username, approver_username, "
                f"last_reason, version, created_at, updated_at) VALUES ({', '.join('?' * len(ALANLAR))}, "
                "'onay_bekliyor', ?, ?, '', '', 1, ?, ?)",
                [c[a] for a in ALANLAR] + [BOT.username, BOT.username, simdi, simdi])
            satir = con.execute("SELECT * FROM contents WHERE id = ?", (c["id"],)).fetchone()
            panel_rbac._save_version(con, satir, BOT, "Yapay zekâ kaydı; otomatik onaya sunuldu")
            panel_rbac._record_audit(con, actor=BOT, action_type="content_auto_submit", content_id=c["id"],
                                     new_state="onay_bekliyor", reason=f"Otomatik besleme: {c['konu']}"[:500])
            con.execute("INSERT INTO otomatik_besleme (icerik_id, konu, tur, eklendi, bicim) VALUES (?, ?, ?, ?, ?)",
                        (c["id"], c["konu"], c["tur"], simdi, c["bicim"]))
            if c["duzeltme"]:
                _oncekini_arsivle(con, c["konu"], simdi)
            acik.append(c["konu"])
            yazilar.append((c["id"], c["title"], KAYNAK_SATIRI.findall(c["summary"]), c["konu"]))
            rapor["eklenen"] += 1
    return rapor


def cozum_hedefi() -> dict:
    """Asıl hedef (config/targets.json, solved_problems): kaç çiftçi sorununun yazısı panele geldi, kaçını editör onayladı."""
    toplam = len(json.loads(SORUN_DOSYASI.read_text(encoding="utf-8"))["sorunlar"])
    with panel_rbac.rbac_db() as con:
        _hazirla(con)
        satirlar = con.execute("SELECT b.konu, c.status FROM otomatik_besleme b LEFT JOIN contents c ON c.id = b.icerik_id "
                               "WHERE b.tur = 'cozum' AND b.konu NOT LIKE 'cozum|bulunan-%' "
                               "AND (b.bicim = ? OR c.id IS NOT NULL)", [makale.BICIM]).fetchall()
    return {"sorun": toplam, "yazi": len({k for k, _ in satirlar}),
            "onayli": len({k for k, durum in satirlar if durum in ("onaylandi", "yayimlandi")})}


def onay_sayisi() -> dict:
    """Editörün onayladığı otomatik yazılar, gün gün sayı (metin, kimlik ve kullanıcı adı yok). Yazının son kararı onaysa sayılır.
    Döngü bunu okur, hedef raporu haftalık onayı buradan sayar (app/target_progress.py)."""
    with panel_rbac.rbac_db() as con:
        _hazirla(con)
        kararlar = con.execute("SELECT tur, substr(at, 1, 10) AS gun, count(*) AS n FROM (SELECT a.action_type AS tur, a.created_at AS at, "
                               "row_number() OVER (PARTITION BY a.content_id ORDER BY a.rowid DESC) AS sira FROM audit_log a "
                               "JOIN otomatik_besleme b ON b.icerik_id = a.content_id "
                               "WHERE a.action_type IN ('content_approve', 'content_reject', 'content_request_revision', 'content_delete')) "
                               "WHERE sira = 1 GROUP BY 1, 2 ORDER BY 2").fetchall()
        bekleyen = con.execute("SELECT count(*) FROM contents WHERE status = 'onay_bekliyor'").fetchone()[0]
    say = lambda tur: sum(n for t, _, n in kararlar if t == tur)
    return {"gunler": {g: n for t, g, n in kararlar if t == "content_approve"}, "bekleyen": bekleyen,
            "kararlar": {"onay": say("content_approve"), "duzeltme": say("content_request_revision"), "ret": say("content_reject")}}


def duzeltme_istekleri() -> list[dict]:
    """Editörün düzeltme istediği ve henüz elle düzeltilmemiş otomatik yazılar; konu başına en son istek. Döngü okur (app/duzeltme_istegi.py)."""
    with panel_rbac.rbac_db() as con:
        _hazirla(con)
        satirlar = con.execute("SELECT b.konu, c.id, c.summary, a.reason, max(a.rowid) AS sira FROM otomatik_besleme b "
                               "JOIN contents c ON c.id = b.icerik_id JOIN audit_log a ON a.content_id = c.id "
                               "WHERE c.status = 'duzeltme_istendi' AND a.action_type = 'content_request_revision' "
                               "GROUP BY c.id ORDER BY sira").fetchall()
    return list({r["konu"]: {"konu": r["konu"], "kimlik": f"{r['id']}-{r['sira']}", "gerekce": r["reason"],
                             "metin": r["summary"].partition("\n\nKaynaklar\n")[0]} for r in satirlar}.values())


KARAR = {"content_approve": "onay", "content_request_revision": "duzeltme", "content_reject": "ret"}
EN_COK_KARAR, EN_COK_ELLE = 1000, 20


def editor_kararlari() -> dict:
    """Editörün bütün kararları, eskiden yeniye (kullanıcı adı yok), ve elle değiştirdiği cümleler. Döngü okur (app/editor_hafizasi.py)."""
    with panel_rbac.rbac_db() as con:
        _hazirla(con)
        satirlar = con.execute("SELECT a.action_type AS tur, a.reason, substr(a.created_at, 1, 10) AS gun, coalesce(c.title, '') AS baslik, "
                               "coalesce(b.konu, '') AS konu FROM audit_log a LEFT JOIN contents c ON c.id = a.content_id "
                               "LEFT JOIN otomatik_besleme b ON b.icerik_id = a.content_id WHERE a.actor_id != ? AND a.action_type IN "
                               "('content_approve', 'content_reject', 'content_request_revision') ORDER BY a.seq DESC LIMIT ?", [BOT.user_id, EN_COK_KARAR]).fetchall()
        surumler = con.execute("SELECT content_id, summary, changed_by FROM content_versions ORDER BY content_id, seq").fetchall()
    return {"kararlar": [{"konu": r["konu"], "baslik": r["baslik"], "karar": KARAR[r["tur"]], "gun": r["gun"],
                          "gerekce": "" if r["tur"] == "content_approve" else r["reason"]} for r in reversed(satirlar)],
            "ornekler": _elle_duzeltmeler(surumler)[-EN_COK_ELLE:]}


def _elle_duzeltmeler(surumler) -> list[dict]:
    """Editörün değiştirdiği cümleler: önceki ve sonraki hâli. Baştan yazılan ya da yalnız noktalaması değişen cümle örnek sayılmaz."""
    out = []
    for a, b in zip(surumler, surumler[1:]):
        if a["content_id"] != b["content_id"] or b["changed_by"] == BOT.username or a["summary"] == b["summary"]:
            continue
        once, sonra = (sentences(x["summary"].partition("\n\nKaynaklar\n")[0]) for x in (a, b))
        for islem, i, i2, j, j2 in difflib.SequenceMatcher(None, once, sonra, autojunk=False).get_opcodes():
            if islem == "replace" and i2 - i == j2 - j:
                out += [{"once": x, "sonra": y} for x, y in zip(once[i:i2], sonra[j:j2])
                        if 0.3 <= difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() <= 0.97]
    return out


@lru_cache(maxsize=1)
def _hafiza_raporu(arsiv: str, damga: int, bugun: date) -> dict:
    return hafiza_raporu.rapor(arsiv, bugun)


def hafiza() -> dict | None:
    """Hafıza raporu (app/hafiza_raporu.py), panelin anlık görüntüsünden; görüntü ya da gün değişince yeniden hesaplanır."""
    arsiv = panel_backend._research_db_path()
    if not arsiv.is_file():
        return None
    try:
        return _hafiza_raporu(str(arsiv), arsiv.stat().st_mtime_ns, datetime.now(timezone.utc).date())
    except Exception as e:  # rapor hatası paneli düşürmez; panelde "hazırlanamadı" görünür
        log.warning("HAFIZA_RAPORU hata: %s: %s", type(e).__name__, str(e)[:200])
        return None


def _dongu(dur: threading.Event) -> None:
    son = None
    while not dur.is_set():
        try:
            arsiv = panel_backend._research_db_path()
            damga = arsiv.stat().st_mtime_ns if arsiv.is_file() else None
            if damga is not None:
                rapor = besle(arsiv)
                if rapor["eklenen"] or rapor["silinen"] or damga != son:
                    log.warning("PANEL_BESLEME %s", json.dumps(rapor, ensure_ascii=False))
                son = damga
        except Exception as e:  # besleme hatası paneli düşürmez; sonraki turda yeniden denenir
            log.warning("PANEL_BESLEME hata: %s: %s", type(e).__name__, str(e)[:200])
        dur.wait(ARALIK_SN)


def baslat() -> threading.Event | None:
    """Panel açılırken çağrılır; PANEL_OTOMATIK_BESLEME=1 değilse çalışmaz."""
    if not etkin():
        return None
    dur = threading.Event()
    threading.Thread(target=_dongu, args=(dur,), name="panel-besleme", daemon=True).start()
    return dur
