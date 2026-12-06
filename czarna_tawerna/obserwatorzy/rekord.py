"""Złożone zamówienie jako słownik.

Jeden format dla historii (Dziennik) i statystyk.
"""

from __future__ import annotations

from typing import Any

from ..zamowienia import Order


def order_record(zamowienie: Order) -> dict[str, Any]:
    """Rekord złożonego zamówienia; kwoty w groszach."""
    if not zamowienie.is_placed():
        raise ValueError("Rekord powstaje tylko dla złożonego zamówienia")
    return {
        "numer": zamowienie.numer,
        "data": zamowienie.data_zlozenia.isoformat(timespec="seconds"),
        "pozycje": [
            {
                "id": wpis.produkt.item.id,
                "nazwa": wpis.produkt.item.nazwa,
                "opis": wpis.produkt.description(),
                "dodatki": [{"id": d.id, "nazwa": d.nazwa, "sztuk": n}
                            for d, n in wpis.produkt.add_on_counts().items()],
                "ilosc": wpis.ilosc,
                "cena": wpis.produkt.price(),
                "wartosc": wpis.value(),
            }
            for wpis in zamowienie.pozycje
        ],
        "wartosc": zamowienie.total(),
        "rabaty": [{"opis": r.opis, "kwota": r.kwota}
                   for r in zamowienie.applied_discounts()],
        "do_zaplaty": zamowienie.amount_due(),
    }
