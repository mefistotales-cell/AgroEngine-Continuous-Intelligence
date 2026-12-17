"""CI test süresi günlüğü — yalnız ekleme, değiştirilemez kayıt.

Komutlar:
  ekle <sha> [<sha> ...]        'Core tests' iş akışının 'tests' işi için TAMAMLANMIŞ koşuları ekler
  dogrula [--gecmis] [--referans <özet>]
                                her satırın SHA-256 zincirini, (run_id, deneme) tekilliğini ve referans dosyasını
                                denetler. --gecmis: git geçmişindeki her sürüm bugünkü günlüğün öneki olmalı.
                                --referans: dışarıda saklanan son zincir özetiyle karşılaştırır. Bozuksa çıkış 1.
  analiz                        süreleri timeout, runner imajı/grubu, olay ve commit'e göre ayrı ayrı karşılaştırır

Eski satırı değiştiren ya da silen bir komut YOKTUR: günlük ve referans dosyası yalnız sonuna ekleme ile açılır.

Kurallar:
  * Yalnız tamamlanmış (status=completed) işler yazılır; süren koşu atlanır, sonra eklenir.
  * İptal nedeni yalnız GitHub'ın iş açıklamasından okunur: "zaman_asimi;test_adimi_kesildi",
    "zaman_asimi;test_adimi_tamamlandi" (test adımı bitti, iş sonraki adımlarda süreyi aştı), "iptal" ya da
    "iptal_nedeni_bilinmiyor". Süreden çıkarım yapılmaz. Eski satırlardaki yalın "zaman_asimi" = test adımı kesildi.
  * Anahtar run_id + deneme; aynı anahtar ikinci kez yazılmaz.
  * Her satır `zincir` = SHA-256(önceki zincir | satır alanları) taşır. Eski bir satır değiştirilir, silinir ya da
    araya satır eklenirse `dogrula` başarısız olur ve `ekle` hiçbir şey yazmaz.
  * Zincir tek başına yeterli değildir (bütünü yeniden hesaplanabilir). Bu yüzden: (1) her eklemeden sonra satır
    sayısı ve son zincir özeti ayrı, yalnız eklenen zincir_referansi.csv dosyasına yazılır ve her referans satırı
    günlükteki o satırın zinciriyle eşleşmelidir; (2) `dogrula --gecmis` git geçmişindeki her sürümün bugünkü günlüğün
    birebir öneki olduğunu denetler (main'de force-push kural setiyle engelli); (3) `--referans` ile depo dışında
    saklanan bir özet karşılaştırılabilir.
  * Runner imajı ve sürümü yalnız iş günlüğünün "Runner Image" bölümünden okunur; okunamazsa "bilinmiyor" yazılır,
    tahmin edilmez.
  * Gizli bilgi yazılmaz: yalnız GitHub'ın herkese açık koşu meta verisi (SHA, dal, olay, run ID, runner adı,
    etiket, süre, sonuç). Kimlik bilgisi için `gh` CLI'nin kendi oturumu kullanılır; dosyaya yazılmaz.
"""
import csv
import hashlib
import json
import re
import statistics
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DEPO = "mefistotales-cell/AgroEngine-Continuous-Intelligence"
IS_AKISI, IS, ADIM = "Core tests", "tests", "Testler"
GUNLUK = Path(__file__).with_name("ci_test_sureleri.csv")
REFERANS = Path(__file__).with_name("zincir_referansi.csv")
REF_ALAN = ["tarih", "satir_sayisi", "son_zincir"]
GIZLI = re.compile(r"https?://|gh[pousr]_[A-Za-z0-9]|github_pat_|AKIA[0-9A-Z]{8}|-----BEGIN|(?i:token|secret|password)[=:]")
ALAN = ["commit_sha", "dal", "olay", "run_id", "deneme", "runner_adi", "runner_etiketleri", "runner_grubu",
        "runner_surumu", "runner_imaji", "runner_imaj_surumu", "timeout_dk", "test_adimi_baslangic",
        "test_adimi_bitis", "test_adimi_sn", "is_sn", "sonuc", "not", "zincir"]
BILINMIYOR = "bilinmiyor"


def api(yol, ham=False):
    r = subprocess.run(["gh", "api", yol], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"gh api {yol}: {r.stderr.strip()[:200]}")
    return r.stdout if ham else json.loads(r.stdout)


def saniye(a, b):
    if not a or not b:
        return ""
    t = lambda x: datetime.fromisoformat(x.replace("Z", "+00:00"))  # noqa: E731
    return str(int((t(b) - t(a)).total_seconds()))


def zincir(onceki, satir):
    govde = "|".join(str(satir.get(a, "")) for a in ALAN if a != "zincir")
    return hashlib.sha256(f"{onceki}|{govde}".encode()).hexdigest()


def oku():
    if not GUNLUK.exists():
        return []
    with GUNLUK.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh)
        if r.fieldnames != ALAN:
            raise SystemExit(f"başlık beklenenden farklı: {r.fieldnames}")
        return list(r)


def gizli_bilgi(satir):
    return [a for a, v in satir.items() if a != "zincir" and GIZLI.search(str(v))]


def referanslar():
    if not REFERANS.exists():
        return []
    with REFERANS.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh)
        if r.fieldnames != REF_ALAN:
            raise SystemExit(f"referans başlığı beklenenden farklı: {r.fieldnames}")
        return list(r)


def dogrula(satirlar, refler=None, dis_referans=None):
    hatalar, onceki, gorulen = [], "", set()
    for i, s in enumerate(satirlar, 2):
        if zincir(onceki, s) != s["zincir"]:
            hatalar.append(f"satır {i}: zincir tutmuyor (önceki kayıt değişmiş/silinmiş/araya satır girmiş)")
        anahtar = (s["run_id"], s["deneme"])
        if anahtar in gorulen:
            hatalar.append(f"satır {i}: run_id={anahtar[0]} deneme={anahtar[1]} tekrar")
        gorulen.add(anahtar)
        g = gizli_bilgi(s)
        if g:
            hatalar.append(f"satır {i}: gizli bilgi/URL kalıbı içeren alan: {g}")
        onceki = s["zincir"]
    refler = referanslar() if refler is None else refler
    if satirlar and not refler:
        hatalar.append("referans dosyası yok ya da boş: son doğrulanmış zincir özeti bağımsız olarak saklanmamış")
    son_n = 0
    for j, r in enumerate(refler, 2):
        n = int(r["satir_sayisi"])
        if n < son_n:
            hatalar.append(f"referans satır {j}: satır sayısı geriledi ({son_n} → {n})")
        son_n = n
        if n > len(satirlar):
            hatalar.append(f"referans satır {j}: {n} satır bekleniyor, günlükte {len(satirlar)} var (satır silinmiş)")
        elif n and satirlar[n - 1]["zincir"] != r["son_zincir"]:
            hatalar.append(f"referans satır {j}: {n}. satırın zinciri referansla tutmuyor (geçmiş yeniden hesaplanmış)")
    if refler and int(refler[-1]["satir_sayisi"]) != len(satirlar):
        hatalar.append(f"son referans {refler[-1]['satir_sayisi']} satır, günlük {len(satirlar)} satır: referanssız ekleme")
    if dis_referans and (not satirlar or satirlar[-1]["zincir"] != dis_referans):
        if not any(s["zincir"] == dis_referans for s in satirlar):
            hatalar.append("dış referans özeti günlükte hiçbir satırın zinciri değil")
    return hatalar


def gecmis_denetimi():
    """Git geçmişindeki her sürüm bugünkü günlüğün ve referansın birebir öneki olmalı (yalnız ekleme)."""
    hatalar = []
    kok = subprocess.run(["git", "-C", str(GUNLUK.parent), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True).stdout.strip()
    if not kok:
        return ["git deposu bulunamadı: geçmiş denetlenemedi (başarı sayılmaz)"]
    for dosya in (GUNLUK, REFERANS):
        yol = dosya.resolve().relative_to(Path(kok).resolve()).as_posix()
        simdi = dosya.read_bytes() if dosya.exists() else b""
        shalar = subprocess.run(["git", "-C", kok, "log", "--format=%H", "--", yol],
                                capture_output=True, text=True).stdout.split()
        for sha in shalar:
            eski = subprocess.run(["git", "-C", kok, "show", f"{sha}:{yol}"], capture_output=True)
            if eski.returncode != 0:
                hatalar.append(f"{yol}: {sha[:7]} sürümünde dosya silinmiş")
            elif not simdi.startswith(eski.stdout):
                hatalar.append(f"{yol}: {sha[:7]} sürümü bugünkü dosyanın öneki değil (eski kayıt değişmiş/silinmiş)")
    return hatalar


def timeout_dk(sha):
    import base64
    d = api(f"repos/{DEPO}/contents/.github/workflows/test.yml?ref={sha}")
    m = re.search(r"^  tests:\n(?:    .*\n)*?    timeout-minutes: (\d+)", base64.b64decode(d["content"]).decode(), re.M)
    return m.group(1) if m else BILINMIYOR


def runner_bilgisi(is_id):
    """İş günlüğünün başındaki resmi bölümler. Okunamayan alan 'bilinmiyor' kalır."""
    sonuc = {"runner_surumu": BILINMIYOR, "runner_imaji": BILINMIYOR, "runner_imaj_surumu": BILINMIYOR}
    try:
        gunluk = api(f"repos/{DEPO}/actions/jobs/{is_id}/logs", ham=True)
    except RuntimeError:
        return sonuc
    bas = gunluk[:20000]
    m = re.search(r"Current runner version: '([^']+)'", bas)
    if m:
        sonuc["runner_surumu"] = m.group(1)
    blok = re.search(r"##\[group\]Runner Image\r?\n(.*?)##\[endgroup\]", bas, re.S)
    if blok:
        im = re.search(r"Image: (\S+)", blok.group(1))
        sv = re.search(r"Version: (\S+)", blok.group(1))
        if im:
            sonuc["runner_imaji"] = im.group(1)
        if sv:
            sonuc["runner_imaj_surumu"] = sv.group(1)
    return sonuc


def ekle(shalar):
    satirlar = oku()
    hatalar = dogrula(satirlar) + (gecmis_denetimi() if satirlar else [])
    if hatalar:
        print("\n".join(hatalar))
        raise SystemExit("günlük bozuk: hiçbir şey eklenmedi")
    var = {(s["run_id"], s["deneme"]) for s in satirlar}
    onceki = satirlar[-1]["zincir"] if satirlar else ""
    yeni, suren = [], []
    for kisa in shalar:
        sha = api(f"repos/{DEPO}/commits/{kisa}")["sha"]
        to = timeout_dk(sha)
        kosular = sorted((k for k in api(f"repos/{DEPO}/actions/runs?head_sha={sha}&per_page=100")["workflow_runs"]
                          if k["name"] == IS_AKISI), key=lambda k: k["id"])
        for kosu in kosular:
            for deneme in range(1, kosu["run_attempt"] + 1):
                if (str(kosu["id"]), str(deneme)) in var:
                    continue
                for j in api(f"repos/{DEPO}/actions/runs/{kosu['id']}/attempts/{deneme}/jobs")["jobs"]:
                    if j["name"] != IS:
                        continue
                    if j["status"] != "completed":
                        suren.append(f"{sha[:7]} {kosu['event']} run={kosu['id']} deneme={deneme}")
                        continue
                    adim = next((s for s in j["steps"] if s["name"].startswith(ADIM)), {})
                    not_ = ""
                    if j["conclusion"] == "cancelled":
                        # Zaman aşımı yalnız GitHub'ın kendi açıklamasıyla kabul edilir (süreden çıkarım yapılmaz).
                        try:
                            ack = [a.get("message", "") for a in api(f"repos/{DEPO}/check-runs/{j['id']}/annotations")]
                        except RuntimeError:
                            ack = None
                        if ack is None:
                            not_ = "iptal_nedeni_bilinmiyor"
                        elif any("exceeded the maximum execution time" in a for a in ack):
                            not_ = "zaman_asimi;" + ("test_adimi_tamamlandi" if adim.get("conclusion") == "success"
                                                    else "test_adimi_kesildi")
                        else:
                            not_ = "iptal"
                    s = {"commit_sha": sha, "dal": kosu["head_branch"], "olay": kosu["event"], "run_id": str(kosu["id"]),
                         "deneme": str(deneme), "runner_adi": j.get("runner_name") or BILINMIYOR,
                         "runner_etiketleri": ";".join(j.get("labels") or []) or BILINMIYOR,
                         "runner_grubu": j.get("runner_group_name") or BILINMIYOR, **runner_bilgisi(j["id"]),
                         "timeout_dk": to, "test_adimi_baslangic": adim.get("started_at") or "",
                         "test_adimi_bitis": adim.get("completed_at") or "",
                         "test_adimi_sn": saniye(adim.get("started_at"), adim.get("completed_at")),
                         "is_sn": saniye(j.get("started_at"), j.get("completed_at")), "sonuc": j["conclusion"],
                         "not": not_}
                    g = gizli_bilgi(s)
                    if g:
                        raise SystemExit(f"gizli bilgi/URL kalıbı ({g}) — hiçbir şey eklenmedi")
                    s["zincir"] = onceki = zincir(onceki, s)
                    yeni.append(s)
                    var.add((s["run_id"], s["deneme"]))
    yaz_baslik = not GUNLUK.exists()
    with GUNLUK.open("a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=ALAN, lineterminator="\n")
        if yaz_baslik:
            w.writeheader()
        w.writerows(yeni)
    if yeni or not REFERANS.exists():
        yaz_baslik = not REFERANS.exists()
        with REFERANS.open("a", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=REF_ALAN, lineterminator="\n")
            if yaz_baslik:
                w.writeheader()
            w.writerow({"tarih": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "satir_sayisi": len(satirlar) + len(yeni), "son_zincir": onceki})
    print(f"{len(yeni)} yeni satır eklendi; süren (eklenmedi): {len(suren)}; son zincir özeti: {onceki}")
    for s in yeni:
        print(" ", s["commit_sha"][:7], s["olay"], f"deneme={s['deneme']}", s["runner_imaj_surumu"],
              f"timeout={s['timeout_dk']}dk", f"test={s['test_adimi_sn']}sn", s["sonuc"], s["not"])
    for s in suren:
        print("  süren:", s)


def _tamamlandi(s):
    """Test adımı sonuna kadar koştu mu? 'zaman_asimi' (eski biçim) ve '...test_adimi_kesildi' hayır;
    'zaman_asimi;test_adimi_tamamlandi' evet: adım bitti, iş sonraki adımlarda süreyi aştı."""
    return bool(s["test_adimi_sn"]) and s["not"] not in ("zaman_asimi", "iptal", "iptal_nedeni_bilinmiyor") \
        and "test_adimi_kesildi" not in s["not"]


def _zaman_asimi(s):
    return s["not"].startswith("zaman_asimi")


def _ozet(ss):
    sure = sorted(int(s["test_adimi_sn"]) for s in ss if _tamamlandi(s))
    zs = sum(_zaman_asimi(s) for s in ss)
    if not sure:
        return f"n={len(ss)} tamamlanan süre yok, zaman_aşımı={zs}"
    return (f"n={len(ss)} tamamlanan={len(sure)} en_az={sure[0]} ortanca={statistics.median(sure)} en_çok={sure[-1]} sn"
            f" zaman_aşımı={zs} başarısız={sum(s['sonuc'] == 'failure' for s in ss)}")


def analiz(satirlar):
    """Önce timeout değeri ayrılır (10 dk ve 20 dk koşuları karışmaz); her grup içinde runner imajı, runner grubu,
    olay ve commit kırılımı. Zaman aşımına uğrayan koşunun süresi tamamlanmış süre sayılmaz."""
    gruplar = {}
    for s in satirlar:
        gruplar.setdefault(s["timeout_dk"], []).append(s)
    for to, ss in sorted(gruplar.items()):
        sure = [int(s["test_adimi_sn"]) for s in ss if _tamamlandi(s)]
        oran = f"; en uzun tamamlanan süre / sınır = %{round(100 * max(sure) / (int(to) * 60))}" \
            if sure and to.isdigit() else ""
        print(f"\n== timeout {to} dk: {_ozet(ss)}{oran}")
        for baslik, alan in (("runner imajı", lambda s: f"{s['runner_imaji']} {s['runner_imaj_surumu']}"),
                             ("runner grubu", lambda s: s["runner_grubu"]), ("olay", lambda s: s["olay"]),
                             ("commit", lambda s: f"{s['commit_sha'][:7]} {s['dal']}")):
            alt = {}
            for s in ss:
                alt.setdefault(alan(s), []).append(s)
            print(f"  {baslik}:")
            for k, v in sorted(alt.items()):
                print(f"    {k}: {_ozet(v)}")


def main(argv):
    if not argv or argv[0] not in ("ekle", "dogrula", "analiz"):
        raise SystemExit(__doc__)
    if argv[0] == "ekle":
        return ekle(argv[1:])
    satirlar = oku()
    dis = argv[argv.index("--referans") + 1] if "--referans" in argv else None
    hatalar = dogrula(satirlar, dis_referans=dis) + (gecmis_denetimi() if "--gecmis" in argv else [])
    if argv[0] == "dogrula":
        print("\n".join(hatalar) or f"zincir sağlam: {len(satirlar)} satır, tekil (run_id, deneme)")
        raise SystemExit(1 if hatalar else 0)
    if hatalar:
        raise SystemExit("günlük bozuk: önce dogrula çıktısına bakın")
    analiz(satirlar)


if __name__ == "__main__":
    main(sys.argv[1:])
