"""TLS bağlamı: sistem kökleri + eksik zincir gönderen resmî siteler için ara sertifika paketi (certs/intermediates.pem).

Doğrulama hiçbir koşulda kapatılmaz: sertifika ya da ana bilgisayar adı denetimini kapatan her ayar yasaktır
(tests/test_robots_gate.py depoyu tarar).
Paketteki ara sertifikalar yalnız zincir kurmaya yardım eder: kısmi zincir kabul edilmez (VERIFY_X509_PARTIAL_CHAIN
kapalı), güven her zaman sistemdeki kök sertifikadadır. TMO, TZOB ve TOBB sunucuları ara sertifikayı göndermiyor
("unable to get local issuer certificate"); paket bu yüzden var.
"""
import ssl
import urllib.request
from functools import lru_cache
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1] / "certs/intermediates.pem"


@lru_cache(maxsize=1)
def context():
    ctx = ssl.create_default_context()
    if BUNDLE.exists():
        ctx.load_verify_locations(cafile=str(BUNDLE))
    partial = getattr(ssl, "VERIFY_X509_PARTIAL_CHAIN", 0)
    if partial:
        ctx.verify_flags &= ~partial  # ara sertifika tek başına güven çapası olamaz
    return ctx


def handler():
    return urllib.request.HTTPSHandler(context=context())


def urlopen(req, timeout):
    return urllib.request.urlopen(req, timeout=timeout, context=context())
