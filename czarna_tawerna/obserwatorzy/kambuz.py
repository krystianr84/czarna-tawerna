"""Kambuz - ekran kuchni z zamówieniami w realizacji i do odbioru."""

from __future__ import annotations

import threading

from ..zamowienia import Order, OrderEvent, OrderObserver, OrderStatus


class Galley(OrderObserver):
    """Zbiera złożone zamówienia (od najstarszego) do ich realizacji.

    Z tej samej listy korzysta tablica zamówień przy kasie. Lista jest
    tylko w pamięci - po ponownym uruchomieniu aplikacji jest pusta.
    """

    def __init__(self) -> None:
        self._zamowienia: list[Order] = []
        # kioski, strona obsługi i tablica działają w osobnych wątkach
        self._blokada = threading.Lock()

    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        with self._blokada:
            if zdarzenie is OrderEvent.ZLOZONO:
                self._zamowienia.append(zamowienie)
            elif (zdarzenie is OrderEvent.ZMIENIONO_STATUS
                  and zamowienie.status is OrderStatus.ZREALIZOWANO
                  and zamowienie in self._zamowienia):
                self._zamowienia.remove(zamowienie)

    def active(self) -> list[Order]:
        """Zamówienia w realizacji i do odbioru, od najstarszego."""
        with self._blokada:
            return list(self._zamowienia)

    def with_status(self, status: OrderStatus) -> list[Order]:
        """Zamówienia z danym statusem - kolumna tablicy zamówień."""
        return [z for z in self.active() if z.status is status]

    def change_status(self, numer: str, nowy: OrderStatus) -> Order:
        """Zmienia status zamówienia o podanym numerze.

        Zrealizowane zamówienie usuwa update() po zdarzeniu
        ZMIENIONO_STATUS, które wysyła samo zamówienie.
        """
        for zamowienie in self.active():
            if zamowienie.numer == numer:
                zamowienie.change_status(nowy)
                return zamowienie
        raise KeyError(f"W kambuzie nie ma zamówienia {numer}")
