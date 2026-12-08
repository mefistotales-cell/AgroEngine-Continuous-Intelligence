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
  if [ -f /opt/agroengine/app/requirements-server.txt ]; then
    /opt/agroengine/venv/bin/pip install -q --disable-pip-version-check -r /opt/agroengine/app/requirements-server.txt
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
  systemctl daemon-reload
  systemctl enable --now agroengine-cycle.timer
  systemctl enable --now agroengine-watch.timer
  if [ ! -f /var/lib/agroengine/service-start ]; then
    date -u +%Y-%m-%dT%H:%M:%SZ > /var/lib/agroengine/service-start
    chown agroengine:agroengine /var/lib/agroengine/service-start
  fi
  systemctl start --no-block agroengine-cycle.service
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

probe_tuik() {
  # Salt okur deneme (kullanıcının kendi TÜİK API anahtarıyla): anahtar → erişim belirteci (giris.tuik.gov.tr),
  # SDMX veri akışı listesinden tarım/bitkisel üretim akışları. Anahtar ve belirteç ekrana/loga yazılmaz.
  say "TÜİK SDMX denemesi (salt okur)"
  if [ ! -r /etc/agroengine/tuik-api-key ]; then echo "anahtar dosyası yok"; return 0; fi
  python3 - <<'PY' || true
import json, re, urllib.parse, urllib.request
key = open("/etc/agroengine/tuik-api-key", encoding="utf-8").read().strip()
ua = {"User-Agent": "AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"}
body = urllib.parse.urlencode({"grant_type": "password", "client_id": "nsi-ws-consumer", "api_key": key}).encode()
try:
    with urllib.request.urlopen(urllib.request.Request("https://giris.tuik.gov.tr/realms/web/protocol/openid-connect/token",
                                                       data=body, headers=ua), timeout=30) as r:
        tok = json.loads(r.read()).get("access_token")
    print("belirteç:", "alındı" if tok else "yok")
except Exception as e:
    print("belirteç hatası:", type(e).__name__, getattr(e, "code", ""))
    raise SystemExit(0)
h = dict(ua, Authorization="Bearer " + tok, Accept="application/vnd.sdmx.structure+json;version=1.0")
try:
    with urllib.request.urlopen(urllib.request.Request("https://nsiws.tuik.gov.tr/rest/dataflow/TR/all/latest", headers=h), timeout=120) as r:
        raw = r.read()
    print("dataflow", r.status, len(raw), "B")
except Exception as e:
    print("dataflow hatası:", type(e).__name__, getattr(e, "code", ""))
    raise SystemExit(0)
try:
    flows = json.loads(raw)["data"]["dataflows"]
    rows = [(f["id"], f.get("version"), (f.get("names") or {}).get("tr") or f.get("name")) for f in flows]
except Exception:
    txt = raw.decode("utf-8", "replace")
    rows = re.findall(r'<structure:Dataflow[^>]*id="([^"]+)"[^>]*version="([^"]+)".*?<common:Name xml:lang="tr">([^<]+)', txt, re.S)
print("akış sayısı:", len(rows))
for fid in ("DF_TARIMSAL_ISLETME_ISGUCU_ILLERE_GORE_V2", "DF_TARIMSAL_GIRDI_FIYAT_ENDEKSI_DEGISIM_V2"):
    try:
        rq = urllib.request.Request(f"https://nsiws.tuik.gov.tr/rest/data/{fid}/all?startPeriod=2023",
                                    headers=dict(ua, Authorization="Bearer " + tok, Accept="application/vnd.sdmx.data+csv;version=2.0"))
        with urllib.request.urlopen(rq, timeout=120) as r:
            body = r.read()
        lines = body.decode("utf-8-sig", "replace").splitlines()
        print("VERI", fid, r.status, len(body), "B", len(lines), "satır")
        for ln in lines[:4]:
            print("  ", ln[:300])
    except Exception as e:
        print("VERI hatası", fid, type(e).__name__, getattr(e, "code", ""))
for r_ in rows:
    if re.search(r"bitki|tarim|tahil|meyve|sebze|hasat|verim|ekil|crop|cereal|field|vegetable|fruit|harvest|yield|plant|"
                 r"sown|pulse|industrial crop|fodder|olive|citrus|milk|sut|cattle|livestock|hayvan|animal",
                 str(r_[2]) + " " + r_[0], re.I):
        print("AKIS", r_)
PY
}

probe_certs() {
  # Salt okur: eksik ara sertifika zinciri gönderen sitelerin (TMO, TZOB, TOBB) ara sertifikaları, sunucu
  # sertifikasındaki AIA "CA Issuers" adresinden alınır ve PEM olarak yazdırılır (genel sertifikalar; gizli değil).
  say "Ara sertifika denemesi (salt okur)"
  for h in www.tmo.gov.tr www.tzob.org.tr www.tobb.org.tr; do
    t=$(mktemp -d)
    echo | timeout 20 openssl s_client -connect "$h:443" -servername "$h" -showcerts 2>/dev/null > "$t/chain.txt" || true
    echo "== $h: gönderilen sertifika sayısı $(grep -c 'BEGIN CERTIFICATE' "$t/chain.txt")"
    awk '/BEGIN CERT/{f=1} f{print} /END CERT/{exit}' "$t/chain.txt" > "$t/leaf.pem"
    openssl x509 -in "$t/leaf.pem" -noout -subject -issuer 2>/dev/null || true
    aia=$(openssl x509 -in "$t/leaf.pem" -noout -text 2>/dev/null | grep -o 'CA Issuers - URI:[^ ]*' | head -1 | sed 's/CA Issuers - URI://')
    echo "AIA: ${aia:-yok}"
    if [ -n "$aia" ]; then
      curl -sS -L --max-time 20 -o "$t/inter.bin" "$aia" || true
      if openssl x509 -inform DER -in "$t/inter.bin" -out "$t/inter.pem" 2>/dev/null || openssl x509 -in "$t/inter.bin" -out "$t/inter.pem" 2>/dev/null; then
        openssl x509 -in "$t/inter.pem" -noout -subject -issuer -fingerprint -sha256 -enddate
        openssl x509 -in "$t/inter.pem" -noout -text | grep -A1 'Basic Constraints' | tail -1
        # Günlük maskelemesi base64 içinde rastgele dizgeleri bozabildiği için DER onaltılık yazdırılır
        echo "HEX-BASLA $h"; openssl x509 -in "$t/inter.pem" -outform DER | od -An -v -tx1 | tr -d ' \n' | fold -w 96; echo; echo "HEX-BITTI $h"
        if openssl verify -untrusted "$t/inter.pem" "$t/leaf.pem" >/dev/null 2>&1; then echo "zincir: sistem kökleriyle DOĞRULANDI"; else echo "zincir: doğrulanamadı"; fi
      fi
    fi
    rm -rf "$t"
  done
}

probe_medas() {
  # Salt okur: TÜİK MEDAS (biruni.tuik.gov.tr) robots.txt ve giriş sayfasının durumu; form gönderilmez.
  say "MEDAS denemesi (salt okur)"
  ua="AgroEngineResearch (https://github.com/mefistotales-cell/AgroEngine-Continuous-Intelligence)"
  for u in https://biruni.tuik.gov.tr/robots.txt https://biruni.tuik.gov.tr/medas/; do
    t=$(mktemp)
    out=$(curl -sS -L --max-redirs 5 -A "$ua" -o "$t" -w '%{http_code} -> %{url_effective} %{size_download}B %{content_type}' --max-time 30 "$u" 2>&1) || true
    echo "$u : $out"
    case "$u" in *robots.txt) cat "$t" 2>/dev/null || true; echo ;; *) head -c 300 "$t" 2>/dev/null | tr -s '\n\r' '  ' || true; echo ;; esac
    rm -f "$t"
  done
}

case "$STEP" in
  check) check ;;
  harden) harden ;;
  disable-password) disable_password ;;
  prune-ports) prune_ports ;;
  deploy) deploy ;;
  services) services ;;
  status) status ;;
  probe-tuik) probe_tuik ;;
  probe-certs) probe_certs ;;
  probe-medas) probe_medas ;;
  *) echo "Bilinmeyen adım: $STEP (check | harden | disable-password | prune-ports | deploy | services | status)" >&2; exit 2 ;;
esac
