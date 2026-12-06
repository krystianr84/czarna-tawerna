# Zadania - Czarna Tawerna

Trzecia część specyfikacji: [wymagania](requirements.md) → [projekt](design.md) → **zadania** (ten plik).

Oznaczenia: `[x]` zrobione, `[ ]` do zrobienia. Przy zadaniu - osoba odpowiedzialna i wymagania, które realizuje.

Kolejność prac: najpierw Menu → równolegle Personalizacja i Zamówienia → Interfejs (od początku może pracować na danych testowych).

## Etap 1 - koncepcja (termin 6.11.2026, 23:59)

- [x] 1.1 Strona tytułowa i rozdział 1 sprawozdania (zespół, technologia, koncepcja lokalu, wstępne menu) - Krystian Rutkowski
- [x] 1.2 Generator sprawozdania `sprawozdanie/generuj_sprawozdanie.py`
- [x] 1.3 Zgoda prowadzącego na zespół 4-osobowy
- [x] 1.4 Ręczne poprawki w Wordzie i eksport do PDF (`sprawozdanie/etap1_pdf/`)
- [ ] 1.5 Każda osoba wgrywa własny plik `E1_Nazwisko_Imie_nralbumu.pdf`

## Szkielet aplikacji (wersja wstępna)

### Wspólne

- [x] 2.1 Środowisko `.venv`, `requirements.txt`, `pyproject.toml` (konfiguracja pytest) - _N1_
- [x] 2.2 Moduł `pieniadze.py`: kwoty w groszach, `pln()` i `format_pln()` - _N5, W9.3_

### Rola 1 - Menu (Wiktor Purgał)

- [x] 3.1 Klasy `MenuItem` (abstrakcyjna), `Drink`, `Dish`, `Size`, `AddOn`, `Category`, `Menu` - _W1.2, W1.3, W2.1, W2.2_ (`Size`, `AddOn` → poczekalnia)
- [x] 3.2 Dane menu w `dane/menu.json` (5 kategorii, 25 pozycji, 12 dodatków) - _W1.2_ (rozmiary i dodatki → poczekalnia)
- [x] 3.3 `MenuItemFactory` z rejestracją typów (fabryka prosta z rejestrem) - _W1.4, W1.5_
- [x] 3.4 `load_menu()` - _W1.1_
- [x] 3.5 Testy `tests/test_menu.py`

### Rola 2 - Personalizacja (Dariusz Lorenz) → poczekalnia

- [x] 4.1 `Product`, `BaseProduct`, dekorator `AddOnDecorator` (Decorator) - _W3.2, W3.3, W3.5_
- [x] 4.2 Domyślny rozmiar i walidacja rozmiaru - _W2.3, W2.4_
- [x] 4.3 Odrzucanie niepasujących dodatków - _W3.1, W3.4_
- [x] 4.4 Testy `tests/test_personalizacja.py`

### Rola 3 - Zamówienia (Katarzyna Pater)

- [x] 5.1 `Cart` i `CartItem` - _W4_
- [x] 5.2 `DiscountStrategy`, `NoDiscount`, `PercentageDiscount` (Strategy) - _W5.1, W5.3, W5.4_ → poczekalnia
- [x] 5.3 `Order` ze statusami i przejściami - _W6_ → poczekalnia
- [x] 5.4 Powiadamianie obserwatorów o zmianie statusu (Observer - podmiot) - _W7.3_ → poczekalnia
- [x] 5.5 Testy `tests/test_zamowienia.py`

### Rola 4 - Interfejs i integracja (Krystian Rutkowski)

- [x] 6.1 Klasa `Tavern` - stan sesji kiosku - _N2_
- [x] 6.2 `StatusBoard` (Observer - obserwator) - _W7.1, W7.2_ → poczekalnia
- [x] 6.3 `app.py`: menu w zakładkach, koszyk w panelu bocznym, promocje, zamówienia, tablica - _W0.1, W5.2, W9.1-9.3_ (promocje, zamówienia, tablica → poczekalnia)
- [x] 6.4 Testy `tests/test_tawerna.py`
- [x] 6.4a Wyraźny komunikat z numerem zamówienia po kliknięciu „Zamawiam” - _W0.3_ → poczekalnia
- [x] 6.4b Wydzielić i nazwać sekcję „Panel obsługi” (przyciski „Dalej ▶” i „Anuluj”), oddzieloną od części dla klienta - _W9.4_ → poczekalnia
- [ ] 6.5 Paragon PDF (fpdf2) z czcionką TTF obsługującą polskie znaki - _W8_
- [ ] 6.6 Przycisk pobierania paragonu w `app.py` - _W8.1_
- [ ] 6.7 Testy paragonu (np. czy PDF powstaje i zawiera numer zamówienia)

## Etap 2 - menu i koszyk (termin: do uzupełnienia)

Instrukcja: `req/etap2.md`. Funkcje etapu (menu, koszyk, fabryka, oddzielenie logiki) już działają - zostają nazwy po angielsku, brakujące testy, README i rozdział 2 sprawozdania.

### Decyzje zespołu

- [x] 8.1 Zakres angielskich nazw - decyzja (2026-11-02): tylko klasy, metody i funkcje; reszta po polsku - cały zespół - _N10_
- [x] 8.2 Nazwa wariantu fabryki - decyzja (2026-11-02): „Fabryka (fabryka prosta z rejestrem typów)”; poprawione N3, `design.md`, README, CLAUDE.md, rozdział 1 (tabela zespołu) i generator - Wiktor Purgał, cały zespół - _W1.5, N3_

### Kod

- [x] 8.3 Nazwy po angielsku w pakiecie `menu` (+ testy `test_menu.py`) - Wiktor Purgał - _N10_
- [x] 8.4 Nazwy po angielsku w pakiecie `personalizacja` (+ testy) - Dariusz Lorenz - _N10_
- [x] 8.5 Nazwy po angielsku w pakiecie `zamowienia` (+ testy) - Katarzyna Pater - _N10_
- [x] 8.6 Nazwy po angielsku w `interfejs`, `pieniadze.py`, `app.py`, `conftest.py`; integracja całości - Krystian Rutkowski - _N10_
- [x] 8.7 Sprawdzenie stylu PEP 8 (`pycodestyle`, konfiguracja w `setup.cfg`: linie do 99 znaków, docstringi i komentarze do 72) - pakiet, `app.py` i testy bez uwag - Krystian Rutkowski - _N10_
- [x] 8.8 Test usuwania pozycji z koszyka i usuwania pozycji spoza koszyka (błąd z czytelnym komunikatem; `Cart.remove` zgłasza teraz „Tej pozycji nie ma w koszyku”) - Katarzyna Pater - _W4.3, W4.5, N6_
- [x] 8.9 Test dokładności kwot, np. 1,10 zł + 2,20 zł = 3,30 zł - Katarzyna Pater - _W4.6, N5_
- [x] 8.10 Test rejestracji nowego typu pozycji w fabryce (`register`) oraz test, że nowa kategoria i danie wymagają tylko zmiany pliku menu (W1.7); test właściwego typu już był - Wiktor Purgał - _W1.5, W1.6, N6_
- [x] 8.11 Wszystkie testy przechodzą po zmianie nazw - cały zespół - _N6_
- [x] 8.11a Ograniczenie kodu do zakresu etapu 2 (decyzja 2026-11-02): rozmiary, dodatki i Decorator, promocje (Strategy), zamówienie ze statusami, tablica statusów (Observer) i panel obsługi przeniesione do `../Projekt_poczekalnia/` (opis w `POCZEKALNIA.md`); w projekcie: `MenuItem` z ceną i abstrakcyjnym `kind()`, `Cart`/`CartItem` z pozycją menu, `Tavern.add_to_cart()`, `app.py` z menu i koszykiem; 22 testy, PEP 8 bez uwag - Krystian Rutkowski - _W1, W4, W9.1-9.3, N6_
- [x] 8.11b Menu w kafelkach zamiast rozwijanych belek, zdjęcia poglądowe pozycji z Wikimedia Commons (wolne licencje, `dane/zdjecia/ZRODLA.md`) i grafika zastępcza; dostosowany skrypt zrzutu kiosku - Krystian Rutkowski - _W9.1, W9.5, W9.6_
- [x] 8.11c Grafiki produktów wygenerowane w Nano Banana (Google Gemini) zamiast zdjęć z Wikimedia Commons; `ZRODLA.md`, nowy zrzut kiosku, informacja o pochodzeniu grafik w punkcie 2.5 sprawozdania - Krystian Rutkowski - _W9.5_
- [x] 8.11d Przycisk „Do koszyka” bez kwoty - interfejs nie liczy cen (zgodnie z punktem 2.3 sprawozdania) - Krystian Rutkowski - _N2, W9.1_

### Dokumentacja

- [x] 8.12 Aktualizacja `design.md`, `README.md` i `CLAUDE.md` po zmianie nazw (diagramy, nazwy klas, status etapu) - Krystian Rutkowski - _N9, N10_
- [x] 8.12a README: instrukcja instalacji, konfiguracji i uruchomienia dla Windows, Linuksa i macOS; `requirements.txt`: `streamlit>=1.65` (starsze wersje nie mają `alt` w `st.image`); sprawdzone na Pythonie 3.10, 3.11 i 3.14 (Windows) - Krystian Rutkowski - _N1, N9_
- [x] 8.12b Ograniczenie testów do 12 (4 przypadki błędne) - zostają testy fabryki, koszyka i `Tavern` wymagane instrukcją etapu 2; usunięte zdublowane i drobne; odświeżony `zrzut_pytest.png` i tekst punktu 2.5 - Krystian Rutkowski - _N6_
- [x] 8.12c Zakładka „O twórcach” w kiosku: opis projektu i karty zespołu (imię i nazwisko, piracka rola, obszar), bez numerów albumów - Krystian Rutkowski - _W9.7_
- [ ] 8.13 Poprawki w rozdziale 1 wg uwag prowadzącego do etapu 1 - Krystian Rutkowski - _N11_

### Sprawozdanie - rozdział 2 „Menu i koszyk”

- [ ] 8.14 2.1 Diagram klas UML logiki (Mermaid → PNG) - Dariusz Lorenz; obrazek gotowy: `sprawozdanie/zasoby/diagram_klas_etap2.png` (z `design.md`); opis - wersja robocza w generatorze (2026-11-02), do przeglądu
- [ ] 8.15 2.2 Fabryka w projekcie: wariant, role klas, dodawanie dania lub kategorii - Wiktor Purgał - wersja robocza w generatorze (2026-11-02), do przeglądu
- [ ] 8.16 2.3 Oddzielenie logiki od interfejsu - Krystian Rutkowski - wersja robocza w generatorze (2026-11-02), do przeglądu
- [ ] 8.17 2.4 Decyzje projektowe z rozważanymi alternatywami (kwoty, menu w JSON, pakiety, koszyk) - Katarzyna Pater - wersja robocza w generatorze (2026-11-02), do przeglądu
- [x] 8.18 2.5 Zrzuty ekranu: kiosk z menu i koszykiem (`zrzut_kiosk_menu_koszyk.png`, Edge sterowany przez Playwright), wynik `pytest -v` (`zrzut_pytest.png`, obraz prawdziwego wyjścia polecenia) - w `sprawozdanie/zasoby/`, skrypty w `sprawozdanie/narzedzia/` - Krystian Rutkowski
- [ ] 8.19 Rozdział 2 w generatorze `sprawozdanie/generuj_sprawozdanie.py` i eksport do `E2_Nazwisko_Imie_nralbumu.pdf` - Krystian Rutkowski - _N11_ (rozdział 2 jest w generatorze; `--robocza` zapisuje `programowanie2_sprawozdanie_robocza.docx`; zostaje przegląd, scalenie z DOCX z ręcznymi poprawkami i eksport)

### Oddanie

- [ ] 8.20 Archiwa `E2_Nazwisko_Imie_nralbumu.zip` (kod, testy, `README.md`, `requirements.txt`, sprawozdanie `E2_Nazwisko_Imie_nralbumu.pdf`) bez `.venv/`, `__pycache__/`, `.pytest_cache/`; generator sprawozdania i DOCX nie wchodzą do archiwum (narzędzie, nie kod aplikacji) - Krystian Rutkowski - _N7_
- [ ] 8.21 Każda osoba wgrywa własne archiwum na platformę - cały zespół

## Etap 3 - dodatki, rabaty i składanie zamówienia (termin: koniec grudnia 2026)

Instrukcja: `req/etap3.md`. Projekt w `design.md` (sekcje „Model klas”, „Wzorce projektowe”, „Dane”). Kolejność: poprawki etapu 2 → dane i menu → personalizacja i rabaty równolegle → zamówienie → obserwatorzy → interfejs → sprawozdanie.

### Decyzje zespołu (2026-12-06)

- [x] 9.1 Wymagania etapu 3 w `requirements.md` (W3, W5, W6.1-6.6, W7.1-7.7, W9.8-9.11, N12) - Krystian Rutkowski
- [x] 9.2 Projekt etapu 3 w `design.md`: pakiet `obserwatorzy`, Decorator jednej sztuki dodatku, dwie strategie rabatu w stałej kolejności, `Order` od początku sesji, `SharedResources` wspólne dla kiosków, format `rabaty.json` i historii - Krystian Rutkowski
- [x] 9.3 Ustalenia: rozmiary zostają w poczekalni (kod przygotowany na nie, W3.8); trzy grupy dodatków z wielokrotnym wyborem do 5 sztuk; kod rabatowy najwyżej jeden, łączy się z rabatem 10% od 150 zł (najpierw rabat za kwotę, potem kod); numery `CT-RRRR-NNNN` bez zerowania; obserwatorzy Kambuz, Dziennik pokładowy, Statystyki; okno „Dobierz łupy” w `st.dialog` (do ewentualnej zmiany po testach na żywo) - cały zespół

### Poprawki etapu 2

- [ ] 9.4 Poprawki w kodzie i rozdziałach 1-2 wg uwag prowadzącego do etapu 2 (uwag jeszcze nie ma) - cały zespół - _N11_

### Rola 1 - Menu (Wiktor Purgał)

- [x] 9.5 `AddOn` (`id`, `nazwa`, `cena`, `grupa`), pole `MenuItem.grupa_dodatkow`, `Menu.dodatki`, `Menu.add_on()`, `Menu.add_ons_for()` - _W3.1-3.3_
- [x] 9.6 `dane/menu.json`: lista `dodatki` (20 dodatków w trzech grupach), pole `dodatki` w kategoriach, nadpisanie dla Owsianki Majtka i Rogalika Sternika; `load_menu()` ustala grupę pozycji (kategoria albo pozycja) - _W3.1, W3.2, W1.7_
- [x] 9.7 `dane/rabaty.json` (rabat za kwotę, kody `AHOJ15`, `SKARB10`), `DiscountFactory` z rejestrem typów (`prog`, `kod_procentowy`, `kod_kwotowy`), `load_discounts()` i `DiscountCatalog.code()` (normalizacja kodu, `ValueError` dla nieznanego) - _W5.2, W5.4, W5.6_
- [x] 9.8 Testy menu po zmianach (dodatki z grupy pozycji, nadpisanie grupy) - _N6_

### Rola 2 - Personalizacja (Dariusz Lorenz)

- [x] 9.9 Pakiet `personalizacja`: `Product` (ABC, `description()`, `add_on_counts()`), `BaseProduct`, `AddOnDecorator` (walidacja grupy i limitu 5 sztuk), `compose()` - _W3.4-3.8_
- [x] 9.10 Testy `tests/test_personalizacja.py`: cena z jednym dodatkiem, z kilkoma i powtórzonymi naraz (z opisem), dodatek z innej grupy, szósta sztuka - _N6_

### Rola 3 - Zamówienia (Katarzyna Pater)

- [x] 9.11 `CartItem.produkt: Product` zamiast `pozycja: MenuItem`; dostosowanie testów koszyka - _W4.4, W3.8_
- [x] 9.12 `DiscountStrategy`, `NoDiscount`, `ThresholdDiscount`, `CodePercentageDiscount`, `CodeAmountDiscount` (Strategy, zaokrąglanie w dół do grosza) - _W5.1, W5.3, W5.10, N5_
- [x] 9.13 `Order`: koszyk, rabat za kwotę i kod, `applied_discounts()` bez `if` na rodzaj, `amount_due()` nie poniżej 0, `place(numer, chwila)`, blokada zmian po złożeniu - _W5.5, W5.7-5.9, W6.1-6.5_
- [x] 9.14 Observer - podmiot: `OrderEvent`, `OrderObserver` (ABC), `add_observer()`, `remove_observer()`, powiadamianie przy `add`, `remove`, `set_code`, `remove_code`, `place` - _W7.1, W7.2_
- [x] 9.15 `OrderNumbering` (`CT-RRRR-NNNN`, licznik bez zerowania, `threading.Lock`) - _W6.2, W6.3_
- [x] 9.16 Testy `tests/test_zamowienia.py`: każdy rodzaj rabatu, próg poniżej i od 150 zł, łączenie (160 zł → 122,40 zł), błędny kod, kwota nie poniżej 0, złożenie (numer, data), pusty koszyk, zmiana po złożeniu, powiadamianie obserwatora testowego - _N6_

### Rola 4 - Interfejs i integracja (Krystian Rutkowski)

- [x] 9.17 Pakiet `obserwatorzy`: `Galley` (Kambuz), `Logbook` (Dziennik pokładowy, `dane/historia/zamowienia.jsonl`, `records()`, `last_sequence()`), `SalesStats` (`from_records()`), `order_record()` - _W7.3-7.6, N12_
- [x] 9.18 `SharedResources` i `open_tavern()`; `Tavern(zasoby)` z bieżącym `Order`: `make_product()`, `add_to_cart(…, dodatki)`, `remove_from_cart()`, `apply_code()`, `remove_code()`, `place_order()` z nowym zamówieniem i tymi samymi obserwatorami - _W6.6, W7.7, W9.2_
- [x] 9.19 `dane/historia/` w `.gitignore`; testy zapisują historię do `tmp_path` - _N7, N12_
- [x] 9.20 `app.py` (sprawdzone na żywo w Edge 2026-12-06): okno „Dobierz łupy” (`st.dialog`, cena na żywo), koszyk z dodatkami, pole kodu, podsumowanie rabatów, „Zamawiam” nieaktywny przy pustym koszyku, komunikat z numerem i datą; zasoby przez `st.cache_resource` - _W0, W9.8-9.10_
- [x] 9.21 Zakładki „Kambuz” i „Statystyki” - _W7.3, W7.5, W9.11_
- [x] 9.22 Testy `tests/test_obserwatorzy.py` (Kambuz, Dziennik do pliku, statystyki i numeracja po ponownym otwarciu) i `tests/test_tawerna.py` (nowe zamówienie po złożeniu) - _N6_
- [x] 9.23 Wszystkie testy przechodzą (31, wymagane co najmniej 14), `pycodestyle` bez uwag; aktualizacja `README.md` (wzorce, struktura, dane) i `CLAUDE.md`; poczekalnia: usunąć z `POCZEKALNIA.md` przeniesione elementy - _N6, N9, N10_

### Zmiany po pierwszych testach na żywo (2026-12-06)

- [x] 9.33 Pięć grup dodatków zamiast trzech: osobne grupy dla napojów z Tortugi (miód, pomarańcza, cynamon, imbir, syrop, cukier) i zimnych trunków (mięta, limonka, mrożone owoce, syrop), bez mleka i shotu espresso; grupa `napoje` → `kawy`; `AddOn.grupy` (dodatek w kilku grupach, w pliku raz); test grup w `test_menu.py` - Wiktor Purgał (dane), Dariusz Lorenz (dekorator) - _W3.1-3.3_

- [x] 9.34 Zasoby wspólne odświeżane po wdrożeniu nowej wersji: klucz `st.cache_resource` z czasu zmiany plików danych i logiki (`data_version()`), sesja ze starymi zasobami dostaje nową `Tavern`; wcześniej Streamlit Community Cloud pokazywał stare grupy dodatków - Krystian Rutkowski - _W7.7, W9.2_

- [x] 9.35 Strona obsługi - specyfikacja: W9.1, W9.7, W9.11-9.15, N13 w `requirements.md`; strony, hasło i decyzje w `design.md` - Krystian Rutkowski
- [x] 9.36 `czarna_tawerna/interfejs/haslo.py`: `hash_password()`, `check_password()` (PBKDF2-SHA256, sól, `hmac.compare_digest`), uruchomienie `python -m` do tworzenia skrótu; testy `tests/test_haslo.py` - Krystian Rutkowski - _W9.12-9.13, N13_
- [x] 9.37 Podział interfejsu na strony: `app.py` (nawigacja ukryta), `app_pages/wspolne.py`, `app_pages/kiosk.py`, `app_pages/obsluga.py` (hasło, Kambuz, Statystyki, O twórcach, „Wyloguj”); `.streamlit/secrets.toml.example` - Krystian Rutkowski - _W9.1, W9.7, W9.11-9.15_
- [x] 9.38 Polecenie PEP 8 z `app_pages` (README, CONTRIBUTING, CLAUDE.md, `setup.cfg`, szablony `.github`), README: strona obsługi i ustawienie hasła lokalnie i w Streamlit Cloud - Krystian Rutkowski - _N9, N10_

### Statusy zamówień i tablica zamówień (decyzja 2026-12-07)

- [x] 9.39 Specyfikacja: W6.7-6.9, W7.1, W7.8-7.9, W9.1, W9.4, W9.16-9.18, N6 w `requirements.md`; statusy, Kambuz, tablica, błędy, testy i decyzje w `design.md` - Krystian Rutkowski
- [x] 9.40 `OrderStatus` (enum), `DOZWOLONE_PRZEJSCIA`, `Order.status`, `Order.change_status()` (`ValueError` przy niezłożonym, zrealizowanym i przeskoku), zdarzenie `OrderEvent.ZMIENIONO_STATUS`; status „W realizacji” po `place()` - Katarzyna Pater - _W6.7-6.9, W7.1_
- [x] 9.41 Testy statusów w `tests/test_zamowienia.py` (status po złożeniu, przejścia i cofnięcie, niedozwolone zmiany, powiadomienie) - Katarzyna Pater - _N6_
- [x] 9.42 `Galley`: `active()` zamiast `to_prepare()`, `with_status()`, `change_status(numer, nowy)` (`KeyError` dla nieznanego numeru), usuwanie zrealizowanych w `update()`, `threading.Lock`; testy w `tests/test_obserwatorzy.py` - Krystian Rutkowski - _W7.8-7.9, N6_
- [x] 9.43 Kambuz ze statusem i przyciskami „Do odbioru”, „Zrealizowano”, „Cofnij do realizacji” (`app_pages/obsluga.py`) - Krystian Rutkowski - _W9.4_
- [x] 9.44 Strona `app_pages/tablica.py` (`/tablica`, bez hasła, dwie kolumny, duże numery, odświeżanie co 5 s), wpis w `app.py`; sprawdzenie na żywo (kiosk → Kambuz → tablica; Edge 2026-12-07) - Krystian Rutkowski - _W9.1, W9.16-9.18_
- [x] 9.45 Wszystkie testy przechodzą, `pycodestyle` bez uwag; `README.md` (tablica, statusy), `CLAUDE.md`, `POCZEKALNIA.md` (statusy z poczekalni nie wracają) - Krystian Rutkowski - _N6, N10_
- [x] 9.46 Rozdział 3: statusy i tablica w 3.4, nowe decyzje w 3.5, zrzuty Kambuza ze statusami i tablicy w 3.6 (`zrzuty_etap3.py`), nowy wynik testów; diagram obserwatora z `OrderStatus` - Krystian Rutkowski (3.4 - z Katarzyną Pater)

### Sprawozdanie - rozdział 3 „Dodatki, rabaty i składanie zamówienia”

- [x] 9.24 3.1 Diagram klas uzupełniony o dodatki, rabaty, zamówienie i obserwatorów (`diagram_klas_etap3.png`) - Dariusz Lorenz
- [x] 9.25 3.2 Dekorator w projekcie: role klas, problem eksplozji klas - Dariusz Lorenz
- [x] 9.26 3.3 Strategia w projekcie: role klas, dodanie nowego rabatu bez zmian w istniejącym kodzie - Katarzyna Pater
- [x] 9.27 3.4 Obserwator w projekcie: podmiot, obserwatorzy, zdarzenia, dodanie nowego obserwatora - Krystian Rutkowski (podmiot - Katarzyna Pater)
- [x] 9.28 3.5 Decyzje projektowe etapu 3 z uzasadnieniem - Wiktor Purgał
- [x] 9.29 3.6 Zrzuty ekranu: produkt z dodatkami, koszyk z rabatem, złożenie zamówienia, Kambuz i Statystyki, plik historii, wynik `pytest -v` (skrypty w `sprawozdanie/narzedzia/`) - Krystian Rutkowski
- [ ] 9.30 Rozdział 3 w generatorze (gotowy, wersja robocza 2026-12-06; poprawki w rozdziałach 1-2; PDF-y i ZIP-y wygenerowane ponownie 2026-12-07 ze statusami, 21 stron; czekamy na uwagi zespołu) i eksport do `E3_Nazwisko_Imie_nralbumu.pdf` - Krystian Rutkowski - _N11_

### Oddanie

- [ ] 9.31 Archiwa `E3_Nazwisko_Imie_nralbumu.zip` (kod, testy, `README.md`, `requirements.txt`, sprawozdanie z rozdziałami 1-3) bez `.venv/`, `__pycache__/`, `.pytest_cache/` i `dane/historia/`, z `.streamlit/secrets.toml` (skrót hasła obsługi; hasło w sprawozdaniu, punkt 3.6) - Krystian Rutkowski - _N7_
- [ ] 9.32 Każda osoba wgrywa własne archiwum na platformę - cały zespół

## Do ustalenia po instrukcjach kolejnych etapów

- [x] 7.1 Uzupełnić wymagania i zadania o etap 2
- [ ] 7.1a Skrypty uruchomieniowe dla Linuksa i macOS (odpowiednik `uruchom.bat`: `.venv`, biblioteki, start aplikacji) wraz z opisem w README - Krystian Rutkowski - _N1, N9_
- [x] 7.2 Uzupełnić wymagania i zadania o etap 3 (zadania 9.x)
- [ ] 7.3 Uzupełnić wymagania i zadania o etap 4
- [ ] 7.4 Decyzja: program lojalnościowy (Karta Załogi) i zestawy
- [x] 7.4a Decyzja: osobny widok obsługi zamiast sekcji w widoku kiosku - strona `/obsluga` z hasłem (2026-12-06, zadania 9.35-9.38)
- [ ] 7.5 Rozdziały sprawozdania - każda osoba opisuje swoją część i swój wzorzec
- [ ] 7.6 Archiwum ZIP do oddania bez `.venv/`, `__pycache__/`, `.pytest_cache/` - _N7_
- [ ] 7.7 Przygotowanie do obrony - każda osoba zna cały kod - _N8_
