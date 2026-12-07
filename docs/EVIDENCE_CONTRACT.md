# Ortak kanıt sözleşmesi

Bütün motorların hazineye yazdığı kayıtlar aynı sözleşmeye uyar. Mevcut tablolar korunur (yeniden yazılmaz); sözleşme alanlarının hangi sütunda olduğu aşağıda gösterilir. Uyum her çalışmada `run_ledger` → `evidence_contract` ile ölçülür (`app/engine_registry.py`); uymayan kayıt sayısı ve örnekleri raporlanır.

## Alanlar
| Alan | Anlam | Zorunlu |
|---|---|---|
| kaynak | https adresi (kaynaksız kayıt yok; yalnızca sistemin kendi ölçümü ve editör kararı hariç) | evet |
| kaynaktaki yer | tablo/satır/sütun ya da sayfa (sayısal değerlerde) | sayısal değerde evet |
| tarih / dönem | gözlem dönemi ve kaydın alındığı zaman | evet |
| bölge / ülke, dil | `Türkiye`, ülke adı; kaynak dili | bilinen yerde |
| birim | sayısal değerde birim (dönüştürülmez) | sayısal değerde evet |
| AGROVOC | ürün/hayvan kavram kimlikleri (`c_8373`) | ürün varsa |
| doğrulama durumu | `varsayım` · `aday` · `künye` · `doğrulandı` · `editör onaylı` | evet |
| köken motor | kaydı üreten motor (`origin`) | evet |
| geçmiş | sürümler silinmez; değişiklik yeni sürüm ya da `last_seen`/`last_checked` | evet |

Doğrulama durumu kuralları: Yapay zekâ çıktısı ve sözlük/arama sonucu en çok `aday` olabilir. Bilimsel motorun yayını `künye`dir (bulgu okunmadı). `doğrulandı` yalnızca iki bağımsız ölçüm ya da PDF tablosuyla birebir eşleşmede; `editör onaylı` yalnızca editör kararıyla. Kaynaksız sayı kaydedilmez.

## Tablolara eşleme ve ölçülen kurallar
| Tablo | Kaynak | Doğrulama durumu | Ölçülen kural |
|---|---|---|---|
| knowledge_entries | `sources` | `origin` + payload (`verification`) | kaynak zorunlu türlerde boş değil; tüm kaynaklar https; `origin=science` kayıtları `künye` |
| intake_versions | payload `url` | aday (haber) | adres http(s) |
| indicator_observations | payload `source`, `source_record`, `unit` | elle girilen/FAOSTAT gözlemi | https kaynak, kaynaktaki yer ve birim dolu |
| indicator_verifications | `source`, `source_record` | `doğrulandı` / `uyuşmuyor` / `aday` | https kaynak, kaynaktaki yer dolu |
| turkey_candidates | `url` | aday | adres http(s) |
| cost_observations | `source` | `aday` (editör onayıyla `production_cost`) | https kaynak, birim dolu, durum `aday` |
| analysis_queue | — | `done` görevin sonucu saklı | tamamlanan görevde sonuç dolu |
