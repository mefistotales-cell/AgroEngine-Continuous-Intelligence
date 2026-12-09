"""Türkçe pilot dosyaları, proje fişleri ve kaynaklı maliyet örneğini üret."""

import json
from pathlib import Path
import argparse
from app.agtech import DATA, pilots, scenario, csvout
from app.agtech_discovery import save
from app.agtech_records import format_questions, decision_sheet

SOLAR = "https://www.mdpi.com/2071-1050/18/10/4786"
OPEN_IRR = "https://doi.org/10.1016/j.ohx.2023.e00458"
EXTRA = {
    8: "Konya çalışması şebeke bağlantılı 45 m basma yüksekliğinde 10 da için −2.697 USD, 50 da için +3.551 USD proje NBD’si bildiriyor. Bunlar çalışmanın kendi model sonuçlarıdır. "
    + SOLAR
    + "\n\nHindistan karşılaştırması için su çekimi ve şebekeye satış teşvikini birlikte incele. https://www.ilri.org/knowledge/publications/selling-sunlight-or-using-it-pump-groundwater-causal-evidence-gujarats-grid",
    11: "İspanya’daki proje denemesinde budama artığı toplamanın belirli bir makinedeki maliyeti 16,30 EUR/t olarak bildirildi. Türkiye’de teslim maliyeti için nem, taşıma ve depolama ayrıca ölçülmeli. https://eu-cap-network.ec.europa.eu/projects/practice-abstracts/olive-pruning-harvesting-background-and-conclusions-after-testing_en",
    17: "Open_Irr tasarımında 2023 yılı donanım bedeli yaklaşık 250 USD olarak bildirilmiş. Bu tutar güncel Türkiye teklifi veya anahtar teslim kurulum bedeli değildir. "
    + OPEN_IRR,
}


def solar_cases():
    # Yalnız PV alt sistemi; sabit saha giderleri veya su kazancı varsayılmıyor.
    for size, label, kw in [(10, "küçük", 1), (50, "orta", 5), (100, "büyük", 10)]:
        for state, tariff in [("kötümser", 0.08), ("temel", 0.135), ("iyimser", 0.20)]:
            consumption = 0.6
            vals = dict(
                capex=kw * 1010,
                years=25,
                discount_rate=0.08,
                cost_saving=kw * 1608 * consumption * tariff,
                opex_change=kw * 1010 * 0.02,
            )
            yield dict(
                name="Konya PV alt sistemi",
                scale=label,
                scenario=state,
                size=size,
                unit="da",
                price_year=2026,
                currency="USD",
                claim_class="model varsayımı",
                scope_source=SOLAR,
                assumptions="Tasarım örneği: 10 da/kWp ve %60 öz tüketim paket varsayımıdır. "
                "Yalnız PV, mevcut pompa, satış geliri sıfır. Arazi, bağlantı ve kredi kapsam dışı. "
                "Makalede ölçülen işletme sonucu değildir.",
                params={
                    k: dict(
                        value=v,
                        kind="varsayım",
                        source=SOLAR,
                        note="Tablo 2–3 ve bölüm 2.4 temelinde paket senaryosu",
                    )
                    for k, v in vals.items()
                },
            )


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    domestic = json.loads((DATA / "turkiye_okumalari.json").read_text())
    sources = json.loads((DATA / "reading_list.json").read_text())
    projects = json.loads((DATA / "projects.json").read_text())
    for p in pilots():
        folder = out / "pilotlar"
        folder.mkdir(exist_ok=True)
        extra = EXTRA.get(p["id"], "")
        content = f"""# {p["id"]:02}. {p["name"]}

**Araştırma durumu** · Kaynaklı ön çalışma ve pilot protokolü. Yerel ölçüm bekleniyor.

## Yayından elde edilen bulgu

{p["finding"]} {p["source"]}

{extra}

## Türkiye pilotu

**Önerilen yer ve üretim sistemi** · {p["region"]}

{p["design"]} Başlangıçta işletme büyüklüğünü, ekipman yaşını ve mevcut uygulamayı kayda geçir. Deneme boyunca kontrol ve uygulama maliyetlerini aynı fiyat dönemi ve aynı satış sınıfıyla izle.

**Birincil ölçüt** · {p["kpi"]}

**Başarısızlık koşulu ve belirsizlik** · {p["risk"]}. Veri kesintilerini ve olumsuz sonuçları deneme günlüğünde sakla. Katılım sağlayacak işletme ve kurum henüz teyit edilmedi.

## İşletme ekonomisi

{p["economy"]}. Kontrol ile uygulama arasındaki yıllık farktan bakım, eğitim, duruş ve ek işçilik giderlerini düş. Ürün fiyatındaki genel artışı teknoloji kazancı olarak yazma. Birim sonuç için bitkisel üretimde dekar, hayvancılıkta baş veya kg süt, lojistikte parti veya ton kullan.

Küçük işletmede kiralama ve ortak kullanım, orta işletmede hizmet alımı, büyük işletmede satın alma için tarihli teklif istenir. Kapasiteyi gerçek sezon saatleriyle sınırla. Kötümser durumda daha az kullanım ve daha fazla duruş, iyimser durumda kanıtlanmış üst kullanım, temelde ölçülen gerçekleşme kullanılır. Yerel fiyat ve karşılaştırmalı ölçüm eksikken net TL fayda, NBD ve geri ödeme açık kalır.

## Kanıt ve uygulama kapıları

Saha gözleminde seçilim etkisini, modellemede varsayım duyarlılığını ve tedarikçi beyanında çıkar ilişkisini ayrı kaydet. TRL için incelenen cihaz veya sürümün deney raporu gerekir. Üretici görüşmesinde servis mesafesi, yedek parça, mevcut ekipmana bağlantı, eğitim, izin ve lisans sorulur. İl düzeyi ön eleme için paketteki il-pilot tablosu kullanılabilir.

## Ek okuma adayları

""" + "\n".join("- " + s for s in sources[p["id"] - 1])
        local = domestic[p["id"] - 1]
        content += (
            "\n\n## Türkiye literatüründe takip edilecek kayıt\n\n"
            + local["title"]
            + " · "
            + local["url"]
            + "\n"
        )
        if p["id"] == 14:
            content += "\nTürkiye anketinde ulaşılan 73 işletmeden 39’u yanıt verdi, katılımcılar toplam 109 robot bildirdi. Bu sonuç yerel kullanım kanıtıdır. Yatırım kârlılığı için karşılaştırmalı maliyet ve gelir gerekir.\n"
        (folder / f"P{p['id']:02}.md").write_text(content)
    lines = [
        "# Yerel prototip ve hizmet önerileri",
        "Başlangıç bütçeleri için tarihli TL teklifleri bekleniyor. Yerli montaj ve servis kapasitesi her proje için ayrıca doğrulanmalı.",
    ]
    for pr in projects:
        lines.extend(
            [
                f"## {pr['id']}. {pr['name']}",
                f"**Bölge ve problem** · {pr['region']}. {pr['problem']}",
                pr["design"],
                f"**Teknik ihtiyaç ve bütçe** · {pr['bom']}. {pr['budget_method']}",
                f"**Ekonomik fayda** · {pr['economic_benefit']}",
                f"**Ekip ve bakım** · {pr['experts']}. {pr['maintenance']}",
                f"**Risk** · {pr['risk']}",
                f"**Başarı ölçütü** · {pr['success']}",
                f"**İncelenecek program** · {pr['funding_review']}. Uygunluk henüz doğrulanmadı.",
                pr["source"],
                format_questions(decision_sheet(pr)),
            ]
        )
    (out / "10_PROJE.md").write_text("\n\n".join(lines) + "\n")
    cases = list(solar_cases())
    save(out / "ekonomi_girdileri.json", cases)
    csvout(
        out / "ekonomi_9_senaryo.csv",
        (
            {
                "olcek": c["scale"],
                "senaryo": c["scenario"],
                "alan_da": c["size"],
                "para_birimi": c["currency"],
                **scenario(c),
                "varsayimlar": c["assumptions"],
            }
            for c in cases
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
