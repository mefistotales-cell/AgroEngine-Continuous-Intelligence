"""Künye okuyucu: hafızada yalnız künyesi duran yayının özetini OpenAlex'ten okur, bulgusunu yazar; geri çekilen yayını çeker.

Neden var (22 Aralık 2026): bilimsel yayınların 600'ü "bulgu metni okunmadı" diye duruyordu. Çoğunun özetinden bulgu kapısından
(app/bulgu_kapisi.py) geçen bir cümle çıkıyor; bilgi eldeydi, kullanılmıyordu. Yapay zekâ kullanmaz.

- Okunmamış DOI'ler 50'lik gruplarla sorulur. Bulgu çıkarsa aynı anahtarın yeni sürümü yazılır, öteki alanlar korunur.
- Özet yoksa ya da bulgu çıkmazsa nedeni ve günü yazılır (`abstract_note`, `abstract_read`); 30 gün sonra yeniden denenir.
- Okunmuş yayınların yedide biri her gün yeniden sorulur: geri çekilmiş yayın "geri çekildi" sürümü alır. Çalışılmayan günün payı
  sonraki çalışmaya kalır (durum dosyası), böylece her yayın haftada bir denetlenir.
- OpenAlex kesilirse adım hata vermez; okunamayan iş sonraki döngüde yeniden denenir. Kesinti sürerse motor bekçisi bildirir.

Kullanım: python -m app.kunye_okuyucu <çıktı klasörü> --hazine research.duckdb --durum kunye-okuyucu.json
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
import time
import zlib

from app import bulgu_kapisi, cozum_kesfi, knowledge, konu_kapisi, multilingual_pilot as mp

V2_KATMAN = "Veri temizleme ve doğrulama"
GRUP, YENIDEN_GUN, HAFTA = 50, 30, 7
EN_COK_HATA = 3  # üst üste bu kadar grup okunamazsa kaynak kesik sayılır, kalan iş sonraki döngüye kalır
DOI = re.compile(r"10\.\d{4,9}/[^\s,|]+")  # virgül ve dik çizgi OpenAlex süzgecinde ayraçtır


def okunmamis(e) -> bool:
    return str(e["payload"].get("finding") or "").lower().startswith("künye")


def doi(e) -> str:
    d = str(e["payload"].get("doi") or "").strip().lower().removeprefix("https://doi.org/")
    return d if DOI.fullmatch(d) else ""


def _sirasi_geldi(e, gun: date) -> bool:
    son = e["payload"].get("abstract_read")
    return not son or (gun - date.fromisoformat(son)).days >= YENIDEN_GUN


def _surum(e, gun: date, **alanlar):
    p = {k: v for k, v in e["payload"].items() if k != "abstract_note"}
    return knowledge.entry(e["kind"], e["key"], {**p, **alanlar, "abstract_read": gun.isoformat(),
                                                 "revision": int(p.get("revision") or 0) + 1}, e["sources"], origin=e["origin"])


def oku(e, yayin: dict | None, terimler, gun: date):
    """(yeni sürüm, sonuç) — sonuç: bulgu, ozet_yok, bulgu_cikmadi."""
    ozet = (yayin or {}).get("ozet")
    if not ozet:
        return _surum(e, gun, abstract_note="özet yok" if yayin else "OpenAlex kaydı yok"), "ozet_yok"
    cumleler = cozum_kesfi.cozum_cumleleri(ozet, terimler)
    secilen = bulgu_kapisi.sec(cumleler)
    if not secilen:
        return _surum(e, gun, abstract_note="özetten bulgu çıkmadı"), "bulgu_cikmadi"
    return _surum(e, gun, finding=secilen["cumle"], finding_type=bulgu_kapisi.tur(secilen["cumle"], secilen["tur"]),
                  measured_effects=sum(c["tur"] == "olculmus_etki" for c in cumleler)), "bulgu"


def geri_cek(e, gun: date):
    return knowledge.geri_cekme_surumu(e, "yayın geri çekilmiş", f"OpenAlex is_retracted: https://api.openalex.org/works/doi:{doi(e)}",
                                       {"editor": "künye okuyucu (otomatik)", "tarih": gun.isoformat(), "yer": "app/kunye_okuyucu.py"})


def denetim_gunleri(son: str | None, gun: date) -> set[int]:
    """Son denetimden bu yana geçen günlerin payları (0–6); ilk çalışmada yalnız bugünün payı."""
    fark = min(HAFTA, (gun - date.fromisoformat(son)).days) if son else 1
    return {(gun - timedelta(days=i)).toordinal() % HAFTA for i in range(fark)}


def _durum_oku(yol) -> dict:
    try:
        d = json.loads(Path(yol).read_text(encoding="utf-8"))
        date.fromisoformat(d["son_denetim"])
        return d
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def calistir(out, hazine, durum, gun: date | None = None, istemci=None, butce_sn=300) -> dict:
    gun = gun or datetime.now(timezone.utc).date()
    ist, terimler, basla = istemci or mp.Istemci(), cozum_kesfi.terimler(), time.monotonic()
    kayitlar = [e for e in knowledge.latest(hazine, ["research"]) if doi(e)]
    konu_disi = {e["key"] for e in kayitlar if okunmamis(e) and konu_kapisi.konu_disi(e)}
    okunacak, denetlenecek = {}, {}
    pay = denetim_gunleri(_durum_oku(durum).get("son_denetim"), gun)
    for e in kayitlar:
        if okunmamis(e):
            if e["key"] not in konu_disi and _sirasi_geldi(e, gun):
                okunacak.setdefault(doi(e), []).append(e)
        elif zlib.crc32(doi(e).encode()) % HAFTA in pay:
            denetlenecek.setdefault(doi(e), []).append(e)
    sirali = [*okunacak, *(d for d in denetlenecek if d not in okunacak)]
    say, yeni, hatalar, ust_uste, yanitlanan, denetim_tam = Counter(), [], [], 0, 0, True
    for i in range(0, len(sirali), GRUP):
        grup = sirali[i:i + GRUP]
        if ust_uste >= EN_COK_HATA or time.monotonic() - basla > butce_sn:
            denetim_tam = False
            break
        try:
            yayinlar = mp.openalex_doi(ist, grup)
        except (mp.Erisilemedi, OSError, ValueError, KeyError, TypeError, AttributeError) as x:
            ust_uste, denetim_tam = ust_uste + 1, denetim_tam and not any(d in denetlenecek for d in grup)
            hatalar.append(f"{type(x).__name__}: {str(x)[:120]}")
            continue
        ust_uste = 0
        if not yayinlar and len(grup) == GRUP:  # elli yayının hiçbiri bulunamadıysa sorun yayınlarda değil, yanıttadır
            denetim_tam = False
            hatalar.append("OpenAlex 50 yayının hiçbirini döndürmedi")
            continue
        yanitlanan += len(grup)
        for d in grup:
            y = yayinlar.get(d)
            cekilmis = bool(y and y.get("geri_cekildi"))
            say["bakilan"] += d in okunacak
            say["denetlenen"] += d in denetlenecek
            say["geri_cekilen"] += cekilmis
            if cekilmis:
                yeni += [geri_cek(e, gun) for e in okunacak.get(d, []) + denetlenecek.get(d, [])]
                continue
            for n, e in enumerate(okunacak.get(d, [])):
                s, sonuc = oku(e, y, terimler, gun)
                yeni.append(s)
                say[sonuc] += not n
    if yeni:
        knowledge.store(hazine, yeni, gun.isoformat())
    if denetim_tam:
        yol = Path(durum)
        yol.parent.mkdir(parents=True, exist_ok=True)
        gecici = yol.with_name(yol.name + ".tmp")
        gecici.write_text(json.dumps({"son_denetim": gun.isoformat()}), encoding="utf-8")
        gecici.replace(yol)
    kalan = {doi(e) for e in knowledge.latest(hazine, ["research"]) if okunmamis(e) and doi(e)} if yeni else {doi(e) for e in kayitlar if okunmamis(e)}
    r = {"gun": gun.isoformat(), "istenen": len(sirali), "yanitlanan": yanitlanan,
         **{k: say[k] for k in ("bakilan", "bulgu", "ozet_yok", "bulgu_cikmadi", "denetlenen", "geri_cekilen")},
         "konu_disi": len(konu_disi), "kalan": len(kalan), "yeni_surum": len(yeni), "hata": hatalar[:5], "publish_enabled": False}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "kunye-okuma.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return r


def main(argv=None):
    p = argparse.ArgumentParser(description="Künyesi duran yayının özetini okur, geri çekilen yayını çeker (yapay zekâ ve yayın yok)")
    p.add_argument("out")
    p.add_argument("--hazine", required=True)
    p.add_argument("--durum", required=True, help="son geri çekilme denetiminin günü (kalıcı dosya)")
    p.add_argument("--butce-sn", type=int, default=300)
    a = p.parse_args(argv)
    print("KUNYE_OKUMA " + json.dumps(calistir(a.out, a.hazine, a.durum, butce_sn=a.butce_sn), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
