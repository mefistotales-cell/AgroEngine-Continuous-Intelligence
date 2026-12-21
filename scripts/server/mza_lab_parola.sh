#!/usr/bin/env bash
# MZA laboratuvar sunucusu: SSH parola girişini aç / kapat / durumu göster.
# Yalnız .github/workflows/mza-lab-parola.yml ile, ssh standart girdisinden root olarak çalışır.
# Üretim sunucusunda ÇALIŞMAZ: toplam bellek ≥ 12 GB ise (üretim 24 GB, laboratuvar ~8 GB) durur.
# Yalnız /etc/ssh/sshd_config.d/00-mza.conf dosyasını yazar ya da siler. Yeni ayar `sshd -t` ile
# doğrulanmadan ssh yeniden yüklenmez; anahtarla giriş hiçbir durumda kapatılmaz.
set -euo pipefail

ISLEM="${1:-durum}"
DOSYA="${MZA_LAB_SSHD_DOSYA:-/etc/ssh/sshd_config.d/00-mza.conf}"
BELLEK_MB="${MZA_LAB_BELLEK_MB:-$(awk '/MemTotal/ {print int($2/1024)}' /proc/meminfo)}"

echo "hostname=$(hostname) bellek_mb=$BELLEK_MB islem=$ISLEM"
if [ "$BELLEK_MB" -ge 12000 ]; then
  echo "DURDURULDU: bellek ${BELLEK_MB} MB; bu üretim sunucusu olabilir. Hiçbir şey değişmedi."
  exit 3
fi

yeniden_yukle() {
  sshd -t
  systemctl reload ssh 2>/dev/null || systemctl restart ssh
}

case "$ISLEM" in
  parola-ac)
    printf '# MZA laboratuvarı: geçici parola girişi (mza-lab-parola.yml). Kurulum bitince parola-kapat.\nPasswordAuthentication yes\nPermitRootLogin yes\n' > "$DOSYA.yeni"
    chmod 644 "$DOSYA.yeni"
    mv "$DOSYA.yeni" "$DOSYA"
    yeniden_yukle || { rm -f "$DOSYA"; echo "sshd yapılandırması geçersiz; geri alındı."; exit 1; }
    ;;
  parola-kapat)
    rm -f "$DOSYA"
    yeniden_yukle
    ;;
  durum) ;;
  *) echo "islem: durum | parola-ac | parola-kapat"; exit 2 ;;
esac

echo "--- etkin sshd ayarları"
sshd -T 2>/dev/null | grep -E '^(port|passwordauthentication|permitrootlogin|pubkeyauthentication) ' || true
ls -l /etc/ssh/sshd_config.d/ 2>/dev/null || true
