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


def inceleme_nedeni(kanit):
    """Dosya yolu kanıtta geçiyorsa var ya da yok diye yazılır. Varlık puan değildir."""
    var, yok, gorulen = [], [], set()
    for m in _DOSYA.findall(kanit or ""):
        yol = m.split("{", 1)[0].rstrip("/*")
        if not yol or yol.startswith("http") or yol in gorulen:
            continue
        gorulen.add(yol)
        (var if (ROOT / yol).exists() else yok).append(yol)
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


def _sabit_secim():
    src = (ROOT / "scripts" / "global_cozumler20.py").read_text(encoding="utf-8")
    sabit = {}
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            ad = node.targets[0].id
            if ad in ("DILLER", "SAGLAYICI"):
                sabit[ad] = ast.literal_eval(node.value)
    secim = "saglayicilar=SAGLAYICI" in src and "diller=DILLER" in src
    hafiza_secim = "saglayicilar=haf" in src or "diller=haf" in src
    if not sabit.get("DILLER") or not sabit.get("SAGLAYICI") or not secim or hafiza_secim:
        return _olculemedi("dil ve sağlayıcı seçimi bu koşuda doğrulanamadı; puan editör incelemesi gerekir")
    return _olculdu({
        "dil": len(sabit["DILLER"]),
        "saglayici": len(sabit["SAGLAYICI"]),
        "secim": "sabit liste",
        "hafiza_secimde": False,
    })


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
