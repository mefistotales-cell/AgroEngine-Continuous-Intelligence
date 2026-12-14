# Bilimsel tam metin kanıt katmanı

Docling burada yalnız bir PDF okuyucu değildir: AgroEngine'in **bilimsel kanıt çıkarma katmanıdır**. Hakemli yayının künyesi
ve lisansı doğrulandıktan sonra tam metin okunur; yöntem, deney koşulları, sonuçlar ve sınırlılıklar kaynağının sayfası ve
tablosuyla birlikte ortak bilgi hazinesine sürümlü yazılır. Yeni veritabanı, ayrı motor ya da paralel hazine yoktur.

Modül: `app/comparison/science_fulltext.py` · Yapılandırma: `config/bilim_tam_metin.json` (şema:
`config/schemas/bilim_tam_metin.schema.json`) · Testler: `tests/test_science_fulltext.py`

## Çalışma sırası

| Adım | Ne yapılır | Nerede |
|---|---|---|
| 1. OpenAlex ve Crossref | DOI, yazar, geri çekme ve lisans doğrulaması | `science.py` (`complete_citations`, `fulltext_access`) |
| 2. Tam metin erişimi | İşlenebilir (`fulltext.processable`) ve geri çekilmemiş yayın: önce CC lisanslı, sonra lisansı belirtilmemiş ya da CC dışı açık erişim (yalnız bilgi; `lisans_kurali`). **Önce resmî kanal:** Europe PMC açık erişim alt kümesi, JATS XML (REST API; robots.txt ve 10 sn Crawl-Delay). **Yedek:** izinli alan adındaki yayıncı PDF'i (HTTPS, robots.txt, boyut, `%PDF`, SHA-256) | `epmc_lookup`, `jats_fetch`, `Polite`; `download` (`robots_gate`, `source_files.fetch`) |
| 3. Yapı | JATS: `sec`/`sec-type`, `abstract`, `table-wrap` etiketleri (defusedxml); konum bölüm/tablo kimliği. PDF: Docling ile metin, başlık, tablo, sayfa (OCR kapalı) | `blocks_from_jats`; `convert`, `blocks_from_docling` |
| 4. Bilimsel ayrıştırma | Bölümler; tasarım, örneklem, kontrol grubu, deney koşulları, istatistik yöntemi; sayısal sonuç cümleleri; sınırlılıklar | `analyse` (kural tabanlı) |
| 5. Kanıt doğrulama | Sonuç cümlesindeki sayılar belgenin tablolarında aranır: tablo, sayfa, satır, sütun | `table_matches` |
| 6. Ortak bilgi hazinesi | `science-fulltext.json` → `knowledge` aynı anahtarın yeni sürümü | `run`, `knowledge.merge_science` |
| 7. Araştırma motorları | İncelenmiş kanıtı konu etiketiyle okuma noktası | `bulgular(archive, subject, min_level)` |

## Bilimsel düzey (B0–B6)

Düzey yalnız inceleme gerçekten yapıldığında yükselir, hiçbir zaman düşmez:

- **B2** — özet bölümü tam metinde bulundu ve okundu.
- **B3** — yöntem bölümü bulundu; deney tasarımı ile örneklem ya da kontrol grubu kaynak alıntısıyla çıkarıldı.
- **B4** — otomatik verilmez. B3 kaydında en az bir sayısal sonuç tabloyla eşleşti ve istatistik yöntemi bulunduysa
  `b4_candidate: true` yazılır; B4'ü editör onaylar.
- **B5, B6** — bu katmanda üretilmez (bağımsız araştırmalarla karşılaştırma ve Türkiye saha kanıtı gerekir).

Yalnız başlığı ya da DOI'si bulunan yayın tam metni incelenmiş sayılmaz. Tam metnin bulunması tek başına B3 değildir.

## Kayıt (`evidence` alanı)

`status` (`incelendi` | `erişilemedi`), `reason`, `channel`, `source_url`, `pmcid`, `channel_license`, `pdf_url`, `sha256`, `bytes`, `pages` (JATS: boş), `license`, `reuse`, `checked`,
`method` (Europe PMC JATS XML ya da Docling sürümü + "kural tabanlı ayrıştırma (yapay zekâ yok)"), `sections_found`, `abstract`,
`methods` {`section_found`, `design`, `sample`, `control`, `conditions`, `statistics`}, `results` [{`text`, `page`, `section`,
`numbers`, `table_match`, `match`}], `limitations`, `tables`, `level`, `level_reason`, `b4_candidate`.

Her öğe özgün dilde, değiştirilmemiş kısa alıntıdır (en çok 300 karakter) ve sayfa numarası taşır. Çeviri, özet ya da yapay
zekâ yorumu bu alana yazılmaz; ileride eklenecek Türkçe açıklama ayrı alanda tutulur. Tablo içeriği hazineye yazılmaz;
yalnız eşleşen değerin tablo, sayfa, satır ve sütun yeri yazılır.

## Lisans, erişim ve depolama

- **Lisans kuralı, editör kararı (13 Aralık 2026; `config/bilim_tam_metin.json` → `lisans_kurali`):** açık erişimli ve robots.txt'nin izin verdiği yayınlar işlenir, CC lisanslılar önce. Lisansı belirtilmemiş ya da CC dışı lisanslı açık erişim yalnız bilgi çıkarımı için işlenir; kayıtta `usage: yalniz_bilgi` ve "lisans: belirtilmemiş; kullanım: yalnız bilgi" yazar. Kapalı erişim, robots yasağı ve PDF yerine giriş sayfası işlenmez. Kullanım yalnız bilgidir (bulgu, sayı, yöntem, künye): yayın, yeniden dağıtım ve ticari kullanım yok; siteye giden taslakta yalnız bulgu, sayı ve kaynak bağlantısı, editör onayıyla. Aşağıdaki "yalnız CC" maddesi bu karardan önceki kuraldır.
- Yalnız OpenAlex'in CC lisansı bildirdiği açık erişimli yayınlar işlenir. ND lisanslılar analiz edilir; kısa alıntı özgün
  hâliyle kalır, çeviri ve türev yayımlanmaz. Lisanssız ya da yayıncıya özgü açık metinler işlenmez.
- Europe PMC, açık erişim tam metinlerin metin madenciliği için sunulduğu resmî kanaldır; JATS XML'de bölümler, özet ve
  tablolar etiketlidir (PDF'ten daha güvenilir yapı, model ve GPU gerekmez). Kayıtta `channel`, `pmcid`, `source_url`,
  `channel_license` yazılır. Europe PMC sorgulanamazsa PDF'i olmayan kayıt o çalışmada sürümlenmez (yanlış "kanal yok" yazılmaz).
- Ham PDF yalnız yerel önbellekte (`--cache`, ör. `data/tam_metin_pdf/`, gitignore'da) kalır; depoya ve `data` dalına girmez.
- Erişim engeli aşılmaz: robots.txt izin vermiyorsa, yayıncı reddediyorsa (ör. HTTP 403) ya da PDF yerine engel/giriş sayfası
  dönüyorsa kayıt `erişilemedi` ve nedeniyle sürümlenir; 30 gün sonra bir kez daha denenir.
- PDF ayrıştırılamazsa kayıt sürümlenmez; sonraki çalışmada yeniden denenir.
- İzinli alan adı listesi bilerek dardır; yeni yayıncı eklemek bir yapılandırma değişikliğidir (PR ile, robots ve koşulları
  denetlenerek).

## Çalıştırma

```
pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements-pdf.txt
python -m app.comparison.science_fulltext pilot-output --archive pilot-output/research.duckdb --cache data/tam_metin_pdf --limit 5
python -m app.knowledge pilot-output   # science-fulltext.json varsa aynı anahtarın yeni sürümü olarak saklar
```

Docling ağır olduğu için (torch, model dosyaları) pilot iş akışına (`source-intake`) eklenmedi. İş akışı bağlantısı
14 Aralık 2026 13.50 TSİ dondurmasından sonra ayrı bir adım olarak yapılacak; `data` dalına yazan tek yazar kuralı korunur.

## Gerçek deneme (10 Aralık 2026, arşiv kopyası, 72 CC lisanslı yayın)

| | Yalnız yayıncı PDF'i | Önce Europe PMC (JATS), sonra PDF |
|---|---|---|
| İncelendi | 8 | 17 (Europe PMC 15, PDF 2) |
| B3 / B2 / yükselmedi | 2 / 2 / 4 | 8 / 7 / 2 |
| B4 adayı (editör onayı bekler) | 0 | 1 |
| Tabloyla eşleşen sonuç cümlesi | 10 | 18 |
| Erişilemedi (engel aşılmadı) | 32 | 55: 28 resmî açık kanal yok, 27 yayıncı reddetti / robots |

- Europe PMC, tarım ve gıda dergilerinde biyomedikal dergiler kadar geniş değil: 72 yayından 15'inin açık erişim tam metni orada.
  Agronomi ve tarım ekonomisi dergilerinin (MDPI Agriculture, Cambridge, Wiley tarım ekonomisi) çoğu yok.
- Europe PMC sunucusu yavaş (tam metin yanıtı 36-66 sn) ve zaman zaman HTTP 500 hata sayfası döndürüyor; bir kez yeniden denenir,
  olmazsa kayıt sürümlenmez ve sonraki çalışmada yeniden denenir.
- Süre: ilk çalışma 868 sn (72 kayıt), RSS 2,4 GB (Docling yalnız PDF'te yüklenir). Çalışma başına 10 kayıt (`per_run`).
- Hazineye 72 sürüm (188 KB yük); sıkıştırmadan sonra arşiv 81,80 MB.

Sıradaki resmî kanal adayları (ayrı karar): DOAJ ve OpenAlex'in açık erişim konumları üzerinden yayıncının kendi JATS/XML
uç noktaları; CORE (API anahtarı gerektirir, bu yüzden editör kararı); kurumsal arşivler (OAI-PMH).

## Geniş gerçek makale sınaması (10 Aralık 2026)

`scripts/bilim_sinama.py` ile Europe PMC'den 20 konu için açık erişimli (lisansı uygun) 70 makale seçildi; 68'inin JATS tam metni işlendi, 2'si Europe PMC HTTP 500 verdi (sayılmadı). Ham metinler depoya konmadı; yalnız ölçümler kullanıldı.

| Ölçüt | İlk çalıştırma | Başlık düzeltmesinden sonra |
|---|---|---|
| Yöntem bölümü bulundu | %79,4 | %86,8 |
| Deney tasarımı | %25,0 | %25,0 |
| Örneklem / tekrar | %52,9 | %51,5 |
| Kontrol grubu | %5,9 | %5,9 |
| Deneme koşulları | %73,5 | %69,1 |
| İstatistik | %45,6 | %45,6 |
| Sonuç bölümü | %86,8 | %85,3 |
| Tablodan sonuç | %47,1 | %44,1 |
| Sınırlılık | %47,1 | %47,1 |

Düzey dağılımı: B3 9, B2 58, yükseltilmeyen 1; B4 adayı 6 → 5.

Bulunan hatalar ve düzeltmeler:
- Başlık numarası silinirken `Introduction`un baştaki "I" harfi Roma rakamı sanılıyordu; giriş bölümü hiç tanınmıyor, giriş metni özete ekleniyordu. Bu yüzden girişte aktarılan başka çalışmaların sonuçları makalenin kendi sonucu gibi sayılabiliyordu (B4 adaylarındaki düşüş bundan). Desen düzeltildi, regresyon testi eklendi.
- Beyan başlıkları (veri erişimi, etik kurul, onam, çıkar çatışması, kısaltmalar, ek bilgiler, yayıncı notu, üretken YZ beyanı) kaynakça/ek sayılır; yöntem ve giriş için mühendislik makalelerindeki başlık çeşitleri eklendi.

Açık kalan: deney tasarımı oranının düşüklüğü (%25) büyük ölçüde tarla denemesi kalıplarının (tesadüf blokları, faktöriyel vb.) mühendislik ve makine öğrenmesi makalelerinde bulunmamasından kaynaklanıyor; bu makaleler B2'de kalıyor. Bu, kanıt düzeyini düşük tutan güvenli taraftaki bir hatadır; kalıplar elle örnek denetimi yapılmadan genişletilmedi.
