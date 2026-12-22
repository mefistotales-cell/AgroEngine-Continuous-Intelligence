"""Koruma: her app modülüne çalışan bir yerden (döngü, iş akışı, sunucu betiği, panel) ulaşılır ya da neden ulaşılmadığı aşağıda yazar.

22 Aralık 2026'da 202 modülün 40'ı yazılmış, denenmiş ama hiçbir yerden çağrılmıyordu. Yeni modül bağlanmadan birleşemez.
"""
import ast
from pathlib import Path
import re

KOK = Path(__file__).resolve().parents[1]
MUAF = {
    # elle çalışan araç: veri dosyasını bir kez üretir ya da teşhis içindir, döngüde işi yoktur
    "app.document_pages": "elle: yerel PDF'yi sayfa sayfa okur (docs/DOCUMENT_SEARCH.md)",
    "app.document_search": "elle: MZA için arama dizini kurar (docs/DOCUMENT_SEARCH.md)",
    "app.don_takvimi": "elle: datasets/iklim don takvimini üretir, kaynak tablo 2014'ten beri sabit (docs/IKLIM_KATMANI.md)",
    "app.erisim_denetimi": "elle: kaynağın hangi katmanda kesildiğini bulur; öz-onarım raporu bu komutu önerir",
    "app.il_urun": "elle: datasets/ekim il-ürün dosyasını üretir, TÜİK yılda bir yayımlar (docs/EKIM_DIKIM_TAKVIMI.md)",
    "app.istasyon_meteostat": "elle: istasyon kaynağının köken denetimi (docs/ISTASYON_ALTERNATIFLERI.md)",
    "app.istasyon_noaa": "elle: istasyon ölçümünü AgERA5 ile karşılaştırır (docs/ISTASYON_AGERA5_KARSILASTIRMA.md)",
    "app.mgm_istasyon": "bekliyor: MGM'nin yazılı izni olmadan veri okunmaz (docs/MGM_VERI_TALEBI.md)",
    "app.staging": "bekliyor: verisi henüz olmayan resmî kaynakların boş tabloları; satır gelince elle yüklenir",
    "app.zirai_don": "elle: config/zirai_don_2025.json dosyasını üretti; tek olay (Karar 10396)",
    # kullanılmıyor: silinsin mi diye editöre soruldu (22 Aralık 2026)
    "app.alt_sistem_onarim": "kullanılmıyor: yalnız tum_kaynaklar çağırır; onarımı erisim_onarim ve sistem_denetci yapıyor",
    "app.tum_kaynaklar": "kullanılmıyor: aynı kaynakları source_intake ve kuresel_kesif okuyor",
    "app.motor_zarfi": "kullanılmıyor: agroengine_orchestrator belgesinde adı geçer, kodda çağrılmaz",
    "app.mza_core": "kullanılmıyor: MZA pilotu; bugün MZA'ya yalnız mza_read_api okuma verir",
    "app.mza_reasoning": "kullanılmıyor: MZA pilotu, hiçbir uç çağırmaz",
    "app.mza_snapshot": "kullanılmıyor: anlık görüntüyü scripts/server/refresh_mza_snapshot.sh alıyor",
    "app.mza_tasks": "kullanılmıyor: MZA pilotu; görevler arastirma_kuyrugu içinde",
    "app.bes_soru": "kullanılmıyor: çıktısını okuyan yoktu, adımı döngüden çıktı",
    "app.cli": "kullanılmıyor: ilk iskeletten kalma deneme komutu",
    "app.store": "kullanılmıyor: ilk iskeletten kalma, yalnız cli çağırır",
    "app.benchmark_pilot": "kullanılmıyor: yalnız kaldırılan live-pilot.yml çağırıyordu",
    "app.engine_readiness": "kullanılmıyor: yalnız kaldırılan live-pilot.yml çağırıyordu",
    "app.web_pilot": "kullanılmıyor: yalnız benchmark_pilot çağırır",
}


def moduller(kok=KOK) -> dict[str, Path]:
    adlar = {".".join(f.relative_to(kok).with_suffix("").parts): f for f in sorted((kok / "app").rglob("*.py"))}
    return {ad.removesuffix(".__init__"): f for ad, f in adlar.items()}


def _importlar(f: Path, ad: str, mod) -> set[str]:
    out = set()
    for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Import):
            out |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            taban = n.module or ""
            if n.level:
                p = ad.split(".") if f.name == "__init__.py" else ad.split(".")[:-1]
                taban = ".".join(p[:len(p) - (n.level - 1)] + ([taban] if taban else []))
            out |= {taban} | {f"{taban}.{a.name}" for a in n.names}
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and re.fullmatch(r"app(\.\w+)+(:\w+)?", n.value):
            out.add(n.value.split(":")[0])  # "app.panel:app", alt süreçle çağrılan modül
    return {m for m in out if m in mod}


def kopuklar(kok=KOK) -> set[str]:
    """Çalışan bir yerden import zinciriyle ulaşılamayan modüller."""
    mod = moduller(kok)
    graf, yigin, gorulen = {ad: _importlar(f, ad, mod) for ad, f in mod.items()}, [], set()
    giris = [f for klasor in (".github/workflows", "scripts", "deploy") for f in (kok / klasor).rglob("*") if f.is_file()]
    for f in [*giris, *(x for x in (kok / "Dockerfile", kok / "compose.yaml") if x.exists())]:  # konteyner de giriş noktasıdır
        metin = f.read_text(encoding="utf-8", errors="ignore")
        yigin += [m for m in re.findall(r"\bapp(?:\.\w+)+", metin) if m in mod]
        yigin += [f"app.{m}" for m in re.findall(r"\bapp/(\w+)\.py", metin) if f"app.{m}" in mod]
        yigin += _importlar(f, "betik.x", mod) if f.suffix == ".py" else []
    while yigin:
        m = yigin.pop()
        if m not in gorulen:
            gorulen.add(m)
            yigin += [*(graf[m] - gorulen), *([m.rsplit(".", 1)[0]] if m.rsplit(".", 1)[0] in mod else [])]
    return set(mod) - gorulen - {"app"}


def test_her_modul_bagli_ya_da_gerekcesi_yazili():
    yeni = kopuklar() - set(MUAF)
    assert not yeni, f"Hiçbir yerden çağrılmayan modül: {sorted(yeni)}. Döngüye ya da iş akışına bağlayın; elle çalışacaksa MUAF listesine nedenini yazın."


def test_muafiyet_listesi_guncel():
    eski = set(MUAF) - kopuklar()
    assert not eski, f"Artık bağlı ya da silinmiş, listeden çıkarın: {sorted(eski)}"
    assert all(len(n) > 10 for n in MUAF.values())


def test_kopuk_modulu_bulur(tmp_path):
    def yaz(yol, metin=""):
        (tmp_path / yol).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / yol).write_text(metin, encoding="utf-8")
    yaz("app/__init__.py")
    yaz("app/adim.py", "from app import yardimci\n")
    yaz("app/yardimci.py", "def f():\n    from .paket import ic\n")
    yaz("app/paket/__init__.py")
    yaz("app/paket/ic.py", 'KOMUT = "app.alt_surec"\n')
    yaz("app/alt_surec.py")
    yaz("app/servis.py")
    yaz("app/kopuk.py", "from app import adim\n")
    yaz("scripts/server/cycle.sh", 'step adim "$PY" -m app.adim\n')
    yaz("compose.yaml", 'command: ["python", "-m", "app.servis"]\n')
    assert kopuklar(tmp_path) == {"app.kopuk"}
