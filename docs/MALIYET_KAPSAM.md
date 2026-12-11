# 81 il × ürün maliyet kapsam matrisi (11 Aralık 2026)

V2 talimatı §5, kabul ölçütü 4. Matris yeni bir motor değildir. Her hücre mevcut maliyet motorunun (`app.agroengine_hesap.calculate`) sonucudur; üretim durumu mevcut pazar matrisinden (`datasets/pazar/il_urun_pazar_matrisi.csv`, TÜİK MEDAS) okunur. Çıktı "AgroEngine hesabı (resmî değil, türetilmiş, iç analiz)" etiketlidir: il kapsam sayımına ve siteye bağlanmaz (testle denetlenir).

```
python scripts/maliyet_kapsam.py   # datasets/maliyet/il_urun_maliyet_kapsami.csv ve il_urun_maliyet_ozeti.json
```

## Hücre sınıfları

| Sınıf | Anlamı |
|---|---|
| `tam` | yedi bileşenin hepsi kaynaklı fiyat × kaynaklı miktarla hesaplandı |
| `kismi` | en az bir bileşen hesaplandı; kısmi aralık verilir, toplam verilmez |
| `hesap_yok` | miktar kaynağı var ama hiçbir bileşen eşleşmedi (fiyat yok, dönem farkı, bölge) |
| `miktar_kaynagi_yok` | bu il-ürün için kaynaklı kullanım miktarı hiç yok |
| `uygulanmaz_hayvansal` | sığır, süt, koyun, keçi, kanatlı, bal: bitkisel yedi bileşen tanımlı değil (süt ekonomisi B prototipinde ayrı ele alınır) |
| `katalogda_yok` | TÜİK'te üretimi olan ama AgroEngine'in 23 ürünlük kataloğunda olmayan ürün (ör. fındık, çay, nohut); maliyet hesaplanmaz |

Bileşen sütunlarında (`b_gübre` … `b_kira`) değer ya `var` ya da neden sınıfıdır: `miktar_yok`, `fiyat_yok`, `bolge_fiyati_yok`, `donem_farki`, `miktar_donemi_yok`, `birim_uyusmuyor`, `miktar_kaynaksiz`, `miktar_gecersiz`, `diger`. Eksik kalem hiçbir zaman sıfır yazılmaz.

Üretim durumu:
- Pazar matrisinde kaydı olmayan ürün `tuik_kaydi_yok` olarak yazılır, sıfır üretim sayılmaz.
- Turunçgil (AGROVOC c_1641) TÜİK'te alt ürünleriyle (portakal, mandarin, limon, greyfurt) yayımlandığı için üretim durumu bunlardan okunur. Değerleri toplanmaz.

## Sonuç (#293 il ücretleriyle, ölçülen)

| Ölçü | Değer |
|---|---|
| Hücre | 2.916 (81 il × 36 ürün) |
| Katalogdaki ürünlerden TÜİK'te üretimi olan hücre | 834 |
| Bunlardan `tam` | **0** |
| `kismi` | 13 |
| `hesap_yok` | 3 (Adana yer fıstığı, Mersin turunçgil, Kahramanmaraş buğday) |
| `miktar_kaynagi_yok` | 818 |
| En az bir bileşeni hesaplanan il | 10 (Adana, Aydın, Çanakkale, Diyarbakır, Edirne, Hatay, İzmir, Karaman, Konya, Yozgat) |
| En çok bileşen | Edirne buğday ve Çanakkale çeltik 5/7; Adana pamuk ve Yozgat buğday 4/7 |

Ana engel fiyat değil, **kaynaklı kullanım miktarının olmaması**. Üretimi olan 834 hücrenin 818'inde hiçbir bileşen için kaynaklı miktar yok.

## Bulunan ve düzeltilen hata

Hatay'daki kira kaydı (`zmo-hatay-2019-pamuk:21`, 300 TL/da) pamuk maliyet tablosundan geliyor, ama ürün alanı boştu. Bu yüzden Hatay'ın bütün ürünlerine (avokado, muz, turunçgil, zeytin…) uygulanıyordu. İlk matriste 16 yapay "kısmi" hücre bu kayıttan doğdu.

Aynı türdeki Kadirli pamuk kiraları gibi bu kayıt da artık `crop: pamuk` ile sınırlı; değeri değişmedi. Kira kayıtlarında ürün alanı testle zorunlu hâle getirildi. Bu değişiklikten sonra `kismi` sayısı 29'dan 13'e indi.
