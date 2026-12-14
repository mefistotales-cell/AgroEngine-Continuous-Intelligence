"""İzin başvurusu taslağı (#419 ek talimat §5): kişisel bilgi yer tutucu, gönderilmedi, yalnız bilgi kullanımı."""
import re
from pathlib import Path

YOL = Path(__file__).resolve().parents[1] / "docs" / "izin-basvurusu" / "tarim-orman-bakanligi.md"


def test_izin_taslagi_yer_tutuculu_gonderilmedi_ve_kullanim_kapsami_yazili():
    s = YOL.read_text(encoding="utf-8")
    metin = re.search(r"<!-- METIN-BASI -->\n(.*?)\n<!-- METIN-SONU -->", s, re.S).group(1)
    assert "gönderilmedi" in s and "yalnız editör gönderir" in s
    assert len(metin) <= 3000
    assert {"[AD SOYAD]", "[KURUM/PROJE ADI]", "[İLETİŞİM BİLGİSİ]"} <= set(re.findall(r"\[[^\]]+\]", metin))
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+|\b\d{11}\b|\+?90[\s\d]{10,}", metin)  # e-posta, T.C. kimlik, telefon yok
    for ifade in ("yalnız bilgi amacıyla", "Ticari kullanım yoktur", "AgroEngineResearch", "robots.txt", "API", "toplu dosya"):
        assert ifade in metin
    assert "CİMER" in s and "4982" in s
