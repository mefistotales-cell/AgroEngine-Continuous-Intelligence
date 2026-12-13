# Kusur ve doğrulama hazinesi (V4 §18)

Yeni veritabanı ya da servis yoktur. Kayıt mevcut `research.duckdb` içinde, `run_ledger` adımında tutulur.

## İki kaynak

| Kaynak | Nerede | Kim yazar | Ne olur |
|---|---|---|---|
| Editör kaydı | `config/kusurlar.json` (şema: `config/schemas/kusurlar.schema.json`) | PR ile, editör denetimiyle | V4 §18'in 19 alanı |
| Otomatik aday | `defect_log`, `kaynak='otomatik'` | `app/kusur_kaydi.adaylar` her çalışmada | Yalnız aday; kod, yapılandırma ya da doğrulanmış bilgi değiştirmez |

## Kurallar

- **Kapanış:** "kapandı" durumu için hepsi gerekir:
  - düzeltme PR'ı;
  - regresyon testi;
  - geçen yeniden doğrulama (tarih ve kanıtıyla);
  - editör onayı (bağlantıyla);
  - kapanış tarihi.
  - Şema eksik kapanışı reddeder. "doğrulama bekliyor" durumu da düzeltme PR'ı ister.
- **Kanıt:** Kayıt, depoda olmayan bir teste atıf yapamaz (`tests/test_kusur_kaydi.py::test_every_cited_regression_test_exists`). Kök neden bilinmiyorsa "bilinmiyor" yazılır.
- **Geçmiş:** `defect_log` ekleme-yalnızdır; `(kimlik, surum)` birincil anahtardır.
  - Kaydın içeriği değişince yeni sürüm eklenir; aynı içerik yeni sürüm almaz.
  - Yapılandırmadan çıkarılan kaydın geçmişi silinmez.
- **Otomatik adaylar:** Sorun bir sonraki çalışmada görülmezse aday kapanmaz; "artık gözlenmiyor" sürümü eklenir.

## Otomatik aday kuralları

| Kimlik | Kural | Öncelik |
|---|---|---|
| `A-bos-cagri-<sağlayıcı>` | Bu çalışmada en az 5 çağrı, 0 başarılı | P2 (gereksiz çağrı) |
| `A-kaynak-kapsami` | Çalışan kaynak oranı %95'in altında; neden dağılımı kanıtta | P2 (eksik kaynak kapsamı) |
| `A-kuyruk-bekleme` | Analiz kuyruğunda 48 saati aşan görev | P2 |
| `A-kanit-sozlesmesi-<tablo>` | Kanıt sözleşmesine uymayan kayıt | P2 |

## Görünüm

- **Çalışma özeti:** `run_ledger` özetinde `kusurlar` alanı yer alır: `yeni_surum` ve `adaylar` (kanıtıyla). Kusur kaydı hata verirse hata özete yazılır; çalışma düşmez, hata gizlenmez.
- **Sistem paneli:** Açık P0/P1 sayısını uyarı olarak gösterir. V4 §19'a göre bunlar açıkken sistem üretime hazır sayılmaz.
- **Sayım:** `app.kusur_kaydi.durum(db)` kaynak, öncelik ve açık/kapalı sayımını verir.

## Gerçek veri sınaması (11 Aralık 2026)

`data` dalı `d5c1b3e` kopyası üzerinde ölçüldü; üretim veritabanı değişmedi.

- 19 sürüm yazıldı: 13 editör kaydı ve 6 aday.
- **Adaylar:**
  - groq, mistral ve openrouter boş çağrı;
  - kaynak kapsamı 118/168;
  - kuyrukta 5 görev bekliyor;
  - `knowledge_entries` içinde 70 kayıt kanıt sözleşmesine uymuyor.
- **Durum sayımı:**
  - editör kaydı: P1 4 açık, P2 8 açık, P3 1 açık;
  - otomatik: P2 6 açık.

Başlangıç listesi: `docs/V4_BASLANGIC.md` §6.
