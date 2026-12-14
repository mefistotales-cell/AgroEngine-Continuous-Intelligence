import re, json, sys
src, out = sys.argv[1], sys.argv[2]
L = open(src, encoding='utf-8').read().split('\n')
# sarılan satırları birleştir: sıra+no ile başlayıp enlem içermeyen satırı sonrakiyle birleştir
rows = []
i = 0
while i < len(L):
    s = L[i]
    m = re.match(r'^\s*(\d{1,3})\s+(\d{5})\s+(.*)$', s)
    if m:
        if not re.search(r'\d{2},\d{4}', s) and i + 1 < len(L):
            s = s + ' ' + L[i+1].strip(); i += 1
        rows.append(s)
    i += 1
UP = r'[A-ZÇĞİÖŞÜ]{2,}'
R = re.compile(r'^\s*(\d{1,3})\s+(\d{5})\s+(.+?)\s*(' + UP + r')\s+(\d{2},\d{4})\s+(\d{2},\d{4})\s+([\d.]+)\s+(BLG_\d+)\s*(.*)$')
kayit, hata = [], []
for s in rows:
    m = R.match(s)
    if not m: hata.append(s); continue
    sira, no, ad, il, en, bo, rk, kod, kalan = m.groups()
    # enstitü: 'Müdürlüğü -İL' ile biten parça; öncesi iklim tipi
    par = [p for p in re.split(r'\s{2,}', kalan.strip()) if p]
    ens = par[-1] if par and 'Müdürlüğü' in par[-1] else None
    tip = ' '.join(par[:-1]) if ens else ' '.join(par)
    # 'Akdeniz Tarımsal...' gibi birleşik durumlar: enstitü adının başlangıcı tipe kaymışsa ayır
    kayit.append(dict(sira=int(sira), no=no, ad=ad.strip(), il=il, enlem=float(en.replace(',', '.')),
                      boylam=float(bo.replace(',', '.')), rakim=int(rk.replace('.', '')), kod=kod,
                      tip=tip or None, enstitu=ens))
# tip boşsa aynı iklim kodundaki diğer istasyonlardan (tek değerliyse) al
from collections import defaultdict
kt = defaultdict(set)
for x in kayit:
    if x['tip'] and len(x['tip']) < 30: kt[x['kod']].add(x['tip'])
for x in kayit:
    if (not x['tip'] or len(x['tip']) >= 30):
        x['tip_not'] = 'iklim tipi PDF satırında okunamadı'
        x['tip'] = next(iter(kt[x['kod']])) if len(kt[x['kod']]) == 1 else None
        if x['tip']: x['tip_not'] = 'iklim tipi aynı BLG kodlu diğer istasyonlardan alındı'
json.dump(kayit, open(out, 'w'), ensure_ascii=False, indent=0)
print(len(kayit), 'hata', len(hata)); [print(h) for h in hata]
print(sorted(set(range(1, 260)) - {x['sira'] for x in kayit}))
print([ (x['ad'],x['il'],x['tip'],x.get('tip_not')) for x in kayit if x['sira'] in (17,81,94,134,145,146,156,225)])
print(sum(1 for x in kayit if not x['enstitu']), sum(1 for x in kayit if not x['tip']))
