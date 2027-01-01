"""Model yönlendirici (LiteLLM benzeri, bağımlılıksız): sağlayıcı sırası, otomatik geçiş, günlük kota.

- Sıra: MODEL_ORDER (virgüllü) ya da varsayılan DEFAULT_ORDER (deepseek, groq, openrouter, claude).
  Ollama varsayılan sırada değildir (bulut kredisi gerekir, 4 GB sunucuda yerel model çalışmaz);
  MODEL_ORDER ya da MODEL_PROVIDER ile açıkça seçilebilir.
  MODEL_PROVIDER verilirse o sağlayıcı başa alınır; diğerleri yedek kalır.
- Yalnızca anahtarı tanımlı sağlayıcılar denenir.
- Bir sağlayıcı hata, zaman aşımı, kota (HTTP 429) ya da geçersiz JSON döndürürse sıradakine geçilir.
- Günlük kota: MODEL_DAILY_LIMITS="groq=200". Kullanım MODEL_USAGE_DB (DuckDB) içinde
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

from app import model_draft as md, yerel_model

# Ücretsiz modeller önce; Claude (ücretli) yalnızca ücretsizler başarısız olunca ve günlük bütçe içinde.
# SambaNova artık ödeme yöntemi istiyor (HTTP 402, 7 Aralık 2026): ücretlendirilebilir sayılır, varsayılan sırada değil.
# Editör kararı (7 Aralık 2026): Groq ana ücretsiz motor, OpenRouter model bazında yedek. Gemini
# 23 Aralık 2026'da bütünüyle çıkarıldı (editör). Ollama sunucu kapasitesi ve erişim doğrulanana kadar kapalı.
# DeepSeek (ücretli, ön ödemeli 12 USD; pilot dönemi): editör kararıyla (11 Aralık 2026) İLK sırada. Yalnız
# PAID_PROVIDERS=deepseek ve anahtar varsa çağrılır; bakiye tabanı (2 USD) ayrıca uygulanır,
# taban altında ya da bakiye okunamazsa sıra ücretsiz sağlayıcılara geçer.
# Mistral varsayılan sıradan çıkarıldı (11 Aralık 2026, editör): hesap bütün modellerde HTTP 402 veriyor;
# MODEL_ORDER ile yeniden eklenebilir.
DEFAULT_ORDER = ("deepseek", "groq", "openrouter", "claude")
# Otonom sunucu döngüsü sırası (editör kararı, 23 Aralık 2026): DeepSeek, ardından açılırsa ötekiler. Gemini hiçbir sırada yok.
AUTONOMOUS_ORDER = ("deepseek", "claude", "groq", "openrouter")
PAID = {"claude", "deepseek", "nanogpt", "nanogpt_denetci", "nanogpt_denetci2"}
# Kredi ya da kartla ücretlendirilebilen sağlayıcılar: sıfır harcama kipinde, PAID_PROVIDERS ile tek tek izin
# verilmedikçe hiç çağrılmaz.
BILLABLE = PAID | {"ollama", "sambanova"}
# Günlük çağrı sınırı yok (editör kararı, 22 Aralık 2026: "10 limiti kaldır", "sınır koyma, hiçbirine"). İstenirse MODEL_DAILY_LIMITS ile konur.
# DeepSeek'in 2 USD bakiye tabanı ayrı bir korumadır ve durur (app/model_draft.py).


# Denetçiler yazandan önce denenir, sırayla. Editör kararı (23 Aralık 2026): "Gemini'yi tamamen çıkar" (kredisi bitti, HTTP 402). Açık denetçi yoksa
# DeepSeek yazıyı görmemiş yeni oturumda ikinci kez okur (denet) ve karara "bagimsiz: false" yazılır. Claude'un kredisi yüklenirse MODEL_KAPALI'dan
# çıkarmak yeter: denetler, yazmaz.
# İlk iki denetçi NanoGPT paketindeki GLM 5.3 ve 5.4 (editör, 24 Aralık 2026): DeepSeek bakiyesi 2 USD tabanının altına inince yazıyı yazan model
# denetliyordu. Yazıya ikisi de bakar (ikinci_denet); hiçbiri cevap vermezse DeepSeek, o da vermezse eskisi gibi yazan modelin ikinci bakışı.
PAKET_DENETCILERI = ("nanogpt_denetci", "nanogpt_denetci2")
DENETCILER = (*PAKET_DENETCILERI, "claude")
# Kapalı sağlayıcılar hiç çağrılmaz. Groq ve OpenRouter: "Groq kullanma şimdi" (22 Aralık 2026; denetçi Groq'un kotası dolduğu için dört yazı
# beklemişti). MODEL_KAPALI ile değiştirilir (boş değer hepsini açar).
# NanoGPT açık (editör, 23 Aralık 2026): sunucuda yalnız yazı adımlarında, yazar olarak (scripts/server/ai_env.py, cycle.sh).
KAPALI = "groq,openrouter,claude,gemini"
# Yedek (editör, 23 Aralık 2026: "diğeri denesin, yedek"): sıradaki sağlayıcıların hiçbiri cevap vermezse aynı isteği bu dener; onlar çalışırken
# hiç çağrılmaz. Denetçi sınavında zor metinlerde 12 hatanın 7'sini buldu (DeepSeek 12'sini): denetimde de yalnız DeepSeek susunca bakar.
YEDEK = "nanogpt"


def kapali() -> set[str]:
    adlar = {n.strip().lower() for n in os.environ.get("MODEL_KAPALI", KAPALI).split(",") if n.strip()}
    return adlar | (set(PAKET_DENETCILERI) if "nanogpt" in adlar else set())


def review_order(env=None):
    """Son denetim sırası: anahtarı olan ve kapalı olmayan denetçiler, sonra ötekiler. CLAUDE_REVIEW=0 Claude'u ayrıca kapatır."""
    env = os.environ if env is None else env
    claude_olur = (env.get("CLAUDE_REVIEW") or "1").strip().lower() in ("1", "true", "evet", "yes", "on")
    paket_olur = not zero_spend(env) or "nanogpt" in paid_allowed(env)  # aynı anahtar ve aynı izin
    olur = {"claude": claude_olur, **dict.fromkeys(PAKET_DENETCILERI, paket_olur)}
    once = [n for n in DENETCILER if env.get(KEYS[n][0]) and n not in kapali() and olur[n]]
    return once + [n for n in order(env) if n not in once]


def zero_spend(env=None):
    """Kesin sıfır API harcaması: varsayılan AÇIK. Yalnızca ZERO_SPEND=0 ile kapatılır (bütçeli Claude yedeği)."""
    env = os.environ if env is None else env
    return (env.get("ZERO_SPEND") or "1").strip().lower() not in ("0", "false", "hayır", "no", "off")
KEYS = {"claude": ("ANTHROPIC_API_KEY",), "gemini": ("GEMINI_API_KEY",), "groq": ("GROQ_API_KEY",), "sambanova": ("SAMBANOVA_API_KEY",),
        "openrouter": ("OPENROUTER_API_KEY",), "ollama": ("OLLAMA_API_KEY", "OLLAMA_HOST"), "mistral": ("MISTRAL_API_KEY",),
        "deepseek": ("DEEPSEEK_API_KEY",), "nanogpt": ("NANOGPT_API_KEY",), **dict.fromkeys(PAKET_DENETCILERI, ("NANOGPT_API_KEY",)),
        "yerel": ("YEREL_MODEL",)}  # anahtar değil, açma bayrağı: sunucudaki model (app/yerel_model.py)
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
            "deepseek": md.deepseek, "nanogpt": md.nanogpt, "nanogpt_denetci": md.nanogpt_denetci, "nanogpt_denetci2": md.nanogpt_denetci2, "yerel": yerel_model.sor}


def autonomous_order(env=None):
    """Otonom döngü sağlayıcı sırası: MODEL_ORDER verilmediyse DeepSeek → ötekiler.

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


def yedek(env=None) -> list[str]:
    """Yedek sağlayıcı: anahtarı varsa, kapalı değilse ve ücretliyse açık izni varsa. MODEL_YEDEK ile değiştirilir (boş değer kapatır)."""
    env = os.environ if env is None else env
    ad = env.get("MODEL_YEDEK", YEDEK).strip().lower()
    if ad not in KEYS or ad in kapali() or not any(env.get(k) for k in KEYS[ad]):
        return []
    return [ad] if ad not in BILLABLE or not zero_spend(env) or ad in paid_allowed(env) else []


def limits(env=None):
    """Günlük çağrı sınırları: yalnız MODEL_DAILY_LIMITS ile açıkça konanlar; varsayılan sınır yok."""
    env = os.environ if env is None else env
    out: dict[str, int] = {}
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
        import duckdb
    except ImportError:
        return None
    from app.consistency import connect_archive_db
    # Kullanım kaydı yazarı durdurmaz: dosya o an açılamıyorsa kısa beklenir, yine açılamazsa çağrı yalnız bellekte sayılır.
    for bekle in (.2, .5, 1, 0):
        try:
            return connect_archive_db(path)
        except duckdb.Error as h:
            if not bekle:
                print(f"::warning::yapay zekâ kullanım kaydı açılamadı: {type(h).__name__}: {str(h)[:160]}")
            time.sleep(bekle)
    return None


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
# Erişim kesintisi (23 Aralık 2026): anahtar reddi, sunucu hatası ve zaman aşımında her iş sağlayıcıyı yeniden deniyor, çağrı başına üç dakikaya
# kadar bekliyordu; adımın süresi boşa gidiyordu. Anahtar reddi bir saat, art arda üç erişim hatası on beş dakika bekletir. Süre dolunca bir çağrı
# denenir; başarılı olursa bekleme biter, olmazsa yenilenir.
RED_DK, KESINTI_DK, KESINTI_SAYISI = 60, 15, 3
ERISIM_HATASI = re.compile(r"HTTP 5\d\d|(?:başarısız|okunamadı): [A-Z]\w+$")


def block_until(error, ts):
    """Hata hesap düzeyinde bir engelse bitiş zamanını (UTC, saat diliminsiz), değilse None döndürür."""
    error = error or ""
    if "free-models-per-day" in error.lower():
        return datetime(ts.year, ts.month, ts.day) + timedelta(days=1)
    codes = set(HTTP_CODE.findall(error))
    if codes == {"402"}:
        return ts + timedelta(hours=BREAKER_H)
    if codes and codes <= {"401", "403"}:
        return ts + timedelta(minutes=RED_DK)
    return None


def _neden(error):
    error = error or ""
    if "free-models-per-day" in error.lower():
        return "günlük ücretsiz kota"
    return "HTTP 402 ödeme" if "402" in HTTP_CODE.findall(error) else "anahtar reddedildi"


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


# NanoGPT 402 beklemesi (1 Ocak 2027): döngünün kullanım kaydında NanoGPT 31 Aralık 14:54 UTC'de HTTP 402 aldı ve 24 saat
# bekletildi; oysa aynı anahtar 31 Aralık 16:28 UTC ve 20 UTC saatinde döngü dışındaki kayıtta başarılı cevap vermişti. 1 Ocak ~08:51 UTC'de
# abonelik kullanım ucu (salt okunur GET) haftalık sayacı 60.019.492 / 60.000.000 gösterirken "subscriptionRequestsPermitted": true
# ve "subscriptionQuotaAvailable": true dedi. 402 beklemesi bu yüzden NanoGPT için canlı kullanım ucuna sorulur: paket isteği
# açıksa bekleme kalkar. Uç okunamazsa ya da istek kapalıysa 24 saatlik bekleme sürer. Aynı süreçte yeni bir 402 görülürse
# uç yeniden sorulmaz; bekleme kalır. Yanıt 5 dakika bellekte tutulur. Test sırasında ağa çıkılmaz.
NANOGPT_HESABI = ("nanogpt", *PAKET_DENETCILERI)
NANOGPT_KULLANIM_URL = md.NANOGPT_URL + "/usage"
NANOGPT_KULLANIM_SN = 300
_NANOGPT_KULLANIM: dict = {"zaman": None, "acik": None}
_NANOGPT_402_SURECTE: set = set()


def nanogpt_paket_acik(get=None) -> bool:
    """NanoGPT aboneliği şu an paket isteğine izin veriyor mu? Salt okunur kullanım ucu; token harcamaz. Okunamazsa False."""
    import time as _t
    simdi = _t.monotonic()
    if get is None and _NANOGPT_KULLANIM["zaman"] is not None and simdi - _NANOGPT_KULLANIM["zaman"] < NANOGPT_KULLANIM_SN:
        return bool(_NANOGPT_KULLANIM["acik"])
    key = os.environ.get("NANOGPT_API_KEY")
    if not key or (get is None and os.environ.get("PYTEST_CURRENT_TEST")):
        return False
    try:
        if get is None:
            import urllib.request
            req = urllib.request.Request(NANOGPT_KULLANIM_URL, headers={"Authorization": "Bearer " + key, "User-Agent": "AgroEngine"})
            with urllib.request.urlopen(req, timeout=15) as r:
                veri = json.loads(r.read(200_000))
        else:
            veri = get()
        yon = veri.get("routing") or {}
        acik = veri.get("active") is True and (yon.get("subscriptionRequestsPermitted") is True or yon.get("subscriptionQuotaAvailable") is True)
    except Exception:
        acik = False
    if get is None:
        _NANOGPT_KULLANIM.update(zaman=simdi, acik=acik)
    return bool(acik)


def cooling(provider, now=None):
    """Sağlayıcı beklemedeyse (bitiş zamanı, neden) döndürür; son hesap düzeyi engelden sonra başarı varsa None."""
    now = _naive(now or datetime.now(timezone.utc))
    kesinti, son = 0, None  # en yeniden geriye art arda erişim hatası
    for ts, ok, error in _history(provider, now - timedelta(hours=max(BREAKER_H, 24))):
        if ok:
            return None
        until = block_until(error, _naive(ts))
        if until:
            if until <= now:
                return None
            if (provider in NANOGPT_HESABI and _neden(error) == "HTTP 402 ödeme" and provider not in _NANOGPT_402_SURECTE
                    and nanogpt_paket_acik()):
                return None
            return (until, _neden(error))
        if kesinti is not None and ERISIM_HATASI.search((error or "").strip()):
            kesinti, son = kesinti + 1, son or _naive(ts)
            if kesinti >= KESINTI_SAYISI and son + timedelta(minutes=KESINTI_DK) > now:
                return son + timedelta(minutes=KESINTI_DK), "erişim kesintisi"
        else:
            kesinti = None
    return None


def record(provider, ok, error=None):
    now = datetime.now(timezone.utc)
    row = {"ts": now.isoformat(), "day": now.date().isoformat(), "provider": provider,
           "model": md.LAST_MODEL.get(provider, "belirsiz"), "ok": ok, "error": (error or "")[:300]}
    USAGE.append(row)
    if not ok and provider in NANOGPT_HESABI and "402" in HTTP_CODE.findall(error or ""):
        _NANOGPT_402_SURECTE.add(provider)
    db = _db()
    if db is not None:
        with closing(db):
            db.execute(DDL)
            db.execute("INSERT OR IGNORE INTO model_usage VALUES (?,?,?,?,?,?)",
                       [now.replace(tzinfo=None), row["day"], provider, row["model"], ok, row["error"]])
    return row


IKINCI_BAKIS = ("\nBu metni başka biri yazdı; sen onu savunmuyorsun. Her cümleyi kaynağıyla tek tek karşılaştır, dayanağı olmayanı bildir; şüphede kalırsan "
                "hatalı say.")


def denet(sor, yuk, system, validate, yazar=None) -> tuple[str, bool]:
    """Yazıyı denetletir. Dönüş: (cevap, bağımsız mı). Önce yazandan farklı sağlayıcı; yoksa ya da cevap vermiyorsa yazan sağlayıcı, yazıyı
    görmemiş yeni bir oturumda ve daha sıkı yönergeyle bakar. Bu durum gizlenmez: karara "bagimsiz: false" yazılır, editör görür."""
    sira = review_order()
    baska = [n for n in sira if n != yazar and n not in yedek()]
    if baska or yazar not in sira:
        try:
            return sor(yuk, system=system, validate=validate, _names=baska or sira, exclude=(yazar,) if yazar else ()), True
        except RuntimeError:
            if yazar not in sira + yedek():
                raise
    return sor(yuk, system=(system or "") + IKINCI_BAKIS, validate=validate, _names=[yazar]), False


def ikinci_denet(sor, yuk, system, validate, birinci) -> tuple[str, str] | None:
    """Paketteki öteki denetçi aynı yazıya, birincinin kararını görmeden bakar. Dönüş: (cevap, denetçi). Birinci karar paket denetçisinin değilse
    ya da öteki cevap vermezse None: birinci karar geçerli kalır, yazı bekletilmez."""
    if birinci not in PAKET_DENETCILERI:
        return None
    oteki = [n for n in review_order() if n in PAKET_DENETCILERI and n != birinci]
    if not oteki:
        return None
    try:
        return sor(yuk, system=system, validate=validate, _names=oteki, exclude=tuple(yedek())), oteki[0]
    except RuntimeError:
        return None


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
    names += [n for n in yedek() if n not in names and n not in exclude and n in table]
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
