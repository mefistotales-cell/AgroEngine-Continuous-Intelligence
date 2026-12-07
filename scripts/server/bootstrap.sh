#!/usr/bin/env bash
# AgroEngine sunucu kurulumu (Ubuntu 24.04). Sunucuda root olarak çalışır: ssh ... 'bash -s -- <adım>' < bootstrap.sh
# Adımlar:
#   check            — yalnızca okur: sürüm, bellek, disk, güvenlik duvarı, ssh ayarı
#   harden           — güncellemeler, otomatik güvenlik güncellemesi, swap, ufw, fail2ban, Docker
#   disable-password — şifreyle girişi kapatır (yalnızca anahtarla bağlanıldığı doğrulandıktan sonra)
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
MemoryMax=2600M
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
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password)" >&2; exit 2 ;;
esac
