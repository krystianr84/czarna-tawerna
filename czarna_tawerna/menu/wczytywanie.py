"""Wczytywanie menu z pliku JSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..pieniadze import pln
from .fabryka import MenuItemFactory
from .model import AddOn, Category, Menu


def _item_data(pozycja: dict[str, Any], kategoria: dict[str, Any]) -> dict[str, Any]:
    """Dane pozycji; bez własnej grupy dodatków - grupa kategorii."""
    return {"dodatki": kategoria.get("dodatki"), **pozycja}


def load_menu(sciezka: Path, fabryka: MenuItemFactory | None = None) -> Menu:
    fabryka = fabryka or MenuItemFactory()
    dane = json.loads(Path(sciezka).read_text(encoding="utf-8"))
    kategorie = [
        Category(id=kat["id"], nazwa=kat["nazwa"],
                 pozycje=[fabryka.create(_item_data(p, kat), kat["id"])
                          for p in kat["pozycje"]])
        for kat in dane["kategorie"]
    ]
    dodatki = [AddOn(id=d["id"], nazwa=d["nazwa"], cena=pln(d["cena"]),
                     grupy=frozenset(d["grupy"]))
               for d in dane.get("dodatki", [])]
    return Menu(kategorie=kategorie, dodatki=dodatki)
