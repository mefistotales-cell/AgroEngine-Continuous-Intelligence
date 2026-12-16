"""Kuru çalışma ölçümü (yalnız source-intake kuru_calisma=true): hiçbir yere yazmaz, yalnız koşu dizinine dosya bırakır.

anlik <db> <etiket> <dizin>   Tablo sayımı + birincil anahtar başına satır özeti (eklenen/güncellenen/silinen için) +
                              mükerrer denetimi (anahtar tekrarı; aynı içeriğin farklı kimlikte tekrarı).
ornekle <dizin>               1 sn aralıkla bellek: cgroup memory.current/peak (v2), sistem kullanılan, en büyük python RSS.
rapor <dizin> [--kati]        Aşama farkları (yeni konu / yeni sürüm / güncellenen / silinen), mükerrerler, bellek tepeleri.
                              --kati: ekleme-yalnız tablolarda güncelleme ya da silme varsa çıkış 1 (eski kayıt ezilmez).
karsilastir <dizin> <a> <b>   İki anlık görüntü satır satır aynı mı (yarım kalan işlem sonrası yeniden başlatma denetimi)."""
import glob, hashlib, json, os, pickle, sys, time

# Sürümlü tablolar: birincil anahtarın ilk n sütunu "konu"dur; aynı konuya yeni satır = yeni sürüm.
SURUMLU = {"intake_versions": 1, "intake_sightings": 2, "knowledge_entries": 2, "livestock_versions": 1, "comparisons": 1,
           "feasibility_studies": 1}
# Ekleme-yalnız tablolar: var olan satır güncellenmez ve silinmez (çelişkili bilgi eskinin üzerine yazılmaz).
KORUNMALI = ("intake_versions", "intake_sightings", "knowledge_entries", "indicator_observations", "model_usage", "run_ledger",
             "livestock_versions", "comparisons", "cost_observations", "open_data_records")

def _pk(c, t):
    r = c.execute("SELECT constraint_column_names FROM duckdb_constraints() WHERE table_name=? AND constraint_type IN "
                  "('PRIMARY KEY','UNIQUE') ORDER BY constraint_type", [t]).fetchall()
    return r[0][0] if r else None

def anlik(db, etiket, d):
    import duckdb
    os.makedirs(d, exist_ok=True)
    c = duckdb.connect(db, read_only=True)
    tablolar = [r[0] for r in c.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY 1").fetchall()]
    sayim, ozet, mukerrer = {}, {}, {}
    for t in tablolar:
        q = '"' + t.replace('"', '""') + '"'
        sayim[t] = c.execute(f"SELECT COUNT(*) FROM {q}").fetchone()[0]
        pk = _pk(c, t)
        if not pk:
            continue
        a = ", ".join('"' + k + '"' for k in pk)
        mukerrer[t] = c.execute(f"SELECT COUNT(*) FROM (SELECT {a} FROM {q} GROUP BY {a} HAVING COUNT(*)>1)").fetchone()[0]
        satirlar = c.execute(f"SELECT {a}, md5(CAST(t AS VARCHAR)) FROM {q} AS t").fetchall()
        ozet[t] = {tuple(map(str, s[:-1])): s[-1] for s in satirlar}
    anlam = {}
    if "intake_versions" in tablolar:
        anlam["intake_versions_ayni_icerik_farkli_kimlik"] = c.execute(
            "SELECT COUNT(*) FROM (SELECT digest FROM intake_versions GROUP BY digest HAVING COUNT(DISTINCT identity)>1)").fetchone()[0]
    if "knowledge_entries" in tablolar:
        anlam["knowledge_ayni_icerik_farkli_anahtar"] = c.execute(
            "SELECT COUNT(*) FROM (SELECT kind, digest FROM knowledge_entries GROUP BY kind, digest HAVING COUNT(DISTINCT key)>1)").fetchone()[0]
    iz = izlenebilirlik(c, tablolar)
    if "analysis_queue" in tablolar:
        anlam["analysis_queue_gorev_kimligi_tekrari"] = mukerrer.get("analysis_queue", 0)
    c.close()
    kayit = {"etiket": etiket, "ts": time.time(), "boyut": os.path.getsize(db), "sha256": hashlib.sha256(open(db, "rb").read()).hexdigest(), "sayim": sayim,
             "anahtar_tekrari": mukerrer, "anlamsal_tekrar": anlam, "izlenebilirlik": iz}
    with open(os.path.join(d, "anlik.jsonl"), "a") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    with open(os.path.join(d, f"ozet-{etiket}.pkl"), "wb") as f:
        pickle.dump(ozet, f)
    print("ANLIK", etiket, json.dumps({"toplam_satir": sum(sayim.values()), "anahtar_tekrari": sum(mukerrer.values()), **anlam}))

IZ_SORGU = {
    # tablo: {denetim: eksik satır sayan SQL}. Kaynak kimliği, kanıt (digest), tarih ve işlem geçmişi (görülme / sürüm).
    "intake_versions": {
        "kaynak_adresi_yok": "SELECT COUNT(*) FROM intake_versions WHERE coalesce(json_extract_string(payload,'$.url'),'')=''",
        "yayinci_yok": "SELECT COUNT(*) FROM intake_versions WHERE coalesce(json_extract_string(payload,'$.publisher'),'')=''",
        "kanit_ozeti_yok": "SELECT COUNT(*) FROM intake_versions WHERE coalesce(digest,'')=''",
        "tarih_yok": "SELECT COUNT(*) FROM intake_versions WHERE first_seen IS NULL",
        "gorulme_gecmisi_yok": "SELECT COUNT(*) FROM intake_versions v WHERE NOT EXISTS (SELECT 1 FROM intake_sightings s "
                               "WHERE s.identity=v.identity AND s.digest=v.digest)"},
    "knowledge_entries": {
        # source_reliability kaydı kaynağın kendisi hakkındadır: kimliği payload.source'tadır (sources sütunu boş olur).
        "kaynak_yok": "SELECT COUNT(*) FROM knowledge_entries WHERE (sources IS NULL OR json_array_length(sources)=0) AND NOT "
                      "(kind='source_reliability' AND coalesce(json_extract_string(payload,'$.source'),'')<>'')",
        "koken_yok": "SELECT COUNT(*) FROM knowledge_entries WHERE coalesce(origin,'')=''",
        "kanit_ozeti_yok": "SELECT COUNT(*) FROM knowledge_entries WHERE coalesce(digest,'')=''",
        "tarih_yok": "SELECT COUNT(*) FROM knowledge_entries WHERE recorded IS NULL"},
    "indicator_observations": {
        "kaynak_yok": "SELECT COUNT(*) FROM indicator_observations WHERE coalesce(json_extract_string(payload,'$.source'),'')=''",
        "tarih_yok": "SELECT COUNT(*) FROM indicator_observations WHERE recorded_at IS NULL"},
}
CELISKI_SORGU = {
    # Aynı konunun birden çok sürümü (çelişen ya da güncellenen bilgi) — hepsi korunur; sayı yalnız artabilir.
    "knowledge_cok_surumlu_konu": "SELECT COUNT(*) FROM (SELECT kind,key FROM knowledge_entries GROUP BY 1,2 HAVING COUNT(*)>1)",
    "knowledge_cok_surumlu_konu_tarihsiz_ya_da_kaynaksiz": "SELECT COUNT(*) FROM knowledge_entries k WHERE (kind,key) IN "
        "(SELECT kind,key FROM knowledge_entries GROUP BY 1,2 HAVING COUNT(*)>1) AND (recorded IS NULL OR ((sources IS NULL "
        "OR json_array_length(sources)=0) AND NOT (kind='source_reliability' AND coalesce(json_extract_string(payload,'$.source'),'')<>'')))",
    "intake_cok_surumlu_haber": "SELECT COUNT(*) FROM (SELECT identity FROM intake_versions GROUP BY 1 HAVING COUNT(*)>1)",
}

def izlenebilirlik(c, tablolar):
    out = {}
    for t, d in IZ_SORGU.items():
        if t in tablolar:
            out[t] = {k: c.execute(q).fetchone()[0] for k, q in d.items()}
    out["celiski_surumleri"] = {k: c.execute(q).fetchone()[0] for k, q in CELISKI_SORGU.items()
                                if k.split("_")[0] in ("knowledge", "intake") and
                                ("knowledge_entries" if k.startswith("knowledge") else "intake_versions") in tablolar}
    return out

def _cgroup():
    try:
        yol = open("/proc/self/cgroup").read().strip().split("::")[-1]
        k = "/sys/fs/cgroup" + yol
        while k != "/sys/fs" and not os.path.exists(k + "/memory.current"):
            k = os.path.dirname(k)
        return k if os.path.exists(k + "/memory.current") else None
    except OSError:
        return None

def ornekle(d):
    os.makedirs(d, exist_ok=True)
    cg = _cgroup()
    with open(os.path.join(d, "bellek.tsv"), "a", buffering=1) as f:
        f.write(f"# cgroup={cg}\n")
        while True:
            m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo")}
            kul = (m["MemTotal"] - m["MemAvailable"]) // 1024
            cur = int(open(cg + "/memory.current").read()) // 2**20 if cg else -1
            pk = int(open(cg + "/memory.peak").read()) // 2**20 if cg and os.path.exists(cg + "/memory.peak") else -1
            en, ad = 0, ""
            for p in glob.glob("/proc/[0-9]*"):
                try:
                    cmd = open(p + "/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
                    if "python" not in cmd or "kuru_olcum" in cmd:
                        continue
                    rss = next(int(l.split()[1]) for l in open(p + "/status") if l.startswith("VmRSS"))
                    if rss > en:
                        en, ad = rss, " ".join(cmd.split()[1:4])
                except (OSError, StopIteration):
                    pass
            f.write(f"{time.time():.1f}\t{kul}\t{cur}\t{pk}\t{en // 1024}\t{ad}\n")
            time.sleep(1)

def rapor(d):
    an = [json.loads(l) for l in open(os.path.join(d, "anlik.jsonl"))]
    bel = []
    for l in open(os.path.join(d, "bellek.tsv")):
        if not l.startswith("#"):
            p = l.rstrip("\n").split("\t")
            bel.append((float(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), p[5]))
    ihlal = []
    print("| aşama | toplam satır | yeni konu | yeni sürüm | güncellenen | silinen | anahtar tekrarı | anlamsal tekrar | sistem tepe MB | cgroup tepe MB | en büyük python RSS MB (süreç) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    once = None
    for a in an:
        oz = pickle.load(open(os.path.join(d, f"ozet-{a['etiket']}.pkl"), "rb"))
        ekl = gun = sil = ysurum = 0; tablo_fark = {}
        if once is not None:
            po = pickle.load(open(os.path.join(d, f"ozet-{once['etiket']}.pkl"), "rb"))
            for t in set(oz) | set(po):
                y, e = oz.get(t, {}), po.get(t, {})
                yeni = [k for k in y if k not in e]
                g_ = sum(1 for k in y if k in e and y[k] != e[k]); s_ = sum(1 for k in e if k not in y)
                n = SURUMLU.get(t)
                konular = {k[:n] for k in e} if n else set()
                ys = sum(1 for k in yeni if n and k[:n] in konular)
                if yeni or g_ or s_:
                    tablo_fark[t] = {"yeni_konu": len(yeni) - ys, "yeni_surum": ys, "guncellenen": g_, "silinen": s_}
                    if t in KORUNMALI and (g_ or s_):
                        ihlal.append((a["etiket"], t, g_, s_))
                ekl += len(yeni); gun += g_; sil += s_; ysurum += ys
        aralik = [b for b in bel if (once["ts"] if once else 0) <= b[0] <= a["ts"]]
        st = max((b[1] for b in aralik), default=-1); cg = max((b[2] for b in aralik), default=-1)
        py = max(aralik, key=lambda b: b[4], default=(0, 0, 0, 0, -1, ""))
        print(f"| {a['etiket']} | {sum(a['sayim'].values())} | {ekl - ysurum} | {ysurum} | {gun} | {sil} | {sum(a['anahtar_tekrari'].values())} | "
              f"{json.dumps(a['anlamsal_tekrar'], ensure_ascii=False)} | {st} | {cg} | {py[4]} ({py[5]}) |")
        if tablo_fark:
            print("TABLO_FARKI", a["etiket"], json.dumps(tablo_fark, ensure_ascii=False))
        print("IZLENEBILIRLIK", a["etiket"], json.dumps(a.get("izlenebilirlik"), ensure_ascii=False))
        if once is not None and once.get("izlenebilirlik") and a.get("izlenebilirlik"):
            for k, v in (once["izlenebilirlik"].get("celiski_surumleri") or {}).items():
                if "tarihsiz" not in k and a["izlenebilirlik"]["celiski_surumleri"].get(k, v) < v:
                    ihlal.append((a["etiket"], k, "cok_surumlu_konu_azaldi", v - a["izlenebilirlik"]["celiski_surumleri"][k]))
        once = a
    if bel:
        print("BELLEK_TEPE", json.dumps({"sistem_kullanilan_mb": max(b[1] for b in bel), "cgroup_current_tepe_mb": max(b[2] for b in bel),
                                         "cgroup_peak_mb": max(b[3] for b in bel), "python_rss_tepe_mb": max(b[4] for b in bel),
                                         "ornek": len(bel)}))

    for i in ihlal:
        print(f"::error::Ekleme-yalnız tabloda eski kayıt değişti: aşama={i[0]} tablo={i[1]} güncellenen={i[2]} silinen={i[3]}")
    print("KORUMA", "ihlal_yok" if not ihlal else f"ihlal={len(ihlal)}")
    return 1 if ihlal and "--kati" in sys.argv else 0

def zaman(cikti, komut):
    """Komutu çalıştırır; süre ve çocuk süreç tepe RSS'ini /usr/bin/time -v biçiminde yazar (her ortamda aynı ölçü)."""
    import resource, subprocess
    t = time.time(); r = subprocess.run(komut).returncode  # negatif: sinyalle öldü (-9 = SIGKILL)
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(cikti, "w") as f:
        f.write(f"\tElapsed (wall clock) time (h:mm:ss or m:ss): {time.time() - t:.2f}s\n\tMaximum resident set size (kbytes): {ru.ru_maxrss}\n\tExit status: {r}\n")
    return r

def karsilastir(d, a, b):
    x = pickle.load(open(os.path.join(d, f"ozet-{a}.pkl"), "rb")); y = pickle.load(open(os.path.join(d, f"ozet-{b}.pkl"), "rb"))
    fark = {t: {"yalniz_a": len(set(x.get(t, {})) - set(y.get(t, {}))), "yalniz_b": len(set(y.get(t, {})) - set(x.get(t, {}))),
                "farkli": sum(1 for k in x.get(t, {}) if k in y.get(t, {}) and x[t][k] != y[t][k])} for t in set(x) | set(y)}
    fark = {t: v for t, v in fark.items() if any(v.values())}
    print("KARSILASTIR", a, b, "ayni" if not fark else json.dumps(fark, ensure_ascii=False))
    return 0 if not fark else 1

if __name__ == "__main__":
    k = sys.argv[1]
    sys.exit({"anlik": lambda: anlik(*sys.argv[2:5]), "ornekle": lambda: ornekle(sys.argv[2]), "rapor": lambda: rapor(sys.argv[2]),
              "karsilastir": lambda: karsilastir(*sys.argv[2:5]),
              "zaman": lambda: zaman(sys.argv[2], sys.argv[sys.argv.index("--") + 1:])}[k]() or 0)
