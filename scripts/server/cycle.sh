#!/usr/bin/env bash
# AgroEngine sunucu döngüsü (systemd zamanlayıcısıyla). Kaynak okuma → hafıza → karşılaştırma → eksikler → bilim →
# öneri → bilgi birikimi → çalışma kaydı. Yayın yok, GitHub'a ve siteye yazma yok. Yapay zekâ anahtarları servis ortamından
# gelir (/etc/agroengine/ai.env, 14 Aralık 2026); dosya yoksa model gerektiren adımlar güvenli yedek yola düşer.
# Sunucu ilkesi (editör kararı, 13 Aralık 2026): kaynaklar ve toplayıcı motorlar sunucuda çalışır; GitHub yalnız
# sunucu paketini hazineye işler ve yayın/inceleme için kullanılır (docs/SUNUCU_ILKESI.md).
# Tek bilgi hazinesi `data` dalıdır: döngü başında hazine oradan tazelenir (erişilemezse yerel kopya); döngü sonunda
# sunucuya özgü sonuçlar bir pakete yazılır, GitHub (server-sync.yml) paketi okuyup hazineye birleştirir.
set -uo pipefail

APP=/opt/agroengine/app
STATE=/var/lib/agroengine
ARCHIVE="$STATE/research.duckdb"
PY="/opt/agroengine/venv/bin/python"
# Parquet 2. adım PR-2: hazine `data` dalındaki archive/ klasöründen tazelenir. Önce archive/hazine/MANIFEST.json denenir;
# varsa Parquet dosyaları indirilip `hazine_store kur` ile yerel DuckDB kurulur ve doğrulanır. Manifest 404 ise (ilk Parquet
# yazımından önce) eski archive/research.duckdb indirilir. Ayrıntı: scripts/server/hazine_indir.py.
ARCHIVE_BASE_URL="https://raw.githubusercontent.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/data/archive"
HAZINE_INDIR="$APP/scripts/server/hazine_indir.py"
EXPORT="$STATE/export/latest.json"
KEEP_RUNS=12
TS=$(date -u +%Y%m%dT%H%M%SZ)
RUN="$STATE/runs/$TS"
OUT="$RUN/pilot-output"
mkdir -p "$OUT"
cd "$APP"

OZ_DURUM="$STATE/oz-onarim-durum.json"
export VERI_TAZE="$STATE/veri-taze"  # depodaki veri dosyasının sunucuda tazelenen kopyası (app/veri_tazele.py)
failed=()
# hata_yaz <ad> <deneme> <çıkış kodu> <günlüğün başlangıç baytı>: adımın kendi son hata satırı. Motor bekçisi gizli bilgiyi ayıklayıp rapora koyar.
hata_yaz() {
  local satir
  satir=$(tail -c +"$(( $4 + 1 ))" "$RUN/log.txt" 2>/dev/null | grep -aE '^[A-Za-z_][A-Za-z0-9_.]*(Error|Exception|Exit|Interrupt|Timeout)\b' | tail -n 1 | tr '\t' ' ' | cut -c1-400)
  printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$satir" >>"$RUN/hatalar.txt"
}
# step <ad> <komut...>: öz-onarım devre kesicisi açıksa atlar; hata zinciri durdurmaz, kaydedilir. Düşen adım aynı döngüde bir kez daha
# denenir (23 Aralık 2026: bozuk 16 döngünün 15'inde tek adım düşmüştü). Süre sınırına takılan (124) ya da 5 dakikadan uzun süren denenmez.
step() {
  local name=$1 neden rc kayma bas=$SECONDS; shift
  if [ -f "$OZ_DURUM" ] && [ "$name" != "oz_onarim" ]; then
    neden=$("$PY" -m app.oz_onarim --durum "$OZ_DURUM" --adim-kontrol "$name" 2>/dev/null); rc=$?
    if [ "$rc" -eq 42 ]; then
      echo "skip $name (oz_onarim: ${neden:-devre_kesik})" >>"$RUN/steps.txt"
      echo "oz_onarim: $name atlandı (${neden:-devre_kesik})" >>"$RUN/log.txt"
      return 0
    fi
  fi
  kayma=$(stat -c %s "$RUN/log.txt" 2>/dev/null || echo 0)
  "$@" >>"$RUN/log.txt" 2>&1; rc=$?
  if [ "$rc" -ne 0 ]; then
    hata_yaz "$name" 1 "$rc" "$kayma"
    if [ "$rc" -ne 124 ] && [ $((SECONDS - bas)) -le 300 ]; then
      sleep "${ADIM_BEKLE:-20}"
      echo "$name: ikinci deneme" >>"$RUN/log.txt"
      kayma=$(stat -c %s "$RUN/log.txt")
      "$@" >>"$RUN/log.txt" 2>&1; rc=$?
      hata_yaz "$name" 2 "$rc" "$kayma"
    fi
  fi
  if [ "$rc" -eq 0 ]; then echo "ok $name" >>"$RUN/steps.txt"
  else echo "FAIL $name" >>"$RUN/steps.txt"; failed+=("$name"); fi
  echo "$name $((SECONDS - bas))" >>"$RUN/sureler.txt"  # adım süresi (sn): motor bekçisi yavaşlayan adımı buradan görür
}
# periyot <ad> <saat> <komut...>: adım en çok <saat> saatte bir çalışır; damga yalnız başarıda yazılır (hata olursa
# sonraki döngü yeniden dener). Sunucu ilkesi (13 Aralık 2026): GitHub'daki toplayıcılar sunucuya taşınır.
periyot() {
  local name=$1 saat=$2; shift 2
  local damga="$STATE/stamps/$name" once=${#failed[@]}
  mkdir -p "$STATE/stamps"
  # Talep masası (app/talep_masasi.py) istemişse motor saatini beklemez; istek yalnız başarıda silinir.
  if [ ! -f "$STATE/talepler/$name" ] && [ -f "$damga" ] && [ $(( $(date -u +%s) - $(stat -c %Y "$damga") )) -lt $(( saat * 3600 - 1800 )) ]; then
    echo "skip $name (son başarılı çalışma $saat saatten yeni)" >>"$RUN/steps.txt"; return 0
  fi
  step "$name" "$@"
  [ ${#failed[@]} -eq "$once" ] && touch "$damga" && rm -f "$STATE/talepler/$name"
  return 0
}

# Durum dosyası bekçisi (23 Aralık 2026): yarım ya da bozuk kalmış hafıza dosyası motorlardan önce son sağlam kopyayla değiştirilir.
step durum_bekcisi "$PY" -m app.durum_bekcisi "$OUT" --state "$STATE"

# Hazine `data` dalından tazelenir; indirilemez ya da geçersizse yerel kopya kullanılır (adım "FAIL" olarak kaydedilir).
valid_archive() { "$PY" -c 'import duckdb,sys; c=duckdb.connect(sys.argv[1],read_only=True); assert {"intake_versions","intake_sightings"} <= {r[0] for r in c.execute("SHOW TABLES").fetchall()}' "$1" >/dev/null 2>&1; }
# 8 Aralık 2026 09:17 UTC: tek bir indirme hatası döngüyü "degraded" yaptı ve pilotun kesintisiz penceresini sıfırladı.
# İndirme artık geçici hatalarda bekleyerek yeniden denenir (her deneme en çok 180 sn); neden günlüğe yazılır.
refresh_archive() {
  local attempt rc
  for attempt in 1 2 3; do
    rm -f "$OUT/research.duckdb"
    # İndirici hedefe yalnız kurulum ve doğrulama başarılıysa yazar; hatada $OUT/research.duckdb oluşmaz/değişmez.
    "$PY" "$HAZINE_INDIR" --taban-url "$ARCHIVE_BASE_URL" --hedef "$OUT/research.duckdb" --ad research; rc=$?
    if [ "$rc" -eq 0 ] && valid_archive "$OUT/research.duckdb"; then
      echo "archive_refresh: deneme $attempt başarılı" >>"$RUN/log.txt"; return 0
    fi
    echo "archive_refresh: deneme $attempt başarısız (indirici çıkış $rc$([ "$rc" -eq 0 ] && echo ', dosya geçersiz'))" >>"$RUN/log.txt"
    [ "$rc" -eq 63 ] && return 1  # dosya boyut sınırını aşıyor: yeniden denemek işe yaramaz
    [ "$attempt" -lt 3 ] && sleep $((attempt * 30))
  done
  return 1
}
if refresh_archive; then
  echo "ok archive_refresh" >>"$RUN/steps.txt"
else
  echo "FAIL archive_refresh" >>"$RUN/steps.txt"; failed+=("archive_refresh")
  rm -f "$OUT/research.duckdb"
  [ -f "$ARCHIVE" ] && cp "$ARCHIVE" "$OUT/research.duckdb"
fi
# Yerel hazineye düşüldüğünde de toplayıcıların yeni satırları için aynı tabanı sakla.
# Döngü hafızası (22 Aralık 2026): yapay zekâ kuyruğu, günlük çağrı sayacı, erişim hafızası, dosya değişim kaydı, kaynak
# verimi ve çalışma defteri yalnız sunucuda üretilir; önceki döngüden devralınmazsa her döngü sıfırdan başlar. Tabandan
# önce çalışır: devralınan satır yeni sayılmaz, ikinci kez paketlenmez. Giden kutusunda eşitlemeyi bekleyen bulgular da işlenir
# (22 Aralık 2026: havuzun 430 bulgusunu sonraki döngü görmedi).
if [ -f "$OUT/research.duckdb" ]; then
  step dongu_hafizasi "$PY" -m app.dongu_hafizasi "$OUT/research.duckdb" --onceki "$ARCHIVE" --kosular "$STATE/runs" --kosu "$RUN" --state "$STATE" --rapor "$OUT/dongu-hafizasi.json"
  export AGROENGINE_ARSIV="$OUT/research.duckdb"  # bilinen iyi adres onarımı (app/erisim_onarim) bu kopyayı okur
  step baseline cp "$OUT/research.duckdb" "$RUN/baseline.duckdb"
else
  step baseline "$PY" -c 'import duckdb, sys; duckdb.connect(sys.argv[1]).close()' "$RUN/baseline.duckdb"
fi
# Dağıtık toplama: GitHub'ın hazineye işlediği (data dalındaki server_packages) paketler giden kutusundan silinir.
# Onaylanmayan paket kalır ve sonraki dışa aktarımda yeniden gönderilir (app/toplama_paketi).
if printf '%s\n' "${failed[@]:-}" | grep -qx archive_refresh; then
  echo "skip outbox_ack (hazine bu döngüde tazelenmedi; onay okunmadı)" >>"$RUN/steps.txt"
else
  step outbox_ack "$PY" -m app.toplama_paketi onay --state "$STATE" --arsiv "$OUT/research.duckdb"
fi
# Dağıtık toplama (talimat madde 16): sunucu toplama merkezidir, siteden okumaz. Site içerik listesi yalnız mükerrer
# kontrolü ve eşleştirme içindir; bunlar GitHub'daki işleme zincirinde yapılır.
echo "skip inventory (site, toplama yükünden ayrıldı)" >>"$RUN/steps.txt"
# İkinci yol: OpenAlex kanalları günde bir kez okunur, gün içinde saklanan sonuç kullanılır (22 Aralık 2026: günlük hak akşam bitti).
# Üçüncü yol: kaynak nöbeti. Hiç okunmamış ya da günü kaçmış kaynak gününü beklemez, boş dönen akış onarılır (23 Aralık 2026).
step source_intake "$PY" -m app.source_intake "$OUT" "$STATE/openalex-gunluk.json" "$STATE/kaynak-nobeti.json"
step content_intake "$PY" -m app.content_intake "$OUT"
step corroboration "$PY" -m app.corroboration "$OUT"
step research_scoring "$PY" -m app.research_scoring "$OUT"
step research_memory "$PY" -m app.research_memory "$OUT"
step match "$PY" -m app.comparison.match "$OUT" --archive "$OUT/research.duckdb"
step events "$PY" -m app.comparison.events "$OUT" --queue "$OUT/research.duckdb"
# 23 Aralık 2026: GitHub'dan taşınırken yıllar 2022-2023'e sabitlenmiş, resmî tablolar ve üretim dosyası düşmüştü. Artık bütün yıllar
# okunur; FAO haftada bir sorulur, arada ve kaynak kapalıyken son iyi okuma kullanılır.
step faostat "$PY" -m app.comparison.faostat "$OUT" --durum "$STATE/faostat-son.json"
step gaps "$PY" -m app.comparison.gaps "$OUT" --observations config/indicator_observations.json "$OUT/faostat-observations.json" --registry "$OUT/gaps-registry.json" --status config/gap_status.json
step indicators "$PY" -m app.comparison.indicators "$OUT/research.duckdb" --observations config/indicator_observations.json "$OUT/faostat-observations.json" config/official_tables.json "$OUT/faostat-production.json" --output "$OUT"
# V10-C: SearXNG ile olası Türkiye karşılıkları (kurulduysa; kurulu değilse adım atlanır ve kaydedilir).
if [ -f /etc/agroengine/searxng/settings.yml ]; then
  step turkey_search "$PY" -m app.turkey_search "$OUT" --archive "$OUT/research.duckdb"
else
  echo "skip turkey_search (SearXNG kurulu değil)" >>"$RUN/steps.txt"
fi
step science "$PY" -m app.comparison.science "$OUT" --queue "$OUT/research.duckdb"
# Tam metin (16 Aralık 2026): 14 Aralık koşusunda 4 görev 7200 sn kabukta zaman aşımına düştü; ara kayıt yazılmadığı için parti kayboldu.
# Koşu başına 4 belge ve 480 sn iç bütçe. Dosya her belgeden sonra yazılır. Kalan künye sonraki döngüde sürer.
if [ -d "$STATE/docling-modeller" ]; then
  step science_fulltext timeout 900 env DOCLING_ARTIFACTS_PATH="$STATE/docling-modeller" HF_HUB_OFFLINE=1 \
    "$PY" -m app.comparison.science_fulltext "$OUT" --archive "$OUT/research.duckdb" --limit 4 --butce-sn 480
else
  step science_fulltext timeout 900 "$PY" -m app.comparison.science_fulltext "$OUT" --archive "$OUT/research.duckdb" --limit 4 --butce-sn 480
fi
# AGRIS pilotu (config/agris_pilot.json): seçilmiş sağlayıcıların yeni/güncellenen künyeleri → agris-seed.json →
# knowledge adımı bilim kuyruğuna (origin=science) yazar. Haftalık zamanlama kapalıyken yalnız ilk koşu yapılır.
step agris "$PY" -m app.agris_pilot kos --state "$STATE" --cikti "$OUT" --arsiv "$OUT/research.duckdb"
step recommend "$PY" -m app.comparison.recommend "$OUT" --assumptions config/scenario_assumptions.json
step knowledge "$PY" -m app.knowledge "$OUT" --curated config/knowledge_entries.json --reviewed reviewed-evidence
# Kaynak keşfi (salt okur, en çok 24 saatte bir): akışı bulunamayan Türkiye kaynaklarının liste adayları; sonuç sunucu paketiyle gelir.
# Damga adı 13 Ara 2026: aday listesi eklenince (config/kaynak_adaylari.json) keşif bir kez beklemeden çalışsın diye yenilendi.
step kaynak_kesfi "$PY" -m app.kaynak_kesfi "$OUT" --son "$STATE/kaynak-kesfi-son-4.json"
# Küresel 1000 sunucu keşfi (salt okur, en çok 24 saatte bir): bulut makinesinden açılmayan küresel hedef kaynaklar
# (config/kuresel_kesif.json) sunucudan okunabiliyor mu; okuma özeti ve liste adayları sunucu paketiyle gelir.
step kuresel_kesif "$PY" -m app.kaynak_kesfi "$OUT" --adaylar config/kuresel_kesif.json --dosya kuresel-kesif.json --okuma --son "$STATE/kuresel-kesif-son.json"
# Onarım keşfi (günde bir, salt okur): sunucuda son 3 gün hiç okunamamış kayıt kaynakları (gerçek robots yasağı hariç,
# en çok 40) için liste adayları ve üretim okuyucusu yeniden ölçülür; düzeltme kayda insan incelemesiyle PR'da girer.
step onarim_kesfi "$PY" -m app.kaynak_kesfi "$OUT" --basarisiz "$OUT/research.duckdb" --dosya onarim-kesfi.json --okuma --son "$STATE/onarim-kesfi-son.json"
# Resmî alternatif kanallar (günde bir, salt okur): taşınan alan adı, haber ajansı alt alanı, www ya da dil sürümü
# (config/kaynak_onarim_adaylari.json). 403/402 ve robots yasağı için başka uç denenmez.
step onarim_adaylari "$PY" -m app.kaynak_kesfi "$OUT" --adaylar config/kaynak_onarim_adaylari.json --dosya onarim-adaylari.json --okuma --son "$STATE/onarim-adaylari-son.json"
# MGM günlük tahmin ve uyarı bülteni + aylık Zirai Meteoroloji Bülteni (salt okur, her döngü; ETag değişmediyse
# ayrıştırılmaz): uyarı metinleri ve aylık yağış/sıcaklık
# open_data_records'a yazılır, yeni satırlar sunucu paketiyle GitHub'a gelir.
step uyari "$PY" -m app.open_data uyari --archive "$OUT/research.duckdb" --out "$OUT/open-data"
# AB Tarım-Gıda Veri Portalı fiziksel piyasa fiyatları (salt okur; Küresel 1000 haftalık programı: yalnız cuma, haftada
# bir): fiyat, birim, ürün, pazar ve teslim aşaması yazıldığı gibi open_data_records'a; sunucu paketiyle GitHub'a gelir.
step piyasa "$PY" -m app.open_data piyasa --archive "$OUT/research.duckdb" --out "$OUT/open-data" --son "$STATE/piyasa-son.json"
# Haftalık hedef tazeleme (salt okur, en çok 7 günde bir): TZOB ziraat odaları listesi ve TOBB borsa web adresleri
# depodaki hedef listeleriyle karşılaştırılır; liste dosyalarına yazılmaz, rapor sunucu paketiyle gelir.
step hedef_tazeleme "$PY" -m app.hedef_tazeleme "$OUT" --son "$STATE/hedef-tazeleme-son.json"
# V7 derin araştırma programı (salt okur, TSİ gününe göre günde en çok bir kez): config/v7_gelistirme.json
# derin_arastirma_gorevleri o günün pilot sorularını sırayla çalıştırır; arşive ve siteye yazmaz, özet pakete gelir.
# Kalıcı öğrenme: her koşu önce sunucudaki deneyim belleğini okur (kaçınılacak kaynaklar), sonra kendini ona yazar.
step derin_arastirma "$PY" -m app.derin_arastirma "$OUT" --son "$STATE/derin-arastirma-son.json" --arsiv "$OUT/research.duckdb" --kuyruk "$STATE/arastirma-kuyrugu.sqlite3" --tob-durum "$STATE/tob-erisim.sqlite3"
# Sorun avcısı (22 Aralık 2026; 6 saatte bir): son 14 günün Türkiye haberlerinden, listede olmayan çiftçi sorununu bulur ve kalıcı
# listeye ekler. Görev üretimi ve çözüm üretici bu listeyi BULUNAN_SORUNLAR ile okur. Haber kanıt sayılmaz. Yayın yok.
export BULUNAN_SORUNLAR="$STATE/bulunan-sorunlar.json"
export SORU_KOTASI="$STATE/soru-kotasi.json"  # günlük soru sayısı: bilgi_bekcisi yazar, soru_taramasi okur
# Yerel model (24 Aralık 2026, editör kararı: "Sunucu kur"): DeepSeek ve NanoGPT ikisi de iş almıyorsa (bakiye, paket sınırı, erişim) yazı motorları
# sunucudaki Qwen4 ile çalışır (app/yerel_model.py). Yavaştır ve tek istek alır: az yazı, uzun süre. Biri açılınca sıra ona döner. Kurulu değilse etkisizdir.
YAZI_SIRASI="${YAZI_SIRASI:-nanogpt,deepseek}"
yerel_gerek() { timeout 90 env MODEL_ORDER="$YAZI_SIRASI" MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.yerel_model --gerek >>"$RUN/log.txt" 2>&1; }
KISA_SURE=300 TALEP_SURE=300 KISA_ORTAM=()
if yerel_gerek; then KISA_SURE=1800 TALEP_SURE=3000 KISA_ORTAM=(MODEL_ORDER=yerel YEREL_MODEL=1); fi
# Yapay zekâ kotası (1 Ocak 2027): Ücretli sağlayıcılar gerçekten iş almadığında (yerel_gerek) bilgi bekçisi,
# araştırma havuzu ve yenilik takibi de yerel modele geçer. Önceden yalnız yazı masası, çözüm üretici, talep masası ve sorun avcısı geçiyordu;
# bu üç adım "Tüm sağlayıcılar başarısız" ile bekliyordu. Yerel model yalnız güvenlik ağıdır; NanoGPT 402 beklemesi artık
# abonelik kullanım ucuna sorulur (app/model_router.py). Yerel model tek istek alır: yenilik takibi tek işçiyle çalışır. Ücretli sağlayıcı
# açıkken hiçbir şey değişmez. Yayın yok.
BEKCI_SURE=600 HAVUZ_SURE=800 YENILIK_SURE=900 YENILIK_ISCI=5
if [ ${#KISA_ORTAM[@]} -gt 0 ]; then BEKCI_SURE=1800 HAVUZ_SURE=2400 YENILIK_SURE=2400 YENILIK_ISCI=1; fi
# Talep masası (22 Aralık 2026; her döngüde): yapay zekâ bütün tabloya ve sistemin kendi ürettiklerine bakar, onları birleştirir, eksik olanı motorlardan ister; konu listesi kapalı değildir.
# Aşağıdaki motorlar bu isteklere göre çalışır. Yayın yok.
periyot talep_masasi 1 timeout "$TALEP_SURE" env "${KISA_ORTAM[@]}" MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.talep_masasi "$OUT" --hazine "$OUT/research.duckdb" \
  --durum "$STATE/talep-masasi.json" --havuz "$STATE/arastirma-havuzu.json" --gorevler "$STATE/arastirma-kuyrugu.sqlite3" \
  --istekler "$STATE/talepler" --liste "$BULUNAN_SORUNLAR"
# Kaynak nöbeti (23 Aralık 2026): yeni haber, yeni kanıt ya da çoğalan sessiz kaynak, saatini bekleyen motoru bu döngüde çalıştırır.
step kaynak_nobeti "$PY" -m app.kaynak_nobeti "$OUT" --durum "$STATE/kaynak-nobeti.json" --talepler "$STATE/talepler" \
  --resmi-kanit "$STATE/neden/resmi-kanit.json"
periyot sorun_avcisi 6 timeout "$KISA_SURE" env "${KISA_ORTAM[@]}" MODEL_USAGE_DB="$OUT/research.duckdb" \
  "$PY" -m app.sorun_avcisi "$OUT" --hazine "$OUT/research.duckdb" --liste "$BULUNAN_SORUNLAR"
# Ek kanallar (22 Aralık 2026; haftada bir): soru taramasının cevap bulamadığı sorular sekiz açık katalogda aranır (yalnız üstveri).
# DOI'li yayın hazineye künye olarak girer, veri kümesi raporda aday kalır. Yapay zekâ ve yayın yok.
periyot ek_kanallar 168 timeout 600 "$PY" -m app.ek_kanallar "$OUT" --hazine "$OUT/research.duckdb"
# Bulamadığını araştırma (V7 CLC Aşama 4): derin araştırmanın eksikleri ve bilgi hazinesi eksik envanteri görev
# kuyruğuna alınır; en yüksek puanlı görevler 6 dilde açık kaynaklarda (OpenAlex, Europe PMC, Crossref, DOAJ, Semantic
# Scholar; robots kapısı, hız sınırı) aranır. Sonuç doğrulanacak aday çözümdür: hazineye ve siteye yazılmaz; denenen
# kaynak × dil deneyim belleğine yazılır, boş dönen kaynak sonraki denemelerde geri sıraya düşer. Süre bütçesi 600 sn.
step kuyruk_uret bash -c 'shopt -s nullglob; exec "$0" -m app.arastirma_kuyrugu uret --db "$1" --kayit "$2"/derin-arastirma/*/kayit.json' "$PY" "$STATE/arastirma-kuyrugu.sqlite3" "$OUT"
step kuyruk_kesfi timeout 400 "$PY" -m app.cozum_kesfi --kuyruk "$STATE/arastirma-kuyrugu.sqlite3" --sahip sunucu --en-cok 3 --butce-sn 240 -n 5 --metin-ust 3 --out "$OUT/kuyruk-kesfi"
# 7.000 soruluk talimat (22 Aralık 2026; günde bir): sıradaki 280 soru yeni yayınlarda aranır, bulgu hazineye künye düzeyinde girer.
periyot soru_taramasi 24 timeout 900 "$PY" -m app.soru_talimati gunluk --out "$OUT" --hazine "$OUT/research.duckdb"
# Künye okuyucu (22 Aralık 2026): bulgusu okunmamış yayının özeti OpenAlex'ten okunur, bulgu kapısından geçen cümle aynı kaydın yeni
# sürümüne yazılır; okunmuş yayınların yedide biri her gün geri çekilme için denetlenir. İş yoksa istek gitmez. Yapay zekâ ve yayın yok.
step kunye_okuyucu timeout 600 "$PY" -m app.kunye_okuyucu "$OUT" --hazine "$OUT/research.duckdb" --durum "$STATE/kunye-okuyucu.json"
# Öğren → Üret halkası (otonom): kuyruk_kesfi ile bulunan doğrulanmış https:// aday çözümleri bilgi hazinesine
# (knowledge_entries, verification=künye) işler ve AI taslak adımına güncel bağlam sağlar. Yayın yok.
step ogren_uret "$PY" -m app.knowledge "$OUT" --curated config/knowledge_entries.json --reviewed "$APP/reviewed-evidence" --kesif-besle
# Bilgi bekçisi (22 Aralık 2026): hafızadaki bilginin kalitesini denetler; kapı sınavı, ikinci sayım, yapay zekâsız kaynak karşılaştırması
# (döngüde 50 bulgu, tek OpenAlex isteği), bağımsız yargıç (günde en çok 20 bulgu, iki sağlayıcı). Güvenli onarımı kendisi yapar ve kaydeder, kalanı bildirir. Veri silmez. Yayın yok.
step bilgi_bekcisi timeout "$BEKCI_SURE" env "${KISA_ORTAM[@]}" MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.bilgi_bekcisi "$OUT" \
  --hazine "$OUT/research.duckdb" --kota "$SORU_KOTASI"
# Hipotez işleri kapalı (24 Aralık 2026, editör kararı: "yeni sürümde çıkaralım … eski düzen yazılar"): gelecek motoru, hipotez motoru, deneme
# masası ve hipotez keşfi çalışmaz. Kod, kayıtlar ve durum dosyaları silinmez; açmak için HIPOTEZ=1.
# Gelecek motoru (24 Aralık 2026, editör yönü: "dünyanın nereye gideceğini, neye evrileceğini senaryolarla, denemelerle"): 5, 10 ve 20 yıl sonrası
# için senaryo, doğacak ihtiyaç ve bugün denenecek iş. İş öğrenme defteriyle başlar, her senaryo sınanır, sonucu deftere ve senaryoya döner (app/ogrenme_defteri.py). İhtiyaç hipotez motoruna malzeme olur. Senaryo olasılıktır, bulgu değildir. Yayın yok.
if [ "${HIPOTEZ:-0}" = 1 ]; then
  step gelecek_motoru timeout 480 env MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.gelecek_motoru "$OUT" \
    --hazine "$OUT/research.duckdb" --kuyruk "$OUT/research.duckdb" --hipotezler "$STATE/hipotezler.sqlite3" \
    --tuik "$STATE/tuik.duckdb" --varsayim "$STATE/varsayimlar.json"
else
  echo "skip gelecek_motoru (kapalı: HIPOTEZ=0)" >>"$RUN/steps.txt"
fi
# Hipotez motoru (23 Aralık 2026, editör yönü: ana iş): yapay zekâ hazinenin her turda başka bir diliminden, sistemin sonuçlarından ve önceki
# hipotezlerden yeni hipotez kurar; motor kanıtsız halkayı bulup araştırır, iki sağlayıcı yayınlarla sınar. Desteklenen, havuza konu olur. Yayın yok.
if [ "${HIPOTEZ:-0}" = 1 ]; then
  step hipotez_motoru timeout 700 env MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.hipotez_motoru "$OUT" \
    --hazine "$OUT/research.duckdb" --durum "$STATE/hipotezler.sqlite3" --havuz "$STATE/arastirma-havuzu.json" --butce-sn 480
else
  echo "skip hipotez_motoru (kapalı: HIPOTEZ=0)" >>"$RUN/steps.txt"
fi
# Araştırma havuzu (22 Aralık 2026): yapay zekâ konu ister, motor konu başına onlarca yayın toplar, iki sağlayıcı yayınları bağımsız
# okur; nedenleriyle öneri, makale ve haber malzemesi çıkar. Boşa giden arama değiştirilip sürdürülür. Yayın yok.
step arastirma_havuzu timeout "$HAVUZ_SURE" env "${KISA_ORTAM[@]}" MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.arastirma_havuzu "$OUT" \
  --hazine "$OUT/research.duckdb" --kuyruk "$OUT/research.duckdb" --durum "$STATE/arastirma-havuzu.json" --en-cok 50 --butce-sn 500 \
  --defter "$STATE/hipotezler.sqlite3"
# Öğrenme defteri (24 Aralık 2026, editör yönü: "hafıza tazelenmesin, birike birike gitsin"): araştırma havuzunun, varsayım motorunun ve daha önce
# biten hipotezlerin sonuçları silinmeyen tek deftere girer. Havuz konu isterken, çözüm üretici yazarken buradan başlar. Yapay zekâ, ağ ve yayın yok.
step ogrenme_defteri timeout 120 "$PY" -m app.ogrenme_defteri "$STATE/hipotezler.sqlite3" --besle "$OUT" \
  --hazine "$OUT/research.duckdb" --varsayim "$STATE/varsayimlar.json"
# Otonom AI bilgi ve proje taslağı üretimi (editör kararı: DeepSeek, bütçeli, publish_enabled=false).
# /etc/agroengine/ai.env yoksa ya da anahtar tanımlı değilse model_router güvenli atlar, analysis_queue kesinti saymaz.
# Kapalı (--kapali; 23 Aralık 2026): eski karar notu biçimi 7 günde 18 cevabın hiçbirini geçirmedi. Ölçülmüş verim eksiklerinin
# konuları config/sorunlar.json üzerinden çözüm üreticide yazılır. Açmak için ESKI_TASLAK=1.
[ "${ESKI_TASLAK:-0}" = 1 ] && TASLAK_BAYRAK= || TASLAK_BAYRAK=--kapali
step ai_draft timeout 300 env MODEL_ORDER="${MODEL_ORDER:-deepseek}" \
  MODEL_USAGE_DB="$OUT/research.duckdb" DRAFT_TIME_BUDGET_S="${DRAFT_TIME_BUDGET_S:-180}" \
  "$PY" -m app.comparison.draft "$OUT" --knowledge "$OUT/research.duckdb" --reviewed "$APP/reviewed-evidence" --queue "$OUT/research.duckdb" $TASLAK_BAYRAK
# Yenilik takibi (21 Aralık 2026): hazinedeki araştırmaların özeti OpenAlex'ten alınır; yapay zekâ yenilik kaydı (fayda,
# çözebileceği sorun, uygulanışı) çıkarır. Her sayı özette geçmelidir. Çalışma başına en çok 15 makale
# (DeepSeek günlük sınırı taslak üreticisiyle paylaşılır); sağlayıcı yoksa güvenli atlar. Yayın yok.
step yenilik_takibi timeout "$YENILIK_SURE" env "${KISA_ORTAM[@]}" MODEL_USAGE_DB="$OUT/research.duckdb" \
  "$PY" -m app.yenilik_takibi "$OUT" --knowledge "$OUT/research.duckdb" --queue "$OUT/research.duckdb" --en-cok 100 --butce-sn 600 --isci "$YENILIK_ISCI"
# Yazar DeepSeek V4 Pro (NanoGPT paketi), denetçi DeepSeek (editör, 23 Aralık 2026). V4 Pro cevap vermezse DeepSeek yazar, V4 Pro denetler.
# Yerel modelde sonradan verilen seçenek öncekinin yerine geçer (argparse): az yazı, uzun süre, tek işçi.
COZUM_YEREL=() YAZI_YEREL=() COZUM_SURE=800 YAZI_SURE=800 YEREL_BAYRAK=
if yerel_gerek; then
  YAZI_SIRASI=yerel YEREL_BAYRAK=1 COZUM_SURE=2700 YAZI_SURE=5400
  COZUM_YEREL=(--en-cok 1 --butce-sn 1500 --isci 1) YAZI_YEREL=(--en-cok 3 --butce-sn 3600 --isci 1)
fi
# Çözüm üretici (22 Aralık 2026 editör yönü): config/sorunlar.json içindeki her çiftçi sorunu için hazinedeki bulgulardan
# neden, çözüm ve proje; bilmediği noktayı araştırma kuyruğuna yazar, cevap gelince yazıyı yeniler. Yayın yok.
step cozum_uretici timeout "$COZUM_SURE" env MODEL_ORDER="$YAZI_SIRASI" YEREL_MODEL="$YEREL_BAYRAK" MODEL_USAGE_DB="$OUT/research.duckdb" \
  "$PY" -m app.cozum_uretici "$OUT" --knowledge "$OUT/research.duckdb" --queue "$OUT/research.duckdb" \
  --gorevler "$STATE/arastirma-kuyrugu.sqlite3" --talepler "$STATE/talep-masasi.json" --en-cok 50 --butce-sn 500 --isci 5 --defter "$STATE/hipotezler.sqlite3" "${COZUM_YEREL[@]}"
# Deneme masası (24 Aralık 2026, editör yönü: "amacımız yeni şeyler bulmak bulunanlardan"): parçaları yayınla desteklenen, birleşimi ölçülmemiş
# hipotezden Çukurova'da uygulanacak küçük tarla denemesi planı. Plan, yazı masasında deneme önerisi yazısına döner; başlatmak editörün işidir. Yayın yok.
if [ "${HIPOTEZ:-0}" = 1 ]; then
  step deneme_masasi timeout 360 env MODEL_ORDER="$YAZI_SIRASI" MODEL_USAGE_DB="$OUT/research.duckdb" \
    "$PY" -m app.deneme_masasi "$OUT" --hazine "$OUT/research.duckdb" --kuyruk "$OUT/research.duckdb" --hipotezler "$STATE/hipotezler.sqlite3"
else
  echo "skip deneme_masasi (kapalı: HIPOTEZ=0)" >>"$RUN/steps.txt"
fi
# Yazı masası (22 Aralık 2026): haber değeri yüksek araştırmadan, uygulanabilirliği de araştırılarak (app/uygulanabilirlik.py)
# bilimsel Türkçe makale (app/makale.py). Kod süzgecinden ve yazandan farklı modelin denetiminden geçmeyen yazı
# kuyrukta kalır. Geçen yazıyı panel onay kuyruğuna alır (app/panel_besleme.py). Yayın yok.
# Araştırma yazıları eski düzende, sayı sınırı olmadan yazılır (24 Aralık 2026, editör kararı). Sınır koymak için HAZIR_YAZI=2 gibi bir sayı verilir.
step yazi_masasi timeout "$YAZI_SURE" env MODEL_ORDER="$YAZI_SIRASI" YEREL_MODEL="$YEREL_BAYRAK" MODEL_USAGE_DB="$OUT/research.duckdb" \
  "$PY" -m app.yazi_masasi "$OUT" --knowledge "$OUT/research.duckdb" --queue "$OUT/research.duckdb" \
  --incelenen "$APP/reviewed-evidence" --en-cok 50 --butce-sn 500 --isci 5 ${HAZIR_YAZI:+--hazir "$HAZIR_YAZI"} "${YAZI_YEREL[@]}"
step analysis_queue "$PY" -m app.analysis_queue "$OUT/research.duckdb" --out "$OUT/analysis-queue.json"
# Uluslararası açık veri (open-data.yml'nin sunucu karşılığı; salt okur): USDA PSD günlük, FAOSTAT haftalık, Eurostat
# aylık; değişmeyen dosya ayrıştırılmaz. Yeni satırlar open_data_records'a, oradan sunucu paketiyle GitHub'a gelir.
step acik_veri "$PY" -m app.open_data kuresel --archive "$OUT/research.duckdb" --out "$OUT/open-data" --son-dizin "$STATE"
# Tarım teknolojisi taraması (agtech-research.yml'nin sunucu karşılığı; günde bir): son 30 günün yayınları, editör
# inceleme dosyaları $OUT/agtech altında. Yeni DOI'ler hazineye künye olarak girer. Tek sorgunun hatası günü düşürmez. Yayın yok.
periyot agtech 24 bash -c '"$0" -m app.agtech_discovery "$1/agtech/discovery.json" --since "$(date -u -d "29 days ago" +%F)" && "$0" -m app.knowledge --db "$1/research.duckdb" --agtech-kesfi "$1/agtech/discovery.json" && "$0" -m app.agtech_catalog "$1/agtech/discovery.json" "$1/agtech" && "$0" -m app.agtech "$1/agtech"' "$PY" "$OUT"
# Kaynak keşfi (source-discovery.yml'nin sunucu karşılığı; haftada bir): yeni kaynak adayları $OUT/kaynak-arama altında,
# özeti sunucu paketiyle panele gelir. Kaynak kendiliğinden açılmaz.
periyot kaynak_arama 168 "$PY" -m app.source_discovery "$OUT/kaynak-arama"
# V7 sunucu doğrulaması (haftada bir, salt okur): eksik ürünlerin AGROVOC kavramı ve talimat dergilerinin OpenAlex kaydı;
# rapor sunucu paketiyle gelir, yapılandırmaya ekleme editör PR'ıyla.
step v7_dogrulama "$PY" -m app.v7_dogrulama "$OUT" --son "$STATE/v7-dogrulama-son.json"
# Patent kanalları (haftada bir): lisansı editörce doğrulanmış ve anahtarı sunucuda olan kanal sorgulanır; diğerlerinde
# yalnız koşul sayfasına erişim ölçülür. Depoda tüm kanallar kapalı (config/patent_kanallari.json).
step patent_kanallari "$PY" -m app.patent_kanallari "$OUT" --son "$STATE/patent-kanallari-son.json"
# TOB/TAGEM kurumsal kaynak ağı (saatte bir, küçük parti, sıralı): 81 il müdürlüğü ve bağlı kuruluşların robots izinli
# erişim ölçümü, belge bağlantısı keşfi ve erişim hafızası (DURUM/tob-erisim.sqlite3; yarıda kalan iş sonraki döngüde sürer).
# Belge indirmez; PDF bağlantıları tob_belge adımına bırakılır. Engel aşılmaz.
step tob_erisim timeout 420 "$PY" -m app.tob_envanter "$OUT" --durum "$STATE/tob-erisim.sqlite3" --parti 10 --butce-sn 300 --son "$STATE/tob-erisim-son.json"
# TOB/TAGEM belge işleme (aşama 2, saatte bir): kuyruktaki PDF'ler sıralı, en çok 8 belge ve 1800 sn (OpenAlex künyeleri dahil); Docling + Türkçe kural
# tabanlı alan çıkarımı, tablolardan sayısal kayıt, okunamayan tablo doğrulama kuyruğuna. Docling sunucuda isteğe bağlıdır
# (bootstrap: /etc/agroengine/docling-enabled); kurulu değilse adım istek göndermeden atlanır. Servis bellek sınırı 20 GB; Docling her belgede ayrı süreçte.
# Docling modelleri kurulumda indirildi (bootstrap); döngü yeniden indirmez, yalnız bu klasörü kullanır.
[ -d "$STATE/docling-modeller" ] && export DOCLING_ARTIFACTS_PATH="$STATE/docling-modeller" HF_HUB_OFFLINE=1
step tob_belge timeout 1800 "$PY" -m app.tob_belge "$OUT" --durum "$STATE/tob-erisim.sqlite3" --son "$STATE/tob-belge-son.json"
step hazine_duzen "$PY" -m app.hazine_duzen "$OUT" --db "$OUT/research.duckdb" --kosu "$TS"
step agroengine_orchestrator "$PY" -m app.agroengine_orchestrator devir --cikti "$OUT" --kosu "$TS" --es-zamanli 5 --bellek "$STATE/ortak-bellek.sqlite" --kok "$APP"
step run_ledger "$PY" -m app.run_ledger "$OUT"
step motor_sayim "$PY" -m app.motor_sayim "$OUT" --adimlar "$RUN/steps.txt" --kosu "$TS"
# Sıcaklık serisi haftada bir tazelenir; okunamazsa son iyi kopya kalır (23 Aralık 2026: seri Aralık 2025'te donmuştu).
periyot veri_tazele 168 timeout 1500 "$PY" -m app.veri_tazele "$VERI_TAZE"
# TÜİK il verisi (22 Aralık 2026; günde bir): keşif, varsayım, doğrulama ve öngörü motorları $STATE/tuik.duckdb okur. Dosyayı GitHub
# hazineye yazar, sunucuya getiren adım yoktu; dört motor hiç çalışmadı ve kayda da düşmedi. İndirme başarısızsa eski dosya kalır.
periyot tuik_tazele 24 timeout 600 "$PY" "$HAZINE_INDIR" --taban-url "$ARCHIVE_BASE_URL" --hedef "$STATE/tuik.duckdb" --ad tuik
# Keşif motoru (22 Aralık 2026, editör yönü; günde bir): il verimi ile iklim arasındaki ilişkiyi kendi arar, tesadüfe karşı
# sınar, bulguyu hafızaya, yeni soruyu araştırma kuyruğuna yazar. Yapay zekâ kullanmaz; veri değişmedikçe yeniden hesaplamaz.
if [ -f "$STATE/tuik.duckdb" ]; then
  periyot kesif_motoru 24 timeout 600 "$PY" -m app.kesif_motoru "$OUT" --tuik "$STATE/tuik.duckdb" \
    --hazine "$OUT/research.duckdb" --durum "$STATE/kesif-motoru.json" --gorevler "$STATE/arastirma-kuyrugu.sqlite3"
  # Varsayım motoru (22 Aralık 2026, editör yönü; günde bir): fikri yapay zekâ yazar (ürün, aylar, beklenen yön), kanıtı bu motor
  # aynı veride arar. Desteklenen ilişki hafızaya, bütün sonuçlar bir sonraki isteğe döner. Yayın yok.
  periyot varsayim 24 timeout 300 env MODEL_USAGE_DB="$OUT/research.duckdb" "$PY" -m app.varsayim "$OUT" --tuik "$STATE/tuik.duckdb" \
    --hazine "$OUT/research.duckdb" --durum "$STATE/varsayimlar.json" --kesif "$STATE/kesif-motoru.json"
  # Bulgu doğrulama (22 Aralık 2026; günde bir): iki motorun bulgularını başka iklim verisi ve başka yöntemle sınar, kaynağını ve hesabını
  # denetler. Sonuç ayrı kayıttır; bulguyu değiştirmez. Yapay zekâ ve ağ yok.
  periyot bulgu_dogrulama 24 timeout 300 "$PY" -m app.bulgu_dogrulama "$OUT" --tuik "$STATE/tuik.duckdb" --hazine "$OUT/research.duckdb"
  # Öngörü defteri (22 Aralık 2026; günde bir): datasets/ongoru içindeki dondurulmuş tahminleri, o yılın TÜİK il verimi arşive girince puanlar.
  periyot ongoru_defteri 24 timeout 120 "$PY" -m app.ongoru_defteri puanla "$OUT" --tuik "$STATE/tuik.duckdb" --hazine "$OUT/research.duckdb"
  # Konu ve hipotez keşfi (23 Aralık 2026, editör isteği; günde bir): hafızadaki yayınlardan kaynaklı konu ve hipotez kurar, veriyle
  # sınar. Hazineyi yalnız okur, kendi dosyasına yazar. Yapay zekâ, ağ ve yayın yok.
  if [ "${HIPOTEZ:-0}" = 1 ]; then
    periyot hipotez_kesfi 24 timeout 600 "$PY" -m app.hipotez_kesfi "$OUT" --tuik "$STATE/tuik.duckdb" --hazine "$OUT/research.duckdb" \
      --durum "$STATE/hipotez-kesfi.sqlite3" --defter "$STATE/hipotezler.sqlite3"
  else
    echo "skip hipotez_kesfi (kapalı: HIPOTEZ=0)" >>"$RUN/steps.txt"
  fi
else  # sessiz atlama yok: motor bekçisi ve sunucu kaydı nedenini görür
  for ad in kesif_motoru varsayim bulgu_dogrulama ongoru_defteri hipotez_kesfi; do echo "skip $ad (tuik.duckdb yok)" >>"$RUN/steps.txt"; done
fi
# Resmî belge okuyucu (22 Aralık 2026; haftada bir): nedeni bilinmeyen toplu değişimler için Bakanlık PDF'lerinde neden cümlesi arar.
# En çok 8 belge; robots.txt kapısı ve indirme kuralı tob_belge ile aynı. Kanıtı $STATE/neden/resmi-kanit.json içinde tutar, hafızaya yazmaz.
periyot resmi_kanit 168 timeout 700 "$PY" -m app.resmi_kanit "$OUT" --durum "$STATE/tob-erisim.sqlite3" --klasor "$STATE/neden"
# Neden motoru (22 Aralık 2026; haftada bir, docs/NEDEN_ARASTIRMASI.md): TÜİK'teki 55 toplu değişimi betimler, kaynaklı kanıtı değerlendirir.
# Sonuç $STATE/neden/cause.duckdb içindedir; hafızaya nedeni resmî belgenin yazdığı ya da G3/G4 düzeyindeki açıklama girer. Tutarlılık dosyası indirilemezse
# il listesi "ölçülemedi" kalır, kanıt değerlendirmesi yine yapılır. Yapay zekâ ve yayın yok; mgm.gov.tr'ye istek gitmez.
periyot neden_motoru 168 timeout 600 bash -c 'mkdir -p "$1/neden"; "$0" "$3" --taban-url "$4" --hedef "$1/neden/consistency.duckdb" --ad consistency || echo "tutarlılık dosyası indirilemedi"
  exec "$0" -m app.neden_motoru "$2" --hazine "$2/research.duckdb" --klasor "$1/neden" --tuik "$1/tuik.duckdb"' \
  "$PY" "$STATE" "$OUT" "$HAZINE_INDIR" "$ARCHIVE_BASE_URL"
# Hafıza raporu (22 Aralık 2026, editör isteği; günde bir): son gün, hafta ve ayda kaç kaynak, bilgi, destekli bulgu, ilişki,
# hata; hafıza büyüdü mü? Biten her haftanın raporu saklanır. Yalnız okur, yapay zekâ kullanmaz.
periyot hafiza_raporu 24 "$PY" -m app.hafiza_raporu "$OUT" --arsiv "$OUT/research.duckdb" --gecmis "$STATE/hafiza-raporlari.json"
# GitHub zamanlayıcısı bekçisi: yalnızca okur; sonucu (ok / gecikme / bilinmiyor) döngü kaydına ve pakete yazar.
step github_watch "$PY" -m app.github_watch "$OUT"
# Öz-onarım (Seviye 1+2): üst üste hata veren adım ve arama motorlarını soğuma penceresine alır, düzelince geri açar,
# bilinen hata imzalarını teşhis eder. Veri silme/geri alma ve yayın ASLA yoktur.
step oz_onarim "$PY" -m app.oz_onarim "$OUT" --durum "$OZ_DURUM" --adimlar "$RUN/steps.txt" --log "$RUN/log.txt"
# TÜİK resmî SDMX servisi (kullanıcının API anahtarıyla, salt okur; değişmeyen akış yeniden ayrıştırılmaz).
if [ -r /etc/agroengine/tuik-api-key ]; then
  step tuik_sdmx "$PY" -m app.tuik_sdmx --state "$STATE"
else
  echo "skip tuik_sdmx (anahtar yok)" >>"$RUN/steps.txt"
fi

# Otonom giren-bilgi ve kaynak envanteri: yeni kaynak ve bilgi kayıtlarını elle müdahalesiz sınıflandırır,
# fark (delta) üretir, şema ve sıfır-PII kontrolü geçmezse yazmaz (publish_enabled=false).
step auto_inventory "$PY" -m app.auto_inventory \
  --sources "$APP/config/global_sources.json" \
  --archive "$OUT/research.duckdb" \
  --tuik-archive "$STATE/tuik.duckdb" \
  --run-out "$OUT" \
  --knowledge-file "$APP/config/knowledge_entries.json" \
  --reviewed-dir "$APP/reviewed-evidence" \
  --prev "$STATE/auto-inventory.json" \
  --json-out "$STATE/auto-inventory.json" \
  --summary-out "$OUT/auto-inventory-summary.json"

# Olgunluk karnesi (23 Aralık 2026, editör isteği): kararlılık, yazı kalitesi, saha kanıtı ve yayın; hedefe göre ne eksik; fikir halkası ve son 24 saat. Yalnız okur.
if [ -f "$OUT/research.duckdb" ]; then
  step olgunluk "$PY" -m app.olgunluk "$OUT" --arsiv "$OUT/research.duckdb" --kosu "$RUN" --kosular "$STATE/runs" \
    --havuz "$STATE/arastirma-havuzu.json" --gecmis "$STATE/gun-izleme.json"
fi

# Motor bekçisi (22 Aralık 2026, editör isteği): her döngünün sonunda motorların kusurunu arar; kopan hafıza satırını geri
# taşır, kalanını kusur kaydına, panele ve sunucu paketiyle GitHub uyarısına yazar. Son adımdır, arşiv kopyasından önce
# çalışır. Veri silmez, yayın yok.
if [ -f "$OUT/research.duckdb" ]; then
  step motor_bekcisi "$PY" -m app.motor_bekcisi "$OUT" --arsiv "$OUT/research.duckdb" --onceki "$ARCHIVE" --kosu "$RUN" --kosular "$STATE/runs"
fi

# Arşiv yalnızca hafıza adımı başarılıysa ve dosya geçerliyse güncellenir (atomik değişim).
if [ -f "$OUT/research.duckdb" ] && ! printf '%s\n' "${failed[@]:-}" | grep -qx research_memory; then
  if "$PY" -c 'import duckdb,sys; c=duckdb.connect(sys.argv[1],read_only=True); assert {"intake_versions","intake_sightings"} <= {r[0] for r in c.execute("SHOW TABLES").fetchall()}' "$OUT/research.duckdb"; then
    cp "$OUT/research.duckdb" "$ARCHIVE.tmp" && mv "$ARCHIVE.tmp" "$ARCHIVE"
  fi
fi

status=ok; [ ${#failed[@]} -gt 0 ] && status=degraded
news=$("$PY" -c 'import json,sys; print(len(json.load(open(sys.argv[1])).get("candidates",[])))' "$OUT/source-intake.json" 2>/dev/null || echo 0)
github=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1])).get("status","bilinmiyor"))' "$OUT/github-watch.json" 2>/dev/null || echo bilinmiyor)
printf '{"ts":"%s","status":"%s","failed":"%s","news_items":%s,"github_schedule":"%s","run":"%s","publish_enabled":false}\n' \
  "$TS" "$status" "${failed[*]:-}" "$news" "$github" "$RUN" | tee "$STATE/heartbeat.json" >>"$STATE/uptime.log"

# Sunucu paketi (GitHub server-sync.yml okur): son çalışmalar, Türkiye karşılığı adayları, kaynak ölçüsü.
"$PY" -m app.server_sync export --state "$STATE" --out "$EXPORT" >>"$RUN/log.txt" 2>&1 || echo "paket yazılamadı" >>"$RUN/log.txt"
# Paket yazıldı: aktarım GitHub'ın zamanlayıcısı beklenmeden başlatılır (23 Aralık 2026). Yalnız iş başlatır; saatlik bekçi yedektir.
timeout 120 "$PY" -m app.github_watch "$OUT" --paket >>"$RUN/log.txt" 2>&1 || echo "aktarım başlatılamadı" >>"$RUN/log.txt"

# Eski çalışma klasörleri temizlenir (son KEEP_RUNS kalır).
ls -1d "$STATE"/runs/*/ 2>/dev/null | sort | head -n -"$KEEP_RUNS" | xargs -r rm -rf
exit 0
