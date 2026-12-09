from scripts.iklim_arsiv_topla import KUMELER, sec


def test_en_yeni_ve_suresi_dolmamis():
    a = [
        {"name": "chirps-1981", "created_at": "2026-12-09T10:00:00Z", "id": 1},
        {"name": "chirps-1981", "created_at": "2026-12-09T12:00:00Z", "id": 2},
        {"name": "chirps-1982", "created_at": "2026-12-09T13:00:00Z", "id": 3, "expired": True},
        {"name": "baska", "created_at": "2026-12-09T13:00:00Z", "id": 4},
    ]
    s, eksik = sec(a, ["chirps-1981", "chirps-1982"])
    assert s["chirps-1981"]["id"] == 2 and eksik == ["chirps-1982"]


def test_kumeler():
    assert len(KUMELER["agera5-et0-1981-2014"]) == 34 and len(KUMELER["chirps"]) == 45
