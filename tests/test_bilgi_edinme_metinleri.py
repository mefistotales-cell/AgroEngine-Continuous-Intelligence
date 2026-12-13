"""Bilgi edinme taslakları (9 Aralık 2026 talimatı, madde 5): CİMER kuralları ve doğru kanun atfı."""
import re
from pathlib import Path

import pytest

DIR = Path(__file__).resolve().parents[1] / "docs/bilgi_edinme"
FILES = sorted(DIR.glob("*.md"))


def body(path):
    m = re.search(r"<!-- METIN-BASI -->\n(.*?)\n<!-- METIN-SONU -->", path.read_text(encoding="utf-8"), re.S)
    assert m, f"{path.name}: başvuru metni işaretleri yok"
    return m.group(1)


def test_institutions():
    assert [p.stem for p in FILES] == ["1-tarim-orman-bakanligi", "2-adana-il-mudurlugu", "3-mersin-il-mudurlugu",
                                       "4-hatay-il-mudurlugu", "5-tubitak-ulakbim",
                                       "6-tarim-orman-otomatik-erisim"]


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_cimer_rules(path):
    text = body(path)
    assert len(text) <= 3000  # bildirilen CİMER sınırının altında (sınır resmî kaynaktan doğrulanmadı)
    assert "4982" in text
    assert "10. maddesi uyarınca bir ücret" in text  # ücret ve erişim maliyeti: md. 10
    assert "11. maddesindeki sürede" in text  # cevap süresi: md. 11
    assert "mevcut hâliyle" in text  # md. 7: ayrı çalışma istenmez
    assert not re.search(r"T\.C\. Kimlik No:|\[editör doldurur\]", text)  # kişisel bilgi formun alanlarında
    head = path.read_text(encoding="utf-8")
    assert "gönderilmedi" in head and "doğrulanmadı" in head
