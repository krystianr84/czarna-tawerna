"""Zrzuty do rozdziału 3: dodatki, rabaty, zamówienie, obserwatorzy, tablica.

Wymaga działającej aplikacji (port 8599), pustej historii zamówień
i hasła obsługi w .streamlit/secrets.toml.

Uruchomienie:
    python sprawozdanie/narzedzia/zrzuty_etap3.py KATALOG_WYJSCIA HASLO
"""
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

URL = "http://localhost:8599"
WYJSCIE = Path(sys.argv[1])
HASLO = sys.argv[2]


def crop_bottom(plik, margines=40):
    """Obcina pusty, biały dół zrzutu (strona obsługi jest krótka)."""
    obraz = Image.open(plik).convert("RGB")
    ramka = ImageChops.difference(obraz, Image.new("RGB", obraz.size, "white")).getbbox()
    if ramka:
        obraz.crop((0, 0, obraz.width, min(obraz.height, ramka[3] + margines))).save(plik)


def kafelek(page, zakladka, pozycja):
    page.get_by_role("tab", name=zakladka).click()
    panel = page.get_by_role("tabpanel").filter(visible=True)
    return panel.locator("[data-testid='stVerticalBlock']").filter(has_text=pozycja).last


def wybierz(page, zakladka, pozycja, dodatki, ilosc=1, zrzut=None):
    """Otwiera okno „Dobierz łupy”, ustawia dodatki i ilość, dodaje do koszyka."""
    kafelek(page, zakladka, pozycja).get_by_role("button", name="Do koszyka").click()
    okno = page.get_by_role("dialog")
    okno.wait_for()
    for nazwa, sztuk in dodatki.items():
        pole = okno.get_by_label(nazwa, exact=True)
        pole.fill(str(sztuk))
        pole.press("Tab")
        page.wait_for_timeout(700)
    if ilosc != 1:
        pole = okno.get_by_label("Ilość")
        pole.fill(str(ilosc))
        pole.press("Tab")
        page.wait_for_timeout(700)
    okno.get_by_text("Każdy łup").click()  # zdejmuje fokus z pól liczbowych
    page.wait_for_timeout(800)
    if zrzut:
        page.mouse.move(5, 5)
        okno.screenshot(path=WYJSCIE / zrzut)
    okno.get_by_role("button", name="Dodaj do koszyka").click()
    page.wait_for_timeout(1500)


def kod(page, tekst):
    pasek = page.get_by_test_id("stSidebar")
    pasek.get_by_label("Kod rabatowy").fill(tekst)
    pasek.get_by_role("button", name="Zastosuj").click()
    page.wait_for_timeout(1500)


def cart_shot(page, plik):
    """Panel koszyka od góry do przycisku „Zamawiam”."""
    page.mouse.move(700, 5)
    pasek = page.get_by_test_id("stSidebar").bounding_box()
    przycisk = page.get_by_test_id("stSidebar").get_by_role("button", name="Zamawiam")
    dol = przycisk.bounding_box()
    page.screenshot(path=WYJSCIE / plik, clip={"x": 0, "y": 40, "width": pasek["width"],
                                              "height": dol["y"] + dol["height"] + 24 - 40})


def zamow(page):
    page.get_by_test_id("stSidebar").get_by_role("button", name="Zamawiam").click()
    page.wait_for_timeout(2000)


with sync_playwright() as p:
    przegladarka = p.chromium.launch(channel="msedge", headless=True)
    rozmiar = {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 1.5}
    # kiosk wyższy, żeby w panelu koszyka zmieściło się podsumowanie
    page = przegladarka.new_context(**{**rozmiar, "viewport": {"width": 1440, "height": 1120}}
                                    ).new_page()
    for _ in range(30):
        try:
            page.goto(URL)
            break
        except Exception:
            time.sleep(1)
    page.get_by_role("tab", name="Kawy z ładowni").wait_for(timeout=30000)

    # zamówienie 1: powyżej progu 150 zł i kod procentowy
    wybierz(page, "Kawy z ładowni", "Latte Bosmana",
            {"Shot espresso": 2, "Syrop smakowy": 1}, zrzut="zrzut_dodatki.png")
    wybierz(page, "Prowiant z kambuza", "Bajgiel Przemytnika", {"Łosoś": 1}, ilosc=4)
    wybierz(page, "Skarby z kufra", "Skrzynia Skarbów", {"Kulka lodów": 1})
    kod(page, "ahoj15")
    cart_shot(page, "zrzut_koszyk_rabat.png")
    zamow(page)
    cart_shot(page, "zrzut_zlozone.png")

    # zamówienie 2: poniżej progu, kod kwotowy - do statystyk
    wybierz(page, "Napoje z Tortugi", "Grog Bosmana", {"Miód": 2}, ilosc=2)
    kod(page, "SKARB10")
    zamow(page)

    # strona obsługi w osobnej sesji (inny pracownik)
    # węższe okno - na stronie A4 tekst zrzutu jest większy
    obsluga = przegladarka.new_context(viewport={"width": 1000, "height": 800},
                                       device_scale_factor=2).new_page()
    obsluga.goto(URL + "/obsluga")
    obsluga.get_by_label("Hasło obsługi").wait_for(timeout=30000)
    obsluga.get_by_label("Hasło obsługi").fill(HASLO)
    obsluga.get_by_role("button", name="Wejdź").click()
    obsluga.get_by_role("tab", name="Kambuz").wait_for(timeout=30000)
    obsluga.wait_for_timeout(1500)
    obsluga.get_by_role("button", name="Do odbioru").first.click()  # pierwsze zamówienie
    obsluga.wait_for_timeout(1500)
    obsluga.mouse.move(5, 5)
    obsluga.screenshot(path=WYJSCIE / "zrzut_kambuz.png")
    # tablica przy kasie - kolejna sesja, bez hasła
    tablica = przegladarka.new_context(viewport={"width": 1000, "height": 600},
                                       device_scale_factor=2).new_page()
    tablica.goto(URL + "/tablica")
    tablica.get_by_text("CT-2026-0001").wait_for(timeout=30000)
    tablica.wait_for_timeout(1500)
    tablica.screenshot(path=WYJSCIE / "zrzut_tablica.png")
    obsluga.get_by_role("tab", name="Statystyki").click()
    obsluga.wait_for_timeout(1500)
    obsluga.screenshot(path=WYJSCIE / "zrzut_statystyki.png")
    przegladarka.close()
for plik in ("zrzut_kambuz.png", "zrzut_tablica.png", "zrzut_statystyki.png"):
    crop_bottom(WYJSCIE / plik)
print("zrzuty w", WYJSCIE)
