import sys,csv
MK = "# ===== TUTARLILIK SONİŞLEMİ"; BAS = "# ===== TÜİK KIRMIZI ET ÜRETİM İSTATİSTİKLERİ 2025"
p='xl_kod/ek2.py'; src=open(p,encoding='utf-8').read()
assert src.count(MK)==1 and BAS not in src
rows=[[int(v) for v in x.values()] for x in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig'))]
code="\n"+BAS+" (HORECA TREND aktarımı; editör bağlantısı 2026-12-12) =====\nTKE = "+repr(rows)+"\n"+r'''
M["horeca_ke"] = dict(doi=None, url="https://www.horecatrend.com/2026/11/14/turkiyede-kirmizi-et-uretimi/", baslik="Türkiye'de kırmızı et üretimi (HT Veri; TÜİK Kırmızı Et Üretim İstatistikleri 2025 aktarımı)",
    yazar="HORECA TREND", yil=2026, web=dict(Erişim_tarihi="2026-12-12", Kaynak_lisansı="Analiz ve grafikler CC BY-ND 4.0 (sayfa notu); ham veriler TÜİK'e ait",
    Doğrulama_durumu="Sayfa ve sayfadaki CSV birebir okundu; birincil TÜİK bülteni (5 Mayıs 2026) bu oturumda açılamadı. 2016-2024 değerlerinin tamamı FAOSTAT QCL (birincil TÜİK) ile birebir eşit"))
add("Bilimsel makale", TG, İlçe_veya_alt_bölge=TGI, Yıl=2026, Başlık=M["horeca_ke"]["baslik"], Yazar="HORECA TREND", Yayın_yılı=2026, Dil="Türkçe", Tam_metin_URL=M["horeca_ke"]["url"], Lisans=M["horeca_ke"]["web"]["Kaynak_lisansı"],
    Geri_çekilme_durumu="Uygulanmaz (sektör yayını)", Güvenilirlik="Sektör yayını (ikincil; birincil TÜİK)",
    Not="Hakemli değil. Yayın tarihi 14.11.2026, son güncelleme 30.10.2026. Birincil kaynak: TÜİK, Kırmızı Et Üretim İstatistikleri 2025 (5 Mayıs 2026), tablolar 'Kırmızı et üretimi ve değişim oranları, 2001-2025' ve 'Kesilen hayvan sayısı ve et üretim miktarı, 2001-2025'. Bir sonraki bülten Mayıs 2027.", **mk("horeca_ke", "Künye"))
_GH = "Sektör yayını (ikincil aktarım; birincil TÜİK Kırmızı Et Üretim İstatistikleri)"
_YN = "TÜİK tahmini (kasaplık güç oranı yöntemi; mezbaha kaydı toplamı değil). Yöntem 2020'de değişti, 2001-2019 revize edildi; eski bültenler ve SPB 2020 tablolarından farklıdır."
for y_, top, sg, ky, kc, md, hsg, hky, hkc, hmd in TKE:
    nt = ("2026'ya en yakın yıllık değer (2025; 2026 verisi Mayıs 2027'de). " if y_ == 2025 else f"DİKKAT: {y_} değeri, 2026 değil. ") + _YN + ("" if y_ == 2025 else " FAOSTAT QCL ile birebir aynı.")
    if y_ == 2025: nt = "DİKKAT: 2025 değeri, 2026 değil. " + nt
    for tur, v, h in (("sığır eti", sg, hsg), ("koyun eti", ky, hky), ("keçi eti", kc, hkc), ("manda eti", md, hmd)):
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=f"Kırmızı et: {tur} [TÜİK revize seri]", Üretim=v, Üretim_birimi="ton", Güvenilirlik=_GH, Not=nt, **mk("horeca_ke", "Veri tablosu ve CSV"))
        add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün=f"Kesilen hayvan: {tur.split()[0]} [TÜİK revize seri]", Üretim=h, Üretim_birimi="baş", Güvenilirlik=_GH, Not=nt, **mk("horeca_ke", "CSV (kesilen hayvan sayısı)"))
    add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=y_, Ürün="Kırmızı et: toplam [TÜİK revize seri]", Üretim=top, Üretim_birimi="ton", Güvenilirlik=_GH,
        Not=nt + " Türlerin toplamı yuvarlama nedeniyle ±1 ton farklı olabilir (TÜİK notu).", **mk("horeca_ke", "Veri tablosu ve CSV"))
add("Üretim verim", TG, İlçe_veya_alt_bölge=TGI, Yıl=2025, Ürün="Tavuk eti [TÜİK, Kümes Hayvancılığı Üretimi]", Üretim=2797007, Üretim_birimi="ton", Güvenilirlik=_GH,
    Not="DİKKAT: 2025 değeri, 2026 değil. Kaynak: TÜİK Kümes Hayvancılığı Üretimi, Aralık 2025 bülteni (HORECA TREND aktarımı).", **mk("horeca_ke", "Metin"))
bulgu("horeca_ke", "Metin", "TÜİK verisi üzerinden tanımlayıcı analiz (HT Veri)", "Türkiye, 2016-2025", "Kırmızı et üretimi 2016'da 1.303.648 tondan 2023'te 2.384.047 tonla zirveye çıktı; 2024'te %11,7, 2025'te %10,5 azalarak 1.885.130 tona indi (2023'ün %20,9 altında). Dört türün tamamında 2025'te düşüş; sığır eti bir yılda 170.035 ton geriledi. Sığırda ortalama karkas ağırlığı 2025'te ~299 kg (2024: 292 kg), koyunda ~23 kg, keçide ~20 kg.", "ton; kg/baş", yil=2025, ur="Kırmızı et",
      sin="Karkas ağırlığı ve yüzde değişimler HORECA TREND hesabı (üretim/kesilen hayvan). Bülten fiyat, ithalat ve tüketim içermez; düşüşün nedeni bültende açıklanmıyor.", not_="DİKKAT: 2025 değeri, 2026 değil.")
'''
s=src.replace(MK,code+"\n"+MK)
ek="Bağımsız ikinci teyit: TÜİK Kırmızı Et Üretim İstatistikleri 2025 bülteninin serisi (HORECA TREND aktarımı) 2016-2024'te FAOSTAT ile birebir aynı; TÜİK yöntemi 2020'de değiştirip 2001-2019'u revize etti."
n=0
for k in ('"kirmizi_uretim_toplam_2018": KK + "SPB içi seçim','"kirmizi_uretim_toplam_2019": KZ + "SPB içi:'):
    i=s.index(k); j=s.index('",\n',i); s=s[:j]+" "+ek+s[j:]; n+=1
k='KARAR2[f"kirmizi_fao_{_t}_{_y}"] = KT + "'
i=s.index(k); j=s.index('"\n',i+len(k)); s=s[:j]+" "+ek+s[j:]; n+=1
open(p,'w',encoding='utf-8').write(s); print('blok + karar notu',n)
