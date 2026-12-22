"""Model yönlendirici (LiteLLM benzeri, bağımlılıksız): sağlayıcı sırası, otomatik geçiş, günlük kota.

- Sıra: MODEL_ORDER (virgüllü) ya da varsayılan DEFAULT_ORDER (deepseek, groq, openrouter, claude).
  Ollama varsayılan sırada değildir (bulut kredisi gerekir, 4 GB sunucuda yerel model çalışmaz);
  MODEL_ORDER ya da MODEL_PROVIDER ile açıkça seçilebilir.
  MODEL_PROVIDER verilirse o sağlayıcı başa alınır; diğerleri yedek kalır.
- Yalnızca anahtarı tanımlı sağlayıcılar denenir.
- Bir sağlayıcı hata, zaman aşımı, kota (HTTP 429) ya da geçersiz JSON döndürürse sıradakine geçilir.
- Günlük kota: MODEL_DAILY_LIMITS="gemini=40,groq=200". Kullanım MODEL_USAGE_DB (DuckDB) içinde
  model_usage tablosunda tutulur ve data dalında kalıcıdır.
Anahtarlar kayda yazılmaz.
"""
import json
import os
from contextlib import closing
import threading
import time
import re
from datetime import datetime, timedelta, timezone

from app import model_draft as md

# Ücretsiz modeller önce; Claude (ücretli) yalnızca ücretsizler başarısız olunca ve günlük bütçe içinde.
# SambaNova artık ödeme yöntemi istiyor (HTTP 402, 7 Aralık 2026): ücretlendirilebilir sayılır, varsayılan sırada değil.
# Editör kararı (7 Aralık 2026): Groq ana ücretsiz motor, OpenRouter model bazında yedek. Gemini (kota) geçici
# olarak devre dışı; MODEL_ORDER ile yeniden eklenebilir. Ollama sunucu kapasitesi ve erişim doğrulanana kadar kapalı.
# DeepSeek (ücretli, ön ödemeli 12 USD; pilot dönemi): editör kararıyla (11 Aralık 2026) İLK sırada. Yalnız
# PAID_PROVIDERS=deepseek ve anahtar varsa çağrılır; bakiye tabanı (2 USD) ve günlük 300 çağrı sınırı (21 Aralık 2026'ya dek 60) ayrıca uygulanır,
# sınır dolunca ya da bakiye okunamazsa sıra ücretsiz sağlayıcılara geçer.
# Mistral varsayılan sıradan çıkarıldı (11 Aralık 2026, editör): hesap bütün modellerde HTTP 402 veriyor;
# MODEL_ORDER ile yeniden eklenebilir.
DEFAULT_ORDER = ("deepseek", "groq", "openrouter", "claude")
# Otonom sunucu döngüsü sırası (editör kararı, 21 Aralık 2026): DeepSeek → Claude, ardından ücretsiz yedekler.
AUTONOMOUS_ORDER = ("deepseek", "claude", "groq", "openrouter")
PAID = {"claude", "deepseek"}
# Kredi ya da kartla ücretlendirilebilen sağlayıcılar: sıfır harcama kipinde, PAID_PROVIDERS ile tek tek izin
# verilmedikçe hiç çağrılmaz.
BILLABLE = PAID | {"ollama", "sambanova"}
DEFAULT_PAID_DAILY_LIMIT = 10
# Editör kararı (21 Aralık 2026, "sıfır harcamayı esnet; sistem her şeyi yapsın"): günlük 60 → 300 çağrı. 2 USD bakiye
# tabanı değişmedi: taban altında istek yok, sıra ücretsiz sağlayıcılara geçer; hesap sıfırlanmaz.
DEFAULT_DAILY_LIMIT = {"deepseek": 300}


# Claude "yönetici" rolündedir: yazma ve sınıflandırma yapmaz, yalnızca son bağımsız denetimi yapar (günlük bütçeyle).
REVIEWER = "claude"
# Editör kararı (22 Aralık 2026: "Claude kullan ya da DeepSeek", "Groq kullanma şimdi"): ücretsiz sağlayıcılar kapalı. Aynı günün denemesinde
# süzgeci geçen dört yazının dördü, denetçi Groq'un kotası dolduğu için beklemişti. MODEL_KAPALI ile değiştirilir (boş değer hepsini açar).
KAPALI = "groq,openrouter"


def kapali() -> set[str]:
    return {n.strip().lower() for n in os.environ.get("MODEL_KAPALI", KAPALI).split(",") if n.strip()}


def review_order(env=None):
    """Son denetim sırası: Claude (anahtar varsa; CLAUDE_REVIEW=0 kapatır) önce, sonra ötekiler.
    Sıfır harcama kipinde bile Claude'a yalnızca bu rolde ve günlük bütçe içinde izin verilir."""
    env = os.environ if env is None else env
    free = order(env)
    # Maliyet izni: editör 22 Aralık 2026'da Claude'un kullanılmasını istedi; günlük çağrı sınırı (DEFAULT_PAID_DAILY_LIMIT) değişmedi.
    allowed = (env.get("CLAUDE_REVIEW") or "1").strip().lower() in ("1", "true", "evet", "yes", "on")
    if not allowed or not env.get(KEYS[REVIEWER][0]):
        return free
    return [REVIEWER] + [n for n in free if n != REVIEWER]


def zero_spend(env=None):
    """Kesin sıfır API harcaması: varsayılan AÇIK. Yalnızca ZERO_SPEND=0 ile kapatılır (bütçeli Claude yedeği)."""
    env = os.environ if env is None else env
    return (env.get("ZERO_SPEND") or "1").strip().lower() not in ("0", "false", "hayır", "no", "off")
KEYS = {"claude": ("ANTHROPIC_API_KEY",), "gemini": ("GEMINI_API_KEY",), "groq": ("GROQ_API_KEY",), "sambanova": ("SAMBANOVA_API_KEY",),
        "openrouter": ("OPENROUTER_API_KEY",), "ollama": ("OLLAMA_API_KEY", "OLLAMA_HOST"), "mistral": ("MISTRAL_API_KEY",),
        "deepseek": ("DEEPSEEK_API_KEY",)}
DDL = ("CREATE TABLE IF NOT EXISTS model_usage (ts TIMESTAMP, day DATE, provider VARCHAR, model VARCHAR, "
       "ok BOOLEAN, error VARCHAR, PRIMARY KEY(ts, provider))")
USAGE = []
LAST_PROVIDER = {}  # son başarılı çağrının sağlayıcısı (bağımsız denetimde yazarı dışlamak için)
_LAST_PROVIDER_LOCAL = threading.local()


def last_provider():
    """Mevcut iş parçacığının son başarılı sağlayıcı adı; eşzamanlı çağrılarda yarışmaz."""
    return getattr(_LAST_PROVIDER_LOCAL, "name", None) or LAST_PROVIDER.get("name") or "bilinmiyor"

RETRY_WAIT_S = int(os.environ.get("MODEL_RETRY_WAIT_S", "65"))
EN_COK_BEKLEME = 3  # aynı istek için dakikalık kota en çok bu kadar beklenir


def providers():
    return {"claude": md.claude, "gemini": md.gemini, "groq": md.groq, "sambanova": md.sambanova, "openrouter": md.openrouter, "ollama": md.ollama, "mistral": md.mistral,
            "deepseek": md.deepseek}


def autonomous_order(env=None):
    """Otonom döngü sağlayıcı sırası: MODEL_ORDER verilmediyse DeepSeek → Claude → ücretsiz yedekler.

    Anahtar ya da maliyet izni yoksa boş/yedek liste döner (asla çökmez)."""
    base_env = dict(os.environ if env is None else env)
    if not base_env.get("MODEL_ORDER"):
        base_env["MODEL_ORDER"] = ",".join(AUTONOMOUS_ORDER)
    return order(base_env)


def order(env=None):
    env = os.environ if env is None else env
    names = [n.strip().lower() for n in (env.get("MODEL_ORDER") or ",".join(DEFAULT_ORDER)).split(",") if n.strip()]
    unknown = [n for n in names if n not in KEYS]
    if unknown:
        raise RuntimeError("Bilinmeyen sağlayıcı: " + ", ".join(unknown))
    first = (env.get("MODEL_PROVIDER") or "").strip().lower()
    if first in ("anthropic",):
        first = "claude"
    if first:
        if first not in KEYS:
            raise RuntimeError("MODEL_PROVIDER yalnızca " + ", ".join(KEYS) + " olabilir")
        names = [first] + [n for n in names if n != first]
    if zero_spend(env):
        izinli = paid_allowed(env)
        names = [n for n in names if n not in BILLABLE or n in izinli]
    return [n for n in names if n not in kapali() and any(env.get(k) for k in KEYS[n])]


def paid_allowed(env=None):
    """Sıfır harcama kipinde tek tek izin verilen ücretli sağlayıcılar (PAID_PROVIDERS="deepseek"; editör kararı).
    Claude bu listeyle yazmaya alınmaz: Claude yalnız son denetimde (review_order) ve CLAUDE_REVIEW=1 ile çalışır."""
    env = os.environ if env is None else env
    return {n.strip().lower() for n in (env.get("PAID_PROVIDERS") or "").split(",") if n.strip()} - {"claude"}


def limits(env=None):
    """Günlük çağrı sınırları. Ücretli sağlayıcıya, açıkça başka değer verilmedikçe varsayılan bütçe uygulanır."""
    env = os.environ if env is None else env
    out = {name: DEFAULT_DAILY_LIMIT.get(name, DEFAULT_PAID_DAILY_LIMIT) for name in PAID}
    for part in (env.get("MODEL_DAILY_LIMITS") or "").split(","):
        if "=" in part:
            name, value = part.split("=", 1)
            out[name.strip().lower()] = int(value)
    return out


def _db():
    path = os.environ.get("MODEL_USAGE_DB")
    if not path:
        return None
    try:
        import duckdb  # noqa: F401
    except ImportError:
        return None
    from app.consistency import connect_archive_db
    return connect_archive_db(path)


def used_today(provider, day):
    db = _db()
    if db is None:
        return sum(1 for u in USAGE if u["provider"] == provider and u["day"] == day)
    with closing(db):
        db.execute(DDL)
        return db.execute("SELECT count(*) FROM model_usage WHERE provider=? AND day=?", [provider, day]).fetchone()[0]


# Devre kesici (V3 §13 "aynı başarısız isteği kontrolsüz tekrarlama"): hesap düzeyinde engel kaydedilen sağlayıcı,
# arada başarılı çağrı yoksa bekleme süresince hiç çağrılmaz. 11 Aralık 2026 kaydı: Mistral her çalışmada bütün
# modellerde HTTP 402 aldı (3 günde 177 boş çağrı). OpenRouter günlük ücretsiz kotası UTC gece yarısı yenilenir.
BREAKER_H = int(os.environ.get("MODEL_BREAKER_H", "24"))
HTTP_CODE = re.compile(r"HTTP (\d{3})")


def block_until(error, ts):
    """Hata hesap düzeyinde bir engelse bitiş zamanını (UTC, saat diliminsiz), değilse None döndürür."""
    error = error or ""
    if "free-models-per-day" in error.lower():
        return datetime(ts.year, ts.month, ts.day) + timedelta(days=1)
    codes = set(HTTP_CODE.findall(error))
    if codes == {"402"}:
        return ts + timedelta(hours=BREAKER_H)
    return None


def _naive(ts):
    if isinstance(ts, str):
        ts = datetime.fromisoformat(ts)
    return ts.astimezone(timezone.utc).replace(tzinfo=None) if ts.tzinfo else ts


def _history(provider, since):
    db = _db()
    if db is None:
        rows = [(_naive(u["ts"]), u["ok"], u["error"]) for u in USAGE if u["provider"] == provider]
        return sorted((r for r in rows if r[0] >= since), reverse=True)
    with closing(db):
        db.execute(DDL)
        return db.execute("SELECT ts, ok, error FROM model_usage WHERE provider=? AND ts>=? ORDER BY ts DESC",
                          [provider, since]).fetchall()


def cooling(provider, now=None):
    """Sağlayıcı beklemedeyse (bitiş zamanı, neden) döndürür; son hesap düzeyi engelden sonra başarı varsa None."""
    now = _naive(now or datetime.now(timezone.utc))
    for ts, ok, error in _history(provider, now - timedelta(hours=max(BREAKER_H, 24))):
        if ok:
            return None
        until = block_until(error, _naive(ts))
        if until:
            return (until, "HTTP 402 ödeme" if "free-models-per-day" not in (error or "").lower()
                    else "günlük ücretsiz kota") if until > now else None
    return None


def record(provider, ok, error=None):
    now = datetime.now(timezone.utc)
    row = {"ts": now.isoformat(), "day": now.date().isoformat(), "provider": provider,
           "model": md.LAST_MODEL.get(provider, "belirsiz"), "ok": ok, "error": (error or "")[:300]}
    USAGE.append(row)
    db = _db()
    if db is not None:
        with closing(db):
            db.execute(DDL)
            db.execute("INSERT OR IGNORE INTO model_usage VALUES (?,?,?,?,?,?)",
                       [now.replace(tzinfo=None), row["day"], provider, row["model"], ok, row["error"]])
    return row


IKINCI_BAKIS = ("\nBu metni başka biri yazdı; sen onu savunmuyorsun. Her cümleyi kaynağıyla tek tek karşılaştır, dayanağı olmayanı bildir; şüphede kalırsan "
                "hatalı say.")


def ucretsiz_goz(yazar) -> bool:
    """Claude'dan önce yazan sağlayıcının ikinci bakışı mı? Claude'un günlük çağrısı azdır; kusuru belli yazıya harcanmaz."""
    sira = review_order()
    return sira[:1] == [REVIEWER] and yazar in sira and yazar != REVIEWER


def ikinci_bakis(sor, yuk, system, validate, yazar) -> str:
    return sor(yuk, system=(system or "") + IKINCI_BAKIS, validate=validate, _names=[yazar])


def denet(sor, yuk, system, validate, yazar=None, yazi=True) -> tuple[str, bool]:
    """Yazıyı denetletir. Dönüş: (cevap, bağımsız mı). Önce yazandan farklı sağlayıcı; yoksa ya da cevap vermiyorsa yazan sağlayıcı, yazıyı
    görmemiş yeni bir oturumda ve daha sıkı yönergeyle bakar. Bu durum gizlenmez: karara "bagimsiz: false" yazılır, editör görür.
    yazi=False: ara iş (yayın okuma, havuz sonucu). Claude'a gitmez; onun günlük çağrısı okura çıkan yazıların denetimine kalır (22 Aralık
    2026: on çağrının onu yayın okumaya gitti, dört yazının hiçbirini Claude görmedi)."""
    sira = [n for n in review_order() if yazi or n != REVIEWER]
    baska = [n for n in sira if n != yazar]
    if baska or yazar not in sira:
        try:
            return sor(yuk, system=system, validate=validate, _names=baska or sira, exclude=(yazar,) if yazar else ()), True
        except RuntimeError:
            if yazar not in sira:
                raise
    return ikinci_bakis(sor, yuk, system, validate, yazar), False


def _valid(text):
    try:
        parsed = json.loads(text)
    except (TypeError, ValueError):
        return False
    return isinstance(parsed, dict) and all(isinstance(parsed.get(k), str) and parsed[k].strip() for k in ("seo_title", "draft"))


def route(payload, call=None, _names=None, _retrying=0, system=None, validate=None, exclude=()):
    """Sıradaki ilk çalışan sağlayıcının JSON metnini döndürür; hepsi başarısızsa RuntimeError.

    system/validate verilirse taslak dışı görevler (ör. olay eşleştirme) aynı sıra, kota ve geçişle çalışır."""
    validate = validate or _valid
    table = call or providers()
    names = [n for n in (_names or order()) if n not in exclude]
    if not names:
        raise RuntimeError("Model credentials or model ID not configured")
    caps, day = limits(), datetime.now(timezone.utc).date().isoformat()
    errors, failed = [], {}
    for name in names:
        if name in caps and used_today(name, day) >= caps[name]:
            errors.append(f"{name}: günlük kota doldu ({caps[name]})")
            continue
        wait = cooling(name)
        if wait:
            errors.append(f"{name}: beklemede ({wait[1]}; {wait[0]:%Y-%m-%d %H:%M} UTC'ye kadar)")
            continue
        try:
            text = table[name](payload, system) if system else table[name](payload)
        except RuntimeError as e:
            record(name, False, str(e))
            errors.append(f"{name}: {e}")
            failed[name] = str(e)
            continue
        if not validate(text):
            record(name, False, "geçersiz JSON")
            errors.append(f"{name}: geçersiz JSON")
            continue
        record(name, True)
        LAST_PROVIDER["name"] = name
        _LAST_PROVIDER_LOCAL.name = name
        return text
    # Dakikalık hız sınırı (günlük kota değil) geçicidir: sağlayıcının söylediği süre kadar bekleyip yalnızca onlar yeniden denenir.
    # 22 Aralık 2026: bir kez denenip bırakılıyordu; süzgeci geçmiş dört yazı ve çözüm denetçi kotası yüzünden panele ulaşmadı.
    retry = [n for n, e in failed.items() if rate_limited(e)] if _retrying < EN_COK_BEKLEME else []
    if retry and RETRY_WAIT_S >= 0:
        time.sleep(min(bekleme_suresi(failed[n]) for n in retry))
        try:
            return route(payload, {n: table[n] for n in retry}, _names=retry, _retrying=_retrying + 1, system=system, validate=validate)
        except RuntimeError as e:
            errors.append(f"yeniden deneme: {e}")
    raise RuntimeError("Tüm sağlayıcılar başarısız — " + " | ".join(errors))


def bekleme_suresi(hata: str) -> float:
    """Sağlayıcının söylediği bekleme ("try again in 26.6s"); söylemiyorsa ya da uzunsa RETRY_WAIT_S."""
    m = re.search(r"try again in (?:(\d+)m)?\s*(\d+(?:\.\d+)?)(ms|s)\b", hata)
    if not m:
        return RETRY_WAIT_S
    sn = int(m.group(1) or 0) * 60 + float(m.group(2)) / (1000 if m.group(3) == "ms" else 1)
    return min(sn + 1, RETRY_WAIT_S)


def rate_limited(error):
    """HTTP 429 ama günlük/aylık kota değil (ör. dakikalık token sınırı)."""
    e = error.lower()
    return ("http 429" in e and "quota" not in e and "per-day" not in e and "per day" not in e
            and ("per minute" in e or "rate limit" in e))


def report():
    summary = {}
    for u in USAGE:
        s = summary.setdefault(u["provider"], {"ok": 0, "failed": 0, "models": set()})
        s["ok" if u["ok"] else "failed"] += 1
        s["models"].add(u["model"])
    return {p: {"ok": s["ok"], "failed": s["failed"], "models": sorted(s["models"])} for p, s in summary.items()}
