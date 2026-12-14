# Ar-Ge adayları: bilimsel literatürde önceki çalışma ön taraması

Tarih: 14 Aralık 2026. Araç: `scripts/ozgunluk_on_tarama.py`, ayar: `config/ozgunluk_on_tarama.json`, ham sonuç: `ozgunluk_on_tarama.json` (başlık, DOI, yıl; özet yok).

Projeler, sınav 100 raporundaki (`ARGE_PROJELERI.md`, PR #448) 12 Ar-Ge adayıdır.

## Bu tarama ne DEĞİLDİR

- **Patent taraması değildir.** Patent kanalları kapalıdır; açılmaları için aşağıdaki editör adımları gerekir.
- **Özgünlük kararı değildir.** Yakın çalışma bulunmaması projenin yeni olduğunu göstermez:
  - arama yalnız OpenAlex'te, sorgu başına 50 kayıtla yapıldı;
  - patentler, tezler ve gri literatür kapsam dışıdır.
- Eşleşme otomatiktir. Örnekler elle gözden geçirilmelidir; örneğin 8. ve 9. projelerin Türkiye eşleşmeleri zayıftır.

## Yöntem

Her proje için 2–4 kavram grubu tanımlandı (yöntem, ürün, sonuç). Başlık + özetinde her gruptan terim geçen çalışma "yakın önceki çalışma" sayıldı. İki arama yapıldı:
- dünya geneli;
- Türkiye kurumlu yazar (`institutions.country_code:TR`).

## Sonuç

| No | Proje | Dünya: yakın / incelenen | Türkiye: yakın / incelenen | Türkiye örnekleri | Ön değerlendirme |
|---|---|---|---|---|---|
| 1 | Sulu buğdayda alternatif karık sulama ve bölünmüş azot | 3/50 (0 derleme) | 0/20 | — | dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde |
| 2 | Yarı kurak tahılda doğrudan ekim için yağışa koşullu karar kuralı | 6/50 (0 derleme) | 1/50 | 2026 [https://doi.org/10.17097/agricultureatauni.1858322] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 3 | Malç ve damla ile su tasarrufunun bölgeler arası doğrulanması | 26/50 (0 derleme) | 0/20 | — | dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde |
| 4 | Subklinik mastitis için termal meme eşiği | 34/50 (4 derleme) | 4/7 | 2026 [https://doi.org/10.3390/ani16071048]; 2026 [https://doi.org/10.47748/tjvr.1749917] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 5 | Baklagilde rizobiyum aşılama getirisinin toprak azotuna göre değişimi | 0/50 (0 derleme) | 0/50 | — | taranan kayıtlarda yakın çalışma bulunamadı (özgünlük kanıtı değildir) |
| 6 | Örtüaltı domateste oksijen nanokabarcıklı damla sulama | 12/50 (0 derleme) | 0/2 | — | dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde |
| 7 | Tuzlu topraklarda pamukta mikro-nanokabarcıklı sulama | 3/50 (1 derleme) | 0/0 | — | dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde |
| 8 | Buğday çeşitlerinde doğal enfeksiyon altında verim kaybı taraması | 12/50 (0 derleme) | 1/7 | 2026 [https://doi.org/10.3390/biology15030244] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 9 | Etlik piliçte düşük dozlu probiyotik ile yem dönüşüm oranı | 37/50 (1 derleme) | 7/50 | 2026 [https://doi.org/10.1007/s12602-026-10967-2]; 2026 [https://doi.org/10.1186/s12917-026-06057-8] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 10 | Mera–tahıl entegrasyonu | 10/50 (2 derleme) | 1/50 | 2019 [https://doi.org/10.1371/journal.pone.0217069] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 11 | Buğdayda kuraklık priming tohum uygulaması tarla denemesi | 13/50 (0 derleme) | 3/50 | 2024 [https://doi.org/10.29130/dubited.1213671]; 2023 [https://doi.org/10.7717/peerj.15126] | Türkiye'de yakın çalışma var: yerel tekrar ya da uyarlama niteliğinde |
| 12 | Narenciyede uçucu bileşik tabanlı erken teşhis | 5/50 (0 derleme) | 0/28 | — | dünyada yakın çalışma var, Türkiye kurumlu bulunamadı: aktarım/doğrulama niteliğinde |
## Projelere etkisi (öneri, editör kararı)

- **Proje 4 (termal mastitis):** Türkiye'de doğrudan benzer çalışmalar var (2021, 2026). Proje yeni bir yöntem olarak değil, bu çalışmaların bağımsız ve çok işletmeli doğrulaması olarak çerçevelenmeli.
- **Projeler 2, 10, 11:** Türkiye'de yakın çalışma var. Önce bu çalışmaların sonuçları okunmalı; proje farkı (bölge, ürün, yöntem) açıkça yazılmalı.
- **Projeler 1, 3, 6, 7, 12:** Dünyada yakın çalışma var, Türkiye kurumlu bulunamadı. Bunlar "aktarım ve yerel doğrulama" projesidir; yenilik iddiası yalnız patent taramasından sonra değerlendirilebilir.
  - Proje 7'de Türkiye araması hiç kayıt döndürmedi (0/0): sorgu Türkiye için ölçülemedi sayılmalı.
- **Proje 5:** İki aramada da yakın çalışma bulunamadı. Bu, sorgunun dar olduğunu da gösterebilir; elle literatür taraması gerekir.

## Patent taraması için gereken editör adımları

`config/patent_kanallari.json` ve `app/patent_kanallari.py` hazır, ama dört kanal kapalı. Bir kanalın açılması için:

1. Editör kanalın kullanım koşullarını okur ve onaylar: `lisans_dogrulandi: true`.
2. Ücretsiz kayıtla alınan anahtar, editör tarafından doğrudan sunucudaki dosyaya konur (ör. `/etc/agroengine/epo-ops-key`).
   - Anahtar sohbete, depoya ya da günlüğe yazılmaz.
   - Claude anahtar istemez.
3. `etkin: true` yapılır.
4. Açık kanal için sunucu sorgu istemcisi (`sorgula`) henüz bağlı değil. EPO OPS için OAuth istemcisi ayrı PR olarak yazılmalı; ilk gerçek yanıt editör incelemesinden geçer.

Ücretli hizmet açılmaz. WIPO PATENTSCOPE web hizmeti ücretli olabileceği için bağlanmaz.
