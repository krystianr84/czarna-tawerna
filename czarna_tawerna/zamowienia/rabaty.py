"""Wzorzec Strategy: wymienne sposoby liczenia rabatu.

Każda strategia dostaje kwotę (w groszach) i zwraca kwotę rabatu.
Zamówienie stosuje strategie po kolei i nie sprawdza ich rodzaju,
więc nowy rabat to nowa klasa - bez zmian w istniejącym kodzie.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..pieniadze import format_pln


def _check_percent(procent: int) -> int:
    if not 0 < procent <= 100:
        raise ValueError("Procent rabatu musi być z przedziału 1-100")
    return procent


def _percent_of(kwota: int, procent: int) -> int:
    # w dół do pełnego grosza
    return kwota * procent // 100


class DiscountStrategy(ABC):
    @abstractmethod
    def discount(self, kwota: int) -> int:
        """Kwota rabatu w groszach od podanej kwoty."""

    @property
    @abstractmethod
    def description(self) -> str:
        """Krótki opis rabatu do wyświetlenia klientowi."""


class NoDiscount(DiscountStrategy):
    def discount(self, kwota: int) -> int:
        return 0

    @property
    def description(self) -> str:
        return "bez rabatu"


class ThresholdDiscount(DiscountStrategy):
    """Rabat procentowy od zamówienia o wartości co najmniej progu."""

    def __init__(self, prog: int, procent: int) -> None:
        if prog < 0:
            raise ValueError("Próg rabatu nie może być ujemny")
        self.prog = prog
        self.procent = _check_percent(procent)

    def discount(self, kwota: int) -> int:
        return _percent_of(kwota, self.procent) if kwota >= self.prog else 0

    @property
    def description(self) -> str:
        return f"Rabat za zamówienie od {format_pln(self.prog)} (−{self.procent}%)"


class CodePercentageDiscount(DiscountStrategy):
    """Kod rabatowy obniżający kwotę o procent."""

    def __init__(self, kod: str, procent: int) -> None:
        self.kod = kod
        self.procent = _check_percent(procent)

    def discount(self, kwota: int) -> int:
        return _percent_of(kwota, self.procent)

    @property
    def description(self) -> str:
        return f"Kod {self.kod} (−{self.procent}%)"


class CodeAmountDiscount(DiscountStrategy):
    """Kod rabatowy obniżający kwotę o stałą sumę."""

    def __init__(self, kod: str, kwota: int) -> None:
        if kwota <= 0:
            raise ValueError("Kwota rabatu musi być dodatnia")
        self.kod = kod
        self.kwota = kwota

    def discount(self, kwota: int) -> int:
        return self.kwota

    @property
    def description(self) -> str:
        return f"Kod {self.kod} (−{format_pln(self.kwota)})"
