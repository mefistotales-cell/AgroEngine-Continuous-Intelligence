import json, re, sys
d = json.load(open(sys.argv[1]))
out, rap, atla = [], [], []
BOL = re.compile(r"(Güney ?Doğu Anadolu|Göller|Orta Anadolu|Akdeniz|Ege|Karadeniz|Marmara|Trakya|Doğu Anadolu|Güneydoğu Anadolu|Geçit|İç Anadolu)", re.I)
for t in d:
    if t['belge'] != 'topraksu': continue
    tam = t['baslik'] + ' ' + ' '.join(l for _, l in t['satirlar'][:3])
    b = BOL.search(t['baslik']); bol = re.sub(r'Güney ?Doğu', 'Güneydoğu', b.group(1)) if b else None
    besin = 'N' if re.search(r'azot', tam, re.I) else 'K2O' if re.search(r'potas', tam, re.I) else 'P2O5' if re.search(r'fosfor', tam, re.I) else None
    sinif = None; n = 0
    for sf, l in t['satirlar']:
        h = [c.strip() for c in l.split('|')]
        tk = re.sub(r'\s*[–-]\s*', '–', l.replace('|', ' ')).split()
        rng = [c for c in tk if re.match(r'^\d+(\.\d+)?–\d+(\.\d+)?$|^\d+\+$', c)]
        if len(rng) >= 4 and sinif is None: sinif = [re.sub(r'\s*[–-]\s*', '–', c) for c in rng]; continue
        if sinif and len(h) == len(sinif) + 2 and h[1] in ('Sulu', 'Kuru'):
            for k, v in zip(sinif, h[2:]):
                out.append(dict(cizelge=t['tablo'], sayfa=sf, bolge=bol, besin=besin, bitki=h[0], sekil=h[1], sinif=k,
                                deger=None if v == '-' else float(v.replace(',', '.')), ham=v, baslik=t['baslik']))
            n += 1
        elif sinif and len(h) >= 3 and h[1] in ('Sulu', 'Kuru'):
            rap.append((t['tablo'], 'sütun sayısı uyuşmadı', l)); atla.append(dict(cizelge=t['tablo'], sayfa=sf, satir=l))
    rap.append((t['tablo'], bol, besin, sinif and len(sinif), n))
json.dump(dict(kayit=out, atlanan=atla), open(sys.argv[2], 'w'), ensure_ascii=False)
for r in rap: print(r)
print(len(out))
