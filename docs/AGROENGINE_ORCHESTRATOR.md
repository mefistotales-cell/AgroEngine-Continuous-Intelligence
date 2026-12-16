# AgroEngine Orchestrator

Beş motorun işbirliği katmanı (`app/agroengine_orchestrator.py`). Yeni bir uzman motor değildir. Zeka tek motora bağlı değildir: her motor kendi sayacı, kuyruğu ve hata alanıyla tek başına da çalışır. Orchestrator yalnız işbirliğini yönetir.

## Neyin üstüne kuruldu

Aynı iş ikinci kez yazılmadı.

| Parça | Görevi | Bu katman ne yapmaz |
|---|---|---|
| `app/master_orchestrator.py` | Editöryal görev çizelgesi. Canlı motor çalıştırmaz, yayınlamaz. | Çizelgeyi değiştirmez |
| `app/arastirma_yurutucu.py` | Tek araştırma sorusunun 13 adımı. Bir motor düşerse diğerleri sürer. Sonucu `grafa_isle` ile çizelgeye işler. | 13 adımı kopyalamaz |
| `app/motor_zarfi.py` | Görev ve kanıt zarfı. Ölçülmeyen alan null, başarı kanıtsız yazılmaz. | Zarf alanlarını çoğaltmaz |
| `config/hazine_sinif.json`, `app/hazine_duzen.py` | Her kaydı tek tek sınıflar, tam bir motora yazar. İlgisiz kayıt karantinaya alınır, silinmez. | Sınıf uydurmaz |
| `app/motor_hatti.py` | Çıktıyı sözleşmedeki her tüketiciye ayrı iş yapar. | Kuyruğu ikinci kez kurmaz |

V10 belgesindeki (`docs/ARCHITECTURE_V10.md`) orchestrator satırı durur. LangGraph hâlâ C aşamasındadır; bu katman onu eklemez.

## Beş motor

| Motor | Modül | Tek başına |
|---|---|---|
| Ortak muhakeme | `app.arastirma_yurutucu` | Bir sorunun 13 adımı |
| Agtech araştırma | `app.agtech` | Teknoloji keşfi |
| Hayvancılık araştırması | `app.hayvancilik` | Hayvancılık kayıtları |
| Ekonomik veri | `app.economics` | Maliyet ve fizibilite |
| Bölgesel ürün takvimleri | `app.ekim_dikim` | 81 il ekim ve dikim |

Kapsam `config/il_merkezleri.json` içindeki il adlarıdır. Sayı 81 ise kapsam `turkiye_81_il` yazılır.

## Nasıl koordine eder

1. **Dağıtım.** Her görev `hazine_sinif.json` içindeki `gorev_motor` ile bir motora gider. Listede yoksa ortak muhakemeye yazılır (`gorev_sozlesmede_yok`). Atlanmaz.
2. **Devir.** Sınıfın `girdi` listesindeki her tüketici için ayrı iş açılır. Ekonomik maliyet kaydı hem ortak muhakemenin hem agtech'in girdisidir.
3. **Ortak bellek.** Sonuçlar `ortak_bellek` tablosuna motor, anahtar, alan, değer ve kaynak ile yazılır. Bir motorun satırı diğerini silmez.
4. **Çapraz denetim.** Aynı anahtar ve alanda değerler farklıysa çelişki yazılır. `puan` null kalır.
5. **Akış.** Sözleşme kenarları üreticiden tüketiciye gider. Eşzamanlılık en çok 5. Her işin süre sınırı vardır. Kontrol noktası işin durumunu kaydeder; biten iş yeniden koşulmaz, kalan iş düşmez.
6. **Hata.** Bir motor hata verirse yeniden denenir. Yine düşerse o iş `basarisiz` kalır. Diğer motorların işi sürer.
7. **Rapor.** Tek metin: motor sayımı, çelişki, Atlananlar.

## Yayın kapısı ve atlanmayan kayıt

`main`'e birleştirme ve sunucu kurulumu ancak GitHub yayını çıktıktan, editör onayladıktan sonra o etiketle yapılır. Yayından önce birleştirme ve kurulum yoktur.

Tarama, sınıflama, motor ataması ve devirde her kayıt tek tek işlenir. Atlanan varsa **Atlananlar** bölümünde neden ve sayı yazılır. Yoksa `yok, 0`. İşlenen + atlanan = giren. Sayım tutmazsa çalışma başarılı sayılmaz.

Döngü artık indeks kuyruğunu boşuna işaretlemez. `devir` depodaki kayıtları sözleşmeye göre tüketir:

- Ekonomik veri: `config/agroengine_girdi_fiyatlari.json` ve `datasets/pazar/borsa_fiyatlari.csv` fiyatı ortak muhakeme ve agtech'e gider.
- Bölgesel takvim: `config/ekim_dikim_takvimi.json` ekim penceresi ortak muhakeme, hayvancılık ve ekonomik veriye gider. Hayvancılık yalnız yem dosyasındaki adla eşleşen ürünü kullanır.
- Hayvancılık: `datasets/hayvancilik/yem_besin_degerleri.csv` ölçülmüş besin değeri ekonomik veriye gider. Talep miktarı bu dosyada yoktur; `olculemedi` yazılır.

Her kayıt tüketilir ya da neden koduyla reddedilir. Ortak bellek tek yazıcı kuyruğundadır (WAL, busy_timeout). Kilit beklemesi ve 5x5 matris `devir-matrisi.json` içindedir. Sunucu paketi bu dosyayı `devir_matrisi` alanıyla taşır.

```
python -m app.agroengine_orchestrator devir --cikti KLASOR --es-zamanli 5 --bellek ortak-bellek.sqlite
```
