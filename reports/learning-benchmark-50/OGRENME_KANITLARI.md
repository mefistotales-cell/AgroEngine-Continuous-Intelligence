# Öğrenme kanıtları

Soru: Sistem önceki 60 araştırmadan öğrendi mi, ve öğrendiğini yeni konulara aktarabiliyor mu?
Kanıtlar lehte ve aleyhte ayrı yazıldı. Etiketleme Claude'a ait; **uzman değerlendirmesi yok**. Ders geliştirme yayınları (pilot-science-20, pilot-global-solutions-20) ile sınav yayınları ayrı: 9/680 DOI ortak.

## Lehte kanıtlar

1. **Europe PMC istemcisi (D04).** Eski istemci (Accept: application/json, 30 sn) sınav sorgularında aramada 8/10 başarılı, tam metinde 0/12 okudu; hatalar: {'erisilemedi: HTTP 406: kaynak isteği reddetti': 11, 'erisilemedi: bağlantı: TimeoutError': 1}. Yeni istemci aramada 10/10, tam metinde 12/12 okudu. Bu, önceki hatadan çıkarılmış bir dersin yeni konularda çalıştığını gösteriyor. Sınırlar: istemci yalnız global_cozumler20 yolunda; app/multilingual_pilot hâlâ eski başlığı kullanıyor. Düzeltme epmc-accept dalında, birleştirilmedi.
2. **Kalite katmanı** (pilot-science-20 hatalarından sonra eklendi): konu dışı oran K0 %43,0 → %13,2, bulgu kesinliği %24,0 → %66,7. K0 eski sistemin yaklaşık bir taklididir.
3. **D01 aktarıldı.** Yeni konularda (uçucu bileşikler, bağırsak mikrobiyomu) 4 tıp ve iç ortam havası yayınını eledi; hiçbir ilgili yayını yanlış elemedi.
4. **Yanlış kanıt tutumu korundu.** Görev 27 ve 28'de kesin sonuç üretilmedi. DOI kanıt sayılmadı. Çelişkili sonuçlar silinmedi.

## Aleyhte kanıtlar

1. **A/B hedefleri karşılanmadı.** Örneklemde konu dışı oran ve bulgu kesinliği iki grupta aynı. Duyarlılık B'de yarıya indi (%33,3 → %16,7).
2. **D08 yeni konularda zarar verdi.** "12 g/birim" ve "P<0,05" gibi ifadeler birim sayılmadığı için 2 doğru bulgu elendi.
3. **Dersler motorlara yayılmadı.** Ortak modül (app/arastirma_dersleri.py) yalnız scripts/global_cozumler20.py tarafından içe aktarılıyor. cozum_kesfi, multilingual_pilot, derin_arastirma, arastirma_yurutucu ve comparison.science kullanmıyor.
4. **"Etkin" ama uygulanmayan ders: D06.** 300 sn üst sınırı kodda yok.
5. **Motor hafızayı kullanmıyor.** Yeni bir görevde önceki raporlara bakmıyor; yeniden kullanım bu sınavda elle yapıldı. Tekrarlı işlem azaltma hedefi (%30) sistem için karşılanmadı.
6. **Eski "ölçülmüş etki" cümleleri bugün geçmiyor.** Hafızadaki 333 cümlenin yalnız 81'i bugünkü kurallarla "bulgu". Önceki sentezlerin bir kısmı zayıf cümlelere dayanıyordu.

## Yeni dersler

OGRENILEN_YENI_DERSLER.json içinde 9 aday var (D10 yeni kanıt, D12–D19). Hepsi "aday". config/arastirma_dersleri.json değiştirilmedi. D12 ve D13 sınav örnekleminden türetildi; izole ölçümdeki kazançları sınav kanıtı değildir. Etkinleştirilmeden önce ayrı bir örneklemde doğrulanmaları ve editör onayı gerekir.
