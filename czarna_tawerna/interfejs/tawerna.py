"""Stan jednej sesji kiosku: bieżące zamówienie klienta."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime

from ..menu import Menu
from ..personalizacja import Product, compose
from ..zamowienia import CartItem, Order
from .zasoby import SharedResources


class Tavern:
    def __init__(self, zasoby: SharedResources) -> None:
        self.zasoby = zasoby
        self.zamowienie = self._new_order()

    @property
    def menu(self) -> Menu:
        return self.zasoby.menu

    def _new_order(self) -> Order:
        zamowienie = Order(self.zasoby.rabaty.rabat_za_kwote)
        for obserwator in self.zasoby.observers():
            zamowienie.add_observer(obserwator)
        return zamowienie

    def make_product(self, id_pozycji: str,
                     dodatki: Mapping[str, int] | None = None) -> Product:
        """Produkt z wyboru klienta: id dodatku -> liczba sztuk."""
        wybrane = {self.menu.add_on(i): n for i, n in (dodatki or {}).items() if n}
        return compose(self.menu.item(id_pozycji), wybrane)

    def add_to_cart(self, id_pozycji: str, ilosc: int = 1,
                    dodatki: Mapping[str, int] | None = None) -> CartItem:
        return self.zamowienie.add(self.make_product(id_pozycji, dodatki), ilosc)

    def remove_from_cart(self, wpis: CartItem) -> None:
        self.zamowienie.remove(wpis)

    def apply_code(self, kod: str) -> None:
        """Błędny kod zgłasza ValueError i nie zmienia zamówienia."""
        self.zamowienie.set_code(self.zasoby.rabaty.code(kod))

    def remove_code(self) -> None:
        self.zamowienie.remove_code()

    def place_order(self, chwila: datetime | None = None) -> Order:
        """Składa bieżące zamówienie i zaczyna nowe, puste."""
        chwila = chwila or datetime.now().replace(microsecond=0)
        zlozone = self.zamowienie
        zlozone.place(self.zasoby.numeracja, chwila)
        self.zamowienie = self._new_order()
        return zlozone
