"""Interfejs Streamlit Czarnej Tawerny - punkt wejścia.

Trzy strony bez widocznego menu nawigacji:
- kiosk dla klienta (adres główny) - app_pages/kiosk.py,
- strona obsługi z hasłem (adres /obsluga) - app_pages/obsluga.py,
- tablica zamówień przy kasie (adres /tablica) - app_pages/tablica.py.

Uruchomienie:  streamlit run app.py
"""

import streamlit as st

st.set_page_config(page_title="Czarna Tawerna", page_icon="🏴‍☠️", layout="wide")

strona = st.navigation(
    [
        st.Page("app_pages/kiosk.py", title="Kiosk", icon=":material/storefront:",
                default=True),
        st.Page("app_pages/obsluga.py", title="Obsługa", icon=":material/lock:",
                url_path="obsluga"),
        st.Page("app_pages/tablica.py", title="Tablica zamówień", icon=":material/tv:",
                url_path="tablica"),
    ],
    position="hidden",  # kiosk bez linków - adresy obsługi i tablicy zna obsługa
)
strona.run()
