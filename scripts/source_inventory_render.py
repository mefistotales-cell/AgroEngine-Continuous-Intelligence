"""config/source_inventory.json → docs/KAYNAK_ENVANTERI.md (yalnızca biçimlendirme; yeni bilgi üretmez).

Kullanım: python scripts/source_inventory_render.py [--check]
--check: dosya güncel değilse 1 ile çıkar (tests/test_source_inventory.py de aynısını sınar).
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "config/source_inventory.json"
OUT = ROOT / "docs/KAYNAK_ENVANTERI.md"

KATMAN = {"iklim": "İklim", "su": "Su", "toprak": "Toprak", "hayvancilik": "Hayvancılık", "teknoloji": "Teknoloji",
          "bilim": "Bilim", "ekonomi": "Ekonomi", "bitkisel": "Bitkisel üretim"}
KATMAN_SIRA = ["iklim", "su", "toprak", "hayvancilik", "teknoloji", "bilim", "ekonomi", "bitkisel"]
DURUM = {"mukerrer": "mükerrer", "genislet": "genişlet", "yeni": "yeni"}
ROBOTS = {"serbest": "serbest", "kismen": "kısmen yasak", "engelli": "engelli", "yok_4xx": "robots.txt yok (4xx)", "erisilemedi": "erişilemedi"}
UCRET = {"ucretsiz": "ücretsiz", "ucretsiz_hesapla": "ücretsiz, hesap ya da anahtarla", "kismen_ucretli": "kısmen ücretli"}
GUVEN = {"resmi_olcum": "resmî ölçüm", "resmi_istatistik": "resmî istatistik", "model": "model", "uydu_tahmini": "uydu tahmini",
         "uydu_ve_istasyon": "uydu ve istasyon karması", "bibliyografik": "bibliyografik künye", "kurumsal_derleme": "kurumsal derleme",
         "ticari": "ticari"}
DOGRULAMA = {"dogrulandi": "doğrulandı", "kismen": "kısmen doğrulandı", "dogrulanamadi": "doğrulanamadı"}
ONCELIK = {1: "1. Birinci öncelik (editör, 9 Aralık 2026 10:08)", 2: "2. İkinci öncelik: Türkiye'nin kurumsal kaynakları",
           3: "3. Diğer kaynaklar"}


def _cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


def _block(s):
    d = s["destek"]
    out = [f"#### {s['ad']} (`{s['id']}`)", ""]
    rows = [
        ("Kurum", s["kurum"]),
        ("Öncelik", f"{s['oncelik']}"),
        ("Katman", ", ".join(KATMAN[k] for k in s["katmanlar"]) + f" (ana katman: {KATMAN[s['ana_katman']]})"),
        ("Adres", s["adres"] + (f"; erişim: {s['erisim_adresi']}" if s["erisim_adresi"] and s["erisim_adresi"] != s["adres"] else "")),
        ("Erişim yöntemi", s["erisim_yontemi"]),
        ("Destek", f"API: {d['api']}; RSS: {d['rss']}; HTML: {d['html']}; PDF: {d['pdf']}"),
        ("Biçimler", ", ".join(s["bicimler"]) if s["bicimler"] else "doğrulanamadı"),
        ("Lisans", f"{s['lisans']} [{DOGRULAMA[s['lisans_durumu']]}]"),
        ("Veri kökeni", s["veri_koken"]),
        ("Güvenilirlik türü", f"{GUVEN[s['guvenilirlik']]}. {s['guvenilirlik_notu']}"),
        ("Güncelleme sıklığı", s["guncelleme"]),
        ("Coğrafi kapsam", s["cografi_kapsam"]),
        ("Tarihsel kapsam", s["tarihsel_kapsam"]),
        ("robots.txt", f"{ROBOTS[s['robots']['durum']]} ({s['robots']['alan_adi']}). {s['robots']['not']}"),
        ("Ücret", UCRET[s["ucret"]] + (f". Kapsam dışı: {s['kapsam_disi']}" if s.get("kapsam_disi") else "")),
        ("Katalogdaki durum", DURUM[s["katalog_durumu"]] + (": " + ", ".join(f"`{x}`" for x in s["katalog_kayitlari"]) if s["katalog_kayitlari"] else "")),
    ]
    if s.get("ilgili_kayitlar"):
        rows.append(("İlgili depo kayıtları", ", ".join(f"`{x}`" for x in s["ilgili_kayitlar"])))
    rows.append(("Boşluk atlası", ("evet: " + s["bosluk_atlasi"]["neden"]) if s["bosluk_atlasi"]["var"] else "hayır"))
    rows.append(("Doğrulama", DOGRULAMA[s["dogrulama"]] + f" ({s['kontrol_tarihi']})"))
    rows.append(("Okunan sayfalar", "; ".join(s["kanit"]) if s["kanit"] else "yok (yalnızca robots.txt ya da arama özeti)"))
    if s.get("editor_karari"):
        ek = s["editor_karari"]
        rows.append(("Editör kararı", f"{ek['karar']} ({ek['kaynak']}, {ek['tarih']})" + (f" Durum: {ek['durum']}." if ek.get("durum") else "")))
    if s.get("aktivasyon"):
        ak = s["aktivasyon"]
        rows.append(("Aktivasyon", f"{ak['durum']}" + (f": son başarılı çekim {ak['son_basarili_cekim']}" if ak.get("son_basarili_cekim") else "")
                     + f". Bağlayıcı: {ak['baglayici']}. Ortak anahtarlar: {', '.join(ak['ortak_anahtarlar'])}. {ak['not']}"))
    if s.get("erisim_durumu"):
        rows.append(("Erişim durumu", s["erisim_durumu"]))
    if s["not"]:
        rows.append(("Not", s["not"]))
    out += [f"- **{k}:** {v}" for k, v in rows]
    out.append("")
    if s.get("alternatif_kaynaklar"):
        out += ["Alternatif açık kaynak eşlemesi (bilgi edinme başvurusu yok; köken türü ayrı tutulur):", "",
                "| Gösterge | Alternatif kaynak | Köken türü | robots.txt | Durum |", "|---|---|---|---|---|"]
        for alt in s["alternatif_kaynaklar"]:
            ref = f" (`{alt['envanter_kaydi']}`)" if alt["envanter_kaydi"] else ""
            out.append(f"| {_cell(alt['gosterge'])} | {_cell(alt['kaynak'])}{ref} | {GUVEN[alt['koken_turu']]} | {ROBOTS[alt['robots']]} | {_cell(alt['durum'])} |")
        out.append("")
    return out


def render(data=None):
    data = data or json.loads(SRC.read_text(encoding="utf-8"))
    src = data["kaynaklar"]
    L = []
    a = L.append
    a("# Kaynak envanteri (Aşama 1)")
    a("")
    a(f"Kontrol tarihi: {data['checked']} (Europe/Istanbul). Makine okunur karşılığı: `config/source_inventory.json`, şeması `config/schemas/source_inventory.schema.json`. "
      "Bu dosya o yapılandırmadan `scripts/source_inventory_render.py` ile üretilir; elle düzenlenmez.")
    a("")
    a("Kapsam: iklim, su, toprak, hayvancılık ve dünya tarım teknolojileri katmanlarını genişletme talimatının (9 Aralık 2026) birinci aşaması. "
      "Bu belge yalnızca kaynak gerçeklerini kaydeder. Kök neden, çözüm, kaynak karşılaştırması, sıralama ve karar içermez; "
      "editör bunları en sona bıraktı. Okunamayan her alan 'doğrulanamadı' diye yazıldı; hiçbir lisans, sayı ya da tarih uydurulmadı. "
      "Yalnızca kaynağın kendi sayfasında okunanlar kanıt sayıldı; arama özetinden gelen bilgi 'kısmen doğrulandı' ya da 'doğrulanamadı' olarak işaretli.")
    a("")
    a("Ücretli hizmetler kapsam dışı: kısmen ücretli kaynaklarda yalnızca ücretsiz kısım sayıldı, ücretli kısım `kapsam_disi` alanında yazılı. "
      "robots.txt yalnızca düz GET ile okundu (RFC 9309, depodaki `app/robots_gate.py` kuralları); iç ya da belgelenmemiş uç noktalar yoklanmadı, TLS doğrulaması kapatılmadı.")
    a("")
    # ----- özet
    a("## Özet")
    a("")
    a(f"Değerlendirilen kaynak sayısı: **{len(src)}**.")
    a("")
    a("### Ana katmana göre kaynak sayısı")
    a("")
    a("| Katman | Kaynak sayısı | Katmanı ikincil olarak da içeren |")
    a("|---|---|---|")
    ana = Counter(s["ana_katman"] for s in src)
    for k in KATMAN_SIRA:
        ek = sum(1 for s in src if k in s["katmanlar"])
        a(f"| {KATMAN[k]} | {ana.get(k, 0)} | {ek} |")
    a("")
    a("(Son sütun kaynağın katman listesinde ana ya da ikincil olarak geçtiği sayıdır; bir kaynak birden çok katmanda sayılabilir.)")
    a("")
    a("### Önceliğe göre")
    a("")
    for o in (1, 2, 3):
        a(f"- Öncelik {o}: {sum(1 for s in src if s['oncelik'] == o)} kaynak")
    a("")
    a("### Katalogdaki durum")
    a("")
    dur = Counter(s["katalog_durumu"] for s in src)
    a("| Durum | Sayı | Anlamı |")
    a("|---|---|---|")
    a(f"| mükerrer | {dur.get('mukerrer', 0)} | Depoda kaydı ve çalışan kullanımı var; bu envanter yalnızca erişim ve lisans gerçeklerini ekler |")
    a(f"| genişlet | {dur.get('genislet', 0)} | Depoda kayıt var (çoğu yalnızca ana sayfa ya da haber akışı düzeyinde); veri düzeyinde yeni bilgi eklendi |")
    a(f"| yeni | {dur.get('yeni', 0)} | Depoda kaydı yok |")
    a("")
    a("### robots.txt ve erişim")
    a("")
    rob = Counter(s["robots"]["durum"] for s in src)
    a("| Durum | Sayı |")
    a("|---|---|")
    for k in ("serbest", "kismen", "yok_4xx", "engelli", "erisilemedi"):
        a(f"| {ROBOTS[k]} | {rob.get(k, 0)} |")
    a("")
    gap = [s for s in src if s["bosluk_atlasi"]["var"]]
    a(f"Bilgi Eksiklikleri Atlası listesine giren kaynak sayısı: **{len(gap)}** (aşağıda). Bunlardan robots nedeniyle engelli ya da erişilemeyen: "
      f"**{sum(1 for s in gap if s['robots']['durum'] in ('engelli', 'erisilemedi'))}**.")
    a("")
    # ----- erişim dökümü
    a("## İklim, hayvancılık ve teknoloji katmanlarında erişim dökümü")
    a("")
    a("Yalnızca erişim yöntemi gerçekleri; sıralama ya da öneri değildir. Ücretli bileşenler dışarıda bırakılmıştır.")
    a("")
    for k in ("iklim", "hayvancilik", "teknoloji"):
        a(f"### {KATMAN[k]}")
        a("")
        a("| Kaynak | Öncelik | API | Biçimler | Ücret | robots.txt | Atlas |")
        a("|---|---|---|---|---|---|---|")
        for s in sorted((x for x in src if k in x["katmanlar"]), key=lambda x: (x["oncelik"], x["id"])):
            a(f"| {_cell(s['ad'])} | {s['oncelik']} | {s['destek']['api']} | {_cell(', '.join(s['bicimler']) or 'doğrulanamadı')} | "
              f"{UCRET[s['ucret']]} | {ROBOTS[s['robots']['durum']]} | {'evet' if s['bosluk_atlasi']['var'] else 'hayır'} |")
        if k == "teknoloji":
            a("Not (boşluk): bu envanterde teknolojinin maliyetini, verim etkisini ya da başarısızlık örneklerini doğrudan veren açık bir kaynak yok. CORDIS AB hibe proje kaydıdır; "
              "OpenAlex, Crossref, AGRIS, DergiPark ve CGSpace bibliyografik künye sağlar ve bilim katmanında sayılmıştır. Ticari iddialar bağımsız kanıt sayılmaz.")
            a("")
    # ----- ayrıntılar
    a("## Kaynak ayrıntıları")
    a("")
    for o in (1, 2, 3):
        a(f"### {ONCELIK[o]}")
        a("")
        for s in sorted((x for x in src if x["oncelik"] == o), key=lambda x: x["id"]) if o != 1 else [x for x in src if x["oncelik"] == 1]:
            L.extend(_block(s))
    # ----- editör kararları
    a("## Editör kararları (bu envantere işlenen)")
    a("")
    for s in src:
        if s.get("editor_karari"):
            ek = s["editor_karari"]
            a(f"- **{s['ad']}** (`{s['id']}`): {ek['karar']}" + (f" Durum: {ek['durum']}." if ek.get("durum") else "") + f" Kaynak: {ek['kaynak']}, {ek['tarih']}.")
    a("")
    # ----- atlas
    a("## Bilgi Eksiklikleri Atlası listesi (bu envanterden)")
    a("")
    a("Erişilemeyen, robots tarafından engellenen, hesap ya da izin gerektiren ya da doğrulanamayan kaynaklar. Çözüm yolu kararı editöre aittir.")
    a("")
    a("| Kaynak | robots.txt | Neden |")
    a("|---|---|---|")
    for s in sorted(gap, key=lambda x: (x["oncelik"], x["id"])):
        a(f"| {_cell(s['ad'])} (`{s['id']}`) | {ROBOTS[s['robots']['durum']]} | {_cell(s['bosluk_atlasi']['neden'])} |")
    a("")
    a("## Depoda envanterden önce var olanlar (yinelenmesin diye)")
    a("")
    a("- `config/global_sources.json`, `config/source_candidates.json`: haber ve kurum ana sayfası düzeyinde kayıtlar (RSS keşfi, çoğu `manual_review`).")
    a("- `config/cause_sources.json`: neden araştırması kaynak kataloğu (MGM sayfaları, NASA POWER, Copernicus ERA5-Land, FAOSTAT, DergiPark, TÜİK, Bakanlık bülteni).")
    a("- `config/cost_source_catalog.json`, `config/cost_sources.json`: maliyet kaynakları (TEPGE, USK, TAGEM, TÜİK, DergiPark, USDA ERS, il müdürlükleri).")
    a("- `app/open_data.py`: USDA PSD, Eurostat apro_cpsh1 ve FAOSTAT toplu dosya denetimi; `app/tuik_sdmx.py` ve `app/official_tables.py`: TÜİK SDMX ve MEDAS tabloları.")
    a("- `app/cost_discovery.py` (OpenAlex), `app/discovery_pilot.py` ve `app/sample_audit.py` (Crossref), `app/extended_discovery.py` ve `app/fulltext_pilot.py` (Europe PMC).")
    a("- Bu envanter yeni motor, veri tabanı, bağımlılık ya da otomatik çalışma eklemez; yalnızca kayıt ve doğrulama sınamasıdır.")
    a("")
    a("## Yöntem ve sınırlar")
    a("")
    a("- Her alan adının robots.txt dosyası düz GET ile, 25 saniyelik zaman aşımıyla ve en çok üç denemeyle okundu. 4xx 'kural yok', 5xx ve bağlantı hatası 'erişilemedi' sayıldı (RFC 9309).")
    a("- Belge sayfaları düz GET ile ya da genel sayfa okuma aracıyla okundu. JavaScript gerektiren sayfalar (FAOSTAT ana sayfası) okunamadı ve 'doğrulanamadı' bırakıldı.")
    a("- Arama sonuçlarının özet metni tek başına kanıt sayılmadı; bu bilgiler 'kısmen doğrulandı' ya da 'doğrulanamadı' olarak işaretlendi.")
    a("- DergiPark OAI-PMH uç noktasına robots.txt okunmadan önce tek bir `Identify` isteği gönderildi (belgeli, yalnızca kimlik bilgisi döner); robots dosyası bu yolu yasakladığı için başka istek yapılmadı.")
    a("- Hiçbir kaynaktan veri indirilmedi, hesap açılmadı, anahtar alınmadı.")
    a("")
    return "\n".join(L).rstrip("\n") + "\n"


if __name__ == "__main__":
    text = render()
    if "--check" in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text(encoding="utf-8") == text else 1)
    OUT.write_text(text, encoding="utf-8")
    print(f"{OUT} yazıldı ({len(text)} bayt)")
