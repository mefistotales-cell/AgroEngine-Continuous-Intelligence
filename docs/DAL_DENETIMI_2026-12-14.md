# Dal denetimi — 14 Aralık 2026

V7 Geliştirme talimatı 1, Aşama 1 / İş 2. Karşılaştırma tabanı: `origin/main` (14 Aralık 2026 akşamı). Yöntem: `git rev-list --left-right --count main...dal`, `git cherry main dal` (yamanın main'de olup olmadığı), dalın birleşme tabanından bu yana değiştirdiği her dosya için main'deki içerikle karşılaştırma ve **dalın eklediği satırların main'de birebir bulunup bulunmadığı** (8 karakterden uzun satırlar). PR'lar `gh pr list --head <dal> --state all` ile.

Bu belge yalnız listeler. Hiçbir dal birleştirilmedi; doğrulanmış eksikler sonraki aşamada ayrı PR'larla taşınır.

## Özet tablo

| Dal | main'in önünde / gerisinde | PR | Dalın eklediği satırlardan main'de olmayan | Sonuç |
|---|---|---|---|---|
| ai/claude/development-gaps | 2 / 369 | #52 birleşti (7 Ara) | `app/comparison/gaps.py` 9 satır | Taşınacak yok (main sonradan yeniden yazdı) |
| ai/claude/bilim-hazine | 2 / 24 | #458 kapalı; aynı değişiklik #460 ile birleşti | 0 | Taşınacak yok |
| ai/claude/maliyet-hatti-kaynaklar | 1 / 255 | #200 kapalı | kod 0; yalnız eski MODULES.md satırı | Taşınacak yok (özellikler main'de) |
| ai/claude/ekim-takvimi-66-il | 2 / 206 | #248 birleşti (9 Ara) | `docs/MGM_VERI_TALEBI.md` 1 satır; eski MODULES.md satırı | 1 belge satırı adayı |
| ai/claude/era5-saatlik-manifest-132 | 2 / 126 | #335 birleşti; denetim sonucu #341 ile | 0 (yalnız eski MODULES.md satırı) | Taşınacak yok |
| ai/research/global-solutions-20 | 3 / 34 | #433 kapalı; tek commit 9d3361f ile main'de | betikte eski sürüm farkı; `config/arastirma_dersleri.json` 2 satır | 1 ders adayı (editör onayı bekliyor) |
| ai/codex/mza-arastirma-gundemi | 0 / 316 | — | dalın main'de olmayan commit'i yok | Taşınacak yok |
| ai/chatgpt/ham-veri-hazinesi | 6 / 130 | #324 birleşti; #329 kapalı | `docs/HAM_VERI_HAZINESI.md` 171 satır | **Doğrulanmış eksik (belge)** |

## Dal ayrıntıları

### ai/claude/development-gaps
- `git cherry`: 2 commit'in ikisi de main'de (`-`).
- `app/comparison/gaps.py`: dalda olup main'de olmayan 9 satır, kümeleme açıklaması ve eski döngü. Main'deki `practice_gaps(comparisons, candidates, links=())` daha yeni ve dalın imzasını kapsıyor. `tests/test_comparison_gaps.py` dalının eklediği 19 satırın tamamı main'de.
- Taşınmamış kod, veri, test: yok.

### ai/claude/bilim-hazine
- 2 commit main'de yama olarak yok (`+`), ama eklenen satırların hepsi main'de: `app/arastirma_yurutucu.py` (120/120), `app/comparison/science_fulltext.py` (8/8), `app/derin_arastirma.py` (3/3), `tests/test_arastirma_yurutucu.py` (78/78), `tests/test_science_fulltext.py` (11/11). Main'de 1c6bc86 "(#458 …)" ve #460 olarak yeniden kuruldu.
- #458 açık değil; kapatma notu: "aynı değişiklik #460 olarak birleşti".
- Taşınmamış: yok.

### ai/claude/maliyet-hatti-kaynaklar
- 1 commit (16d6b79) yama olarak main'de yok; ama `app/cost_discovery.py` (33/33), `config/cost_sources.json` (14/14), `config/schemas/cost_sources.schema.json` (31/31), `tests/test_cost_discovery.py` (52/52) satırlarının tamamı main'de. Main'deki sürüm 474+ satır daha ileri.
- Main'de olmayan tek satır MODULES.md'deki eski `cost_discovery` satırı; main'deki satır daha güncel.
- Taşınmamış: yok.

### ai/claude/ekim-takvimi-66-il
- 2 commit main'de. Takvim JSON (1718/1718), şema (582/582), test (14/14), belge (10/10) main'de.
- Main'de olmayan: `docs/MGM_VERI_TALEBI.md`'de "Çim minimumu: açık günlük seri bulunmadı. 'Frost Calendar of Turkey' (81 istasyon, 1978–2012, 10 cm çim minimumu) yalnız ilk/son eşik tarihleri…" satırı. Main'deki aynı bölüm sonradan değişmiş; satırın hâlâ doğru olup olmadığı kaynağıyla yeniden okunmadan taşınmamalı.
- Taşıma adayı: 1 belge satırı (kaynak yeniden doğrulanınca).

### ai/claude/era5-saatlik-manifest-132
- Denetim CSV'si (133/133), manifest (389/389), test main'de (#341, 0bc817e).
- Taşınmamış: yok.

### ai/research/global-solutions-20
- 3 commit yama olarak main'de değil, ama raporlar, ham JSON, `config/global_cozumler20.json`, `scripts/global_cozumler20_rapor.py` ve testlerin hepsi main'de birebir var (9d3361f, "tek commit, kişisel veri içermez").
- `scripts/global_cozumler20.py`: dalda olup main'de olmayan 59 satır, betiğin **eski** sürümü (`desen`, `kucuk`, eski `tam_metin` imzası). Main'deki sürüm hafıza, verim ve şekil özeti ekleriyle daha yeni; `kisisel_temizle` main'de başka modülden geliyor. Taşınacak kod yok.
- `config/arastirma_dersleri.json`: 2 satırlık ders adayı (gönderme zamiriyle başlayan cümlede ilişki denetimi önceki cümleyle birlikte). Dalın kendi notu "Editör onayı bekliyor". Onay olmadan taşınmaz.
- **Uyarı:** ara commit 6b24fcd, maskelemeden önce iki makale yazarının e-posta adresini içeriyor (#433 açıklaması). Bu dal hiçbir zaman olduğu gibi birleştirilmemeli.

### ai/codex/mza-arastirma-gundemi
- Main'in 316 commit gerisinde, önünde commit yok. Dalın bütün içeriği main'de.
- Taşınmamış: yok.

### ai/chatgpt/ham-veri-hazinesi
- 5 commit main'de yok. #324 (yalnız teslimat ve arşivleme) birleşti; #329 (USDA FDC lisans doğrulaması ve eksik listesi, taslak) birleşmeden kapandı.
- `docs/HAM_VERI_HAZINESI.md`: dalın eklediği 171 satırın hiçbiri main'de yok (main'deki dosya 38 satır). İçerik: USDA FoodData Central lisansı (CC0 1.0, kaynak fdc.nal.usda.gov/api-guide "Licensing", 11 Aralık 2026), resmî indirme sayfasındaki 156 ZIP'in SHA-256 envanteri, eksik sürüm listesi, ilk Release eki (csv 2026-10-29), Release `veri-usda-fdc` henüz oluşturulmadı notu.
- Bu bir **doğrulanmış eksik**: yalnız belge, kod ya da veri değil. Taşınmadan önce lisans ve 156 ZIP sayısı kaynağından yeniden okunmalı (dalın ölçümü 11 Aralık'ta yapılmış).

## Doğrulanmış eksikler (sonraki aşamada ayrı PR)

1. `docs/HAM_VERI_HAZINESI.md` USDA FDC bölümü (ai/chatgpt/ham-veri-hazinesi, 171 satır). Önce fdc.nal.usda.gov lisans ve indirme sayfası yeniden okunur.
2. `docs/MGM_VERI_TALEBI.md` çim minimumu satırı (ai/claude/ekim-takvimi-66-il, 1 satır). Önce kaynak yeniden okunur.
3. `config/arastirma_dersleri.json` ders adayı (ai/research/global-solutions-20, 2 satır). Yalnız editör onayıyla.

Kod ve test açığı bulunmadı. Bütün dalların MODULES.md farkı, main'in o satırları sonradan güncellemesinden kaynaklanıyor.

## Önerilen dal temizliği (editör kararı, bu PR'da yapılmadı)

Taşınacak içeriği kalmayan dallar: development-gaps, bilim-hazine, maliyet-hatti-kaynaklar, era5-saatlik-manifest-132, mza-arastirma-gundemi. Silme geri alınamaz; yalnız editör onayıyla.
