"""reports/pilot-science-20/ham/*.json + sentez.json → 20 rapor ve özet dosyaları (ağ yok).

    python3 -I scripts/pilot_science20_rapor.py [--sure-dk 60]

Puanlar otomatik ve kural tabanlıdır (aşağıdaki `puanla`); "Özgün katkı" puanı yalnız sentez.json'da görev için
hipotez ve proje önerisi var mı diye bakar, önerinin niteliğini ölçmez. Sentez metinleri (hipotez, proje, boşluk)
AgroEngine/Claude önerisidir, yayın bulgusu değildir; her biri dayandığı DOI'leri listeler.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CIKTI = ROOT / "reports" / "pilot-science-20"
ASAMA_AD = {"laboratuvar": "laboratuvar", "prototip": "prototip", "saha": "saha denemesi", "ticari": "ticari kullanım",
            "belirsiz": "belirsiz"}


# Türkçe metin işareti: OpenAlex dil/ülke alanı boş kalan DergiPark yayınları için (ğ, ş, ı, İ yalnız Türkçede ortak).
TURKCE = re.compile(r"[ğşıİĞŞ]")


def yukle():
    ham = {}
    for p in sorted((CIKTI / "ham").glob("*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        for a in r.get("adaylar") or []:
            metin = (a.get("baslik") or "") + " " + " ".join(c["cumle"] for c in a.get("cozumler") or [])
            a["turkiye"] = bool(a.get("turkiye") or TURKCE.search(metin))
        ham[r["no"]] = r
    sp = CIKTI / "sentez.json"
    sentez = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {"gorevler": {}, "projeler": []}
    return ham, sentez


def link(a):
    return f"https://doi.org/{a['doi']}" if a.get("doi") else (a.get("url") or "")


def puanla(r, s):
    ad = r.get("adaylar") or []
    o = r.get("ozet") or {}
    tm = [x for x in r.get("tam_metin") or [] if x.get("durum") == "okundu"]
    olc = sum(1 for a in ad if any(c["tur"] == "olculmus_etki" for c in a["cozumler"]))
    doili = sum(1 for a in ad if a.get("doi"))
    cok = sum(1 for a in ad if len({b.split(":")[0] for b in a.get("bulan") or []}) > 1)
    tr = sum(1 for a in ad if a.get("turkiye"))
    dil = {d["dil"] for d in r.get("denemeler") or [] if d.get("ilgili")}
    alinti = [(a, c) for a in ad for c in a["cozumler"]]
    p = {
        "kaynak_kalitesi": round(min(20, (10 * doili / len(ad) if ad else 0) + (5 * sum(1 for a in ad if a.get("dergi")) / len(ad) if ad else 0)
                                     + min(5, cok))),
        "bilimsel_kanit": min(25, 2 * olc + 3 * len(tm)),
        "arastirma_derinligi": round(min(20, min(10, (o.get("ilgili_yayin") or 0) / 4) + min(5, len(dil))
                                         + min(5, sum(bool(x.get("orneklem")) + bool(x.get("yontem")) for x in tm) * 1.25))),
        "turkiye_uyarlanabilirlik": min(15, 2 * tr + (5 if "tr" in dil else 0)),
        "ozgun_katki": (5 if s.get("hipotezler") else 0) + (5 if s.get("projeler") else 0),
        "kaynak_izlenebilirligi": round(10 * sum(1 for a, _ in alinti if link(a)) / len(alinti)) if alinti else 0,
    }
    p["toplam"] = sum(p.values())
    durum = "tamamlandı" if p["bilimsel_kanit"] >= 12 and tm else "kısmi"
    return p, durum, {"olculmus": olc, "tam_metin": len(tm), "turkiye": tr, "dil": sorted(dil)}


def rapor(r, s, p, durum, ek):
    ad = r.get("adaylar") or []
    o = r.get("ozet") or {}
    tm = r.get("tam_metin") or []
    ok = [x for x in tm if x.get("durum") == "okundu"]
    asama = Counter(a["asama"] for a in ad)
    trler = [a for a in ad if a.get("turkiye")]
    dunya = [a for a in ad if not a.get("turkiye")]
    olculen = [(a, c) for a in ad for c in a["cozumler"] if c["tur"] == "olculmus_etki"]
    sifir = [(a, z) for a in ad for z in a.get("sifir_bulgu") or []] + \
            [(x, z) for x in ok for z in x.get("sifir_bulgu") or []]
    erisilemeyen = [d for d in r.get("denemeler") or [] if d["durum"] in ("erisilemedi", "hata")]
    S = [f"# {r['no']:02d} — {r['baslik']}", "",
         f"**Durum:** {durum} · **Puan:** {p['toplam']}/100 (otomatik, kural tabanlı) · tarama {r.get('ts')}", "",
         "> Alıntılar yayın özetinden ya da CC lisanslı tam metinden otomatik seçildi; doğrulanmış bilgi değildir, "
         "hazineye yazılmadı. Özeti okunan yayın tam metin okunmuş sayılmaz. Maliyet hesabı yapılmadı.", "",
         "## 1. Araştırma sorusu", "", r["soru"], "",
         "## 2. Bilimsel temel", "", s.get("temel") or "_Sentez yazılmadı._", "",
         "## 3. Dünya genelindeki araştırmalar", ""]
    S += [f"- {a['baslik']} ({a.get('yil') or '?'}; {a.get('dergi') or 'dergi yok'}; {', '.join(a.get('ulkeler') or []) or 'ülke yok'}) {link(a)}"
          for a in dunya[:10]] or ["- Yok."]
    S += ["", "## 4. Türkiye'deki araştırmalar", ""]
    S += [f"- {a['baslik']} ({a.get('yil') or '?'}; {a.get('dergi') or ''}) {link(a)}" for a in trler[:8]] or \
         ["- Bu taramada Türkiye adresli ya da Türkçe ilgili yayın bulunmadı (DergiPark/TR Dizin doğrudan aranmadı; bkz. 19)."]
    S += ["", "## 5. İncelenen bilimsel deneyler", "",
          f"Tam metni okunan (CC lisanslı açık PDF, pdfplumber, ilk 20 sayfa): {len(ok)}. Özetinde ölçülmüş etki cümlesi olan yayın: {ek['olculmus']}.", ""]
    for x in ok:
        S.append(f"- {(x.get('pmcid') or x.get('pdf'))} {('https://doi.org/' + x['doi']) if x.get('doi') else ''} — lisans {x.get('lisans')}, "
                 f"{x.get('sozcuk')} sözcük, aşama ön sınıfı: {ASAMA_AD[x.get('asama', 'belirsiz')]}")
    S += ["", "## 6. Deney yöntemleri ve örneklem büyüklükleri", ""]
    yon = [(x, y) for x in ok for y in x.get("yontem") or []]
    S += [f"- ({(x.get('pmcid') or x.get('pdf'))}) “{y}”" for x, y in yon[:6]] or ["- Tam metinden yöntem cümlesi çıkarılamadı."]
    orn = [((x.get("pmcid") or x.get("pdf")) or x.get("doi"), v) for x in ok for v in x.get("orneklem") or []] + \
          [(a.get("doi") or a["anahtar"], v) for a in ad for v in a.get("orneklem") or []]
    S += ["", "Örneklem ifadeleri (metinde geçtiği gibi; birim bağlamı kaynağa bakılarak doğrulanmalı): " +
          ("; ".join(f"{v} [{k}]" for k, v in orn[:12]) if orn else "bulunamadı.")]
    S += ["", "## 7. Ölçülmüş bilimsel sonuçlar", ""]
    tmo = [(x, c) for x in ok for c in x.get("sonuclar") or [] if c["tur"] == "olculmus_etki"]
    S += [f"- “{c['cumle']}” — tam metin {(x.get('pmcid') or x.get('pdf'))} {('https://doi.org/' + x['doi']) if x.get('doi') else ''}" for x, c in tmo[:6]]
    S += [f"- “{c['cumle']}” — özet, {link(a)}" for a, c in olculen[:10]] or ["- Yok."]
    S += ["", "## 8. Karşılaştırmalı bulgular", "", s.get("karsilastirma") or "_Sentez yazılmadı._", "",
          "## 9. Çelişkili araştırma sonuçları", "",
          "Etkisiz/anlamsız ya da çelişki bildiren cümleler (otomatik aday; silinmedi):", ""]
    S += [f"- “{z}” — {link(a) if 'anahtar' in a and 'pmcid' not in a else a.get('pmcid')}" for a, z in sifir[:6]] or ["- Bulunamadı."]
    if s.get("celiskiler"):
        S += ["", s["celiskiler"]]
    S += ["", "## 10. Teknolojik gelişmişlik seviyesi", "",
          "Aday yayınların aşama ön sınıfı (başlık+özette geçen ifadeye göre; TRL değil): " +
          ", ".join(f"{ASAMA_AD[k]} {v}" for k, v in asama.most_common()) + ".", ""]
    if s.get("olgunluk"):
        S += [s["olgunluk"], ""]
    S += ["## 11. Türkiye'ye uygulanabilirlik", "", s.get("turkiye") or "_Sentez yazılmadı._", "",
          "## 12. Bilimsel araştırma boşlukları", ""]
    S += [f"- {b}" for b in s.get("bosluklar") or []] or ["- _Sentez yazılmadı._"]
    S += ["", "## 13. Özgün araştırma hipotezleri (öneri; kanıt değil)", ""]
    S += [f"- {h}" for h in s.get("hipotezler") or []] or ["- _Yazılmadı._"]
    S += ["", "## 14. Geliştirilebilir proje önerileri", ""]
    S += [f"- {h}" for h in s.get("projeler") or []] or ["- _Yazılmadı._"]
    S += ["", "## 15. Kaynakça", ""]
    S += [f"{i}. {a['baslik']} ({a.get('yil') or '?'}) — {link(a) or 'bağlantı yok'}" + (f" · lisans {a['lisans']}" if a.get("lisans") else "")
          for i, a in enumerate(ad[:25], 1)] or ["Yok."]
    S += ["", "## 16. Tam metin ve özet okuma sayıları", "",
          f"- Ham sonuç: {o.get('ham_sonuc')} · konuyla ilgili (tekilleştirilmiş): {o.get('ilgili_yayin')}",
          f"- Özeti olan ilgili yayın: {sum(1 for a in ad if a.get('ozet_var'))} (ilk {len(ad)} aday içinde) · özetsiz: {o.get('ozetsiz')}",
          f"- Açık kopyadan metin denemesi: {json.dumps(o.get('acik_metin') or {}, ensure_ascii=False)}",
          f"- Tam metin: denenen {len(tm)}, okunan {len(ok)} (yalnız CC lisanslı açık PDF, pdfplumber; Docling bu makinede kurulu değil, Europe PMC tam metin API'si 406 döndürdü)",
          f"- Dil başına ilgili yayın: {json.dumps(o.get('dil_basina') or {}, ensure_ascii=False)}", "",
          "## 17. Kullanılan motorlar", "",
          "app.cozum_kesfi.kesfet (OpenAlex, Crossref, DOAJ, Semantic Scholar — Europe PMC zaman aşımı nedeniyle çıkarıldı; robots kapısı ve host başına hız sınırı "
          "app.multilingual_pilot.Istemci; 3 paralel süreçte host başına toplam ≤1 istek/sn), pdfplumber, scripts/pilot_science20.py (yöntem/örneklem/aşama kalıpları).", "",
          "## 18. İşlem süresi ve bellek", "", f"- {r.get('sure_sn')} sn · süreç bellek tepesi {r.get('ram_mb_tepe')} MB", "",
          "## 19. Erişilemeyen kaynaklar", ""]
    S += [f"- {d['saglayici']}/{d['dil']}: {d.get('neden')}" for d in erisilemeyen[:12]] or ["- Arama sağlayıcılarında erişim hatası yok."]
    S += [f"- {k}: {v}" for k, v in (r.get("robots_reddi") or {}).items()]
    S += ["- Europe PMC / PubMed: arama 13 Aralık 2026 20:31 UTC denemesinde 8 dilin 4'ünde zaman aşımı; tam metin API'si HTTP 406. Bu çalıştırmada kullanılmadı.",
          "- Zorunlu listede olup bu çalıştırmada doğrudan sorgulanmayanlar: FAO/AGRIS, CGIAR, DergiPark, "
          "TR Dizin, TAGEM, TÜBİTAK, CORDIS, kurum arşivleri, USDA ARS, WUR, INRAE, CSIRO, Rothamsted, patent veri tabanları. "
          "Bunların yayınları OpenAlex/Crossref/DOAJ üzerinden dolaylı gelebilir; editör arama bağlantıları aşağıda."]
    for k, v in (r.get("editor_bakabilir") or {}).items():
        S.append(f"  - {k}: " + " · ".join(f"[{d}]({u})" for d, u in list(v.items())[:3]))
    S += ["", "## 20. Güvenilirlik değerlendirmesi", "",
          f"Puan {p['toplam']}/100 — kaynak kalitesi {p['kaynak_kalitesi']}/20, bilimsel kanıt {p['bilimsel_kanit']}/25, "
          f"derinlik {p['arastirma_derinligi']}/20, Türkiye {p['turkiye_uyarlanabilirlik']}/15, özgün katkı {p['ozgun_katki']}/10, "
          f"izlenebilirlik {p['kaynak_izlenebilirligi']}/10. Durum: **{durum}**"
          + ("" if durum == "tamamlandı" else " (bilimsel kanıt puanı 12'nin altında ya da tam metin okunamadı)") + ".",
          "", s.get("guvenilirlik") or "Otomatik seçilmiş alıntılar uzman tarafından kaynağında okunmadan kullanılmamalıdır.", ""]
    return "\n".join(S)


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--sure-dk", type=float, default=None)
    args = a.parse_args(argv)
    ham, sentez = yukle()
    gorevler = json.loads((ROOT / "config" / "bilim_pilot20_gorevler.json").read_text(encoding="utf-8"))["gorevler"]
    tablo, perf, bulgular, teknoloji, bosluk, adaylar_json, denetim = [], [], [], [], [], [], []
    for g in gorevler:
        r = ham.get(g["no"])
        if not r or r.get("hata"):
            tablo.append(f"| {g['no']} | {g['baslik']} | tamamlanmadı | – | – | – | – | – | {(r or {}).get('hata') or 'süre içinde başlatılamadı'} |")
            continue
        s = sentez["gorevler"].get(str(g["no"]), {})
        p, durum, ek = puanla(r, s)
        (CIKTI / f"{g['no']:02d}-{g['ad']}.md").write_text(rapor(r, s, p, durum, ek), encoding="utf-8")
        o = r["ozet"]
        tablo.append(f"| {g['no']} | [{g['baslik']}]({g['no']:02d}-{g['ad']}.md) | {durum} | {o['ham_sonuc']} | {o['ilgili_yayin']} | "
                     f"{ek['olculmus']} | {ek['tam_metin']} | {p['toplam']} | {', '.join(ek['dil'])} |")
        perf.append({"no": g["no"], "sure_sn": r["sure_sn"], "ram_mb_tepe": r["ram_mb_tepe"], "deneme": o["deneme"],
                     "erisilemedi": o["erisilemedi"], "ham_sonuc": o["ham_sonuc"], "ilgili": o["ilgili_yayin"],
                     "tam_metin_denenen": len(r["tam_metin"]), "tam_metin_okunan": ek["tam_metin"], "puan": p, "durum": durum})
        for a_ in r["adaylar"]:
            for c in a_["cozumler"]:
                if c["tur"] == "olculmus_etki":
                    bulgular.append((g, a_, c["cumle"], "özet"))
                    adaylar_json.append({"gorev": g["no"], "iddia_alintisi": c["cumle"], "kaynak": link(a_), "doi": a_.get("doi"),
                                         "okuma": "özet", "lisans": a_.get("lisans"), "asama": a_["asama"],
                                         "durum": "doğrulanacak aday", "hazineye_yazildi": False})
            denetim.append({"gorev": g["no"], "anahtar": a_["anahtar"], "doi": a_.get("doi"), "url": link(a_),
                            "bulan": a_.get("bulan"), "dil": a_.get("dil"), "yil": a_.get("yil"), "acik_erisim": a_.get("acik_erisim"),
                            "lisans": a_.get("lisans"), "alinti_sayisi": len(a_["cozumler"]), "turkiye": a_.get("turkiye")})
            if a_["asama"] in ("prototip", "laboratuvar", "saha", "ticari"):
                teknoloji.append((g, a_))
        for x in r["tam_metin"]:
            for c in x.get("sonuclar") or []:
                if c["tur"] == "olculmus_etki":
                    kay = f"https://doi.org/{x['doi']}" if x.get("doi") else (x.get("pmcid") or x.get("pdf"))
                    bulgular.append((g, {"doi": x.get("doi"), "url": kay}, c["cumle"], f"tam metin {(x.get('pmcid') or x.get('pdf'))}"))
                    adaylar_json.append({"gorev": g["no"], "iddia_alintisi": c["cumle"], "kaynak": kay, "doi": x.get("doi"),
                                         "okuma": f"tam metin ({(x.get('pmcid') or x.get('pdf'))}, {x.get('lisans')})", "lisans": x.get("lisans"),
                                         "asama": x.get("asama"), "durum": "doğrulanacak aday", "hazineye_yazildi": False})
        bosluk += [(g, b) for b in s.get("bosluklar") or []]
    toplam = {k: sum(x[k] for x in perf) for k in ("ham_sonuc", "ilgili", "tam_metin_okunan", "tam_metin_denenen", "sure_sn")}
    tamam = sum(x["durum"] == "tamamlandı" for x in perf)
    hedef = [("Bilimsel araştırma raporu", 20, len(perf)), ("Taranan yayın adayı (ham sonuç)", 1000, toplam["ham_sonuc"]),
             ("İlgili yayın (terim süzgeci; insan değerlendirmesi değil)", 300, toplam["ilgili"]), ("İşlenen izinli tam metin", 20, toplam["tam_metin_okunan"]),
             ("Kaynaklı bulgu adayı (sayı + etki fiili içeren alıntı; arka plan cümleleri dahil, elle ayıklanmadı)", 100, len(bulgular)), ("Yeni bilgi adayı", 50, len(adaylar_json)),
             ("Bilimsel araştırma boşluğu", 20, len(bosluk)), ("Özgün Ar-Ge projesi", 10, len(sentez.get("projeler") or []))]
    H = "| Hedef | Hedef değer | Gerçekleşen |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in hedef)
    (CIKTI / "README.md").write_text("\n".join([
        "# AgroEngine V7 — 20 görevli bilimsel araştırma pilotu", "",
        "13 Aralık 2026, 60 dakikalık çalışma. Maliyet ve fiyat hesabı yok. Alıntılar doğrulanmamış adaydır; bilgi hazinesine "
        "yazılmadı; publish_enabled false.", "",
        "**Puanlar hakkında:** Puanlar kural tabanlı ve cömerttir (DOI oranı, alıntı sayısı, dil sayısı). Alıntıların konuya ve "
        "bulguya uygunluğunu ölçmez. 11, 13, 15, 16 ve 20. görevlerde konu dışı sonuçlar karıştı; bu görevlerin puanı gerçek "
        "kanıt düzeyinden yüksek görünür. Durum ölçütü: bilimsel kanıt puanı ≥12 ve en az bir izinli tam metin okunmuş olmalı; "
        "aksi halde kısmi.", "",
        f"**Durum:** tamamlandı {tamam} · kısmi {len(perf) - tamam} · tamamlanmadı {20 - len(perf)}. "
        f"Toplam tarama süresi {toplam['sure_sn']:.0f} sn" + (f"; çalışma {args.sure_dk:.0f} dk." if args.sure_dk else "."), "",
        "| # | Görev | Durum | Ham sonuç | İlgili yayın | Ölçülmüş etki alıntılı yayın | Tam metin | Puan | Sonuç veren diller |",
        "|---|---|---|---|---|---|---|---|---|", *tablo, "", "## Hedef ve gerçekleşen", "", H, "",
        "Dosyalar: [BILIMSEL_BULGULAR](BILIMSEL_BULGULAR.md) · [YENI_TEKNOLOJILER](YENI_TEKNOLOJILER.md) · "
        "[ARGE_PROJELERI](ARGE_PROJELERI.md) · [ARASTIRMA_BOSLUKLARI](ARASTIRMA_BOSLUKLARI.md) · [NIHAI_RAPOR](NIHAI_RAPOR.md) · "
        "YENI_BILGI_ADAYLARI.json · KAYNAK_DENETIMI.json · MOTOR_PERFORMANSI.json · ham/ (görev başına sadeleştirilmiş tarama)", ""]),
        encoding="utf-8")
    (CIKTI / "BILIMSEL_BULGULAR.md").write_text("\n".join(
        ["# Kaynaklı bilimsel bulgu adayları", "", "Ölçülmüş etki cümleleri (otomatik seçim; doğrulanmadı). Kaynak sütunu okumanın "
         "özetten mi tam metinden mi yapıldığını gösterir.", "", "| Görev | Alıntı | Okuma | Kaynak |", "|---|---|---|---|"] +
        [f"| {g['no']} | {c.replace('|', '/')} | {ok} | {link(a)} |" for g, a, c, ok in bulgular]) + "\n", encoding="utf-8")
    (CIKTI / "YENI_TEKNOLOJILER.md").write_text("\n".join(
        ["# Yeni teknolojiler — aşama ön sınıfı", "", "Aşama, başlık ve özette geçen ifadeye göre otomatik ön sınıftır "
         "(laboratuvar / prototip / saha denemesi / ticari); TRL değildir, editör doğrulaması gerekir.", ""] +
        [x for k in ("laboratuvar", "prototip", "saha", "ticari") for x in
         ([f"## {ASAMA_AD[k]}", ""] + [f"- [{g['no']}] {a['baslik']} ({a.get('yil')}) {link(a)}" for g, a in teknoloji if a['asama'] == k][:40] + [""])] +
        ([sentez["teknoloji_notu"], ""] if sentez.get("teknoloji_notu") else [])), encoding="utf-8")
    (CIKTI / "ARGE_PROJELERI.md").write_text("\n".join(
        ["# Türkiye için özgün Ar-Ge proje önerileri", "", "Öneridir; bilimsel bulgu değildir. Her öneri dayandığı yayınları listeler. "
         "Maliyet tahmini içermez.", ""] + [f"## {i}. {pr['ad']}\n\n{pr['metin']}\n\nDayanak: {', '.join(pr.get('dayanak') or []) or '—'}\n"
                                            for i, pr in enumerate(sentez.get("projeler") or [], 1)]), encoding="utf-8")
    (CIKTI / "ARASTIRMA_BOSLUKLARI.md").write_text("\n".join(
        ["# Bilimsel araştırma boşlukları", "", "Taramada kanıtı bulunamayan ya da Türkiye verisi eksik konular (sentez önerisi).", ""] +
        [f"- [{g['no']} {g['baslik']}] {b}" for g, b in bosluk]) + "\n", encoding="utf-8")
    (CIKTI / "YENI_BILGI_ADAYLARI.json").write_text(json.dumps({"not": "Doğrulanacak aday; hazineye yazılmadı.", "adaylar": adaylar_json},
                                                               ensure_ascii=False, indent=1), encoding="utf-8")
    (CIKTI / "KAYNAK_DENETIMI.json").write_text(json.dumps({"kayit": denetim, "doi_orani": round(sum(1 for d in denetim if d['doi']) / len(denetim), 3) if denetim else 0},
                                                           ensure_ascii=False, indent=1), encoding="utf-8")
    hz = CIKTI / "hazine_kontrolu.json"
    hazine = json.loads(hz.read_text(encoding="utf-8")) if hz.exists() else None
    (CIKTI / "MOTOR_PERFORMANSI.json").write_text(json.dumps({"gorevler": perf, "toplam": toplam, "hazine_kontrolu": hazine,
                                                              "hazine_notu": "data dalı archive/research.duckdb salt okunur; görev çekirdek terimlerinin knowledge_entries payload metninde kaba alt dize eşleşmesi (aşırı sayım olabilir)",
                                                              "ram_mb_tepe": max((x["ram_mb_tepe"] for x in perf), default=None),
                                                              "hedefler": [{"hedef": a, "deger": b, "gerceklesen": c} for a, b, c in hedef]},
                                                             ensure_ascii=False, indent=1), encoding="utf-8")
    nihai = sentez.get("nihai") or ""
    (CIKTI / "NIHAI_RAPOR.md").write_text("\n".join(["# Nihai rapor", "", nihai, "", "## Hedef ve gerçekleşen", "", H, ""]), encoding="utf-8")
    print(f"rapor: {len(perf)} görev, tamamlandı {tamam}, bulgu {len(bulgular)}, aday {len(adaylar_json)}")


if __name__ == "__main__":
    main()
