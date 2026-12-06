"""Tablica zamówień (/tablica) - ekran przy kasie dla klientów.

Pokazuje tylko numery zamówień w dwóch kolumnach: „W realizacji”
i „Do odbioru”. Bez hasła (nic tu nie można zmienić) i bez linku
w kiosku; status zmienia obsługa w Kambuzie, zamówienia zrealizowane
znikają. Dane czyta z Kambuza - tej samej listy, którą widzi kuchnia.
"""

import streamlit as st

from app_pages.wspolne import resources
from czarna_tawerna.zamowienia import OrderStatus

ODSWIEZANIE = "5s"

# (status, nagłówek kolumny, napis przy pustej kolumnie, kolor numerów)
KOLUMNY = [
    (OrderStatus.W_REALIZACJI, "🍳 W realizacji", "Kambuz czeka na zamówienia", "#b45309"),
    (OrderStatus.DO_ODBIORU, "🔔 Do odbioru", "Na razie nic do odbioru", "#15803d"),
]

st.html("""<style>
.numer-zamowienia { font-size: 3.2rem; font-weight: 700; line-height: 1.25;
                    font-variant-numeric: tabular-nums; }
.pusta-kolumna { font-size: 1.4rem; color: #6b7280; }
</style>""")


@st.fragment(run_every=ODSWIEZANIE)
def board() -> None:
    kambuz = resources().kambuz
    for kolumna, (status, naglowek, pusto, kolor) in zip(st.columns(2, gap="large"), KOLUMNY):
        with kolumna, st.container(border=True):
            st.header(naglowek, divider="gray")
            numery = [z.numer for z in kambuz.with_status(status)]
            if not numery:
                st.html(f'<div class="pusta-kolumna">{pusto}</div>')
            for numer in numery:
                st.html(f'<div class="numer-zamowienia" style="color:{kolor}">{numer}</div>')


st.title("🏴‍☠️ Czarna Tawerna - zamówienia")
board()
