"""SSH özel anahtarını SSH_KEY ortam değişkeninden okuyup standart OpenSSH biçiminde yazar (stdout).

Windows'tan kopyalanan anahtarda CRLF satır sonları, baştaki/sondaki boşluklar ya da tek satıra birleşmiş gövde
olabilir. Anahtarın kendisi değişmez; yalnızca biçimi düzeltilir. Anahtar kayda yazılmaz.
"""
import os
import re
import sys
import textwrap

BEGIN, END = "-----BEGIN OPENSSH PRIVATE KEY-----", "-----END OPENSSH PRIVATE KEY-----"


def normalize(raw):
    text = (raw or "").replace("\r", "").strip()
    m = re.search(r"-----BEGIN ([A-Z ]+)-----(.*?)-----END \1-----", text, re.S)
    if not m:
        raise ValueError("Özel anahtar başlığı/sonu bulunamadı (BEGIN ... PRIVATE KEY)")
    kind, body = m.group(1), re.sub(r"\s+", "", m.group(2))
    # Görünmez ya da yazım karakterleri (BOM, sıfır genişlikli boşluk, tırnak) kopyalarken araya girebilir: atılır.
    body = "".join(ch for ch in body if ch.isascii())
    bad = sorted({f"U+{ord(ch):04X}" for ch in body if not re.match(r"[A-Za-z0-9+/=]", ch)})
    if not body or bad:
        # Yalnızca geçersiz karakterlerin kodları yazılır; anahtarın kendisi yazılmaz.
        raise ValueError("Anahtar gövdesi base64 değil; geçersiz karakterler: " + (", ".join(bad) or "gövde boş"))
    return f"-----BEGIN {kind}-----\n" + "\n".join(textwrap.wrap(body, 70)) + f"\n-----END {kind}-----\n"


if __name__ == "__main__":
    try:
        sys.stdout.write(normalize(os.environ.get("SSH_KEY")))
    except ValueError as e:
        print(f"::error::{e}", file=sys.stderr)
        sys.exit(1)
