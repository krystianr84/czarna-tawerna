"""Interfejs Streamlit Czarnej Tawerny - etap 3.

Menu, dodatki, koszyk z rabatami, składanie zamówienia oraz zakładki
obserwatorów: Kambuz (kuchnia) i Statystyki.

Uruchomienie:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from czarna_tawerna.interfejs import SharedResources, Tavern, open_tavern
from czarna_tawerna.menu import MenuItem
from czarna_tawerna.personalizacja import MAX_SZTUK_DODATKU
from czarna_tawerna.pieniadze import format_pln

KATALOG_DANYCH = Path(__file__).parent / "dane"
KATALOG_HISTORII = KATALOG_DANYCH / "historia"  # poza gitem i ZIP-em
KATALOG_ZDJEC = KATALOG_DANYCH / "zdjecia"
LOGO = KATALOG_ZDJEC / "Czrna_tawerna_logo1.jpg"  # baner tawerny na górze kiosku
LOGO_OKRAGLE = KATALOG_ZDJEC / "Czrna_tawerna_logo2.jpg"  # „O twórcach”
OBRAZEK_ZALOGI = KATALOG_ZDJEC / "crew.png"  # na dole zakładki „O twórcach”

# zakładka „O twórcach”: (imię i nazwisko, piracka rola, obszar);
# bez numerów albumów - kiosk widzą klienci
ZALOGA = [
    ("Krystian Rutkowski", "Szyper", "kierownik projektu, interfejs kiosku i integracja"),
    ("Katarzyna Pater", "Kwatermistrz", "koszyk, rabaty i zamówienia"),
    ("Dariusz Lorenz", "Kuk", "dodatki do produktów, diagram klas"),
    ("Wiktor Purgał", "Nawigator", "menu, dodatki i rabaty w plikach danych"),
]


def photo_path(id_pozycji: str) -> Path:
    """Zdjęcie poglądowe pozycji albo grafika zastępcza, gdy go brak."""
    zdjecie = KATALOG_ZDJEC / f"{id_pozycji}.jpg"
    return zdjecie if zdjecie.exists() else KATALOG_ZDJEC / "brak.jpg"


st.set_page_config(page_title="Czarna Tawerna", page_icon="🏴‍☠️", layout="wide")


@st.cache_resource
def shared_resources() -> SharedResources:
    """Menu, rabaty, numeracja i obserwatorzy - wspólne dla kiosków."""
    return open_tavern(KATALOG_DANYCH, KATALOG_HISTORII)


def show_message(tekst: str) -> None:
    """Komunikat pokazywany po przeładowaniu strony (st.rerun)."""
    st.session_state.komunikat = tekst
    st.session_state.pop("zlozone", None)  # nowe zamówienie - stare znika


@st.dialog("Dobierz łupy")
def add_ons_dialog(pozycja: MenuItem, ilosc: int) -> None:
    """Wybór dodatków z ceną przeliczaną po każdej zmianie."""
    st.markdown(f"**{pozycja.nazwa}** · {format_pln(pozycja.price())}")
    st.caption(f"Każdy łup możesz dodać od 0 do {MAX_SZTUK_DODATKU} razy.")
    wybor = {}
    for dodatek in tawerna.menu.add_ons_for(pozycja):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.markdown(f"{dodatek.nazwa} (+{format_pln(dodatek.cena)})", width="stretch")
            wybor[dodatek.id] = st.number_input(
                dodatek.nazwa, min_value=0, max_value=MAX_SZTUK_DODATKU, value=0,
                key=f"d_{pozycja.id}_{dodatek.id}", label_visibility="collapsed",
                width=130)
    ilosc = st.number_input("Ilość", min_value=1, max_value=20, value=ilosc,
                            key=f"di_{pozycja.id}")
    produkt = tawerna.make_product(pozycja.id, wybor)
    st.divider()
    st.markdown(produkt.description())
    st.subheader(f"{ilosc} × {format_pln(produkt.price())} = "
                 f"{format_pln(ilosc * produkt.price())}")
    if st.button("Dodaj do koszyka", type="primary", width="stretch"):
        tawerna.add_to_cart(pozycja.id, ilosc, wybor)
        for id_dodatku in wybor:  # następne otwarcie okna - bez dodatków
            del st.session_state[f"d_{pozycja.id}_{id_dodatku}"]
        show_message(f"Dodano do koszyka: {produkt.description()}")
        st.rerun()


# obiekt tawerny żyje w sesji, żeby zamówienie przetrwało przeładowania;
# zasoby (kuchnia, historia, statystyki) są wspólne dla wszystkich sesji
if "tawerna" not in st.session_state:
    st.session_state.tawerna = Tavern(shared_resources())
tawerna: Tavern = st.session_state.tawerna
zasoby = tawerna.zasoby
if komunikat := st.session_state.pop("komunikat", None):
    st.toast(komunikat, icon=":material/check_circle:")

with st.container(horizontal_alignment="center"):
    st.image(LOGO, width=720, alt="Czarna Tawerna - kawiarnia")
st.caption('<span style="font-size: 250%">'
           "Wybierz pozycję z menu, dobierz łupy i dodaj ją do koszyka.</span>",
           unsafe_allow_html=True, text_alignment="center")

# --- menu -------------------------------------------------------------
SZEROKOSC_KAFELKA = 310  # px; kafelki zawijają się do kolejnych rzędów

*zakladki, zakladka_kambuz, zakladka_statystyki, zakladka_tworcy = st.tabs(
    [k.nazwa for k in tawerna.menu.kategorie] + ["Kambuz", "Statystyki", "O twórcach"])
for zakladka, kategoria in zip(zakladki, tawerna.menu.kategorie):
    with zakladka, st.container(horizontal=True):
        for pozycja in kategoria.pozycje:
            with st.container(border=True, width=SZEROKOSC_KAFELKA, height="stretch"):
                st.image(photo_path(pozycja.id), width="stretch", alt=pozycja.nazwa)
                st.markdown(f"**{pozycja.nazwa}**")
                st.caption(f"{pozycja.opis} · {pozycja.kind()}")
                if pozycja.oznaczenia:
                    st.caption(", ".join(sorted(pozycja.oznaczenia)))
                st.space("stretch")  # cena i przycisk zawsze na dole kafelka
                st.markdown(f"### {format_pln(pozycja.price())}")
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.markdown("Ilość", width="content")
                    ilosc = st.number_input("Ilość", min_value=1, max_value=20, value=1,
                                            key=f"i_{pozycja.id}",
                                            label_visibility="collapsed")
                if st.button("Do koszyka", key=f"b_{pozycja.id}", width="stretch"):
                    if tawerna.menu.add_ons_for(pozycja):
                        add_ons_dialog(pozycja, ilosc)
                    else:
                        tawerna.add_to_cart(pozycja.id, ilosc)
                        show_message(f"Dodano do koszyka: {pozycja.nazwa}")
                        st.rerun()

# --- kambuz (obserwator) ----------------------------------------------
with zakladka_kambuz:
    st.subheader("Kambuz - zamówienia do przygotowania")
    do_przygotowania = zasoby.kambuz.to_prepare()
    if not do_przygotowania:
        st.info("Kuchnia czeka na pierwsze zamówienie.", icon=":material/skillet:")
    with st.container(horizontal=True):
        for zamowienie in do_przygotowania:
            with st.container(border=True, width=SZEROKOSC_KAFELKA):
                st.markdown(f"**{zamowienie.numer}** · "
                            f"{zamowienie.data_zlozenia:%H:%M}")
                for wpis in zamowienie.pozycje:
                    st.markdown(f"- {wpis.ilosc} × {wpis.produkt.description()}")

# --- statystyki (obserwator) ------------------------------------------
with zakladka_statystyki:
    statystyki = zasoby.statystyki
    st.subheader("Statystyki sprzedaży")
    st.caption("Wszystkie zamówienia z dziennika pokładowego "
               f"(`{zasoby.dziennik.plik.relative_to(KATALOG_DANYCH.parent)}`).")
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

# --- o twórcach -------------------------------------------------------
with zakladka_tworcy:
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

# --- koszyk -----------------------------------------------------------
with st.sidebar:
    zamowienie = tawerna.zamowienie
    if zlozone := st.session_state.get("zlozone"):
        st.success(f"Numer: **{zlozone.numer}**  \n"
                   f"{zlozone.data_zlozenia:%d.%m.%Y, godz. %H:%M}  \n"
                   f"Do zapłaty: {format_pln(zlozone.amount_due())}",
                   title="Zamówienie przyjęte!", icon=":material/sailing:")
    st.header("🧺 Koszyk")
    if zamowienie.is_empty():
        st.write("Koszyk jest pusty.")
    for i, wpis in enumerate(zamowienie.pozycje):
        st.write(f"{wpis.ilosc} × {wpis.produkt.description()} "
                 f"({format_pln(wpis.produkt.price())}) - **{format_pln(wpis.value())}**")
        if st.button("Usuń", key=f"usun_{i}", help="Usuń z koszyka"):
            tawerna.remove_from_cart(wpis)
            st.rerun()
    st.divider()

    # kod rabatowy - najwyżej jeden, łączy się z rabatem za kwotę
    with st.form("kod_rabatowy", clear_on_submit=True, border=False):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            kod = st.text_input("Kod rabatowy", placeholder="np. AHOJ15")
            zastosuj = st.form_submit_button("Zastosuj")
    if zastosuj and kod.strip():
        try:
            tawerna.apply_code(kod)
            st.session_state.blad_kodu = None
        except ValueError as blad:
            st.session_state.blad_kodu = str(blad)
        st.rerun()
    if blad_kodu := st.session_state.get("blad_kodu"):
        st.error(blad_kodu, icon=":material/error:")
    if zamowienie.kod is not None:
        with st.container(horizontal=True, vertical_alignment="center"):
            st.caption(f"Aktywny: {zamowienie.kod.description}")
            if st.button("Usuń kod", key="usun_kod"):
                tawerna.remove_code()
                st.rerun()

    st.markdown(f"Wartość koszyka: **{format_pln(zamowienie.total())}**")
    for rabat in zamowienie.applied_discounts():
        st.markdown(f"{rabat.opis}: **−{format_pln(rabat.kwota)}**")
    if zamowienie.discount():
        st.markdown(f"Rabat razem: **−{format_pln(zamowienie.discount())}**")
    st.subheader(f"Do zapłaty: {format_pln(zamowienie.amount_due())}")
    if st.button("Zamawiam", type="primary", width="stretch",
                 disabled=zamowienie.is_empty(),
                 help="Dodaj coś do koszyka" if zamowienie.is_empty() else None):
        st.session_state.zlozone = tawerna.place_order()
        st.session_state.blad_kodu = None
        st.rerun()
