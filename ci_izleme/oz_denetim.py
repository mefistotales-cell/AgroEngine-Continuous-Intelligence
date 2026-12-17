"""sure_gunlugu.py öz denetimi — ağsız, gerçek günlüğe dokunmaz (geçici kopya). Elle çalıştırılır:
    python3 ci_izleme/oz_denetim.py
Dosya adı bilerek test_* değildir: ana test paketine (pytest) girmez."""
import csv
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KAYNAK = Path(__file__).with_name("sure_gunlugu.py")


def modul(dizin):
    hedef = Path(dizin) / "sure_gunlugu.py"
    shutil.copyfile(KAYNAK, hedef)
    spec = importlib.util.spec_from_file_location(f"sg_{abs(hash(str(dizin)))}", hedef)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sahte_api(m, isler, aciklama=None, adim_sonucu=None):
    """isler: [(run_id, deneme, status, conclusion, adim_sn, runner_gunlugu)];
    aciklama: is_id → GitHub açıklama mesajları (None = okunamaz); adim_sonucu: is_id → test adımı sonucu."""
    aciklama, adim_sonucu = aciklama or {}, adim_sonucu or {}
    def api(yol, ham=False):
        if "/commits/" in yol:
            return {"sha": "a" * 40}
        if "/contents/" in yol:
            import base64
            return {"content": base64.b64encode(b"jobs:\n  tests:\n    runs-on: x\n    timeout-minutes: 20\n").decode()}
        if "/actions/runs?" in yol:
            return {"workflow_runs": [{"id": r, "name": "Core tests", "event": "push", "head_branch": "dal",
                                       "run_attempt": max(d for rr, d, *_ in isler if rr == r)}
                                      for r in sorted({x[0] for x in isler})]}
        if "/attempts/" in yol:
            r, d = int(yol.split("/runs/")[1].split("/")[0]), int(yol.split("/attempts/")[1].split("/")[0])
            out = []
            for rr, dd, st, sonuc, sn, _ in isler:
                if (rr, dd) == (r, d):
                    out.append({"id": r * 10 + d, "name": "tests", "status": st, "conclusion": sonuc,
                                "runner_name": "GitHub Actions 1", "labels": ["ubuntu-latest"],
                                "runner_group_name": "GitHub Actions", "started_at": "2026-01-01T00:00:00Z",
                                "completed_at": f"2026-01-01T00:{sn // 60:02d}:{sn % 60:02d}Z",
                                "steps": [{"name": "Testler", "conclusion": adim_sonucu.get(r * 10 + d, sonuc),
                                           "started_at": "2026-01-01T00:00:00Z",
                                           "completed_at": f"2026-01-01T00:{sn // 60:02d}:{sn % 60:02d}Z"}]})
            return {"jobs": out}
        if "/check-runs/" in yol and yol.endswith("/annotations"):
            jid = int(yol.split("/check-runs/")[1].split("/")[0])
            if aciklama.get(jid, []) is None:
                raise RuntimeError("açıklama okunamadı")
            return [{"message": x} for x in aciklama.get(jid, [])]
        if yol.endswith("/logs"):
            jid = int(yol.split("/jobs/")[1].split("/")[0])
            g = next(x[5] for x in isler if x[0] * 10 + x[1] == jid)
            if g is None:
                raise RuntimeError("log yok")
            return g
        raise AssertionError(yol)
    m.api = api


GUNLUK_METNI = ("2026-01-01T00:00:00Z Current runner version: '2.1.0'\n##[group]Runner Image\n"
                "Image: ubuntu-26.04\nVersion: 20260101.1\n##[endgroup]\n")
sonuc = []


def kontrol(ad, kosul):
    sonuc.append((ad, bool(kosul)))
    print(("GEÇTİ " if kosul else "KALDI ") + ad)


def git(d, *a):
    return subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, check=True).stdout


with tempfile.TemporaryDirectory() as t:
    d = Path(t)
    git(d, "init", "-q")
    git(d, "config", "user.email", "oz@denetim")
    git(d, "config", "user.name", "oz denetim")
    m = modul(d)
    sahte_api(m, [(1, 1, "completed", "success", 400, GUNLUK_METNI), (2, 1, "completed", "success", 410, None),
                  (3, 1, "in_progress", None, 0, GUNLUK_METNI)])
    m.ekle(["x"])
    s = m.oku()
    kontrol("yalnız tamamlanmış koşu eklenir (süren 3 numaralı koşu yok)", [r["run_id"] for r in s] == ["1", "2"])
    kontrol("imaj sürümü logdan okunur", s[0]["runner_imaj_surumu"] == "20260101.1" and s[0]["runner_imaji"] == "ubuntu-26.04")
    kontrol("log okunamazsa imaj 'bilinmiyor' (tahmin yok)", s[1]["runner_imaj_surumu"] == "bilinmiyor"
            and s[1]["runner_imaji"] == "bilinmiyor" and s[1]["runner_surumu"] == "bilinmiyor")
    kontrol("temiz günlük doğrulanır", m.dogrula(s) == [])
    git(d, "add", ".")
    git(d, "commit", "-qm", "1")
    m.ekle(["x"])
    kontrol("aynı run ID + deneme ikinci kez eklenmez", len(m.oku()) == 2)
    sahte_api(m, [(1, 1, "completed", "success", 400, GUNLUK_METNI), (2, 1, "completed", "success", 410, None),
                  (3, 1, "completed", "success", 420, GUNLUK_METNI)])
    m.ekle(["x"])
    kontrol("koşu tamamlanınca eklenir", [r["run_id"] for r in m.oku()] == ["1", "2", "3"] and m.dogrula(m.oku()) == [])
    kontrol("geçmiş denetimi: yalnız ekleme yapılmış", m.gecmis_denetimi() == [])
    git(d, "add", ".")
    git(d, "commit", "-qm", "2")
    asil_g, asil_r = m.GUNLUK.read_bytes(), m.REFERANS.read_bytes()

    def geri():
        m.GUNLUK.write_bytes(asil_g)
        m.REFERANS.write_bytes(asil_r)

    # 1) eski satır değiştirilir
    m.GUNLUK.write_text(asil_g.decode().replace(",400,", ",399,", 1), encoding="utf-8")
    kontrol("değiştirilen eski satır yakalanır", any("zincir tutmuyor" in h for h in m.dogrula(m.oku())))
    try:
        m.ekle(["x"])
        kontrol("bozuk günlükte ekleme durur", False)
    except SystemExit as e:
        kontrol("bozuk günlükte ekleme durur", "hiçbir şey eklenmedi" in str(e))
    geri()
    # 2) bütün zincir ve referans yeniden hesaplanır (en güçlü sahtecilik)
    satirlar = m.oku()
    satirlar[0]["test_adimi_sn"] = "100"
    onceki = ""
    for r in satirlar:
        r["zincir"] = onceki = m.zincir(onceki, r)
    with m.GUNLUK.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=m.ALAN, lineterminator="\n")
        w.writeheader()
        w.writerows(satirlar)
    kontrol("zincir yeniden hesaplanırsa referans dosyası yakalar", any("referansla tutmuyor" in h for h in m.dogrula(m.oku())))
    refler = m.referanslar()
    for r in refler:
        r["son_zincir"] = satirlar[int(r["satir_sayisi"]) - 1]["zincir"]
    with m.REFERANS.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=m.REF_ALAN, lineterminator="\n")
        w.writeheader()
        w.writerows(refler)
    kontrol("zincir + referans birlikte yeniden hesaplanırsa iç denetim bunu göremez (beklenen sınır)",
            m.dogrula(m.oku()) == [])
    kontrol("... ama git geçmişi denetimi yakalar", any("öneki değil" in h for h in m.gecmis_denetimi()))
    kontrol("... ve dış referans özeti yakalar",
            any("dış referans" in h for h in m.dogrula(m.oku(), dis_referans=asil_g.decode().strip().split(",")[-1])))
    geri()
    # 3) satır silinir
    satir = asil_g.decode().splitlines(keepends=True)
    m.GUNLUK.write_text("".join(satir[:2] + satir[3:]), encoding="utf-8")
    kontrol("silinen satır yakalanır", m.dogrula(m.oku()) != [])
    geri()
    # 4) referans dosyası silinir
    m.REFERANS.unlink()
    kontrol("referans dosyası yoksa doğrulama başarısız", any("referans dosyası yok" in h for h in m.dogrula(m.oku())))
    geri()
    # 5) gizli bilgi
    r = dict(m.oku()[0], runner_adi="https://ozel.example/x?token=abc")
    kontrol("URL/token içeren alan reddedilir", m.gizli_bilgi(r) == ["runner_adi"])
    kontrol("normal satırda gizli bilgi yok", all(m.gizli_bilgi(x) == [] for x in m.oku()))
    # 6) analiz timeout değerlerini ayırır
    import contextlib
    import io
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        m.analiz(m.oku() + [dict(m.oku()[0], run_id="9", timeout_dk="10")])
    cikti = tampon.getvalue()
    kontrol("analiz 10 ve 20 dk koşularını ayrı gruplar", "== timeout 10 dk" in cikti and "== timeout 20 dk" in cikti)
    kontrol("analiz runner imajı, grubu, olay ve commit kırılımı verir",
            all(k in cikti for k in ("runner imajı:", "runner grubu:", "olay:", "commit:")))

with tempfile.TemporaryDirectory() as t:
    d = Path(t)
    m = modul(d)
    asim = "The job has exceeded the maximum execution time of 10m0s"
    sahte_api(m, [(11, 1, "completed", "cancelled", 590, GUNLUK_METNI), (12, 1, "completed", "cancelled", 582, GUNLUK_METNI),
                  (13, 1, "completed", "cancelled", 100, GUNLUK_METNI), (14, 1, "completed", "cancelled", 100, GUNLUK_METNI),
                  (15, 1, "completed", "success", 300, GUNLUK_METNI)],
              aciklama={111: [asim], 121: [asim], 131: ["The operation was canceled."], 141: None},
              adim_sonucu={111: "cancelled", 121: "success", 131: "cancelled", 141: "cancelled"})
    m.ekle(["x"])
    n = {r["run_id"]: r["not"] for r in m.oku()}
    kontrol("zaman aşımında test adımı kesildiyse 'zaman_asimi;test_adimi_kesildi'", n["11"] == "zaman_asimi;test_adimi_kesildi")
    kontrol("test adımı bitip iş sonra süreyi aştıysa 'zaman_asimi;test_adimi_tamamlandi'",
            n["12"] == "zaman_asimi;test_adimi_tamamlandi")
    kontrol("zaman aşımı olmayan iptal 'iptal' (süreden çıkarım yok)", n["13"] == "iptal")
    kontrol("açıklama okunamazsa 'iptal_nedeni_bilinmiyor'", n["14"] == "iptal_nedeni_bilinmiyor")
    sat = {r["run_id"]: r for r in m.oku()}
    kontrol("tamamlanan test adımı süresi analizde sayılır, kesilen sayılmaz",
            m._tamamlandi(sat["12"]) and m._tamamlandi(sat["15"]) and not m._tamamlandi(sat["11"])
            and not m._tamamlandi(sat["13"]) and not m._tamamlandi(dict(sat["11"], **{"not": "zaman_asimi"})))
    kontrol("zaman aşımı sayımı iki biçimi de kapsar", m._zaman_asimi(sat["11"]) and m._zaman_asimi(sat["12"])
            and m._zaman_asimi({"not": "zaman_asimi"}) and not m._zaman_asimi(sat["13"]))

kalan = [a for a, ok in sonuc if not ok]
print(f"\n{len(sonuc) - len(kalan)}/{len(sonuc)} geçti")
sys.exit(1 if kalan else 0)
