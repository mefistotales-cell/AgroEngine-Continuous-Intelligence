# AgroEngine v7 — Aktarım raporu, 6 Aralık 2026

## Yerel doğrulama
- Orijinal ZIP: 45 dosya; temiz geçici klasöre açılarak `python -m pytest -q` çalıştırıldı: 35 passed in 0.28s.
- ZIP SHA-256: `300fd26027451711346bcc8c737fc72d4069c79ea1b7c948e399708d1739f525`.

## GitHub aktarımı
- Ana README ve dört proje belgesi ile 82 kayıtlı kaynak kataloğu bağlayıcı üzerinden aktarıldı ve yeniden okunarak kontrol edildi.
- Doğrudan Git aktarımı DNS hatası verdi (`Could not resolve host: github.com`). ZIP içeriği bağlayıcı tarafından okunamadı; kalan kod, Docker, test ve örnek dosyaları henüz depoya aktarılmadı. Depo çalıştırılabilir tam v7 sürümü değildir.
- Test sonucu yerel ZIP'e aittir, GitHub Actions veya canlı Cloudflare testi değildir.
- Üretim motorları ve sağlayıcılar kurulmadı; mevcut yayın deposuna veya Cloudflare'a değişiklik yapılmadı.
