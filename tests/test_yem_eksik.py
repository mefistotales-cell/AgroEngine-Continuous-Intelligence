"""Türkiye yem eksikleri değerlendirmesi: sentetik referans satırlarıyla (gerçek dış tablo depoda yoktur)."""
from app import yem_eksik as ye


def _ref(yem, parametre, deger, temel="km", birim="%", sistem="", sinif="tahil"):
    return {"yem_adi": yem, "parametre": parametre, "ortalama": str(deger), "temel": temel, "birim": birim,
            "enerji_sistemi": sistem, "yem_sinifi": sinif}


def _tr(yem, parametre, deger, temel, birim="%", sistem="", doi="10.1/x"):
    return {"yem_adi": yem, "parametre": parametre, "ortalama": str(deger), "temel": temel, "birim": birim,
            "enerji_sistemi": sistem, "yem_sinifi": "tahil", "doi": doi, "url": ""}


REF = [_ref("Barley", "KM", 87.2, temel="yas"), _ref("Barley", "HP", 11.3), _ref("Barley", "Ca", 0.8, birim="g/kg KM"),
       _ref("Barley", "UFL", 1.11, birim="UFL/kg KM", sistem="INRA 2018"),
       _ref("Barley", "TDN1x", 82.2, sistem="NRC"),
       _ref("Mısır silajı, KM %30-35", "KM", 32.0, temel="yas", sinif="silaj"),
       _ref("Mısır silajı, KM %30-35", "HP", 7.2, sinif="silaj"), _ref("Rye", "HP", 9.0)]
TR = [_tr("Arpa", "KM", 89.0, "yas"), _tr("Arpa", "HP", 10.7, "belirtilmemis"),
      _tr("Arpa", "TDN1x", 78.6, "belirtilmemis", sistem="NRC 2001 (süt sığırı)"),
      _tr("Arpa", "ME", 3.0, "belirtilmemis", birim="Mcal/kg", sistem="TSE 1991"),
      _tr("Mısır silajı", "HP", 7.6, "belirtilmemis"), _tr("Fındık küspesi", "HP", 30.0, "belirtilmemis")]


def _satir(rows, yem, parametre):
    return next(r for r in rows if r["tr_yem"] == yem and r["parametre"] == parametre)


def test_eksik_parametre_kiyas_ve_temel_kurali():
    rows = ye.eksikler(REF, TR, fiyat={"Mısır Silajı": {}})
    km = _satir(rows, "Arpa", "KM")
    assert km["durum"] == "kıyaslandı (temel uyumlu)" and km["fark_yuzde_yas"] == 2.1
    assert km["degerlendirme"] == "yakın (≤%10)"
    # Temeli yazılmamış değer için sapma değerlendirilmez, iki temele göre fark verilir.
    hp = _satir(rows, "Arpa", "HP")
    assert hp["durum"].startswith("temel belirtilmemiş") and hp["fark_yuzde_km"] == -5.3
    assert hp["degerlendirme"].startswith("temel yazılmadığı")
    # Silajda KM düşük olduğundan iki temel ayrışır: değer KM temelli referansa yakın.
    assert _satir(rows, "Mısır silajı", "HP")["yakin_temel"] == "KM"
    # Mineral Türkiye'de ölçülmemiş; enerji sistemleri birbirine çevrilmez.
    assert _satir(rows, "Arpa", "Ca")["durum"] == "Türkiye ölçümü yok"
    assert _satir(rows, "Arpa", "UFL")["durum"] == "Türkiye ölçümü yok"
    assert _satir(rows, "Arpa", "TDN1x")["enerji_sistemi"] == "NRC"
    assert not any(r["parametre"] == "ME" for r in rows)  # TSE sistemi eşlenmez, kıyaslanmaz
    # Eşleşmesi olmayan Türkiye yemi kıyaslanmaz; fiyatı izlenen yem yüksek öncelikli.
    assert not any(r["tr_yem"] == "Fındık küspesi" for r in rows)
    assert _satir(rows, "Mısır silajı", "HP")["oncelik"].startswith("yüksek")


def test_rapor_ihtiyac_ve_kapsam():
    rows = ye.eksikler(REF, TR, fiyat={})
    o = ye.ozet(rows, REF)
    assert o["ref_yem"] == 3 and o["tr_olcumlu_ref_yem"] == 2
    ih = ye.ihtiyaclar(rows)
    assert any("mineral" in b and "Arpa" in y and "Ca" in p for b, y, p in ih)
    md = ye.rapor(rows, REF, {"durum": "okundu", "satir": len(REF)})
    assert "yayımlanmaz" in md and "kanıt gerekli" in md and "Rye" in md


def test_dosya_yoksa_degerlendirme_yapilmaz(tmp_path, capsys):
    assert ye.main([str(tmp_path / "yok.csv")]) == 1
    assert "değerlendirme yapılmadı" in capsys.readouterr().out
