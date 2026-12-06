"""Numery zamówień CT-RRRR-NNNN z licznikiem, który się nie zeruje."""

from __future__ import annotations

import threading

PREFIKS = "CT"


def parse_sequence(numer: str) -> int:
    """Kolejny numer z pełnego numeru: „CT-2026-0042” -> 42."""
    return int(numer.rsplit("-", 1)[1])


class OrderNumbering:
    """Nadaje kolejne numery; wspólna dla kiosków (wątków)."""

    def __init__(self, ostatni: int = 0) -> None:
        self._ostatni = ostatni
        self._blokada = threading.Lock()

    def next_number(self, rok: int) -> str:
        with self._blokada:
            self._ostatni += 1
            return f"{PREFIKS}-{rok}-{self._ostatni:04d}"
