"""Wzorzec Decorator: dodatki „owijają” produkt.

Każda warstwa AddOnDecorator dokłada jedną sztukę dodatku: dolicza
jego cenę i dopisuje go do listy dodatków. Dodatek wybrany kilka
razy to kilka warstw z tym samym dodatkiem.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping

from ..menu import AddOn, MenuItem

MAX_SZTUK_DODATKU = 5


class Product(ABC):
    """Produkt w koszyku: pozycja z menu i wybrane dodatki.

    Koszyk, zamówienie i rabaty znają tylko ten interfejs, więc nowe
    rodzaje warstw (np. rozmiar napoju) nie wymagają w nich zmian.
    """

    @property
    @abstractmethod
    def item(self) -> MenuItem:
        """Pozycja z menu, od której zaczęto komponowanie."""

    @abstractmethod
    def price(self) -> int:
        """Cena jednej sztuki w groszach razem z dodatkami."""

    @abstractmethod
    def add_ons(self) -> list[AddOn]:
        """Dodatki w kolejności dokładania (z powtórzeniami)."""

    def add_on_counts(self) -> dict[AddOn, int]:
        """Liczba sztuk każdego dodatku, w kolejności dokładania."""
        sztuki: dict[AddOn, int] = {}
        for dodatek in self.add_ons():
            sztuki[dodatek] = sztuki.get(dodatek, 0) + 1
        return sztuki

    def description(self) -> str:
        """Np. „Latte Bosmana + 2× Shot espresso, Syrop smakowy”."""
        dodatki = [d.nazwa if n == 1 else f"{n}× {d.nazwa}"
                   for d, n in self.add_on_counts().items()]
        if not dodatki:
            return self.item.nazwa
        return f"{self.item.nazwa} + {', '.join(dodatki)}"


class BaseProduct(Product):
    """Sama pozycja z menu, bez dodatków."""

    def __init__(self, pozycja: MenuItem) -> None:
        self._pozycja = pozycja

    @property
    def item(self) -> MenuItem:
        return self._pozycja

    def price(self) -> int:
        return self._pozycja.price()

    def add_ons(self) -> list[AddOn]:
        return []


class AddOnDecorator(Product):
    """Dekorator - owija produkt i dokłada jedną sztukę dodatku."""

    def __init__(self, produkt: Product, dodatek: AddOn) -> None:
        if dodatek.grupa != produkt.item.grupa_dodatkow:
            raise ValueError(f"{dodatek.nazwa} nie pasuje do: {produkt.item.nazwa}")
        if produkt.add_on_counts().get(dodatek, 0) >= MAX_SZTUK_DODATKU:
            raise ValueError(f"{dodatek.nazwa}: najwyżej {MAX_SZTUK_DODATKU} sztuk")
        self._produkt = produkt
        self._dodatek = dodatek

    @property
    def item(self) -> MenuItem:
        return self._produkt.item

    def price(self) -> int:
        return self._produkt.price() + self._dodatek.cena

    def add_ons(self) -> list[AddOn]:
        return self._produkt.add_ons() + [self._dodatek]


def compose(pozycja: MenuItem, dodatki: Mapping[AddOn, int] | None = None) -> Product:
    """Produkt bazowy owinięty dekoratorem dla każdej sztuki dodatku."""
    produkt: Product = BaseProduct(pozycja)
    for dodatek, sztuki in (dodatki or {}).items():
        for _ in range(sztuki):
            produkt = AddOnDecorator(produkt, dodatek)
    return produkt
