# Ham veri hazinesi — teslimat alanı
Durum: yalnız arşivleme; işleme ve birleştirme yasak.
11 Aralık 2026. Mevcut config/bilgi_hazinesi_eksikleri.json esas alınır.
## USDA teslimat envanteri
Kullanıcının bildirdiği paketler; dosya baytları henüz GitHub'a aktarılmadı, SHA ve lisans doğrulaması bekliyor.
- Foundation Foods: 2019-04-02, 2019-12-17, 2020-04-29, 2020-10-30, 2021-04-28, 2021-10-28, 2022-04-28, 2022-10-28, 2023-04-20, 2023-10-26, 2024-04-18, 2025-04-24, 2025-12-18, 2026-04-30.
- Survey Foods: 2019-04-02, 2020-03-31, 2020-10-30, 2022-10-28, 2024-10-31.
- Branded Foods: 2023-10-26, 2024-10-31, 2025-04-24, 2025-12-18, 2026-04-30.
- BFPD_csv_07132018.zip.
Kaynak: https://fdc.nal.usda.gov/download-datasets/
Aynı tarihli tekrar yüklemeler SHA doğrulanmadan özdeş kabul edilmez.
Lisans (11 Aralık 2026 doğrulandı, https://fdc.nal.usda.gov/api-guide/ "Licensing"): FoodData Central verileri kamu malıdır, CC0 1.0 Universal; izin gerekmez, kaynak olarak FoodData Central gösterilmesi istenir. Önerilen atıf: U.S. Department of Agriculture, Agricultural Research Service. FoodData Central, <yıl>. fdc.nal.usda.gov. Bu nedenle kamuya açık GitHub Release'te saklanabilir.
Depolama: GitHub Release `veri-usda-fdc` (henüz oluşturulmadı). Release ek sınırı dosya başına 2 GiB'tır.
Resmî indirme sayfasında 11 Aralık 2026 itibarıyla 156 ZIP bağlantısı var (FDC paketleri, Supporting Data, Access, SR Legacy ve eski SR11–SR28 arşivleri).
Bildirilen listeye göre eksik sürümler (resmî sayfayla karşılaştırma):
- Foundation: 2024-10-31, 2026-10-29.
- Survey (FNDDS): 2021-10-28.
- Branded: 2019-04-02, 2019-12-17, 2020-04-29, 2020-10-30, 2021-04-28, 2021-10-28, 2022-04-28, 2022-10-28, 2023-04-20, 2024-04-18, 2026-10-29.
- Bildirilmeyen paket aileleri: SR Legacy (2018-04 csv/json), Supporting Data (2019–2022), Full Download (csv 2019-04-02…2026-10-29), BFPD_db_07132018, eski SR11–SR28 arşivleri.

### Resmî dosya envanteri (USDA sunucusundan indirildi, 11 Aralık 2026)
156 ZIP indirildi, SHA-256 hesaplandı, `unzip -t` ile bütünlük sınandı (içerik açılmadı, dönüştürülmedi), bayt sayısı sunucunun Content-Length değeriyle karşılaştırıldı, sonra yerel kopya silindi. Sonuç: 156/156 doğrulandı, 14 062 236 943 bayt, aynı SHA-256'ya sahip mükerrer dosya yok.
Depolama: editörün açtığı Release "USDA FoodData Central" (11 Aralık 2026 taslak, id 478404625; yayımlanırken etiket `veri-usda-fdc` verilecek). Bu oturum Release oluşturamıyor (HTTP 403); ekler editör tarafından yüklenir. Yüklenen her ek bu tablodaki SHA-256 ile karşılaştırılır; eşleşmeyen ek kabul edilmez.
Kaynak URL: https://fdc.nal.usda.gov/fdc-datasets/<dosya adı> (2019-04-02 adlarındaki boşluk `%20`). Sürüm/tarih: dosya adındaki tarih; Last-Modified sunucu başlığı.

| Dosya | Bayt | Last-Modified | SHA-256 | Lisans | Depolama | Durum |
|---|---|---|---|---|---|---|
| BFPD_csv_07132018.zip | 40143588 | Thu, 20 Apr 2023 20:44:47 GMT | `94b93019b43b73ddaf9042df2cf9421be801e047e06b0077b82be549564b4602` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| BFPD_db_07132018.zip | 82990535 | Thu, 20 Apr 2023 20:28:40 GMT | `399838da27ce2fd3912bb9475cd1ea7c7b24d59ea6d77d71103d341f2f2ad831` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_ 2019-04-02.zip | 212115 | Thu, 04 Nov 2021 14:28:15 GMT | `67c9abfdd8634fcec058c78154c31627c3c6b21e42ddd9d8cb2dc0805ae3d8de` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2019-12-17.zip | 210498 | Thu, 04 Nov 2021 14:28:15 GMT | `9c975980d54f0665517838374f31d0925ed7171907c1dd3b8eabad8bb09633df` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2020-04-29.zip | 1832984 | Thu, 04 Nov 2021 14:28:15 GMT | `10a10b92099e029b38388334054f4074c2f5f626e78ea2f6579ca067221cf88f` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2020-10-30.zip | 1072266 | Thu, 04 Nov 2021 14:28:15 GMT | `b43c074bc330a83ed9882400a2e0d8aefbf5648a8cef455489de90478870900b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2021-04-28.zip | 1075178 | Thu, 04 Nov 2021 14:28:15 GMT | `d672eb96b719fa3d3d27c0d044e1f1e7c50f144b2de2ac5da5db2275430ad698` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2021-10-28.zip | 1075638 | Thu, 04 Nov 2021 14:28:15 GMT | `a3b41e024a0ab7cd48691dbd6b6dfccca86258ca037a24436224f957396088d8` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2022-04-28.zip | 1077432 | Thu, 28 Apr 2022 12:31:50 GMT | `4077e1c5531c779195e9caad683f568d2d560be4edf5d806be5d56fa4ff70a4b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_Supporting_Data_csv_2022-10-28.zip | 952346 | Thu, 27 Oct 2022 16:35:00 GMT | `03f5cb6d5ec76fc5285b5af5a5d6beebe73569f0085e59f1d8c2009aae27761d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_ 2019-04-02.zip | 105844499 | Thu, 04 Nov 2021 14:28:17 GMT | `9f008598b9d0c57e85dbf73b4cdc0580e4d45c346f790d09d561f76b32f3cc8b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_2019-12-17.zip | 119681846 | Thu, 04 Nov 2021 14:28:19 GMT | `f3f2fdaf78de2a3e7195b5379f117359d7311ff2bcf987e849322d5b1f653bb7` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_2020-04-29.zip | 151226965 | Thu, 04 Nov 2021 14:28:22 GMT | `ba86e3256d925603357d8e456c1a968ed368e131653fb49a2217416c361e7ffc` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_2020-10-30.zip | 269109335 | Thu, 04 Nov 2021 14:28:26 GMT | `b04b8fd9072c1aace919069f83c2950bbfa424ae1bcd8343e094386942c57104` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_2021-04-28.zip | 160603552 | Thu, 04 Nov 2021 14:28:28 GMT | `9791b784bc1cf988548bdfd00098a5e02f8e3f687d0a154229fd776f053cf51b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_access_2021-10-28.zip | 191274561 | Thu, 04 Nov 2021 14:28:31 GMT | `4262cbad69281bf467c2b356170e5c1247bc698bed1a97008c81db329caebe6c` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_ 2019-04-02.zip | 52107552 | Thu, 04 Nov 2021 14:28:32 GMT | `f3a1478cd3fa680be02f2443af3da625888a5cebd406e4c04dcf0e8c19e68959` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2019-12-17.zip | 68015056 | Thu, 04 Nov 2021 14:28:33 GMT | `4bcf9ddaf3cedbcb95f44b9c2ac1d7ca0b9b9548cd22da3f0f665edddf4638fb` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2020-04-29.zip | 69513698 | Thu, 27 Oct 2022 16:36:00 GMT | `90daef769fc68fcee458bb652f41969682c6a812c9ddd8cbb869bb98788d92a8` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2020-10-30.zip | 95452508 | Thu, 27 Oct 2022 16:36:00 GMT | `ac9110e38532d8396b1ed893a270351bd2cdea69d62a66efa481e69e14ceb62c` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2021-04-28.zip | 220672559 | Thu, 27 Oct 2022 16:37:00 GMT | `097d4e988edf747b2badbfdd7023694e6c8c42c513115dddc930fb526c75e43f` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2021-10-28.zip | 313765552 | Thu, 27 Oct 2022 16:37:00 GMT | `b6235c6299728d3086748f0046723c0177df5d117a06fe34bb6ec12bef82198b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2022-04-28.zip | 328992290 | Thu, 27 Oct 2022 16:38:00 GMT | `d6548453ae5cffa5777f3639c95dc7d2d1b0856203d620a5315084d75b7d177d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2022-10-28.zip | 342202760 | Mon, 12 Dec 2022 16:18:30 GMT | `93a46a610efae2c122465802b89f8fc7d0461fc071768bf6cb367c9442a6cc7e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2023-04-20.zip | 394760761 | Thu, 20 Apr 2023 20:44:48 GMT | `43fab3a5105186c5fe70038b1d24433abc172eeb8616c6f247049fb17abae143` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2023-10-26.zip | 460201877 | Wed, 25 Oct 2023 21:43:28 GMT | `63473f26b99c9fc7d4bac21ac1b8c67f6826da813935f57dca8c06acea05dafb` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2024-04-18.zip | 434314005 | Wed, 17 Apr 2024 23:03:31 GMT | `2dec2f94e1ae58b31493166db83b2ce048453e08e9d55d26829ede845559f78f` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2024-10-31.zip | 440761205 | Thu, 23 Jan 2025 00:01:35 GMT | `edd4fc7de759bae1a349d699c6be287aee51ca2d3ff09499420dbaf364dfb7d0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2025-04-24.zip | 442786442 | Wed, 23 Apr 2025 19:12:28 GMT | `a870f303ac28d837d516c6f3a7a98dce19b52279ca45ca6143c0c2e01bf51de1` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2025-12-18.zip | 447249518 | Wed, 21 Jan 2026 22:37:11 GMT | `6fa0d2f0ba94b059a7f45089ad03835b44ce4cc8369be0efcbe16672b8563d58` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2026-04-30.zip | 448767220 | Wed, 29 Apr 2026 22:59:39 GMT | `26050a5d03197469813754743a21ee0fad4ccf22b6aac2a995846a987719fc49` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_csv_2026-10-29.zip | 451954262 | Thu, 19 Nov 2026 14:27:05 GMT | `17f1e52ea91854d8c6c266487597bf1dd6ce63441bfe27c9e61f64e2768440c7` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2021-10-28.zip | 162493464 | Tue, 09 Nov 2021 01:47:22 GMT | `54502244e0373477f0e80911f8fe4ec801764f87cb6cafb81c64eec966650c15` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2022-04-28.zip | 167202939 | Thu, 28 Apr 2022 12:31:49 GMT | `98f53d9ee345013d2486ae7f1c1cfc4991edcbf3892304a77abb22ebcece8a63` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2022-10-28.zip | 167909127 | Thu, 27 Oct 2022 16:34:00 GMT | `b2998b22e6584c98fad37c26b047de358c663a5d903c0402ca53c09226b97481` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2023-04-20.zip | 184534839 | Thu, 20 Apr 2023 20:28:40 GMT | `c024ad96e30ea0c817377e6f1b1d5c42e603c5b6cc7e560b2aedd39215946c6b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2023-10-26.zip | 202128446 | Wed, 25 Oct 2023 21:38:50 GMT | `9056973b8327618fd5e89c40f7e9ae5a7cad13df76bd6d2f09ffd9cd19528cac` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2024-04-18.zip | 202504048 | Wed, 17 Apr 2024 23:03:33 GMT | `2552b75dfc5734b1c74bed1d9ccb3d491ebaff4c5113ceb092190d72bb22e6ed` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2024-10-31.zip | 203875702 | Thu, 23 Jan 2025 00:01:37 GMT | `1f25a02101e1f318d0cf7b184481467bf727817a561462b272e12c5d14424f17` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2025-04-24.zip | 203489469 | Wed, 23 Apr 2025 19:12:28 GMT | `e69331064b866eafb94da967631d441201b372da979f5d3fce2d3a7c1aa86c84` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2025-12-18.zip | 204220720 | Wed, 21 Jan 2026 22:37:13 GMT | `97b553c84046dee0f666b17260d995ec994b0544f52d20bb239d2c73ece3a1d6` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2026-04-30.zip | 204270542 | Wed, 29 Apr 2026 22:59:40 GMT | `57b0f122e61cf2840f03c11e9520275d0d2018dc036e16273fcd3cd370db2256` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_branded_food_json_2026-10-29.zip | 195941393 | Wed, 28 Oct 2026 18:48:18 GMT | `149e0bce3477e90953d90b65b1af69b16407bfadc86926a9f4e16ba7dc227f4e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_ 2019-04-02.zip | 61465625 | Thu, 04 Nov 2021 14:28:47 GMT | `97d77271f1fdb524fa08691be174f666bedcc666d935854460ddf9c33a8f09b9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2019-12-17.zip | 69287659 | Thu, 04 Nov 2021 14:28:49 GMT | `0ae2246f1f2a438f26753a626c87003852d2ce9eb291676c6e8bcff140d35af5` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2020-04-29.zip | 82970831 | Thu, 27 Oct 2022 16:38:00 GMT | `ae540cfec213303e35d264b5e98fe898daa829a7df63cd6227106409ba5f91b8` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2020-10-30.zip | 101897457 | Thu, 27 Oct 2022 16:38:00 GMT | `0a9d3d46c8c442b544528cec62baa7b91ece12168b0c6eff11f1b3321de9a049` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2021-04-28.zip | 224808364 | Thu, 27 Oct 2022 16:39:00 GMT | `993d036df0b1f43cae1c8f5d555751b94d068477a6f3e0420241d1af0e96e92e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2021-10-28.zip | 317787717 | Thu, 27 Oct 2022 16:39:00 GMT | `71130e6b971b119f7bfe48e1f253228346d50156734a404f336329414f38e621` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2022-04-28.zip | 342649938 | Thu, 27 Oct 2022 16:40:00 GMT | `d778672dd36f1ed1d31d33f38956dbf583dc329c7851f18e4e40b4f880d10a1d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2022-10-28.zip | 377249017 | Wed, 01 Feb 2023 20:29:26 GMT | `459c01d3d68f4627e1e6ce71e3768858f9ff106f6bf088bb0d19d12f061f2f30` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2023-04-20.zip | 413705826 | Wed, 07 Jun 2023 15:42:37 GMT | `ac7ceb8aea6864076c5eb0953ca0a7a6d62d30abcb8e7f73705a51a4b8bc047b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2023-10-26.zip | 437097730 | Wed, 25 Oct 2023 21:38:51 GMT | `37fa24a9c3a403dccc8c208a97e5ac140d6909c34b9956800a509f86ce7ed24b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2024-04-18.zip | 493180810 | Wed, 07 Aug 2024 21:59:43 GMT | `be28dbde03d4535276be9fded55a3db0eda8e30181d7e2323d7e7567ece7a640` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2024-10-31.zip | 477458103 | Thu, 23 Jan 2025 00:01:37 GMT | `85b6268117a8f6b8032d67a06ccd51ed1287a53ebaaeb0b3e262165e2820cb9f` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2025-04-24.zip | 474868261 | Wed, 14 May 2025 21:07:23 GMT | `6c7e2515216d3d3619d3e2c80347bcc8e0f2824b37b250f9176714b1f624e07e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2025-12-18.zip | 479696889 | Wed, 21 Jan 2026 22:37:16 GMT | `f74205131d09d23a12856f5dd3cf8e163ca429114725e6d3df17c893206da7c4` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2026-04-30.zip | 481517495 | Wed, 19 Aug 2026 20:12:46 GMT | `c33d91e5c44ddbcd71ed6038714fb648b26089b3f91fabfa3be63d96d5763a01` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_csv_2026-10-29.zip | 484700676 | Wed, 28 Oct 2026 18:48:19 GMT | `23747de62bb5ad1bce2365c96397a152419accbb3044b1db02954e96eea316c1` | CC0 1.0 | Release taslağı "USDA FoodData Central" (id 478404625, etiket bekliyor) | yüklendi, SHA-256 eşleşti |
| FoodData_Central_foundation_food_csv_ 2019-04-02.zip | 1477173 | Thu, 04 Nov 2021 14:29:00 GMT | `8cdd1ba36d756efcacd57863aa27ab88757ad701e9d1f067e7d137e876cb6955` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2019-12-17.zip | 1858767 | Thu, 04 Nov 2021 14:29:00 GMT | `3fd5bc83f75092c8debad6525a489df4d4f4bfd70708ddd89c4e7c253a22b980` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2020-04-29.zip | 2382644 | Thu, 04 Nov 2021 14:29:00 GMT | `c4791bc4e3e693b8228f8f223a54a38a4060f159f2ccfb66ce885127f1de234b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2020-10-30.zip | 1771612 | Thu, 04 Nov 2021 14:29:00 GMT | `6c4ff1ac9074c6ce72fd919b90728786f7b9f395ed304a73c53f39071cadf0b5` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2021-04-28.zip | 1906373 | Thu, 04 Nov 2021 14:29:00 GMT | `738e3bc3e7de54697a3127417f050614967dcd7e2fcef59f074d241485450bfb` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2021-10-28.zip | 2148017 | Thu, 04 Nov 2021 14:29:10 GMT | `23bfd775352b1e4a536e499a519d96d720df95620b53945041edab5cdbb3f7f2` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2022-04-28.zip | 2285012 | Thu, 28 Apr 2022 12:31:50 GMT | `c28738c1efb8b29e5ac67289209554b837bb03b902eaadf1b43e54d2fdfb17c9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2022-10-28.zip | 2479945 | Thu, 27 Oct 2022 16:35:00 GMT | `acfa20be11c3cc8950fb21abbe3fb9e79a97b4f4affcc8c33e82a8400728ab11` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2023-04-20.zip | 3015747 | Wed, 07 Jun 2023 15:42:37 GMT | `8e6111b9d59ce460fd32c6faa60a204132e8aba9cc80ae3284b39b0f1ef7360a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2023-10-26.zip | 2987513 | Wed, 25 Oct 2023 21:38:51 GMT | `7c884e1515491ad9771a6217c99994ea74e3b01df6b7df31e7f0fd249d854a8b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2024-04-18.zip | 5653274 | Wed, 07 Aug 2024 21:59:43 GMT | `b9ebc345248fe27161ec2630adff10b56a034e6c9a533956ed0c54d115a4c740` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2024-10-31.zip | 3258886 | Wed, 22 Jan 2025 23:57:40 GMT | `8587f941ec252bd9aaf7b85a18a42980fb540f509b34300ed8dd4d10ca9edf44` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2025-04-24.zip | 3424407 | Wed, 23 Apr 2025 19:12:28 GMT | `56a169d02b6db1fdad7887f10bc01001cbb06393f0fae722c4afec20d3741a2d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2025-12-18.zip | 3559820 | Wed, 21 Jan 2026 22:36:52 GMT | `3850de85effd6d9aa471f48aab2a76c20f9bc5feb3f2f52c8ce693f9cf75d52b` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2026-04-30.zip | 3825741 | Wed, 19 Aug 2026 20:12:48 GMT | `70457ee9d9342f43bda2010318c85f04210c689fdeb9cd2da4c513b0e8dbc655` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_csv_2026-10-29.zip | 4209875 | Thu, 19 Nov 2026 14:27:08 GMT | `c3158a5d1b758f56ef20ec76d93603d2bf872e739d51f5f3079e3ef46181351a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2021-10-28.zip | 324377 | Tue, 09 Nov 2021 01:47:24 GMT | `45875cefdae6e1343d4eae0042fc4e31b2cdd410a19db6dabb578a62409cbccf` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2022-04-28.zip | 335596 | Thu, 28 Apr 2022 12:31:50 GMT | `2ce2ddb3e30d9d6f1617ee2f7f51a0c1f995d5199fe84d3adc132f19d7e80c99` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2022-10-28.zip | 356043 | Mon, 12 Dec 2022 16:18:35 GMT | `abff5b3a1275961619d2332eb756ffe2687e7288df7ad9668170ccc93a4d6079` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2023-04-20.zip | 405485 | Wed, 07 Jun 2023 15:42:37 GMT | `97be4316cc09bc2136f2a31cddd180dbfeae169c83e8f312a0875dd2c2eed86a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2023-10-26.zip | 418155 | Wed, 25 Oct 2023 21:43:33 GMT | `c198a3173ee78373d48b1ff7b9b2ef85458a4564714db6af7f5ae0a20b9d3d4e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2024-04-18.zip | 425494 | Wed, 17 Apr 2024 23:03:37 GMT | `4884bcfc32496f514037019346fe34aa436c195bd2cc3ce41bc67d521e867be0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2024-10-31.zip | 448981 | Thu, 21 Nov 2024 00:50:40 GMT | `193be52c86c138e462e0129af332c66e2334cfbd2f3ffa2f488593c902811af8` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2025-04-24.zip | 462497 | Wed, 23 Apr 2025 19:12:28 GMT | `8d1f520a9a63fd34bd66c541f7ae6ac7bcc7edefae5ee3ce90202d825d7f47a2` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2025-12-18.zip | 477889 | Wed, 21 Jan 2026 22:37:16 GMT | `7ff2828e23ae9e7d5027ffa762117ffdfd0749f7851bcda82d7668f40eb14bbf` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2026-04-30.zip | 469303 | Wed, 29 Apr 2026 23:01:27 GMT | `186e988ec542e913f51ef62b86a47758e8cdd0d1dc3889e7b055581f3c09c77a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_foundation_food_json_2026-10-29.zip | 696866 | Wed, 28 Oct 2026 18:48:19 GMT | `dd414cc9f1a132626bad354ef6655972c78b44aff14f16114dc899708663c579` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_sr_legacy_food_csv_2018-04.zip | 6074592 | Wed, 25 Oct 2023 21:38:51 GMT | `b80817294b8850530aaedf2e515c02593b1824f763a0ff356e5c2081643e6fd0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_sr_legacy_food_json_2018-04.zip | 13456312 | Thu, 01 May 2025 20:23:01 GMT | `0fe8ae486a2c8eb42cb96413f058deb51863a46c8fb8eeb4b1fb45006dd338ef` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_csv_ 2019-04-02.zip | 5024813 | Thu, 04 Nov 2021 14:29:01 GMT | `201fbd008a88879e3128bf554658e58e9cd7544ecd896f9f22b9ef51fd24c073` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_csv_2020-03-31.zip | 5237138 | Thu, 04 Nov 2021 14:29:01 GMT | `9be942b9d181acb62f37ee2f4c259dae642b586b2e4fe29039cfa1847f4d5dd0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_csv_2020-10-30.zip | 4906529 | Thu, 04 Nov 2021 14:29:01 GMT | `f1392ee1706010da236cd5283b7dc2bdad9140dd7baf0bc6c360051fac606c17` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_csv_2022-10-28.zip | 4427502 | Thu, 20 Apr 2023 20:44:48 GMT | `e9a10d13a975bf45087f70306fc6ce1077fe538599843f028329a8b11c37b958` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_csv_2024-10-31.zip | 3325692 | Wed, 22 Jan 2025 23:57:40 GMT | `5ccc25ec2777a8982fbb61378a42f415316173eb11e48c9a8ba4cb19f5a4f29c` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_json_2021-10-28.zip | 4362736 | Tue, 09 Nov 2021 01:47:26 GMT | `de6ea4730a71c57421c2d32b13d67b132eb5f5dbb7b6ddf651c5d2b7d47753ec` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_json_2022-10-28.zip | 3469072 | Thu, 27 Oct 2022 16:35:00 GMT | `2759f37f9f9453f1d52778ca623e09a7c88e06722e8ba4dec43594448c80a3d6` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| FoodData_Central_survey_food_json_2024-10-31.zip | 3835292 | Wed, 30 Oct 2024 19:58:13 GMT | `dfb06ae7ddc397ccd570b91c14b75438ab2ba39f64f22d321f61d4a52a77f3eb` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr11-1as.zip | 2100063 | Wed, 28 Oct 2026 18:45:16 GMT | `cbbba6bda203ae6f536dd34b541356dfc878d9809508067c5d703ac57adb40d2` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr11-1db.zip | 2134360 | Wed, 28 Oct 2026 18:45:17 GMT | `8015bdf6cde1e6b4262270f3016b16b61fa4669c879e207fec05969ce277a225` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr12asci.zip | 2083600 | Wed, 28 Oct 2026 18:45:17 GMT | `619190ee337d1f918d4a6eb19b0a30aa447a2ec486c81d8e82fea901a8aa3ca0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr13acc.zip | 4926885 | Wed, 28 Oct 2026 18:48:19 GMT | `e21257557906dda9f98015c7fd278cc2c132ff53741cb9594d3806eac2755648` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr13asci.zip | 2152233 | Wed, 28 Oct 2026 18:45:17 GMT | `0c783977763260d6dde1c81330b40aa293f237005acb8ef96b60ea3b26477e9d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr14.zip | 2320591 | Wed, 28 Oct 2026 18:48:19 GMT | `d65a162527ad11424c708cffca29abe5fd566eee748a3cd6f65d5a8966bd4394` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr14acc.zip | 9930608 | Wed, 28 Oct 2026 18:45:17 GMT | `3d68606c76575eb0d3b4efd4c937f5f777e3691be82fcd675adeb1b9d8a30433` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr15.zip | 2358886 | Wed, 28 Oct 2026 18:45:16 GMT | `a42d96893d02f6a2d1aa559b6ca706209cce831b60338817b591b3ef8282e30a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr15acc.zip | 10985576 | Wed, 28 Oct 2026 18:48:19 GMT | `84e320e7eb1d3a642e8a396ea9912c36ca2fe9ca37fd805c79772db63aac9a8e` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr16-1.zip | 3226414 | Wed, 28 Oct 2026 18:48:19 GMT | `3141f86dc7968ffdb0b067d7083982607eb3ffa677162c70a4a0f9d4d8e16664` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr16-1acc.zip | 12535666 | Wed, 28 Oct 2026 18:48:19 GMT | `d18058c74d4aa5f5aaeb3355fb5aa1b5893ece976b312872ebde271ec5c28abe` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr17.zip | 4546137 | Wed, 28 Oct 2026 18:45:17 GMT | `90da1d7ec0d56131a0312b0ce10edeb193b0792196846b12c6f6796d73fbdf05` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr17abxl.zip | 1543893 | Wed, 28 Oct 2026 18:48:19 GMT | `caae433c652870ce58429368d03dc00156680ec584bc518205fbbeae3c5408b8` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr17acc.zip | 15071915 | Wed, 28 Oct 2026 18:48:19 GMT | `0a7506ae2908b057d2839329aa446e53434e01e529e6fe6ed283f401bbb56560` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr18.zip | 5413542 | Wed, 28 Oct 2026 18:45:17 GMT | `8b095f414b6f254503dcb93e0a175e4c161f273971db336267c20d427e9f5d5a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr18abbr.zip | 780289 | Wed, 28 Oct 2026 18:48:19 GMT | `b8e6acd05163b8e38c6db9a88d3a23ab80c5a0f2c70c14c6b7f9286b11afa7d3` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr18abxl.zip | 3143941 | Wed, 28 Oct 2026 18:45:17 GMT | `7198dd7dc7e6a5f4a7d6fefe76220657a6aded77d24f5c83123f051644320e67` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr18acc.zip | 16321001 | Wed, 28 Oct 2026 18:48:19 GMT | `ac6d82055a0c0e9a968e7204034127f2f418d5716f53010da48418768ade2a70` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr19.zip | 5708838 | Wed, 28 Oct 2026 18:48:19 GMT | `b8984557432de735241f58a994342256de36975394955557b2693b7c1d753a51` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr19abbr.zip | 744193 | Wed, 28 Oct 2026 18:48:19 GMT | `cbdbe3da83dd65f4dc20cdc7a705c346c5ff6d96eb4e91088dfd370eb24a0748` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr19abxl.zip | 3155520 | Wed, 28 Oct 2026 18:48:19 GMT | `f6371f7546b1c0707023b71ce2e11e0636b0f9c14697656e5379d3f3e3d11f29` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr19acc.zip | 10499437 | Wed, 28 Oct 2026 18:48:19 GMT | `8ac1e644c476f7b742e341f250aefc6705402a180a6b8d4e7f074c5079ed741a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr20.zip | 6123154 | Wed, 28 Oct 2026 18:48:19 GMT | `4caa75bcbf6e72c22a3b946fe7c874c8dafe4b6f630c78dd12bb834f8ea59ac1` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr20abbr.zip | 772677 | Wed, 28 Oct 2026 18:45:17 GMT | `7514f0e4755a9621ab0f968cf07f377799fcae71e476bfd7c929a7266056d9b9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr20abxl.zip | 1628135 | Wed, 28 Oct 2026 18:45:16 GMT | `e9733a56cc567581fc7a2701cb7d95aa5aa3cce04ef02c0dccd86c824d9275a3` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr20acc.zip | 16631563 | Wed, 28 Oct 2026 18:48:19 GMT | `6f9e518178760a84c7362a42b75714119a7c5facbeb9d9b09c8938eeaed055cf` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr21.zip | 6352130 | Wed, 28 Oct 2026 18:48:19 GMT | `54f40fbe7f293254e137f2cf31626b8276b2c263735be87690c24a07d2b0c5f9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr21abbr.zip | 783892 | Wed, 28 Oct 2026 18:45:17 GMT | `006657fd6168d3b0907235915a565c20364a796fb9df89d130301ac98a56efac` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr21abxl.zip | 1669664 | Wed, 28 Oct 2026 18:48:19 GMT | `c7dc37751ee818f064a9bdcfe505d55c62b68f656d602e69ea5feb26e02dddd0` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr21db.zip | 16989167 | Wed, 28 Oct 2026 18:48:19 GMT | `9f80269da0b7db8c7b63f54f6bcb5f9acc5bf1271d65ff3ec78d3b445140e6aa` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr22.zip | 6983605 | Wed, 28 Oct 2026 18:48:19 GMT | `93011574f7e453781606808eff5d7e145c3f13b4c5dc363b204a8db2a1661d85` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr22abbr.zip | 801122 | Wed, 28 Oct 2026 18:45:16 GMT | `538b306c40bd2d87122f5ce9c0d31c7360e85977a5caa04a1f6a995f4779ead2` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr22abxl.zip | 1332021 | Wed, 28 Oct 2026 18:48:19 GMT | `31aa0dae143724c12aa00db327c605f429d0a0530dab3731bcaaa612ae3fc0d9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr22db.zip | 17948549 | Wed, 28 Oct 2026 18:45:17 GMT | `cea844b584b5f11ae7a785a90158cd05e7934d3b7dcf41b72f8cbd20aca3733a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr23.zip | 7832995 | Wed, 28 Oct 2026 18:48:19 GMT | `a5ddc5a138eef8edf9808ceca129ab9b655f28f0a1b6f031ddbf38caedc62cf7` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr23abbr.zip | 850813 | Wed, 28 Oct 2026 18:48:19 GMT | `028ea0e3862128632cd4b5b6f3c60a1e2c160a71654f47b7714d12f507f58b15` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr23abxl.zip | 3495698 | Wed, 28 Oct 2026 18:45:17 GMT | `c29b8fc4fcffa477bd13d1302bad97615b786fe40efc27b81e64717173f91a4a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr23db.zip | 19538133 | Wed, 28 Oct 2026 18:45:17 GMT | `dfa8f8f5536da2929b211d433426c87672e044b66fd641aa1268aed152e0b89d` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr24.zip | 8844248 | Wed, 28 Oct 2026 18:48:19 GMT | `5f9afe62271563323a2b51b93874a0ca7b58abfa719f604ae8ef45c23eb5b150` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr24abbr.zip | 1029357 | Wed, 28 Oct 2026 18:45:16 GMT | `4c2b1308be45c4f93d775a634dc07020c631ed96a96221d0303dfecbacbc4388` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr24abxl.zip | 3314408 | Wed, 28 Oct 2026 18:48:19 GMT | `2f258c79a2c570d48d6000c7038fdd7fab7320fd32c79520a65735ab133518ca` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr24db.zip | 21497235 | Wed, 28 Oct 2026 18:48:19 GMT | `cffe7e411315378c6e2ee491a51fee54fd4cfeede4b5016cf17c4ea6f62acc93` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr25.zip | 5641338 | Wed, 28 Oct 2026 18:48:19 GMT | `a522c6fcb8ff919aaf629c9d729d3bf9ec5a4a6e326fc7b291962154d8b35db6` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr25abbr.zip | 1061696 | Wed, 28 Oct 2026 18:45:17 GMT | `d8c0641088149cbde13adda2f7126a384f2dc87c12eca6e6ee847eea4f3310ef` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr25abxl.zip | 2736451 | Wed, 28 Oct 2026 18:48:19 GMT | `0ab980de20d240b717a9d896491211ec436c5c075ff05d6e42e85b03930a48a4` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr25db.zip | 21157340 | Wed, 28 Oct 2026 18:45:17 GMT | `a0209e558fc4b3c458ff440b8b2e23f0c077c9fd2e2ab7e39e475c335dc05d58` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr26.zip | 6095925 | Wed, 28 Oct 2026 18:48:19 GMT | `8e5ca7f19791707c82f763d50af640c1a354e2aa711c9f34294df9a32cb78c69` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr26abbr.zip | 1112706 | Wed, 28 Oct 2026 18:45:16 GMT | `c31cabc776dfee8148c17acc0a334f262c0668ef5e314fa80941ba5706c69fed` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr26abxl.zip | 2863053 | Wed, 28 Oct 2026 18:45:17 GMT | `82bf738ec05a2dad70b077f02a88e062347a5cde0b247294a58337baf632dcf9` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr26db.zip | 21543162 | Wed, 28 Oct 2026 18:45:16 GMT | `eac9962aab7e39e490d5977fa80e2fbe6d70081e64efa5524db3d462ed44b897` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr27_upd052915.zip | 29377 | Wed, 28 Oct 2026 18:48:19 GMT | `561fa7e6814f732ed463ece048c598392805456552630aaefafe2bf712e05e07` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr27abbr.zip | 1164080 | Wed, 28 Oct 2026 18:48:19 GMT | `203c82bc14d8f6ad2dc1265826f2b11035926259a6951dbb109793f3e5ff2968` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr27abxl.zip | 2729363 | Wed, 28 Oct 2026 18:48:19 GMT | `bee7fb949c535746cff3ba8cf3b368eb204125a236166400f7360f30f64099cd` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr27asc.zip | 6498934 | Wed, 28 Oct 2026 18:48:19 GMT | `d2794d838b9ba2e9e002633f036cbf5c7ac05814b147ce7fc02a4b1d52c789bd` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr27db.zip | 22590553 | Wed, 28 Oct 2026 18:48:19 GMT | `ad6f15f57f5543a91e10bd50aff5831615d5faee62533d82d9879234c9d168e4` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr28abbr.zip | 1265639 | Wed, 28 Oct 2026 18:48:19 GMT | `39df5c0516a7d343ffb043bb5542ab8c29f2c9998c93608e7fd3feca82ce1cef` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr28abxl.zip | 3050195 | Wed, 28 Oct 2026 18:45:17 GMT | `4783093b82bf3efe79ea79358244cb275ea18b316fc5248cdaf8d1b4a5f4f830` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr28asc.zip | 6231932 | Wed, 28 Oct 2026 18:48:19 GMT | `8308fd1d224ef1e5331093748007180da01a7ac713cbac6a1f5bc2a03e1ee70a` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr28db.zip | 25771372 | Wed, 28 Oct 2026 18:45:16 GMT | `47815e4833abec3720572870bf3f82193da9d2da14d917f78a3b1eeee17d56e1` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
| sr28upd0516.zip | 592813 | Wed, 28 Oct 2026 18:45:17 GMT | `179032fa26917b1d9f3e7cdae5d9d13279eeb215cfc02ca194e996acabda8256` | CC0 1.0 | veri-usda-fdc (bekliyor) | doğrulandı |
## Temin listesi
| Öncelik | Kaynak | Veri |
|---|---|---|
| P1 | https://fdc.nal.usda.gov/download-datasets/ | USDA FDC eksik sürümleri (yukarıdaki liste) |
| P0 | https://arastirma.tarimorman.gov.tr/tepge | Ürün maliyetleri |
| P0 | https://data.tuik.gov.tr/ | 81 il üretim, fiyat, işçilik |
| P0 | https://www.tarimorman.gov.tr/TAGEM | Girdi miktarları, saha deneyleri |
| P0 | https://www.tzob.org.tr/ | Girdi ve üretici fiyatları |
| P0 | https://dergipark.org.tr/ | Yerel bilimsel çalışmalar |
| P0 | https://tez.yok.gov.tr/UlusalTezMerkezi/ | Tezler |
| P1 | https://www.turkomp.gov.tr/ | Gıda bileşimi |
| P1 | https://www.feedipedia.org/ | Yem |
| P1 | https://www.feedtables.com/ | Yem |
| P1 | https://ulusalsutkonseyi.org.tr/ | Süt ekonomisi |
| P1 | https://www.tigem.gov.tr/ | Irk ve verim |
| P1 | https://wahis.woah.org/ | Hayvan sağlığı |
| P2 | https://www.dsi.gov.tr/ | Su ve sulama |
| P2 | https://www.mgm.gov.tr/ | İstasyon ölçümleri |
| P2 | https://esdac.jrc.ec.europa.eu/ | Toprak |
| P2 | https://cds.climate.copernicus.eu/ | İklim |
| P2 | https://openalex.org/ | Yayın künyeleri |
| P2 | https://europepmc.org/ | İzinli tam metin |
| P3 | https://comtradeplus.un.org/ | Ticaret |
| P3 | https://data-explorer.oecd.org/ | Politika |
| P3 | https://patentscope.wipo.int/ | Patent |
## Teslimat kuralları
Orijinal dosya adı, kaynak URL, sürüm, tarih, bayt, SHA256, lisans, depolama adresi ve durum kaydedilir. Büyük ZIP dosyaları Git geçmişine girmez; izinli arşiv depolaması kullanılır. Yeniden dağıtım izni belirsiz dosyalar kamuya açılmaz. Erişim engelleri aşılmaz; resmi başvuru veya izinli elle indirme kullanılır.
CSV ayrıştırma, dönüşüm, bilimsel analiz, DuckDB yazımı, motor değişikliği, sunucu/Cloudflare değişikliği, iş akışı değişikliği, #260 müdahalesi ve main birleştirmesi yapılmaz. Editör yeni talimat verene kadar taslak PR olarak kalır.
