#!/usr/bin/env bash
# AgroEngine sunucu kurulumu (Ubuntu 24.04). Sunucuda root olarak çalışır: ssh ... 'bash -s -- <adım>' < bootstrap.sh
# Adımlar:
#   check            — yalnızca okur: sürüm, bellek, disk, güvenlik duvarı, ssh ayarı
#   harden           — güncellemeler, otomatik güvenlik güncellemesi, swap, ufw, fail2ban, Docker
#   disable-password — şifreyle girişi kapatır (yalnızca anahtarla bağlanıldığı doğrulandıktan sonra)
#   prune-ports      — güvenlik duvarında SSH portu, 80 ve 443 dışındaki izinleri kaldırır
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

case "$STEP" in
  check) check ;;
  harden) harden ;;
  disable-password) disable_password ;;
  prune-ports) prune_ports ;;
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password | prune-ports)" >&2; exit 2 ;;
esac
