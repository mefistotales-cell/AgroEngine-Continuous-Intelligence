# İstasyon verisi: açık alternatifler

Kontrol: 2026-12-09. MGM dilekçesi `docs/MGM_VERI_TALEBI.md` içinde durur; gönderilmedi. Bu not, dilekçe sonuçlanmadan kullanılabilecek açık yolları kaydeder. Sayılar indirilen dosyadan veya depodaki tablodan sayıldı. Eksik olan uydurulmadı.

İstenen değişkenler: Tmax, Tmin, Tmean, yağış, bağıl nem, rüzgâr, güneşlenme veya radyasyon, çim minimumu, A sınıfı buharlaşma, kalite bayrağı. Dönem 2015–2025. Yer: Adana, Mersin, Hatay, Osmaniye (Tarsus, Ceyhan, Kozan), Malatya, sonra 81 il.

Ham kural: lisans kamu deposunda yeniden dağıtıma izin vermiyorsa ham dosya girmez. İzin verse bile bu PR ham Meteostat serisini koymaz; gerekçe aşağıda.

## Karşılaştırma

| Kaynak | Lisans (okunan) | 2015–2025 ve Çukurova | Gerçekten gelen değişken | Bu PR |
|---|---|---|---|---|
| NOAA ISD + GHCN-Daily (#231) | ABD kamu verisi; WMO Res. 40 doğrulanmadı | GHCN: Mersin 17340 dolu; Adana'da İncirlik 17350, 360 gün; Hatay'da İskenderun 17370. Malatya/Bölge 17199 için 2015–2025 gün sayısı 0. Tarsus, Ceyhan, Kozan, Osmaniye bu listede yok. ISD işlenmiş seri: Adana 17352 ve Mersin 17340 | İşlenen çıktı: Tmax, Tmin, Tmean, yağış. GHCN kodu yalnız TMAX, TMIN, TAVG, PRCP alır; kalite bayraklı değer atılır. Nem, rüzgâr, güneş, çim minimumu, buharlaşma bu çıktıda yok | Yeni kopya yok |
| Meteostat günlük | CC BY 4.0, https://meteostat.net/docs/license (2026-12-09). Atıfla paylaşım serbest. Eski CC BY-NC metni bu sayfada yok | Adana 17352: 2015, 2024, 2025 dosyaları HTTP 200. Mersin 17340: 2024 HTTP 200. Tarsus 17978 ve Malatya 17199: 2024 HTTP 404 | Dosyada temp, tmin, tmax, rhum, prcp, wspd, pres, cldc. tsun, çim minimumu, buharlaşma, kalite bayrağı yok. Köken `_source` sütununda | Kapsam sayımı. Ham yok |
| OGIMET | Lisans sayfası metin tablosunu bağlantı şartıyla kullanmaya izin verir. Açık veri lisansı değil | İstenmedi | SYNOP özeti. Yer minimum grubu olup olmadığı bakılmadı | Çekim yok |
| ECA&D | Ticari olmayan araştırma ve eğitim. Ham serinin kamu deposunda paylaşımı yazmıyor | Türkiye dökümü okunmadı | Politika günlük gözlem der. Dosya alınmadı | Çekim yok |
| TARBİL | Lisans bulunamadı | Açık indirme yok | 2019 çalıştay raporu 440 istasyon, fenoloji, toprak nemi, yaprak nemi der. Günlük sıcaklık dosyası yok | Çekim yok |
| MOD11A1 V061 | CMR kaydında lisans alanı yok | time_start 2000-02-24. Karo indirilmedi. Özet, Terra gözleminin 1 Aralık 2026'da durduğunu yazar | Gece ve gündüz yer yüzeyi sıcaklığı, kalite kontrolü. Hava sıcaklığı değil | Kod yok |
| ERA5-Land kabuk sıcaklığı | CDS tanıtım sayfası CC-BY | 1950'den. İndirilmedi | `skin_temperature`, günlük minimum. Çim minimumu değil, vekil | İndirme kodu var, çalıştırılmadı |
| WMO OSCAR | Lisans okunamadı | İstek yok | Üstveri (koordinat, rakım). Gözlem değil | Çekim yok |

## Meteostat sayımı

Kaynak: `datasets/iklim/meteostat_kapsam_ornek.json`. Dosyalar `https://data.meteostat.net/daily/{yıl}/{istasyon}.csv.gz`. robots.txt Disallow içermiyor (2026-12-09). Bekleme 2 saniye.

Adana 17352, 2024 (366 gün, sha256 `048a81bfedd6…`):

- temp, rhum, wspd: 366 gün dolu, kaynak ağırlıkla `isd_lite`
- tmin ve tmax: 1 gün boş, kalanı `isd_lite` / `metar`
- prcp: 353 gün yalnız `metno_forecast`, 13 gün boş, gözlem 0
- pres ve cldc karışık; cldc'nin 12 günü yalnız tahmin

Adana 2015: prcp 365 günün hepsi boş. Sıcaklık `isd_lite`.

Adana 2025: prcp 357 gün yalnız `metno_forecast`.

Mersin 17340, 2024 (sha256 `49f89ddf2bfa…`):

- temp 303 gün `ghcnd`, 63 gün yalnız `metno_forecast`
- tmax 258 gün `ghcnd`, 103 gün tahmin, 5 gün boş
- prcp 296 gün `ghcnd`, 69 gün tahmin
- rhum, wspd, pres, cldc: 355 gün yalnız tahmin, 11 gün boş

`ghcnd` ve `isd_lite` NOAA arşivleridir. Meteostat burada yeni bir gözlem ağı değildir. Tahminle doldurulmuş hücre gözlem sayılmaz (`app/istasyon_meteostat.py`).

Tarsus 17978 ve GHCN'deki Malatya/Bölge 17199 bu adreste yok. Ceyhan ve Kozan numarası depoda doğrulanmadığı için istenmedi.

## Çekilmeyenler

OGIMET robots.txt: `User-agent: *` / `Disallow: /`. Otomatik istek yok. SYNOP yer minimumu bu yüzden doğrulanmadı.

OSCAR `oscar.wmo.int` robots.txt aynı yasağı koyuyor. Koordinat ve rakım oradan alınmadı.

ECA&D robots.txt HTTP 404 (depo kuralı bunu serbest sayar). Politika PDF'si açıldı: ticari olmayan araştırma ve eğitim. Ham dosya alınmadı.

TARBİL: `www.tarimorman.gov.tr` robots.txt genel kullanıcı aracına siteyi kapatıyor. Çalıştay PDF'si bu denetimden önce açıldı; 440 istasyon cümlesi oradan. Açık API yok.

MOD11A1: CMR koleksiyonu okundu. LP DAAC ürün sayfası HTTP 403. Karo indirilmedi. Lisans yazılmadı.

## Ne yapılır

Çukurova için lisansla uyumlu ve çalışan çekici Meteostat'tır. Çıktı ham seri değil, kapsam sayımıdır. Sıcaklık ve Mersin yağışı NOAA kopyası olduğu için #231'in yerine konmaz. Nem ve rüzgâr Adana'da ISD-Lite'tan gelir; Mersin'de 2024 örneğinde neredeyse bütünü tahminidir, kullanılmaz.

Çim minimumu, açık yüzey buharlaşması ve MGM kalite kodu bu açık kaynakların hiçbirinde yok. Onlar MGM talebinde kalır. Don vekili olarak ERA5-Land `skin_temperature` günlük minimumu kodda durur (`scripts/era5_land_toprak.py`); dosya indirilmedi.
