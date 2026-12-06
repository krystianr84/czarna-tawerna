"""Obserwatorzy zamówień (rola 4 - Szyper).

Kambuz (kuchnia i tablica zamówień), Dziennik pokładowy (historia)
i Statystyki.

Każdy obserwator dziedziczy po OrderObserver; zamówienie nie zna
tych klas. Nowego obserwatora dodaje się bez zmian w Order.
"""

from .dziennik import Logbook
from .kambuz import Galley
from .rekord import order_record
from .statystyki import SalesStats

__all__ = ["Galley", "Logbook", "SalesStats", "order_record"]
