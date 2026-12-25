#!/usr/bin/env bash
# AgroEngine sunucu kurulumu (Ubuntu 24.04). Sunucuda root olarak çalışır: ssh ... 'bash -s -- <adım>' < bootstrap.sh
# Adımlar:
#   check            — yalnızca okur: sürüm, bellek, disk, güvenlik duvarı, ssh ayarı
#   harden           — güncellemeler, otomatik güvenlik güncellemesi, swap, ufw, fail2ban, Docker
#   disable-password — şifreyle girişi kapatır (yalnızca anahtarla bağlanıldığı doğrulandıktan sonra)
#   prune-ports      — güvenlik duvarında SSH portu, 80 ve 443 dışındaki izinleri kaldırır
#   deploy           — AgroEngine'i DEPLOY_REF (commit) ile /opt/agroengine'e kurar, 4 saatlik systemd zamanlayıcısını açar
#   services         — V10-C: SearXNG (Docker, yalnızca 127.0.0.1:8888) ve Scrapy; deploy'dan sonra çalışır, doğrular
#   status           — servis, zamanlayıcı, son kalp atışı ve kesintisiz çalışma kaydı
#   bridge-setup     — salt okunur MZA köprüsü (127.0.0.1:8788). 8765 ve 8888 açılmaz; mevcut servisler durmaz
#   bridge-status    — anlık görüntü yaşı, mza-read ve cloudflared (yalnız okur; sır yazdırılmaz)
#   panel-setup      — panel (127.0.0.1:8790; ayrı kullanıcı agroengine-panel; yayın yok), tünel ve anlık görüntü.
#                      Önce deploy. MZA-Research-Core ve bridge-setup gerekmez
#   panel-status     — panel birimi, yerel /health, dinleme ve yönetici sayısı (yalnız okur; parola yazdırılmaz)
# Her adım tekrar çalıştırılabilir (idempotent). SSH portu SSH_PORT ile verilir (varsayılan 22666).
set -euo pipefail

STEP="${1:-check}"
SSH_PORT="${SSH_PORT:-22666}"
export DEBIAN_FRONTEND=noninteractive

say() { printf '\n== %s\n' "$*"; }

check() {
  say "Sistem"
  hostname
  lsb_release -ds 2>/dev/null || cat /etc/os-release
  uptime
  say "Bellek ve disk"
  free -m
  df -h /
  say "Güvenlik duvarı"
  (command -v ufw >/dev/null && ufw status verbose) || echo "ufw kurulu değil"
  say "fail2ban"
  (command -v fail2ban-client >/dev/null && fail2ban-client status sshd) || echo "fail2ban kurulu değil"
  say "Docker"
  (command -v docker >/dev/null && docker --version && docker compose version) || echo "Docker kurulu değil"
  say "SSH ayarı (etkin değerler)"
  sshd -T 2>/dev/null | grep -Ei '^(port|passwordauthentication|permitrootlogin|pubkeyauthentication) ' || true
  say "Kapsayıcılar"
  (command -v docker >/dev/null && docker ps --format '{{.Names}} {{.Status}} {{.Ports}}') || true
  say "Dinlenen portlar"
  ss -tlnp | awk 'NR==1 || /LISTEN/' | head -20
}

harden() {
  say "Paket güncellemesi"
  apt-get update -q
  apt-get -y -q -o DPkg::Lock::Timeout=600 -o Dpkg::Options::=--force-confold upgrade
  apt-get -y -q -o DPkg::Lock::Timeout=600 install unattended-upgrades ufw fail2ban ca-certificates curl

  say "Otomatik güvenlik güncellemeleri"
  cat >/etc/apt/apt.conf.d/20auto-upgrades <<'EOF'
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
EOF

  say "Swap (4 GB RAM için 2 GB)"
  if ! swapon --show | grep -q '/swapfile'; then
    fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
    grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  fi
  sysctl -w vm.swappiness=10 >/dev/null
  echo 'vm.swappiness=10' > /etc/sysctl.d/90-agroengine.conf

  say "Güvenlik duvarı (önce SSH portu açılır, sonra etkinleşir)"
  ufw allow "${SSH_PORT}/tcp" comment 'ssh'
  ufw allow 80/tcp comment 'http'
  ufw allow 443/tcp comment 'https'
  ufw default deny incoming
  ufw default allow outgoing
  ufw --force enable

  say "fail2ban (ssh, port ${SSH_PORT})"
  cat >/etc/fail2ban/jail.d/agroengine.local <<EOF
[sshd]
enabled = true
port = ${SSH_PORT}
backend = systemd
maxretry = 5
findtime = 10m
bantime = 1h
EOF
  systemctl enable --now fail2ban
  systemctl restart fail2ban

  say "Docker (Ubuntu paketleri; güvenlik güncellemeleri otomatik gelir)"
  apt-get -y -q -o DPkg::Lock::Timeout=600 install docker.io docker-compose-v2
  systemctl enable --now docker

  check
}

disable_password() {
  # Bu betik anahtarla açılmış oturumda çalışır; yine de anahtar dosyasının dolu olduğunu denetle.
  if [ ! -s /root/.ssh/authorized_keys ]; then
    echo "HATA: /root/.ssh/authorized_keys boş; şifre kapatılmadı." >&2
    exit 1
  fi
  say "Şifreyle girişi kapat (anahtar girişi açık kalır)"
  # sshd ilk okuduğu değeri kullanır; 10- öneki 50-cloud-init.conf'tan önce okunmasını sağlar.
  cat >/etc/ssh/sshd_config.d/10-agroengine.conf <<'EOF'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
PubkeyAuthentication yes
EOF
  sshd -t
  systemctl reload ssh || systemctl reload sshd
  sshd -T | grep -Ei '^(passwordauthentication|permitrootlogin) '
}

prune_ports() {
  say "Güvenlik duvarı: yalnızca SSH (${SSH_PORT}), 80 ve 443 kalır"
  keep=" ${SSH_PORT}/tcp 80/tcp 443/tcp "
  # Numaralı kurallar sondan başa silinir (silince numaralar kaymasın).
  ufw status numbered | sed -n 's/^\[ *\([0-9]\+\)\] \([^ ]\+\).*ALLOW IN.*/\1 \2/p' | sort -rn | while read -r num port; do
    case "$keep" in
      *" $port "*) ;;
      *) echo "kaldırılıyor: $port (kural $num)"; ufw --force delete "$num" ;;
    esac
  done
  ufw status verbose
}

# Yapay zekâ ortam dosyası: yalnız varlığı ve anahtar adları yazılır, değerler asla.
ai_durum() {
  if [ -s /etc/agroengine/ai.env ]; then
    echo "yapay zekâ ortam dosyası: var; anahtar adları: $(cut -d= -f1 /etc/agroengine/ai.env | grep -E '_API_KEY$' | tr '\n' ' ')"
  else
    echo "yapay zekâ ortam dosyası: yok (model adımları güvenli yedek yola düşer)"
  fi
}

# 24 saatlik sunucu testi (docs/STRES_TESTI_24S.md). Biten bir testin klasörü yenisinden önce kenara alınır.
stres_durum() {
  systemctl status agroengine-stres.service --no-pager -n 0 2>&1 | head -8 || true
  F=/var/lib/agroengine/stres/reports/LIVE_STATUS.json
  if [ -f "$F" ]; then head -c 3000 "$F"; echo; else echo "canlı durum dosyası yok"; fi
  systemctl list-timers agroengine-cycle.timer --no-pager || true
  free -m
  uptime
}

stres_baslat() {
  [ -f /etc/systemd/system/agroengine-stres.service ] || { echo "önce deploy"; exit 1; }
  if systemctl is-active -q agroengine-stres.service; then echo "test zaten çalışıyor"; stres_durum; return 0; fi
  O=/var/lib/agroengine/stres/durum/oturum.json
  if [ -f "$O" ]; then
    bitis=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["bitis"])' "$O")
    if [[ "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$bitis" ]]; then
      mv /var/lib/agroengine/stres "/var/lib/agroengine/stres-$(date -u +%Y%m%dT%H%M%SZ)"
    fi
  fi
  ai_durum
  # Olağan döngü durdurulur (yarıda kalan döngü yalnız kendi çalışma kopyasını kaybeder; hazine döngü sonunda değişir).
  systemctl stop agroengine-cycle.timer agroengine-cycle.service || true
  systemctl start --no-block agroengine-stres.service
  sleep 20
  stres_durum
}

stres_durdur() {
  systemctl stop agroengine-stres.service || true
  # Süreç sinyalden önce ölürse nihai rapor yine yazılır. Sonraki stres-rapor çekimi reports klasörünü alır.
  if [ -x /opt/agroengine/venv/bin/python ] && [ -f /var/lib/agroengine/stres/durum/oturum.json ]; then
    runuser -u agroengine -- bash -c 'cd /opt/agroengine/app && exec /opt/agroengine/venv/bin/python -m app.stres_yurutucu rapor --state /var/lib/agroengine --nihai' || true
  fi
  systemctl start agroengine-cycle.timer
  stres_durum
}

REPO_URL="https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence.git"
# Parquet 2. adım PR-2: önce archive/hazine/MANIFEST.json + Parquet (kur ile kurulum), manifest 404 ise eski research.duckdb.
ARCHIVE_BASE_URL="https://raw.githubusercontent.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/data/archive"

# Kesintisiz kurulum (22 Aralık 2026). Kurulum, sürmekte olan döngünün kodunu değiştirmez: önce zamanlayıcı durur;
# döngü sürüyorsa kurulum sunucuda ertelenir (agroengine-bekleyen-kurulum birimi) ve döngü bitince kendiliğinden
# yapılır, iş akışı hatasız döner. Kurulum yarıda kalırsa kod önceki commit'e döner; zamanlayıcı her durumda yeniden açılır.
KURULUM_DIR="${KURULUM_DIR:-/opt/agroengine/kurulum}"
BEKLEYEN_UNIT=agroengine-bekleyen-kurulum
dongu_mesgul() {
  case "$(systemctl is-active agroengine-cycle.service 2>/dev/null || true)" in
    active|activating|deactivating|reloading|refreshing) return 0 ;;
  esac
  return 1
}
zamanlayiciyi_ac() { systemctl start agroengine-cycle.timer >/dev/null 2>&1 || true; }
kurulum_sonu() {
  if [ "${KURULUM_TAMAM:-0}" != 1 ] && [ -n "${ONCEKI_KOD:-}" ]; then
    echo "kurulum yarıda kaldı; kod önceki commit'e döndü: $ONCEKI_KOD"
    git -C /opt/agroengine/app checkout --quiet --force "$ONCEKI_KOD" || true
    printf '%s\n' "$ONCEKI_KOD" > /opt/agroengine/CODE_VERSION || true
  fi
  zamanlayiciyi_ac
}

kurulumu_ertele() {
  local ref="$1"
  say "Döngü sürüyor; kurulum döngü bitince sunucuda kendiliğinden yapılacak"
  install -d -m 700 "$KURULUM_DIR"
  # fetch kod ağacına dokunmaz, çalışan döngüyü etkilemez. Commit yoksa hata burada, iş akışında görünür.
  git -C /opt/agroengine/app fetch --quiet origin "$ref"
  # Ertelenen kurulumu da iş akışının çalıştırdığı main betiği yapar.
  git -C /opt/agroengine/app fetch --quiet origin main
  git -C /opt/agroengine/app show FETCH_HEAD:scripts/server/bootstrap.sh > "$KURULUM_DIR/bootstrap.sh.yeni"
  bash -n "$KURULUM_DIR/bootstrap.sh.yeni"
  mv -f "$KURULUM_DIR/bootstrap.sh.yeni" "$KURULUM_DIR/bootstrap.sh"
  printf '%s\n' "$ref" > "$KURULUM_DIR/bekleyen-ref"
  systemctl stop "$BEKLEYEN_UNIT.service" >/dev/null 2>&1 || true
  systemctl reset-failed "$BEKLEYEN_UNIT.service" >/dev/null 2>&1 || true
  systemd-run --quiet --unit="$BEKLEYEN_UNIT" --description="AgroEngine bekleyen kurulum" \
    --setenv=DEPLOY_REF="$ref" --setenv=SSH_PORT="$SSH_PORT" \
    /bin/bash "$KURULUM_DIR/bootstrap.sh" deploy-bekleyen
  echo "bekleyen kurulum: $ref (izlemek için status adımı)"
}

# Ertelenen kurulum (sunucuda agroengine-bekleyen-kurulum birimi çalıştırır; iş akışında seçenek değildir).
deploy_bekleyen() {
  local ref="${DEPLOY_REF:?DEPLOY_REF gerekli (commit)}" bas=$SECONDS
  trap zamanlayiciyi_ac EXIT
  systemctl stop agroengine-cycle.timer >/dev/null 2>&1 || true
  echo "döngünün bitmesi bekleniyor: $ref"
  while dongu_mesgul; do
    # Döngü en çok 4 saat sürer (TimeoutStartSec); 5 saatte bitmezse kurulum yapılmaz, zamanlayıcı açılır.
    if [ $((SECONDS - bas)) -gt 18000 ]; then echo "döngü 5 saatte bitmedi; kurulum yapılmadı"; exit 1; fi
    sleep 30
  done
  KURULUM_BEKLE=1 deploy
  rm -f "$KURULUM_DIR/bekleyen-ref"
  printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$ref" > "$KURULUM_DIR/son-kurulum"
}

deploy() {
  REF="${DEPLOY_REF:?DEPLOY_REF gerekli (commit)}"
  # Zamanlayıcı kurulum boyunca durur; hata olursa da yeniden açılır.
  trap zamanlayiciyi_ac EXIT
  systemctl stop agroengine-cycle.timer >/dev/null 2>&1 || true
  if dongu_mesgul; then
    if [ "${KURULUM_BEKLE:-0}" = 1 ]; then
      while dongu_mesgul; do sleep 30; done
    else
      kurulumu_ertele "$REF"
      # Zamanlayıcıyı bekleyen kurulum açar; burada açılırsa yeni döngü kurulumla yarışır.
      trap - EXIT
      return 0
    fi
  fi
  ONCEKI_KOD=$(git -C /opt/agroengine/app rev-parse HEAD 2>/dev/null || true)
  KURULUM_TAMAM=0
  trap kurulum_sonu EXIT
  say "Paketler"
  # poppler-utils: pdftotext (MGM Zirai Meteoroloji Bülteni PDF'i; app.open_data)
  # Lock::Timeout: otomatik güncelleme paket kilidini tutuyorsa 10 dakika beklenir (25 Aralık 2026: bekleyen kurulum kilit yüzünden düştü).
  apt-get -y -q -o DPkg::Lock::Timeout=600 install git python3-venv curl poppler-utils
  say "Servis kullanıcısı ve klasörler (yönetici yetkisi yok)"
  id agroengine >/dev/null 2>&1 || useradd --system --home-dir /var/lib/agroengine --shell /usr/sbin/nologin agroengine
  install -d -o agroengine -g agroengine -m 750 /var/lib/agroengine /var/lib/agroengine/runs
  install -d -m 755 /opt/agroengine
  say "Kod: $REF"
  [ -d /opt/agroengine/app/.git ] || git clone --quiet "$REPO_URL" /opt/agroengine/app
  git -C /opt/agroengine/app fetch --quiet origin "$REF"
  git -C /opt/agroengine/app checkout --quiet --force FETCH_HEAD
  git -C /opt/agroengine/app log -1 --format='%h %s'
  # Tam commit: döngü agroengine kullanıcısıyla çalışır, depo root'a aittir.
  # git "dubious ownership" (çıkış 128) verir; export önce bu dosyayı okur.
  git -C /opt/agroengine/app rev-parse HEAD > /opt/agroengine/CODE_VERSION
  chmod 644 /opt/agroengine/CODE_VERSION
  say "Python ortamı"
  [ -x /opt/agroengine/venv/bin/python ] || python3 -m venv /opt/agroengine/venv
  /opt/agroengine/venv/bin/pip install -q --disable-pip-version-check -r /opt/agroengine/app/requirements.txt
  if [ -f /opt/agroengine/app/requirements-server.txt ]; then
    /opt/agroengine/venv/bin/pip install -q --disable-pip-version-check -r /opt/agroengine/app/requirements-server.txt
  fi
  # Docling (TOB/TAGEM belge işleme, app.tob_belge): ağır (torch CPU), yalnız editör kararıyla kurulur. Karar ya
  # sunucudaki /etc/agroengine/docling-enabled dosyası ya da depodaki deploy/server/docling-enabled kaydıdır (editör
  # kararı, 13 Aralık 2026, #419); depodaki kayıt sunucuya kopyalanır. Model dosyaları kurulumda bir kez indirilir
  # (/var/lib/agroengine/docling-modeller); indirilemezse "ortam hatası" yazılır (docling-modeller.json), belge hatası
  # sayılmaz. Docling kurulamazsa tob_belge metin tabanlı PDF'lerde pdfplumber ile sürer.
  if [ -f /opt/agroengine/app/deploy/server/docling-enabled ]; then
    install -d -m 755 /etc/agroengine
    install -m 644 /opt/agroengine/app/deploy/server/docling-enabled /etc/agroengine/docling-enabled
  fi
  if [ -f /etc/agroengine/docling-enabled ]; then
    /opt/agroengine/venv/bin/pip install -q --disable-pip-version-check --extra-index-url https://download.pytorch.org/whl/cpu \
      -r /opt/agroengine/app/requirements-pdf.txt || echo "docling kurulamadı; tob_belge pdfplumber ile sürer"
    if /opt/agroengine/venv/bin/python -c "import docling" 2>/dev/null; then
      install -d -o agroengine -g agroengine -m 755 /var/lib/agroengine/docling-modeller
      ( cd /opt/agroengine/app && runuser -u agroengine -- env HOME=/var/lib/agroengine /opt/agroengine/venv/bin/python -c \
          'import sys; from app.tob_belge import modelleri_indir; sys.exit(modelleri_indir("/var/lib/agroengine/docling-modeller"))' ) \
        || echo "ortam hatası: docling modelleri indirilemedi (docling-modeller.json)"
    fi
  fi
  # Yerel yapay zekâ modeli (app/yerel_model.py): 29 GB indirme kurulumu bekletmesin diye ayrı birimde sürer; hatası kurulumu durdurmaz.
  # Kapatmak için depodaki deploy/server/yerel-model-enabled silinir: sonraki kurulumda servis durur, dosyalar elle kaldırılana dek kalır.
  if [ -f /opt/agroengine/app/deploy/server/yerel-model-enabled ]; then
    install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-yerel-model.service /etc/systemd/system/
    systemctl daemon-reload
    if ! systemctl is-active --quiet agroengine-yerel-kur.service; then
      apt-get -y -q -o DPkg::Lock::Timeout=600 install libgomp1 || true
      systemctl reset-failed agroengine-yerel-kur.service >/dev/null 2>&1 || true
      systemd-run --unit=agroengine-yerel-kur --property=Nice=15 --property=RuntimeMaxSec=4h bash -c \
        'bash /opt/agroengine/app/scripts/server/yerel_model_kur.sh && systemctl enable agroengine-yerel-model.service && systemctl restart agroengine-yerel-model.service' \
        || echo "yerel model kurulumu başlatılamadı; döngü modelsiz sürer"
    fi
  elif [ -f /etc/systemd/system/agroengine-yerel-model.service ]; then
    systemctl disable --now agroengine-yerel-model.service || true
  fi
  chmod 755 /opt/agroengine/app/scripts/server/cycle.sh
  say "Arşiv (ilk kurulumda data dalından)"
  if [ ! -f /var/lib/agroengine/research.duckdb ]; then
    # İndirici geçici dosyaya kurar ve doğrular; yalnız başarıda hedefe atomik taşır. Hatada yarım dosya kalmaz.
    /opt/agroengine/venv/bin/python /opt/agroengine/app/scripts/server/hazine_indir.py \
      --taban-url "$ARCHIVE_BASE_URL" --hedef /var/lib/agroengine/research.duckdb --ad research \
      || { rm -f /var/lib/agroengine/research.duckdb; echo "arşiv indirilemedi; boş başlanır"; }
    chown agroengine:agroengine /var/lib/agroengine/research.duckdb 2>/dev/null || true
  fi
  ls -la /var/lib/agroengine/research.duckdb 2>/dev/null || true
  say "systemd zamanlayıcısı"
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-cycle.service /opt/agroengine/app/deploy/systemd/agroengine-cycle.timer /etc/systemd/system/
  # Otomatik güncelleme süren döngüyü ve modeli yeniden başlatmasın (deploy/needrestart/agroengine.conf).
  if [ -d /etc/needrestart/conf.d ]; then install -m 644 /opt/agroengine/app/deploy/needrestart/agroengine.conf /etc/needrestart/conf.d/agroengine.conf; fi
  # GitHub zamanlayıcı bekçisi: saatte bir; anahtar (/etc/agroengine/github-dispatch.token) varsa gecikmiş işi başlatır
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-watch.service /opt/agroengine/app/deploy/systemd/agroengine-watch.timer /etc/systemd/system/
  # Üst denetçi: saatte bir, döngüden bağımsız (scripts/server/denetci.sh). Döngü takılsa da durumu görür ve bildirir.
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-denetci.service /opt/agroengine/app/deploy/systemd/agroengine-denetci.timer /etc/systemd/system/
  # 24 saatlik sunucu testi birimi kurulur ama başlatılmaz (Server bootstrap → stres-baslat; docs/STRES_TESTI_24S.md).
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-stres.service /etc/systemd/system/
  # Yayın köprüsü (docs/PUBLISH_BRIDGE.md): anahtar dosyası yoksa ya da PUBLISH_BRIDGE=on değilse hiçbir istek atmaz.
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-yayin-koprusu.service /opt/agroengine/app/deploy/systemd/agroengine-yayin-koprusu.timer /etc/systemd/system/
  systemctl daemon-reload
  if id agroengine-panel >/dev/null 2>&1; then systemctl enable --now agroengine-yayin-koprusu.timer; fi
  systemctl enable agroengine-cycle.timer && systemctl restart agroengine-cycle.timer  # değişen zamanlayıcı ayarı hemen geçerli
  systemctl enable --now agroengine-watch.timer
  systemctl enable --now agroengine-denetci.timer
  # Panel açıksa yeni kodla yeniden başlar. 23 Aralık 2026: panel 13 saat eski kodla çalıştı; yeni biçimdeki yazıları tanımadığı için
  # gece üretilen 23 yazının hiçbiri onay kuyruğuna girmedi. Kapalı panel açılmaz.
  systemctl try-restart agroengine-panel.service || echo "panel yeniden başlatılamadı (panel-status adımına bakın)"
  systemctl start --no-block agroengine-denetci.service || true  # ilk rapor, zamanlayıcının ilk saatini beklemesin
  KURULUM_TAMAM=1
  if [ ! -f /var/lib/agroengine/service-start ]; then
    date -u +%Y-%m-%dT%H:%M:%SZ > /var/lib/agroengine/service-start
    chown agroengine:agroengine /var/lib/agroengine/service-start
  fi
  systemctl start --no-block agroengine-cycle.service
  # 24 saatlik test isteği (depodaki deploy/server/stres-istegi; docling-enabled deseni). Aynı istek kimliği bir kez başlatılır.
  if [ -f /opt/agroengine/app/deploy/server/stres-istegi ]; then
    istek=$(head -n 1 /opt/agroengine/app/deploy/server/stres-istegi | tr -dc 'A-Za-z0-9_.:-')
    if [ -n "$istek" ] && [ "$(cat /var/lib/agroengine/stres-istek-son 2>/dev/null)" != "$istek" ]; then
      echo "$istek" > /var/lib/agroengine/stres-istek-son
      stres_baslat
    fi
  fi
  status
}

SEARX_DIR=/etc/agroengine/searxng
SEARX_COMPOSE=/opt/agroengine/app/deploy/searxng/compose.yaml
SEARX_URL="http://127.0.0.1:8888"

searx_stop() { docker compose -f "$SEARX_COMPOSE" down || true; }

searx_baslat() {
  # --force-recreate: ayar bağlanan klasörde durur; yalnız dosya değişince compose kapsayıcıyı yenilemez, eski ayar bellekte kalırdı.
  docker compose -f "$SEARX_COMPOSE" up -d --force-recreate --remove-orphans
}

searx_dene() {
  # Deneme araması sonuç veriyorsa 0.
  local out n
  for _ in $(seq 1 30); do
    if out=$(curl -fsS --max-time 20 "$SEARX_URL/search?q=wheat+yield&format=json" 2>/dev/null); then
      n=$(printf '%s' "$out" | python3 -c 'import json,sys; print(len(json.load(sys.stdin).get("results", [])))' 2>/dev/null || echo 0)
      if [ "${n:-0}" -gt 0 ]; then echo "deneme araması: $n sonuç"; return 0; fi
    fi
    sleep 4
  done
  return 1
}

searx_geri_al() {
  # Yeni ayarla çalışmayan servis kapalı kalmaz: önceki ayar çalışıyorsa ona dönülür.
  [ -f "$SEARX_DIR/settings.yml.onceki" ] || return 1
  echo "Önceki ayara dönülüyor." >&2
  cp -p "$SEARX_DIR/settings.yml.onceki" "$SEARX_DIR/settings.yml"
  searx_baslat || return 1
  sleep 3
  if searx_exposed; then return 1; fi
  searx_dene
}

searx_exposed() {
  # 8888 yalnızca 127.0.0.1'de dinlenmeli; başka adreste dinleniyorsa açık sayılır.
  ss -tlnH 'sport = :8888' | awk '{print $4}' | grep -vqE '^127\.0\.0\.1:8888$'
}

services() {
  [ -f "$SEARX_COMPOSE" ] || { echo "HATA: kod kurulu değil; önce deploy adımını çalıştırın." >&2; exit 1; }
  command -v docker >/dev/null || { echo "HATA: Docker kurulu değil; önce harden adımını çalıştırın." >&2; exit 1; }

  say "SearXNG ayarları (gizli anahtar sunucuda üretilir, var olan korunur)"
  install -d -m 755 "$SEARX_DIR"
  secret=""
  if [ -f "$SEARX_DIR/settings.yml" ]; then
    secret=$(sed -n 's/^  secret_key: "\([0-9a-f]\{64\}\)".*/\1/p' "$SEARX_DIR/settings.yml" | head -1)
  fi
  [ -n "$secret" ] || secret=$(openssl rand -hex 32)
  sed "s/__AGROENGINE_SECRET__/$secret/" /opt/agroengine/app/deploy/searxng/settings.yml > "$SEARX_DIR/settings.yml.new"
  if grep -q "__AGROENGINE_SECRET__" "$SEARX_DIR/settings.yml.new"; then echo "HATA: gizli anahtar yazılamadı" >&2; exit 1; fi
  rm -f "$SEARX_DIR/settings.yml.onceki"
  if [ -f "$SEARX_DIR/settings.yml" ]; then cp -p "$SEARX_DIR/settings.yml" "$SEARX_DIR/settings.yml.onceki"; fi
  mv "$SEARX_DIR/settings.yml.new" "$SEARX_DIR/settings.yml"
  chmod 644 "$SEARX_DIR/settings.yml"

  say "SearXNG kapsayıcısı (yalnızca 127.0.0.1:8888)"
  docker compose -f "$SEARX_COMPOSE" config --quiet
  docker compose -f "$SEARX_COMPOSE" pull --quiet
  searx_baslat
  docker image inspect --format 'imaj: {{index .RepoDigests 0}}' "$(docker inspect --format '{{.Image}}' agroengine-searxng)"

  say "Doğrulama: dışarıya açık port yok"
  sleep 3
  if searx_exposed; then
    echo "HATA: SearXNG 127.0.0.1 dışında dinliyor; durduruldu." >&2
    searx_stop; exit 1
  fi
  ss -tlnH 'sport = :8888'

  say "Doğrulama: deneme araması (JSON)"
  if ! searx_dene; then
    echo "HATA: SearXNG deneme araması sonuç vermedi; günlük:" >&2
    docker logs --tail 40 agroengine-searxng >&2 || true
    if searx_geri_al; then
      echo "HATA: yeni ayar çalışmadı; önceki ayarla çalışmayı sürdürüyor." >&2
    else
      searx_stop
    fi
    exit 1
  fi

  say "Scrapy (sunucu sanal ortamı)"
  /opt/agroengine/venv/bin/scrapy version || { echo "HATA: Scrapy kurulu değil; deploy adımını yeniden çalıştırın." >&2; exit 1; }

  say "Kaynak kullanımı"
  docker stats --no-stream --format '{{.Name}} bellek={{.MemUsage}} işlemci={{.CPUPerc}}' agroengine-searxng
  free -m
}

status() {
  say "Zamanlayıcı"
  systemctl list-timers agroengine-cycle.timer agroengine-watch.timer agroengine-denetci.timer --no-pager || true
  say "GitHub zamanlayıcı bekçisi (anahtarın kendisi yazdırılmaz; yalnızca var/yok)"
  ai_durum
  if [ -f /etc/systemd/system/agroengine-stres.service ]; then stres_durum; fi
  if [ -s /etc/agroengine/github-dispatch.token ]; then echo "tetikleme anahtarı: var"; else echo "tetikleme anahtarı: yok (yalnızca izleniyor)"; fi
  journalctl -u agroengine-watch.service --no-pager -n 40 -o cat 2>/dev/null | grep '^GITHUB_WATCH' | tail -n 3 || echo "bekçi kaydı yok"
  cat /var/lib/agroengine/github-kick.json 2>/dev/null && echo || echo "henüz tetikleme yapılmadı"
  say "Üst denetçi"
  head -n 12 /var/lib/agroengine/sistem_denetci_raporu.md 2>/dev/null || echo "denetçi raporu yok"
  tail -n 2 /var/lib/agroengine/denetci.log 2>/dev/null || true
  say "Servis"
  systemctl status agroengine-cycle.service --no-pager -n 0 2>&1 | head -8 || true
  say "Kurulum"
  echo "kod: $(cut -c1-7 /opt/agroengine/CODE_VERSION 2>/dev/null || echo yok)"
  if [ -s "$KURULUM_DIR/bekleyen-ref" ]; then
    echo "bekleyen kurulum: $(cut -c1-7 "$KURULUM_DIR/bekleyen-ref") ($(systemctl is-active "$BEKLEYEN_UNIT.service" 2>/dev/null || true))"
    journalctl -u "$BEKLEYEN_UNIT.service" --no-pager -n 5 -o cat 2>/dev/null || true
  fi
  cat "$KURULUM_DIR/son-kurulum" 2>/dev/null || true
  say "Otomatik güncelleme (döngüyü yarıda kesmemeli)"
  if [ -f /etc/needrestart/conf.d/agroengine.conf ]; then echo "döngü ve model korunuyor"; else echo "koruma kurulu değil (needrestart: $([ -d /etc/needrestart/conf.d ] && echo var || echo yok))"; fi
  grep -E 'Packages that will be upgraded|All upgrades installed|ERROR' /var/log/unattended-upgrades/unattended-upgrades.log 2>/dev/null | tail -n 4 | cut -c1-200 || true
  journalctl -u agroengine-cycle.service --no-pager -n 400 -o short-iso 2>/dev/null | grep -E 'Stopping|Stopped|Killed|oom|code=killed|Failed with' | tail -n 5 | cut -c1-200 || true
  say "Yerel yapay zekâ modeli"
  if [ -f /opt/agroengine/yerel-model/hazir ]; then echo "kurulu: $(cut -c1-24 /opt/agroengine/yerel-model/hazir); servis: $(systemctl is-active agroengine-yerel-model.service 2>/dev/null || true)"
  else echo "hazır değil (kurulum: $(systemctl is-active agroengine-yerel-kur.service 2>/dev/null || true))"; fi
  du -sh /opt/agroengine/yerel-model 2>/dev/null || true
  grep -E '^(RssAnon|VmSwap):' "/proc/$(systemctl show -p MainPID --value agroengine-yerel-model.service 2>/dev/null || echo 0)/status" 2>/dev/null || true
  journalctl -u agroengine-yerel-kur.service -u agroengine-yerel-model.service --no-pager -n 4 -o cat 2>/dev/null | cut -c1-200 || true
  say "Servis başlangıcı (kesintisiz çalışma bu andan sayılır)"
  cat /var/lib/agroengine/service-start 2>/dev/null || echo "kurulmadı"
  say "Son kalp atışları"
  tail -n 6 /var/lib/agroengine/uptime.log 2>/dev/null || echo "henüz döngü tamamlanmadı"
  say "Son çalışmanın adımları"
  last=$(find /var/lib/agroengine/runs -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort | tail -1 || true)
  if [ -n "$last" ]; then echo "$last"; cat "$last/steps.txt" 2>/dev/null || echo "çalışma sürüyor"; fi
  say "SearXNG"
  if command -v docker >/dev/null && docker inspect agroengine-searxng >/dev/null 2>&1; then
    docker inspect --format 'durum={{.State.Status}} yeniden başlama={{.RestartCount}} başlangıç={{.State.StartedAt}}' agroengine-searxng
    if searx_exposed; then echo "UYARI: 127.0.0.1 dışında dinliyor"; else echo "yalnızca 127.0.0.1:8888"; fi
  else
    echo "kurulu değil (services adımı)"
  fi
  say "Türkiye karşılığı araması (son çalışma)"
  if [ -n "$last" ] && [ -f "$last/pilot-output/turkey-search.json" ]; then
    python3 /opt/agroengine/app/app/turkey_search.py --summary "$last/pilot-output/turkey-search.json"
  else
    echo "henüz yok"
  fi
}

# Salt okunur köprü. Mevcut döngü, stres, bekçi ve SearXNG birimlerine dokunmaz.
# Sırlar /etc/agroengine/*.env içindedir; bu işlev değerlerini yazdırmaz.
bridge_env_denetle() {
  [ -s /etc/agroengine/mza-read.env ] || { echo "HATA: mza-read.env yok" >&2; exit 1; }
  [ -s /etc/agroengine/cloudflared.env ] || { echo "HATA: cloudflared.env yok" >&2; exit 1; }
  [ "$(stat -c %a /etc/agroengine/mza-read.env)" = "600" ] || { echo "HATA: mza-read.env kipi 0600 değil" >&2; exit 1; }
  [ "$(stat -c %a /etc/agroengine/cloudflared.env)" = "600" ] || { echo "HATA: cloudflared.env kipi 0600 değil" >&2; exit 1; }
  python3 - <<'PY'
import sys
from pathlib import Path

def load(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key] = value
    return out

mza = load("/etc/agroengine/mza-read.env")
if len(mza.get("MZA_READ_TOKEN", "")) < 40:
    sys.stderr.write("HATA: MZA_READ_TOKEN 40 karakterden kısa\n")
    raise SystemExit(1)
if mza.get("PUBLISH_BRIDGE") != "off":
    sys.stderr.write("HATA: PUBLISH_BRIDGE off olmalı\n")
    raise SystemExit(1)
if mza.get("MZA_ARCHIVE_SNAPSHOT") != "/var/lib/agroengine/snapshot/research-readonly.duckdb":
    sys.stderr.write("HATA: anlık görüntü yolu sabit değil\n")
    raise SystemExit(1)
if mza.get("MZA_UVICORN_APP") != "app.mza_read_api:app":
    sys.stderr.write("HATA: API modülü sabit değil\n")
    raise SystemExit(1)
root = mza.get("MZA_APP_ROOT", "")
api = Path(root) / "app" / "mza_read_api.py"
if not root.startswith("/") or ".." in root.split("/") or not api.is_file():
    sys.stderr.write("HATA: MZA-Research-Core app/mza_read_api.py yok (ayrı kurulum; bu depoya kopyalanmaz)\n")
    raise SystemExit(1)
tunnel = load("/etc/agroengine/cloudflared.env")
if len(tunnel.get("TUNNEL_TOKEN", "")) < 40:
    sys.stderr.write("HATA: TUNNEL_TOKEN geçersiz\n")
    raise SystemExit(1)
print("sır uzunluğu uygun; değer yazılmadı")
PY
}

bridge_setup() {
  id agroengine >/dev/null 2>&1 || { echo "HATA: önce deploy" >&2; exit 1; }
  [ -f /opt/agroengine/app/deploy/systemd/agroengine-mza-read.service ] || { echo "HATA: bu sürüm sunucuda yok; önce deploy" >&2; exit 1; }
  betik=/opt/agroengine/app/scripts/server/refresh_mza_snapshot.sh
  [ -f "$betik" ] || { echo "HATA: anlık görüntü betiği yok; önce bu sürümü deploy edin" >&2; exit 1; }
  chmod 755 "$betik"
  bridge_env_denetle
  say "cloudflared (resmi paket)"
  install -d -m 755 /usr/share/keyrings
  curl -fsSL -o /usr/share/keyrings/cloudflare-main.gpg https://pkg.cloudflare.com/cloudflare-main.gpg
  echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' > /etc/apt/sources.list.d/cloudflared.list
  apt-get update -q
  apt-get -y -q -o DPkg::Lock::Timeout=600 install cloudflared
  [ -x /usr/bin/cloudflared ] || { echo "HATA: /usr/bin/cloudflared yok" >&2; exit 1; }
  say "Birimler (mevcut AgroEngine servisleri yeniden başlatılmaz)"
  install -d -o agroengine -g agroengine -m 750 /var/lib/agroengine/snapshot
  install -m 644 \
    /opt/agroengine/app/deploy/systemd/agroengine-mza-snapshot.service \
    /opt/agroengine/app/deploy/systemd/agroengine-mza-snapshot.timer \
    /opt/agroengine/app/deploy/systemd/agroengine-mza-read.service \
    /opt/agroengine/app/deploy/systemd/cloudflared.service \
    /etc/systemd/system/
  if grep -E -- '--token|8765|8888' /etc/systemd/system/cloudflared.service /etc/systemd/system/agroengine-mza-read.service; then
    echo "HATA: birim dosyası yasak port veya jeton anahtarı içeriyor" >&2
    exit 1
  fi
  py=/opt/agroengine/venv/bin/python
  [ -x "$py" ] || py=python3
  # Yerel config yoksa uzak ingress okunur. İkisi de yoksa veya kural fazla/yasaksa durur.
  if ! "$py" /opt/agroengine/app/scripts/server/mza_tunnel_ingress.py; then
    systemctl stop cloudflared.service >/dev/null 2>&1 || true
    echo "HATA: tünel girişi doğrulanamadı; cloudflared başlatılmadı" >&2
    exit 1
  fi
  systemctl daemon-reload
  if ! runuser -u agroengine -- "$betik"; then
    echo "HATA: anlık görüntü yenilenemedi; salt okunur servis yeniden başlatılmadı" >&2
    exit 1
  fi
  systemctl enable agroengine-mza-snapshot.timer
  systemctl restart agroengine-mza-snapshot.timer
  systemctl enable agroengine-mza-read.service
  systemctl restart agroengine-mza-read.service
  systemctl enable cloudflared.service
  systemctl restart cloudflared.service
  say "Yerel doğrulama (127.0.0.1:8788)"
  ok=0
  for _ in $(seq 1 20); do
    if python3 - <<'PY'
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

def load(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key] = value
    return out

token = load("/etc/agroengine/mza-read.env").get("MZA_READ_TOKEN", "")
req = urllib.request.Request("http://127.0.0.1:8788/v1/status", headers={"X-MZA-Token": token})
try:
    with urllib.request.urlopen(req, timeout=5) as resp:
        body = json.loads(resp.read().decode())
except urllib.error.HTTPError as exc:
    raise SystemExit(exc.code)
except urllib.error.URLError:
    raise SystemExit(1)
if body.get("mode") != "read_only_snapshot" or body.get("publish_enabled") is not False:
    raise SystemExit(3)
print("yerel /v1/status: read_only_snapshot")
PY
    then ok=1; break; fi
    sleep 1
  done
  [ "$ok" -eq 1 ] || { echo "HATA: yerel /v1/status doğrulanamadı" >&2; exit 1; }
  if ss -tlnH 'sport = :8788' | awk '{print $4}' | grep -vqE '^127\.0\.0\.1:8788$'; then
    echo "HATA: 8788 yalnız 127.0.0.1 olmalı; salt okunur servis durduruldu" >&2
    systemctl stop agroengine-mza-read.service || true
    exit 1
  fi
  cf=0
  for _ in $(seq 1 15); do
    if systemctl is-active -q cloudflared.service; then cf=1; break; fi
    sleep 1
  done
  if [ "$cf" -ne 1 ]; then
    echo "HATA: cloudflared çalışmıyor" >&2
    exit 1
  fi
  echo "köprü kuruldu: salt okunur, yerel"
}

bridge_status() {
  say "Anlık görüntü yaşı"
  snap=/var/lib/agroengine/snapshot/research-readonly.duckdb
  if [ -f "$snap" ]; then
    stat -c 'boyut_bayt=%s zaman=%y' "$snap"
    python3 -c 'import os,sys,time; print("yas_saniye=%d" % int(time.time()-os.stat(sys.argv[1]).st_mtime))' "$snap"
  else
    echo "anlık görüntü yok"
  fi
  say "agroengine-mza-read.service"
  systemctl is-active agroengine-mza-read.service || true
  systemctl status agroengine-mza-read.service --no-pager -n 0 2>&1 | head -8 || true
  say "cloudflared.service"
  systemctl is-active cloudflared.service || true
  systemctl status cloudflared.service --no-pager -n 0 2>&1 | head -8 || true
  if [ -s /etc/agroengine/mza-read.env ]; then echo "mza-read.env: var"; else echo "mza-read.env: yok"; fi
  if [ -s /etc/agroengine/cloudflared.env ]; then echo "cloudflared.env: var"; else echo "cloudflared.env: yok"; fi
  say "Dinleme (bu adım port açmaz)"
  ss -tlnH | awk '$4 ~ /:(8788|8765|8888)$/' || true
}

# Yalnız AgroEngine: panel, tünel ve anlık görüntü MZA-Research-Core ve agroengine-mza-read olmadan kurulur
# (editör kararı, 21 Aralık 2026: "sadece agro engine kullanacağız, mza olmayacak").
# cloudflared.env iş akışı tarafından yazılır; jeton burada okunmaz ve yazdırılmaz.
tunel_ortam_denetle() {
  f=/etc/agroengine/cloudflared.env
  [ -s "$f" ] || { echo "HATA: cloudflared.env yok (panel-setup iş akışı CF_TUNNEL_TOKEN'dan yazar)" >&2; exit 1; }
  [ "$(stat -c %a "$f")" = "600" ] || { echo "HATA: cloudflared.env kipi 0600 değil" >&2; exit 1; }
  python3 - "$f" <<'PY'
import re
import sys
from pathlib import Path

deger = None
for satir in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    if satir.startswith("TUNNEL_TOKEN="):
        deger = satir.split("=", 1)[1].strip()
if deger is None or len(deger) < 40 or re.fullmatch(r"[A-Za-z0-9+/=_.~-]+", deger) is None:
    sys.stderr.write("HATA: TUNNEL_TOKEN geçersiz\n")
    raise SystemExit(1)
print("tünel jetonu uygun; değer yazılmadı")
PY
}

panel_tunel_ve_anlik_goruntu() {
  betik=/opt/agroengine/app/scripts/server/refresh_mza_snapshot.sh
  [ -f "$betik" ] || { echo "HATA: anlık görüntü betiği yok; önce bu sürümü deploy edin" >&2; exit 1; }
  [ -f /opt/agroengine/app/deploy/systemd/cloudflared.service ] || { echo "HATA: tünel birimi yok; önce deploy" >&2; exit 1; }
  chmod 755 "$betik"
  tunel_ortam_denetle
  if [ ! -x /usr/bin/cloudflared ]; then
    say "cloudflared (resmi paket)"
    install -d -m 755 /usr/share/keyrings
    curl -fsSL -o /usr/share/keyrings/cloudflare-main.gpg https://pkg.cloudflare.com/cloudflare-main.gpg
    echo 'deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared any main' > /etc/apt/sources.list.d/cloudflared.list
    apt-get update -q
    apt-get -y -q -o DPkg::Lock::Timeout=600 install cloudflared
  fi
  [ -x /usr/bin/cloudflared ] || { echo "HATA: /usr/bin/cloudflared yok" >&2; exit 1; }
  say "Anlık görüntü ve tünel birimleri (mevcut AgroEngine servisleri ve MZA köprüsü başlatılmaz)"
  install -d -o agroengine -g agroengine -m 750 /var/lib/agroengine/snapshot
  install -m 644 \
    /opt/agroengine/app/deploy/systemd/agroengine-mza-snapshot.service \
    /opt/agroengine/app/deploy/systemd/agroengine-mza-snapshot.timer \
    /opt/agroengine/app/deploy/systemd/cloudflared.service \
    /etc/systemd/system/
  if grep -E -- '--token|8765|8888' /etc/systemd/system/cloudflared.service; then
    echo "HATA: tünel birimi yasak port veya jeton anahtarı içeriyor" >&2
    exit 1
  fi
  if ! runuser -u agroengine -- "$betik"; then
    echo "HATA: anlık görüntü yenilenemedi; panel başlatılmadı" >&2
    exit 1
  fi
  systemctl daemon-reload
  systemctl enable agroengine-mza-snapshot.timer
  systemctl restart agroengine-mza-snapshot.timer
}

panel_tunel_baslat() {
  systemctl enable cloudflared.service
  systemctl restart cloudflared.service
  cf=0
  for _ in $(seq 1 15); do
    if systemctl is-active -q cloudflared.service; then cf=1; break; fi
    sleep 1
  done
  [ "$cf" -eq 1 ] || { echo "HATA: cloudflared çalışmıyor" >&2; exit 1; }
  echo "tünel çalışıyor (cloudflared)"
}

panel_env_denetle() {
  f=/etc/agroengine/panel.env
  [ -s "$f" ] || { echo "HATA: panel.env yok (iş akışı PANEL_PUBLIC_ORIGIN'den yazar)" >&2; exit 1; }
  [ "$(stat -c %a "$f")" = "600" ] || { echo "HATA: panel.env kipi 0600 değil" >&2; exit 1; }
  # Birimdeki güvenlik ayarlarını ortam dosyası ezemesin: yalnız PANEL_PUBLIC_ORIGIN ve isteğe bağlı,
  # biçimi sıkı denetlenen PANEL_CF_ACCESS_* satırları kabul edilir (sır değildir).
  python3 - "$f" <<'PY'
import re
import sys
from pathlib import Path

kurallar = {
    "PANEL_PUBLIC_ORIGIN": r"https://[a-z0-9.-]+",
    "PANEL_CF_ACCESS_ENABLED": r"[01]",
    "PANEL_CF_ACCESS_TEAM_DOMAIN": r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.cloudflareaccess\.com",
    "PANEL_CF_ACCESS_AUD": r"[A-Za-z0-9_-]{8,256}",
    "PANEL_CF_ACCESS_ADMIN_EMAIL": r"[a-z0-9._%+'-]{1,64}@[a-z0-9.-]{1,190}\.[a-z]{2,}",
    "PANEL_CF_ACCESS_ADMIN_USERNAME": r"[^\s=]{3,64}",
    "PANEL_CF_ACCESS_ADMIN_NAME": r"[^\r\n=]{1,120}",
    # İsteğe bağlı Service Token istemci kimliği (sır değil; gizli anahtar panel.env'e yazılmaz).
    # app/panel_cf_access.py gibi büyük/küçük harf duyarsız; boş değer yalnız Service Token yolunu kapatır.
    "PANEL_CF_ACCESS_SERVICE_CLIENT_ID": r"(?:[A-Fa-f0-9]{32}\.[Aa][Cc][Cc][Ee][Ss][Ss])?",
}
degerler = {}
hata = []
for no, satir in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
    if not satir.strip() or satir.startswith("#"):
        continue
    anahtar, esittir, deger = satir.partition("=")
    if not esittir or anahtar not in kurallar:
        hata.append(f"satır {no}: izin verilmeyen anahtar")
        continue
    if anahtar in degerler:
        hata.append(f"satır {no}: {anahtar} yinelenmiş")
    if re.fullmatch(kurallar[anahtar], deger) is None:
        hata.append(f"satır {no}: {anahtar} biçimi geçersiz")
    degerler[anahtar] = deger
if "PANEL_PUBLIC_ORIGIN" not in degerler:
    hata.append("PANEL_PUBLIC_ORIGIN yok")
if degerler.get("PANEL_CF_ACCESS_ENABLED") == "1":
    for zorunlu in ("PANEL_CF_ACCESS_TEAM_DOMAIN", "PANEL_CF_ACCESS_AUD", "PANEL_CF_ACCESS_ADMIN_EMAIL"):
        if zorunlu not in degerler:
            hata.append(f"PANEL_CF_ACCESS_ENABLED=1 ama {zorunlu} yok")
if hata:
    sys.stderr.write("HATA: panel.env: " + "; ".join(hata) + "\n")
    raise SystemExit(1)
print("panel.env uygun; cf_access=" + ("acik" if degerler.get("PANEL_CF_ACCESS_ENABLED") == "1" else "kapali"))
PY
}

panel_setup() {
  id agroengine >/dev/null 2>&1 || { echo "HATA: önce deploy" >&2; exit 1; }
  birim=/opt/agroengine/app/deploy/systemd/agroengine-panel.service
  [ -f "$birim" ] || { echo "HATA: bu sürüm sunucuda yok; önce panelli sürümü deploy edin" >&2; exit 1; }
  panel_env_denetle
  # Anlık görüntü AgroEngine'in kendi arşivinden alınır; MZA-Research-Core ve bridge-setup gerekmez.
  panel_tunel_ve_anlik_goruntu
  say "Panel kullanıcısı (agroengine-panel; döngü kullanıcısı panel veritabanını okuyamaz)"
  id agroengine-panel >/dev/null 2>&1 || useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin agroengine-panel
  usermod -a -G agroengine agroengine-panel
  install -m 644 "$birim" /etc/systemd/system/agroengine-panel.service
  if grep -E -- '0\.0\.0\.0|8765|8888|ADMIN_TOKEN=[^0]' /etc/systemd/system/agroengine-panel.service; then
    echo "HATA: panel birimi yasak adres, port ya da anahtar içeriyor" >&2; exit 1
  fi
  py=/opt/agroengine/venv/bin/python
  [ -x "$py" ] || py=python3
  # Panel kuralı tünelde yoksa da geçer (panel yalnız yerelde açılır); varsa alan adlı ve 8790 olmalı.
  if ! "$py" /opt/agroengine/app/scripts/server/mza_tunnel_ingress.py; then
    echo "HATA: tünel girişi doğrulanamadı; panel başlatılmadı" >&2; exit 1
  fi
  systemctl daemon-reload
  systemctl enable agroengine-panel.service
  systemctl restart agroengine-panel.service
  say "Yerel doğrulama (127.0.0.1:8790)"
  ok=0
  for _ in $(seq 1 20); do
    if python3 -c '
import json, sys, urllib.request
with urllib.request.urlopen("http://127.0.0.1:8790/health", timeout=5) as r:
    b = json.loads(r.read().decode())
sys.exit(0 if b.get("publish_enabled") is False and b.get("rbac_enabled") is True else 3)
' 2>/dev/null; then ok=1; break; fi
    sleep 1
  done
  [ "$ok" -eq 1 ] || { echo "HATA: panel /health doğrulanamadı" >&2; systemctl stop agroengine-panel.service || true; exit 1; }
  if ss -tlnH 'sport = :8790' | awk '{print $4}' | grep -vqE '^127\.0\.0\.1:8790$'; then
    echo "HATA: 8790 yalnız 127.0.0.1 olmalı; panel durduruldu" >&2
    systemctl stop agroengine-panel.service || true
    exit 1
  fi
  panel_tunel_baslat
  panel_yonetici_sayisi
  echo "panel kuruldu: yalnız yerel (127.0.0.1:8790). Dışarıdan erişim Cloudflare Access ile açılır."
}

panel_yonetici_sayisi() {
  db=/var/lib/agroengine-panel/panel_rbac.sqlite3
  if [ -f "$db" ]; then
    n=$(runuser -u agroengine-panel -- python3 - "$db" 2>/dev/null <<'SAYIM' || echo "?"
import sqlite3, sys
con = sqlite3.connect("file:" + sys.argv[1] + "?mode=ro", uri=True)
print(con.execute("SELECT count(*) FROM users WHERE role = 'yonetici' AND is_active = 1").fetchone()[0])
SAYIM
)
  else
    n=0
  fi
  echo "etkin_yonetici=$n"
  if [ "$n" = "0" ]; then
    echo "İlk yönetici yok. Sunucuda SSH ile (parola sorulur, hiçbir yere yazılmaz):"
    echo "  cd /opt/agroengine/app && sudo -u agroengine-panel env PANEL_RBAC_DB=$db /opt/agroengine/venv/bin/python -m app.panel_rbac ilk-yonetici --kullanici <ad> --ad-soyad '<Ad Soyad>'"
  fi
}

panel_status() {
  say "agroengine-panel.service"
  systemctl is-active agroengine-panel.service || true
  systemctl status agroengine-panel.service --no-pager -n 0 2>&1 | head -8 || true
  if [ -s /etc/agroengine/panel.env ]; then echo "panel.env: var"; else echo "panel.env: yok"; fi
  if [ -s /etc/agroengine/panel.env ] && grep -qx 'PANEL_CF_ACCESS_ENABLED=1' /etc/agroengine/panel.env; then
    echo "cf_access=acik (doğrulanmış Cloudflare Access JWT ile parolasız yönetici girişi)"
  else
    echo "cf_access=kapali"
  fi
  say "Dinleme"
  ss -tlnH 'sport = :8790' || true
  say "cloudflared.service"
  systemctl is-active cloudflared.service || true
  say "Anlık görüntü"
  snap=/var/lib/agroengine/snapshot/research-readonly.duckdb
  if [ -f "$snap" ]; then stat -c 'boyut_bayt=%s zaman=%y' "$snap"; else echo "anlık görüntü yok"; fi
  systemctl is-active agroengine-mza-snapshot.timer || true
  say "Yayın köprüsü"
  systemctl is-active agroengine-yayin-koprusu.timer || true
  journalctl -u agroengine-yayin-koprusu.service -n 40 -o cat --no-pager 2>/dev/null | grep '^YAYIN_KOPRUSU ' | tail -1 || true
  panel_yonetici_sayisi
}

case "$STEP" in
  check) check ;;
  harden) harden ;;
  disable-password) disable_password ;;
  prune-ports) prune_ports ;;
  deploy) deploy ;;
  deploy-bekleyen) deploy_bekleyen ;;
  services) services ;;
  status) status ;;
  ai-anahtar) ai_durum ;;
  stres-baslat) stres_baslat ;;
  stres-durdur) stres_durdur ;;
  stres-durum) stres_durum ;;
  bridge-setup) bridge_setup ;;
  bridge-status) bridge_status ;;
  panel-setup) panel_setup ;;
  panel-status) panel_status ;;
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password | prune-ports | deploy | services | status | bridge-setup | bridge-status | panel-setup | panel-status)" >&2; exit 2 ;;
esac
