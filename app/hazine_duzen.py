"""Bilgi hazinesini tek tek tarar, beş motordan birine yazar, ilgisizi karantinaya alır.

Kayıt silinmez. Atlanan kalırsa raporda neden ve sayı yazılır; işlenen + atlanan = giren.
"""
from __future__ import annotations

V2_KATMAN = "Veri temizleme ve doğrulama"

import json
from pathlib import Path

from app import arastirma_dersleri, knowledge

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "hazine_sinif.json"
GERI = ROOT / "config" / "hazine_geri_cekme.json"
ILLER = ROOT / "config" / "il_merkezleri.json"

INDEKS = (
    "depo", "anahtar", "sinif", "motor", "modul", "rol", "neden", "kaynak",
    "il_kapsami", "dogrulama", "durum", "kosu",
)
KARANTINA = ("depo", "anahtar", "sinif", "motor", "neden", "kanit", "kosu")
PARCA = 20_000


def yukle(yol=None):
    return json.loads(Path(yol or CONFIG).read_text(encoding="utf-8"))


def _iller():
    try:
        return {str(i.get("ad") or "").casefold() for i in json.loads(ILLER.read_text(encoding="utf-8")).get("iller") or []}
    except (OSError, ValueError):
        return set()


def _geri_cekilen():
    try:
        kayit = json.loads(GERI.read_text(encoding="utf-8")).get("kayitlar") or []
    except (OSError, ValueError):
        return set()
    return {(k.get("kind"), k.get("key")) for k in kayit}


def _modul(cfg, motor):
    for m in cfg["motorlar"]:
        if m["id"] == motor:
            return m["modul"]
    return "modul_yok"


def _sinif(cfg, sinif_id):
    for s in cfg["siniflar"]:
        if s["id"] == sinif_id:
            return s
    return None


def _il(payload, iller):
    if not isinstance(payload, dict):
        return "il_yok"
    for alan in ("il", "region", "location"):
        deger = str(payload.get(alan) or "").strip()
        if deger and deger.casefold() in iller:
            return deger
    return "il_yok"


def _dogrulama(payload):
    if not isinstance(payload, dict):
        return "dogrulama_yok"
    for alan in ("verification", "dogrulama", "science_level", "durum"):
        deger = payload.get(alan)
        if isinstance(deger, str) and deger.strip():
            return deger.strip()
    return "dogrulama_yok"


def _kaynak(payload, sources):
    if isinstance(sources, list):
        for s in sources:
            if str(s or "").strip():
                return str(s)
    if isinstance(payload, dict):
        for alan in ("source", "source_url", "url"):
            if str(payload.get(alan) or "").strip():
                return str(payload[alan])
    return "kaynak_yok"


def _arastirma(payload, cfg):
    temalar = set()
    konular = set()
    if isinstance(payload, dict):
        temalar = {str(t) for t in (payload.get("themes") or [])}
        konular = {str(s) for s in (payload.get("subjects") or [])}
        konu = payload.get("topic")
        if konu:
            konular.add(str(konu))
    for kural in cfg.get("arastirma_kurali") or []:
        if kural.get("varsayilan"):
            continue
        if temalar & set(kural.get("tema") or []) or konular & set(kural.get("konu") or []):
            return kural["sinif"], kural["motor"], "tema_eslesti"
    for kural in cfg.get("arastirma_kurali") or []:
        if kural.get("varsayilan"):
            return kural["sinif"], kural["motor"], "tema_eslesmedi"
    return "arastirma_muhakeme", "ortak_muhakeme", "tema_kurali_yok"


def siniflandir(kayit, cfg, iller):
    """Tek kayıt. Her zaman bir motor ve bir neden döner."""
    kind = kayit.get("kind") or ""
    payload = kayit.get("payload") if isinstance(kayit.get("payload"), dict) else {}
    if kind == "research":
        sinif_id, motor, neden = _arastirma(payload, cfg)
    else:
        bulunan = None
        for s in cfg["siniflar"]:
            if s.get("kural") == f"knowledge.kind={kind}" or s["id"] == kind:
                bulunan = s
                break
        if bulunan:
            sinif_id, motor, neden = bulunan["id"], bulunan["motor"], bulunan["kural"]
        else:
            sinif_id, motor, neden = "siniflanamadi", "ortak_muhakeme", "sinif_kurali_yok"
    tanim = _sinif(cfg, sinif_id)
    rol = tanim["rol"] if tanim else "girdi"
    return {
        "sinif": sinif_id, "motor": motor, "modul": _modul(cfg, motor), "rol": rol, "neden": neden,
        "kaynak": _kaynak(payload, kayit.get("sources")), "il_kapsami": _il(payload, iller),
        "dogrulama": _dogrulama(payload),
    }


def _karantina_mi(kayit, geri):
    payload = kayit.get("payload") if isinstance(kayit.get("payload"), dict) else {}
    if str(payload.get("geri_cekildi") or "").lower() == "true":
        return "geri_cekildi", "payload.geri_cekildi"
    if (kayit.get("kind"), kayit.get("key")) in geri:
        return "geri_cekildi", "hazine_geri_cekme"
    metin = " ".join(str(payload.get(a) or "") for a in ("title", "finding", "description", "name"))
    terim = arastirma_dersleri.dislama_eslesmesi(metin) if metin.strip() else None
    if terim:
        return "konu_disi", terim
    if payload.get("dislama_nedeni"):
        return "takvim_dislandi", str(payload.get("dislama_nedeni"))
    return None, ""


def _satir(depo, anahtar, karar, kosu, durum="islendi"):
    return {
        "depo": depo, "anahtar": anahtar, "sinif": karar["sinif"], "motor": karar["motor"],
        "modul": karar["modul"], "rol": karar["rol"], "neden": karar["neden"], "kaynak": karar["kaynak"],
        "il_kapsami": karar["il_kapsami"], "dogrulama": karar["dogrulama"], "durum": durum, "kosu": kosu or "kosu_yok",
    }


def _tablo_satirlari(db):
    tablolar = [r[0] for r in db.execute("SHOW TABLES").fetchall()]
    for ad in tablolar:
        if ad in ("hazine_indeks", "hazine_karantina"):
            continue
        kolon = [r[0] for r in db.execute(f"DESCRIBE {ad}").fetchall()]
        try:
            rows = db.execute(f"SELECT * FROM {ad}").fetchall()
        except Exception as e:  # noqa: BLE001 — tablo okunamadıysa kayıt Atlananlar'a düşer, yutulmaz
            yield {"_hata": f"{type(e).__name__}: {str(e)[:120]}", "_depo": ad}
            continue
        for i, row in enumerate(rows):
            veri = dict(zip(kolon, row))
            yield {"_depo": ad, "_sira": i, "_kolon": veri}


def _kayit_from_tablo(ham, cfg):
    depo = ham["_depo"]
    if ham.get("_hata"):
        return None
    kolon = ham["_kolon"]
    if depo == "knowledge_entries":
        payload = kolon.get("payload")
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except ValueError:
                payload = {"_ham": payload[:200]}
        sources = kolon.get("sources")
        if isinstance(sources, str):
            try:
                sources = json.loads(sources)
            except ValueError:
                sources = [sources]
        return {
            "depo": depo, "key": f"{kolon.get('kind')}:{kolon.get('key')}:{kolon.get('digest')}",
            "kind": kolon.get("kind") or "", "payload": payload if isinstance(payload, dict) else {},
            "sources": sources if isinstance(sources, list) else [],
        }
    if depo == "tuik_observations":
        tur = str(kolon.get("kind") or "")
        motor = (cfg.get("tuik_tur") or {}).get(tur) or "ekonomik_veri"
        neden = "tuik_tur" if tur in (cfg.get("tuik_tur") or {}) else "tuik_turu_listede_yok"
        sinif = "tuik_gozlem" if motor == "ekonomik_veri" else "tuik_hayvancilik"
        return {"depo": depo, "key": f"{kolon.get('flow')}:{kolon.get('series')}:{kolon.get('period')}:{ham['_sira']}",
                "kind": sinif, "payload": {"kind": tur, "il": kolon.get("dims")}, "sources": [],
                "_zorunlu": {"sinif": sinif, "motor": motor, "neden": neden}}
    anahtar = ":".join(str(kolon.get(a) or "") for a in ("source", "series", "url", "key") if kolon.get(a)) or str(ham["_sira"])
    konu = str(kolon.get("subject") or kolon.get("product") or "")
    hayvan = konu in knowledge.PRODUCT_THEMES.get("hayvancılık", set()) or konu in ("cattle", "dairy", "sheep", "goat", "poultry")
    if depo == "open_data_records" and hayvan:
        zorunlu = {"sinif": "acik_veri_hayvancilik", "motor": "hayvancilik_arastirmasi", "neden": "urun_hayvancilik"}
    elif depo == "cost_observations":
        zorunlu = {"sinif": "maliyet_gozlem", "motor": "ekonomik_veri", "neden": "maliyet_tablosu"}
    elif depo == "open_data_records":
        zorunlu = {"sinif": "acik_veri", "motor": "ekonomik_veri", "neden": "acik_veri_tablosu"}
    elif depo == "regional_statistics":
        zorunlu = {"sinif": "bolgesel_istatistik", "motor": "ekonomik_veri", "neden": "medas_tablosu"}
    elif depo == "intake_versions":
        zorunlu = {"sinif": "haber_kaydi", "motor": "ortak_muhakeme", "neden": "haber_hafizasi"}
    else:
        zorunlu = {"sinif": "siniflanamadi", "motor": "ortak_muhakeme", "neden": "tablo_kurali_yok"}
    return {"depo": depo, "key": f"{depo}:{anahtar}:{ham['_sira']}", "kind": depo, "payload": kolon,
            "sources": [str(kolon.get("source_url") or kolon.get("url") or "")], "_zorunlu": zorunlu}


def _dosya_kayitlari(cfg, kok, atlanan):
    for dosya in cfg.get("dosyalar") or []:
        yol = Path(dosya["yol"])
        if not yol.is_file():
            yol = kok / dosya["yol"]
        if not yol.is_file():
            atlanan.append({"kayit": dosya["yol"], "neden": "dosya_yok", "sayi": 1})
            continue
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            atlanan.append({"kayit": dosya["yol"], "neden": f"dosya_okunamadi:{type(e).__name__}", "sayi": 1})
            continue
        for liste in dosya.get("listeler") or []:
            kayitlar = veri.get(liste)
            if not isinstance(kayitlar, list):
                atlanan.append({"kayit": f"{dosya['yol']}#{liste}", "neden": "liste_yok", "sayi": 1})
                continue
            for i, oge in enumerate(kayitlar):
                payload = oge if isinstance(oge, dict) else {"ham": str(oge)}
                yield {
                    "depo": f"dosya:{dosya['yol']}",
                    "key": f"{liste}:{i}:{payload.get('il') or ''}:{payload.get('urun') or payload.get('id') or ''}",
                    "kind": dosya["sinif"], "payload": payload, "sources": [str(payload.get("url") or dosya["yol"])],
                    "_zorunlu": {"sinif": dosya["sinif"], "motor": dosya["motor"], "neden": "dosya_listesi"},
                }


def tara(db_yol=None, cfg=None, kosu="", kok=None):
    cfg = cfg or yukle()
    kok = Path(kok or ROOT)
    iller, geri = _iller(), _geri_cekilen()
    indeks, karantina, atlanan = [], [], []
    gelen = 0
    if db_yol and Path(db_yol).is_file():
        from app.db_kilit import duckdb_ac
        db, _olcu = duckdb_ac(db_yol, read_only=True, motor="hazine_duzen", islem="oku")
        try:
            for ham in _tablo_satirlari(db):
                gelen += 1
                if ham.get("_hata"):
                    atlanan.append({"kayit": ham.get("_depo") or "tablo", "neden": ham["_hata"], "sayi": 1})
                    continue
                kayit = _kayit_from_tablo(ham, cfg)
                if kayit is None:
                    atlanan.append({"kayit": str(ham.get("_depo")), "neden": "satir_ayristirilamadi", "sayi": 1})
                    continue
                _isle(kayit, cfg, iller, geri, kosu, indeks, karantina)
        finally:
            db.close()
    elif db_yol:
        atlanan.append({"kayit": str(db_yol), "neden": "veritabani_yok", "sayi": 1})
        gelen += 1
    once = sum(a["sayi"] for a in atlanan)
    for kayit in _dosya_kayitlari(cfg, kok, atlanan):
        gelen += 1
        _isle(kayit, cfg, iller, geri, kosu, indeks, karantina)
    gelen += sum(a["sayi"] for a in atlanan) - once
    atlanan_sayi = sum(a["sayi"] for a in atlanan)
    islenen = len(indeks) + len(karantina)
    return {
        "kosu": kosu or "kosu_yok", "giren": gelen, "islenen": islenen, "atlanan_sayi": atlanan_sayi,
        "tutar": gelen == islenen + atlanan_sayi, "indeks": indeks, "karantina": karantina,
        "atlanan": atlanan, "publish_enabled": False,
    }


def _isle(kayit, cfg, iller, geri, kosu, indeks, karantina):
    zorunlu = kayit.get("_zorunlu")
    if zorunlu:
        karar = {
            "sinif": zorunlu["sinif"], "motor": zorunlu["motor"], "modul": _modul(cfg, zorunlu["motor"]),
            "rol": "cikti", "neden": zorunlu["neden"], "kaynak": _kaynak(kayit.get("payload"), kayit.get("sources")),
            "il_kapsami": _il(kayit.get("payload"), iller), "dogrulama": _dogrulama(kayit.get("payload")),
        }
    else:
        karar = siniflandir(kayit, cfg, iller)
    neden, kanit = _karantina_mi(kayit, geri)
    if neden:
        karantina.append({
            "depo": kayit["depo"], "anahtar": kayit["key"], "sinif": karar["sinif"], "motor": karar["motor"],
            "neden": neden, "kanit": kanit or "kanit_yok", "kosu": kosu or "kosu_yok",
        })
        return
    indeks.append(_satir(kayit["depo"], kayit["key"], karar, kosu))


def _toplu_yaz(db, tablo, kolonlar, satirlar):
    """Sütun başına tek JSON dizisiyle toplu ekleme. Satır satır ekleme yüz binlerce kayıtta döngünün en uzun adımıydı (865 sn, 23 Aralık 2026)."""
    sec = ", ".join("unnest(from_json(?, '[\"VARCHAR\"]'))" for _ in kolonlar)
    for i in range(0, len(satirlar), PARCA):
        parca = satirlar[i:i + PARCA]
        db.execute(f"INSERT INTO {tablo} SELECT {sec}", [json.dumps([None if s[k] is None else str(s[k]) for s in parca], ensure_ascii=False) for k in kolonlar])


def yaz(db_yol, rapor, cikti):
    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    if db_yol and Path(db_yol).is_file():
        from app.db_kilit import duckdb_ac
        db, kilit_olcu = duckdb_ac(db_yol, read_only=False, motor="hazine_duzen", islem="yaz")
        try:
            db.execute("BEGIN TRANSACTION")
            db.execute("CREATE TABLE IF NOT EXISTS hazine_indeks (depo VARCHAR, anahtar VARCHAR, sinif VARCHAR, motor VARCHAR, "
                       "modul VARCHAR, rol VARCHAR, neden VARCHAR, kaynak VARCHAR, il_kapsami VARCHAR, dogrulama VARCHAR, "
                       "durum VARCHAR, kosu VARCHAR, PRIMARY KEY(depo, anahtar))")
            db.execute("CREATE TABLE IF NOT EXISTS hazine_karantina (depo VARCHAR, anahtar VARCHAR, sinif VARCHAR, motor VARCHAR, "
                       "neden VARCHAR, kanit VARCHAR, kosu VARCHAR, PRIMARY KEY(depo, anahtar))")
            db.execute("DELETE FROM hazine_indeks")
            db.execute("DELETE FROM hazine_karantina")
            _toplu_yaz(db, "hazine_indeks", INDEKS, rapor["indeks"])
            _toplu_yaz(db, "hazine_karantina", KARANTINA, rapor["karantina"])
            db.execute("COMMIT")
        except Exception:
            db.execute("ROLLBACK")
            raise
        finally:
            db.close()
        rapor["kilit"] = kilit_olcu.ozet()
    ozet = ozetle(rapor)
    if rapor.get("kilit"):
        ozet["kilit"] = rapor["kilit"]
    ozet["indeks"] = rapor["indeks"]
    (cikti / "hazine-duzen.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (cikti / "hazine-duzen.md").write_text(metin(ozet), encoding="utf-8")
    return ozet


def ozetle(rapor):
    sinif, motor, kar = {}, {}, {}
    for s in rapor["indeks"]:
        sinif[s["sinif"]] = sinif.get(s["sinif"], 0) + 1
        motor.setdefault(s["motor"], {"kosu": 0, "cikti": 0, "girdi": 0, "hata": 0, "dogrulama": 0})
        hucre = motor[s["motor"]]
        hucre["kosu"] += 1
        hucre["cikti" if s["rol"] == "cikti" else "girdi"] += 1
        if s["dogrulama"] not in ("dogrulama_yok", "olculemedi"):
            hucre["dogrulama"] += 1
    for s in rapor["karantina"]:
        kar[s["neden"]] = kar.get(s["neden"], 0) + 1
    devir = []
    for s in yukle()["siniflar"]:
        if not s.get("girdi"):
            continue
        adet = sinif.get(s["id"], 0)
        for tuketen in s["girdi"]:
            devir.append({"sinif": s["id"], "uretici": s["motor"], "tuketen": tuketen, "sayi": adet})
    return {
        "kosu": rapor["kosu"], "giren": rapor["giren"], "islenen": rapor["islenen"],
        "atlanan_sayi": rapor["atlanan_sayi"], "tutar": rapor["tutar"], "publish_enabled": False,
        "siniflar": sinif, "motorlar": motor, "karantina": kar,
        "karantina_ornek": rapor["karantina"][:5], "devir": devir, "atlanan": rapor["atlanan"],
    }


def metin(ozet):
    satir = [
        "# Hazine düzeni", "",
        f"- Giren: {ozet['giren']}", f"- İşlenen: {ozet['islenen']}",
        f"- Karantina: {sum(ozet['karantina'].values())}",
        f"- Tutar: {ozet['tutar']}", "",
        "## Sınıf → motor", "",
    ]
    for sinif, n in sorted(ozet["siniflar"].items()):
        satir.append(f"- {sinif}: {n}")
    satir += ["", "## Motor sayımı", ""]
    for motor, h in sorted(ozet["motorlar"].items()):
        satir.append(f"- {motor}: koşu {h['kosu']}, çıktı {h['cikti']}, girdi {h['girdi']}, hata {h['hata']}, doğrulama {h['dogrulama']}")
    satir += ["", "## Atlananlar", ""]
    if not ozet["atlanan"]:
        satir.append("yok, 0")
    else:
        for a in ozet["atlanan"]:
            satir.append(f"- {a['kayit']}: {a['neden']} ({a['sayi']})")
    satir.append("")
    return "\n".join(satir)


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Hazineyi tara ve sınıfla (yayın yok)")
    p.add_argument("cikti")
    p.add_argument("--db")
    p.add_argument("--kosu", default="")
    a = p.parse_args(argv)
    rapor = tara(a.db, kosu=a.kosu)
    ozet = yaz(a.db, rapor, a.cikti)
    print("HAZINE_DUZEN " + json.dumps({"giren": ozet["giren"], "islenen": ozet["islenen"],
                                         "atlanan": ozet["atlanan_sayi"], "tutar": ozet["tutar"]}, ensure_ascii=False))
    return 0 if ozet["tutar"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
