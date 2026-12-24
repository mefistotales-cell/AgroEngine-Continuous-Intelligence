"""NanoGPT: ada göre model ve aboneliğin kapsadığı modeller. Kullanım ve bakiye yazılmaz; anahtar yazılmaz."""
import json
import os
import re
import urllib.error
import urllib.request

BAS = {"User-Agent": "AgroEngine", "Authorization": "Bearer " + os.environ.get("NANOGPT_API_KEY", "")}


def al(yol):
    try:
        with urllib.request.urlopen(urllib.request.Request("https://nano-gpt.com/api/" + yol, headers=BAS), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as h:
        print("HATA", yol, h.code)
        return {}


fiyat = {}
for m in al("v1/models?detailed=true").get("data", []):
    fiyat[m["id"]] = m.get("pricing") or {}
    if re.search(r"astra|gpt-6", json.dumps([m["id"], m.get("name")]), re.I):
        print("BULUNAN", m["id"], json.dumps(fiyat[m["id"]]), "abonelik:", json.dumps(m.get("subscription")))
ab = al("subscription/v1/models?detailed=true").get("data", [])
print("ABONELİKTE", len(ab))
for m in ab:
    print("ABONE", m["id"], json.dumps({k: (m.get("pricing") or fiyat.get(m["id"], {})).get(k) for k in ("prompt", "completion")}), m.get("context_length"), (m.get("capabilities") or {}).get("structured_output"))
k = al("subscription/v1/usage")
print("KULLANIM ALANLARI", sorted(k), "| etkin:", k.get("active"), "| sınır alanları:", sorted(k.get("limits") or {}))
