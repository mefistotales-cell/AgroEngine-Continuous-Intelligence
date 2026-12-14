# Öğrenme sınavı 50 (learning-benchmark-50)

AgroEngine V7'nin önceki 60 araştırmadan gerçekten öğrenip öğrenmediğini ölçen 50 görevli sınav. Tarih: 13 Aralık 2026. Maliyet hesabı yapılmadı.

## Kısa sonuç

- **Ders kaydının (D01–D11) yeni konulardaki katkısı ölçülebilir değil ya da olumsuz.**
  - Yayın düzeyinde öğrenme açık (B) ve kapalı (A) gruplarının örneklemdeki konu dışı oranı aynı: %13,2.
  - Bulgu kesinliği iki grupta aynı: %66,7.
  - Bulgu duyarlılığı %33,3 → %16,7 düştü: D08 birim şartı doğru bulguları eledi.
- **Ders kaydından önceki öğrenmenin (kalite katmanı) katkısı büyük.**
  - Konu dışı oran %43,0 → %13,2 indi.
  - Bulgu kesinliği %24,0 → %66,7 çıktı.
  - Bu katman pilot-science-20 hatalarından sonra eklendi. Ancak K0, eski sistemin yaklaşık bir taklididir; o dönemin birebir kodu değildir.
- **Europe PMC düzeltmesi (D04) gerçek kazanç sağladı:** eski istemci tam metinde HTTP 406 alıyor, yeni istemci okuyor (tablo aşağıda).
- **Dersler yalnız bir betikte uygulanıyor.** Ortak modülün belgesi başka motorları da sayıyor ama bu motorlar modülü kullanmıyor. D06 "etkin" görünüyor ama kodda yok.
- 12 test edilebilir hipotez ve 9 yeni ders adayı üretildi. Hiçbiri kalıcılaştırılmadı.

| Ölçüt | K0 (ders öncesi kural) | A: öğrenme kapalı (K1) | B: öğrenme açık (K2) |
|---|---|---|---|
| İlgili sayılan yayın (709 aday) | 709 | 362 | 361 |
| Örneklemde konu dışı yayın oranı | %43,0 | %13,2 | %13,2 |
| Yayın duyarlılığı (ilgili yayını yakalama) | %100,0 | %73,3 | %73,3 |
| Bulgu cümlesi (tüm adaylar) | 311 | 47 | 23 |
| Bulgu kesinliği | %24,0 | %66,7 | %66,7 |
| Bulgu duyarlılığı | %100,0 | %33,3 | %16,7 |

| Europe PMC | A: eski istemci (Accept: json, 30 sn) | B: yeni istemci (D04: json+xml+pdf, 90 sn) |
|---|---|---|
| Arama (10 sınav sorgusu) | 8/10 başarılı, ort. 17,1 sn | 10/10 başarılı, ort. 10,1 sn |
| Tam metin (aynı PMC kimlikleri) | 0/12 okundu | 12/12 okundu, ort. 24,5 sn |
| Hatalar | {"erisilemedi: bağlantı: TimeoutError": 1, "erisilemedi: HTTP 406: kaynak isteği reddetti": 11} | {} |

## Dosyalar

| Dosya | İçerik |
|---|---|
| GOREV_SONUCLARI.md | 50 görevin her biri: durum (tamamlandı / kısmi / tamamlanamadı) ve kanıt |
| ARASTIRMALAR_21_30.md | C bölümü: 10 yeni bilimsel araştırma, bulgular DOI ile |
| OGRENME_ACIK_KAPALI_KARSILASTIRMA.json | A/B ölçümü, hedeflerin karşılanıp karşılanmadığı |
| OLCUM_K0_K1_K2.json | Ölçüm betiğinin ham çıktısı |
| HAFIZA_PERFORMANSI.md | A bölümü: önceki 60 araştırma, D01–D11 uygulama denetimi |
| BILIMSEL_DOGRULUK_DENETIMI.md | B bölümü: 11–20 |
| YANLIS_POZITIF_NEGATIF_ANALIZI.md | Kör örneklemde yanlış kararlar ve nedenleri |
| YENI_BILIMSEL_HIPOTEZLER.md | 12 hipotez (kanıtlanmamış) |
| BILGILER_ARASI_BAGLANTILAR.json | D bölümü: 31–39 bağlantıları |
| OGRENILEN_YENI_DERSLER.json | 9 ders adayı ve çakışma denetimi |
| MOTOR_PERFORMANSI.json | Süreler, aday sayıları, Europe PMC A/B |
| OGRENME_KANITLARI.md | Öğrenmenin lehine ve aleyhine kanıtlar |
| NIHAI_RAPOR.md | Nihai değerlendirme |
| etiket_orneklemi.json | Kör etiketler (özet metni yok) |

## Yeniden üretim

```
python3 scripts/ogrenme_sinavi50.py cek --onbellek DIZIN --paralel 3      # adaylar (özet depoya yazılmaz)
python3 scripts/ogrenme_sinavi50.py orneklem --onbellek DIZIN             # kör örneklem
python3 scripts/ogrenme_sinavi50.py olc --onbellek DIZIN --etiket DOSYA   # K0/K1/K2
```

Kurallar: ana ayarlar ve `config/arastirma_dersleri.json` değiştirilmedi; bilgi hazinesine yazılmadı; yayın yapılmadı; ücretli servis kullanılmadı.
Bu dal, öğrenme kayıtlarını içeren `ai/claude/ders-olcumu` dalının üstüne kuruldu (o dal değiştirilmedi).

## Kanıt dosyaları (kanit/)

Ara çözümleme çıktıları: epmc_ab.json (Europe PMC A/B), ders_dogrula.json (D01–D11 uygulanıyor mu), fark.json (A/B karar farkları), deneysel.json (ders adaylarının izole ölçümü), ayrim.json (sınav / ders geliştirme DOI ayrımı). Özet metni yok.
