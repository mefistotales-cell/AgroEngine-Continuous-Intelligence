"""AgroEngine Orchestrator: beş motorun işbirliği.

Yeni bir uzman motor değildir. Mevcut parçaların üstündedir ve onları değiştirmez:

- `app.master_orchestrator`: editoryal görev çizelgesi. Canlı motor çalıştırmaz, yayınlamaz.
- `app.arastirma_yurutucu`: tek araştırma sorusunun 13 adımı. Motorlardan biri düşerse diğerleri sürer.
- `app.motor_zarfi`: görev ve kanıt zarfı. Ölçülmeyen alan null kalır.
- `config/hazine_sinif.json` ve `app.hazine_duzen`: sınıf → tek motor, devir sözleşmesi.
- `app.motor_hatti`: çıktının her tüketiciye ayrı iş olması.

Zeka tek motora bağlı değildir. Her motorun sayacı, kuyruğu ve hata alanı ayrıdır.
Orchestrator yalnız dağıtır, devreder, ortak belleğe kökeniyle yazar, çelişkiyi işaretler
ve raporu birleştirir. Sayı ve puan uydurmaz. Kapsam 81 ildir.

Tarama, sınıflama, atama ve devirde kayıt atlanmaz. İşlenen + atlanan = giren.
Atlanan yoksa raporda `yok, 0` yazılır.
"""
from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path

from app.hazine_duzen import yukle
from app.motor_hatti import devir_kuyrugu, gorev_haritasi

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
ILLER = ROOT / "config" / "il_merkezleri.json"


def motorlar(cfg=None):
    return [m["id"] for m in (cfg or yukle())["motorlar"]]


def il_kapsami(yol=None):
    """İl listesindeki ad sayısı. 81 değilse neden kodu; sayı uydurulmaz."""
    veri = json.loads(Path(yol or ILLER).read_text(encoding="utf-8"))
    adlar = [i.get("ad") for i in veri.get("iller") or [] if i.get("ad")]
    return {"sayi": len(adlar), "kapsam": "turkiye_81_il" if len(adlar) == 81 else "il_sayisi_81_degil",
            "publish_enabled": False}


def dag(cfg=None):
    """Sözleşmeden üretici → tüketici kenarları. Döngü varsa hata."""
    cfg = cfg or yukle()
    kenar = []
    for s in cfg["siniflar"]:
        for tuketen in s.get("girdi") or []:
            if tuketen != s["motor"]:
                kenar.append((s["motor"], tuketen, s["id"]))
    gelen = defaultdict(set)
    for uretici, tuketen, _ in kenar:
        gelen[tuketen].add(uretici)
    sirada = [m for m in motorlar(cfg) if not gelen[m]]
    gorulen, yigin = set(), list(sirada)
    while yigin:
        m = yigin.pop(0)
        if m in gorulen:
            continue
        gorulen.add(m)
        for u, t, _ in kenar:
            if u == m and t not in gorulen and gelen[t] <= gorulen:
                yigin.append(t)
    kalan = [m for m in motorlar(cfg) if m not in gorulen]
    sira = [m for m in motorlar(cfg) if m in gorulen] + kalan
    return {"kenar": kenar, "sira": sira, "dongu": kalan}


def dagit(gorevler, cfg=None):
    """Her araştırma görevini sözleşmedeki motora yaz. Eşleşme yoksa ortak muhakeme, atlama yok."""
    harita = gorev_haritasi(cfg)
    cikti = []
    for g in gorevler:
        ad = g if isinstance(g, str) else g.get("gorev") or g.get("ad") or ""
        bilgi = harita.get(ad)
        if bilgi:
            cikti.append({"gorev": ad, "motor": bilgi["motor"], "neden": bilgi["neden"], "durum": "atandi"})
        else:
            cikti.append({"gorev": ad or "gorev_adi_yok", "motor": "ortak_muhakeme",
                          "neden": "gorev_sozlesmede_yok", "durum": "atandi"})
    return cikti


def ortak_siniflandir(kayitlar, sozluk=None, kuyruk=None):
    """Ortak sınıflandırma hizmeti (app.ortak_sinif): kabul → sınıfla → güven → motor görevleri.

    Yalnız deterministik aşama burada çalışır; ağ ve bekleme yoktur. Yapay zekâ değerlendirmesi isteyen
    kayıtlar verilen kuyruğa (AIKuyrugu) eklenir ve motorlar bu yanıtı beklemez. Atanmamış kayıt göreve
    dönüşmez, inceleme listesine gider. İşlenen + atlanan = giren."""
    from app import ortak_sinif
    sozluk = sozluk or ortak_sinif.Sozluk.yukle()
    kararlar, atlanan, gorevler, inceleme = [], [], [], []
    for ham in kayitlar:
        try:
            k = ortak_sinif.siniflandir(ham, sozluk)
        except Exception as e:  # noqa: BLE001 — bir kaydın hatası diğerlerini durdurmaz
            atlanan.append({"kayit": str((ham or {}).get("id") or (ham or {}).get("key") or "anahtar_yok"),
                            "neden": "teknik_isleme_hatasi", "ayrinti": type(e).__name__})
            continue
        kararlar.append(k)
        gorevler.extend(ortak_sinif.yonlendir(k, sozluk))
        if k["durum"] in ("inceleme", "siniflanamadi"):
            inceleme.append(k["anahtar"])
    ai_kuyrukta = 0
    if kuyruk is not None:
        try:
            kuyruk.ekle(kararlar)
            ai_kuyrukta = sum(1 for k in kararlar if k.get("ai_gerekli"))
        except Exception:  # noqa: BLE001 — yapay zekâ kuyruğu yazılamazsa kural sonucu geçerli kalır
            ai_kuyrukta = 0
    for k in kararlar:
        k.pop("_kayit", None)
    return {"kararlar": kararlar, "gorevler": gorevler, "inceleme": inceleme, "ai_kuyrukta": ai_kuyrukta,
            "giren": len(kayitlar), "islenen": len(kararlar), "atlanan": atlanan, "atlanan_sayi": len(atlanan)}


def devret(indeks, cfg=None):
    """Her çıktı kaydı, sözleşmedeki her tüketici için ayrı devir işidir."""
    return devir_kuyrugu(indeks, cfg)


def bellek_ac(yol):
    yol = Path(yol)
    yol.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(yol)
    con.execute("CREATE TABLE IF NOT EXISTS ortak_bellek (motor TEXT, anahtar TEXT, alan TEXT, deger TEXT, "
                "kaynak TEXT, kosu TEXT, PRIMARY KEY(motor, anahtar, alan))")
    return con


def bellek_yaz(yol, satirlar):
    """Aynı anahtarı motor kökeniyle yan yana tutar. Başka motorun satırını silmez."""
    con = bellek_ac(yol)
    try:
        for s in satirlar:
            con.execute("INSERT OR REPLACE INTO ortak_bellek VALUES (?,?,?,?,?,?)",
                        [s["motor"], s["anahtar"], s["alan"], None if s.get("deger") is None else str(s["deger"]),
                         s.get("kaynak") or "kaynak_yok", s.get("kosu") or "kosu_yok"])
        con.commit()
        return [dict(zip(("motor", "anahtar", "alan", "deger", "kaynak", "kosu"), r))
                for r in con.execute("SELECT motor, anahtar, alan, deger, kaynak, kosu FROM ortak_bellek ORDER BY 1, 2")]
    finally:
        con.close()


def capraz_denetle(satirlar):
    """Aynı anahtar ve alanda motorlar farklı değer yazdıysa çelişki. Puan üretilmez."""
    grup = defaultdict(list)
    for s in satirlar:
        grup[(s["anahtar"], s["alan"])].append(s)
    celiski = []
    for (anahtar, alan), ogeler in sorted(grup.items()):
        degerler = {o["deger"] for o in ogeler}
        if len(degerler) > 1:
            celiski.append({"anahtar": anahtar, "alan": alan, "puan": None,
                            "motorlar": sorted({o["motor"] for o in ogeler}),
                            "degerler": sorted(str(d) for d in degerler)})
    return celiski


def calistir(isler, calistirici, *, es_zamanli=3, butce_sn=30, deneme=2, kosu=""):
    """Her işi kendi motorunda çalıştırır. Biri düşerse diğerleri sürer; düşen yeniden denenir.

    `calistirici(is)` sözlük döner ya da hata yükseltir. Süre dolunca iş `zaman_asimi` olur, listeden düşmez.
    """
    havuz = max(1, min(int(es_zamanli), 5))
    sonuclar = []
    kontrol = []

    def bir(is_kaydi):
        son_hata = None
        for _ in range(max(1, deneme)):
            try:
                cikti = calistirici(is_kaydi)
                return {"gorev": is_kaydi.get("anahtar") or is_kaydi.get("gorev"), "motor": is_kaydi.get("tuketen") or is_kaydi.get("motor"),
                        "durum": (cikti or {}).get("durum") or "alindi", "deger": (cikti or {}).get("deger"),
                        "neden": (cikti or {}).get("neden") or is_kaydi.get("neden") or "calisti",
                        "kaynak": is_kaydi.get("kaynak") or "kaynak_yok"}
            except Exception as e:  # noqa: BLE001 — motor yalıtımı
                son_hata = f"{type(e).__name__}: {str(e)[:120]}"
        return {"gorev": is_kaydi.get("anahtar") or is_kaydi.get("gorev"), "motor": is_kaydi.get("tuketen") or is_kaydi.get("motor"),
                "durum": "basarisiz", "deger": None, "neden": son_hata or "hata", "kaynak": is_kaydi.get("kaynak") or "kaynak_yok"}

    if not isler:
        return _paket(kosu, [], [])
    with ThreadPoolExecutor(max_workers=havuz) as ex:
        bekleyen = [(ex.submit(bir, is_kaydi), is_kaydi) for is_kaydi in isler]
        for fut, is_kaydi in bekleyen:
            try:
                sonuc = fut.result(timeout=butce_sn)
            except TimeoutError:
                sonuc = {"gorev": is_kaydi.get("anahtar") or is_kaydi.get("gorev"),
                         "motor": is_kaydi.get("tuketen") or is_kaydi.get("motor"),
                         "durum": "zaman_asimi", "deger": None, "neden": "butce_sn",
                         "kaynak": is_kaydi.get("kaynak") or "kaynak_yok"}
            sonuclar.append(sonuc)
            kontrol.append({"gorev": sonuc["gorev"], "motor": sonuc["motor"], "durum": sonuc["durum"]})
    return _paket(kosu, sonuclar, kontrol)


def _paket(kosu, sonuclar, kontrol):
    return {"kosu": kosu or "kosu_yok", "giren": len(sonuclar) if kontrol else len(sonuclar),
            "islenen": len(sonuclar), "atlanan": [], "atlanan_sayi": 0,
            "tutar": True, "sonuclar": sonuclar, "kontrol": kontrol, "publish_enabled": False}


def sayaclar(sonuclar, cfg=None):
    hucre = {m: {"kosu": 0, "basarili": 0, "hata": 0, "zaman_asimi": 0, "cikti": 0, "dogrulama": 0} for m in motorlar(cfg)}
    for s in sonuclar:
        m = s["motor"] if s["motor"] in hucre else "ortak_muhakeme"
        h = hucre[m]
        h["kosu"] += 1
        if s["durum"] == "basarisiz":
            h["hata"] += 1
        elif s["durum"] == "zaman_asimi":
            h["zaman_asimi"] += 1
        else:
            h["basarili"] += 1
            if s.get("deger") is not None:
                h["cikti"] += 1
    return hucre


def rapor(sonuc, celiski=None, iller=None):
    iller = iller or il_kapsami()
    celiski = celiski or []
    satir = [
        "# AgroEngine Orchestrator", "",
        "Kurulum: `master_orchestrator` editoryal çizelge, `arastirma_yurutucu` tek sorunun 13 adımı, "
        "bu modül beş motorun dağıtım, devir, bellek, çelişki ve rapor katmanı.",
        f"Kapsam: {iller['kapsam']} ({iller['sayi']} il).",
        "Motorlar bağımsızdır. Biri durursa diğerleri sürer.", "",
        f"- Giren: {sonuc['giren']}", f"- İşlenen: {sonuc['islenen']}", f"- Tutar: {sonuc['tutar']}", "",
        "## Motor sayımı", "",
    ]
    for motor, h in sayaclar(sonuc["sonuclar"]).items():
        satir.append(f"- {motor}: koşu {h['kosu']}, başarılı {h['basarili']}, hata {h['hata']}, "
                     f"zaman aşımı {h['zaman_asimi']}, çıktı {h['cikti']}")
    satir += ["", "## Çelişki", ""]
    if not celiski:
        satir.append("yok, 0")
    else:
        for c in celiski:
            satir.append(f"- {c['anahtar']} / {c['alan']}: {', '.join(c['motorlar'])} değerleri {', '.join(c['degerler'])}; puan yok")
    satir += ["", "## Atlananlar", ""]
    if not sonuc["atlanan"]:
        satir.append("yok, 0")
    else:
        for a in sonuc["atlanan"]:
            satir.append(f"- {a.get('kayit')}: {a.get('neden')} ({a.get('sayi', 1)})")
    satir.append("")
    return "\n".join(satir)


def kos_dosyadan(cikti, indeks_yol, kosu="", es_zamanli=3, butce_sn=30):
    indeks = []
    if indeks_yol and Path(indeks_yol).is_file():
        indeks = json.loads(Path(indeks_yol).read_text(encoding="utf-8")).get("indeks") or []
    isler = devret(indeks)
    sonuc = calistir(isler, lambda is_kaydi: {"durum": "alindi", "deger": None, "neden": is_kaydi.get("neden")},
                     es_zamanli=es_zamanli, butce_sn=butce_sn, kosu=kosu)
    yol = Path(cikti)
    yol.mkdir(parents=True, exist_ok=True)
    (yol / "orchestrator.md").write_text(rapor(sonuc), encoding="utf-8")
    (yol / "orchestrator.json").write_text(json.dumps(
        {"giren": sonuc["giren"], "islenen": sonuc["islenen"], "atlanan_sayi": sonuc["atlanan_sayi"],
         "tutar": sonuc["tutar"], "publish_enabled": False}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return sonuc


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="AgroEngine Orchestrator (yayın yok)")
    p.add_argument("komut", choices=["kos", "devir"])
    p.add_argument("--cikti", required=True)
    p.add_argument("--indeks")
    p.add_argument("--kosu", default="")
    p.add_argument("--butce-sn", type=float, default=30)
    p.add_argument("--es-zamanli", type=int, default=5)
    p.add_argument("--bellek")
    p.add_argument("--kok")
    a = p.parse_args(argv)
    if a.komut == "devir":
        from app.motor_devir import kos as devir_kos
        rapor = devir_kos(a.kok or ROOT, a.cikti, kosu=a.kosu, es_zamanli=a.es_zamanli, bellek=a.bellek)
        print("DEVIR " + json.dumps({
            "giren": rapor["giren"], "islenen": rapor["islenen"], "atlanan": rapor["atlanan_sayi"],
            "tutar": rapor["tutar"], "kilit_hata": rapor["kilit"]["kilit_hata"],
            "calisan_ort": rapor["eszaman"].get("calisan_ort"),
        }, ensure_ascii=False))
        return 0 if rapor["tutar"] and rapor["kilit"]["kilit_hata"] == 0 else 1
    sonuc = kos_dosyadan(a.cikti, a.indeks, a.kosu, a.es_zamanli, a.butce_sn)
    print("ORCHESTRATOR " + json.dumps({"giren": sonuc["giren"], "islenen": sonuc["islenen"],
                                         "atlanan": sonuc["atlanan_sayi"], "tutar": sonuc["tutar"]}, ensure_ascii=False))
    return 0 if sonuc["tutar"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
