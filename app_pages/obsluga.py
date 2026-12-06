"""Strona obsługi (/obsluga): Kambuz ze statusami, Statystyki i twórcy.

Wejście tylko po podaniu wspólnego hasła obsługi; w st.secrets jest
jego skrót (sekcja [obsluga], klucz haslo). Kiosk nie ma linku do
tej strony - pracownik wpisuje adres sam.
"""

import streamlit as st

from app_pages.wspolne import KATALOG_PROJEKTU, KATALOG_ZDJEC, resources
from czarna_tawerna.interfejs.haslo import check_password
from czarna_tawerna.pieniadze import format_pln
from czarna_tawerna.zamowienia import Order, OrderStatus

LOGO_OKRAGLE = KATALOG_ZDJEC / "Czrna_tawerna_logo2.jpg"  # „O twórcach”
OBRAZEK_ZALOGI = KATALOG_ZDJEC / "crew.png"  # na dole zakładki „O twórcach”
SZEROKOSC_KAFELKA = 310  # px
ODSWIEZANIE = "10s"  # Kambuz i Statystyki same pokazują nowe zamówienia

# wygląd statusu w Kambuzie: (kolor st.badge, ikona)
WYGLAD_STATUSU = {
    OrderStatus.W_REALIZACJI: ("orange", ":material/skillet:"),
    OrderStatus.DO_ODBIORU: ("green", ":material/notifications_active:"),
}
# przyciski przy zamówieniu: (napis, nowy status, rodzaj przycisku);
# dozwolone przejścia i tak sprawdza Order.change_status()
PRZYCISKI_STATUSU = {
    OrderStatus.W_REALIZACJI: [("Do odbioru", OrderStatus.DO_ODBIORU, "primary")],
    OrderStatus.DO_ODBIORU: [("Zrealizowano", OrderStatus.ZREALIZOWANO, "primary"),
                             ("Cofnij do realizacji", OrderStatus.W_REALIZACJI, "secondary")],
}

# zakładka „O twórcach”: (imię i nazwisko, piracka rola, obszar);
# bez numerów albumów
ZALOGA = [
    ("Krystian Rutkowski", "Szyper", "kierownik projektu, interfejs kiosku i integracja"),
    ("Katarzyna Pater", "Kwatermistrz", "koszyk, rabaty i zamówienia"),
    ("Dariusz Lorenz", "Kuk", "dodatki do produktów, diagram klas"),
    ("Wiktor Purgał", "Nawigator", "menu, dodatki i rabaty w plikach danych"),
]


def stored_password_hash() -> str | None:
    """Skrót hasła obsługi z st.secrets (None, gdy go nie ustawiono)."""
    try:
        return st.secrets["obsluga"]["haslo"]
    except (FileNotFoundError, KeyError):
        return None


def login_form(zapisany: str) -> None:
    with st.container(width=420):
        st.subheader("Wejście dla obsługi")
        with st.form("logowanie"):
            haslo = st.text_input("Hasło obsługi", type="password")
            wejdz = st.form_submit_button("Wejdź", type="primary", width="stretch")
        if wejdz:
            if check_password(haslo, zapisany):
                st.session_state.obsluga_zalogowana = True
                st.rerun()
            st.error("Błędne hasło.", icon=":material/lock:")


@st.fragment(run_every=ODSWIEZANIE)
def galley_view() -> None:
    zamowienia = resources().kambuz.active()
    st.subheader("Kambuz - zamówienia w realizacji i do odbioru")
    if not zamowienia:
        st.info("Kuchnia czeka na pierwsze zamówienie.", icon=":material/skillet:")
    with st.container(horizontal=True):
        for zamowienie in zamowienia:
            with st.container(border=True, width=SZEROKOSC_KAFELKA):
                order_tile(zamowienie)


def order_tile(zamowienie: Order) -> None:
    """Kafelek zamówienia: status, pozycje, przyciski statusu."""
    st.markdown(f"**{zamowienie.numer}** · {zamowienie.data_zlozenia:%H:%M}")
    kolor, ikona = WYGLAD_STATUSU[zamowienie.status]
    st.badge(zamowienie.status.value, color=kolor, icon=ikona)
    for wpis in zamowienie.pozycje:
        st.markdown(f"- {wpis.ilosc} × {wpis.produkt.description()}")
    for napis, nowy, rodzaj in PRZYCISKI_STATUSU[zamowienie.status]:
        st.button(napis, key=f"{zamowienie.numer}-{nowy.name}", type=rodzaj,
                  width="stretch", on_click=change_status, args=(zamowienie.numer, nowy))


def change_status(numer: str, nowy: OrderStatus) -> None:
    """Zmiana statusu przyciskiem; ktoś mógł ją już zrobić."""
    try:
        resources().kambuz.change_status(numer, nowy)
    except (KeyError, ValueError):
        st.toast(f"Status zamówienia {numer} zmienił się w międzyczasie - "
                 "Kambuz pokazuje aktualny stan.", icon=":material/info:")


@st.fragment(run_every=ODSWIEZANIE)
def stats_view() -> None:
    zasoby = resources()
    statystyki = zasoby.statystyki
    st.subheader("Statystyki sprzedaży")
    st.caption("Wszystkie zamówienia z dziennika pokładowego "
               f"(`{zasoby.dziennik.plik.relative_to(KATALOG_PROJEKTU).as_posix()}`).")
    with st.container(horizontal=True):
        st.metric("Zamówienia", statystyki.liczba_zamowien, border=True)
        st.metric("Utarg", format_pln(statystyki.utarg), border=True)
        st.metric("Średnie zamówienie", format_pln(statystyki.average_order()), border=True)
        st.metric("Udzielone rabaty", format_pln(statystyki.rabaty), border=True)
    kolumna_pozycje, kolumna_dodatki = st.columns(2)
    with kolumna_pozycje:
        st.markdown("**Najczęściej zamawiane pozycje**")
        for nazwa, sztuk in statystyki.top_items() or [("brak zamówień", 0)]:
            st.markdown(f"- {nazwa}: {sztuk} szt.")
    with kolumna_dodatki:
        st.markdown("**Najczęściej wybierane łupy**")
        for nazwa, sztuk in statystyki.top_add_ons() or [("brak dodatków", 0)]:
            st.markdown(f"- {nazwa}: {sztuk} szt.")


def about_view() -> None:
    with st.container(horizontal=True, vertical_alignment="center", gap="large"):
        st.image(LOGO_OKRAGLE, width=300, alt="Logo Czarnej Tawerny")
        with st.container():
            st.subheader("Załoga Czarnej Tawerny")
            st.write("Kiosk zamówień pirackiej tawerny-kawiarni to projekt semestralny "
                     "z przedmiotu **Programowanie obiektowe II** - Akademia "
                     "Humanistyczno-Ekonomiczna w Łodzi, Informatyka, rok akademicki "
                     "2026/2027.")
            st.caption("Logo, grafiki produktów i obrazek załogi wygenerowano modelem AI "
                       "Nano Banana (Google Gemini).")
    for kolumna, (imie, rola_piracka, obszar) in zip(st.columns(len(ZALOGA)), ZALOGA):
        with kolumna.container(border=True, height="stretch"):
            st.markdown(f"**{imie}**")
            st.markdown(f"🏴‍☠️ {rola_piracka}")
            st.caption(obszar)
    with st.container(horizontal_alignment="center"):
        st.image(OBRAZEK_ZALOGI, width=560, alt="Załoga dziękuje za uwagę")


with st.container(horizontal=True, vertical_alignment="center"):
    st.title("🏴‍☠️ Obsługa Czarnej Tawerny", width="stretch")
    st.page_link("app_pages/kiosk.py", label="Wróć do kiosku", icon=":material/storefront:")

zapisany = stored_password_hash()
if zapisany is None:
    st.info("Hasło obsługi nie jest ustawione. Utwórz jego skrót poleceniem "
            "`python -m czarna_tawerna.interfejs.haslo` i wpisz go do "
            "`.streamlit/secrets.toml` (wzór: `.streamlit/secrets.toml.example`) "
            "albo w Streamlit Cloud: Settings → Secrets.", icon=":material/key:")
elif not st.session_state.get("obsluga_zalogowana"):
    login_form(zapisany)
else:
    if st.button("Wyloguj", icon=":material/logout:"):
        st.session_state.obsluga_zalogowana = False
        st.rerun()
    zakladka_kambuz, zakladka_statystyki, zakladka_tworcy = st.tabs(
        ["Kambuz", "Statystyki", "O twórcach"])
    with zakladka_kambuz:
        galley_view()
    with zakladka_statystyki:
        stats_view()
    with zakladka_tworcy:
        about_view()
