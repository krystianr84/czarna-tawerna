"""Dziennik pokładowy - historia zamówień w pliku JSON Lines."""

from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

from ..zamowienia import Order, OrderEvent, OrderObserver, parse_sequence
from .rekord import order_record

NAZWA_PLIKU = "zamowienia.jsonl"


class Logbook(OrderObserver):
    """Dopisuje każde złożone zamówienie jako jeden wiersz JSON."""

    def __init__(self, katalog: Path) -> None:
        self.plik = Path(katalog) / NAZWA_PLIKU
        self._blokada = threading.Lock()

    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        if zdarzenie is OrderEvent.ZLOZONO:
            wiersz = json.dumps(order_record(zamowienie), ensure_ascii=False)
            with self._blokada:
                self.plik.parent.mkdir(parents=True, exist_ok=True)
                with self.plik.open("a", encoding="utf-8") as f:
                    f.write(wiersz + "\n")

    def records(self) -> list[dict[str, Any]]:
        """Wszystkie zapisane zamówienia, od najstarszego."""
        if not self.plik.exists():
            return []
        with self._blokada:
            wiersze = self.plik.read_text(encoding="utf-8").splitlines()
        return [json.loads(w) for w in wiersze if w.strip()]

    def last_sequence(self) -> int:
        """Ostatni kolejny numer z historii (0, gdy jest pusta)."""
        return max((parse_sequence(r["numer"]) for r in self.records()), default=0)
