"""Elementy wspólne stron: ścieżki, zasoby kiosków, sesja klienta."""

from pathlib import Path

import streamlit as st

from czarna_tawerna.interfejs import SharedResources, Tavern, open_tavern

KATALOG_PROJEKTU = Path(__file__).parent.parent
KATALOG_DANYCH = KATALOG_PROJEKTU / "dane"
KATALOG_HISTORII = KATALOG_DANYCH / "historia"  # poza gitem i ZIP-em
KATALOG_ZDJEC = KATALOG_DANYCH / "zdjecia"


def data_version() -> float:
    """Czas ostatniej zmiany plików danych i logiki.

    Po wdrożeniu nowej wersji (np. zmiana dodatków w menu.json) zasoby
    wczytują się od nowa, bez ręcznego restartu serwera.
    """
    pliki = [*KATALOG_DANYCH.glob("*.json"),
             *(KATALOG_PROJEKTU / "czarna_tawerna").rglob("*.py")]
    return max(plik.stat().st_mtime for plik in pliki)


@st.cache_resource(max_entries=1)
def shared_resources(wersja: float) -> SharedResources:
    """Menu, rabaty, numeracja i obserwatorzy - wspólne dla kiosków."""
    return open_tavern(KATALOG_DANYCH, KATALOG_HISTORII)


def resources() -> SharedResources:
    """Zasoby w bieżącej wersji danych i logiki."""
    return shared_resources(data_version())


def kiosk_session() -> Tavern:
    """Tawerna klienta w sesji - zamówienie przetrwa przeładowania.

    Nowa wersja danych lub logiki - nowa tawerna (koszyk przepada).
    """
    zasoby = resources()
    if getattr(st.session_state.get("tawerna"), "zasoby", None) is not zasoby:
        st.session_state.tawerna = Tavern(zasoby)
    return st.session_state.tawerna
