# Kalite kapıları (v8)

Her push ve PR'da `Core tests` iş akışı çalışır:

| Kapı | Ne yapar | Nerede |
|---|---|---|
| Ruff | Sözdizimi hataları ve pyflakes kuralları; mevcut borç (`F401`, `F403`, `F405`) geçici olarak hariç | `ruff.toml` |
| Testler | Tüm pytest testleri | `tests/` |
| Şema doğrulaması | `config/*.json` dosyaları `config/schemas/` şemalarına uymalı; etkin kaynakta RSS veya site haritası adresi zorunlu; `publish_enabled` yapılandırmayla açılamaz | `tests/test_config_schemas.py` |
| Test kapsamı | `app/` kapsam oranı %72 alt sınırının altına düşemez (6 Aralık 2026 ölçümü: %73) | `.github/workflows/test.yml` (`--cov-fail-under`) |
| Sabit sürümler | Tüm GitHub Actions adımları commit SHA'sına sabitli; geliştirme araçları `requirements-dev.txt` içinde sabit sürümlü | `.github/workflows/`, `requirements-dev.txt` |

Kurallar:
- Hariç tutulan ruff kuralları temizlendikçe `ignore` listesinden çıkarılır, listeye yeni kural eklenmez.
- Kapsam alt sınırı yalnızca yükseltilir.
- Yeni yapılandırma dosyası eklenirse şeması ve `CONFIGS` listesine kaydı aynı PR'da gelir.
- Action sürümü yükseltilirken yeni SHA ve sürüm yorumu birlikte güncellenir.
