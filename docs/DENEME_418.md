# #418 gerçek veriyle deneme (13 Aralık 2026)

Bulut oturumunda yapıldı. Hazine kopyası `data` dalından alındı (`archive/research.duckdb`). Sunucuya dağıtım
yapılmadı: dağıtım için #418'in editörce birleştirilmesi ve süren döngünün bitmesi gerekir (AGENTS.md madde 10).
Bulut oturumunun ağı dış sitelere kapalı olduğundan ağ isteyen adımlarda yalnız hata yolu denendi.

## Derin araştırma programı (`app.derin_arastirma`, kalıcı öğrenme belleğiyle)

Komut: `python -m app.derin_arastirma OUT --gun <gün> --arsiv research.duckdb --kuyruk kuyruk.sqlite3`.
Sıra pazartesi → pazar, ardından pazartesi ikinci kez.

| Gün | Görev | Başarılı | Başarısız | Süre (sn) | En yüksek bellek (MB) |
|---|---|---|---|---|---|
| Pazartesi | 2 | 2 | 0 | 5,7 | 29,2 |
| Salı | 2 | 2 | 0 | 0,25 | 22,6 |
| Çarşamba | 5 | 5 | 0 | 4,2 | 36,1 |
| Perşembe | 5 | 5 | 0 | 2,35 | 35,0 |
| Cuma | 3 | 3 | 0 | 6,69 | 29,2 |
| Cumartesi | 5 | 5 | 0 | 9,81 | 28,8 |
| Pazar (V7 denetimi) | 1 | 1 | 0 | 4,65 | 72,7 |
| Pazartesi (2. kez) | 2 | 2 | 0 | 5,07 | 29,2 |

- **Sonuç:** 22 görevin hepsi çalıştı. En uzun gün 10 saniyenin altında, en yüksek bellek 73 MB. 4 GB sunucu sınırının
  çok altında.
- **Kalıcı öğrenme:** İlk pazartesi koşusunda önceki deneyim yoktu (0/18 eksik). İkinci koşuda 18 eksiğin 18'i önceki
  deneyimle geldi. "Kaçınılacak kaynak" 0 çıktı: veri değişmeden tekrarlanan koşu yeni kanıt sayılmaz, kaçınma için aynı
  eksikte en az iki ayrı veri sürümünde sonuç alınamamış olması gerekir.

## Sunucu doğrulaması ve patent kanalları (ağ kapalı)

- **`app.v7_dogrulama`:** 10 ürün ve 2 dergi için istek denendi. Hepsi "hata" (ağ kapalı) olarak yazıldı. Damga
  yazılmadı, sonraki döngü yeniden dener. Rapor 2,7 KB.
- **`app.patent_kanallari`:** 4 kanalın hepsi kapalı (etkin değil). Yalnız koşul sayfalarına erişim denendi; robots
  okunamadığı için istek gönderilmedi, neden rapora yazıldı. Rapor 1,1 KB.

## Sunucuda denenecekler (dağıtımdan sonra ilk döngü)

1. `steps.txt` içinde yeni adımlar `ok`: `derin_arastirma`, `acik_veri`, `agtech`, `kaynak_arama`, `v7_dogrulama`,
   `patent_kanallari`, `onarim_kesfi`.
2. `server-status.json` içinde şu alanlar dolu: `derin_arastirma`, `v7_dogrulama`, `patent_kanallari`, `onarim_kesfi`,
   `kaynak_yonlendirme.ilke = "sunucu"`.
3. GitHub kaynak okuması (`source-intake`) raporunda kaynaklar `sunucuda` durumunda; GitHub'dan kaynak isteği yok.
4. `v7_dogrulama` AGROVOC ve OpenAlex sonuçları geldiğinde: `scripts/agrovoc_build.py` ile kavram dosyası yeniden
   üretilir, dergiler kayda PR ile eklenir.
5. Döngü süresi ve belleği eski döngüyle karşılaştırılır. Dondurma sonrası adım başına süre/bellek kaydı eklenir.
