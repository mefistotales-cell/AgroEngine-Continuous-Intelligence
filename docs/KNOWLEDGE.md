# Kalıcı bilgi birikimi

Amaç: her araştırma sıfırdan başlamasın. Bilgi `data` dalındaki `archive/research.duckdb` içinde, `knowledge_entries` tablosunda saklanır (`app/knowledge.py`).

## Kurallar
- **Sürümlü, silinmez.** Kayıt anahtarı (`kind`, `key`) aynı kalır; içerik değişirse yeni sürüm eklenir, eski sürüm arşivde kalır. Birleştirme `INSERT OR IGNORE` ile yapılır.
- **Kaynak zorunlu.** Sistemin kendi ölçtüğü kaynak güvenilirliği, öneri durumu ve editör kayıtları dışında her kayıt en az bir `https` kaynağı ister. Kaynaksız sayı girilmez.
- **Yayın yok.**

## Bilgi türleri
| Tür | Nasıl dolar |
|---|---|
| Teknoloji (`technology`) | `config/knowledge_entries.json` (araştırma/editör) |
| Politika ve destek (`policy`) | aynı dosya |
| Araştırma ve saha denemesi (`research`) | aynı dosya; başlangıçta 5 kaynaklı kayıt |
| Üretim maliyeti (`production_cost`) | aynı dosya; değer, birim, para birimi, dönem zorunlu |
| Yatırım (`investment`) | aynı dosya; sonuç: başarılı / başarısız / sürüyor / belirsiz |
| Türkiye eksiği (`institutional_gap`) | otomatik: her çalışmada eksik raporundan |
| Editör düzeltmesi (`editor_correction`) | otomatik: `reviewed-evidence` onayları; ek düzeltmeler dosyaya girilir |
| Öneri ve sonucu (`recommendation_outcome`) | otomatik: öneri kartları; uygulama sonucu (pilot, başarılı, başarısız…) dosyaya girilir |
| Gelişme / haber (`development`) | otomatik: her çalışmada okunan her tarım ve hayvancılık haberi; temalar: hububat, hayvancılık, endüstri bitkileri, meyve ve sebze, teknoloji, makine ve alet, hammadde ve girdi, kredi ve finans, politika ve destek, bilim ve araştırma, piyasa, dış ticaret; dünya haberinde Türkiye karşılığı var/bulunamadı |
| Kaynak güvenilirliği (`source_reliability`) | otomatik: kaynak erişim sonucu ve ulusal verilerle tutarlılık |

## Kullanım
Taslak brifi, aynı ürünle ilgili en son kayıtları ve kanıt kaynaklarının tutarlılık geçmişini `prior_knowledge` olarak modele verir. Model bu bilgiyi arka plan olarak kullanır; oradaki sayıları yalnızca brif olgularında ya da onaylı alıntılarda da geçiyorsa yazabilir (taslak denetimi aksi hâlde reddeder).
