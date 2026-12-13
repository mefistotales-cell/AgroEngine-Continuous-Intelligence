"""#421 özet: reports/pilot-20/ozet.json ve pilotların kayit.json dosyalarından README.md (özet tablo) üretir.

Pilot 20 (Türkiye 2035 yol haritası) raporuna, öteki 19 pilotun eksiklerinin konu sayımı ve kanıt durumu eklenir;
bu bir yol haritası önerisi değil, yol haritası için kanıt envanteridir (kaynaksız hedef ya da sayı yazılmaz).

    python scripts/pilot20_ozet.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "pilot-20"


def eksik_sayimi():
    konu, neden = Counter(), Counter()
    for kp in sorted(OUT.glob("[0-9][0-9]-*/kayit.json")):
        if kp.parent.name.startswith("20-"):
            continue
        k = json.loads(kp.read_text(encoding="utf-8"))
        for e in ((k["sonuc"].get("eksikler") or {}).get("eksikler") or []):
            konu[e.get("konu") or "?"] += 1
            neden[(e.get("konu") or "?", (e.get("neden") or "")[:110])] += 1
    return konu, neden


def main():
    o = json.loads((OUT / "ozet.json").read_text(encoding="utf-8"))
    p = o["pilotlar"]
    durum = Counter(x["durum"] for x in p)
    sure = sum(x.get("sure_sn") or 0 for x in p)
    ram = max((x.get("bellek_mb") or 0) for x in p)
    sat = ["# 20 gerçek araştırma pilotu (#421) — özet", "",
           f"Çalıştırma başlangıcı: {o['baslangic']} (UTC). Yürütücü: `app.arastirma_yurutucu` (13 adım, mevcut motorlar); "
           "ortak hazine: data dalındaki `archive/research.duckdb` (salt okunur). Ek okuma: Bakanlık/TAGEM OpenAlex künyeleri "
           "(`datasets/bilim/tob_kunyeler.jsonl.gz`), konu başına en yeni 40 yayının OpenAlex özeti ve Türkiye adresli maliyet "
           "yayınları (`maliyet_kaynaklari.json`). Özet metinleri saklanmadı; yalnız en çok 300 karakterlik alıntı. Yayın yok, "
           "hazineye yazılmadı (tek yazar kuralı), publish_enabled false.", "",
           f"**Durum:** tamamlandı {durum.get('tamamlandı', 0)} · kısmi {durum.get('kısmi', 0)} · "
           f"tamamlanmadı {durum.get('tamamlanmadı', 0)}. Toplam yürütücü süresi {round(sure, 1)} sn; en yüksek bellek {ram} MB "
           "(sunucu sınırı 2 GB; pilotlar sırayla çalıştı, sunucu kapasitesine sığar).", "",
           "**Başarı ölçütü:** 13 adımın hepsi çalıştı; sorusu maliyet/kârlılık olan pilotta ekonomik hesap ya da 2020 sonrası "
           "kaynaklı yayın değeri var; en az bir yayından okunmuş sayısal bilimsel bulgu var. Biri eksikse “kısmi”, gerekçesi "
           "pilot kartında yazılıdır.", "",
           "| # | Pilot | Durum | Süre sn | RAM MB | Motor kaynağı | DOI (rapor) | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik | Rapor |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    import re
    for x in p:
        klasor = next((d.name for d in OUT.glob(f"{x['no']:02d}-*") if d.is_dir()), "")
        rp = OUT / klasor / "rapor.md"
        if rp.exists():  # raporun tamamındaki benzersiz DOI (motor kaynakları + bulgu ve maliyet yayınları)
            x["doi"] = len(set(re.findall(r"https://doi\.org/(10\.[^\s)|>\]]+)", rp.read_text(encoding="utf-8"))))
        sat.append(f"| {x['no']} | {x['baslik']} | {x['durum']} | {x.get('sure_sn')} | {x.get('bellek_mb')} | {x.get('kaynak', '—')} | "
                   f"{x.get('doi', '—')} | {x.get('ozet_bulgulu_yayin', '—')} | {x.get('maliyet_yayini', 0)} ({x.get('maliyet_yayini_2020', 0)}) | "
                   f"{x.get('eksik', '—')} | [rapor]({klasor}/rapor.md) |")
    kismi = [x for x in p if x["durum"] != "tamamlandı"]
    if kismi:
        sat += ["", "## Tamamlanmayan kalemler ve gerekçesi", ""]
        for x in kismi:
            kp = next(OUT.glob(f"{x['no']:02d}-*/rapor.md"), None)
            gerekce = ""
            if kp:
                for satir in kp.read_text(encoding="utf-8").splitlines():
                    if satir.startswith("| Başarı durumu"):
                        gerekce = satir.split("|")[2].strip()
                        break
            sat.append(f"- **{x['no']}. {x['baslik']}**: {gerekce}")
    konu, neden = eksik_sayimi()
    sat += ["", "## Ortak eksikler (19 pilot, konu × neden)", "", "| Konu | Eksik sayısı |", "|---|---|"]
    sat += [f"| {k} | {v} |" for k, v in konu.most_common()]
    sat += ["", "En sık nedenler:", "", "| Konu | Neden | Sayı |", "|---|---|---|"]
    sat += [f"| {k} | {n} | {v} |" for (k, n), v in neden.most_common(15)]
    kesif = sorted(OUT.glob("[0-9][0-9]-*/acik-kesif.json"))
    if kesif:
        sat += ["", "## Açık kaynak keşfi: hazinede bulunamayanı araştırma (`scripts/pilot20_kesif.py`)", "",
                "Her pilotun görev kuyruğundaki konusuna uygun en öncelikli eksiği, `app.cozum_kesfi` ile 6 dilde açık "
                "kaynaklarda (OpenAlex, Europe PMC, Crossref, DOAJ, Semantic Scholar; robots kapısı) arandı. Adaylar "
                "doğrulanacak bilgi adayıdır; hazineye yazılmadı. Konu ilgisi otomatik ölçüldü, bazı adaylar konu dışı olabilir. "
                "Eksik metni \"uzman motor ya da veri yok\" olan görevlerde konu metni aranır; sözlükte karşılığı olmayan "
                "konular yalnız Türkçe aranır (çeviri eklenmez), bu yüzden sonuç azdır. Konusunda kuyruk görevi olmayan "
                "pilotta (4, 12, 17) pilot başlığı arandı.", "",
                "| # | Aranan eksik | Konu / ürün | İlgili yayın | Aday cümleli | Ölçülmüş etki | Türkiye adresli | Süre (sn) |",
                "|---|---|---|---|---|---|---|---|"]
        for j in kesif:
            k = json.loads(j.read_text(encoding="utf-8"))
            g, o = k["gorev"], k["ozet"]
            sat.append(f"| {int(j.parent.name[:2])} | {g['eksik'][:70]} | {g['konu']} / {g.get('urun') or '—'} | "
                       f"{o.get('ilgili_yayin')} | {o.get('cozum_cumlesi_olan')} | {o.get('olculmus_etki_olan')} | "
                       f"{o.get('turkiye_adresli')} | {k['sure_sn']} |")
    sat += ["", "## Kapatmak için gerekenler (uydurma yok; editör kararı)", "",
            "- **Maliyet:** AgroEngine maliyet kataloğunda ürün × il kullanım miktarı (gübre, mazot, ilaç, tohum, işçilik, sulama) "
            "kaynakla girilmedikçe güncel TL/da hesabı yapılmaz. Bu raporlardaki yayın değerleri aday kaynaktır; "
            "editör doğruladıktan sonra yetkili toplayıcı kataloğa yazar.",
            "- **Bilimsel bulgu:** özetlerden çıkan alıntılar doğrulama adayıdır; tam metin (PDF) sunucuda `tob_belge` "
            "kuyruğunda işlenir (CC önce, döngü başına 4 belge).",
            "- **Türkiye uyarlaması:** işletme ölçeği, altyapı, mevzuat ve hayvan refahı/bitki sağlığı etkenleri için saha ya da "
            "resmî kayıt gerekir; bu çalışmada veri yok.",
            "- **İşlenen PDF:** bu yerel çalıştırma PDF indirmedi (0); sunucudaki ilk `tob_belge` sonucu döngü bitince eklenecek.", ""]
    (OUT / "README.md").write_text("\n".join(sat) + "\n", encoding="utf-8")
    # Pilot 20'ye kanıt envanteri
    r20 = next(OUT.glob("20-*/rapor.md"), None)
    if r20:
        metin = r20.read_text(encoding="utf-8")
        isaret = "## Yol haritası için kanıt envanteri (öteki 19 pilot)"
        kesif_isaret = "## Açık kaynak keşfi (hazinede bulunamayanı araştırma)"  # pilot20_kesif bölümü korunur
        kesif = metin[metin.index(kesif_isaret):].split(isaret)[0].rstrip() + "\n" if kesif_isaret in metin else ""
        metin = metin.split(kesif_isaret)[0].split(isaret)[0].rstrip() + "\n\n"
        ek = [isaret, "", "Bu bölüm yol haritası önerisi değildir; 19 pilotun kanıt ve eksik durumunu sayar. Hedef, takvim ya da "
              "yatırım tutarı kaynaksız yazılmaz.", "",
              "| # | Pilot | Durum | Özetten bulgulu yayın | Maliyet yayını (2020+) | Eksik |", "|---|---|---|---|---|---|"]
        ek += [f"| {x['no']} | {x['baslik']} | {x['durum']} | {x.get('ozet_bulgulu_yayin', '—')} | {x.get('maliyet_yayini', 0)} "
               f"({x.get('maliyet_yayini_2020', 0)}) | {x.get('eksik', '—')} |" for x in p if x["no"] != 20]
        ek += ["", "Ortak eksik konuları:", "", "| Konu | Eksik |", "|---|---|"] + [f"| {k} | {v} |" for k, v in konu.most_common()]
        r20.write_text(metin + "\n".join(ek) + "\n" + ("\n" + kesif if kesif else ""), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
