"""FAOSTAT ek veri setleri, 2. tur (editörün veri-faostat-ek release'i: FAOSTAT_A-S_E.zip ve FAOSTAT_T-Z_E.zip, 12 Aralık 2026).
fao_ek.py ile aynı kurallar: I hiç girilmez; E yalnız FAO'nun türettiği oran, endeks, gösterge ve bilançolarda; model ürünleri girilmez.
Girilmeyenler: emisyon yoğunluğu (EI) ve gıda atığı emisyonu (EW) model tahmini; HCES, FDIQ, MDD-W ve RLIS anket setlerinde ülke kodu
sütunu yok (yalnız anket adı), ülke addan tahmin edilmez."""
from fao_ek import _genel, _ticaret, SAY, ATLA, GEN_H

EK2_SAYFA = {"İklim değişimi (ek)": GEN_H, "Çevre göstergeleri (ek)": GEN_H, "Cinsiyet göstergeleri (ek)": GEN_H, "SDG göstergeleri (ek)": GEN_H,
             "Beslenme ve diyet (ek)": GEN_H, "Ormancılık (ek)": GEN_H}
AXE = ("A", "X", "E")


def kayitlar2(k):
    # Gübre ayrıntılı ticaret matrisi: yalnız Türkiye raportör (TM ile aynı ilke)
    yield from _ticaret("RFM", k, "FAO gübre ayrıntılı ticaret matrisi", ortak=True, sadece_tur=True)
    # Sıcaklık değişimi: FAO'nun NASA GISTEMP ölçümlerinden hesapladığı anomali (E; türetilmiş gösterge, model projeksiyonu değil)
    yield from _genel("ET", "İklim değişimi (ek)", k, lambda x: "Sıcaklık değişimi (1951-1980 ortalamasına göre)", lambda x: x["Element"], flagizin=AXE, ay="Months")
    # Kırsal istihdam: anket ve sayım kaynakları; model kaynakları girilmez
    yield from _genel("OER", "Nüfus ve istihdam (ek)", k, lambda x: f"Kırsal istihdam: {x['Indicator']} ({x['Sex']})", lambda x: x["Source"],
                      flagizin=("A", "X", "B"), filtre=lambda x: "model" not in x["Source"].lower())
    # SDG göstergeleri: FAO'nun hesapladığı göstergeler (E kabul); M/O/Q (eksik/uygulanmaz/doğrulanmamış) girilmez
    yield from _genel("SDGB", "SDG göstergeleri (ek)", k, lambda x: f"{x['Item']} [SDG {x.get('Item Code (SDG)', '')}]", lambda x: x["Element"], flagizin=AXE)
    # Sağlıklı beslenmenin maliyeti ve erişilebilirliği (FAO/Dünya Bankası göstergesi; E kabul)
    yield from _genel("CAHD", "Beslenme ve diyet (ek)", k, lambda x: f"Sağlıklı beslenme: {x['Item']} ({x['Release']})", lambda x: x["Element"], flagizin=AXE)
    # Gıda bulunabilirliği (SUA tabanlı FAO hesabı; E kabul)
    yield from _genel("SUAFD", "Beslenme ve diyet (ek)", k, lambda x: f"Gıda bulunabilirliği: {x['Food Group']}", lambda x: f"{x['Indicator']} — {x['Element']}", flagizin=AXE)
    # Çevre: biyoenerji (miktar A/X, oran E), pestisit yoğunluğu ve arazi payları (FAO oranları; E kabul)
    yield from _genel("BE", "Çevre göstergeleri (ek)", k, lambda x: f"Biyoenerji: {x['Item']}", lambda x: x["Element"])
    yield from _genel("EP", "Çevre göstergeleri (ek)", k, lambda x: f"Pestisit kullanım yoğunluğu: {x['Item']}", lambda x: x["Element"], flagizin=AXE)
    yield from _genel("EL", "Arazi kullanımı (ek)", k, lambda x: f"{x['Item']} (çevre göstergesi)", lambda x: x["Element"], flagizin=AXE)
    # Toprak besin bilançosu (tüm topraklar; FAO bilançosu, E kabul)
    yield from _genel("ESS", "Toprak besin bilançosu (ek)", k, lambda x: f"{x['Item']} (tüm tarım toprakları)", lambda x: x["Element"], flagizin=AXE)
    # Cinsiyet göstergeleri
    yield from _genel("SXS", "Cinsiyet göstergeleri (ek)", k, lambda x: f"{x['Item']} ({x['Sex']}; {x.get('Population Age Group', '')}; {x.get('Geographic Level', '')})",
                      lambda x: x["Element"])
    # Yatırım profili (I, F tahmin, P geçici girilmez) ve gıda değer zinciri payları (FAO oranı)
    yield from _genel("CISP", "Makro ve yatırım (ek)", k, lambda x: f"Yatırım profili: {x['Item']}", lambda x: x["Element"])
    yield from _genel("GFDI", "Makro ve yatırım (ek)", k, lambda x: f"Gıda değer zinciri payı: {x['Food Value']} / {x['Industry']} / {x['Factor']}",
                      lambda x: x["Element"], flagizin=AXE)
    # Ormancılık üretim ve ticaret (miktar A/X), kağıt hamuru kapasite anketi (A; 2024 sonrası girilmez)
    yield from _genel("FO", "Ormancılık (ek)", k, lambda x: x["Item"], lambda x: x["Element"])
    yield from _genel("FOP", "Ormancılık (ek)", k, lambda x: f"Kağıt hamuru ve kağıt kapasitesi: {x['Item']}", lambda x: x["Element"], flagizin=("A",))
    # Ticaret endeksleri (FAO endeksi; E kabul)
    yield from _genel("TI", "Ticaret göstergesi (ek)", k, lambda x: f"{x['Item']} (ticaret endeksi)", lambda x: x["Element"], flagizin=AXE)
