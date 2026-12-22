"""Alan sınıflama: giren her bilgi bir alana düşer; envanter ve talep masası aynı sınıfı kullanır."""
from __future__ import annotations

import pytest

from app import alan_siniflama as al

T, H, TEK, EK, AR, FI = al.adlar()[:6]


@pytest.mark.parametrize("baslik, olmali, olmamali", [
    ("Buğdayda kuraklığa dayanıklı çeşit ıslahı", {T, AR, al.IKLIM_TARIM}, {H, al.IKLIM_HAYVAN}),
    ("Süt ineklerinde sıcak stresi: sıcaklık ve süt verimi", {H, al.IKLIM_HAYVAN}, {TEK}),
    ("Dairy cow cooling under heat stress", {H, al.IKLIM_HAYVAN}, {al.IKLIM_TARIM, EK}),
    ("Çiftçiye traktör için faizsiz kredi", {T, EK, FI}, {H}),
    ("Drone spraying in rice with machine learning", {T, TEK}, {EK}),
    ("Preço do boi gordo sobe no mercado", {FI}, {al.IKLIM_TARIM}),
    ("Neue Melkroboter für Milchvieh", {H}, {T}),
    ("Sécheresse : la récolte de blé en baisse", {T, al.IKLIM_TARIM}, {H}),
    ("Molecular mechanism of combined carbon dots", {al.YOK}, {EK, al.IKLIM_TARIM}),
    ("Investigation of camelina important taxis", {al.YOK}, {FI, H}),
    ("Carne argentina", {H}, {AR}),
    ("Καλώς το το «ράλι» στο βαμβάκι", {T}, {H}),
    ("Mniejsza liczba kurcząt rzeźnych. Rynek drobiu", {H, FI}, {T}),
    ("今年小麦价格上涨", {T, FI}, {H}),
    ("أسعار القمح في السوق", {FI}, {H}),
])
def test_dillerden_bagimsiz_dogru_alan(baslik, olmali, olmamali):
    a = set(al.alanlar(baslik))
    assert olmali <= a and not olmamali & a, a


def test_kaydin_konusu_ve_icerigi_de_sayilir_bos_kayit_gizlenmez():
    assert al.kayit_alanlari({"title": "Yeni gelişme", "subjects": ["dairy"]}) == [H]
    assert al.kayit_alanlari({}, {"title": "Pamukta damla sulama"})[0] == T
    assert al.kayit_alanlari({}) == [al.YOK] and len(al.adlar()) == 8
