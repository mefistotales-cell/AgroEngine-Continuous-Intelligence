"""NanoGPT listesinde ada göre model arar; model çağırmaz, anahtar yazmaz."""
import json
import re
import urllib.request

istek = urllib.request.Request("https://nano-gpt.com/api/v1/models?detailed=true", headers={"User-Agent": "AgroEngine"})
with urllib.request.urlopen(istek, timeout=60) as r:
    liste = json.load(r)["data"]
for m in liste:
    if re.search(r"astra|gpt-6|luna|terra|sol\b", json.dumps([m["id"], m.get("name")]), re.I):
        print("BULUNAN", m["id"], "|", m.get("name"), "|", json.dumps(m.get("pricing")), "|", m.get("context_length"), "|", (m.get("description") or "")[:200])
print("TOPLAM", len(liste))
