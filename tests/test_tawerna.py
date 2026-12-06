from datetime import datetime

import pytest


def test_dodanie_do_koszyka_po_id_pozycji(tawerna):
    wpis = tawerna.add_to_cart("grog_bosmana", 3)
    assert wpis.produkt.item.nazwa == "Grog Bosmana"
    assert tawerna.zamowienie.pozycje == (wpis,)
    assert tawerna.zamowienie.total() == 3 * 1400


def test_dodanie_nieistniejacej_pozycji_nie_zmienia_koszyka(tawerna):
    with pytest.raises(KeyError):
        tawerna.add_to_cart("nie_ma_takiej")
    assert tawerna.zamowienie.is_empty()


def test_bledny_kod_nie_zmienia_rabatow(tawerna):
    tawerna.add_to_cart("sernik_gubernatora", 4)        # 60 zł
    tawerna.apply_code("ahoj15")
    with pytest.raises(ValueError, match="Nieznany kod"):
        tawerna.apply_code("ABORDAZ")
    assert tawerna.zamowienie.kod.description == "Kod AHOJ15 (−15%)"
    assert tawerna.zamowienie.amount_due() == 5100


def test_po_zlozeniu_zaczyna_sie_nowe_puste_zamowienie(tawerna, zasoby):
    tawerna.add_to_cart("rogalik_sternika", 1, {"kulka_lodow": 1})
    tawerna.apply_code("SKARB10")
    zlozone = tawerna.place_order(datetime(2026, 12, 6, 9, 15))
    nowe = tawerna.zamowienie
    assert nowe is not zlozone
    assert nowe.is_empty() and not nowe.is_placed()
    assert nowe.kod is None
    nowe.add(tawerna.make_product("espresso_kapitana"))
    assert tawerna.place_order(datetime(2026, 12, 6, 9, 20)).numer == "CT-2026-0002"
    assert zasoby.kambuz.to_prepare() == [zlozone, nowe]  # ci sami obserwatorzy
