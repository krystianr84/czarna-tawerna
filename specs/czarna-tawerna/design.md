# Projekt - Czarna Tawerna

Druga część specyfikacji: [wymagania](requirements.md) → **projekt** (ten plik) → [zadania](tasks.md). Numery W0-W9 i N1-N12 odnoszą się do wymagań.

Plik opisuje **projekt na etap 3** (dodatki, rabaty, składanie zamówienia, obserwatorzy) razem z tym, co zostało z etapu 2 (menu, fabryka, koszyk). Rozwiązania spoza etapów 1-3 - rozmiary napojów, statusy zamówienia, panel obsługi, tablica statusów, paragon PDF - są w poczekalni (`../Projekt_poczekalnia/`, opis w `POCZEKALNIA.md`). Wracają do projektu, gdy obejmie je instrukcja etapu.

## Przegląd

Aplikacja ma dwie warstwy:

- **logika** - pakiet `czarna_tawerna`, bez zależności od interfejsu (N2),
- **interfejs** - Streamlit: `app.py` (punkt wejścia i nawigacja) oraz strony w `app_pages/` (kiosk i strona obsługi); rozmawia z logiką przez klasę `Tavern` (jedna na sesję przeglądarki) i obiekt `SharedResources` (jeden na całą aplikację - wspólny dla wszystkich kiosków).

Pakiety logiki odpowiadają rolom w zespole, a zależności idą w jedną stronę:

```mermaid
flowchart LR
    app["app.py (Streamlit)"] --> interfejs
    interfejs["interfejs<br/>Tavern, SharedResources"] --> obserwatorzy
    interfejs --> zamowienia
    obserwatorzy["obserwatorzy<br/>Galley, Logbook, SalesStats"] --> zamowienia
    zamowienia["zamowienia<br/>Cart, Order, rabaty"] --> personalizacja
    personalizacja["personalizacja<br/>Product, AddOnDecorator"] --> menu
    menu["menu<br/>model, fabryka, wczytywanie"] --> pieniadze["pieniadze"]
    json[("dane/menu.json")] -.-> menu
    rabaty[("dane/rabaty.json")] -.-> zamowienia
    historia[("dane/historia/<br/>zamowienia.jsonl")] <-.-> obserwatorzy
```

| Pakiet | Rola | Odpowiada za w etapie 3 | Wymagania |
|---|---|---|---|
| `menu` | 1 - Nawigator (Wiktor Purgał) | model menu, dodatki i ich grupy, wczytywanie z JSON, fabryka pozycji | W1, W3.1-3.3 |
| `personalizacja` | 2 - Kuk (Dariusz Lorenz) | produkt z dodatkami (Decorator) | W3.4-3.8 |
| `zamowienia` | 3 - Kwatermistrz (Katarzyna Pater) | koszyk, rabaty (Strategy) i ich wczytywanie, zamówienie (podmiot Observer), numeracja | W4, W5, W6, W7.1-7.2 |
| `obserwatorzy` | 4 - Szyper (Krystian Rutkowski) | Kambuz, Dziennik pokładowy, Statystyki | W7.3-7.7 |
| `interfejs` + `app.py` | 4 - Szyper (Krystian Rutkowski) | stan sesji kiosku, zasoby wspólne, GUI | W0, W9 |
| `pieniadze.py` | wspólny | zamiana zł ↔ grosze, formatowanie kwot | N5, W9.3 |

Pakiet `obserwatorzy` jest nowy. Obserwatorzy nie należą do `zamowienia`, bo zamówienie nie może ich znać (W7.2), ani do `interfejs`, bo to logika testowana bez Streamlita (N2).

## Model klas

Konwencja nazw (N10): klasy, metody i funkcje po angielsku; atrybuty, parametry, zmienne i nazwy modułów po polsku.

### Menu i dodatki (`menu`)

```mermaid
classDiagram
    class MenuItem {
        <<abstract>>
        id, nazwa, opis
        cena: int
        kategoria_id, oznaczenia
        grupa_dodatkow: str | None
        kind()* str
        price() int
    }
    MenuItem <|-- Drink
    MenuItem <|-- Dish
    class AddOn {
        id, nazwa
        cena: int
        grupy: frozenset
        fits(pozycja) bool
    }
    class Category {
        id, nazwa
        pozycje: list
    }
    class Menu {
        kategorie: list
        dodatki: list
        all_items() list
        item(id_pozycji) MenuItem
        add_on(id_dodatku) AddOn
        add_ons_for(pozycja) list
    }
    Menu o-- Category
    Menu o-- AddOn
    Category o-- MenuItem
    class MenuItemFactory {
        register(typ, konstruktor)
        create(dane, kategoria_id) MenuItem
    }
    MenuItemFactory ..> MenuItem : tworzy
```

- `AddOn` - dodatek („łup”), `dataclass(frozen=True)`, więc może być kluczem słownika. Pole `grupy` - zbiór grup, do których dodatek pasuje (`kawy`, `tortuga`, `zimne`, `wytrawne`, `slodkie`); np. syrop smakowy pasuje do kaw, Tortugi i zimnych trunków.
- `MenuItem.grupa_dodatkow` - grupa dodatków pozycji albo `None` (pozycja bez dodatków). Pole jest opcjonalne z domyślnym `None`, więc istniejące konstruktory działają dalej.
- Grupę ustala `load_menu()`: bierze `dodatki` z kategorii i nadpisuje je polem `dodatki` pozycji, jeśli jest (W3.2). Fabryka tylko przepisuje pole - jej sygnatura się nie zmienia.
- `AddOn.fits(pozycja)` - czy grupa pozycji jest w `grupy`; korzystają z niego `Menu.add_ons_for(pozycja)` (dodatki do pokazania, W3.3) i dekorator (walidacja); `Menu.add_on(id)` - `KeyError` dla nieznanego id.

### Produkt z dodatkami (`personalizacja`) - Decorator

```mermaid
classDiagram
    class Product {
        <<abstract>>
        item* MenuItem
        price()* int
        add_ons()* list
        add_on_counts() dict
        description() str
    }
    Product <|-- BaseProduct
    Product <|-- AddOnDecorator
    class BaseProduct {
        _pozycja: MenuItem
        price() int
        add_ons() list
    }
    class AddOnDecorator {
        _produkt: Product
        _dodatek: AddOn
        price() int
        add_ons() list
    }
    AddOnDecorator o-- Product : owija
    AddOnDecorator --> AddOn
    BaseProduct --> MenuItem
```

- `BaseProduct(pozycja)` - sama pozycja z menu; `price()` to cena pozycji, `add_ons()` to pusta lista.
- `AddOnDecorator(produkt, dodatek)` - owija dowolny `Product` i dokłada **jedną sztukę** dodatku: `price() = produkt.price() + dodatek.cena`, `add_ons() = produkt.add_ons() + [dodatek]`. Wielokrotny dodatek (W3.4) to kilka dekoratorów z tym samym `AddOn`, np. 2× shot espresso = dwie warstwy.
- Walidacja w konstruktorze dekoratora (W3.6): dodatek, którego `grupy` nie zawierają `item.grupa_dodatkow` → `ValueError`; szósta sztuka tego samego dodatku (`MAX_SZTUK_DODATKU = 5`) → `ValueError`.
- `Product.add_on_counts()` - `{AddOn: liczba sztuk}` w kolejności dokładania; `Product.description()` - „Latte Bosmana + 2× Shot espresso, Syrop smakowy” (sztuka pojedyncza bez „1×”, W3.7). Obie metody są w klasie bazowej i korzystają tylko z `item` i `add_ons()`.
- `compose(pozycja, dodatki: Mapping[AddOn, int]) -> Product` - funkcja pomocnicza: `BaseProduct` owinięty odpowiednią liczbą dekoratorów.

**Gotowość na rozmiary (W2, W3.8):** koszyk, zamówienie, rabaty i obserwatorzy znają tylko interfejs `Product` (`price()`, `description()`, `add_on_counts()`, `item`). Rozmiar wejdzie jako kolejna klasa w tej hierarchii (np. `SizeDecorator`, który dolicza dopłatę i dopisuje rozmiar do opisu) i parametr w `compose()` - bez zmian poza pakietami `menu` i `personalizacja`.

### Koszyk, rabaty i zamówienie (`zamowienia`)

```mermaid
classDiagram
    class CartItem {
        produkt: Product
        ilosc: int
        value() int
    }
    class Cart {
        pozycje: list
        add(produkt, ilosc) CartItem
        remove(wpis)
        total() int
        is_empty() bool
    }
    Cart o-- CartItem
    class DiscountStrategy {
        <<abstract>>
        description* str
        discount(kwota)* int
    }
    DiscountStrategy <|-- NoDiscount
    DiscountStrategy <|-- ThresholdDiscount
    DiscountStrategy <|-- CodePercentageDiscount
    DiscountStrategy <|-- CodeAmountDiscount
    class ThresholdDiscount {
        prog: int
        procent: int
    }
    class CodePercentageDiscount {
        kod: str
        procent: int
    }
    class CodeAmountDiscount {
        kod: str
        kwota: int
    }
    class DiscountFactory {
        register(typ, konstruktor)
        create(dane) DiscountStrategy
    }
    class DiscountCatalog {
        rabat_za_kwote: DiscountStrategy
        code(kod) DiscountStrategy
    }
    DiscountFactory ..> DiscountStrategy : tworzy
    DiscountCatalog o-- DiscountStrategy
    class AppliedDiscount {
        opis: str
        kwota: int
    }
    class OrderEvent {
        <<enumeration>>
        DODANO_POZYCJE
        USUNIETO_POZYCJE
        ZMIENIONO_KOD
        ZLOZONO
        ZMIENIONO_STATUS
    }
    class OrderStatus {
        <<enumeration>>
        W_REALIZACJI
        DO_ODBIORU
        ZREALIZOWANO
    }
    class OrderObserver {
        <<abstract>>
        update(zamowienie, zdarzenie)*
    }
    class Order {
        pozycje: tuple
        kod: DiscountStrategy | None
        numer: str | None
        data_zlozenia: datetime | None
        status: OrderStatus | None
        add(produkt, ilosc) CartItem
        remove(wpis)
        set_code(strategia)
        remove_code()
        is_empty() bool
        total() int
        applied_discounts() list
        discount() int
        amount_due() int
        is_placed() bool
        place(numeracja, chwila)
        change_status(nowy)
        add_observer(obserwator)
        remove_observer(obserwator)
    }
    Order *-- Cart
    Order o-- DiscountStrategy : rabat za kwotę, kod
    Order o-- OrderObserver : powiadamia
    Order ..> OrderNumbering : numer przy złożeniu
    Order ..> OrderEvent
    Order --> OrderStatus
    Order ..> AppliedDiscount
    class OrderNumbering {
        next_number(rok) str
    }
```

- `CartItem` trzyma teraz `produkt: Product` zamiast `pozycja: MenuItem` (W3.8); `value() = produkt.price() * ilosc`. `Cart` się nie zmienia (poza typem w `add`).
- `Order` to **bieżące** zamówienie - istnieje od początku sesji i ma w sobie prywatny koszyk (W6.1). Na zewnątrz pokazuje tylko krotkę `pozycje`; zmiany idą przez `Order.add()` / `Order.remove()`, żeby zamówienie mogło powiadomić obserwatorów i odrzucić zmianę po złożeniu. `kod` to strategia kodu albo `None`, gdy klient nie podał kodu.
- `Order.place(numeracja, chwila)` najpierw sprawdza, czy zamówienie nie jest puste ani już złożone, i dopiero potem pobiera numer - błędna próba nie zużywa numeru.
- **Status** (W6.7-6.9, decyzja 2026-12-07): `OrderStatus` to enum z wartościami do wyświetlenia („W realizacji”, „Do odbioru”, „Zrealizowano”). Przed złożeniem `status` jest `None`; `place()` ustawia `W_REALIZACJI`. `change_status(nowy)` sprawdza przejście w stałej `DOZWOLONE_PRZEJSCIA` (słownik: status → zbiór statusów, do których wolno przejść): `W_REALIZACJI → {DO_ODBIORU}`, `DO_ODBIORU → {ZREALIZOWANO, W_REALIZACJI}`, `ZREALIZOWANO → {}`. Zamówienie niezłożone albo niedozwolone przejście → `ValueError`; po udanej zmianie zdarzenie `ZMIENIONO_STATUS`. Zmiana statusu nie narusza zasady „złożonego zamówienia nie można zmieniać” (W6.5) - nie zmienia pozycji, kwot ani kodu, tylko etap realizacji.
- `OrderNumbering(ostatni=0)` - `next_number(rok)` zwraca `CT-{rok}-{n:04d}` z licznikiem, który się nie zeruje (W6.2-6.3); przy 10000. zamówieniu numer po prostu ma pięć cyfr. Licznik chroni `threading.Lock`, bo kioski (sesje Streamlita) działają w osobnych wątkach.

## Wzorce projektowe

Stosujemy tylko cztery wzorce (N3). W etapie 3 w kodzie są wszystkie cztery.

### Fabryka (fabryka prosta z rejestrem typów) - pozycje menu (W1.4-1.7) i rabaty (W5.2)

- **Problem:** plik JSON opisuje obiekty różnych rodzajów (pole `typ`), a reszta programu ma dostać gotowe obiekty.
- **Rozwiązanie:** `MenuItemFactory` (`menu/fabryka.py`) i `DiscountFactory` (`zamowienia/katalog_rabatow.py`) trzymają słownik `typ → konstruktor`. `load_menu()` i `load_discounts()` nie znają konkretnych klas.
- **Rozszerzanie:** nowy rodzaj dodaje się przez `register(typ, konstruktor)` - bez zmiany fabryki (Open/Closed). Nieznany typ → `ValueError`.
- **Wariant (decyzja 2026-11-02, zadanie 8.2):** fabryka prosta z rejestrem typów (ang. *Simple Factory*). Wybór wynika z problemu: plik opisuje obiekty polem `typ`, więc potrzebne jest jedno miejsce, które wybiera klasę po kluczu.
- **Odrzucone warianty:** klasyczny GoF Factory Method - wymaga hierarchii klas twórców, a tu nie ma naturalnej rodziny twórców (*Python Patterns Guide* B. Rhodesa wskazuje, że w Pythonie wystarczy przekazać klasę lub funkcję); Abstract Factory - brak rodzin powiązanych produktów.

### Decorator - produkt z dodatkami (W3)

- **Problem:** cena i opis produktu zależą od dowolnej kombinacji dodatków, także powtórzonych. Osobna klasa dla każdej kombinacji („Latte z syropem”, „Latte z syropem i 2× shotem”…) to eksplozja klas: przy 7 dodatkach do napojów i 0-5 sztukach każdego jest 6⁷ = 279 936 wariantów jednego napoju.
- **Rozwiązanie:** każdy dodatek to warstwa `AddOnDecorator`, która owija produkt i dolicza swoją cenę. Warstwy nakłada się w dowolnej liczbie i kolejności.
- **Role:** `Product` - komponent (wspólny interfejs); `BaseProduct` - komponent konkretny; `AddOnDecorator` - dekorator; `compose()` - składa produkt z wyboru klienta.
- **Rozszerzanie:** nowy dodatek to wpis w `dane/menu.json` (bez kodu); nowy rodzaj „warstwy” (np. rozmiar - W2) to nowa podklasa `Product`, bez zmian w koszyku i zamówieniu.
- **Odrzucone:** lista dodatków jako pole produktu i cena liczona pętlą w jednej klasie - prostsze, ale każdy nowy rodzaj modyfikacji (rozmiar, wersja wegańska) zmieniałby tę klasę; instrukcja wymaga też Dekoratora.

### Strategy - rabaty (W5)

- **Problem:** rabaty liczy się różnie (procent, stała kwota, procent od progu), a lista rodzajów ma rosnąć bez zmian w kodzie zamówienia.
- **Rozwiązanie:** `DiscountStrategy` z metodą `discount(kwota) -> int` (kwota rabatu w groszach); każda podklasa liczy rabat po swojemu. `Order` trzyma dwie strategie: `rabat_za_kwote` (z katalogu, zawsze `ThresholdDiscount`, która poniżej progu zwraca 0) i `kod` (`None`, gdy brak kodu - przy liczeniu zastępuje go `NoDiscount`).
- **Liczenie kwoty do zapłaty (W5.7-5.8, W5.10)** - bez sprawdzania rodzaju rabatu:

  ```python
  def applied_discounts(self) -> list[AppliedDiscount]:
      kwota, wynik = self.total(), []
      for strategia in (self._rabat_za_kwote, self._kod or NoDiscount()):  # stała kolejność
          rabat = min(strategia.discount(kwota), kwota)      # nie poniżej 0 zł
          if rabat:
              wynik.append(AppliedDiscount(strategia.description, rabat))
          kwota -= rabat
      return wynik
  ```

  `if rabat` sprawdza tylko, czy kwota rabatu jest niezerowa (żeby nie pokazywać „−0 zł”), a nie jego rodzaj.
- **Rabaty procentowe** zaokrąglają w dół do grosza: `kwota * procent // 100` (N5).
- **Role:** `DiscountStrategy` - strategia; `NoDiscount`, `ThresholdDiscount`, `CodePercentageDiscount`, `CodeAmountDiscount` - strategie konkretne; `Order` - kontekst.
- **Nowy rabat:** nowa podklasa `DiscountStrategy` + `register()` w `DiscountFactory` + wpis w `dane/rabaty.json`. `Order`, `Tavern` i `app.py` się nie zmieniają.
- **Kody** (W5.4-5.6): `DiscountCatalog.code(kod)` normalizuje wpis (`strip().upper()`) i zwraca strategię albo zgłasza `ValueError("Nieznany kod rabatowy: …")`. `Tavern.apply_code()` woła `Order.set_code()` dopiero po udanym wyszukaniu, więc błędny kod nie zmienia zamówienia.

### Observer - powiadomienia o zamówieniu (W7)

- **Problem:** po złożeniu zamówienia kuchnia ma je dostać, historia - zapisać, a statystyki - policzyć. Gdyby `Order` wołał te klasy bezpośrednio, każda nowa reakcja wymagałaby zmiany zamówienia.
- **Rozwiązanie:** `Order` (podmiot) trzyma listę obiektów typu `OrderObserver` i po każdym zdarzeniu woła `update(zamowienie, zdarzenie)` na każdym z nich. Nie zna ich klas (W7.2).
- **Zdarzenia** (`OrderEvent`): `DODANO_POZYCJE` (`add`), `USUNIETO_POZYCJE` (`remove`), `ZMIENIONO_KOD` (`set_code`, `remove_code`), `ZLOZONO` (`place`), `ZMIENIONO_STATUS` (`change_status`).
- **Obserwatorzy** (pakiet `obserwatorzy`, wszyscy reagują na `ZLOZONO`; Kambuz także na `ZMIENIONO_STATUS`; pozostałe zdarzenia pomijają):

  | Klasa | Nazwa w kiosku | Co robi | Gdzie widać efekt |
  |---|---|---|---|
  | `Galley` | Kambuz | dopisuje złożone zamówienie do listy (od najstarszego); po zmianie statusu na „Zrealizowano” usuwa je z listy | zakładka „Kambuz” na stronie obsługi i tablica zamówień `/tablica` |
  | `Logbook` | Dziennik pokładowy | dopisuje zamówienie jako wiersz JSON do `dane/historia/zamowienia.jsonl`; `records()` czyta historię, `last_sequence()` - ostatni numer | plik historii |
  | `SalesStats` | Statystyki | liczba zamówień, utarg (suma kwot do zapłaty), suma rabatów, najczęściej zamawiane pozycje i dodatki (`collections.Counter`); przy starcie `SalesStats.from_records(logbook.records())` | zakładka „Statystyki” na stronie obsługi |

- **Jeden format rekordu:** funkcja `order_record(zamowienie) -> dict` (`obserwatorzy/rekord.py`) zamienia złożone zamówienie na słownik zapisywany w historii; `SalesStats` liczy zarówno ze świeżego zamówienia, jak i z historii przez ten sam rekord, więc wyniki po restarcie są takie same.
- **Nowy obserwator:** klasa z metodą `update()` dziedzicząca po `OrderObserver` i jedna linia w `SharedResources` (lista obserwatorów) - bez zmian w `Order`.
- **Kambuz po statusach** (W7.8-7.9, W9.4): `Galley.active()` zwraca zamówienia „W realizacji” i „Do odbioru” (od najstarszego), `Galley.with_status(status)` - tylko z danym statusem (dla kolumn tablicy), `Galley.change_status(numer, nowy)` - szuka zamówienia po numerze (brak → `KeyError`) i woła na nim `change_status()`; samo usunięcie zrealizowanego robi `update()` po zdarzeniu `ZMIENIONO_STATUS`, więc Kambuz zachowuje się tak samo bez względu na to, kto zmienił status. Listę chroni `threading.Lock` (kioski, strona obsługi i tablica to osobne wątki). Lista jest tylko w pamięci - po ponownym uruchomieniu jest pusta, historia i statystyki zostają (W7.9). `Logbook` i `SalesStats` pomijają `ZMIENIONO_STATUS`.
- **Tablica nie jest osobnym obserwatorem:** pokazuje te same zamówienia co Kambuz, więc czyta je z `Galley`; drugi obserwator trzymałby drugą listę tych samych zamówień, która mogłaby się rozjechać z kuchnią.
- **Nowe zamówienie po złożeniu** (W6.6): `Tavern.place_order()` tworzy nowe `Order` i podpina do niego tych samych obserwatorów z `SharedResources`.
- **Odrzucone:** obserwator odświeżający ekran - w Streamlit niepotrzebny (ekran rysuje się od nowa po każdym kliknięciu; uwaga w instrukcji etapu 3); `Protocol` zamiast `ABC` - `ABC` jest spójne z resztą projektu (N4) i jawnie pokazuje rolę w diagramie.

## Stan sesji i zasoby wspólne (`interfejs`)

```mermaid
classDiagram
    class SharedResources {
        menu: Menu
        rabaty: DiscountCatalog
        numeracja: OrderNumbering
        kambuz: Galley
        dziennik: Logbook
        statystyki: SalesStats
        observers() list
    }
    class Tavern {
        zasoby: SharedResources
        zamowienie: Order
        make_product(id_pozycji, dodatki) Product
        add_to_cart(id_pozycji, ilosc, dodatki) CartItem
        remove_from_cart(wpis)
        apply_code(kod)
        remove_code()
        place_order(chwila) Order
    }
    Tavern --> SharedResources
    Tavern --> Order
```

- `open_tavern(katalog_danych: Path, katalog_historii: Path) -> SharedResources` - wczytuje menu i rabaty, otwiera dziennik, odtwarza statystyki i numerację z historii. `app.py` woła ją w funkcji z `@st.cache_resource(max_entries=1)` - wtedy wszystkie kioski (sesje) dzielą kuchnię, historię i statystyki (W7.7). Kluczem pamięci jest `data_version()` - najpóźniejszy czas zmiany plików `dane/*.json` i `czarna_tawerna/**/*.py`: po wdrożeniu nowej wersji (np. na Streamlit Community Cloud) zasoby wczytują się od nowa, a sesja z zasobami starej wersji dostaje nową `Tavern` (jej koszyk przepada, Kambuz zaczyna od pustej listy; historia i statystyki zostają, bo są w pliku). Testy wołają ją z `tmp_path` jako katalogiem historii (N12).
- `Tavern(zasoby)` żyje w `st.session_state` (jedna na sesję, W9.2); trzyma bieżące `Order`.
- `make_product(id_pozycji, dodatki: Mapping[str, int])` - produkt z wyboru klienta (`id dodatku → liczba sztuk`, zera pomijane); UI używa go do ceny na żywo (W9.8). `add_to_cart` robi to samo i dodaje produkt do zamówienia.
- `place_order(chwila=None)` - `chwila` domyślnie `datetime.now()` (parametr dla testów); woła `Order.place(zasoby.numeracja, chwila)`, zaczyna nowe zamówienie i zwraca złożone.

## Przepływ: od wyboru do obserwatorów

```mermaid
sequenceDiagram
    actor Klient
    participant UI as app.py
    participant T as Tavern
    participant O as Order
    participant K as Galley
    participant D as Logbook
    participant S as SalesStats
    Klient->>UI: pozycja, dodatki (np. 2× shot), ilość
    UI->>T: make_product(id, dodatki)
    T-->>UI: Product (cena na żywo)
    Klient->>UI: „Do koszyka”
    UI->>T: add_to_cart(id, ilosc, dodatki)
    T->>O: add(produkt, ilosc)
    O->>K: update(O, DODANO_POZYCJE)
    O->>D: update(O, DODANO_POZYCJE)
    O->>S: update(O, DODANO_POZYCJE)
    Klient->>UI: kod „ahoj15”, „Zastosuj”
    UI->>T: apply_code("ahoj15")
    T->>O: set_code(CodePercentageDiscount)
    O-->>K: update(O, ZMIENIONO_KOD) … (pozostali tak samo)
    UI->>O: total(), applied_discounts(), amount_due()
    Klient->>UI: „Zamawiam”
    UI->>T: place_order()
    T->>O: place(numeracja, chwila) - numer CT-2026-0001
    O->>K: update(O, ZLOZONO) - dopisuje do listy
    O->>D: update(O, ZLOZONO) - dopisuje wiersz do pliku
    O->>S: update(O, ZLOZONO) - aktualizuje liczniki
    T->>T: nowe Order z tymi samymi obserwatorami
    UI-->>Klient: numer, data i godzina
```

## Interfejs (`app.py`, `app_pages/`)

Trzy strony w `st.navigation(..., position="hidden")` - bez menu nawigacji, każda strona ma swój adres (W9.11, W9.16):

| Plik | Adres | Dla kogo | Zawartość |
|---|---|---|---|
| `app.py` | - | - | punkt wejścia: `st.set_page_config`, nawigacja |
| `app_pages/wspolne.py` | - | - | wspólne dla stron: ścieżki, `data_version()`, `shared_resources()` (`st.cache_resource`), `kiosk_session()` - `Tavern` w `st.session_state` |
| `app_pages/kiosk.py` | `/` (domyślna) | klient | logo, menu w zakładkach kategorii, okno „Dobierz łupy”, koszyk w panelu bocznym |
| `app_pages/obsluga.py` | `/obsluga` | pracownik | pole hasła; po zalogowaniu zakładki „Kambuz” (ze statusami i przyciskami zmiany), „Statystyki”, „O twórcach” i przycisk „Wyloguj” |
| `app_pages/tablica.py` | `/tablica` | klienci przy kasie | dwie kolumny „W realizacji” i „Do odbioru” z dużymi numerami zamówień; bez hasła, bez panelu bocznego i bez przycisków |

Kiosk nie ma linku do strony obsługi ani do tablicy - pracownik wpisuje adres `…/obsluga` sam (decyzja 2026-12-06), a tablicę otwiera się na ekranie przy kasie pod `…/tablica` (decyzja 2026-12-07); strona obsługi ma link „Wróć do kiosku” (`st.page_link`).

**Kambuz ze statusami (W9.4):** kafelek zamówienia pokazuje numer, godzinę, status i pozycje; przy „W realizacji” przycisk „Do odbioru”, przy „Do odbioru” przyciski „Zrealizowano” i „Cofnij do realizacji”. Przycisk woła `Galley.change_status(numer, …)`; po kliknięciu fragment Kambuza rysuje się od nowa. Kambuz odświeża się dalej co 10 s (nowe zamówienia z kiosków).

**Tablica zamówień (W9.16-9.18):** `@st.fragment(run_every="5s")` czyta `Galley.with_status()` dla obu statusów i pokazuje numery dużą czcionką (od najstarszego); pusta kolumna - krótki napis zamiast numerów. Tablica nic nie zmienia - tylko czyta stan wspólny z `shared_resources()`.

**Hasło obsługi (W9.12-9.15, N13):**

- Jedno wspólne hasło, bez kont. W `st.secrets` jest tylko jego skrót: sekcja `[obsluga]`, klucz `haslo`, format `pbkdf2_sha256$<iteracje>$<sól hex>$<skrót hex>`.
- Logika w `czarna_tawerna/interfejs/haslo.py` (bez Streamlita, z testami): `hash_password(haslo, sol=None, iteracje=600_000) -> str` i `check_password(haslo, zapisany) -> bool` (`hashlib.pbkdf2_hmac` + `hmac.compare_digest`; uszkodzony zapis → `False`). Uruchomiony jako `python -m czarna_tawerna.interfejs.haslo` pyta o hasło (`getpass`) i wypisuje skrót do wklejenia w Secrets.
- `obsluga.py` czyta skrót z `st.secrets`; brak pliku lub klucza → `st.info` z instrukcją (W9.14). Poprawne hasło ustawia `st.session_state.obsluga_zalogowana = True` (do końca sesji przeglądarki albo „Wyloguj”).
- `.streamlit/secrets.toml.example` (w repozytorium) pokazuje format; prawdziwy `.streamlit/secrets.toml` jest w `.gitignore`. Na Streamlit Community Cloud skrót wpisuje się w Settings → Secrets.
- Bez blokady po nieudanych próbach i bez kont - to kiosk projektu studenckiego (decyzja 2026-12-06).
- **ZIP do oddania** (N7, decyzja 2026-12-06) zawiera `.streamlit/secrets.toml` ze skrótem hasła, a hasło podaje sprawozdanie (punkt 3.6) - prowadzący uruchamia projekt z ZIP-a i bez tego nie zobaczyłby Kambuza i Statystyk. Hasła nie ma w README, bo README jest też w publicznym repozytorium.

### Kiosk

- **Kafelek pozycji:** przycisk „Do koszyka” przy pozycji bez dodatków dodaje ją od razu; przy pozycji z dodatkami otwiera okno `st.dialog` „Dobierz łupy” z polem liczby sztuk (0-5) dla każdego dodatku z grupy, ilością i ceną produktu przeliczaną po każdej zmianie (W9.8).
- **Koszyk** (panel boczny): każda pozycja z opisem z dodatkami, ilością, wartością i przyciskiem „Usuń”; pole kodu z przyciskami „Zastosuj” i „Usuń kod” (błędny kod → `st.error`); podsumowanie: wartość koszyka, każdy rabat z opisem, łączny rabat, **do zapłaty** (W9.9); przycisk „Zamawiam” nieaktywny przy pustym koszyku (W9.10). Po złożeniu - `st.success` z numerem oraz datą i godziną (W0.3).
- **Zakładki kiosku:** tylko kategorie menu. „Kambuz”, „Statystyki” i „O twórcach” są na stronie obsługi; Kambuz i Statystyki pokazują stan wspólny dla wszystkich kiosków.
- Strony dalej nie liczą cen ani rabatów - pokazuje wyniki metod `Product`, `Order` i obserwatorów.

## Dane

### `dane/menu.json`

```json
{
  "dodatki": [
    {"id": "shot_espresso", "nazwa": "Shot espresso", "cena": 4, "grupy": ["kawy"]},
    {"id": "syrop_smakowy", "nazwa": "Syrop smakowy", "cena": 3, "grupy": ["kawy", "tortuga", "zimne"]},
    {"id": "dodatkowy_ser", "nazwa": "Dodatkowy ser", "cena": 3, "grupy": ["wytrawne"]}
  ],
  "kategorie": [
    {"id": "kawy", "nazwa": "Kawy z ładowni", "dodatki": "kawy", "pozycje": ["…"]},
    {"id": "prowiant", "nazwa": "Prowiant z kambuza", "dodatki": "wytrawne", "pozycje": [
      {"id": "owsianka_majtka", "typ": "danie", "nazwa": "Owsianka Majtka",
       "opis": "…", "cena": 16, "dodatki": "slodkie"}
    ]}
  ]
}
```

Dodatki (W3.1, ceny w zł):

| `kawy` | `tortuga` | `zimne` | `wytrawne` | `slodkie` |
|---|---|---|---|---|
| Mleko roślinne 3 | Miód 2 | Mięta 1 | Dodatkowy ser 3 | Bita śmietana 3 |
| Mleko bez laktozy 2 | Plaster pomarańczy 1 | Plaster limonki 1 | Dodatkowe jajko 4 | Kulka lodów 5 |
| Shot espresso 4 | Laska cynamonu 1 | Mrożone owoce 3 | Awokado 5 | Sos karmelowy 2 |
| Syrop smakowy 3 | Imbir 2 | Syrop smakowy 3 | Łosoś 7 | Sos czekoladowy 2 |
| Bita śmietana 3 | Syrop smakowy 3 | | Sos Korsarza (ostry) 2 | Owoce sezonowe 4 |
| Pianki marshmallow 2 | Cukier trzcinowy 0,50 | | Bekon 5 | Orzechy 3 |
| Cukier trzcinowy 0,50 | | | | Złoty pył 2 |

Dodatki wspólne są w pliku raz, z kilkoma grupami: syrop smakowy (`kawy`, `tortuga`, `zimne`), cukier trzcinowy (`kawy`, `tortuga`), bita śmietana (`kawy`, `slodkie`) - razem 26 różnych dodatków. Napoje z Tortugi i zimne trunki celowo nie mają mleka ani shotu espresso (zmiana po pierwszych testach na żywo, 2026-12-06).

Grupy kategorii: kawy z ładowni → `kawy`; napoje z Tortugi → `tortuga`; zimne trunki → `zimne`; prowiant → `wytrawne` (Owsianka Majtka, Rogalik Sternika → `slodkie`); skarby z kufra → `slodkie`.

### `dane/rabaty.json`

```json
{
  "rabat_za_kwote": {"typ": "prog", "prog": 150, "procent": 10},
  "kody": [
    {"typ": "kod_procentowy", "kod": "AHOJ15", "procent": 15},
    {"typ": "kod_kwotowy", "kod": "SKARB10", "kwota": 10}
  ]
}
```

Kwoty (`prog`, `kwota`) w zł, zamieniane na grosze funkcją `pln()`. Opisy rabatów tworzą klasy, np. „Rabat za zamówienie od 150 zł (−10%)”, „Kod AHOJ15 (−15%)”, „Kod SKARB10 (−10 zł)”.

### `dane/historia/zamowienia.jsonl`

Jeden wiersz na złożone zamówienie, kwoty w groszach:

```json
{"numer": "CT-2026-0001", "data": "2026-12-06T14:35:12", "pozycje": [{"id": "latte_bosmana", "nazwa": "Latte Bosmana", "ilosc": 1, "dodatki": [{"id": "shot_espresso", "nazwa": "Shot espresso", "sztuk": 2}], "wartosc": 2300}], "wartosc": 2300, "rabaty": [{"opis": "Kod AHOJ15 (−15%)", "kwota": 345}], "do_zaplaty": 1955}
```

Katalog `dane/historia/` jest w `.gitignore` i poza ZIP-em (N7, N12); `Logbook` tworzy go, gdy nie istnieje. Zapis pod `threading.Lock` (kilka kiosków naraz).

## Obsługa błędów

| Sytuacja | Wyjątek |
|---|---|
| nieznany typ pozycji lub rabatu w JSON | `ValueError` |
| ilość < 1 | `ValueError` |
| usuwanie pozycji, której nie ma w koszyku | `ValueError` |
| brak pozycji lub dodatku o podanym `id` | `KeyError` |
| dodatek z innej grupy niż pozycja, więcej niż 5 sztuk jednego dodatku | `ValueError` |
| nieznany kod rabatowy | `ValueError` |
| procent rabatu spoza 1-100, ujemna kwota lub próg | `ValueError` |
| złożenie pustego zamówienia | `ValueError` |
| zmiana lub ponowne złożenie złożonego zamówienia | `ValueError` |
| zmiana statusu zamówienia niezłożonego, zrealizowanego albo z przeskokiem statusu | `ValueError` |
| zmiana statusu zamówienia, którego nie ma w Kambuzie (np. już zrealizowanego) | `KeyError` |

Interfejs pokazuje komunikat wyjątku przez `st.error` tam, gdzie błąd zależy od klienta (kod rabatowy); pozostałym zapobiega (limity pól, nieaktywny przycisk).

## Strategia testów

- pytest, testy w `tests/` - po jednym pliku na pakiet: `test_menu.py`, `test_personalizacja.py` (nowy), `test_zamowienia.py`, `test_obserwatorzy.py` (nowy), `test_tawerna.py`.
- Fixture'y w `tests/conftest.py`: `menu` (prawdziwy `dane/menu.json`), `zasoby` (`open_tavern` z historią w `tmp_path`) i `tawerna`.
- Etap 2 zostawił 12 testów; etap 3 dodaje 22, a statusy (2026-12-07) - kolejne 6 (razem 40, wymagane co najmniej 14 - N6):

  | Plik | Nowe testy |
  |---|---|
  | `test_personalizacja.py` | cena z jednym dodatkiem; z kilkoma różnymi i powtórzonymi naraz (+ opis „2× …”); dodatek z innej grupy odrzucony; szósta sztuka odrzucona |
  | `test_menu.py` | dodatki z grupy kategorii lub pozycji (nadpisanie dla owsianki); dodatek wspólny dla kilku grup, Tortuga i zimne trunki bez mleka i shotu |
| `test_zamowienia.py` | kod procentowy; kod kwotowy; rabat za kwotę poniżej i od progu; łączenie progu z kodem (160 zł → 122,40 zł); błędny kod w katalogu; do zapłaty nie poniżej 0 zł; złożenie nadaje numer i datę; złożenie pustego zamówienia odrzucone; zmiana złożonego zamówienia odrzucona; powiadamianie obserwatora (testowego) o kolejnych zdarzeniach; **statusy:** złożone zamówienie ma status „W realizacji”, przejścia do „Do odbioru” i „Zrealizowano” oraz cofnięcie; przeskok, zmiana po „Zrealizowano” i zmiana niezłożonego odrzucone; zmiana statusu powiadamia obserwatorów (`ZMIENIONO_STATUS`) |
  | `test_obserwatorzy.py` | Kambuz dostaje złożone zamówienie; Dziennik zapisuje rekord do pliku, a numeracja i statystyki po ponownym otwarciu kontynuują z historii; **statusy:** Kambuz zmienia status po numerze i dzieli zamówienia na kolumny tablicy (`with_status`), zrealizowane znika z Kambuza; nieznany numer → `KeyError` |
  | `test_haslo.py` | poprawne hasło przyjęte, błędne i uszkodzony zapis odrzucone; ta sama treść daje różne skróty (losowa sól) |
| `test_tawerna.py` | błędny kod nie zmienia rabatów zamówienia; po złożeniu zaczyna się nowe, puste zamówienie z tymi samymi obserwatorami |

- Testy sprawdzają konkretne kwoty w groszach i konkretne numery (N6); daty podawane jawnie (`chwila`), żeby wynik nie zależał od zegara.
- Styl PEP 8: `pycodestyle czarna_tawerna app.py app_pages tests`.

## Etap 3 - materiał do rozdziału 3 sprawozdania

- **3.1 Diagram klas** - przegląd wszystkich klas bez pól i metod (`diagram_klas_etap3.png`; pełny diagram z polami był na A4 nieczytelny) oraz po jednym diagramie z polami i metodami na wzorzec w punktach 3.2-3.4 (`diagram_dekorator.png`, `diagram_strategia.png`, `diagram_obserwator.png`); źródła `.mmd` w `sprawozdanie/zasoby/`.
- **3.2 Dekorator** - sekcja „Decorator” wyżej: role, problem eksplozji klas (liczba wariantów), wielokrotny dodatek jako kilka warstw, gotowość na rozmiary.
- **3.3 Strategia** - sekcja „Strategy”: role, kod `applied_discounts()` bez `if` na rodzaj, kroki dodania nowego rabatu (klasa + `register` + wpis JSON) i dlaczego `Order` się nie zmienia.
- **3.4 Obserwator** - sekcja „Observer”: podmiot, obserwatorzy, zdarzenia, tabela obserwatorów, dodanie nowego bez zmiany `Order`; statusy zamówienia (tabela przejść) i Kambuz reagujący na `ZMIENIONO_STATUS`, tablica zamówień jako widok Kambuza.
- **3.5 Decyzje projektowe** - tabela niżej.
- **3.6 Zrzuty ekranu** - okno „Dobierz łupy” z ceną; koszyk z dodatkami, kodem i rabatem za kwotę; komunikat po złożeniu; strona obsługi (logowanie, „Kambuz” ze statusami i przyciskami, „Statystyki”) z hasłem do sprawdzenia; tablica zamówień z numerami w obu kolumnach; fragment `zamowienia.jsonl`; wynik `pytest -v`. Skrypt `sprawozdanie/narzedzia/zrzuty_etap3.py`.

### Decyzje projektowe etapu 3

| Decyzja | Uzasadnienie | Rozważane alternatywy |
|---|---|---|
| dodatek jako dekorator jednej sztuki, powtórzenie = kolejna warstwa | jedna klasa dekoratora obsługuje dowolne kombinacje i powtórzenia; cena liczy się sama przez złożenie warstw | dekorator z polem `sztuk` - mniej warstw, ale dwie drogi na to samo; osobne klasy na kombinacje - eksplozja klas |
| pięć grup dodatków, grupa pozycji z kategorii z możliwością nadpisania, dodatek z listą grup | prosta reguła dla klienta, wyjątki (owsianka, rogalik) bez zmiany kodu; dodatek wspólny (syrop, bita śmietana) jest w pliku raz i liczy się w statystykach razem | trzy grupy (pierwsza wersja) - do grogu i lemoniady pasowało mleko i shot espresso; osobny wpis dodatku w każdej grupie - powtórzone dane i rozbite statystyki; lista dopasowań przy każdym dodatku (jak w poczekalni) - trudniejsza w utrzymaniu |
| `Order` istnieje od początku sesji i zawiera koszyk | instrukcja wymaga powiadomień o dodaniu pozycji i zmianie rabatu, więc podmiot musi istnieć przed złożeniem | zamówienie tworzone z koszyka dopiero przy „Zamawiam” (poczekalnia) - wtedy nie ma kogo obserwować przed złożeniem |
| dwie strategie w zamówieniu (rabat za kwotę, kod) w stałej kolejności | spełnia regułę „kody się nie łączą, kod łączy się z rabatem za kwotę” bez `if` na rodzaj | lista dowolnych strategii - łatwo złożyć dwa kody; jedna strategia łącząca - dodatkowa klasa i wzorzec spoza ustalonej czwórki |
| kody rabatowe w `dane/rabaty.json` tworzone przez fabrykę z rejestrem | nowy kod bez zmiany kodu, nowy rodzaj rabatu bez zmiany istniejących klas; ta sama fabryka co dla menu | kody zapisane w kodzie; `if`/`match` po polu `typ` |
| numer `CT-RRRR-NNNN`, licznik bez zerowania odtwarzany z historii | czytelny dla klienta, unikalny „po wieki”, bez osobnego pliku licznika | numer od 1 w każdej sesji - powtarzałby się; licznik zerowany co rok - ryzyko pomyłki przy zmianie roku |
| historia w JSON Lines, statystyki odtwarzane z historii | dopisywanie jednego wiersza bez przepisywania pliku; jedno źródło prawdy | jeden plik JSON - trzeba go przepisywać przy każdym zamówieniu; osobny plik statystyk - dwa źródła mogą się rozjechać; baza danych - zbędna przy tej skali |
| obserwatorzy i numeracja we wspólnym obiekcie (`st.cache_resource`), zamówienie w sesji | jedna kuchnia i jedna historia dla wszystkich kiosków, ale każdy klient ma swój koszyk | obserwatorzy w sesji - każdy kiosk miałby własną kuchnię |
| osobna strona obsługi `/obsluga` z jednym wspólnym hasłem, bez linku w kiosku | klient widzi tylko menu i koszyk; kuchnia i statystyki sprzedaży nie są dla klientów; jedno hasło wystarcza w małej tawernie i na pokazie | zakładki w kiosku (pierwsza wersja) - każdy klient widział utarg; konta pracowników z rolami - niepotrzebne przy jednej obsłudze; logowanie kontem Google (`st.login`) - nowa biblioteka i konfiguracja OAuth poza technologią z etapu 1 |
| hasło jako skrót PBKDF2 w `st.secrets` | hasło nie trafia do repozytorium ani do kodu; skrót z solą, porównanie odporne na pomiar czasu | hasło otwartym tekstem w kodzie lub w Secrets - widać je po wycieku pliku lub w repozytorium |
| pamięć zasobów zależna od wersji plików (`data_version()`) | po wdrożeniu zmiany w danych lub logice kiosk sam pokazuje nową wersję - bez tego Streamlit Cloud oddawał menu sprzed zmiany grup dodatków (2026-12-06) | ręczny restart aplikacji po każdym wdrożeniu; `ttl` w `st.cache_resource` - okresowo gubiłby Kambuz także bez zmian |
| trzy statusy (W realizacji, Do odbioru, Zrealizowano) jako enum ze słownikiem dozwolonych przejść; cofnięcie o jeden krok z „Do odbioru” | tyle potrzebuje kuchnia i klient przy kasie; słownik przejść zamienia regułę na dane, bez łańcucha `if`; cofnięcie naprawia pomyłkę obsługi (decyzja 2026-12-07) | pięć statusów z anulowaniem (poczekalnia) - opłacanie jest poza kioskiem; wzorzec State - spoza ustalonych czterech (N3) i za ciężki na trzy statusy; dowolna zmiana statusu bez reguł - można by „odrealizować” wydane zamówienie |
| tablica zamówień jako osobna strona bez hasła, czytająca listę z Kambuza | ekran przy kasie pokazuje tylko numery, więc nie ma czego chronić; jedna lista zamówień dla kuchni i tablicy - nie mogą się rozjechać | zakładka w kiosku - klient przy kiosku nie potrzebuje tablicy; osobny obserwator tablicy - druga lista tych samych zamówień; tablica z hasłem - ekran publiczny i tak pokazuje ją wszystkim |
| statusy tylko w pamięci aplikacji | po restarcie kuchnia i tak zaczyna od nowa, a kod zostaje prosty; historia i statystyki są w pliku (decyzja 2026-12-07) | zapisywanie zmian statusu w historii i odtwarzanie Kambuza - więcej kodu i testów przy rzadkich restartach |
| obserwatorzy w osobnym pakiecie `obserwatorzy` | `Order` nie importuje obserwatorów (W7.2); logika testowalna bez Streamlita | obserwatorzy w `interfejs` - mieszaliby logikę z warstwą sesji |

## Etap 2 - materiał do rozdziału 2 sprawozdania

### Diagram klas (2.1)

Model klas etapu 2 (menu, fabryka, koszyk, `Tavern`) - `sprawozdanie/zasoby/diagram_klas_etap2.png`.

### Fabryka w projekcie (2.2)

- **Role klas:** `MenuItemFactory` - tworzy obiekt wg pola `typ`; `MenuItem` - wspólny abstrakcyjny typ produktów fabryki; `Drink`, `Dish` - konkretne produkty; `load_menu()` - klient fabryki, który nie zna konkretnych klas.
- **Nowe danie lub kategoria:** wpis w `dane/menu.json` - bez zmiany kodu (W1.7).
- **Nowy rodzaj pozycji:** nowa podklasa `MenuItem` i `fabryka.register("typ", konstruktor)` - bez zmiany fabryki ani `load_menu()` (W1.5).
- **Interfejs:** `app.py` nie wywołuje konstruktorów pozycji; dostaje gotowe obiekty z `Tavern.menu` i dodaje je do koszyka przez `Tavern.add_to_cart(id)` (W1.6).

### Oddzielenie logiki od interfejsu (2.3)

- Pakiet `czarna_tawerna` nie importuje Streamlita (N2); można go testować i uruchomić bez interfejsu.
- `app.py` tylko wyświetla dane i wywołuje metody `Tavern` i `Cart`; nie liczy cen ani nie sprawdza reguł (wartość pozycji i koszyka liczą `CartItem.value()` i `Cart.total()`).
- `Tavern` trzymana jest w `st.session_state`, żeby koszyk przetrwał przeładowania Streamlita (W9.2).
- Menu to kafelki w zakładkach kategorii (zdjęcie, nazwa, opis, cena, ilość, przycisk „Do koszyka”). Zdjęcie dobiera `app.py` po `id` pozycji (`dane/zdjecia/<id>.jpg`, w razie braku `brak.jpg`) - to sprawa prezentacji, więc model `MenuItem` nie ma pola ze zdjęciem (W9.5, W9.6).
- Zakładka „O twórcach” to ostatnia zakładka `st.tabs`; dane zespołu są stałą w `app.py` (to treść prezentacji, nie logika) (W9.7).
- Błędy logiki to wyjątki (`ValueError`, `KeyError`); interfejs nie dopuszcza do błędnych akcji (pole ilości przyjmuje tylko 1-20, usuwanie dotyczy pozycji widocznej w koszyku).

### Decyzje projektowe (2.4)

| Decyzja | Uzasadnienie | Rozważane alternatywy |
|---|---|---|
| kwoty w groszach (`int`), ceny w JSON w zł zamieniane funkcją `pln()` | dokładne dodawanie i mnożenie, prosty typ, łatwe testy (N5) | `float` - błędy zaokrągleń; `Decimal` - dokładny, ale trzeba pilnować kontekstu i konwersji przy każdej operacji |
| menu w pliku `dane/menu.json` | zmiana karty bez zmiany kodu (W1.7) | menu zapisane w kodzie; baza danych - zbędna przy tej skali |
| pakiety wg ról w zespole, zależności w jedną stronę | każda osoba ma swój pakiet, brak cykli importów | jeden moduł logiki; podział wg warstw technicznych |
| fabryka prosta z rejestrem typów | jedno miejsce wybiera klasę po polu `typ`; nowe typy bez zmiany fabryki (Open/Closed) | `if`/`match` po polu `typ` w `load_menu()` - każdy nowy typ zmienia ten kod; klasyczny Factory Method - sztuczna hierarchia twórców; Abstract Factory - brak rodzin produktów |
| `Tavern` w `st.session_state` | Streamlit uruchamia skrypt od nowa przy każdej akcji | zmienne globalne modułu - wspólne dla wszystkich sesji |
| `Cart` z listą `CartItem` (pozycja + ilość), usuwanie po tożsamości wpisu | każde dodanie to osobny wiersz, który klient może usunąć; gotowe na kolejne etapy, w których ta sama pozycja z innymi dodatkami będzie osobnym wierszem | słownik `id → ilość` - prostszy, ale nie odróżni wariantów produktu |
| zakres kodu ograniczony do etapu 2, reszta w poczekalni | kod oddawany w etapie odpowiada jego instrukcji; prostszy do opisania i obrony | zostawienie gotowych funkcji kolejnych etapów w projekcie |

### Zrzuty ekranu (2.5)

- kiosk z menu (zakładki kategorii) i koszykiem z kilkoma pozycjami i wartością koszyka - `sprawozdanie/zasoby/zrzut_kiosk_menu_koszyk.png`,
- wynik `pytest -v` (wszystkie testy przechodzą) - `sprawozdanie/zasoby/zrzut_pytest.png`.

Obrazki odtwarzają skrypty z `sprawozdanie/narzedzia/` (opis w tamtejszym `README.md`) - po zmianach w kodzie trzeba je wygenerować ponownie.

## Otwarte decyzje

- Zakres etapu 4 - po publikacji instrukcji; wtedy decyzja, które elementy wracają z poczekalni (paragon PDF, rozmiary). Statusy i tablica są już w etapie 3 w uproszczonej postaci (decyzja 2026-12-07); kod statusów z poczekalni nie wraca.
- Program lojalnościowy (Karta Załogi) i zestawy - czy wracają.
