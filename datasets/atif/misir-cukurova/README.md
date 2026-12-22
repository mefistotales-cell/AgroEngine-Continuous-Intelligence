# Çukurova'da mısır: üretim, su dengesi ve kaynak doğrulama

Sürüm 0.1.0, 22 Aralık 2026. **Durum: taslak.** DOI, yazar adları, uzman onayı ve paket lisansı yok; bu hâliyle kaynak gösterilmemelidir.

## Ne sorusuna cevap arıyor?

Çukurova'da (Adana, Mersin, Osmaniye, Hatay) mısır verimi neden artmıyor, su bunda ne kadar pay sahibi?

## Tablolar

| Dosya | İçerik | Satır |
|---|---|---|
| `uretim.csv` | 4 il, 2004-2025, dane / silaj / hasıl mısır: ekilen alan, hasat alanı, üretim, verim | 225 |
| `su_dengesi.csv` | 4 il, 2015-2025, nisan-eylül aylık yağış ve referans buharlaşma (ET0), tarım alanı ağırlıklı | 264 |
| `capraz_dogrulama.csv` | Türkiye geneli mısır alanı, üretimi ve verimi, 2001-2025: kaynaklar uyuşuyor mu, uyuşmuyorsa olası nedeni | 75 |

Boş hücre "kaynakta değer yok" demektir, sıfır değildir. Sütunlar, kaynaklar ve SHA-256 özetleri `datapackage.json` içindedir.

## İlk gözlemler

Tablolardan hesaplandı; nedeni göstermez.

- Dört ilin toplam dane verimi (üretim / hasat alanı) 2004'te 684, 2013'te 1.053, 2025'te 1.106 kg/da. Artışın çoğu 2013'ten önce oldu; sonraki 12 yılda verim 1.020-1.122 kg/da arasında kaldı.
- 2015-2025 ortalamasında nisan-eylül yağışı illere göre 113-236 mm, ET0 911-1.093 mm. Yaz üretimi sulamaya bağlıdır.
- Türkiye genelindeki 75 karşılaştırmanın 16'sı doğrulandı, 56'sı çelişkili, 3'ü tanım farkı nedeniyle karşılaştırılamaz.

## Yöntem

1. **Değer değiştirilmez.** TÜİK değerleri aynen alınır. `verim_hesap_kg_da` = üretim × 1000 / hasat alanı; `verim_tutarli` bunun TÜİK verimiyle yuvarlama payı içinde uyuştuğunu gösterir.
2. **Köken ayrılır.** FAO, Türkiye verisini TÜİK'ten alır; ikisinin uyuşması doğrulama sayılmaz. "Doğrulandı" için farklı kökenden iki değer tolerans içinde uyuşmalıdır (USDA tahmininde %5).
3. **Çelişki gizlenmez.** Uyuşmayan değerler ve sapma `aciklama` sütunundadır. `neden` sütunu kuralla üretilmiş olasılıktır, kanıt değildir.
4. **Su dengesi.** Yağış CHIRPS v3.0, ET0 AgERA5 (FAO-56 Penman-Monteith). Aylık il değerleri ekili alana göre ağırlıklıdır.

## Sınırlar

- `et0_eksi_yagis_mm` mısırın su ihtiyacı **değildir**: bitki katsayısı, ekim tarihi, toprak suyu ve sulama kaybı hesaba katılmadı.
- ET0 model ürünüdür, tarla ölçümü değildir. Kullanılan sulama suyu miktarı bu sette yoktur; su kaybı bu veriyle ölçülemez.
- TÜİK birinci ve ikinci ürün mısırı ayırmaz; il ortalaması tarla farklarını gizler.
- Çapraz doğrulama Türkiye genelidir. İl değerlerini doğrulayan ikinci bağımsız kaynak yok.
- TAGEM-DSİ bitki su tüketimi rehberi, yeniden yayımlama koşulu doğrulanana kadar sete alınmadı.

## Düzeltme

Yanlış bulunan değer sessizce değiştirilmez: yeni sürüm çıkar, eski sürüm erişilebilir kalır, fark bu belgeye yazılır.

## Yayımlanmadan önce

- [ ] Yazar adları ve bir ziraat mühendisinin onayı
- [ ] Paket lisansı (öneri: CC BY 4.0) ve USDA kullanım koşulunun yeniden okunması
- [ ] DOI (Zenodo; hesabı editör açar)
