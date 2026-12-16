#!/bin/bash
# Kontrollü gerçek yazım testi (editör onayı 16 Aralık 2026): YALNIZ test/hafiza-yazim dalına yazar.
# data dalına, main'e ve üretim dosyalarına yazım yoktur; push hedefi bu betikte sabittir.
# Kullanım: hafiza_yazim_testi.sh <gelen.duckdb> <depo_dizini (data dalı checkout'u, yazma kimlikli)> <cikti_dizini>
# Aşamalar: A) aynı veride iki kuru çalışma  B) gerçek yazım + uzak doğrulama + aynı işlemin ikinci yazımı
#           C) başarısızlık: kesilen birleştirme geri alınır ve yeniden başlatılır; reddedilen push uzağı değiştirmez
#           D) gerçek yazımdan sonra tekrar kuru çalışma (beklenen: yeni satır 0)
set -euo pipefail
GELEN=$(realpath "$1"); DEPO=$(realpath "$2"); O=$(realpath -m "$3"); K=$(cd "$(dirname "$0")" && pwd)
PY=${PYTHON:-python}; HEDEF=refs/heads/test/hafiza-yazim; ARS=archive/research.duckdb
mkdir -p "$O"; sha() { sha256sum "$1" | cut -d' ' -f1; }
RAPOR="$O/RAPOR.md"; : > "$RAPOR"; r() { echo "$*" >> "$RAPOR"; }
uzak_sha() { git -C "$DEPO" ls-remote origin "$1" | cut -f1; }
DATA_ONCE=$(uzak_sha refs/heads/data); MAIN_ONCE=$(uzak_sha refs/heads/main); DATA_ARSIV_SHA=$(sha "$DEPO/$ARS")
cp "$DEPO/$ARS" "$O/data_kopya.duckdb"   # kuru çalışmalar ve karşılaştırma için değişmez başvuru
r "# Kalıcı hafıza: kontrollü gerçek yazım testi"; r ""
r "- hedef dal: \`test/hafiza-yazim\` (data dalına yazım yok)"; r "- data dalı başı (önce): \`$DATA_ONCE\`"
r "- data hazinesi SHA-256 (önce): \`$DATA_ARSIV_SHA\`"; GELEN_SHA=$(sha "$GELEN"); r "- gelen intake hazinesi SHA-256: \`$GELEN_SHA\`"; r ""

# A) İki kuru çalışma (aynı veri)
for i in 1 2; do bash "$K/kuru_hafiza.sh" "$GELEN" "$O/data_kopya.duckdb" "$O/kuru$i" > "$O/kuru$i.log" 2>&1 || { cat "$O/kuru$i.log"; exit 1; }; done
mkdir -p "$O/k"; cp "$O/kuru1/ozet-2_birlestirme_1.pkl" "$O/k/ozet-kuru1.pkl"; cp "$O/kuru2/ozet-2_birlestirme_1.pkl" "$O/k/ozet-kuru2.pkl"
r "## Başlangıç arşivi (data dalı, değişmez başvuru)"; r ""
r "- SHA-256: \`$DATA_ARSIV_SHA\` · boyut: $(stat -c%s "$O/data_kopya.duckdb") bayt"
r "- tablo bazında kayıt sayıları: \`$($PY -c "import json;a=json.loads(open('$O/kuru1/anlik.jsonl').readline());print(json.dumps(a['sayim'],ensure_ascii=False))")\`"
r "- toplam: $($PY -c "import json;a=json.loads(open('$O/kuru1/anlik.jsonl').readline());print(sum(a['sayim'].values()))") satır"; r ""
r "## A) Aynı veride iki kuru çalışma"; r ""; sed -n '/^| aşama/,/^KORUMA/p' "$O/kuru1/ozet.md" >> "$RAPOR"; r ""
r "- iki kuru çalışmanın sonucu satır satır: \`$($PY "$K/kuru_olcum.py" karsilastir "$O/k" kuru1 kuru2 | cut -d' ' -f4-)\`"
r "- kuru çalışmalardan sonra data hazinesi SHA-256: \`$(sha "$O/data_kopya.duckdb")\` ($([ "$(sha "$O/data_kopya.duckdb")" = "$DATA_ARSIV_SHA" ] && echo değişmedi || echo DEĞİŞTİ))"; r ""

# B) Gerçek yazım (test dalı)
cd "$DEPO"; git checkout -q -B test/hafiza-yazim
git config user.name 'agroengine-memory[bot]'; git config user.email 'agroengine-memory@users.noreply.github.com'
yaz() {  # $1 etiket: birleştir, commit, push, uzak doğrula
  $PY "$K/kuru_olcum.py" zaman "$O/zaman-$1.txt" -- $PY "$K/hafiza_birlestir.py" "$GELEN" "$DEPO/$ARS" > "$O/birlestir-$1.log" 2>&1
  git add "$ARS"
  if git diff --cached --quiet; then echo "commit_yok"; return; fi
  git commit -q -m "Hafıza yazım testi ($1) ${GITHUB_RUN_ID:-yerel}"
  [ "$HEDEF" = refs/heads/test/hafiza-yazim ] || { echo "hedef dal değişmiş: $HEDEF" >&2; exit 2; }
  # Kiralı push: yalnız son okunan uzak SHA hâlâ geçerliyse yazılır (eşzamanlı ya da geç tamamlanan push ezilmez).
  KIRA=$(uzak_sha $HEDEF)
  timeout 120s git push -q --force-with-lease="$HEDEF:$KIRA" origin "HEAD:$HEDEF"
  echo "commit=$(git rev-parse HEAD)"
}
dogrula() {  # uzak dosyayı indir, SHA ve satırlar
  git fetch -q --depth=1 origin "$HEDEF"; git show FETCH_HEAD:$ARS > "$O/uzak-$1.duckdb"
  $PY "$K/kuru_olcum.py" anlik "$O/uzak-$1.duckdb" "uzak_$1" "$O/k" > /dev/null
  $PY "$K/kuru_olcum.py" anlik "$DEPO/$ARS" "yerel_$1" "$O/k" > /dev/null
  echo "| $1 | $(sha "$DEPO/$ARS") | $(sha "$O/uzak-$1.duckdb") | $([ "$(sha "$DEPO/$ARS")" = "$(sha "$O/uzak-$1.duckdb")" ] && echo eşit || echo FARKLI) | $($PY -c "import json;a=[json.loads(l) for l in open('$O/k/anlik.jsonl')];print(sum(a[-2]['sayim'].values()),'/',sum(a[-1]['sayim'].values()))") | $($PY "$K/kuru_olcum.py" karsilastir "$O/k" "uzak_$1" "kuru1" | cut -d' ' -f4-) |"
}
Y1=$(yaz yazim_1); D1=$(dogrula yazim_1)
Y2=$(yaz yazim_2_ayni_girdi); D2=$(dogrula yazim_2_ayni_girdi)
cp "$O/k/ozet-uzak_yazim_1.pkl" "$O/k/ozet-u1.pkl"; cp "$O/k/ozet-uzak_yazim_2_ayni_girdi.pkl" "$O/k/ozet-u2.pkl"
r "## B) Gerçek yazım (test/hafiza-yazim) ve aynı işlemin ikinci kez çalıştırılması"; r ""
r "| yazım | yerel SHA-256 | uzak SHA-256 | SHA | satır (uzak / yerel) | uzak içerik = kuru tahmin |"; r "|---|---|---|---|---|---|"
r "$D1"; r "$D2"; r ""
r "- yazım 1: $Y1 · süre/tepe RSS: $(grep -o '[0-9.]*s$' "$O/zaman-yazim_1.txt" | head -1) / $(awk -F': ' '/Maximum resident/{print int($2/1024)}' "$O/zaman-yazim_1.txt") MB"
C1=${Y1#commit=}; git fetch -q origin "$HEDEF"; C1KEZ=$(git log --format=%H FETCH_HEAD | grep -c "^$C1$" || true)
r "- yazım 1 commit'i uzak test dalı geçmişinde: $C1KEZ kez (beklenen 1)"
r "- yazım 2 (aynı girdi): $Y2"
r "- yazım 1 → yazım 2 satır farkı: \`$($PY "$K/kuru_olcum.py" karsilastir "$O/k" u1 u2 | cut -d' ' -f4-)\` (beklenen: ayni, mükerrer yok)"; r ""

# C) Beş kesinti noktası. Her noktada: SIGKILL → arşiv açılır mı, satırlar "önce" ya da "tam" durumda mı (yarım yok) →
#    toparlanma (yarım dosyalar temizlenir, aynı işlem yeniden çalışır) → içerik temiz sonuçla satır satır aynı mı,
#    anahtar tekrarı 0 mı. Push noktasında yerel duruma güvenilmez: uzak dal SHA'sı ls-remote ile yeniden okunur.
r "## C) Beş kesinti noktasında toparlanma"; r ""
r "| kesinti noktası | kesme | arşiv açılır | kesme sonrası durum | toparlanma | toparlanma sonrası = temiz sonuç | anahtar tekrarı | uzak test dalı | kaynak arşiv SHA-256 |"
r "|---|---|---|---|---|---|---|---|---|"
kaynak_sha() { [ "$(sha "$O/data_kopya.duckdb")" = "$DATA_ARSIV_SHA" ] && [ "$(sha "$GELEN")" = "$GELEN_SHA" ] && echo "değişmedi" || echo "DEĞİŞTİ"; }
ONCE_SATIR=$($PY -c "import json;a=[json.loads(l) for l in open('$O/kuru1/anlik.jsonl')];print(sum(a[0]['sayim'].values()))")
TAM_SATIR=$($PY -c "import json;a=[json.loads(l) for l in open('$O/kuru1/anlik.jsonl')];print(sum(a[1]['sayim'].values()))")
satir() { $PY -c "import duckdb,sys; c=duckdb.connect(sys.argv[1],read_only=True); print(sum(c.execute(f'SELECT count(*) FROM \"{t}\"').fetchone()[0] for (t,) in c.execute(\"SELECT table_name FROM information_schema.tables WHERE table_schema='main'\").fetchall())); c.close()" "$1" 2>&1 | tail -1; }
UZAK_C_ONCE=$(uzak_sha $HEDEF)
for nokta in baslangic yazma commit_oncesi sikistirma; do
  cp "$O/data_kopya.duckdb" "$DEPO/$ARS"; rm -f "$DEPO/$ARS.wal" "$DEPO/$ARS.shrink"
  # Kesme bu koşucunun kendi SIGKILL'idir (OOM değil): çocuğun çıkış kodu -9 ve tepe RSS'i ölçülür.
  set +e; $PY "$K/kuru_olcum.py" zaman "$O/kesme-$nokta.zaman" -- $PY "$K/kesme_kosucu.py" $nokta "$GELEN" "$DEPO/$ARS" > "$O/kesme-$nokta.log" 2>&1; set -e
  kod=$(awk -F': ' '/Exit status/{print $2}' "$O/kesme-$nokta.zaman"); RSS=$(awk -F': ' '/Maximum resident/{print int($2/1024)}' "$O/kesme-$nokta.zaman")
  KES=$([ "$kod" = "-9" ] && echo "SIGKILL (kendi, tepe RSS ${RSS} MB)" || echo "ULAŞILMADI (çıkış $kod)")
  n=$(satir "$DEPO/$ARS")
  case "$n" in "$ONCE_SATIR") DURUM="önce ($n satır)";; "$TAM_SATIR") DURUM="tam ($n satır)";; *[!0-9]*|"") DURUM="BOZUK: $n";; *) DURUM="YARIM ($n satır)";; esac
  ACIK=$(echo "$n" | grep -qE '^[0-9]+$' && echo evet || echo HAYIR)
  # Toparlanma: yarım kalan geçici dosyalar silinir, aynı birleştirme yeniden çalışır (dosya geri sarılmaz).
  rm -f "$DEPO/$ARS.wal" "$DEPO/$ARS.shrink"; $PY "$K/hafiza_birlestir.py" "$GELEN" "$DEPO/$ARS" > /dev/null
  $PY "$K/kuru_olcum.py" anlik "$DEPO/$ARS" "toparlanma_$nokta" "$O/k" > /dev/null
  ESIT=$($PY "$K/kuru_olcum.py" karsilastir "$O/k" kuru1 "toparlanma_$nokta" | cut -d' ' -f4-)
  TEKRAR=$($PY -c "import json;a=[json.loads(l) for l in open('$O/k/anlik.jsonl')];print(sum(a[-1]['anahtar_tekrari'].values()))")
  r "| $nokta | $KES | $ACIK | $DURUM | yarım dosyalar silindi, birleştirme yeniden | $ESIT | $TEKRAR | $([ "$(uzak_sha $HEDEF)" = "$UZAK_C_ONCE" ] && echo değişmedi || echo DEĞİŞTİ) | $(kaynak_sha) |"
done
git checkout -q -- "$ARS"; rm -f "$DEPO/$ARS.wal" "$DEPO/$ARS.shrink"
GERI=$([ "$(sha "$DEPO/$ARS")" = "$(sha "$O/uzak-yazim_2_ayni_girdi.duckdb")" ] && echo "son commit'e döndü" || echo "DÖNMEDİ")
# Push kesintisi: istemci kesilse bile GitHub commit'i kabul etmiş olabilir. Bu yüzden yerel duruma ve push çıkış
# koduna güvenilmez; uzak dal SHA'sı ls-remote ile yeniden okunur ve yalnız uzak eski commit'teyse push yeniden yapılır.
# Kesme anı birkaç gecikmeyle denenir (her biri yeni bir commit; arşiv içeriği değişmez, yalnız işaret dosyası).
PUSH_SATIR=""; PUSH_HATA=0
for gecikme in 0.01 0.05 0.2 0.5 1.0; do
  echo "push kesinti testi ${GITHUB_RUN_ID:-yerel} $gecikme $(date -u +%FT%T.%NZ)" > "$DEPO/archive/yazim-testi.txt"
  git add archive/yazim-testi.txt; git commit -q -m "Hafıza yazım testi: push kesintisi ($gecikme sn)"
  YEREL=$(git rev-parse HEAD); ESKI=$(uzak_sha $HEDEF)
  set +e; timeout -s KILL $gecikme git push -q --force-with-lease="$HEDEF:$ESKI" origin "HEAD:$HEDEF" 2>/dev/null; pk=$?; set -e
  # Kesilen push sunucuda sonradan tamamlanabilir (16 Aralık GitHub koşusunda görüldü: ilk ls-remote eski SHA'yı
  # gösterdi, ardından ref bizim commit'e geçti). Bu yüzden: uzak SHA birkaç kez okunur; yalnız uzak eski commit'te
  # kalmaya devam ediyorsa push yeniden denenir; push reddedilirse uzak yeniden okunur (kör tekrar yok).
  D=""; T=""; OKUMA=0
  for deneme in 1 2 3 4 5 6; do
    sleep 2; OKUNAN=$(uzak_sha $HEDEF); OKUMA=$((OKUMA+1))
    if [ "$OKUNAN" = "$YEREL" ]; then D="${D:-uzakta commit oluşmuş}"; T="${T:-yeniden push yok}"; break
    elif [ "$OKUNAN" = "$ESKI" ]; then
      [ $deneme -lt 3 ] && continue      # sunucu hâlâ işliyor olabilir; önce bekle
      D="uzak eski commit'te (${OKUMA}. okuma)"
      if timeout 120s git push -q --force-with-lease="$HEDEF:$ESKI" origin "HEAD:$HEDEF" 2>> "$O/push-yeniden.log"; then T="push yeniden yapıldı (kiralı)"
      else T="yeniden push reddedildi → uzak yeniden okundu"; fi
    else D="BEKLENMEYEN uzak SHA $OKUNAN"; T="-"; PUSH_HATA=1; break; fi
  done
  D="$D; ${OKUMA} ls-remote okuması"
  SON=$(uzak_sha $HEDEF)
  # Mükerrer commit yok: yerel commit uzak geçmişte tam bir kez, uzak baş = yerel HEAD.
  git fetch -q origin "$HEDEF"; KEZ=$(git log --format=%H FETCH_HEAD | grep -c "^$YEREL$" || true)
  [ "$SON" = "$YEREL" ] && [ "$KEZ" = 1 ] || PUSH_HATA=1
  KS=$(kaynak_sha); [ "$KS" = değişmedi ] || PUSH_HATA=1
  PUSH_SATIR="$PUSH_SATIR\n| $gecikme sn | $( { [ $pk -eq 137 ] || [ $pk -eq 124 ]; } && echo "SIGKILL (timeout çıkışı $pk)" || echo "kesilmeden bitti ($pk)") | $D | $T | $([ "$SON" = "$YEREL" ] && echo "eşit" || echo "FARKLI") | $KEZ | $KS |"
done
git show FETCH_HEAD:$ARS > "$O/uzak-push.duckdb"
$PY "$K/kuru_olcum.py" anlik "$O/uzak-push.duckdb" uzak_push "$O/k" > /dev/null
PESIT=$($PY "$K/kuru_olcum.py" karsilastir "$O/k" u2 uzak_push | cut -d' ' -f4-)
PSHA=$([ "$(sha "$O/uzak-push.duckdb")" = "$(sha "$DEPO/$ARS")" ] && echo eşit || echo FARKLI)
r "| push | $([ $PUSH_HATA -eq 0 ] && echo "5 deneme" || echo "HATA") | evet (uzaktan okundu) | aşağıdaki tablo | uzak SHA okunarak | $PESIT (uzak arşiv SHA $PSHA) | $($PY -c "import json;a=[json.loads(l) for l in open('$O/k/anlik.jsonl')];print(sum(a[-1]['anahtar_tekrari'].values()))") | $([ $PUSH_HATA -eq 0 ] && echo "(yerel HEAD ile eşit)" || echo "(YEREL İLE FARKLI)") | $(kaynak_sha) |"
r ""
r "Push kesintisi ayrıntısı (her satırda uzak dal SHA'sı push sonrası ls-remote ile yeniden okundu):"; r ""
r "| kesme | push | ls-remote sonucu | karar | toparlanma sonrası uzak = yerel HEAD | commit uzak geçmişte kaç kez | kaynak arşiv SHA-256 |"; r "|---|---|---|---|---|---|---|"
r "$(echo -e "${PUSH_SATIR#\\n}")"
SON=$(uzak_sha $HEDEF)
r ""
# Reddedilen push (eski kira): uzak değişmemeli.
git commit -q --allow-empty -m "reddedilmesi beklenen push (eski kira)"
if timeout 60s git push -q --force-with-lease="$HEDEF:0000000000000000000000000000000000000001" origin "HEAD:$HEDEF" 2> "$O/red.log"; then RED="KABUL EDİLDİ (beklenmiyordu)"; else RED="reddedildi"; fi
git reset -q --hard HEAD~1
r "- git checkout ile geri alma (son commit): $GERI"
r "- eski kira ile push: $RED; uzak test dalı sonra: \`$(uzak_sha $HEDEF)\` $([ "$(uzak_sha $HEDEF)" = "$SON" ] && echo "(değişmedi)" || echo "(DEĞİŞTİ)")"
r ""

# D) Gerçek yazımdan sonra tekrar kuru çalışma (kaynak: test dalındaki yazılmış arşiv)
bash "$K/kuru_hafiza.sh" "$GELEN" "$O/uzak-yazim_2_ayni_girdi.duckdb" "$O/kuru3" > "$O/kuru3.log" 2>&1 || { cat "$O/kuru3.log"; exit 1; }
r "## D) Gerçek yazımdan sonra tekrar kuru çalışma"; r ""; sed -n '/^| aşama/,/^KORUMA/p' "$O/kuru3/ozet.md" >> "$RAPOR"; r ""
# Temizlik: geçici çalışma dosyaları silinir; ardından kalıntı (wal, shrink, geçici, git kilidi) aranır.
rm -rf "$O/kuru1/is" "$O/kuru2/is" "$O/kuru3/is" "$O"/uzak-*.duckdb "$O/bos.txt"
KALINTI=$( { find "$DEPO" "$O" \( -name '*.wal' -o -name '*.shrink' -o -name '*.tmp' -o -name '*.lock' \) -print; ls "$(dirname "$GELEN")"/*.wal "$(dirname "$GELEN")"/*.shrink 2>/dev/null || true; } | sort -u)
[ -n "$(git -C "$DEPO" status --porcelain --untracked-files=all)" ] && KALINTI="$KALINTI git_calisma_agaci_temiz_degil"
DATA_SONRA=$(uzak_sha refs/heads/data); MAIN_SONRA=$(uzak_sha refs/heads/main)
r "## Sonuç"; r ""
r "- data dalı başı önce / sonra: \`$DATA_ONCE\` / \`$DATA_SONRA\` ($([ "$DATA_ONCE" = "$DATA_SONRA" ] && echo "değişmedi" || echo "DEĞİŞTİ — başka bir yazıcı ilerletmiş olabilir; bu test data'ya push etmez"))"
r "- main dalı başı önce / sonra: \`$MAIN_ONCE\` / \`$MAIN_SONRA\` ($([ "$MAIN_ONCE" = "$MAIN_SONRA" ] && echo değişmedi || echo "DEĞİŞTİ — başka bir yazıcı; bu test main'e push etmez"))"
r "- data hazinesi kopyası SHA-256 sonda: \`$(sha "$O/data_kopya.duckdb")\` ($([ "$(sha "$O/data_kopya.duckdb")" = "$DATA_ARSIV_SHA" ] && echo değişmedi || echo DEĞİŞTİ))"
r "- geçici dosya / kilit kalıntısı: $([ -z "$KALINTI" ] && echo yok || echo "VAR: $KALINTI")"
r "- 6.340 kaynağı boş kayda kaynak eklenmedi; bu test yalnız birleştirme yazımını sınar."
# Tek kabul raporu: her ölçüt raporun kendi satırlarından türetilir (elle yazılmaz).
kabul() { if eval "$2"; then echo "| $1 | GEÇTİ |"; else echo "| $1 | KALDI |"; KALAN=$((KALAN+1)); fi; }
KALAN=0; KR="$O/KABUL_RAPORU.md"
{
echo "# Kesinti-kurtarma kabul raporu"; echo
echo "- koşu: ${GITHUB_RUN_ID:-yerel} · hedef dal: test/hafiza-yazim · data/main yazımı: yok"; echo
echo "| kabul ölçütü | sonuç |"; echo "|---|---|"
kabul "Değişmezlik: kaynak data arşivinin SHA-256'sı değişmedi" '[ "$(sha "$O/data_kopya.duckdb")" = "$DATA_ARSIV_SHA" ]'
kabul "Üretim izolasyonu: data dalı başı değişmedi" '[ "$DATA_ONCE" = "$DATA_SONRA" ]'
kabul "Üretim izolasyonu: main dalı başı değişmedi" '[ "$MAIN_ONCE" = "$MAIN_SONRA" ]'
kabul "İki kuru çalışma satır satır aynı" 'grep -q "iki kuru çalışmanın sonucu satır satır: .ayni." "$RAPOR"'
kabul "Uzak doğrulama: uzaktan okunan arşiv SHA-256 = yerel (yazım 1 ve 2)" '[ "$(grep -c "^| yazim_.* | eşit |" "$RAPOR")" = 2 ]'
kabul "Uzak içerik = kuru çalışma tahmini (satır satır)" '[ "$(grep "^| yazim_" "$RAPOR" | grep -c "| ayni |$")" = 2 ]'
kabul "Tekrar çalıştırma: aynı girdiyle ikinci yazım yeni satır üretmedi" 'grep -q "yazım 1 → yazım 2 satır farkı: .ayni." "$RAPOR"'
for n in baslangic yazma commit_oncesi sikistirma; do
  kabul "Kesinti '$n': SIGKILL, arşiv açılır, yarım durum yok, toparlanma = temiz sonuç, tekrar 0"     'grep "^| $n |" "$RAPOR" | grep -q "| SIGKILL (kendi, tepe RSS [0-9]* MB) | evet | \(önce\|tam\) (.*| ayni | 0 |"'
done
kabul "Kesinti 'push': her denemede uzak SHA yeniden okundu, uzak = yerel HEAD, commit tam bir kez, uzak arşiv = son yazım" '[ $PUSH_HATA -eq 0 ] && grep "^| push |" "$RAPOR" | grep -q "ayni (uzak arşiv SHA eşit) | 0 | (yerel HEAD ile eşit)"'
kabul "Kesinti 'push': en az bir denemede push gerçekten kesildi (SIGKILL)" 'grep -A8 "^| kesme | push |" "$RAPOR" | grep -q "| SIGKILL (timeout çıkışı"'
kabul "Her senaryoda kaynak arşiv (data kopyası ve gelen) SHA-256 değişmedi" '! grep -A7 "^| kesinti noktası" "$RAPOR" | grep "^| [a-z]" | grep -v "^| kesinti noktası" | grep -qv "| değişmedi |$" && ! grep -A8 "^| kesme | push |" "$RAPOR" | grep "^| [0-9]" | grep -qv "| değişmedi |$"'
kabul "Yazım 1 commit'i uzak geçmişte tam bir kez" 'grep -q "yazım 1 commit.i uzak test dalı geçmişinde: 1 kez" "$RAPOR"'
kabul "Test sonunda geçici dosya ve kilit kalmadı" 'grep -q "geçici dosya / kilit kalıntısı: yok" "$RAPOR"'
kabul "Geri alma: git checkout son commit'e döndü" 'grep -q "geri alma (son commit): son commit.e döndü" "$RAPOR"'
kabul "Eski kira ile push reddedildi ve uzak değişmedi" 'grep -q "eski kira ile push: reddedildi; .*(değişmedi)" "$RAPOR"'
kabul "Ekleme-yalnız tablolarda eski kayıt ezilmedi (kuru 1, kuru 3)" '[ "$(grep -c "^KORUMA ihlal_yok" "$O/kuru1/ozet.md" "$O/kuru3/ozet.md" | grep -c ":1")" = 2 ]'
kabul "Yazımdan sonra kuru çalışma yeni satır üretmedi" 'grep "^| 2_birlestirme_1 |" "$O/kuru3/ozet.md" | grep -q "^| 2_birlestirme_1 | [0-9]* | 0 | 0 | 0 | 0 | 0 |"'
echo; echo "**Toplam: $([ $KALAN -eq 0 ] && echo "bütün ölçütler GEÇTİ" || echo "$KALAN ölçüt KALDI")**"
echo; echo "Ayrıntı: RAPOR.md (aynı dizin). 6.340 kaynağı boş kayda kaynak eklenmedi; bu test yalnız birleştirme yazımını sınar."
} > "$KR"
cat "$RAPOR"; echo; cat "$KR"
[ $KALAN -eq 0 ] || exit 1
