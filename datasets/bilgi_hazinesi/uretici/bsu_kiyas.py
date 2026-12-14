import json, csv, gzip, sys, collections
d = json.load(open(sys.argv[1])); R = sys.argv[2]
kirli = set(x for u in d['uyari'] if 'kirli_sayfa' in u for x in [k['sayfa'] for k in u['kirli_sayfa']])
rep = list(csv.DictReader(gzip.open(R + '/tagem_dsi_2017_etc_dekad_mm.csv.gz', 'rt', encoding='utf-8')))
cols = [c for c in rep[0] if c.endswith(('_I', '_II', '_III'))]
def n(s): return s.strip().lower().replace('i̇', 'i')
benim = collections.defaultdict(list)
for k in d['kayit']:
    if 'ETc' not in (k['baslik'] or '') or not k['istasyon']: continue
    benim[(k['sayfa'], n(k['urun']))].append(k)
ayni = fark = yok = 0; ad_f = []; kirli_rep = collections.Counter(); farklar = []
for r in rep:
    s = int(r['sayfa'])
    if s in kirli: kirli_rep[s] += 1; continue
    b = benim.get((s, n(r['urun'])))
    if not b: yok += 1; farklar.append(('yok', s, r['istasyon'], r['urun'])); continue
    v = [float(r[c]) if r[c] not in ('',) else None for c in cols]
    b = [x for x in b if x['istasyon']['ad'].lower() == r['istasyon'].lower()] or b
    m = [b[0]['onlukler'].get(str(i + 1)) for i in range(36)]
    dv = all((a or 0) == (c or 0) for a, c in zip(v, m)); da = b[0]['istasyon']['ad'].lower() == r['istasyon'].lower()
    if dv and da: ayni += 1
    elif dv: ad_f.append((s, r['istasyon'], b[0]['istasyon']['ad']))
    else: fark += 1; farklar.append(('fark', s, r['istasyon'], b[0]['istasyon']['ad'], r['urun']))
print('depo satır', len(rep), 'aynı', ayni, 'fark', fark, 'bende yok', yok, 'kirli sayfadaki depo satırı', sum(kirli_rep.values()), 'sayfa', len(kirli_rep))
print('yalnız istasyon adı farklı', len(ad_f), sorted(set(ad_f))[:40]); [print(f) for f in farklar[:10]]
# kirli sayfalardaki depo satırlarının istasyonları
ks = collections.defaultdict(set)
for r in rep:
    if int(r['sayfa']) in kirli: ks[int(r['sayfa'])].add(r['istasyon'])
print(sorted(ks.items())[:12])
