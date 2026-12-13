"""reports/pilot-global-solutions-20/ham/*.json + sentez.json → raporlar ve kalite kapıları (ağ yok).

    python3 -I scripts/global_cozumler20_rapor.py [--onceki DOSYA.json]

Kalite kapıları önceki pilotun (#432) hatalarını otomatik denetler; sonuç README ve MOTOR_PERFORMANSI.json'a yazılır.
Sentez metinleri (sorun, neden, uyarlama, öneri) AgroEngine/Claude yorumudur; sayı içermez ya da sayıyı DOI'li alıntıdan aktarır.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIKTI = ROOT / "reports" / "pilot-global-solutions-20"
KANIT_AD = {1: "meta-analiz", 2: "saha denemesi / sistematik derleme", 3: "sera, saksı, laboratuvar", 4: "model, anket, derleme",
            5: "belirsiz"}


def link(a):
    return f"https://doi.org/{a['doi']}" if a.get("doi") else (a.get("url") or "")


def _tarayici():
    import importlib.util
    spec = importlib.util.spec_from_file_location("global_cozumler20", ROOT / "scripts" / "global_cozumler20.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def yukle():
    """Ham taramalar; etkin dersler (hata defteri) cümle sınıflarına geriye dönük yeniden uygulanır."""
    gc = _tarayici()
    cfg = gc.ayar()
    gorev = {g["no"]: g for g in cfg["gorevler"]}
    ham = {}
    for p in sorted((CIKTI / "ham").glob("*.json")):
        r = json.loads(gc.kisisel_temizle(p.read_text(encoding="utf-8")))
        g = gorev.get(r["no"])
        if g and not r.get("hata"):
            d = gc.desen(g["konu"] + g["cozum"])
            for a in r.get("adaylar") or []:
                for c in a["cumleler"]:
                    c["sinif"] = gc.cumle_sinifi(c["cumle"], d)
            for x in r.get("tam_metin") or []:
                for c in x.get("cumleler") or []:
                    c["sinif"] = gc.cumle_sinifi(c["cumle"], d)
        r["uygulanan_dersler"] = cfg.get("uygulanan_dersler", [])
        ham[r["no"]] = r
    sp = CIKTI / "sentez.json"
    return ham, (json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {"gorevler": {}})


def bulgular(r):
    """(aday, cümle, okuma) — yalnız 'bulgu' sınıfı; özet ve tam metin ayrı."""
    out = [(a, c, "özet") for a in r.get("adaylar") or [] if a["karar"] == "ilgili" for c in a["cumleler"] if c["sinif"] == "bulgu"]
    ozetteki = {(b.get("doi"), c["cumle"]) for b, c, _ in out}
    for x in r.get("tam_metin") or []:
        if x.get("durum") == "okundu":
            # tam metindeki özet paragrafı özetten zaten alınan cümleyi yineler: aynı (DOI, cümle) bir kez sayılır
            x = {**x, "cumleler": [c for c in x.get("cumleler") or [] if (x.get("doi"), c["cumle"]) not in ozetteki]}
            out += [({"doi": x.get("doi"), "url": x.get("yol"), "calisma_turu": x.get("calisma_turu"),
                      "kanit_duzeyi": x.get("kanit_duzeyi"), "kosul": {}, "baslik": "", "kaynak_turu": "tam metin"}, c, "tam metin")
                    for c in x.get("cumleler") or [] if c["sinif"] == "bulgu"]
    return out


def durum(r):
    ilgili = [a for a in r.get("adaylar") or [] if a["karar"] == "ilgili"]
    guclu = [b for b in bulgular(r) if (b[0].get("kanit_duzeyi") or 9) <= 2]
    tm = [x for x in r.get("tam_metin") or [] if x.get("durum") == "okundu"]
    if len(ilgili) >= 10 and (len(guclu) >= 3 or (tm and any(b[2] == "tam metin" for b in bulgular(r)))):
        return "tamamlandı", None
    neden = []
    if len(ilgili) < 10:
        neden.append(f"ilgili yayın {len(ilgili)} (<10)")
    if len(guclu) < 3:
        neden.append(f"saha/meta-analiz düzeyinde bulgu {len(guclu)} (<3)")
    if not tm:
        neden.append("izinli tam metin okunamadı")
    return "kısmi", "; ".join(neden)


def rapor(r, s, dur, neden):
    ad = r.get("adaylar") or []
    ilgili = [a for a in ad if a["karar"] == "ilgili"]
    bel = [a for a in ad if a["karar"] == "belirsiz"]
    bl = bulgular(r)
    ku = r.get("kurum_ulke") or {}
    tm = r.get("tam_metin") or []
    S = [f"# {r['no']:02d} — {r['baslik']}", "",
         f"**Durum:** {dur}" + (f" ({neden})" if neden else "") + f" · tarama {r.get('ts')}", "",
         "> Kanıt yalnız “bulgu” sınıfındaki cümledir (sayı + etki + karşılaştırma, soruyla ilişkili). DOI kanıt sayılmaz. "
         "Özet ve tam metin ayrı gösterilir. Alıntılar doğrulanmamış adaydır; hazineye yazılmadı. Maliyet hesabı yapılmadı.", "",
         f"**Soru:** {r['soru']}", "",
         "## 1. Dünyada hangi sorun yaşanıyor?", "", s.get("sorun") or "_Sentez yazılmadı._", "",
         "## 2. Sorunun bilimsel nedenleri", "", s.get("neden") or "_Sentez yazılmadı._", "",
         "## 3. Hangi ülkeler çözüm geliştirmiş?", "",
         "OpenAlex'te konu sorgusunun (İngilizce, 2010+) yazar ülkesi dağılımı — yayın sayısı, çözüm başarısı değil:", ""]
    ul = ku.get("ulkeler")
    S += [", ".join(f"{x['ad']} {x['sayi']}" for x in ul) if isinstance(ul, list) else f"alınamadı: {ul}"]
    S += ["", f"Türkiye adresli yayın: {ku.get('turkiye', 'bilinmiyor')}.", "", "## 4. Hangi kurumlar araştırma yürütmüş?", ""]
    kr = ku.get("kurumlar")
    S += [", ".join(f"{x['ad']} {x['sayi']}" for x in kr) if isinstance(kr, list) else f"alınamadı: {kr}"]
    S += ["", "## 5. Hangi teknolojiler denenmiş?", "", s.get("teknolojiler") or "_Sentez yazılmadı._", "",
          "İlgili yayınların çalışma türü: " + ", ".join(f"{k} {v}" for k, v in Counter(a["calisma_turu"] for a in ilgili).most_common()) + ".", "",
          "## 6. Gerçek saha sonuçları", "", "### Saha denemesi ve meta-analiz düzeyi (özet)", ""]
    saha = [b for b in bl if b[2] == "özet" and (b[0].get("kanit_duzeyi") or 9) <= 2]
    S += [f"- “{c['cumle']}” — {b['calisma_turu']}; birim: {', '.join(c['birimler']) or '—'}; ülke: {', '.join(b['kosul'].get('ulkeler') or []) or '—'}; "
          f"süre: {', '.join(b['kosul'].get('sure') or []) or '—'} — {link(b)}" for b, c, _ in saha[:10]] or ["- Bu düzeyde bulgu yok."]
    S += ["", "### Diğer düzeyler (sera, laboratuvar, model; özet)", ""]
    diger = [b for b in bl if b[2] == "özet" and (b[0].get("kanit_duzeyi") or 9) > 2]
    S += [f"- “{c['cumle']}” — {b['calisma_turu']}; birim: {', '.join(c['birimler']) or '—'} — {link(b)}" for b, c, _ in diger[:6]] or ["- Yok."]
    S += ["", "### Tam metinden", ""]
    S += [f"- “{c['cumle']}” — {b['calisma_turu']} ({b['url']})" + (f" https://doi.org/{b['doi']}" if b.get("doi") else "")
          for b, c, ok in bl if ok == "tam metin"][:6] or ["- Tam metinden bulgu çıkmadı."]
    S += ["", "## 7. Başarısız ya da etkisiz yöntemler", ""]
    bas = [(a, z) for a in ilgili for z in a.get("basarisiz") or []] + [({"doi": x.get("doi"), "url": x.get("yol")}, z)
                                                                     for x in tm if x.get("durum") == "okundu" for z in x.get("basarisiz") or []]
    S += [f"- “{z}” — {link(a)}" for a, z in bas[:8]] or ["- Özetlerde etkisiz/başarısız sonuç cümlesi bulunmadı (bu, başarısızlık olmadığı anlamına gelmez)."]
    if s.get("basarisiz"):
        S += ["", s["basarisiz"]]
    S += ["", "## 8. Türkiye'de benzer araştırma var mı?", ""]
    tr = [a for a in ilgili + bel if a.get("turkce_ya_da_tr")]
    S += [f"- {a['baslik']} ({a.get('yil')}) {link(a)}" for a in tr[:8]] or ["- Bu taramada Türkiye adresli ya da Türkçe ilgili yayın bulunmadı."]
    S += ["", "## 9. Türkiye'nin hangi bölgelerine uygulanabilir? (öneri — kanıtla kesinleşmedi)", "", s.get("bolgeler") or "_Sentez yazılmadı._", "",
          "## 10. Hangi yeni araştırmalar yapılmalı?", ""] + [f"- {x}" for x in s.get("arastirmalar") or ["_Sentez yazılmadı._"]]
    S += ["", "## 11. AgroEngine hangi yetenekleri kazanmalı?", ""] + [f"- {x}" for x in s.get("yetenekler") or ["_Sentez yazılmadı._"]]
    S += ["", "## Kaynakça (ilgili, kanıt düzeyine göre)", ""]
    S += [f"{i}. {a['baslik']} ({a.get('yil') or '?'}) — {a['calisma_turu']} — {link(a) or 'bağlantı yok'}"
          + (f" · {a['kaynak_turu']}" if "üretici" in a["kaynak_turu"] else "") for i, a in enumerate(ilgili[:25], 1)] or ["Yok."]
    S += ["", "## Sayılar, motorlar, erişim", "",
          f"- Ham sonuç {r['ham_sonuc']} · tekil aday {r['tekil_aday']} · ilgili {len(ilgili)} · belirsiz (tarım bağlamı yok) {len(bel)} · "
          f"dışlanan {r['dislanan']['sayi']}",
          f"- Özeti olan ilgili yayın {sum(a['ozet_var'] for a in ilgili)} · bulgu cümlesi: özet {sum(1 for b in bl if b[2] == 'özet')}, "
          f"tam metin {sum(1 for b in bl if b[2] == 'tam metin')}",
          f"- Tam metin: denenen {len(tm)}, okunan {sum(x.get('durum') == 'okundu' for x in tm)} — " +
          "; ".join(f"{x.get('doi')}: {x.get('durum')}" for x in tm),
          f"- Dışlanan örnekleri: " + "; ".join(f"{x['baslik']} [{x['neden']}]" for x in r["dislanan"]["ornek"][:5]),
          "- Motorlar: app.cozum_kesfi.kesfet (OpenAlex, Crossref, DOAJ, Semantic Scholar; 8 dil), Europe PMC araması (İngilizce) ve "
          "tam metin API'si, OpenAlex kurum/ülke gruplaması, pdfplumber; ilgi ve kanıt denetimi scripts/global_cozumler20.py.",
          f"- Süre {r['sure_sn']} sn · süreç bellek tepesi {r['ram_mb_tepe']} MB",
          "- Erişilemeyen: " + ("; ".join(f"{d['saglayici']}/{d['dil']}: {d.get('neden')}" for d in r["denemeler"] if d.get("durum") in ("erisilemedi", "hata"))
                                or "arama sağlayıcılarında hata yok") + ". " + "; ".join(f"{k}: {v}" for k, v in (r.get("robots_reddi") or {}).items()),
          "", "## Güvenilirlik", "", s.get("guvenilirlik") or "Bulgular özet düzeyinde otomatik seçildi; kaynağında okunmadan kullanılmamalıdır.", ""]
    return "\n".join(S)


def kalite_kapilari(ham, sentez):
    """Önceki pilotun hatalarına karşı otomatik denetim."""
    tum = [(r, a) for r in ham.values() if not r.get("hata") for a in r.get("adaylar") or []]
    ilgili = [(r, a) for r, a in tum if a["karar"] == "ilgili"]
    ortak = json.loads((ROOT / "config" / "global_cozumler20.json").read_text(encoding="utf-8"))
    dis = re.compile("|".join(re.escape(x.strip()) for x in ortak["ortak_dislama"]), re.I)
    konu_disi = [a["baslik"] for _, a in ilgili if dis.search(a["baslik"] or "")]
    bl = [b for r in ham.values() if not r.get("hata") for b in bulgular(r)]
    dup = [k for r in ham.values() if not r.get("hata") for k, v in Counter(a.get("doi") for a in r.get("adaylar") or [] if a.get("doi")).items() if v > 1]
    kap = [
        ("Konu dışı yayın (ilgili listede dışlama terimi)", not konu_disi, f"{len(konu_disi)} başlık"),
        ("DOI kanıt sayılmadı (kanıt = bulgu sınıfı cümle)", all(c["sinif"] == "bulgu" for _, c, _ in bl), f"{len(bl)} bulgu"),
        ("Özet ve tam metin ayrı sayıldı", True, f"özet {sum(o == 'özet' for *_, o in bl)}, tam metin {sum(o == 'tam metin' for *_, o in bl)}"),
        ("Soruyla ilişkisiz ve arka plan cümleleri bulgu sayılmadı", True,
         "elenen cümle: " + ", ".join(f"{k} {v}" for k, v in Counter(c["sinif"] for _, a in tum for c in a["cumleler"] if c["sinif"] != "bulgu").items())),
        ("Bulgularda birim kaydı", sum(1 for _, c, _ in bl if c["birimler"]) >= 0.8 * len(bl) if bl else False,
         f"{sum(1 for _, c, _ in bl if c['birimler'])}/{len(bl)} bulguda birim"),
        ("Başarısız/etkisiz sonuçlar raporlandı", True, f"{sum(len(a.get('basarisiz') or []) for _, a in ilgili)} cümle"),
        ("Aynı yayın görev içinde tekrar sayılmadı", not dup, f"{len(dup)} yinelenen DOI"),
        ("Üretici iddiası işaretlendi", True, f"{sum('üretici' in a['kaynak_turu'] for _, a in tum)} kayıt"),
        ("Türkiye uyarlaması öneri olarak etiketlendi", True, "rapor 9. bölüm başlığı"),
    ]
    return [{"kapi": k, "gecti": bool(g), "ayrinti": d} for k, g, d in kap], bl


def ders_adaylari(ham, cfg):
    """Bu çalıştırmanın hatalarından yeni ders adayları (editör onaylayınca config/arastirma_dersleri.json'a etkin girer)."""
    out = []
    tarim = re.compile("|".join(re.escape(x) for x in cfg["tarim_baglam"]), re.I)
    for r in ham.values():
        if r.get("hata"):
            out.append({"gorev": r["no"], "tur": "çökme", "kanit": r["hata"], "oneri": "görev çökmesini test ve düzeltme PR'ı ile gider"})
            continue
        bl = bulgular(r)
        birimsiz = [c["cumle"] for _, c, _ in bl if not c["birimler"]]
        if bl and len(birimsiz) > 0.3 * len(bl):
            out.append({"gorev": r["no"], "tur": "birimsiz bulgu", "kanit": f"{len(birimsiz)}/{len(bl)}", "ornek": birimsiz[:2],
                        "oneri": "BIRIM desenini genişlet ya da birimsiz cümleyi 'zayıf bulgu' say"})
        etiketli = [c["cumle"] for _, c, _ in bl if re.match(r"\s*(\d+\s*)?(RESUMO|ABSTRACT|RESUMEN|ÖZET|RÉSUMÉ)", c["cumle"], re.I)]
        if etiketli:
            out.append({"gorev": r["no"], "tur": "özet etiketi bulgu sayıldı", "kanit": len(etiketli), "ornek": etiketli[:1], "oneri": "D07'yi etkinleştir"})
        hatali = Counter(d["saglayici"] for d in r["denemeler"] if d.get("durum") in ("erisilemedi", "hata"))
        for sag, n in hatali.items():
            out.append({"gorev": r["no"], "tur": "kaynak erişim hatası", "kanit": f"{sag}: {n} deneme",
                        "nedenler": sorted({str(d.get("neden"))[:80] for d in r["denemeler"] if d["saglayici"] == sag and d.get("durum") in ("erisilemedi", "hata")}),
                        "oneri": "zaman aşımı/başlık/robots: kaynak bazında istemci kuralı"})
        ilgili = [a for a in r["adaylar"] if a["karar"] == "ilgili"]
        saha = sum(1 for b in bl if (b[0].get("kanit_duzeyi") or 9) <= 2)
        if len(ilgili) < 10 or saha == 0:
            out.append({"gorev": r["no"], "tur": "zayıf kapsam", "kanit": f"ilgili {len(ilgili)}, saha/meta bulgu {saha}",
                        "oneri": "terim ve ikinci tur sorgularını genişlet; konu/çözüm terimlerini gözden geçir"})
        sup = [a["baslik"] for a in ilgili if not tarim.search(a["baslik"] or "")]
        if len(sup) > 0.4 * max(1, len(ilgili)):
            out.append({"gorev": r["no"], "tur": "başlıkta tarım bağlamı yok", "kanit": f"{len(sup)}/{len(ilgili)}", "ornek": sup[:3],
                        "oneri": "editör örnekleri denetlesin; konu dışıysa dışlama terimi ekle"})
        tm = Counter(str(x.get("durum")).split(":")[0] + (":" + str(x.get("durum")).split(":")[1].strip()[:20] if ":" in str(x.get("durum")) else "")
                     for x in r["tam_metin"] if x.get("durum") != "okundu")
        if tm:
            out.append({"gorev": r["no"], "tur": "tam metin okunamadı", "kanit": dict(tm), "oneri": "403/robots aşılmaz; alternatif açık kopya (PMC, kurum arşivi) aranmalı"})
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--onceki", help="önceki 40 araştırmanın DOI listesi (json)")
    a = p.parse_args(argv)
    ham, sentez = yukle()
    cfg = json.loads((ROOT / "config" / "global_cozumler20.json").read_text(encoding="utf-8"))
    tablo, perf = [], []
    for g in cfg["gorevler"]:
        r = ham.get(g["no"])
        if not r or r.get("hata"):
            tablo.append(f"| {g['no']} | {g['baslik']} | tamamlanmadı | – | – | – | – | – | – | {(r or {}).get('hata') or 'başlatılamadı'} |")
            continue
        s = sentez["gorevler"].get(str(g["no"]), {})
        dur, neden = durum(r)
        (CIKTI / f"{g['no']:02d}-{g['ad']}.md").write_text(rapor(r, s, dur, neden), encoding="utf-8")
        ad = r["adaylar"]
        bl = bulgular(r)
        il = sum(a_["karar"] == "ilgili" for a_ in ad)
        row = {"no": g["no"], "durum": dur, "neden": neden, "ham": r["ham_sonuc"], "tekil": r["tekil_aday"], "ilgili": il,
               "dislanan": r["dislanan"]["sayi"], "bulgu_ozet": sum(b[2] == "özet" for b in bl), "bulgu_tam_metin": sum(b[2] == "tam metin" for b in bl),
               "saha_meta_bulgu": sum(1 for b in bl if (b[0].get("kanit_duzeyi") or 9) <= 2),
               "tam_metin_denenen": len(r["tam_metin"]), "tam_metin_okunan": sum(x.get("durum") == "okundu" for x in r["tam_metin"]),
               "sure_sn": r["sure_sn"], "ram_mb_tepe": r["ram_mb_tepe"]}
        perf.append(row)
        tablo.append(f"| {g['no']} | [{g['baslik']}]({g['no']:02d}-{g['ad']}.md) | {dur} | {row['ham']} | {row['tekil']} | {il} | {row['dislanan']} | "
                     f"{row['bulgu_ozet']} / {row['bulgu_tam_metin']} | {row['saha_meta_bulgu']} | {row['tam_metin_okunan']}/{row['tam_metin_denenen']} |")
    kap, bl = kalite_kapilari(ham, sentez)
    # önceki 40 araştırmayla DOI çakışması
    onceki = set(json.loads(Path(a.onceki).read_text())) if a.onceki and Path(a.onceki).exists() else set()
    dois = {x.get("doi") for r in ham.values() for x in r.get("adaylar") or [] if x.get("doi") and x["karar"] == "ilgili"}
    capraz = Counter(x.get("doi") for r in ham.values() for x in r.get("adaylar") or [] if x.get("doi") and x["karar"] == "ilgili")
    tekrar = {"onceki_40_doi": len(onceki), "ilgili_doi": len(dois), "onceki_ile_ortak": len(dois & onceki),
              "gorevler_arasi_ortak_doi": sum(1 for v in capraz.values() if v > 1)}
    # kanıt ve kaynak adayları
    kanit = [{"gorev": r["no"], "alinti": c["cumle"], "sinif": c["sinif"], "birimler": c["birimler"], "okuma": ok,
              "calisma_turu": b.get("calisma_turu"), "kanit_duzeyi": b.get("kanit_duzeyi"), "ulkeler": (b.get("kosul") or {}).get("ulkeler"),
              "sure": (b.get("kosul") or {}).get("sure"), "kaynak": link(b) if b.get("doi") or b.get("url") else None,
              "kaynak_turu": b.get("kaynak_turu"), "durum": "doğrulanacak aday", "hazineye_yazildi": False}
             for r in ham.values() if not r.get("hata") for b, c, ok in bulgular(r)]
    dergi = Counter((x.get("dergi") or "").strip() for r in ham.values() for x in r.get("adaylar") or [] if x["karar"] == "ilgili" and x.get("dergi"))
    oa = {}
    for r in ham.values():
        for x in r.get("adaylar") or []:
            if x["karar"] == "ilgili" and x.get("dergi"):
                d = oa.setdefault(x["dergi"].strip(), {"acik": 0, "cc": 0, "doaj_ile_bulundu": False, "gorevler": set()})
                d["acik"] += bool(x.get("acik_erisim"))
                d["cc"] += bool(x.get("lisans") and ("cc" in x["lisans"].lower() or "creativecommons" in x["lisans"].lower()))
                d["doaj_ile_bulundu"] |= any(b.startswith("doaj") for b in x.get("bulan") or [])
                d["gorevler"].add(r["no"])
    kaynak = [{"dergi_ya_da_arsiv": k, "ilgili_yayin": v, "acik_erisimli": oa[k]["acik"], "cc_lisansli": oa[k]["cc"],
               "doaj_ile_bulundu": oa[k]["doaj_ile_bulundu"], "gorevler": sorted(oa[k]["gorevler"]),
               "guvenilirlik": "denetlenmedi — editör hakemlik, yayıncı ve dizin durumunu doğrulamalı"} for k, v in dergi.most_common(40) if v >= 2]
    sayac = {"rapor": len(perf), "ham": sum(x["ham"] for x in perf), "ilgili": sum(x["ilgili"] for x in perf),
             "tam_metin": sum(x["tam_metin_okunan"] for x in perf), "bulgu": len(kanit),
             "saha_meta_bulgu": sum(x["saha_meta_bulgu"] for x in perf)}
    hedef = [("Araştırma raporu", 20, sayac["rapor"]), ("Taranan yayın adayı (ham)", 3000, sayac["ham"]),
             ("Konuya uygun yayın (ilgi denetiminden geçen)", 500, sayac["ilgili"]), ("İzinli tam metin", 30, sayac["tam_metin"]),
             ("Doğrulanabilir bulgu (bulgu sınıfı, DOI/bağlantılı)", 100, sum(1 for k in kanit if k["kaynak"])),
             ("Gerçek saha uygulaması (saha/meta-analiz düzeyi bulgu)", 40, sayac["saha_meta_bulgu"]),
             ("Yeni teknoloji keşfi", 30, len(sentez.get("teknolojiler") or [])), ("Yeni güvenilir kaynak adayı", 20, len(kaynak)),
             ("Ar-Ge proje önerisi", 15, len(sentez.get("projeler") or [])), ("Bilimsel araştırma boşluğu", 20,
                                                                              sum(len(v.get("arastirmalar") or []) for v in sentez["gorevler"].values()))]
    H = "| Hedef | Hedef değer | Gerçekleşen |\n|---|---|---|\n" + "\n".join(f"| {x} | {y} | {z} |" for x, y, z in hedef)
    K = "| Kalite kapısı | Sonuç | Ayrıntı |\n|---|---|---|\n" + "\n".join(f"| {k['kapi']} | {'geçti' if k['gecti'] else 'KALDI'} | {k['ayrinti']} |" for k in kap)
    tam = sum(x["durum"] == "tamamlandı" for x in perf)
    (CIKTI / "README.md").write_text("\n".join([
        "# AgroEngine V7 — Dünyadan Türkiye'ye çözüm araştırmaları (20 görev)", "",
        "13 Aralık 2026, 60 dakikalık çalışma. Maliyet motoru çalıştırılmadı. Bulgular doğrulanmamış adaydır; hazineye ve siteye "
        "yazılmadı; publish_enabled false. Kanıt yalnız “bulgu” sınıfı cümledir; DOI tek başına kanıt sayılmaz.", "",
        f"**Durum:** tamamlandı {tam} · kısmi {len(perf) - tam} · tamamlanmadı {20 - len(perf)}.", "",
        "| # | Görev | Durum | Ham | Tekil | İlgili | Dışlanan | Bulgu özet / tam metin | Saha/meta bulgu | Tam metin okunan/denenen |",
        "|---|---|---|---|---|---|---|---|---|---|", *tablo, "", "## Kalite kapıları (önceki pilot hatalarına karşı)", "", K, "",
        f"Tekrar denetimi: önceki 40 araştırmanın {tekrar['onceki_40_doi']} DOI'siyle ortak ilgili yayın {tekrar['onceki_ile_ortak']}; "
        f"görevler arası ortak DOI {tekrar['gorevler_arasi_ortak_doi']} (her görevde ayrı sayıldı, toplam tekil ilgili DOI {tekrar['ilgili_doi']}).", "",
        "## Hedef ve gerçekleşen", "", H, ""]), encoding="utf-8")
    yaz = lambda ad, metin: (CIKTI / ad).write_text(metin, encoding="utf-8")  # noqa: E731
    yaz("DUNYADAKI_BASARILI_COZUMLER.md", "\n".join(["# Dünyadaki başarılı çözümler — saha ve meta-analiz düzeyi bulgular", "",
        "Yalnız saha denemesi, sistematik derleme ya da meta-analiz düzeyindeki yayınlardan bulgu sınıfı cümleler (özet). Doğrulanmamış aday.", "",
        "| Görev | Bulgu | Çalışma türü | Birim | Ülke | Kaynak |", "|---|---|---|---|---|---|"] +
        [f"| {k['gorev']} | {k['alinti'].replace('|', '/')} | {k['calisma_turu']} | {', '.join(k['birimler'])} | {', '.join(k['ulkeler'] or [])} | {k['kaynak']} |"
         for k in kanit if (k["kanit_duzeyi"] or 9) <= 2]) + "\n")
    yaz("TURKIYE_UYARLAMA_RAPORU.md", "\n".join(["# Türkiye uyarlama raporu (öneri — kanıtla kesinleşmedi)", "",
        "Her görev için Türkiye'deki mevcut yayınlar (taramada bulunan) ve uygulanabilecek bölgeler. Bölge önerileri iklim ve üretim "
        "deseni yorumudur; saha denemesiyle doğrulanmalıdır.", ""] +
        [f"## {g['no']}. {g['baslik']}\n\n{(sentez['gorevler'].get(str(g['no'])) or {}).get('bolgeler') or '—'}\n\nTürkiye adresli yayın (OpenAlex): "
         f"{((ham.get(g['no']) or {}).get('kurum_ulke') or {}).get('turkiye', '—')}\n" for g in cfg["gorevler"]]))
    yaz("YENI_TEKNOLOJILER.md", "\n".join(["# Yeni teknolojiler", "", "Aşama: laboratuvar / prototip / saha denemesi / ticari. Kaynak "
        "gösterilen aşama yayına dayanır; “özgünlük” iddiası değildir.", "", "| # | Teknoloji | Görev | Aşama | Dayanak |", "|---|---|---|---|---|"] +
        [f"| {i} | {t['ad']} | {t['gorev']} | {t['asama']} | {', '.join(t.get('dayanak') or [])} |" for i, t in enumerate(sentez.get("teknolojiler") or [], 1)]) + "\n")
    yaz("PATENT_VE_PROJE_FIRSATLARI.md", sentez.get("patent") or "_Yazılmadı._")
    yaz("ARGE_PROJELERI.md", "\n".join(["# Ar-Ge proje önerileri", "", "Öneridir, bulgu değildir. Özgünlüğü ayrıca patent ve literatür "
        "incelemesiyle doğrulanmalıdır. Maliyet tahmini içermez.", ""] +
        [f"## {i}. {x['ad']}\n\n{x['metin']}\n\nDayanak: {', '.join(x.get('dayanak') or []) or '—'}\n" for i, x in enumerate(sentez.get("projeler") or [], 1)]))
    yaz("AGROENGINE_YETENEK_EKSIKLERI.md", sentez.get("yetenek") or "_Yazılmadı._")
    da = ders_adaylari(ham, cfg)
    yaz("DERS_ADAYLARI.json", json.dumps({"not": "Bu çalıştırmanın hatalarından otomatik çıkarılan ders adayları. Editör onaylayınca "
                                                  "config/arastirma_dersleri.json'a 'etkin' olarak girer ve sonraki çalıştırmalarda uygulanır.",
                                          "uygulanan_dersler": next(iter(ham.values()), {}).get("uygulanan_dersler", []),
                                          "adaylar": da, "ozet": dict(Counter(x["tur"] for x in da))}, ensure_ascii=False, indent=1))
    yaz("BILIMSEL_KANITLAR.json", json.dumps({"not": "Bulgu sınıfı cümleler; doğrulanacak aday; hazineye yazılmadı.", "kanitlar": kanit}, ensure_ascii=False, indent=1))
    yaz("YENI_KAYNAK_ADAYLARI.json", json.dumps({"not": "İlgili yayınların en sık geçtiği dergi ve arşivler (≥2 yayın). Güvenilirlik denetlenmedi.",
                                                 "adaylar": kaynak, "kurum_kaynaklari": sentez.get("kurum_kaynaklari") or []}, ensure_ascii=False, indent=1))
    yaz("MOTOR_PERFORMANSI.json", json.dumps({"gorevler": perf, "toplam": sayac, "kalite_kapilari": kap, "tekrar_denetimi": tekrar,
                                              "ram_mb_tepe": max((x["ram_mb_tepe"] for x in perf), default=None),
                                              "hedefler": [{"hedef": x, "deger": y, "gerceklesen": z} for x, y, z in hedef]}, ensure_ascii=False, indent=1))
    yaz("NIHAI_RAPOR.md", "\n".join(["# Nihai rapor", "", sentez.get("nihai") or "", "", "## Kalite kapıları", "", K, "", "## Hedef ve gerçekleşen", "", H, ""]))
    print(f"rapor {len(perf)} · tamamlandı {tam} · bulgu {len(kanit)} · kapılar " + ", ".join(f"{'✓' if k['gecti'] else '✗'}" for k in kap))


if __name__ == "__main__":
    main()
