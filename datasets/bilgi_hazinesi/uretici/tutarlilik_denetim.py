import sys, openpyxl, collections, json
wb = openpyxl.load_workbook(sys.argv[1], read_only=True)
KEY = {"Üretim verim": ["İl", "İlçe veya alt bölge", "Yıl", "Ürün", "Üretim birimi", "Alan birimi", "Verim birimi"],
       "Ürün fiyat": ["İl", "İlçe veya alt bölge", "Yıl", "Ürün", "Kalite", "Pazar", "Birim"],
       "Girdi fiyat": ["İl", "İlçe veya alt bölge", "Yıl", "Girdi", "Birim", "Fiyat tarihi"],
       "Ticaret": ["İl", "Yıl", "Ürün", "HS kodu", "Partner ülke", "Akış", "Birim", "Para birimi"],
       "Destek politika": ["İl", "İlçe veya alt bölge", "Yıl", "Ürün", "Program", "Birim"],
       "Hayvancılık maliyet": ["İl", "Yıl", "Tür", "Üretim sistemi", "Para birimi"],
       "Makine varlığı": ["İl", "Yıl", "Makine türü", "Yaş grubu", "Güç sınıfı"]}
VAL = {"Üretim verim": ["Alan", "Üretim", "Verim"], "Ürün fiyat": ["Fiyat"], "Girdi fiyat": ["Fiyat"], "Ticaret": ["Miktar", "Değer"],
       "Destek politika": ["Tutar"], "Hayvancılık maliyet": ["Toplam maliyet", "Satış fiyatı"], "Makine varlığı": ["Adet"]}
out = {}
for sh, kc in KEY.items():
    if sh not in wb.sheetnames: continue
    ws = wb[sh]; it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {c: i for i, c in enumerate(h)}
    g = collections.defaultdict(list)
    for r in it:
        if not r: continue
        r = tuple(r) + (None,) * (len(h) - len(r))
        if r[ix["Yıl"]] is None: continue
        k = tuple(r[ix[c]] for c in kc if c in ix)
        g[k].append((tuple(r[ix[c]] for c in VAL[sh] if c in ix), r[ix["Kaynak URL"]] if "Kaynak URL" in ix else None, r[ix["Belge sayfası"]] if "Belge sayfası" in ix else None))
    dup = [(k, v) for k, v in g.items() if len(v) > 1]
    farkli = [(k, v) for k, v in dup if len({x[0] for x in v}) > 1]
    ayni = [(k, v) for k, v in dup if len({x[0] for x in v}) == 1]
    out[sh] = dict(farkli=[[list(map(str, k)), [list(map(str, x)) for x in v]] for k, v in farkli], ayni_sayi=len(ayni),
                   ayni_ornek=[[list(map(str, k)), [list(map(str, x)) for x in v]] for k, v in ayni[:400]])
    print(sh, "mükerrer anahtar:", len(dup), "farklı değerli:", len(farkli), "aynı değerli:", len(ayni))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
