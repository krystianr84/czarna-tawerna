"""Kambuz - ekran kuchni z zamówieniami do przygotowania."""

from __future__ import annotations

from ..zamowienia import Order, OrderEvent, OrderObserver


class Galley(OrderObserver):
    """Zbiera złożone zamówienia, od najstarszego."""

    def __init__(self) -> None:
        self._zamowienia: list[Order] = []

    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        # kuchnię interesują tylko złożone zamówienia
        if zdarzenie is OrderEvent.ZLOZONO:
            self._zamowienia.append(zamowienie)

    def to_prepare(self) -> list[Order]:
        return list(self._zamowienia)
