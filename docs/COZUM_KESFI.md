# Sorundan çözüme çok dilli keşif (V7 CLC Aşama 4)

Amaç: günlük ve sezonluk bir tarım/hayvancılık sorununa, dünyadaki yayınlardan **aday çözüm** bulmak. Dünya–Türkiye
karşılaştırması amaç değildir. Çıktı aday çözümdür; kanıtlanmış gerçek değildir ve yayınlanmaz
(`publish_enabled: false`).

Modül: `app/cozum_kesfi.py`. Ağ istemcisi ve sağlayıcılar `app/multilingual_pilot.py` içindedir; mevcut `discover`/`run`
değişmedi. Terimler `config/kesif_terimleri.json` dosyasında: 6 dil (en, tr, es, pt, fr, de), 17 sorun, 24 ürün,
etki/öneri kalıpları ve sorun başına zorunlu çekirdek terimler.

## Akış

1. **Sorgu**: sorun + ürün terimleri her dilde (`sorgular`).
2. **Arama**: OpenAlex (dil süzgeciyle), Europe PMC, Crossref, DOAJ ve Semantic Scholar (yalnız İngilizce).
   Her istek şu sırayla geçer:
   - `robots_gate`;
   - alan adı başına aralık (OpenAlex 0,2 sn; Crossref ve DOAJ 1 sn; EBI 2 sn; S2 3 sn);
   - 429/5xx için en çok 2 yeniden deneme (Retry-After ya da 2^n sn, üst sınır 30 sn).

   Diğer 4xx yanıtlar aşılmaz, `erisilemedi` olarak kaydedilir.
3. **Tekilleştirme**: önce DOI'ye, DOI yoksa başlık anahtarına göre.
4. **İlgi süzgeci**: ürün kökü, sorunun çekirdek terimi ve en az bir sorun terimi birlikte gerekir.
5. **Özet tamamlama**: özeti eksik DOI'ler için OpenAlex'ten toplu sorgu.
6. **Açık metin** (`acik_metinden`): yalnız özetinde aday çözüm cümlesi olmayan yayınlarda çalışır.
   - PMC kopyası varsa Europe PMC resmî tam metin API'si (`/rest/{PMCID}/fullTextXML`) okunur. `europepmc.org`
     HTML sayfaları bot korumalıdır (403); oraya istek gitmez. Kaynakça (`ref-list`) alınmaz.
   - HTML kopyalarda iki kaynak birleştirilir:
     - Yayıncının beyan ettiği özetler, bütün dilleriyle: `citation_abstract`, `DC.Description`,
       `dcterms.abstract` meta etiketleri ve sınıfı ya da kimliği `abstract` olan öğe.
     - Trafilatura ana metni.
   - PDF kopyalar burada okunmaz; tam metin katmanına bırakılır.
7. **Aday çözüm cümleleri** (`cozum_cumleleri`), üç sınıf:
   - `olculmus_etki`: etki fiili ve sayı birlikte;
   - `oneri`: öneri kalıbı;
   - `nitel_etki`: etki fiili ve sonuç fiili.

   Şunlar sayılmaz:
   - **Kaynakça girdileri**: DOI/URL, cilt(sayı):sayfa, ardışık yazar baş harfleri.
   - **Atıfla aktarılan bulgular**: `et al.`, `ve ark.`, "(Yazar, 2019)" ve "Yazar (2019)" kalıpları. Bunlar okunan
     yayının değil, başka bir çalışmanın sonucudur.

   Sayı olarak sayılmayanlar: yıllar, şekil/tablo numaraları, `[12]` gibi atıf numaraları.
8. **Rapor** (`rapor`): aday çözümler, diğer ilgili yayınlar, erişim kaydı ve otomatik erişilemeyen kaynaklar
   (nedeniyle birlikte, editörün tarayıcıyla bakabileceği arama adresleriyle).
9. **Kuyruk** (`kuyruktan`, `arastirma_kuyrugu.kesif_kaydet`): keşif sonucu ve adaylar kuyruğa yazılır. Deneyim
   belleğine `saglayici:dil` başına aday, veri_yok ya da hata yazılır. Görev processing ya da retry durumuna geçer.

## Erişim kuralları ve ölçülen durum (13 Aralık 2026)

| Kaynak | Durum |
|---|---|
| OpenAlex, Crossref, Europe PMC REST, DOAJ API | Otomatik erişim izinli |
| Semantic Scholar | İzinli; anahtarsız kullanımda sık 429 alınıyor |
| SciELO arama, HAL arama/OAI, Zenodo API, DergiPark arama/OAI | robots.txt yasaklıyor. Editör kanalına bırakıldı |
| AGRIS arama | Ayrıntı aşağıda; editör kanalına bırakıldı |

AGRIS ayrıntısı:
- robots.txt'nin ikinci `*` grubu `/search/*?query=*` adresine izin veriyor (RFC 9309 grup birleştirme).
- Fakat sunucu aramada Cloudflare bot doğrulaması istiyor (HTTP 403, "Just a moment"). Tarayıcıyla geçilmedi.
- Kayıt sayfaları ve site haritası açık. Ancak site haritası 3121 alt haritada yaklaşık 31 milyon başlıksız adres
  içeriyor; konuya göre aranamaz.
- Kayıtlar DOI taşıyor; aynı yayınlara OpenAlex ve Crossref üzerinden ulaşılıyor.

Not: `robots_gate`, Python `robotparser` kullanır. Bu ayrıştırıcı aynı ajan için ikinci grubu ve `*` jokerini yok
sayar, yani RFC 9309'dan daha temkinlidir (AGRIS'te "tümü yasak" sonucu verir). Daha temkinli yönde hata yaptığı için
bu aşamada değiştirilmedi.

Bir sitenin robots.txt dosyasına ağ nedeniyle ulaşılamazsa kapı yine reddeder (RFC 9309 "unreachable"). Bu ret
kayıtta "robots.txt doğrulanamadı, temkinli ret" diye ayrı etiketlenir, "robots.txt izin vermiyor" ile karışmaz.

## Crawl4AI ve Trafilatura karşılaştırması (13 Aralık 2026)

Örneklem: keşif çıktılarındaki 18 açık erişimli HTML kopya. Bunların 5'i erişilemedi (Europe PMC 4 sayfa ve MDPI:
HTTP 403; orgprints.org: robots.txt doğrulanamadı); 13 sayfa okundu. Crawl4AI 0.9.6, ayrı bir sanal ortamda ve
sistemdeki Chromium ile, `check_robots_txt=True` ayarıyla, yalnız robots'un izin verdiği adreslerde çalıştırıldı.

| Ölçüt | Trafilatura (önceki) | Meta özet + Trafilatura (yeni) | Crawl4AI (PruningContentFilter) |
|---|---|---|---|
| Aday çözüm cümlesi* | 149 | **113** (59 ölçülmüş) | 89 (50 ölçülmüş) |
| Sayfa başına süre | 0,03–0,6 sn | aynı | 2–5 sn (canlı tarayıcı) |
| Bellek | ~70 MB (süreç) | aynı | 540 MB Python + 216 MB Chromium |
| Kurulum | mevcut bağımlılık | mevcut bağımlılık | 726 MB (Playwright dahil) |

\* "Önceki" sütun eski süzgeçle sayıldı. Diğer iki sütuna aynı yeni süzgeç (kaynakça ve atıf hariç) uygulandı.

Bulgular:
- Crawl4AI'nin canlı tarayıcıyla okuduğu metin, aynı ham HTML'den çıkardığıyla aynıydı. Bu sayfalarda JavaScript
  gerekmedi.
- Crawl4AI'nin yararlı fazlası ikinci dildeki özetti (ör. DergiPark İngilizce özeti). Yeni hat bunu `abstract` sınıflı
  öğeden yakalıyor.
- Kalan fazlası şunlardı: derleme makalelerindeki tablo satırları, başka çalışmalara atıflı cümleler, kaynakça ve menü.
- Karar: Crawl4AI bağımlılık olarak eklenmedi. Sunucu belleği 4 GB; "ağır servis kurma" kuralı da geçerli.

## Kullanım

```bash
python -m app.cozum_kesfi --sorun "Narenciyede don zararı" --konu don --urun citrus --il Adana --out cikti/
python -m app.cozum_kesfi --kuyruk data/arastirma_kuyrugu.sqlite --en-cok 3 --out cikti/
# seçenekler: --diller en,es,pt  --saglayicilar openalex,europepmc  -n 15  --metin-ust 30
```

## Eksikler

- Aday çözüm cümleleri kalıpla seçiliyor. Deney koşulu, örneklem ve istatistik denetlenmiyor; tam metin değerlendirmesi
  gerekir.
- Tablo içeriği (tedavi–doz–etki) okunmuyor. Tablo çıkarımı ayrı ve denetimli bir adım olmalı.
- PDF açık kopyaları bu katmanda okunmuyor.
- Semantic Scholar anahtarsız kullanımda sık 429 veriyor. Anahtar ancak editör sağlarsa ortam sırrı olarak eklenir.

## Sunucu döngüsünde (13 Aralık 2026)

`scripts/server/cycle.sh`, derin araştırmadan hemen sonra iki adım çalıştırır:

1. `kuyruk_uret`: o günün derin araştırma kayıtlarındaki eksikler ve bilgi hazinesinin eksik envanteri
   `$STATE/arastirma-kuyrugu.sqlite3` görev kuyruğuna eklenir. Var olan görev yeniden açılmaz, yalnız talebi artar.
2. `kuyruk_kesfi`: en yüksek puanlı görevler (en çok 6, süre bütçesi 600 sn, `timeout 900`) bu modülle 6 dilde açık
   kaynaklarda aranır. Sonuçlar `$OUT/kuyruk-kesfi/<gorev_id>/` altına yazılır ve sunucu paketiyle gelir.

Denenen kaynak × dil deneyim belleğine yazılır. Boş dönen görev `retry` olur ve sonraki döngüde başka kaynakla
yeniden denenir. Aday çözümler doğrulanacak bilgi adayıdır: hazineye ve siteye yazılmaz, editör onayı gerekir.
`--butce-sn` dolunca yeni görev alınmaz; alınmış görev yarıda kesilmez.
