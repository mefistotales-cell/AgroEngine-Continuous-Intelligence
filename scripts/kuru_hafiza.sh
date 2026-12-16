#!/bin/bash
# Kalıcı hafıza kuru denemesi: persist-memory'nin AYNI birleştirme betiği (scripts/hafiza_birlestir.py) data hazinesinin
# KOPYASINA uygulanır. Kaynak hazine dosyasına dokunulmaz (SHA-256 önce/sonra), push ve issue yoktur.
# Kullanım: kuru_hafiza.sh <gelen.duckdb> <data_hazinesi.duckdb> <cikti_dizini>
set -euo pipefail
GELEN=$1; KAYNAK=$2; O=$3; K=$(dirname "$0"); mkdir -p "$O/is"
PY=${PYTHON:-python}
sha() { sha256sum "$1" | cut -d' ' -f1; }
KAYNAK_SHA_ONCE=$(sha "$KAYNAK"); GELEN_SHA_ONCE=$(sha "$GELEN")
cp "$KAYNAK" "$O/is/temiz.duckdb"; cp "$KAYNAK" "$O/is/kesik.duckdb"
$PY "$K/kuru_olcum.py" anlik "$GELEN" gelen_intake "$O/gelen"  # yalnız başvuru; aşama sırasına girmez
$PY "$K/kuru_olcum.py" anlik "$O/is/temiz.duckdb" 1_data_once "$O"
# 1) Temiz birleştirme (gerçek yazımın yapacağı işlem) ve aynı girdiyle ikinci birleştirme.
$PY "$K/kuru_olcum.py" zaman "$O/t1.txt" -- $PY "$K/hafiza_birlestir.py" "$GELEN" "$O/is/temiz.duckdb"
$PY "$K/kuru_olcum.py" anlik "$O/is/temiz.duckdb" 2_birlestirme_1 "$O"
$PY "$K/kuru_olcum.py" zaman "$O/t2.txt" -- $PY "$K/hafiza_birlestir.py" "$GELEN" "$O/is/temiz.duckdb"
$PY "$K/kuru_olcum.py" anlik "$O/is/temiz.duckdb" 3_birlestirme_2_ayni_girdi "$O"
# 2) Yarım kalan işlem: birleştirme SIGKILL ile kesilir, dosya açılabilir olmalı ve yeniden başlatılan birleştirme
#    temiz sonuçla satır satır aynı olmalı. Kesme anı birkaç noktada denenir.
KESIK_SONUC=""
for gecikme in 0.3 0.8 1.5; do
  cp "$KAYNAK" "$O/is/kesik.duckdb"; rm -f "$O/is/kesik.duckdb.wal"
  $PY "$K/hafiza_birlestir.py" "$GELEN" "$O/is/kesik.duckdb" > /dev/null 2>&1 & p=$!
  sleep $gecikme; if kill -9 $p 2>/dev/null; then durum=kesildi; else durum=kesilmeden_bitti; fi; wait $p 2>/dev/null || true
  acilir=$($PY -c "import duckdb,sys; c=duckdb.connect(sys.argv[1]); c.execute('SELECT count(*) FROM intake_versions').fetchone(); c.close(); print('evet')" "$O/is/kesik.duckdb" 2>&1 | tail -1)
  $PY "$K/hafiza_birlestir.py" "$GELEN" "$O/is/kesik.duckdb" > /dev/null
  $PY "$K/kuru_olcum.py" anlik "$O/is/kesik.duckdb" "kesik_${gecikme}" "$O" > /dev/null
  karsi=$($PY "$K/kuru_olcum.py" karsilastir "$O" 2_birlestirme_1 "kesik_${gecikme}" || true)
  KESIK_SONUC="$KESIK_SONUC\n| ${gecikme} sn | $durum | $acilir | ${karsi#KARSILASTIR * * } |"
done
KAYNAK_SHA_SONRA=$(sha "$KAYNAK"); GELEN_SHA_SONRA=$(sha "$GELEN")
# Kesik denemelerin anlık görüntüleri rapor tablosuna girmez (aşama sırası temiz birleştirmedir).
grep -v '"etiket": "kesik_' "$O/anlik.jsonl" > "$O/anlik.tmp" && mv "$O/anlik.tmp" "$O/anlik.jsonl"
touch "$O/bellek.tsv"
{
echo "### Kalıcı hafıza kuru denemesi"
echo
echo "| denetim | sonuç |"; echo "|---|---|"
echo "| data hazinesi SHA-256 önce | $KAYNAK_SHA_ONCE |"
echo "| data hazinesi SHA-256 sonra | $KAYNAK_SHA_SONRA |"
echo "| data hazinesi değişmedi | $([ "$KAYNAK_SHA_ONCE" = "$KAYNAK_SHA_SONRA" ] && echo evet || echo HAYIR) |"
echo "| gelen intake hazinesi değişmedi | $([ "$GELEN_SHA_ONCE" = "$GELEN_SHA_SONRA" ] && echo evet || echo HAYIR) |"
echo "| birleştirme 1 süre / tepe RSS | $(awk -F': ' '/Elapsed/{print $2}' "$O/t1.txt") / $(awk -F': ' '/Maximum resident/{print int($2/1024)}' "$O/t1.txt") MB |"
echo "| birleştirme 2 süre / tepe RSS | $(awk -F': ' '/Elapsed/{print $2}' "$O/t2.txt") / $(awk -F': ' '/Maximum resident/{print int($2/1024)}' "$O/t2.txt") MB |"
echo "| gerçek yazımda data'ya gidecek dosya boyutu | $(stat -c%s "$O/is/temiz.duckdb") bayt (sınır 90000000) |"
echo "| gerçek yazımda data'ya gidecek dosya SHA-256 | $(sha "$O/is/temiz.duckdb") |"
echo
echo "Yarım kalan işlem (SIGKILL) ve yeniden başlatma; beklenen: açılır=evet, temiz sonuçla 'ayni':"
echo
echo "| kesme anı | durum | dosya açılır | yeniden başlatma sonrası temiz sonuçla |"; echo "|---|---|---|---|"
echo -e "${KESIK_SONUC#\\n}"
echo
echo "Kuru çalışma ile gerçek yazım farkı: aynı birleştirme betiği ve aynı girdi kullanıldı. Kuru çalışmada YAPILMAYANLAR:"
echo "data dalına commit/push (Commit and push archive), uzak arşiv doğrulaması (Verify remote archive), günlük editör"
echo "issue'su ve kuyruk geçmişi commit'i, haftalık eksikler issue'su, taslak issue'ları."
echo
} > "$O/ozet.md"
KORUMA=0; $PY "$K/kuru_olcum.py" rapor "$O" --kati >> "$O/ozet.md" || KORUMA=$?
cat "$O/ozet.md"
[ "$KAYNAK_SHA_ONCE" = "$KAYNAK_SHA_SONRA" ] && [ "$GELEN_SHA_ONCE" = "$GELEN_SHA_SONRA" ] && [ $KORUMA -eq 0 ]
