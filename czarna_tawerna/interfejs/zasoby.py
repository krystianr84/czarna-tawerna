"""Zasoby wspólne dla wszystkich kiosków.

Menu, rabaty, numeracja zamówień i obserwatorzy.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..menu import Menu, load_menu
from ..obserwatorzy import Galley, Logbook, SalesStats
from ..zamowienia import DiscountCatalog, OrderNumbering, OrderObserver, load_discounts


@dataclass
class SharedResources:
    menu: Menu
    rabaty: DiscountCatalog
    numeracja: OrderNumbering
    kambuz: Galley
    dziennik: Logbook
    statystyki: SalesStats

    def observers(self) -> list[OrderObserver]:
        """Obserwatorzy podpinani do każdego nowego zamówienia."""
        return [self.kambuz, self.dziennik, self.statystyki]


def open_tavern(katalog_danych: Path, katalog_historii: Path) -> SharedResources:
    """Wczytuje menu i rabaty, a statystyki i numerację - z historii."""
    katalog_danych = Path(katalog_danych)
    dziennik = Logbook(katalog_historii)
    return SharedResources(
        menu=load_menu(katalog_danych / "menu.json"),
        rabaty=load_discounts(katalog_danych / "rabaty.json"),
        numeracja=OrderNumbering(dziennik.last_sequence()),
        kambuz=Galley(),
        dziennik=dziennik,
        statystyki=SalesStats.from_records(dziennik.records()),
    )
