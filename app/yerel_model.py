"""Sunucudaki yerel yapay zekâ modeli (Gemma 4 26B, llama-server): anahtar, ücret ve dış bağlantı yoktur.

Model sürekli çalışmaz. İsteyen adım `ac()` ile başlatır, işi bitince kapanır; döngünün öteki adımlarının belleğini tutmaz ve servis
sınırının (MemoryMax) içinde kalır. Kurulum: scripts/server/yerel_model_kur.sh (sürüm ve sağlama değerleri orada sabittir); dosyalar
eksiksiz indiğinde `hazir` damgası konur. Damga yoksa model kurulu sayılmaz ve kullanan motor işini onsuz sürdürür.
"""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.request

V2_KATMAN = "Yapay zekâ analiz katmanı"
MODEL = "gemma-4-26b (yerel)"
KLASOR, VARSAYILAN = "YEREL_MODEL_KLASOR", "/opt/agroengine/yerel-model"
PORT, BAGLAM = 8099, 16384
ACILIS_SN, CAGRI_SN = 300, 900


def klasor() -> Path:
    return Path(os.environ.get(KLASOR) or VARSAYILAN)


def kurulu() -> bool:
    return (klasor() / "hazir").is_file()


def _hazir_mi() -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def sor(yuk: dict, system: str, cikti: int = 2500) -> str:
    """Çalışan yerel modele tek istek; JSON metni döner. Hata RuntimeError."""
    govde = {"messages": [{"role": "system", "content": system}, {"role": "user", "content": json.dumps(yuk, ensure_ascii=False)}], "temperature": 0,
             "max_tokens": cikti, "response_format": {"type": "json_object"}, "chat_template_kwargs": {"enable_thinking": False}}
    istek = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", data=json.dumps(govde).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(istek, timeout=CAGRI_SN) as r:
            return json.load(r)["choices"][0]["message"]["content"] or ""
    except (OSError, ValueError, KeyError, IndexError, TypeError) as h:
        raise RuntimeError(f"yerel model: {type(h).__name__}: {str(h)[:120]}") from None


@contextmanager
def ac(acilis_sn: float = ACILIS_SN):
    """Modeli bu makineye kapalı (127.0.0.1) başlatır, `sor` işlevini verir, çıkışta kapatır. Açılmazsa RuntimeError."""
    if not kurulu():
        raise RuntimeError("yerel model kurulu değil")
    if _hazir_mi():  # kapıda başka bir süreç var: hangi modelin cevap vereceği bilinmez
        raise RuntimeError(f"{PORT} kapısı dolu")
    k = klasor()
    with tempfile.TemporaryFile() as gunluk:
        surec = subprocess.Popen([str(k / "llama" / "llama-server"), "-m", str(k / "model.gguf"), "-c", str(BAGLAM), "-np", "1", "-t", str(os.cpu_count() or 4),
                                  "--jinja", "--host", "127.0.0.1", "--port", str(PORT)], stdin=subprocess.DEVNULL, stdout=gunluk, stderr=subprocess.STDOUT,
                                 env={"PATH": "/usr/bin:/bin", "LD_LIBRARY_PATH": str(k / "llama"), "HOME": "/tmp"})  # anahtarlar modele geçmez
        try:
            bitis = time.monotonic() + acilis_sn
            while not _hazir_mi():
                if surec.poll() is not None or time.monotonic() > bitis:
                    gunluk.seek(0)
                    son = gunluk.read().decode(errors="replace").strip().splitlines()[-1:]
                    raise RuntimeError(f"yerel model açılmadı (çıkış {surec.poll()}): {' '.join(son)[:200]}")
                time.sleep(1)
            yield sor
        finally:
            surec.terminate()
            try:
                surec.wait(20)
            except subprocess.TimeoutExpired:
                surec.kill()
                surec.wait()
