from datetime import datetime

import pytest

from czarna_tawerna.menu import MenuItemFactory
from czarna_tawerna.personalizacja import compose
from czarna_tawerna.pieniadze import format_pln, pln
from czarna_tawerna.zamowienia import (AppliedDiscount, Cart, CodeAmountDiscount,
                                       CodePercentageDiscount, Order, OrderEvent,
                                       OrderNumbering, OrderObserver, OrderStatus,
                                       ThresholdDiscount)


@pytest.fixture
def koszyk(menu) -> Cart:
    k = Cart()
    k.add(compose(menu.item("latte_bosmana")), ilosc=2)   # 2 × 15 zł
    k.add(compose(menu.item("sernik_gubernatora")))       # 15 zł
    return k


def test_suma_koszyka(koszyk):
    assert not koszyk.is_empty()
    assert [p.value() for p in koszyk.pozycje] == [3000, 1500]
    assert koszyk.total() == 4500


def test_ilosc_musi_byc_dodatnia(menu):
    with pytest.raises(ValueError):
        Cart().add(compose(menu.item("latte_bosmana")), ilosc=0)


def test_usuniecie_pozycji_z_koszyka(koszyk):
    latte, sernik = koszyk.pozycje
    koszyk.remove(latte)
    assert koszyk.pozycje == [sernik]
    assert koszyk.total() == 1500


def test_usuniecie_pozycji_spoza_koszyka_zglasza_blad(menu, koszyk):
    obca = Cart().add(compose(menu.item("latte_bosmana")))
    with pytest.raises(ValueError, match="nie ma w koszyku"):
        koszyk.remove(obca)
    assert len(koszyk.pozycje) == 2
    assert koszyk.total() == 4500


def test_kwoty_liczone_dokladnie_bez_bledow_float():
    # na float 1.10 + 2.20 = 3.3000000000000003, w groszach - dokładnie
    fabryka = MenuItemFactory()
    woda = fabryka.create(
        {"id": "woda", "typ": "danie", "nazwa": "Woda", "cena": 1.10}, "test")
    suchar = fabryka.create(
        {"id": "suchar", "typ": "danie", "nazwa": "Suchar", "cena": 2.20}, "test")
    k = Cart()
    k.add(compose(woda))
    k.add(compose(suchar))
    assert k.total() == 330
    assert format_pln(k.total()) == "3,30 zł"


# --- rabaty i zamówienie (etap 3) -----------------------------------

def product(cena_zl: float):
    """Produkt bez dodatków o podanej cenie - do testów kwot."""
    pozycja = MenuItemFactory().create(
        {"id": "danie", "typ": "danie", "nazwa": "Danie testowe", "cena": cena_zl}, "test")
    return compose(pozycja)


def order_for(cena_zl: float, kod=None) -> Order:
    """Zamówienie z rabatem 10% od 150 zł i opcjonalnym kodem."""
    zamowienie = Order(ThresholdDiscount(pln(150), 10))
    zamowienie.add(product(cena_zl))
    if kod is not None:
        zamowienie.set_code(kod)
    return zamowienie


def test_kod_procentowy():
    zamowienie = order_for(100, CodePercentageDiscount("AHOJ15", 15))
    assert zamowienie.applied_discounts() == [AppliedDiscount("Kod AHOJ15 (−15%)", 1500)]
    assert zamowienie.amount_due() == 8500


def test_kod_kwotowy():
    zamowienie = order_for(100, CodeAmountDiscount("SKARB10", pln(10)))
    assert zamowienie.discount() == 1000
    assert zamowienie.amount_due() == 9000


def test_rabat_za_kwote_od_progu():
    assert order_for(149.99).discount() == 0
    od_progu = order_for(150)
    assert od_progu.applied_discounts() == [
        AppliedDiscount("Rabat za zamówienie od 150 zł (−10%)", 1500)]
    assert od_progu.amount_due() == 13500


def test_najpierw_rabat_za_kwote_potem_kod():
    # 160 zł -> -16 zł -> 144 zł -> kod -15% od 144 zł = -21,60 zł
    zamowienie = order_for(160, CodePercentageDiscount("AHOJ15", 15))
    assert [r.kwota for r in zamowienie.applied_discounts()] == [1600, 2160]
    assert zamowienie.amount_due() == 12240
    assert format_pln(zamowienie.amount_due()) == "122,40 zł"


def test_bledny_kod_w_katalogu(zasoby):
    assert zasoby.rabaty.code(" ahoj15 ").description == "Kod AHOJ15 (−15%)"
    with pytest.raises(ValueError, match="Nieznany kod rabatowy: 'ABORDAZ'"):
        zasoby.rabaty.code("ABORDAZ")


def test_do_zaplaty_nie_mniej_niz_zero():
    zamowienie = order_for(6, CodeAmountDiscount("SKARB10", pln(10)))
    assert zamowienie.discount() == 600
    assert zamowienie.amount_due() == 0


def test_zlozenie_nadaje_numer_i_date():
    zamowienie = order_for(20)
    numeracja = OrderNumbering(ostatni=41)
    zamowienie.place(numeracja, datetime(2026, 12, 6, 14, 35))
    assert zamowienie.is_placed()
    assert zamowienie.numer == "CT-2026-0042"
    assert zamowienie.data_zlozenia == datetime(2026, 12, 6, 14, 35)
    assert numeracja.next_number(2027) == "CT-2027-0043"  # licznik się nie zeruje


def test_nie_mozna_zlozyc_pustego_zamowienia():
    zamowienie = Order()
    with pytest.raises(ValueError, match="pustego"):
        zamowienie.place(OrderNumbering(), datetime(2026, 12, 6))
    assert not zamowienie.is_placed()


def test_zlozonego_zamowienia_nie_mozna_zmienic():
    zamowienie = order_for(20)
    zamowienie.place(OrderNumbering(), datetime(2026, 12, 6))
    for zmiana in (lambda: zamowienie.add(product(5)),
                   lambda: zamowienie.remove(zamowienie.pozycje[0]),
                   lambda: zamowienie.set_code(CodeAmountDiscount("SKARB10", 1000)),
                   lambda: zamowienie.place(OrderNumbering(), datetime(2026, 12, 7))):
        with pytest.raises(ValueError, match="już złożone"):
            zmiana()
    assert len(zamowienie.pozycje) == 1
    assert zamowienie.numer == "CT-2026-0001"


def test_zamowienie_powiadamia_obserwatorow_o_zdarzeniach():
    class Notes(OrderObserver):
        def __init__(self):
            self.zdarzenia = []

        def update(self, zamowienie, zdarzenie):
            self.zdarzenia.append(zdarzenie)

    pierwszy, drugi = Notes(), Notes()
    zamowienie = Order()
    zamowienie.add_observer(pierwszy)
    zamowienie.add_observer(drugi)
    wpis = zamowienie.add(product(10))
    zamowienie.set_code(CodePercentageDiscount("AHOJ15", 15))
    zamowienie.remove(wpis)
    zamowienie.add(product(12))
    zamowienie.remove_observer(drugi)
    zamowienie.place(OrderNumbering(), datetime(2026, 12, 6))
    assert pierwszy.zdarzenia == [OrderEvent.DODANO_POZYCJE, OrderEvent.ZMIENIONO_KOD,
                                  OrderEvent.USUNIETO_POZYCJE, OrderEvent.DODANO_POZYCJE,
                                  OrderEvent.ZLOZONO]
    assert drugi.zdarzenia == pierwszy.zdarzenia[:-1]


# --- statusy zamówienia (decyzja 2026-12-07) --------------------------

def placed_order() -> Order:
    zamowienie = order_for(20)
    zamowienie.place(OrderNumbering(), datetime(2026, 12, 7, 9, 0))
    return zamowienie


def test_statusy_od_zlozenia_do_realizacji_z_cofnieciem():
    zamowienie = order_for(20)
    assert zamowienie.status is None
    zamowienie.place(OrderNumbering(), datetime(2026, 12, 7, 9, 0))
    assert zamowienie.status is OrderStatus.W_REALIZACJI
    zamowienie.change_status(OrderStatus.DO_ODBIORU)
    zamowienie.change_status(OrderStatus.W_REALIZACJI)  # pomyłka obsługi
    assert zamowienie.status is OrderStatus.W_REALIZACJI
    zamowienie.change_status(OrderStatus.DO_ODBIORU)
    zamowienie.change_status(OrderStatus.ZREALIZOWANO)
    assert zamowienie.status.value == "Zrealizowano"


def test_niedozwolone_zmiany_statusu_odrzucone():
    with pytest.raises(ValueError, match="tylko złożone"):
        order_for(20).change_status(OrderStatus.DO_ODBIORU)
    zamowienie = placed_order()
    with pytest.raises(ValueError, match="„W realizacji” na „Zrealizowano”"):
        zamowienie.change_status(OrderStatus.ZREALIZOWANO)  # przeskok
    zamowienie.change_status(OrderStatus.DO_ODBIORU)
    zamowienie.change_status(OrderStatus.ZREALIZOWANO)
    for nowy in OrderStatus:
        with pytest.raises(ValueError):
            zamowienie.change_status(nowy)  # zrealizowane jest końcowe
    assert zamowienie.status is OrderStatus.ZREALIZOWANO


def test_zmiana_statusu_powiadamia_obserwatorow():
    class Notes(OrderObserver):
        def __init__(self):
            self.statusy = []

        def update(self, zamowienie, zdarzenie):
            self.statusy.append((zdarzenie, zamowienie.status))

    notatki = Notes()
    zamowienie = placed_order()
    zamowienie.add_observer(notatki)
    zamowienie.change_status(OrderStatus.DO_ODBIORU)
    with pytest.raises(ValueError):
        zamowienie.change_status(OrderStatus.DO_ODBIORU)  # odrzucona - bez powiadomienia
    assert notatki.statusy == [(OrderEvent.ZMIENIONO_STATUS, OrderStatus.DO_ODBIORU)]
