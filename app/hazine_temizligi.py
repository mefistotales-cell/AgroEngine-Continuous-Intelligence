"""Hazine temizliği: bilgi olmayan satır kalıcı hazinede birikmesin.

Editör isteği (22 Aralık 2026): "Temizlik yap, temizle bilgi hazinesine gereksiz şeyleri." O günkü ölçümde bilgi tablosunun
55.435 satırının 18.726'sı "bu kaynak bugün okundu mu" kaydıydı; ayrıca genel basının altın kuru ve seçim haberleri, haber
başlığından türetilmiş "Türkiye karşılığı bulunamadı" satırları ve Çukurova Defteri'ne taşınmış borsa fiyatları vardı.

Kural: bir satır ancak aslı başka yerde duruyorsa ya da hiç bilgi taşımıyorsa silinir.

- `okuma_kaydi`: kaynağın o gün okunup okunmadığı. Ayrıntısı `server_source_status` tablosunda durur.
- `karsiligi_bulunamadi`: başlık eşleştirmesinden türetilen "Türkiye karşılığı bulunamadı" satırı. Haberin kendisi kalır.
- `kanitsiz_oneri`: sistemin kendi yazdığı, kanıtı olmayan öneri taslağı.
- `konu_disi_haber`: app/konu_kapisi.py `haber_disi` kuralının elediği haber. Ham hâli `intake_versions` tablosunda durur.
- `borsa_fiyati`: borsa ve hal fiyatı Çukurova Defteri deposundadır (AGENTS.md madde 13).

Editörün kaydına, kararına ve editörün karar verdiği konunun kaydına dokunulmaz. Kaynaklı araştırma, teknoloji, politika ve ölçüm
silinmez; konu dışı araştırma geri çekilir (app/konu_kapisi.py `geri_cek`). Silinen satır data dalının geçmişinde ve yedekte durur.

Çalıştığı yer: kalıcı arşiv Parquet'e yazılmadan hemen önce (`app.hazine_store parquet-yaz`). Aynı satırlar yazarken de elendiği
için geri gelmez. Yaptığı iş `temizlik_kaydi` tablosuna yazılır; bekçi (app/motor_bekcisi.py) satır azalmasını bu kayıtla
karşılaştırır, açıklanamayan azalma yine alarm verir. Haber kuralı beklenmedik ölçüde çok satır tutarsa o sınıf hiç silinmez.
"""
from __future__ import annotations

from datetime import date
import json

from app import konu_kapisi
from app.consistency import open_archive_db

V2_KATMAN = "Veri temizleme ve doğrulama"
DDL = ("CREATE TABLE IF NOT EXISTS temizlik_kaydi (gun DATE, tablo VARCHAR, sinif VARCHAR, satir BIGINT, durum VARCHAR, neden VARCHAR, "
       "PRIMARY KEY (gun, tablo, sinif))")
EN_COK_HABER_PAYI = 0.20  # 22 Aralık 2026 ölçümü: haberlerin %11'i konu dışı
NEDEN = {"okuma_kaydi": "kaynağın o gün okunup okunmadığı; ayrıntısı kaynak sağlık günlüğünde",
         "karsiligi_bulunamadi": "haber başlığından türetilmiş 'Türkiye karşılığı bulunamadı' satırı; haberin kendisi duruyor",
         "kanitsiz_oneri": "sistemin yazdığı, kanıtı olmayan öneri taslağı",
         "konu_disi_haber": "tarım dışı ya da içeriksiz haber başlığı; ham kaydı haber arşivinde duruyor",
         "borsa_fiyati": "borsa ve hal fiyatı Çukurova Defteri deposunda tutuluyor"}
_METIN = "json_extract_string(payload, '$.{}')".format


def _korunan(db):
    """Editörün karar verdiği konuların anahtarları: o konunun sistem kayıtları da geçmiş olarak kalır."""
    return [str(k).removeprefix("draft-") for (k,) in db.execute(
        "SELECT DISTINCT key FROM knowledge_entries WHERE origin IN ('editor', 'curated')").fetchall()]


def _yapisal(db, korunan):
    """Biçiminden tanınan satırlar: (sınıf, tablo, koşul, parametreler). Öneri, bağlı olduğu eksikten önce silinir."""
    eksik = f"kind = 'institutional_gap' AND origin = 'system' AND {_METIN('type')} = 'practice_absent'"
    serbest = "NOT list_contains(?::VARCHAR[], key)"
    cekilen = [k for (tur, k) in _geri_cekilenler() if tur == "market_price"]
    return [
        ("okuma_kaydi", "knowledge_entries", "kind = 'source_reliability' AND origin = 'system' AND "
         "list_sort(json_keys(payload)) = ['fetch', 'items', 'observed', 'source']", []),
        ("kanitsiz_oneri", "knowledge_entries", f"kind = 'recommendation_outcome' AND origin = 'system' AND {serbest} AND "
         f"({_METIN('status')} = 'öneri için kanıt yetersiz' OR key IN (SELECT key FROM knowledge_entries WHERE {eksik}))", [korunan]),
        ("karsiligi_bulunamadi", "knowledge_entries", f"{eksik} AND {serbest}", [korunan]),
        ("borsa_fiyati", "knowledge_entries", "kind = 'market_price' AND list_contains(?::VARCHAR[], key)", [cekilen]),
        ("borsa_fiyati", "open_data_records", "source LIKE '%Ticaret Borsası'", []),
    ]


def _geri_cekilenler():
    from app import knowledge
    return knowledge.geri_cekilenler()


def konu_disi_haberler(db):
    """(silinecek haber anahtarları, bakılan haber sayısı). Karar son sürümün başlığına göredir; bir sürümünde ürün bulunmuş yayın
    başka alanın yayını sayılmaz."""
    baslik, yayinci, urunlu = {}, {}, set()
    for key, payload in db.execute("SELECT key, payload FROM knowledge_entries WHERE kind = 'development' AND origin = 'intake' "
                                   "ORDER BY recorded, digest").fetchall():
        p = json.loads(payload) if isinstance(payload, str) else payload
        baslik[key], yayinci[key] = p.get("title"), p.get("publisher")
        if p.get("subjects"):
            urunlu.add(key)
    return [k for k, b in baslik.items() if konu_kapisi.haber_disi(b, konu_kapisi.kaynak(yayinci[k]), k in urunlu)], len(baslik)


def _yaz(db, gun, tablo, sinif, satir, durum="tamam", neden=None):
    db.execute(DDL)
    db.execute("INSERT INTO temizlik_kaydi VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO UPDATE SET satir = temizlik_kaydi.satir + excluded.satir, "
               "durum = excluded.durum, neden = excluded.neden", [gun, tablo, sinif, satir, durum, neden or NEDEN.get(sinif, "")])


def temizle(db_path, gun=None) -> dict:
    """Gereksiz satırları siler. → {"silinen": {sınıf: satır}, "durdurulan": {sınıf: neden}, "kalan": bilgi satırı}. Yinelenebilir."""
    gun, silinen, durdurulan = str(gun or date.today()), {}, {}
    with open_archive_db(str(db_path)) as db:
        tablolar = {r[0] for r in db.execute("SHOW TABLES").fetchall()}
        if "knowledge_entries" not in tablolar:
            return {"silinen": {}, "durdurulan": {}, "kalan": 0}
        db.execute("BEGIN TRANSACTION")
        try:
            for sinif, tablo, kosul, deger in _yapisal(db, _korunan(db)):
                if tablo not in tablolar:
                    continue
                n = db.execute(f"DELETE FROM {tablo} WHERE {kosul}", deger).fetchone()[0]
                if n:
                    silinen[sinif] = silinen.get(sinif, 0) + n
                    _yaz(db, gun, tablo, sinif, n)
            anahtar, bakilan = konu_disi_haberler(db)
            if len(anahtar) > max(50, EN_COK_HABER_PAYI * bakilan):
                durdurulan["konu_disi_haber"] = f"{bakilan} haberin {len(anahtar)} tanesi konu dışı sayıldı; beklenenden çok, kural incelenmeli"
                _yaz(db, gun, "knowledge_entries", "konu_disi_haber", 0, "durduruldu", durdurulan["konu_disi_haber"])
            elif anahtar:
                n = db.execute("DELETE FROM knowledge_entries WHERE kind = 'development' AND origin = 'intake' AND key IN (SELECT unnest(?::VARCHAR[]))",
                               [anahtar]).fetchone()[0]
                silinen["konu_disi_haber"] = n
                _yaz(db, gun, "knowledge_entries", "konu_disi_haber", n)
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        kalan = db.execute("SELECT count(*) FROM knowledge_entries").fetchone()[0]
    return {"silinen": silinen, "durdurulan": durdurulan, "kalan": kalan}


def dene(db_path, gun=None) -> dict:
    """`temizle`, ama hatası arşiv yazımını durdurmaz: hata `temizlik_kaydi` tablosuna yazılır, bekçi sunucuda görür."""
    try:
        return temizle(db_path, gun)
    except Exception as h:  # noqa: BLE001 — temizlik yapılamazsa yeni bilgi yine de kalıcı arşive yazılmalı
        hata = f"{type(h).__name__}: {str(h)[:300]}"
        try:
            with open_archive_db(str(db_path)) as db:
                _yaz(db, str(gun or date.today()), "knowledge_entries", "temizlik", 0, "hata", hata)
        except Exception as h2:  # noqa: BLE001
            hata += f"; hata kaydı da yazılamadı: {type(h2).__name__}"
        return {"silinen": {}, "durdurulan": {}, "hata": hata}


def temizlenen(db) -> dict:
    """Tablo → bugüne kadar temizlenen satır. Bekçi, azalan satırı bununla açıklar."""
    if "temizlik_kaydi" not in {r[0] for r in db.execute("SHOW TABLES").fetchall()}:
        return {}
    return dict(db.execute("SELECT tablo, sum(satir)::BIGINT FROM temizlik_kaydi GROUP BY tablo").fetchall())
