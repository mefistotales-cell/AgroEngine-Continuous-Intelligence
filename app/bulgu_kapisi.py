"""Bulgu kapısı: bir cümle hafızaya bulgu olarak girmeden önce geçtiği tek süzgeç.

Neden var (22 Aralık 2026 ölçümü): hafızaya girecek 6.747 "bulgu"dan rastgele 110'u okundu; yalnız %75'i gerçekten bulguydu. Kalanı
öneri, yöntem cümlesi, genel bilgi ya da kısaltmadan ikiye bölünmüş yarım cümleydi. Her modül kendi süzgecini yazdığı için aynı hata
başka yerde yeniden çıkıyordu. Artık özetten cümle seçen her yol (`cozum_kesfi.cozum_cumleleri`) buradan geçer.

Sınıflar: "bulgu" (çalışmanın sonucu), "öneri" (ne yapılmalı; bulgu sayılmaz, ayrı tutulur), None (alınmaz; nedeni yazılır).

Hata geri gelmesin diye sınavı vardır: `config/bulgu_sinavi.json`, elle etiketlenmiş cümleler. `tests/test_bulgu_kapisi.py` her
değişiklikte doğruluğu ölçer; düşerse birleştirme kapısı kırmızı olur. Kapıdan kaçan yeni hata, cümlesi sınava eklenerek kapatılır.

Sınır: kurallar İngilizce özetler için ölçüldü. Kapı cümlenin türüne bakar; cümlenin doğru olup olmadığını göstermez.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

V2_KATMAN = "Veri temizleme ve doğrulama"
SURUM = "1"  # kural değişip kayıtlar yeniden üretilince artırılır; kaydın `revision` alanına yazılır
SINAV = Path(__file__).resolve().parents[1] / "config" / "bulgu_sinavi.json"

# Sonuç işareti: cümle bir değişim, karşılaştırma ya da çıkarım bildiriyor.
SONUC = re.compile(
    r"\b(significant(ly)?|higher|lower|highest|lowest|greater|greatest|better|best|worse|superior|than|versus|(?<!were )(?<!was )compared (to|with)|"
    r"relative to|(show|indicat|demonstrat|reveal|suggest)ing|"
    r"increased|increases|decreased|decreases|reduced|reduces|improved|improves|enhanced|enhances|declined|yielded|produced|achieved|reached|"
    r"show(s|ed|n)?|found|reveal(s|ed)?|indicat(e|es|ed)|demonstrat(e|es|ed)|conclud(e|es|ed)|suggest(s|ed)?|confirm(s|ed)?|"
    r"resulted in|led to|outperform\w*|correlat\w+|did not|no (significant|effect|difference)|not affected|saved?|saves)\b", re.I)
# Amaç ve konu cümlesi: sonuç işareti taşısa da bulgu değildir ("this study aimed to find higher...").
AMAC = re.compile(
    r"\b(aim(s|ed)?|objectives?|purpose|goals?) (of|was|were|is|are|to|at)\b"
    r"|\b(this|the present|the current|our|present) (study|paper|work|research|article|review|experiment|investigation|trial)\b[^.]{0,40}\b"
    r"(aim|deal|investigat|examin|evaluat|assess|explor|review|focus|analy[sz]e|present|discuss|describ|attempt|seek|quantif|determin|compar)\w*"
    r"|\bwe (aim(ed)?|investigated?|examined?|evaluated?|assess(ed)?|stud(y|ied)|tested|compared?|used?|measured?|collected|developed|propose)\b"
    r"|^to (evaluate|assess|determine|investigate|examine|study|explore|test)\b[^.]*\b(we|was|were)\b", re.I)
# Yöntem cümlesi: ne yapıldığını anlatır. Yalnız sonuç işareti yoksa elenir.
YONTEM = re.compile(
    r"\b(was|were|is|are) (then |also |further |subsequently |randomly |both )?"
    r"(conducted|carried out|undertaken|performed|designed|initiated|determined|quantified|calculated|estimated|measured|collected|counted|"
    r"analy[sz]ed|evaluated|assessed|compared|investigated|examined|tested|selected|arranged|refined|implemented|defined|used|utili[sz]ed|"
    r"applied|monitored|sampled|modell?ed|provided|planted|fed|allocated|assigned|divided|considered|surveyed|obtained from|laid out)\b"
    r"|\b(tools|software|materials|methods|models?) used (in|for)\b", re.I)
# Deneme düzeni ve "…belirlemek için ölçüldü": cümlede sonuç işareti görünse de anlatılan yöntemdir.
DUZEN = re.compile(
    r"^(the |two |three |a total of )?(\w+[ -]){0,2}(experiments?|trials?|field studies|surveys?) (was|were) (conducted|carried out|laid out|performed|arranged)\b"
    r"|\b(was|were) (\w+ )?(\w+ed|chosen|grown) (as [^.,;]{0,60} )?(in order )?to (determine|evaluate|assess|examine|investigate|test|compare|quantify|identify|"
    r"estimate)\b", re.I)
DENEME = re.compile(r"^(the |a total of |in total,? )?(\w+[ -]){0,3}(treatments?|experiments?|trials?|diets?|surveys?|questionnaires?|samples?)\b[^.]{0,60}?"
                    r"\b(were|was|included|comprised|consisted|lasted)\b(?! (significant|found|shown|higher|lower|the (most|best)|effective|superior|not))", re.I)
# "calculated as 7.76%", "estimated at 12 t": yöntem fiili ama ölçülen değeri veriyor.
DEGER = re.compile(r"\b(calculated|estimated|determined|measured|recorded|quantified) (as|at|to be|between)\b[^.]{0,20}\d", re.I)
ONERI = re.compile(
    r"\b(should|must|recommend\w*|it is (therefore |thus |also )?(vital|essential|necessary|important|crucial|advisable)|need(s|ed)? to|the need (for|to)|"
    r"(is|are) (essential|vital|crucial|necessary|needed|required) (for|to)|we (suggest|advise|propose)|policy ?makers|"
    r"(study|paper|research|authors?) (therefore |thus |also )?suggests? (?!that\b)\w+(ing|ate)?\b)", re.I)
# "Önerilen doz", "gübre önerisi": denemedeki uygulamanın adıdır, öneri cümlesi değildir.
ONERILEN_DOZ = re.compile(r"\brecommended (rates?|dos(e|es|age)|levels?|application|n\b|nitrogen|fertili[sz]er|practices?|amounts?|values?|limits?)|"
                          r"\b(fertili[sz]er|nutrient|nitrogen|n|dose) recommendations?\b", re.I)
# Önem ve bağlam cümlesi: çalışmanın değerini ya da konunun önemini anlatır, sonuç bildirmez.
GENEL = re.compile(
    r"\b(provides? (an? |the )?((\w+ ){0,4})(basis|reference|insights?|guidance|information|data|foundation) (for|on|into|to)|of great significance|"
    r"to the best of our knowledge|in recent years|has (only )?recently|(future|further) (research|studies|work)|"
    r"(is|are) (now |currently |still )?(an?|one of( the)?) (\w+ ){0,3}(problems?|concerns?|challenges?|issues?|threats?|staple|crops?|indicators?))\b", re.I)
# Başkasının bulgusu: "Previous studies suggest…". Okunan çalışmanın sonucu değildir.
BASKASI = re.compile(r"^([\w ]{1,30}, )?((experimental|previous|recent|many|several|numerous|some|other|earlier|existing|prior) )+(studies|research|reports?|works?|authors)\b"
                     r"|^(studies|research|reports) (have|has|suggests?|shows?|indicates?|reports?)\b", re.I)
ACIK_SONUC = re.compile(r"\b(show(s|ed|n)?|found|reveal(s|ed)?|demonstrat(es|ed)|conclud(es|ed)|confirm(s|ed)|indicat(es|ed)?)\b", re.I)
# Kaynakça satırı ya da atıf girdisi: sayılar cilt/sayfa numarasıdır, bulgu değil.
KAYNAKCA = re.compile(r"doi\.org/|https?://|\bdoi:\s*10\.|\b\d+\s*\(\d+\)\s*[:,]\s*\d+|\b(?:vol|pp)\.\s*\d+|"
                      r"(?:\b[A-ZÇĞİÖŞÜ][\w'-]+,\s+(?:[A-Z]\.\s*){1,3}[,&]?\s*){2,}", re.I)
# Başka çalışmaya atıfla aktarılan bulgu (et al., "(Yazar, 2019)", "Yazar (2019)") okunan yayının sonucu değildir.
ATIF_CUMLE = re.compile(r"\bet al\b|\bve ark\b|\([A-ZÇĞİÖŞÜ][^()]{0,60}?,?\s(?:19|20)\d{2}[a-z]?\s*[;)]|"
                        r"\b[A-ZÇĞİÖŞÜ][\w'-]+(?:\s(?:and|&|ve|y|e|und)\s[A-ZÇĞİÖŞÜ][\w'-]+)?\s\((?:19|20)\d{2}[a-z]?\)")
KIRIK_SON = re.compile(r"(?:\b(?:in|of|by|with|and|to|the|from|on|for) [A-Z]|\b(?:cv|cvs|vs|spp?|var|subsp|ssp|approx|ca|cf|Fig|Ps|i\.e|e\.g))\.$")
# "residual N.", "applied P.": tek harf element ya da birim olabilir; o zaman cümle bütündür.
ELEMENT = re.compile(r"\b[NPKSBC]\.$")


KISALTMA = re.compile(r"(?:^|[\s(\"'‘“])(?:cv|cvs|vs|spp?|var|subsp|ssp|approx|ca|cf|Figs?|Dr|St|No|Ps|incl|i\.e|e\.g|al)\.$")
TEK_HARF = re.compile(r"(?:^|[\s(\"'‘“])[A-Z]\.$")


def kisaltmada_kesildi(once: str, sonra: str) -> bool:
    """Cümle bölücü bir kısaltmanın noktasında mı kesti? "R. solani" kesilmez; "residual N. The" kesilir."""
    return bool(KISALTMA.search(once)) or bool(TEK_HARF.search(once) and sonra[:1].islower())


def sinifla(cumle: str) -> tuple[str | None, str]:
    """(sınıf, neden). Sınıf None ise cümle bulgu ya da öneri olarak alınmaz."""
    c = " ".join((cumle or "").split())
    if len(c) < 25:
        return None, "kısa"
    if c[0].islower() and not c[1:2].isupper():
        return None, "yarım: başı kopuk"
    if KAYNAKCA.search(c) or ATIF_CUMLE.search(c):
        return None, "kaynakça ya da atıf"
    if BASKASI.search(c):
        return None, "başka çalışmaların bulgusu"
    if KIRIK_SON.search(c) and not ELEMENT.search(c):
        return None, "yarım: sonu kopuk"
    acik = bool(ACIK_SONUC.search(c))
    if AMAC.search(c) and not acik:
        return None, "amaç"
    if DUZEN.search(c) and not acik:
        return None, "yöntem"
    sonuc = bool(SONUC.search(c)) or bool(DEGER.search(c))
    if (YONTEM.search(c) or DENEME.search(c)) and not sonuc:
        return None, "yöntem"
    if ONERI.search(ONERILEN_DOZ.sub(" ", c)):
        return "öneri", ""
    if GENEL.search(c) and not acik:
        return None, "genel bilgi"
    return "bulgu", ""


def kararsiz(cumle: str) -> bool:
    """Kapıdan geçti ama sınırda: sonuç işareti yok ya da eleyen bir kalıp da var. Bağımsız yargıca önce bunlar sorulur."""
    c = " ".join((cumle or "").split())
    return sinifla(c)[0] == "bulgu" and (not (SONUC.search(c) or DEGER.search(c))
                                         or any(k.search(c) for k in (AMAC, DUZEN, YONTEM, DENEME, GENEL)))


def sec(cozumler) -> dict | None:
    """Bir yayının aday cümlelerinden hafızaya yazılacak olanı: kapıdan geçen ilk sonuç cümlesi, yoksa ilk öneri, yoksa None."""
    gecen = [(c, s) for c in cozumler or [] if isinstance(c, dict) and (s := sinifla(c.get("cumle"))[0])]
    return next((c for c, s in gecen if s == "bulgu"), gecen[0][0] if gecen else None)


def tur(cumle: str, onceki: str = "nitel_etki") -> str | None:
    """Kaydın `finding_type` alanı: kapıya göre "oneri", yoksa seçicinin verdiği etki türü. Kapıdan geçmeyen cümlede None."""
    s = sinifla(cumle)[0]
    return "oneri" if s == "öneri" else (onceki if onceki != "oneri" else "nitel_etki") if s else None


def olc(kayitlar) -> dict:
    """Etiketli cümlelerde kapının doğruluğu. isabet: "bulgu" dediklerinin gerçekten bulgu olanı; yakalama: bulguların geçeni."""
    puan = [(k["etiket"], sinifla(k["cumle"])[0]) for k in kayitlar if k["etiket"] != "tartışmalı"]
    dedi, gercek = [e for e, s in puan if s == "bulgu"], [s for e, s in puan if e == "bulgu"]
    return {"cumle": len(puan), "isabet": round(sum(e == "bulgu" for e in dedi) / len(dedi), 3) if dedi else None,
            "yakalama": round(sum(s == "bulgu" for s in gercek) / len(gercek), 3) if gercek else None,
            "kapisiz_isabet": round(len(gercek) / len(puan), 3) if puan else None}


def sinav(yol=SINAV) -> dict:
    """Kapının sınav sonucu; `gecti` yanlışsa kapı bozulmuştur ve yeni bulgu yazılmamalıdır."""
    s = json.loads(Path(yol).read_text(encoding="utf-8"))
    r = {"hepsi": olc(s["cumleler"]), **{y: olc([k for k in s["cumleler"] if k["yari"] == y]) for y in s["yarilar"]}}
    return {**r, "gecti": all(r["hepsi"][k] >= v for k, v in s["alt_sinir"].items())}


if __name__ == "__main__":
    print(json.dumps(sinav(), ensure_ascii=False))
