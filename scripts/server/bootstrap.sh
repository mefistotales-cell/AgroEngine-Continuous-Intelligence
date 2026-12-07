#!/usr/bin/env bash
# AgroEngine sunucu kurulumu (Ubuntu 24.04). Sunucuda root olarak çalışır: ssh ... 'bash -s -- <adım>' < bootstrap.sh
# Adımlar:
#   check            — yalnızca okur: sürüm, bellek, disk, güvenlik duvarı, ssh ayarı
#   harden           — güncellemeler, otomatik güvenlik güncellemesi, swap, ufw, fail2ban, Docker
#   disable-password — şifreyle girişi kapatır (yalnızca anahtarla bağlanıldığı doğrulandıktan sonra)
#   prune-ports      — güvenlik duvarında SSH portu, 80 ve 443 dışındaki izinleri kaldırır
#   deploy           — AgroEngine'i DEPLOY_REF (commit) ile /opt/agroengine'e kurar, 4 saatlik systemd zamanlayıcısını açar
#   status           — servis, zamanlayıcı, son kalp atışı ve kesintisiz çalışma kaydı
#   ollama           — yerel Ollama (yalnızca 127.0.0.1, bellek sınırlı) + küçük model (OLLAMA_PULL, varsayılan qwen3.5:2b)
#   ollama-eval      — görev başarısı testini sunucuda yalnızca yerel Ollama ile çalıştırır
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
  say "Dinlenen portlar"
  ss -tlnp | awk 'NR==1 || /LISTEN/' | head -20
}

harden() {
  say "Paket güncellemesi"
  apt-get update -q
  apt-get -y -q -o Dpkg::Options::=--force-confold upgrade
  apt-get -y -q install unattended-upgrades ufw fail2ban ca-certificates curl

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
  apt-get -y -q install docker.io docker-compose-v2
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

REPO_URL="https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence.git"
ARCHIVE_URL="https://raw.githubusercontent.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/data/archive/research.duckdb"

deploy() {
  REF="${DEPLOY_REF:?DEPLOY_REF gerekli (commit)}"
  say "Paketler"
  apt-get -y -q install git python3-venv curl
  say "Servis kullanıcısı ve klasörler (yönetici yetkisi yok)"
  id agroengine >/dev/null 2>&1 || useradd --system --home-dir /var/lib/agroengine --shell /usr/sbin/nologin agroengine
  install -d -o agroengine -g agroengine -m 750 /var/lib/agroengine /var/lib/agroengine/runs
  install -d -m 755 /opt/agroengine
  say "Kod: $REF"
  [ -d /opt/agroengine/app/.git ] || git clone --quiet "$REPO_URL" /opt/agroengine/app
  git -C /opt/agroengine/app fetch --quiet origin "$REF"
  git -C /opt/agroengine/app checkout --quiet --force FETCH_HEAD
  git -C /opt/agroengine/app log -1 --format='%h %s'
  say "Python ortamı"
  [ -x /opt/agroengine/venv/bin/python ] || python3 -m venv /opt/agroengine/venv
  /opt/agroengine/venv/bin/pip install -q --disable-pip-version-check -r /opt/agroengine/app/requirements.txt
  chmod 755 /opt/agroengine/app/scripts/server/cycle.sh
  say "Arşiv (ilk kurulumda data dalından)"
  if [ ! -f /var/lib/agroengine/research.duckdb ]; then
    curl -fsSL --max-filesize 90000000 -o /var/lib/agroengine/research.duckdb "$ARCHIVE_URL" || echo "arşiv indirilemedi; boş başlanır"
    chown agroengine:agroengine /var/lib/agroengine/research.duckdb 2>/dev/null || true
  fi
  ls -la /var/lib/agroengine/research.duckdb 2>/dev/null || true
  say "systemd zamanlayıcısı"
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-cycle.service /opt/agroengine/app/deploy/systemd/agroengine-cycle.timer /etc/systemd/system/
  systemctl daemon-reload
  systemctl enable --now agroengine-cycle.timer
  if [ ! -f /var/lib/agroengine/service-start ]; then
    date -u +%Y-%m-%dT%H:%M:%SZ > /var/lib/agroengine/service-start
    chown agroengine:agroengine /var/lib/agroengine/service-start
  fi
  systemctl start --no-block agroengine-cycle.service
  status
}

status() {
  say "Zamanlayıcı"
  systemctl list-timers agroengine-cycle.timer --no-pager || true
  say "Servis"
  systemctl status agroengine-cycle.service --no-pager -n 0 2>&1 | head -8 || true
  say "Servis başlangıcı (kesintisiz çalışma bu andan sayılır)"
  cat /var/lib/agroengine/service-start 2>/dev/null || echo "kurulmadı"
  say "Son kalp atışları"
  tail -n 6 /var/lib/agroengine/uptime.log 2>/dev/null || echo "henüz döngü tamamlanmadı"
  say "Son çalışmanın adımları"
  last=$(find /var/lib/agroengine/runs -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort | tail -1 || true)
  if [ -n "$last" ]; then echo "$last"; cat "$last/steps.txt" 2>/dev/null || echo "çalışma sürüyor"; fi
}

OLLAMA_PULL="${OLLAMA_PULL:-qwen3.5:2b}"

ollama_setup() {
  say "Ollama kurulumu (resmî betik, ollama.com)"
  if ! command -v ollama >/dev/null; then
    curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh
    sh /tmp/ollama-install.sh
    rm -f /tmp/ollama-install.sh
  fi
  say "Ollama: yalnızca yerel erişim, tek model, bellek sınırı"
  install -d /etc/systemd/system/ollama.service.d
  cat >/etc/systemd/system/ollama.service.d/agroengine.conf <<'EOF2'
[Service]
Environment=OLLAMA_HOST=127.0.0.1:11434
Environment=OLLAMA_KEEP_ALIVE=5m
Environment=OLLAMA_MAX_LOADED_MODELS=1
Environment=OLLAMA_NUM_PARALLEL=1
MemoryMax=3300M
EOF2
  systemctl daemon-reload
  systemctl enable ollama
  systemctl restart ollama
  for _ in $(seq 1 30); do curl -fs http://127.0.0.1:11434/api/version >/dev/null && break; sleep 2; done
  say "Model: $OLLAMA_PULL"
  ollama pull "$OLLAMA_PULL"
  ollama list
  say "Dinleme (127.0.0.1 olmalı)"
  ss -tlnp | grep 11434 || true
  free -m
}

ollama_eval() {
  say "Görev başarısı testi: yerel Ollama ($OLLAMA_PULL)"
  cd /opt/agroengine/app
  OLLAMA_HOST=http://127.0.0.1:11434 OLLAMA_MODEL="$OLLAMA_PULL" OLLAMA_TIMEOUT=600 MODEL_ORDER=ollama \
    /opt/agroengine/venv/bin/python scripts/provider_eval.py --models-per-provider 1 --out /tmp --pause 1
  free -m
}

case "$STEP" in
  check) check ;;
  harden) harden ;;
  disable-password) disable_password ;;
  prune-ports) prune_ports ;;
  deploy) deploy ;;
  status) status ;;
  ollama) ollama_setup ;;
  ollama-eval) ollama_eval ;;
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password | prune-ports | deploy | status | ollama | ollama-eval)" >&2; exit 2 ;;
esac
