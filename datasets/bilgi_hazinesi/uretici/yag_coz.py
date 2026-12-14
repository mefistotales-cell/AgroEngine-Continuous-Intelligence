import re
_S = {"Õ": "ı", "÷": "ğ", "ø": "İ", "d": "Ç", "o": "ç", "h": "Ü", "ù": "Ş", "ú": "ş", "g": "Ö", "|": "ö", "\\": "y", "À": "ff", "\x81": "ü", "\x11": ".", "\x03": " ", "": "ü"}
def coz(s):
    """Belgedeki bozuk yazı tipi kodlamasını çöz (ASCII +29 kaydırma ve Türkçe özel karakterler)."""
    out = []
    for ch in s:
        if ch in _S: out.append(_S[ch])
        elif "!" <= ch <= "]": out.append(chr(ord(ch) + 29))
        else: out.append(ch)
    return "".join(out)
def bozuk_mu(s):
    return bool(re.search(r"[Õ÷øù]|[A-Z][a-z]?[A-Z]{2}", s))

def etiket(s):
    s = s.strip()
    if not s: return s
    c = coz(s)
    if re.search(r"[\^_`\[\]]", c) or s in ("ABD", "AB", "-"): return s
    return c
