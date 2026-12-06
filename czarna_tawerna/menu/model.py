"""Klasy opisujące menu tawerny."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass(frozen=True)
class MenuItem(ABC):
    """Pojedyncza pozycja w karcie.

    Klasa abstrakcyjna - konkretne są Drink i Dish.
    """

    id: str
    nazwa: str
    opis: str
    cena: int  # w groszach
    kategoria_id: str
    oznaczenia: frozenset[str] = frozenset()
    # grupa dodatków, np. „kawy”; None - pozycja bez dodatków
    grupa_dodatkow: str | None = None

    @abstractmethod
    def kind(self) -> str:
        """Rodzaj pozycji do wyświetlenia klientowi, np. „napój”."""

    def price(self) -> int:
        """Cena pozycji w groszach."""
        return self.cena


@dataclass(frozen=True)
class Drink(MenuItem):
    def kind(self) -> str:
        return "napój"


@dataclass(frozen=True)
class Dish(MenuItem):
    def kind(self) -> str:
        return "danie"


@dataclass(frozen=True)
class AddOn:
    """Dodatek („łup”) dokładany do pozycji z pasującej grupy.

    Jeden dodatek może pasować do kilku grup (np. syrop smakowy).
    Niezmienny, więc może być kluczem słownika (liczba sztuk).
    """

    id: str
    nazwa: str
    cena: int  # w groszach
    grupy: frozenset[str]

    def fits(self, pozycja: MenuItem) -> bool:
        return pozycja.grupa_dodatkow in self.grupy


@dataclass
class Category:
    id: str
    nazwa: str
    pozycje: list[MenuItem] = field(default_factory=list)


@dataclass
class Menu:
    kategorie: list[Category] = field(default_factory=list)
    dodatki: list[AddOn] = field(default_factory=list)

    def all_items(self) -> list[MenuItem]:
        return [p for k in self.kategorie for p in k.pozycje]

    def item(self, id_pozycji: str) -> MenuItem:
        for p in self.all_items():
            if p.id == id_pozycji:
                return p
        raise KeyError(f"Brak pozycji o id {id_pozycji!r}")

    def add_on(self, id_dodatku: str) -> AddOn:
        for d in self.dodatki:
            if d.id == id_dodatku:
                return d
        raise KeyError(f"Brak dodatku o id {id_dodatku!r}")

    def add_ons_for(self, pozycja: MenuItem) -> list[AddOn]:
        """Dodatki z grupy pozycji (pusta lista, gdy ich nie ma)."""
        return [d for d in self.dodatki if d.fits(pozycja)]
