"""100 görev kataloğunun yerel kanıt ölçümü. Puan yazmaz.

Eski sınavın tamamlandı/kısmi/başarısız hükmü kopyalanmaz. Burada `olculdu`, bu koşuda
yeniden üretilen bir sayıdır; başarı değildir. Ölçülemeyen görev `olculemedi` kalır ve
puan editör incelemesi ister. Ağ çağrısı yok.
"""
from __future__ import annotations

import ast
import io
import json
import re
import urllib.error
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path

V2_KATMAN = "Ortak orchestrator"
ROOT = Path(__file__).resolve().parents[1]
_DOSYA = re.compile(r"[A-Za-z0-9_./{}*-]+\.(?:py|json|md|csv)")


def _olculemedi(neden):
    return {"durum": "olculemedi", "neden": neden}


def _olculdu(olcum):
    if not olcum:
        return _olculemedi("ölçüm kanıtı yok; puan editör incelemesi gerekir")
    return {"durum": "olculdu", "olcum": olcum}


_KANIT_KLASORLERI = ("reports/agroengine-benchmark-100", "scripts")


def kanit_yolu(yol):
    """Kanıt dosyasının depodaki gerçek yolu. Önce yazıldığı yol, sonra sınav rapor klasörü ve scripts.
    Bulunamazsa None. Başka klasörler taranmaz; bulunmayan dosya bulunmuş sayılmaz."""
    if (ROOT / yol).exists():
        return yol
    if "/" not in yol:
        for klasor in _KANIT_KLASORLERI:
            if (ROOT / klasor / yol).exists():
                return f"{klasor}/{yol}"
    return None


def inceleme_nedeni(kanit):
    """Dosya yolu kanıtta geçiyorsa var ya da yok diye yazılır. Varlık puan değildir."""
    var, yok, gorulen = [], [], set()
    for m in _DOSYA.findall(kanit or ""):
        yol = m.split("{", 1)[0].rstrip("/*")
        if not yol or yol.startswith("http") or yol in gorulen:
            continue
        gorulen.add(yol)
        bulunan = kanit_yolu(yol)
        if bulunan is None:
            yok.append(yol)
        else:
            var.append(bulunan if bulunan == yol else f"{yol} ({bulunan})")
    ek = ""
    if var:
        ek += " Depodaki kanıt dosyası: " + ", ".join(var) + " (bu koşu yeniden ölçmedi)."
    if yok:
        ek += " Depoda olmayan kanıt: " + ", ".join(yok) + "."
    return "otomatik ölçüm yok; puan editör incelemesi gerekir." + ek


def _ders():
    data = json.loads((ROOT / "config" / "arastirma_dersleri.json").read_text(encoding="utf-8"))
    ders = data.get("dersler") or []
    etkin = [d.get("id") for d in ders if d.get("durum") == "etkin" and d.get("id")]
    if not etkin:
        return _olculemedi("etkin ders kaydı yok; puan editör incelemesi gerekir")
    metinler = []
    for kok in (ROOT / "app", ROOT / "scripts"):
        for p in kok.rglob("*.py"):
            try:
                metinler.append(p.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    return _olculdu({
        "ders": len(ders),
        "etkin": len(etkin),
        "etkin_kimlik": etkin,
        "dosyada": {i: sum(i in m for m in metinler) for i in etkin},
    })


def _gc():
    from importlib.machinery import SourceFileLoader
    return SourceFileLoader("global_cozumler20_sinav", str(ROOT / "scripts" / "global_cozumler20.py")).load_module()


class _SahteIstemci:
    """Ağa çıkmaz. Sağlayıcı çağrılarını URL'ye göre sayar; boş sonuç döndürür."""

    def __init__(self):
        self.urller = []

    def json(self, url, *a, **k):
        self.urller.append(url)
        return {}

    def ham(self, url, *a, **k):
        self.urller.append(url)
        return b"{}"

    def get(self, url, *a, **k):
        self.urller.append(url)
        return b"{}"


def _kayit_yaz(kok, ad, ts, denemeler, adaylar=()):
    ham = Path(kok) / "onceki" / "ham"
    ham.mkdir(parents=True, exist_ok=True)
    (ham / f"{ad}.json").write_text(json.dumps({"ts": ts, "denemeler": denemeler, "adaylar": list(adaylar)}), encoding="utf-8")


def _deneme(sag, dil, durum="sonuc_yok", n=1):
    return [{"saglayici": sag, "dil": dil, "durum": durum, "ilgili": 0}] * n


def _iso(gun_once):
    from datetime import datetime, timedelta, timezone
    return (datetime.now(timezone.utc) - timedelta(days=gun_once)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _kesfet_olc(gc, kok):
    """tara() ile aynı seçim yolu: atla = verimsiz(verim(kok)); ck.kesfet sahte istemciyle."""
    from app import cozum_kesfi as ck
    g = gc.ayar()["gorevler"][0]
    t, anahtar = gc.terim_sozlugu(g)
    atla = gc.verimsiz(gc.verim(kok))
    ist = _SahteIstemci()
    s = ck.kesfet(g["soru"], anahtar, None, istemci=ist, saglayicilar=gc.SAGLAYICI, diller=gc.DILLER, n=3, t=t,
                  metin_ust=0, ders_dislama=False, atla=atla)
    return {
        "cagri": len(ist.urller),
        "atlandi": sorted([d["saglayici"], d["dil"]] for d in s["denemeler"] if d["durum"] == "atlandi"),
        "deneme": len(s["denemeler"]),
        "atla_haritasi": sorted([list(k) for k in atla]),
    }


def _ek_tur_olc(gc, atla):
    """ek_tur() gerçekten çağrılır; atla açıkça verilir (depo hafızasına bağlı kalmaz)."""
    import tempfile
    g = gc.ayar()["gorevler"][0]
    ortak = gc.ayar()
    ist = _SahteIstemci()
    with tempfile.TemporaryDirectory() as d:
        hedef = Path(d) / "01.json"
        hedef.write_text(json.dumps({
            "adaylar": [], "dislanan": {"sayi": 0, "ornek": []},
            "tam_metin": [{"doi": "10.0/a", "durum": "okundu"}, {"doi": "10.0/b", "durum": "okundu"}],
            "denemeler": [], "sorgular": [], "ham_sonuc": 0, "tekil_aday": 0, "sure_sn": 0.0, "ram_mb_tepe": 0.0,
        }), encoding="utf-8")
        r = gc.ek_tur(g, ortak, ist, hedef, atla=atla)
    den = [x for x in r["denemeler"] if x.get("saglayici") != "europepmc"]
    return {
        "cagri": len(ist.urller),
        "atlandi": sorted([x["saglayici"], x["dil"]] for x in den if x.get("durum") == "atlandi"),
        "deneme": len(den),
    }


def _sabit_secim_bir_kez():
    import tempfile
    gc = _gc()
    simdi, eski = _iso(1), _iso(gc.VERIM_GUN + 5)
    with tempfile.TemporaryDirectory() as kok0:
        bos = _kesfet_olc(gc, kok0)
    with tempfile.TemporaryDirectory() as kok1:
        for i in range(25):
            _kayit_yaz(kok1, f"{i:02d}", simdi, _deneme("doaj", "en"))
        yeterli = _kesfet_olc(gc, kok1)
    with tempfile.TemporaryDirectory() as kok2:
        for i in range(gc.VERIM_EN_AZ - 1):
            _kayit_yaz(kok2, f"{i:02d}", simdi, _deneme("doaj", "en"))
        yetersiz = _kesfet_olc(gc, kok2)
    with tempfile.TemporaryDirectory() as kok3:
        for i in range(25):
            _kayit_yaz(kok3, f"{i:02d}", simdi, _deneme("doaj", "en", "erisilemedi"))
        hata429 = _kesfet_olc(gc, kok3)
    with tempfile.TemporaryDirectory() as kok4:
        for i in range(25):
            _kayit_yaz(kok4, f"{i:02d}", eski, _deneme("doaj", "en"))
        dolmus = _kesfet_olc(gc, kok4)
    ek_bos = _ek_tur_olc(gc, {})
    ek_atla = _ek_tur_olc(gc, {("doaj", "en"): "verim hafızası: sınav kaydı"})
    tam = len(gc.DILLER) * 3 + 1  # Semantic Scholar yalnız İngilizce
    kosul = {
        "1_hafiza_bos_tam_kombinasyon": bos["atlandi"] == [] and bos["deneme"] == tam and bos["cagri"] == tam,
        "2_yeterli_gecmis_verimsiz_atlanir": yeterli["atlandi"] == [["doaj", "en"]] and yeterli["cagri"] == bos["cagri"] - 1,
        "3_yetersiz_gecmis_atlanmaz": yetersiz["atlandi"] == [] and yetersiz["cagri"] == bos["cagri"],
        "4_erisim_hatasi_verimsizlik_degil": hata429["atlandi"] == [] and hata429["cagri"] == bos["cagri"],
        "5_60_gun_sonra_yeniden_denen": dolmus["atlandi"] == [] and dolmus["cagri"] == bos["cagri"],
        # ek_tur her ek_sorgu için bir kez arar; atlanan birleşim sorgu başına bir atlandi kaydı ve bir eksik çağrı demektir.
        "6_ek_tur_atla_aktarilir": bool(ek_atla["atlandi"]) and set(map(tuple, ek_atla["atlandi"])) == {("doaj", "en")}
        and ek_bos["atlandi"] == [] and ek_atla["cagri"] == ek_bos["cagri"] - len(ek_atla["atlandi"]),
    }
    return kosul, {"bos": bos, "yeterli": yeterli, "yetersiz": yetersiz, "erisim_hatasi": hata429, "suresi_dolmus": dolmus,
                   "ek_tur_bos": ek_bos, "ek_tur_atla": ek_atla, "beklenen_tam_kombinasyon": tam}


def _sabit_secim():
    """Görev 8: kaynak/dil seçiminde hafıza. Statik metin değil, ağsız davranış karşılaştırması. Puan değildir."""
    try:
        kosul1, olcum1 = _sabit_secim_bir_kez()
        kosul2, olcum2 = _sabit_secim_bir_kez()
    except Exception as e:  # noqa: BLE001
        return _olculemedi(f"davranış ölçümü çalışmadı ({type(e).__name__}: {e}); puan editör incelemesi gerekir"[:300])
    kosul = dict(kosul1)
    kosul["7_deterministik_tekrar"] = kosul1 == kosul2 and olcum1 == olcum2
    olcum = {"kosullar": kosul, "gecen": sum(bool(v) for v in kosul.values()), "toplam": len(kosul), **olcum1}
    sonuc = _olculdu(olcum)
    sonuc["kosullar"] = kosul
    return sonuc


def _sekil():
    from app.comparison.science_fulltext import SKIP_LABELS
    sekil = sorted(SKIP_LABELS & {"picture", "chart", "figure"})
    if "picture" not in SKIP_LABELS or "chart" not in SKIP_LABELS:
        return _olculemedi("şekil etiketi kodda doğrulanamadı; puan editör incelemesi gerekir")
    return _olculdu({"sekil_etiketi_atlanir": sekil, "sekil_blogu": False})


def _retry():
    from app.multilingual_pilot import Erisilemedi, Istemci, KESICI_ESIK, retry_after_sn
    ileri = format_datetime(datetime.now(timezone.utc) + timedelta(seconds=12), usegmt=True)
    sn = retry_after_sn(ileri, 2)
    sayi, bozuk = retry_after_sn("7", 2), retry_after_sn("bozuk", 2)
    if not (sayi == 7 and bozuk == 2 and 10 <= sn <= 14):
        return _olculemedi(
            f"retry_after_sn beklenen aralıkta değil (saniye {sayi}, tarih {sn}, bozuk {bozuk}); puan editör incelemesi gerekir")
    istek = []

    def get(url):
        istek.append(url)
        raise urllib.error.HTTPError(url, 429, "Too Many", {"Retry-After": "1"}, io.BytesIO(b""))

    ist = Istemci(get=get, robots_get=lambda u: b"User-agent: *\nAllow: /\n", sleep=lambda s: None, clock=lambda: 0.0)
    for _ in range(KESICI_ESIK):
        try:
            ist.json("https://api.example.org/a")
            return _olculemedi("429 yeniden denemesi hata vermedi; puan editör incelemesi gerekir")
        except Erisilemedi as e:
            if "sürdü" not in str(e):
                return _olculemedi(f"429 denemesi beklenen metni vermedi; puan editör incelemesi gerekir ({e})")
    n = len(istek)
    try:
        ist.json("https://api.example.org/b")
    except Erisilemedi as e:
        if "devre kesici" not in str(e) or len(istek) != n:
            return _olculemedi("devre kesici isteği kesmedi; puan editör incelemesi gerekir")
    else:
        return _olculemedi("devre kesici açıkken çağrı döndü; puan editör incelemesi gerekir")
    return _olculdu({"saniye": sayi, "tarih_sn": sn, "bozuk": bozuk, "kesici": True, "istek": n})


KOSUCULAR = {3: _ders, 8: _sabit_secim, 36: _sekil, 82: _retry}


def olc(no):
    """Görev numarası için yerel ölçüm. Koşucu yoksa None. Hata, ölçülemedi olarak döner; puan yok."""
    fn = KOSUCULAR.get(int(no))
    if fn is None:
        return None
    try:
        sonuc = fn()
    except Exception as e:  # noqa: BLE001 — sınav koşusu bir ölçüm hatasında düşmez
        return _olculemedi(f"kanıt ölçümü hata verdi ({type(e).__name__}); puan editör incelemesi gerekir")
    if not isinstance(sonuc, dict) or sonuc.get("durum") not in ("olculdu", "olculemedi"):
        return _olculemedi("kanıt ölçümü durum döndürmedi; puan editör incelemesi gerekir")
    if sonuc["durum"] == "olculdu" and not sonuc.get("olcum"):
        return _olculemedi("ölçüm kanıtı yok; puan editör incelemesi gerekir")
    return {k: sonuc[k] for k in ("durum", "olcum", "neden") if k in sonuc}
