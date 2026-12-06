"""Kiosk dla klienta: menu, dodatki, koszyk z rabatami, zamówienie."""

from pathlib import Path

import streamlit as st

from app_pages.wspolne import KATALOG_ZDJEC, kiosk_session
from czarna_tawerna.menu import MenuItem
from czarna_tawerna.personalizacja import MAX_SZTUK_DODATKU
from czarna_tawerna.pieniadze import format_pln

LOGO = KATALOG_ZDJEC / "Czrna_tawerna_logo1.jpg"  # baner tawerny na górze kiosku
SZEROKOSC_KAFELKA = 310  # px; kafelki zawijają się do kolejnych rzędów


def photo_path(id_pozycji: str) -> Path:
    """Zdjęcie poglądowe pozycji albo grafika zastępcza, gdy go brak."""
    zdjecie = KATALOG_ZDJEC / f"{id_pozycji}.jpg"
    return zdjecie if zdjecie.exists() else KATALOG_ZDJEC / "brak.jpg"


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


tawerna = kiosk_session()
if komunikat := st.session_state.pop("komunikat", None):
    st.toast(komunikat, icon=":material/check_circle:")

with st.container(horizontal_alignment="center"):
    st.image(LOGO, width=720, alt="Czarna Tawerna - kawiarnia")
st.caption('<span style="font-size: 250%">'
           "Wybierz pozycję z menu, dobierz łupy i dodaj ją do koszyka.</span>",
           unsafe_allow_html=True, text_alignment="center")
# --- menu -------------------------------------------------------------
zakladki = st.tabs([k.nazwa for k in tawerna.menu.kategorie])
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
