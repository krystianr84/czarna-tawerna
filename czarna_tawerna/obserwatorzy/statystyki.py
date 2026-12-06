"""Statystyki sprzedaży liczone ze złożonych zamówień."""

from __future__ import annotations

import threading
from collections import Counter
from collections.abc import Iterable
from typing import Any

from ..zamowienia import Order, OrderEvent, OrderObserver
from .rekord import order_record


class SalesStats(OrderObserver):
    """Liczba zamówień, utarg, rabaty, najczęściej zamawiane pozycje."""

    def __init__(self) -> None:
        self.liczba_zamowien = 0
        self.utarg = 0  # suma kwot do zapłaty, w groszach
        self.rabaty = 0
        self.pozycje: Counter[str] = Counter()  # nazwa -> sztuk
        self.dodatki: Counter[str] = Counter()
        self._blokada = threading.Lock()

    @classmethod
    def from_records(cls, rekordy: Iterable[dict[str, Any]]) -> SalesStats:
        """Statystyki odtworzone z historii zamówień."""
        statystyki = cls()
        for rekord in rekordy:
            statystyki.add_record(rekord)
        return statystyki

    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        if zdarzenie is OrderEvent.ZLOZONO:
            self.add_record(order_record(zamowienie))

    def add_record(self, rekord: dict[str, Any]) -> None:
        with self._blokada:
            self.liczba_zamowien += 1
            self.utarg += rekord["do_zaplaty"]
            self.rabaty += sum(r["kwota"] for r in rekord["rabaty"])
            for pozycja in rekord["pozycje"]:
                self.pozycje[pozycja["nazwa"]] += pozycja["ilosc"]
                for dodatek in pozycja["dodatki"]:
                    self.dodatki[dodatek["nazwa"]] += dodatek["sztuk"] * pozycja["ilosc"]

    def average_order(self) -> int:
        """Średnia kwota do zapłaty w groszach (0 bez zamówień)."""
        return self.utarg // self.liczba_zamowien if self.liczba_zamowien else 0

    def top_items(self, ile: int = 5) -> list[tuple[str, int]]:
        return self.pozycje.most_common(ile)

    def top_add_ons(self, ile: int = 5) -> list[tuple[str, int]]:
        return self.dodatki.most_common(ile)
