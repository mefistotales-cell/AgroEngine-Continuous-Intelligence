# Docling belge işleme kalitesi (sınav görevleri 31–40)

## Düzen

**Belgeler:** 9 açık erişimli tarım makalesi PDF'i. Hepsi DergiPark dergilerinden, 9–15 sayfa. Editör daha önce yüklemişti; yeniden indirilmedi. DOI önekleri:

- 10.17097 (2 makale)
- 10.33462 (2)
- 10.29278
- 10.37908
- 10.30910
- 10.25308
- 10.55507

**Yöntemler:**

| Yöntem | Kod yolu | Ayar |
|---|---|---|
| Docling 2.157.0 | `app.comparison.science_fulltext.convert` → `blocks_from_docling` | OCR kapalı; `app.pdf_tables.converter` |
| pdfplumber (Docling yokken kullanılan yedek) | `app.tob_belge.pdfplumber_cozumle` | — |

**Ortam:** 4 CPU, 16 GB. Ölçüm, sınavın 3 çekim süreciyle aynı anda yapıldı; süreler üst sınır kabul edilmeli.

**Tablo referansı:** Metindeki "Table/Tablo/Çizelge N." başlıkları düzenli ifadeyle sayıldı (56 başlık). Referans elle doğrulanmadı.

**Belgeler ve tablolar depoya yazılmadı.** Ham ölçüm `scratchpad`'te.

## Sonuçlar

| Ölçüt (9 belge) | Docling | pdfplumber |
|---|---|---|
| Başarılı dönüşüm | 9 / 9 | 9 / 9 |
| Ortalama süre | 54,8 sn (22–89) | 2,2 sn |
| Toplam CPU | 770 sn | 20 sn |
| Tepe bellek (RSS) | 1.849–2.053 MB | 101–174 MB |
| Tablo sayısı mutlak hatası (56 başlığa göre) | **7** | 57 |
| Tablo sayısı birebir / ±1 içinde | 4 / 8 belge | 0 / 2 belge |
| Sayısal hücre | 2.514 | 1.139 |
| Başlık bloğu | 162 | 58 |
| Ortalama standart bölüm (7 bölümden) | 5,78 | 5,11 |
| Sayfa numarası taşıyan blok | %100 | %100 |
| Gövde metninde birimli ifade | 322 | 407 |

Belge düzeyinde tablo sayısı (referans / pdfplumber / Docling):

| Belge (DOI öneki) | Referans | pdfplumber | Docling |
|---|---|---|---|
| agricultureatauni-1 | 4 | 12 | 7 |
| agricultureatauni-2 | 7 | 3 | 8 |
| jotaf-1 | 1 | 7 | 1 |
| jotaf-2 | 10 | 11 | 11 |
| azd | 9 | 1 | 9 |
| mkutbd | 10 | 9 | 10 |
| turkjans | 5 | 0 | 6 |
| aduziraat | 7 | 1 | 8 |
| gopzfd | 3 | 21 | 3 |

**Yorum:**

- Docling tabloları belirgin biçimde daha doğru buluyor.
- pdfplumber iki belgede tabloların çoğunu kaçırdı, bir belgede 21 tablo uydurdu.
- Docling'in bedeli zaman ve bellek: belge başına yaklaşık 25 kat süre, 12 kat bellek.
- Sunucu 4 GB bellekli ve Docling servisinin bellek sınırı 2 GB. Burada ölçülen tepe (2.053 MB) bu sınıra çok yakın; sunucunun kendi ölçtüğü tepe 2.368 MB. **Docling sunucuda yalnız sıralı ve tek belge çalışmalı** (`tob_belge` zaten böyle çalışıyor). Paralel çalıştırma güvenli değil.

## "Birim yok" doğrulama nedeninin kök nedeni (görev 35, 37, 38)

**Sunucu:** 4.094 kayıt doğrulama bekliyor (14.12 04:22). Nedenleri:

| Neden | Kayıt |
|---|---|
| Birim yok | 3.228 (%78,8) |
| Satır etiketi yok | 834 |
| Tabloda sayısal hücre yok | 26 |
| Tablo okunamadı | 6 |

Kayıt düzeyinde sınıflama yapılamadı; sunucu veritabanına bu ortamdan erişim yok.

**Yerel deneme:** Aynı kural (`tob_belge.sayisal_kayitlar`) Docling tablolarına uygulandı. 1.642 sayısal kaydın 716'sı "birim yok" oldu. Alt nedenler (sezgisel sınıflama, elle doğrulanmadı):

| Alt neden | Kayıt | Açıklama |
|---|---|---|
| Birim tabloda bulunamadı | 506 | Birim büyük olasılıkla tablo başlığında (caption) ya da metinde |
| Yıl sütunu | 117 | Değerin birimi başlıkta ya da hiç yok |
| İstatistik sütunu | 67 | Mean, CV, Std. — gerçekten birimsiz |
| Alt başlık satırında | 26 | — |

**Sonuç:**

- "Birim yok" kuyruğunun büyük kısmı ayrıştırma hatası değil, kuralın yapısından kaynaklanıyor.
- `BIRIM_BASLIK` yalnız sütun başlığına ve satır etiketine bakıyor. Docling'in verdiği tablo başlığını (caption) aramaya katmıyor.
- İstatistik ve yıl sütunlarını da doğrulamaya gönderiyor.

**Öneri (uygulanmadı, `ONCELIKLI_GELISTIRME_PLANI.md`):**

1. Tablo başlığını birim aramasına ekle.
2. İstatistik sütunlarını "birimsiz geçerli" olarak işaretle.

Her ikisi de etiketli örneklemle ölçülerek yapılmalı. Kayıtların değer–birim doğruluğu elle denetlenmedi.

## Ölçülemeyenler

- **Şekil ve grafikten veri çıkarma (36):** Hatta böyle bir yetenek yok. `blocks_from_docling` yalnız metin ve tablo alıyor. Yeni motor eklenmedi.
- **Çok sütunlu okuma sırasının cümle düzeyinde doğruluğu (32):** Etiketli örnek yok.
