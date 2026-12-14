# Nihai rapor

13 Aralık 2026, 20:28–21:28 UTC arasındaki 60 dakikalık çalışma. Maliyet ve fiyat hesabı yapılmadı.

## Ne yapıldı
- 20 görevin her biri 8 dilde (tr, en, de, fr, es, pt, ja, zh) OpenAlex, Crossref, DOAJ ve Semantic Scholar'da (yalnız İngilizce) arandı. Aynı yayının farklı kaynaklarda ve dillerde tekrarları DOI ve başlıkla ayıklandı.
- Özetlerden ölçülmüş etki, öneri ve etkisiz bulgu cümleleri otomatik seçildi. CC lisanslı açık PDF'ler pdfplumber ile okundu.
- Bilgi hazinesi (data dalı, archive/research.duckdb, knowledge_entries 10.502 kayıt) salt okunur kontrol edildi. Görev terimleriyle kaba eşleşme sayıları MOTOR_PERFORMANSI.json'da. Hazineye hiçbir şey yazılmadı.

## Önemli sınırlar
- Europe PMC/PubMed araması zaman aşımına düştü, tam metin API'si HTTP 406 döndü; bu çalıştırmada kullanılmadı.
- Docling bu makinede kurulu değil; PDF'ler pdfplumber ile okundu.
- FAO/AGRIS, CGIAR, DergiPark, TR Dizin, TAGEM, TÜBİTAK, CORDIS, USDA ARS, WUR, INRAE, CSIRO, Rothamsted ve patent veri tabanları doğrudan sorgulanmadı. DergiPark ve AGRIS aramaları robots/bot doğrulaması nedeniyle zaten kapalı. Bunların yayınlarının bir kısmı OpenAlex ve Crossref üzerinden dolaylı geldi.
- Japonca ve Çince sorgular sonuç verdi, ancak çekirdek terim süzgeci bitişik yazımda zayıf kaldı; az sayıda ilgili yayın sayıldı.
- Ölçülmüş etki cümlelerinin bir kısmı arka plan bilgisi (ör. nüfus artışı, emisyon payı); otomatik seçim bulgu ile girişi her zaman ayıramıyor. 11, 13, 15, 16 ve 20. görevlerde konu dışı (tıp, turizm, yangın) sonuçlar karıştı.
- Puanlar kural tabanlı otomatik puandır. "Özgün katkı" puanı yalnız sentez yazılıp yazılmadığına bakar.

## Öne çıkan kanıtlar (alıntı ve DOI görev raporlarında)
- Metan: 3-NOP ile tutarlı %28–32 azalma (meta-analiz, 10.3168/jds.2021-21398).
- Tuzluluk: halofitlerle EC'de %82,9–88,3 azalma (10.3389/fmicb.2025.1565399). Harran'da deniz börülcesi çalışması var.
- Biyogübre: soya aşılamasıyla tane veriminde %33,2 artış (10.3390/agriculture16161783).
- Tozlaşma: arı tozlaşmasıyla meyve tutumu %60, tane verimi %20 yüksek (10.1038/s41598-020-59995-0).
- Sera: spektral tamamlayıcı aydınlatmayla günlük enerji tüketiminde %42 azalma (10.1117/12.3093736).

## Sonraki adım
- Europe PMC erişim sorunu ayrı PR ile incelenmeli: Accept başlığı (406) ve zaman aşımı.
- Görev 11 ve 20 daha dar terimlerle yeniden taranmalı.
- Adaylar editör onayıyla doğrulanmalı; CLC aday kuyruğuna ancak yetkili toplayıcı yazar.

## Tam metin geçişi
CC lisanslı DOI'ler için OpenAlex'ten açık PDF adresi alındı; 54 deneme yapıldı. Sonuçlar: erişilemedi: HTTP 403 21; okundu 19; ayrıştırılamadı: ValueError 5; erişilemedi: robots.txt doğrulanamadı, temk 4; erişilemedi: robots.txt izin vermiyor 4; erişilemedi: HTTP 302 1. Yayıncı retleri (HTTP 403, robots) aşılmadı. Bazı PDF'ler ön baskı kopyasıdır (bioRxiv); satır numaralı ön baskılarda pdfplumber cümleleri bölüyor, bu yüzden tam metin alıntılarının bir kısmı eksik cümle. Docling ile yeniden okunmalı.

## Sonuç
20 raporun 10'u tamamlandı, 10'u kısmi. Kısmi olanlarda izinli tam metin okunamadı ya da ölçülmüş kanıt zayıf. Hedeflerden izinli tam metin 19/20 ile hedefin altında kaldı. Diğer sayısal hedefler aşıldı, ancak bulgu ve aday sayıları elle ayıklanmamış otomatik alıntılardır; editör denetimi gerekir.

## Hedef ve gerçekleşen

| Hedef | Hedef değer | Gerçekleşen |
|---|---|---|
| Bilimsel araştırma raporu | 20 | 20 |
| Taranan yayın adayı (ham sonuç) | 1000 | 2989 |
| İlgili yayın (terim süzgeci; insan değerlendirmesi değil) | 300 | 1487 |
| İşlenen izinli tam metin | 20 | 19 |
| Kaynaklı bulgu adayı (sayı + etki fiili içeren alıntı; arka plan cümleleri dahil, elle ayıklanmadı) | 100 | 352 |
| Yeni bilgi adayı | 50 | 352 |
| Bilimsel araştırma boşluğu | 20 | 39 |
| Özgün Ar-Ge projesi | 10 | 12 |
