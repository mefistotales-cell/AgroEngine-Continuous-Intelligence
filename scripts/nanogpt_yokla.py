"""NanoGPT yoklaması: anahtar tanımlı mı, hangi modeller kaça, küçük bir çağrı çalışıyor mu. Anahtarı ve bakiyeyi yazmaz."""
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, ".")
from app import model_draft as md  # noqa: E402

print("ANAHTAR", {a: bool(os.environ.get(a)) for a in ("NANOGPT_API_KEY", "NANO_GPT_API_KEY", "NANOGPT_KEY", "NANO_API_KEY", "OPENAI_API_KEY")})
istek = urllib.request.Request(md.NANOGPT_URL + "/models?detailed=true", headers={"User-Agent": "AgroEngine"})
with urllib.request.urlopen(istek, timeout=60) as r:
    liste = json.load(r)["data"]
print("MODEL SAYISI", len(liste), "| örnek alanlar", sorted(liste[0]))
satir = []
for m in liste:
    f = m.get("pricing") or {}
    try:
        g, c = float(f.get("prompt")), float(f.get("completion"))
    except (TypeError, ValueError):
        continue
    if re.search(r"gpt|claude|gemini|qwen|glm|kimi|mistral|deepseek|grok|llama|minimax", m["id"], re.I) and 0 < g <= 1.5 and c <= 6:
        satir.append((g + c, m["id"], g, c, f.get("unit"), (m.get("capabilities") or {}).get("structured_output")))
for s in sorted(satir):
    print("MODEL", *s[1:])
os.environ.setdefault("NANOGPT_API_KEY", os.environ.get("NANO_GPT_API_KEY") or "")
aday = [s[1] for s in sorted(satir) if re.search(r"gpt-[\d.]+-(nano|mini)$", s[1])]
print("DENENEN", aday[:1])
if os.environ["NANOGPT_API_KEY"] and aday:
    try:
        d = md._post(md.NANOGPT_URL + "/chat/completions", {"model": aday[0], "max_tokens": 2000, "response_format": {"type": "json_object"},
                     "messages": [{"role": "user", "content": 'Yalnız şu JSON\'u yaz: {"tamam": true}'}]}, {"Authorization": "Bearer " + os.environ["NANOGPT_API_KEY"], "User-Agent": "AgroEngine"})
        print("CEVAP", d["choices"][0]["message"]["content"][:200], "| kullanım", json.dumps(d.get("usage"))[:400])
    except RuntimeError as h:
        print("CAGRI HATASI", h)
