"""Interfejs Streamlit Czarnej Tawerny - punkt wejścia.

Dwie strony bez widocznego menu nawigacji:
- kiosk dla klienta (adres główny) - app_pages/kiosk.py,
- strona obsługi z hasłem (adres /obsluga) - app_pages/obsluga.py.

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
    ],
    position="hidden",  # kiosk bez linku do obsługi - adres zna tylko obsługa
)
strona.run()
