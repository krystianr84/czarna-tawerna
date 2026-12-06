"""Bieżące zamówienie klienta: koszyk, rabaty i złożenie.

Wzorzec Observer: zamówienie (podmiot) powiadamia zarejestrowanych
obserwatorów o zdarzeniach. Zna ich tylko przez interfejs
OrderObserver - nie wie, jakie klasy są do niego podłączone.
Wzorzec Strategy: rabaty liczą obiekty DiscountStrategy.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from ..personalizacja import Product
from .koszyk import Cart, CartItem
from .numeracja import OrderNumbering
from .rabaty import DiscountStrategy, NoDiscount


class OrderEvent(Enum):
    DODANO_POZYCJE = "dodano pozycję"
    USUNIETO_POZYCJE = "usunięto pozycję"
    ZMIENIONO_KOD = "zmieniono kod rabatowy"
    ZLOZONO = "złożono zamówienie"
    ZMIENIONO_STATUS = "zmieniono status zamówienia"


class OrderStatus(Enum):
    """Etap realizacji złożonego zamówienia."""

    W_REALIZACJI = "W realizacji"
    DO_ODBIORU = "Do odbioru"
    ZREALIZOWANO = "Zrealizowano"


# reguła zmiany statusu zapisana jako dane: status -> dozwolone nowe
# statusy; cofnięcie z „Do odbioru” naprawia pomyłkę obsługi
DOZWOLONE_PRZEJSCIA: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.W_REALIZACJI: frozenset({OrderStatus.DO_ODBIORU}),
    OrderStatus.DO_ODBIORU: frozenset({OrderStatus.ZREALIZOWANO, OrderStatus.W_REALIZACJI}),
    OrderStatus.ZREALIZOWANO: frozenset(),
}


class OrderObserver(ABC):
    @abstractmethod
    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        """Wywoływane przez zamówienie po każdym zdarzeniu."""


@dataclass(frozen=True)
class AppliedDiscount:
    """Rabat naliczony w zamówieniu: opis i kwota w groszach."""

    opis: str
    kwota: int


class Order:
    def __init__(self, rabat_za_kwote: DiscountStrategy | None = None) -> None:
        self._koszyk = Cart()
        self._rabat_za_kwote = rabat_za_kwote or NoDiscount()
        self._kod: DiscountStrategy | None = None
        self._obserwatorzy: list[OrderObserver] = []
        self.numer: str | None = None
        self.data_zlozenia: datetime | None = None
        self.status: OrderStatus | None = None  # nadawany przy złożeniu

    # --- zawartość ----------------------------------------------------

    @property
    def pozycje(self) -> tuple[CartItem, ...]:
        """Pozycje tylko do odczytu; zmiany przez add() i remove()."""
        return tuple(self._koszyk.pozycje)

    @property
    def kod(self) -> DiscountStrategy | None:
        """Strategia kodu rabatowego (None, gdy nie podano kodu)."""
        return self._kod

    def is_empty(self) -> bool:
        return self._koszyk.is_empty()

    def is_placed(self) -> bool:
        return self.numer is not None

    def add(self, produkt: Product, ilosc: int = 1) -> CartItem:
        self._check_open()
        wpis = self._koszyk.add(produkt, ilosc)
        self._notify(OrderEvent.DODANO_POZYCJE)
        return wpis

    def remove(self, wpis: CartItem) -> None:
        self._check_open()
        self._koszyk.remove(wpis)
        self._notify(OrderEvent.USUNIETO_POZYCJE)

    def set_code(self, strategia: DiscountStrategy | None) -> None:
        """Ustawia kod rabatowy; nowy kod zastępuje poprzedni."""
        self._check_open()
        self._kod = strategia
        self._notify(OrderEvent.ZMIENIONO_KOD)

    def remove_code(self) -> None:
        self.set_code(None)

    # --- kwoty --------------------------------------------------------

    def total(self) -> int:
        """Wartość koszyka przed rabatami."""
        return self._koszyk.total()

    def applied_discounts(self) -> list[AppliedDiscount]:
        """Rabaty naliczone po kolei: najpierw za kwotę, potem kod.

        Kod liczący nie sprawdza rodzaju rabatu - każda strategia
        liczy swoją część od kwoty pomniejszonej o poprzednie rabaty.
        """
        kwota, wynik = self.total(), []
        for strategia in (self._rabat_za_kwote, self._kod or NoDiscount()):
            rabat = min(strategia.discount(kwota), kwota)  # nie poniżej 0 zł
            if rabat:
                wynik.append(AppliedDiscount(strategia.description, rabat))
            kwota -= rabat
        return wynik

    def discount(self) -> int:
        return sum(r.kwota for r in self.applied_discounts())

    def amount_due(self) -> int:
        return self.total() - self.discount()

    # --- złożenie -----------------------------------------------------

    def place(self, numeracja: OrderNumbering, chwila: datetime) -> None:
        """Nadaje numer i datę; potem zamówienia nie można zmienić."""
        self._check_open()
        if self.is_empty():
            raise ValueError("Nie można złożyć pustego zamówienia")
        self.numer = numeracja.next_number(chwila.year)
        self.data_zlozenia = chwila
        self.status = OrderStatus.W_REALIZACJI
        self._notify(OrderEvent.ZLOZONO)

    def change_status(self, nowy: OrderStatus) -> None:
        """Zmienia status złożonego zamówienia o jeden dozwolony krok.

        Nie zmienia pozycji ani kwot - tylko etap realizacji.
        """
        if self.status is None:
            raise ValueError("Status ma tylko złożone zamówienie")
        if nowy not in DOZWOLONE_PRZEJSCIA[self.status]:
            raise ValueError(f"Zamówienie {self.numer}: nie można zmienić statusu "
                             f"„{self.status.value}” na „{nowy.value}”")
        self.status = nowy
        self._notify(OrderEvent.ZMIENIONO_STATUS)

    def _check_open(self) -> None:
        if self.is_placed():
            raise ValueError(f"Zamówienie {self.numer} jest już złożone - "
                             "nie można go zmienić")

    # --- obserwatorzy -------------------------------------------------

    def add_observer(self, obserwator: OrderObserver) -> None:
        self._obserwatorzy.append(obserwator)

    def remove_observer(self, obserwator: OrderObserver) -> None:
        self._obserwatorzy.remove(obserwator)

    def _notify(self, zdarzenie: OrderEvent) -> None:
        for obserwator in list(self._obserwatorzy):
            obserwator.update(self, zdarzenie)
