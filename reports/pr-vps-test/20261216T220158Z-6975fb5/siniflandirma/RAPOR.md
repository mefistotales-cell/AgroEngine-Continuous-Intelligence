# Ortak sınıflandırma — test koşusu 20261216T220158Z-6975fb5

Üretim verisine yazılmadı. Kaynak veritabanı yalnız okundu. publish_enabled: false.

## Sayım

- Giren: 201214; işlenen: 201214; atlanan: 0; tutar: True
- Kapsam dışı (operasyonel/kod): 114755; araştırma kapsamı: 86459
- Eski: sınıflanamadı 150327, sınıflanmış 50887
- Yeni durum: {"kapsam_disi": 114755, "atandi": 65276, "inceleme": 21183}
- Araştırma kapsamında atama oranı: 0.755
- Eski 'siniflanamadi' kayıtların yeni durumu: {"kapsam_disi": 114755, "inceleme": 1179, "atandi": 34393}
- Eskiden sınıflanmış olup motoru değişen: 2214
- Çoklu kategori: 47173; çoklu motor: 33783

## Payload bütünlüğü

- Sonuç: basarili; payload kaybı 0; JSON hatası 0
- {"aciklama:kaynakta_bos": 58282, "aciklama:kaynakta_yok": 139559, "aciklama:korundu": 3373, "aciklama:onceki_hata_kaybi": 2638, "baslik:kaynakta_yok": 140410, "baslik:korundu": 60804, "baslik:onceki_hata_kaybi": 12815, "icerik:kaynakta_yok": 201214, "kayit": 201214, "kaynak:kaynakta_bos": 170502, "kaynak:korundu": 30712, "payload:json_metni": 76605, "payload:payload_yok": 124609, "url:kaynakta_yok": 172857, "url:korundu": 28357, "url:onceki_hata_kaybi": 12815}
- Mutabakat: {"girdi": 201214, "islenen": 201214, "atlanan": 0, "farkli_anahtar": 192444, "yinelenen_anahtar": 8770, "test_db_bu_kosuda_yazilan_anahtar": 192444, "icerik_tekrari": 173299}

## Okuma mutabakatı (tablo bazında)

Bir kayıtta birden fazla neden kodu olabilir; neden sayılarının toplamı kayıt sayısını aşabilir.

- livestock_identity: {"fiziksel_satir": 30460, "gecerli_json": 0, "json_yok": 30460, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 30460, "siniflandirilan": 0, "kapsam_disi": 30460, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 30460, "payload_kaybi": 0, "tutar": true}
- livestock_records: {"fiziksel_satir": 30460, "gecerli_json": 30460, "json_yok": 0, "basligi_bulunan": 0, "ozeti_bulunan": 1319, "icerigi_bulunan": 0, "okumasi_tamamlanan": 30460, "siniflandirilan": 30460, "kapsam_disi": 0, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 30460, "payload_kaybi": 0, "neden:baslik_yok": 30460, "neden:icerik_yok": 30460, "neden:kaynak_yok": 30460, "neden:ozet_yok": 29141, "tutar": true}
- livestock_versions: {"fiziksel_satir": 30460, "gecerli_json": 30460, "json_yok": 0, "basligi_bulunan": 0, "ozeti_bulunan": 1319, "icerigi_bulunan": 0, "okumasi_tamamlanan": 30460, "siniflandirilan": 0, "kapsam_disi": 30460, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 30460, "payload_kaybi": 0, "tutar": true}
- server_source_status: {"fiziksel_satir": 27768, "gecerli_json": 0, "json_yok": 27768, "basligi_bulunan": 27768, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 27768, "siniflandirilan": 0, "kapsam_disi": 27768, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "tutar": true}
- knowledge_entries: {"fiziksel_satir": 20958, "gecerli_json": 0, "json_yok": 20958, "basligi_bulunan": 14935, "ozeti_bulunan": 57, "icerigi_bulunan": 0, "okumasi_tamamlanan": 20958, "siniflandirilan": 10917, "kapsam_disi": 0, "siniflandirilamayan": 10041, "inceleme_kuyrugu": 10041, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "neden:icerik_yok": 20958, "neden:ozet_yok": 20901, "neden:kaynak_yok": 398, "neden:baslik_yok": 6023, "neden:dusuk_guven": 4234, "neden:sinif_kurali_yok": 5807, "tutar": true}
- intake_sightings: {"fiziksel_satir": 20284, "gecerli_json": 0, "json_yok": 20284, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 20284, "siniflandirilan": 0, "kapsam_disi": 20284, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 7914, "benzersiz_haber": 12370, "payload_kaybi": 0, "neden:tekrar_surumu": 7914, "tutar": true}
- open_data_records: {"fiziksel_satir": 13996, "gecerli_json": 0, "json_yok": 13996, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 13996, "siniflandirilan": 13996, "kapsam_disi": 0, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "neden:baslik_yok": 13996, "neden:icerik_yok": 13996, "neden:ozet_yok": 13996, "tutar": true}
- intake_versions: {"fiziksel_satir": 12815, "gecerli_json": 12815, "json_yok": 0, "basligi_bulunan": 12815, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 12815, "siniflandirilan": 2852, "kapsam_disi": 0, "siniflandirilamayan": 9963, "inceleme_kuyrugu": 9963, "tekrar_surumu": 445, "benzersiz_haber": 12370, "payload_kaybi": 0, "neden:icerik_yok": 12815, "neden:ozet_yok": 12815, "neden:dusuk_guven": 7980, "neden:sinif_kurali_yok": 1983, "neden:tekrar_surumu": 445, "tutar": true}
- indicator_observations: {"fiziksel_satir": 2716, "gecerli_json": 2716, "json_yok": 0, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 2716, "siniflandirilan": 2716, "kapsam_disi": 0, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 2716, "payload_kaybi": 0, "neden:baslik_yok": 2716, "neden:icerik_yok": 2716, "neden:ozet_yok": 2716, "tutar": true}
- kaynak_ortam_basari: {"fiziksel_satir": 2715, "gecerli_json": 0, "json_yok": 2715, "basligi_bulunan": 2715, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 2715, "siniflandirilan": 0, "kapsam_disi": 2715, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "tutar": true}
- cost_observations: {"fiziksel_satir": 2565, "gecerli_json": 0, "json_yok": 2565, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 2565, "siniflandirilan": 2565, "kapsam_disi": 0, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "neden:baslik_yok": 2565, "neden:icerik_yok": 2565, "neden:ozet_yok": 2565, "tutar": true}
- model_usage: {"fiziksel_satir": 1012, "gecerli_json": 0, "json_yok": 1012, "basligi_bulunan": 0, "ozeti_bulunan": 0, "icerigi_bulunan": 0, "okumasi_tamamlanan": 1012, "siniflandirilan": 0, "kapsam_disi": 1012, "siniflandirilamayan": 0, "inceleme_kuyrugu": 0, "tekrar_surumu": 0, "benzersiz_haber": 0, "payload_kaybi": 0, "tutar": true}

- Sürüm: {"surumlu_haber": 3861, "tekrar_surumu": 8359, "benzersiz_haber": 119345, "benzer_baslik_farkli_kimlik": 434, "not": "Benzer başlıklı farklı kimlikler birleştirilmedi; yalnız sayıldı."}

## Eksik haritası

- {"kategori": 81, "bos_kategori": 0, "zayif_kategori": 3, "motor_kaydi_olmayan": [], "konusuz_atanan": 6783, "inceleme_ve_siniflanamadi": 21183}
- A Bitkisel üretim: {"kategori": 19, "bos": 0, "zayif": 0, "kayit": 34148}
- B Hayvancılık: {"kategori": 13, "bos": 0, "zayif": 0, "kayit": 71863}
- C Tarımsal ekonomi ve finans: {"kategori": 10, "bos": 0, "zayif": 2, "kayit": 40256}
- D Gıda ve sanayi: {"kategori": 6, "bos": 0, "zayif": 0, "kayit": 528}
- E İklim, su ve çevre: {"kategori": 10, "bos": 0, "zayif": 0, "kayit": 7052}
- F Teknoloji ve dijital tarım: {"kategori": 8, "bos": 0, "zayif": 1, "kayit": 1118}
- G Tarım politikası ve kurumlar: {"kategori": 6, "bos": 0, "zayif": 0, "kayit": 29292}
- H Bölgesel ve küresel araştırmalar: {"kategori": 9, "bos": 0, "zayif": 0, "kayit": 11286}
- Boş kategoriler: yok
- Zayıf kategoriler (<10 kayıt): {"kooperatif (Kooperatif ve üretici örgütleri)": 6, "erken_uyari (Erken uyarı sistemleri)": 7, "istihdam (Tarımsal istihdam)": 9}
- Sözlükte olmayan sık terimler (öneri): 

## Doğruluk

- olculmedi — Bağımsız etiketli örneklem gelmeden doğruluk, yanlış sınıflandırma, precision/recall/F1 yazılmaz.

## Yapay zekâ

- butce: 0
- cagri: 0
- basarili: 0
- hata: 0
- zaman_asimi: 0
- kota: 0
- api_hatasi: 0
- gecersiz_yanit: 0
- onbellek_isabet: 0
- tekillestirilen: 1851
- devre_kesici: 0
- son_tarihte_birakilan: 0
- bekleyen_is: 22796
- basari_orani: olculmedi
- hata_orani: olculmedi
- sure_ms_ort: olculmedi
- sure_ms_p95: olculmedi
- maliyet_usd: olculmedi
- maliyet_notu: Sağlayıcı fiyatı bu hizmette ölçülmez; token sayısı karakter/4 tahminidir. Harcama sınırı app.model_router (ZERO_SPEND, günlük kota) ile uygulanır.

## Süre

- {"kural": 417.201, "ai": 83.663, "toplam": 518.083}; kayıt başı kural süresi 2.073 ms

## Atlananlar

yok, 0

## Geri alma

Bu koşu yalnız test veritabanına yazar; geri alma için koşu dizini kullanılmaz bırakılır. Üretim tablosu (hazine_indeks) değişmedi.
