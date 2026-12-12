import sys
MK = "# ===== TUTARLILIK SONİŞLEMİ"; BAS = "# ===== SÜS BİTKİLERİ SPB"
p = 'xl_kod/ek2.py'; src = open(p, encoding='utf-8').read()
assert src.count(MK) == 1 and BAS not in src
veri = open('xl_kod/sus_veri.py', encoding='utf-8').read()
code = "\n" + BAS + " 2020-2024 (editör yüklemesi 2026-12-12) =====\n" + veri + r'''
M["sus"] = dict(doi=None, url="doğrulanmadı (editör yüklemesi; TOB Süs Bitkileri Sektör Politika Belgesi 2020-2024)", baslik="Süs Bitkileri Sektör Politika Belgesi 2020-2024",
    yazar="T.C. Tarım ve Orman Bakanlığı, TAGEM", yil=2021,
    web=dict(Erişim_tarihi="2026-12-12 (editör yüklemesi)", Kaynak_lisansı="Belirtilmemiş (kamu yayını; lisans ibaresi aranmadı)", Doğrulama_durumu="PDF'te birebir okundu; yayın adresi doğrulanmadı"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2021, Başlık=M["sus"]["baslik"], Yazar=M["sus"]["yazar"], Yayın_yılı=2021, Dil="Türkçe", Tam_metin_URL=M["sus"]["url"], Lisans=M["sus"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (kamu politika belgesi)", Güvenilirlik="Resmî kamu yayını (TOB TAGEM)",
    Not="Hakemli makale değil; resmî sektör politika belgesi (Ankara 2021). Dünya tabloları (T1-T9) ve eylem planı girilmedi; Türkiye tabloları T10-T24 girildi.", **mk("sus", "Künye"))
_GS = "Resmî kamu yayını (TOB SPB; birincil TÜİK)"
def _il(x):
    return (TG, "Diğer iller") if x.startswith("Diğer") else (x, None)
def _uv(il_, alt, y_, ur, sf, alan=None, ur_m=None, ur_b=None, not_=""):
    add("Üretim verim", il_, İlçe_veya_alt_bölge=alt, Yıl=y_, Ürün=ur, Alan=alan, Alan_birimi="da" if alan is not None else None, Üretim=ur_m, Üretim_birimi=ur_b,
        Güvenilirlik=_GS, Not=(f"DİKKAT: {y_} değeri, 2026 değil. " + not_).strip(), **mk("sus", sf))
for g, vs in T10.items():
    for y_, v in zip(T10Y, vs):
        _uv(TG, TGI, y_, "Süs bitkileri: " + g.lower() if g == "Toplam" else "Süs bitkileri: " + g, "Tablo 10, s.14", alan=v, not_="Kaynak: TÜİK 2021; Kazaz vd. 2015; Karagüzel vd. 2010.")
for il_, vs in T11.items():
    if il_ == "Toplam": continue
    i_, a_ = _il(il_)
    for y_, v in zip(T11Y, vs): _uv(i_, a_ or TGI, y_, "Süs bitkileri: kesme çiçekler", "Tablo 11, s.16", alan=v)
for y_, v in zip(T11Y, T11["Toplam"]):
    if y_ != 2020: _uv(TG, TGI, y_, "Süs bitkileri: kesme çiçekler", "Tablo 11, s.16", alan=v, not_="Türkiye toplamı (Tablo 11). 2020 toplamı Tablo 10 ile aynı (12.183,5 da), tekrar girilmedi.")
for t, vs in T12.items():
    ad = "Süs bitkileri: kesme çiçekler" if t == "Toplam" else f"Kesme çiçek: {t}"
    for y_, a_, n_ in ((2011, vs[0], vs[1]), (2020, vs[2], vs[3])):
        if t == "Toplam" and y_ == 2020:
            _uv(TG, "Türkiye geneli (Tablo 12, tür toplamı)", y_, ad, "Tablo 12, s.17", alan=a_, ur_m=n_, ur_b="bin adet", not_="Tablo 12 tür toplamı alanı 12.183,4 da; Tablo 10/11'de 12.183,5 da (yuvarlama).")
        else:
            _uv(TG, TGI, y_, ad, "Tablo 12, s.17", alan=a_, ur_m=n_, ur_b="bin adet", not_=("Belgede 'Gypsohilla' yazılı." if t == "Gypsophila" else ""))
for il_, vs in T13.items():
    if il_ == "Toplam": continue
    i_, a_ = _il(il_)
    for y_, v in zip(T13Y, vs): _uv(i_, a_ or TGI, y_, "Süs bitkileri: iç mekan süs bitkileri", "Tablo 13, s.18", alan=v, not_="Kaynak: TÜİK; Kazaz vd. 2020.")
for y_, v in zip(T13Y, T13["Toplam"]):
    if y_ in (2013, 2015): _uv(TG, TGI, y_, "Süs bitkileri: iç mekan süs bitkileri", "Tablo 13, s.18", alan=v, not_="Türkiye toplamı (Tablo 13); 2017-2020 toplamları Tablo 10 ile aynı, tekrar girilmedi.")
for il_, vs in T14.items():
    if il_ == "Toplam": continue
    i_, a_ = _il(il_)
    for y_, v in zip(T14Y, vs):
        if v is None: continue
        _uv(i_, a_ or TGI, y_, "Süs bitkileri: doğal çiçek soğanları", "Tablo 14, s.20", alan=v, not_="Kaynak: Anonim 2020n; TÜİK. " + ("İzmir 2019 belgede '-' (boş bırakıldı)." if il_ == "İzmir" else ""))
for y_, v in zip(T14Y, T14["Toplam"]):
    if y_ in (2014, 2015): _uv(TG, "Türkiye geneli (Tablo 14)", y_, "Süs bitkileri: doğal çiçek soğanları", "Tablo 14, s.20", alan=v, not_="Türkiye toplamı (Tablo 14).")
    elif y_ != 2020: _uv(TG, "Türkiye geneli (Tablo 14)", y_, "Süs bitkileri: doğal çiçek soğanları", "Tablo 14, s.20", alan=v, not_="Tablo 14 toplamı; Tablo 10'daki aynı yıl değeriyle çelişiyor (Veri çelişki: sus_dogal_sogan_*).")
for il_, a09, a19 in (("Antalya", None, 3588061), ("Sakarya", 27500000, 38800000), ("Giresun", None, 2400288), ("Artvin", None, 506180), ("Balıkesir", None, 117560), ("Karaman", None, 588197)):
    for y_, v in ((2009, a09), (2019, a19)):
        if v is None: continue
        _uv(il_, "Arhavi ve Borçka Orman İşletme Sahası" if il_ == "Artvin" else ("Göl soğanı" if il_ == "Sakarya" else None), y_, "Doğal çiçek soğanı: doğadan toplama", "Tablo 15, s.20", ur_m=v, ur_b="adet",
            not_="Doğadan söküm/toplama miktarı (üretim değil). Kaynak: Anonim 2020n.")
# Dış ticaret (Tablo 16-17, TÜİK)
T16 = {"Soğanlar, yumrular, kökler, rizomlar": ("0601", [2541, 1293, 1744, 1371], [4881, 6846, 5477, 2701]), "Canlı bitkiler": ("0602", [14683, 24684, 25103, 31214], [24741, 66540, 45757, 30981]),
       "Kesme çiçekler": ("0603", [24089, 28851, 34155, 35859], [401, 3529, 3261, 3959]), "Çiçek/tomurcuk içermeyen bitkiler (yeşillik)": ("0604", [5832, 7221, 7820, 8203], [326, 713, 969, 666]),
       "Süs bitkileri toplamı": ("06", [47145, 62049, 68823, 76647], [30348, 77627, 55464, 38308]), "Çim, çiçek ve orman bitkisi tohumları": ("1209 (alt kalemleri)", [3205, 2965, 3059, 4208], [7547, 17789, 11851, 11882])}
for ur, (hs, ihr, ith) in T16.items():
    for y_, a, b_ in zip((2009, 2017, 2018, 2019), ihr, ith):
        for ak, v, sf in (("İhracat", a, "Tablo 16, s.21"), ("İthalat", b_, "Tablo 17, s.22")):
            add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=f"Süs bitkileri: {ur}", HS_kodu=hs, Partner_ülke="Dünya", Akış=ak, Değer=v, Para_birimi="USD (bin)", Güvenilirlik=_GS,
                Not=f"DİKKAT: {y_} değeri, 2026 değil. Kaynak: TÜİK dış ticaret." + (" Bileşen toplamı ile toplam arasında ±1 yuvarlama farkı olabilir." if hs == "06" else ""), **mk("sus", sf))
T18 = [("Kesme çiçek: güller", "0603", 39155, 0.09, 2613809, 0.14), ("Kesme çiçek: karanfiller", "0603", 33487090, 0.07, 10284, 0.13), ("Kesme çiçek: orkideler", "0603", 1809, 3.55, 34536, 1.04),
       ("Kesme çiçek: kasımpatılar", "0603", 11586, 0.12, 463654, 0.13), ("Kesme çiçek: lilyumlar", "0603", 7270, 0.37, 280588, 0.36), ("Kesme çiçek: glayöller", "0603", 543, 0.25, 1029, 0.26),
       ("Kesme çiçek: düğün çiçeği", "0603", 131534, 0.06, None, None),
       ("Canlı bitki: rododendronlar ve açelyalar", "0602", 6215, 15.54, 739118, 2.67), ("Canlı bitki: gül çelikleri", "0602", 421646, 1.55, 283410, 0.10),
       ("Canlı bitki: diğer ağaç ve çalıların köklü çelikleri", "0602", 4787874, 0.39, 1618295, 0.18), ("Canlı bitki: canlı açıkhava ağaç ve çalıları", "0602", 30016, 1.05, 129539, 0.08),
       ("Canlı bitki: kozalaklı ve yaprak dökmeyen açıkhava ağaçları", "0602", 5061625, 4.28, 2851198, 12.42), ("Canlı bitki: diğer açıkhava ağaç ve çalıları", "0602", 5685053, 1.74, 9673940, 2.82),
       ("Canlı bitki: diğer açıkhava bitkileri", "0602", 3061214, "5,21 $/kg", 378423, "1,24 $/kg"), ("Canlı bitki: oda bitkileri", "0602", 4461087, 0.35, 14716927, 0.92),
       ("Yeşillik: likenler ve yosunlar", "0604", 1981904, 4.41, 207571, 3.11), ("Yeşillik: buket yapmaya uygun kuru yaprak ve dallar", "0604", 3553914, 1.76, 458895, 2.41),
       ("Çiçek soğanı: sümbül", "0601", 1277, 0.31, "180.584 (adet alınan) + 134.960 (kg alınan)", 0.11), ("Çiçek soğanı: nergis", "0601", 121, 0.13, "50.132 (adet) + 7.593 (kg)", 0.06),
       ("Çiçek soğanı: lale", "0601", 25681, 0.11, "1.057.216 (adet) + 2.852 (kg)", 0.05), ("Çiçek soğanı: glayöl", "0601", None, None, 29253, 0.40),
       ("Çiçek soğanı: diğer soğanlar", "0601", 1329116, 0.07, "906.255 (adet) + 191.897 (kg)", 0.07)]
for ur, hs, ev, ef, iv, if_ in T18:
    sf = {"0603": "Tablo 18, s.24", "0602": "Tablo 19, s.24", "0604": "Tablo 20, s.25", "0601": "Tablo 21, s.26"}[hs]
    for ak, v, f in (("İhracat", ev, ef), ("İthalat", iv, if_)):
        if v is None: continue
        num = isinstance(v, (int, float))
        add("Ticaret", TG, İlçe_veya_alt_bölge=TGI, Yıl=2019, Ürün=ur, HS_kodu=hs, Partner_ülke="Dünya", Akış=ak, Değer=v if num else None, Para_birimi="USD", Güvenilirlik=_GS,
            Not=("DİKKAT: 2019 değeri, 2026 değil. " + ("" if num else f"Değer belgede iki birimle verilmiş: {v} $. ") + (f"Birim fiyat: {f}" + (" $/adet." if isinstance(f, float) else ".") if f is not None else "")).strip(), **mk("sus", sf))
# Verim ve maliyet (Tablo 22-24)
for t, a, b_, c in (("Gül", 120000, 79850, 50000), ("Karanfil", 140000, 186730, 120000), ("Lilyum", 50000, 23885, None), ("Frezya", 150000, 180060, 140000), ("Gypsophila", 80000, 5888, None), ("Gerbera", 140000, None, 70000)):
    for kay, v in (("Anonim 2001", a), ("Öztürk ve Miran 2012", b_), ("Temel 2012", c)):
        if v is None: continue
        bulgu("sus", "Tablo 22, s.28", "Literatür derlemesi (belge Tablo 22)", f"Kaynak: {kay}", f"{t} kesme çiçek yıl boyu verimi {v:,} adet/da".replace(",", "."), "adet/da", ur=f"Kesme çiçek: {t}",
              not_="Farklı kaynaklar arasında büyük fark var (ör. Gypsophila 80.000 / 5.888); tek değer genelleştirilmemeli.")
for t, a, b_ in (("Kesme gül", 16.9, 5.4), ("Kesme karanfil", 32.5, 13.2), ("Kesme şebboy", 46.5, None), ("Kesme frezya", 68.5, 26.0), ("Kesme gerbera", 57.3, None), ("Kesme lisianthus", 64.0, 17.3),
                 ("Kesme lilyum", None, 54.6), ("Kesme kasımpatı", None, 21.4), ("Sıklamen (saksılı)", 64.2, None), ("Begonya (saksılı)", 57.1, None), ("Sardunya (saksılı)", 51.4, None), ("İbreli fidan", 46.2, None), ("Yapraklı fidan", 30.0, None)):
    for kay, v in (("Temel 2012", a), ("Öztürk ve Miran 2012", b_)):
        if v is None: continue
        bulgu("sus", "Tablo 23, s.33", "Literatür derlemesi (belge Tablo 23)", f"Kaynak: {kay}", f"{t}: üretim materyali maliyetinin toplam değişen masraflar içindeki payı %{str(v).replace('.', ',')}", "%", ur=t)
for t, ver, fy, mal, tum, net in (("Gerbera", 90000, 0.40, 0.35, 31851.88, 4148.12), ("Karanfil", 101436, 0.46, 0.42, 42512.55, 4166.27), ("Krizantem", 83226, 0.35, 0.26, 22044.95, 6756.89), ("Lisianthus", 85000, 0.60, 0.52, 44309.97, 6690.03)):
    bulgu("sus", "Tablo 24, s.33", "Maliyet-gelir hesabı (Anonim 2020e)", "Türkiye geneli, 2019", f"{t}: verim {ver:,}; fiyat {fy} TL; maliyet {mal} TL (birim başına); toplam üretim masrafı {tum} TL/da; net gelir {net} TL/da".replace(",", "."),
          "TL/da", yil=2019, ur=f"Kesme çiçek: {t}", not_="DİKKAT: 2019 değeri, 2026 değil. Belgede verim birimi 'kg/da', fiyat 'TL/kg' yazılı; değerler (ör. 90.000 × 0,40 − 31.851,88 = 4.148,12) adet (dal) başına hesapla tutuyor; birim büyük olasılıkla adet/da ve TL/adet (Veri çelişki: sus_t24_birim).")
KARAR.update({
 "sus_t10_toplam_2019": KK + "Bileşenler toplamı 52.477,3 da, belge toplamı 52.447,3 da (fark 30,0 da; rakam aktarım hatası olasılığı). Hangi bileşenin hatalı olduğu belgeden belirlenemiyor; bileşenler belgede yazıldığı gibi girildi, toplam satırı da belgedeki gibi. TÜİK birincil seriyle doğrulanmalı.",
 "sus_t24_birim": KZ + "Birim adet/da ve TL/adet olarak yorumlanır: Gerbera ve Lisianthus satırlarında verim × fiyat − masraf = net gelir birebir tutuyor; 90 ton/da kesme çiçek fiziksel olarak mümkün değil. Değerler belgedeki gibi girildi.",
})
for y_, a, b_ in ((2017, 426.9, 194.48), (2018, 493.9, 222.11), (2019, 412.1, 285.66)):
    KARAR[f"sus_dogal_sogan_{y_}"] = KK + f"Tablo 10 (TÜİK süs bitkisi istatistiği) {a} da; Tablo 14 (TOB kota verisi Anonim 2020n + TÜİK, il toplamı) {b_} da. 2020'de iki tablo eşit (498,8 da). Farklı veri derlemesi; Türkiye toplam süs alanı hesabında Tablo 10, il kırılımında Tablo 14 kullanılır."
    celiski("sus", "Tablo 10, s.14 ve Tablo 14, s.20", y_, f"sus_dogal_sogan_{y_}", "Doğal çiçek soğanı üretim alanı", "Tablo 10 (grup toplamı)", a, "Tablo 14 (il toplamı)", b_, "da", "Kaynak farkı (TÜİK grup serisi / TOB kota ve il derlemesi)")
celiski("sus", "Tablo 10, s.14", 2019, "sus_t10_toplam_2019", "Süs bitkileri toplam üretim alanı", "Tablo 10 bileşenler toplamı", 52477.3, "Tablo 10 Toplam satırı", 52447.3, "da", "Tablo içi toplam uyumsuzluğu")
celiski("sus", "Tablo 24, s.33", 2019, "sus_t24_birim", "Kesme çiçek verim/fiyat birimi", "Tablo 24 satır başlığı", "kg/da; TL/kg", "Satır değerlerinin aritmetiği", "adet/da; TL/adet ile tutarlı", "-", "Birim yazım hatası")
bulgu("sus", "s.15-17 metin", "Belge metni (TÜİK verisi)", "Türkiye, 2009-2020", "Dış mekan süs bitkilerinin toplam süs alanı içindeki payı 2009'da %52,2 iken 2020'de %73,4; 2020'de en büyük alan İzmir (16.364,7 da, %30,2) ve Sakarya (11.177,7 da, %20,7). Dış mekan alanı 2020: İzmir 12.322,0; Sakarya 11.097,2; Bursa 3.843,2; Yalova 2.723,5 da (dört il %75,5).", "da / %", yil=2020, ur="Süs bitkileri",
      not_="DİKKAT: 2020 değeri, 2026 değil. Belge, dış mekan süs bitkilerinde ürün grubu/tür bazında düzenli istatistik bulunmadığını belirtiyor.")
bulgu("sus", "s.21-22 metin ve Tablo 16-17", "Belge metni (TÜİK dış ticaret)", "Türkiye, 2009-2019", "Süs bitkileri (fasıl 06) ihracatı 2009'da 47,1 milyon $, 2019'da 76,6 milyon $ (+%63); ithalatı 30,3'ten 38,3 milyon $'a. Kesme çiçek ihracatının neredeyse tamamı karanfil (2019: 33,5 milyon $). Tohumda (12.09) net ithalatçı (2019: 4,2 milyon $ ihracat, 11,9 milyon $ ithalat).", "milyon USD", yil=2019, ur="Süs bitkileri",
      not_="DİKKAT: 2019 değeri, 2026 değil. Tablo 17'de 0601 için '% Fark' -0,45 yazılı; değerlerden hesap -%44,7 (yüzde sütununda yazım hatası; değer girilmedi).")
'''
open(p, 'w', encoding='utf-8').write(src.replace(MK, code + "\n" + MK)); print("süs bloğu eklendi")
