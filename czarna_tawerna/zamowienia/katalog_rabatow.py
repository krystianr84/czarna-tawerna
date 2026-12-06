"""Rabaty z pliku JSON: fabryka z rejestrem typów i katalog kodów."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

from ..pieniadze import pln
from .rabaty import (CodeAmountDiscount, CodePercentageDiscount, DiscountStrategy,
                     ThresholdDiscount)

DiscountConstructor = Callable[[dict[str, Any]], DiscountStrategy]


def normalize_code(kod: str) -> str:
    """Kod bez spacji na brzegach, wielkimi literami: AHOJ15."""
    return kod.strip().upper()


class DiscountFactory:
    """Tworzy strategię rabatu na podstawie pola „typ”.

    Nowy rodzaj rabatu dodaje się przez register(), bez zmiany
    kodu fabryki (Open/Closed) - jak w MenuItemFactory.
    """

    def __init__(self) -> None:
        self._konstruktory: dict[str, DiscountConstructor] = {
            "prog": lambda d: ThresholdDiscount(pln(d["prog"]), d["procent"]),
            "kod_procentowy": lambda d: CodePercentageDiscount(
                normalize_code(d["kod"]), d["procent"]),
            "kod_kwotowy": lambda d: CodeAmountDiscount(
                normalize_code(d["kod"]), pln(d["kwota"])),
        }

    def register(self, typ: str, konstruktor: DiscountConstructor) -> None:
        self._konstruktory[typ] = konstruktor

    def create(self, dane: dict[str, Any]) -> DiscountStrategy:
        typ = dane.get("typ")
        try:
            konstruktor = self._konstruktory[typ]
        except KeyError:
            raise ValueError(f"Nieznany typ rabatu: {typ!r}") from None
        return konstruktor(dane)


class DiscountCatalog:
    """Rabat za kwotę i kody rabatowe dostępne w tawernie."""

    def __init__(self, rabat_za_kwote: DiscountStrategy,
                 kody: dict[str, DiscountStrategy]) -> None:
        self.rabat_za_kwote = rabat_za_kwote
        self._kody = {normalize_code(k): s for k, s in kody.items()}

    def code(self, kod: str) -> DiscountStrategy:
        """Strategia dla kodu wpisanego przez klienta."""
        try:
            return self._kody[normalize_code(kod)]
        except KeyError:
            raise ValueError(f"Nieznany kod rabatowy: {kod.strip()!r}") from None


def load_discounts(sciezka: Path, fabryka: DiscountFactory | None = None) -> DiscountCatalog:
    fabryka = fabryka or DiscountFactory()
    dane = json.loads(Path(sciezka).read_text(encoding="utf-8"))
    kody = {k["kod"]: fabryka.create(k) for k in dane.get("kody", [])}
    return DiscountCatalog(fabryka.create(dane["rabat_za_kwote"]), kody)
