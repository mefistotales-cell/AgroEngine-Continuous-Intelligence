"""Saha denemesi: sistemin önerisi tarlada işe yarıyor mu? (editör isteği, 23 Aralık 2026)

Sistem yazı üretiyor ama hiçbir önerisi tarlada sınanmadı. Bu modül iki iş yapar:

  plan        : bir öneri için çiftçiye verilecek tek sayfalık deneme planı ve boş ölçüm formu (CSV). Tarlanın bir bölümünde
                alışılmış iş, yanında yeni iş yapılır; bu ikili en az üç kez tekrarlanır. Hangi parselin yeni olduğu kurayla belirlenir.
  degerlendir : doldurulmuş formdan farkı ve belirsizliğini hesaplar. Fark, belirsizliğinden küçükse "kesin değil" der; tekrar
                azsa sonuç vermez. Ekonomik sonuç yalnız çiftçi masraf ve fiyatı yazdıysa hesaplanır.

Denemeler `config/saha_denemeleri.json` içinde tutulur. Depo herkese açıktır: çiftçinin adı, telefonu, köyü ve parsel numarası
yazılmaz; yalnız il ve ortak türü yazılır. Uydurma ya da örnek sonuç bu dosyaya girmez. Yapay zekâ ve ağ yok, yayın yok.

Kullanım:
  python -m app.saha_denemesi plan --kimlik domates-damla-1 --sorun domates-verim-acigi --il Adana \\
      --yeni "Basınç ayarlı damla sulama" --alisilmis "Çiftçinin bugünkü sulaması" --olcu "satılabilir verim" --birim kg/da --cikti deneme/
  python -m app.saha_denemesi degerlendir deneme/domates-damla-1-form.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import random
from statistics import mean, stdev

V2_KATMAN = "Uzman araştırma motorları"
KOK = Path(__file__).resolve().parents[1]
KAYIT, SORUNLAR = KOK / "config" / "saha_denemeleri.json", KOK / "config" / "sorunlar.json"
EN_AZ_TEKRAR, EN_COK_TEKRAR = 3, 12
YENI, ALISILMIS = "yeni", "alışılmış"
SUTUNLAR = ("tekrar", "parsel", "uygulama", "alan_da", "olcum", "masraf_tl_da", "not")
# Student t, iki yönlü %95; serbestlik derecesi = tekrar - 1
T95 = {2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201}


def denemeler(yol=KAYIT) -> list[dict]:
    return json.loads(Path(yol).read_text(encoding="utf-8"))["denemeler"]


def sonuclar(yol=KAYIT) -> list[dict]:
    """Biten ve bırakılan denemeler: hipotez motorunun malzemesi (app/hipotez_motoru.py). Tutmayan sonuç da taşınır."""
    return [{"kimlik": f"saha:{x['kimlik']}", "hipotez": x.get("hipotez"), "metin": f"{x['il']} ilinde denendi. Yeni: {x['yeni']}. Alışılmış: {x['alisilmis']}. Ölçü: {x['olcu']}. Sonuç: "
             + (str((x.get("sonuc") or {}).get("cumle") or "yazılmadı") if x["durum"] == "bitti" else "deneme bırakıldı")} for x in denemeler(yol) if x["durum"] in ("bitti", "birakildi")]


def ozet(yol=KAYIT) -> dict:
    """Olgunluk karnesi için sayılar (app/olgunluk.py)."""
    d = denemeler(yol)
    return {"planlanan": sum(x["durum"] == "plan" for x in d), "suren": sum(x["durum"] == "suruyor" for x in d),
            "biten": sum(x["durum"] == "bitti" for x in d), "ortak": len({x["ortak"] for x in d if x["durum"] != "plan"})}


def dizilis(kimlik: str, tekrar: int) -> list[dict]:
    """Kurayla dağıtılmış parseller. Kura kimliğe bağlıdır: plan yeniden basılınca parsellerin yeri değişmez."""
    if not EN_AZ_TEKRAR <= tekrar <= EN_COK_TEKRAR:
        raise ValueError(f"tekrar {EN_AZ_TEKRAR} ile {EN_COK_TEKRAR} arasında olmalı")
    kura, out = random.Random(kimlik), []
    for t in range(1, tekrar + 1):
        ikili = [YENI, ALISILMIS]
        kura.shuffle(ikili)
        out += [{"tekrar": t, "parsel": f"{t}{h}", "uygulama": u} for h, u in zip("AB", ikili)]
    return out


def plan(kimlik, sorun, il, yeni, alisilmis, olcu, birim, tekrar=4, soru=None, ek="") -> str:
    """Çiftçiye verilecek sayfa. Doz, ilaç ve ürün önermez; önerinin ayrıntısını editörün onayladığı yazı anlatır.
    soru: listedeki sorun yerine denemenin kendi sorusu; ek: hipotezden doğan denemenin bölümleri (app/deneme_masasi.py)."""
    s = {"sorun": soru} if soru else next((x for x in json.loads(SORUNLAR.read_text(encoding="utf-8"))["sorunlar"] if x["id"] == sorun), None)
    if s is None:
        raise ValueError(f"config/sorunlar.json içinde '{sorun}' yok")
    satir = "\n".join(f"| {p['tekrar']} | {p['parsel']} | {p['uygulama']} | | | |" for p in dizilis(kimlik, tekrar))
    return f"""# Tarla denemesi: {yeni}

Deneme kodu: {kimlik}. İl: {il}.

{'Çözmek istediğimiz sorun' if soru else 'Şu soruya cevap arıyoruz'}: {s['sorun']}

Tarlanızın bir bölümünde "{alisilmis}", hemen yanında "{yeni}" uygulanacak ve {olcu} ({birim}) karşılaştırılacak. Aynı ikiliyi tarlanın {tekrar} ayrı yerinde tekrarlıyoruz, çünkü tek bir yerde görülen fark toprağın farkı olabilir.

{ek and ek + chr(10)}## Başlamadan önce

- Deneme küçük tutulur. Tarlanın çoğunda bildiğiniz işi sürdürün.
- İki parselin toprağı, ekim günü, çeşidi ve öteki bakımı aynı olmalı. Aralarındaki tek fark denenen iş olsun.
- Hangi parselde ne yapılacağı kurayla belirlendi. Yerlerini değiştirmeyin; iyi görünen yere yeni uygulamayı koymak sonucu bozar.
- İlaç, gübre ya da yem katkısı söz konusuysa yalnız Türkiye'de ruhsatlı ürün, etiketine göre ve ziraat mühendisi ya da veteriner hekim gözetiminde kullanılır.
- Üründe zarar görürseniz denemeyi bırakın ve bize yazın. Bırakılan deneme de bir sonuçtur.
- Zararın karşılanıp karşılanmayacağını başlamadan yazılı olarak konuşun.

## Parseller ve ölçüm

Hasatta her parselin ortasından ölçün, kenar sıraları almayın. Her iki parselde aynı kişi, aynı kantarla ölçsün. Ölçemediğiniz yeri boş bırakın, tahmin yazmayın.

| Tekrar | Parsel | Uygulama | Alan (dekar) | Ölçüm ({birim}) | Masraf (TL/da) |
|---|---|---|---|---|---|
{satir}

Sulama, ilaçlama, yağış ve don gibi olayları tarihiyle not alın.

## Sonuç

Sonucu size yazılı olarak vereceğiz. Yeni uygulama işe yaramadıysa onu da aynı açıklıkla söyleyeceğiz. Adınız, köyünüz ve parsel numaranız yayımlanmaz.
"""


def form(kimlik, tekrar=4) -> list[dict]:
    return [{**dict.fromkeys(SUTUNLAR, ""), **p} for p in dizilis(kimlik, tekrar)]


def _sayi(x) -> float | None:
    """"1.234,5" ve "1234.5" okunur. Okunamayan dolu hücre hatadır: sessizce boş sayılmaz."""
    x = str(x or "").strip()
    if not x:
        return None
    try:
        v = float(x.replace(".", "").replace(",", ".") if "," in x else x)
    except ValueError:
        raise ValueError(f"sayı okunamadı: {x!r}") from None
    if not math.isfinite(v) or v < 0:
        raise ValueError(f"geçersiz sayı: {x!r}")
    return v


def degerlendir(satirlar, fiyat: float | None = None) -> dict:
    """Eşleştirilmiş fark: her tekrarda yeni eksi alışılmış. fiyat: ürünün çiftçi eline geçen fiyatı (TL, ölçüm birimindeki 1 kg için)."""
    tekrarlar: dict[str, dict] = {}
    for s in satirlar:
        t, u = str(s["tekrar"]).strip(), str(s["uygulama"]).strip()
        if u not in (YENI, ALISILMIS) or u in tekrarlar.get(t, {}):
            raise ValueError(f"tekrar {t}: her uygulama bir kez, '{YENI}' ya da '{ALISILMIS}' diye yazılmalı")
        tekrarlar.setdefault(t, {})[u] = (_sayi(s.get("olcum")), _sayi(s.get("masraf_tl_da")))
    tam = [v for v in tekrarlar.values() if len(v) == 2 and all(v[u][0] is not None for u in v)]
    out = {"tekrar": len(tekrarlar), "olculen": len(tam), "eksik": len(tekrarlar) - len(tam)}
    if len(tam) < EN_AZ_TEKRAR:
        return out | {"sonuc": "yetersiz", "cumle": f"Karşılaştırılabilir {len(tam)} tekrar var; en az {EN_AZ_TEKRAR} gerekir. Sonuç çıkarılmaz."}
    if len(tam) > EN_COK_TEKRAR:
        raise ValueError(f"en çok {EN_COK_TEKRAR} tekrar")
    fark = [v[YENI][0] - v[ALISILMIS][0] for v in tam]
    taban, ort = mean(v[ALISILMIS][0] for v in tam), mean(fark)
    pay = T95[len(tam) - 1] * stdev(fark) / math.sqrt(len(tam))
    alt, ust = ort - pay, ort + pay
    sonuc = "artış" if alt > 0 else "azalış" if ust < 0 else "kesin değil"
    out |= {"alisilmis_ortalama": round(taban, 2), "fark": round(ort, 2), "alt": round(alt, 2), "ust": round(ust, 2),
            "yuzde": round(100 * ort / taban, 1) if taban else None, "sonuc": sonuc}
    ne = {"artış": "Yeni uygulama bu tarlada ölçümü artırdı", "azalış": "Yeni uygulama bu tarlada ölçümü azalttı",
          "kesin değil": "Bu denemede iki uygulama arasında güvenilir bir fark görülmedi"}[sonuc]
    out["cumle"] = (f"{ne}: ortalama fark {_tr(ort)}, olası aralık {_tr(alt)} ile {_tr(ust)} arası ({len(tam)} tekrar). "
                    "Tek tarla ve tek sezonun sonucudur; başka tarlaya genellenmez.")
    masraf = [v[YENI][1] - v[ALISILMIS][1] for v in tam if v[YENI][1] is not None and v[ALISILMIS][1] is not None]
    if fiyat is not None and len(masraf) == len(tam):
        net = [f * fiyat - m for f, m in zip(fark, masraf)]
        pay = T95[len(tam) - 1] * stdev(net) / math.sqrt(len(tam))
        out["net_tl"] = {"ortalama": round(mean(net), 2), "alt": round(mean(net) - pay, 2), "ust": round(mean(net) + pay, 2)}
    return out


def _tr(v: float) -> str:
    return f"{v:,.1f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def main(argv=None):
    p = argparse.ArgumentParser(description="Tarla denemesi planı, ölçüm formu ve sonuç hesabı (yayın yok)")
    alt = p.add_subparsers(dest="is_", required=True)
    a = alt.add_parser("plan")
    for ad in ("kimlik", "sorun", "il", "yeni", "alisilmis", "olcu", "birim"):
        a.add_argument(f"--{ad}", required=True)
    a.add_argument("--tekrar", type=int, default=4)
    a.add_argument("--cikti", required=True)
    b = alt.add_parser("degerlendir")
    b.add_argument("form")
    b.add_argument("--fiyat", type=float, help="ürünün çiftçi eline geçen fiyatı (TL)")
    a = p.parse_args(argv)
    if a.is_ == "degerlendir":
        with open(a.form, encoding="utf-8-sig", newline="") as f:
            ilk = f.readline()
            f.seek(0)
            r = degerlendir(list(csv.DictReader(f, delimiter=";" if ";" in ilk else ",")), a.fiyat)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return r
    metin = plan(a.kimlik, a.sorun, a.il, a.yeni, a.alisilmis, a.olcu, a.birim, a.tekrar)
    cikti = Path(a.cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    (cikti / f"{a.kimlik}-plan.md").write_text(metin, encoding="utf-8")
    with open(cikti / f"{a.kimlik}-form.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, SUTUNLAR, delimiter=";")  # Türkçe Excel noktalı virgülle açar
        w.writeheader()
        w.writerows(form(a.kimlik, a.tekrar))
    print(f"{cikti / a.kimlik}-plan.md ve -form.csv yazıldı")


if __name__ == "__main__":
    main()
