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
#   ayaz-kur         — Ayaz don/kuraklık bültenini DEPLOY_REF ile /opt/ayaz'a kurar (AgroEngine'e dokunmaz)
#   ayaz-durum       — Ayaz zamanlayıcısı, son çalışma ve bülten özeti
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
  systemctl start agroengine-cycle.timer
  stres_durum
}

REPO_URL="https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence.git"
ARCHIVE_URL="https://raw.githubusercontent.com/mefistotales-cell/AgroEngine-Continuous-Intelligence/data/archive/research.duckdb"

deploy() {
  REF="${DEPLOY_REF:?DEPLOY_REF gerekli (commit)}"
  say "Paketler"
  # poppler-utils: pdftotext (Adana Ticaret Borsası günlük işlem PDF'leri; app.open_data)
  apt-get -y -q install git python3-venv curl poppler-utils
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
  chmod 755 /opt/agroengine/app/scripts/server/cycle.sh
  say "Arşiv (ilk kurulumda data dalından)"
  if [ ! -f /var/lib/agroengine/research.duckdb ]; then
    curl -fsSL --max-filesize 90000000 -o /var/lib/agroengine/research.duckdb "$ARCHIVE_URL" || echo "arşiv indirilemedi; boş başlanır"
    chown agroengine:agroengine /var/lib/agroengine/research.duckdb 2>/dev/null || true
  fi
  ls -la /var/lib/agroengine/research.duckdb 2>/dev/null || true
  say "systemd zamanlayıcısı"
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-cycle.service /opt/agroengine/app/deploy/systemd/agroengine-cycle.timer /etc/systemd/system/
  # GitHub zamanlayıcı bekçisi: saatte bir; anahtar (/etc/agroengine/github-dispatch.token) varsa gecikmiş işi başlatır
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-watch.service /opt/agroengine/app/deploy/systemd/agroengine-watch.timer /etc/systemd/system/
  # 24 saatlik sunucu testi birimi kurulur ama başlatılmaz (Server bootstrap → stres-baslat; docs/STRES_TESTI_24S.md).
  install -m 644 /opt/agroengine/app/deploy/systemd/agroengine-stres.service /etc/systemd/system/
  systemctl daemon-reload
  systemctl enable agroengine-cycle.timer && systemctl restart agroengine-cycle.timer  # değişen zamanlayıcı ayarı hemen geçerli
  systemctl enable --now agroengine-watch.timer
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
  mv "$SEARX_DIR/settings.yml.new" "$SEARX_DIR/settings.yml"
  chmod 644 "$SEARX_DIR/settings.yml"

  say "SearXNG kapsayıcısı (yalnızca 127.0.0.1:8888)"
  docker compose -f "$SEARX_COMPOSE" config --quiet
  docker compose -f "$SEARX_COMPOSE" pull --quiet
  docker compose -f "$SEARX_COMPOSE" up -d --remove-orphans
  docker image inspect --format 'imaj: {{index .RepoDigests 0}}' "$(docker inspect --format '{{.Image}}' agroengine-searxng)"

  say "Doğrulama: dışarıya açık port yok"
  sleep 3
  if searx_exposed; then
    echo "HATA: SearXNG 127.0.0.1 dışında dinliyor; durduruldu." >&2
    searx_stop; exit 1
  fi
  ss -tlnH 'sport = :8888'

  say "Doğrulama: deneme araması (JSON)"
  ok=""
  for _ in $(seq 1 30); do
    if out=$(curl -fsS --max-time 20 "$SEARX_URL/search?q=wheat+yield&format=json" 2>/dev/null); then
      n=$(printf '%s' "$out" | python3 -c 'import json,sys; print(len(json.load(sys.stdin).get("results", [])))' 2>/dev/null || echo 0)
      if [ "${n:-0}" -gt 0 ]; then ok=1; echo "deneme araması: $n sonuç"; break; fi
    fi
    sleep 4
  done
  if [ -z "$ok" ]; then
    echo "HATA: SearXNG deneme araması sonuç vermedi; günlük:" >&2
    docker logs --tail 40 agroengine-searxng >&2 || true
    searx_stop; exit 1
  fi

  say "Scrapy (sunucu sanal ortamı)"
  /opt/agroengine/venv/bin/scrapy version || { echo "HATA: Scrapy kurulu değil; deploy adımını yeniden çalıştırın." >&2; exit 1; }

  say "Kaynak kullanımı"
  docker stats --no-stream --format '{{.Name}} bellek={{.MemUsage}} işlemci={{.CPUPerc}}' agroengine-searxng
  free -m
}

status() {
  say "Zamanlayıcı"
  systemctl list-timers agroengine-cycle.timer agroengine-watch.timer --no-pager || true
  say "GitHub zamanlayıcı bekçisi (anahtarın kendisi yazdırılmaz; yalnızca var/yok)"
  ai_durum
  if [ -f /etc/systemd/system/agroengine-stres.service ]; then stres_durum; fi
  if [ -s /etc/agroengine/github-dispatch.token ]; then echo "tetikleme anahtarı: var"; else echo "tetikleme anahtarı: yok (yalnızca izleniyor)"; fi
  journalctl -u agroengine-watch.service --no-pager -n 40 -o cat 2>/dev/null | grep '^GITHUB_WATCH' | tail -n 3 || echo "bekçi kaydı yok"
  cat /var/lib/agroengine/github-kick.json 2>/dev/null && echo || echo "henüz tetikleme yapılmadı"
  say "Servis"
  systemctl status agroengine-cycle.service --no-pager -n 0 2>&1 | head -8 || true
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

# Ayaz: AgroEngine'den bağımsız don ve kuraklık bülteni. Ayrı kullanıcı (ayaz), ayrı klasörler, yalnız Python
# standart kütüphanesi; AgroEngine servislerini durdurmaz, yeniden başlatmaz, veritabanına dokunmaz.
ayaz_kur() {
  REF="${DEPLOY_REF:?DEPLOY_REF gerekli (commit)}"
  say "Ayaz kullanıcısı ve klasörler"
  id ayaz >/dev/null 2>&1 || useradd --system --home-dir /var/lib/ayaz --shell /usr/sbin/nologin ayaz
  install -d -o ayaz -g ayaz -m 750 /var/lib/ayaz
  install -d -m 755 /opt/ayaz
  say "Ayaz kodu: $REF (yalnız ayaz/ ve deploy/systemd)"
  if [ ! -d /opt/ayaz/app/.git ]; then
    git clone --quiet --filter=blob:none --no-checkout "$REPO_URL" /opt/ayaz/app
  fi
  git -C /opt/ayaz/app sparse-checkout set ayaz deploy/systemd
  git -C /opt/ayaz/app fetch --quiet --filter=blob:none origin "$REF"
  git -C /opt/ayaz/app checkout --quiet --force FETCH_HEAD
  git -C /opt/ayaz/app log -1 --format='%h %s'
  python3 -c 'import sys; assert sys.version_info >= (3, 9)'
  say "Ayaz systemd"
  install -m 644 /opt/ayaz/app/deploy/systemd/ayaz.service /opt/ayaz/app/deploy/systemd/ayaz.timer /etc/systemd/system/
  systemctl daemon-reload
  systemctl enable ayaz.timer && systemctl restart ayaz.timer
  # İlk bülten hemen üretilir (iklim verisi ilk çalışmada bir kez indirilir, birkaç dakika sürebilir).
  systemctl start --no-block ayaz.service
  ayaz_durum
}

ayaz_durum() {
  say "Ayaz zamanlayıcısı"
  systemctl list-timers ayaz.timer --no-pager 2>/dev/null || echo "kurulu değil (ayaz-kur)"
  say "Ayaz son çalışma"
  systemctl show ayaz.service -p ActiveState -p Result -p ExecMainStatus -p MemoryPeak --no-pager 2>/dev/null || true
  journalctl -u ayaz.service -n 8 --no-pager 2>/dev/null || true
  say "Ayaz bülteni"
  F=/var/lib/ayaz/cikti/gunluk.json
  if [ -f "$F" ]; then
    python3 -I -c 'import json,sys; b=json.load(open(sys.argv[1])); print(b["uretildi"]); print(b["ozet"]["don"]); print(b["ozet"]["kuraklik"]); print("hata:", len(b["hatalar"]))' "$F"
  else
    echo "henüz bülten yok"
  fi
}

case "$STEP" in
  check) check ;;
  harden) harden ;;
  disable-password) disable_password ;;
  prune-ports) prune_ports ;;
  deploy) deploy ;;
  services) services ;;
  status) status ;;
  ai-anahtar) ai_durum ;;
  stres-baslat) stres_baslat ;;
  stres-durdur) stres_durdur ;;
  stres-durum) stres_durum ;;
  ayaz-kur) ayaz_kur ;;
  ayaz-durum) ayaz_durum ;;
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password | prune-ports | deploy | services | status)" >&2; exit 2 ;;
esac
