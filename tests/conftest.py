from pathlib import Path

import pytest

from czarna_tawerna.interfejs import SharedResources, Tavern, open_tavern
from czarna_tawerna.menu import Menu, load_menu

KATALOG_DANYCH = Path(__file__).parent.parent / "dane"


@pytest.fixture
def menu() -> Menu:
    return load_menu(KATALOG_DANYCH / "menu.json")


@pytest.fixture
def zasoby(tmp_path) -> SharedResources:
    # historia w katalogu tymczasowym, nie w dane/historia (N12)
    return open_tavern(KATALOG_DANYCH, tmp_path)


@pytest.fixture
def tawerna(zasoby) -> Tavern:
    return Tavern(zasoby)
