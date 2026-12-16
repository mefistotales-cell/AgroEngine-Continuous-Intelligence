"""Kesme testi koşucusu: scripts/hafiza_birlestir.py'yi DEĞİŞTİRMEDEN belirli bir anda SIGKILL ile keser.

Kullanım: python scripts/kesme_kosucu.py <nokta> <gelen.duckdb> <hedef.duckdb>
nokta: baslangic (betik başlamadan) | yazma (ilk INSERT çalıştıktan sonra, işlem açıkken) |
       commit_oncesi (COMMIT gönderilmeden hemen önce) | sikistirma (yeniden yazılmış kopya hazır, yerine konmadan önce).
Kesme zamanlamaya bağlı değildir: duckdb bağlantısının execute çağrısı ve os.replace izlenir."""
import os, runpy, signal, sys
from pathlib import Path

nokta, gelen, hedef = sys.argv[1:4]
BETIK = str(Path(__file__).resolve().parent / "hafiza_birlestir.py")

def olum():
    sys.stdout.flush(); os.kill(os.getpid(), signal.SIGKILL)

if nokta == "baslangic":
    olum()
import duckdb
_baglan = duckdb.connect

class Vekil:
    def __init__(self, c): self._c = c; self._insert = 0
    def __getattr__(self, a): return getattr(self._c, a)
    def __enter__(self): return self
    def __exit__(self, *a): return self._c.__exit__(*a)
    def execute(self, q, *a, **k):
        s = q.strip().upper()
        if nokta == "commit_oncesi" and s == "COMMIT":
            olum()
        r = self._c.execute(q, *a, **k)
        if nokta == "yazma" and s.startswith("INSERT"):
            self._insert += 1
            olum()
        return r

duckdb.connect = lambda *a, **k: Vekil(_baglan(*a, **k))
if nokta == "sikistirma":
    _yerine = os.replace
    def yerine(a, b, *x, **k):
        if Path(b).resolve() == Path(hedef).resolve():
            olum()
        return _yerine(a, b, *x, **k)
    os.replace = yerine
sys.argv = [BETIK, gelen, hedef]
runpy.run_path(BETIK, run_name="__main__")
print("KESME_NOKTASINA_ULASILMADI", nokta)
sys.exit(3)
