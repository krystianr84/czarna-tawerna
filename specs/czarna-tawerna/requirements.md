# Wymagania - Czarna Tawerna

Specyfikacja prowadzona metodą Spec-Driven Development: **wymagania** (ten plik) → [projekt](design.md) → [zadania](tasks.md).

Status: ustalenia z etapów 1-3. Instrukcja etapu 4 nie została jeszcze opublikowana, więc wymagania będą uzupełniane. Przypisanie wymagań do etapów - w sekcji „Wymagania etapów”.

**Stan kodu (2026-12-07):** projekt zawiera zakres etapów 2 i 3 (W0, W1, W3, W4, W5, W6, W7, W9, N13); 40 testów. Wymagania oznaczone „(poczekalnia)” są zaprojektowane i zaimplementowane w `../Projekt_poczekalnia/` (opis w `POCZEKALNIA.md`) i wrócą do projektu w etapie, którego instrukcja je obejmie.

## Notacja EARS

Kryteria akceptacji zapisano w notacji EARS (Easy Approach to Requirements Syntax). Każde kryterium ma etykietę typu:

| Etykieta | Kiedy obowiązuje | Szablon |
|---|---|---|
| `[Ubiquitous]` | zawsze | System POWINIEN … |
| `[Event-driven]` | po zdarzeniu | GDY …, system POWINIEN … |
| `[State-driven]` | dopóki trwa stan | PODCZAS …, system POWINIEN … |
| `[Unwanted]` | przy błędzie lub niepożądanej sytuacji | JEŚLI …, TO system POWINIEN … |
| `[Optional]` | tylko dla wybranych elementów | DLA …, system POWINIEN … |

## Wprowadzenie

Czarna Tawerna to tawerna-kawiarnia w klimacie pirackim. System działa jak kiosk samoobsługowy: klient przegląda menu, komponuje produkty z dodatków - „łupów”, wpisuje kod rabatowy, składa zamówienie, a kuchnia (Kambuz), dziennik zamówień i statystyki dowiadują się o nim automatycznie.

Źródła wymagań: instrukcje etapów 1-3 (`req/etap1.md`, `req/etap2.md`, `req/etap3.md`), wprowadzenie prowadzącego (`req/wprowadzenie.md`) i ustalenia zespołu (`dane_projektu.md`).

## Słownik

| Pojęcie | Znaczenie |
|---|---|
| Klient | osoba, która samodzielnie składa zamówienie w kiosku |
| Obsługa | pracownik tawerny (kasa, kuchnia), który zmienia status zamówienia w Kambuzie |
| Kiosk | samoobsługowe stanowisko zamówień, jak w McDonald's czy KFC |
| Strona obsługi | osobna strona dla pracowników pod adresem `/obsluga`, bez linku w kiosku, chroniona jednym wspólnym hasłem; zakładki Kambuz, Statystyki i O twórcach (W9.11-9.15) |
| Status zamówienia | etap realizacji złożonego zamówienia: W realizacji → Do odbioru → Zrealizowano (W6.7-6.9) |
| Pozycja menu | napój lub danie z karty, z ceną bazową |
| Rozmiar | rozmiar napoju: Szalupa 250 ml, Bryg 350 ml (+3 zł), Galeon 450 ml (+5 zł) (poczekalnia) |
| Łup (dodatek) | płatny dodatek do pozycji, np. shot espresso, dodatkowy ser |
| Grupa dodatków | kawy, napoje z Tortugi, zimne trunki, jedzenie wytrawne, jedzenie słodkie; pozycja ma jedną grupę, a dodatek może należeć do kilku grup (np. syrop smakowy) |
| Produkt | pozycja menu z wybranymi dodatkami (każdy dodatek może wystąpić kilka razy) |
| Koszyk | produkty wybrane przed złożeniem zamówienia |
| Zamówienie | bieżące zamówienie klienta: koszyk i rabaty; po złożeniu dostaje numer oraz datę i godzinę i nie można go już zmieniać |
| Rabat za kwotę | stały rabat 10% od zamówienia o wartości co najmniej 150 zł |
| Kod rabatowy | kod wpisywany przez klienta, np. `AHOJ15` (−15%) albo `SKARB10` (−10 zł); w zamówieniu najwyżej jeden |
| Obserwator | część systemu powiadamiana przez zamówienie o zdarzeniach: Kambuz, Dziennik pokładowy, Statystyki |
| Kambuz | ekran kuchni z listą złożonych zamówień do przygotowania |
| Dziennik pokładowy | historia złożonych zamówień zapisywana do pliku |
| Statystyki | podsumowanie sprzedaży (liczba zamówień, utarg, rabaty, najczęściej zamawiane pozycje i dodatki) |
| Tablica zamówień | ekran przy kasie pod adresem `/tablica`: numery zamówień „W realizacji” i „Do odbioru”; zamówienia zrealizowane z niej znikają (W9.16-9.18) |

## Wymagania funkcjonalne

### W0. Kiosk samoobsługowy (etap 3: menu → dodatki → koszyk → kod rabatowy → złożenie zamówienia)

**Historyjka:** Jako klient chcę sam złożyć zamówienie w kiosku, bez pomocy obsługi, tak jak w McDonald's czy KFC.

1. `[Ubiquitous]` System POWINIEN umożliwiać klientowi samodzielne przejście całej ścieżki zamówienia: przegląd menu → wybór dodatków → koszyk → kod rabatowy → złożenie zamówienia.
2. `[Ubiquitous]` System POWINIEN prowadzić klienta tak, żeby nie potrzebował pomocy obsługi ani instrukcji.
3. `[Event-driven]` GDY klient złoży zamówienie, system POWINIEN pokazać mu numer zamówienia oraz datę i godzinę złożenia.

### W1. Menu (rola 1 - Nawigator)

**Historyjka:** Jako klient chcę przeglądać menu podzielone na kategorie, żeby szybko znaleźć to, na co mam ochotę.

1. `[Event-driven]` GDY aplikacja startuje, system POWINIEN wczytać menu z pliku `dane/menu.json`.
2. `[Ubiquitous]` System POWINIEN pokazywać menu podzielone na kategorie (co najmniej 3 kategorie i 5 pozycji); obecnie 5 kategorii i 25 pozycji.
3. `[Ubiquitous]` System POWINIEN pokazywać przy każdej pozycji nazwę, krótki opis, cenę bazową i oznaczenia (np. „wege”, „ostre”).
4. `[Unwanted]` JEŚLI plik menu zawiera pozycję nieznanego typu, TO system POWINIEN zgłosić błąd z nazwą tego typu.
5. `[Ubiquitous]` System POWINIEN pozwalać dodać nowy rodzaj pozycji bez zmiany istniejącego kodu tworzącego pozycje.
6. `[Ubiquitous]` System POWINIEN tworzyć pozycje menu wyłącznie przez fabrykę; kod interfejsu NIE POWINIEN wywoływać konstruktorów pozycji (etap 2).
7. `[Ubiquitous]` System POWINIEN pozwalać dodać nową pozycję lub kategorię przez samą zmianę pliku `dane/menu.json`, bez zmiany kodu.

### W2. Rozmiary napojów (rola 2 - Kuk) (poczekalnia)

**Historyjka:** Jako klient chcę wybrać rozmiar napoju, żeby zamówić tyle, ile wypiję.

Etapy 1-3 nie wymagają rozmiarów, więc zostają w poczekalni. Projekt produktu w etapie 3 (W3.8) jest przygotowany na ich dodanie bez zmian w koszyku, zamówieniu i rabatach.

1. `[Ubiquitous]` System POWINIEN oferować napoje w rozmiarach Szalupa, Bryg i Galeon, z dopłatą zależną od rozmiaru.
2. `[Optional]` DLA pozycji z ograniczoną listą rozmiarów (Espresso Kapitana: tylko Szalupa i Bryg) system POWINIEN oferować tylko rozmiary z tej listy.
3. `[Unwanted]` JEŚLI klient nie wybierze rozmiaru napoju, TO system POWINIEN przyjąć najmniejszy dostępny rozmiar.
4. `[Unwanted]` JEŚLI dla dania (prowiant, desery) podano rozmiar, TO system POWINIEN odrzucić taki wybór.

### W3. Dodatki - łupy (rola 2 - Kuk) (etap 3)

**Historyjka:** Jako klient chcę dobrać dodatki do produktu, także kilka razy ten sam, żeby dopasować go do swojego gustu.

1. `[Ubiquitous]` System POWINIEN oferować co najmniej 6 dodatków w pięciu grupach: do kaw, do napojów z Tortugi, do zimnych trunków, do jedzenia wytrawnego i do jedzenia słodkiego; dodatki, ich ceny i grupy są w pliku `dane/menu.json` (obecnie 26 dodatków; w grupach 7, 6, 4, 6 i 7). Napoje z Tortugi i zimne trunki nie mają dodatków mlecznych ani shotu espresso (zmiana po pierwszych testach na żywo, 2026-12-06).
2. `[Ubiquitous]` System POWINIEN przypisywać pozycji grupę dodatków wg jej kategorii, a pozycja może wskazać w `dane/menu.json` inną grupę (Owsianka Majtka i Rogalik Sternika - dodatki słodkie).
3. `[Ubiquitous]` System POWINIEN pokazywać przy pozycji tylko dodatki, do których grup należy grupa tej pozycji; dodatek wspólny dla kilku grup (np. syrop smakowy, bita śmietana) jest w pliku jeden raz.
4. `[Ubiquitous]` System POWINIEN pozwalać łączyć dowolne dodatki z grupy pozycji i dodawać ten sam dodatek wielokrotnie, od 1 do 5 razy (np. 3× cukier trzcinowy, 2× shot espresso).
5. `[Event-driven]` GDY klient doda dodatek, system POWINIEN doliczyć jego cenę do ceny produktu, tyle razy, ile razy go wybrano.
6. `[Unwanted]` JEŚLI dodatek nie należy do grupy pozycji albo przekroczono limit 5 sztuk jednego dodatku, TO system POWINIEN odrzucić taki wybór z czytelnym komunikatem.
7. `[Ubiquitous]` System POWINIEN opisywać produkt nazwą i listą dodatków z liczbą sztuk, np. „Latte Bosmana + 2× Shot espresso, Syrop smakowy”.
8. `[Ubiquitous]` System POWINIEN liczyć cenę produktu tak, żeby dodanie nowego rodzaju dodatku albo rozmiaru (W2) nie wymagało zmian w koszyku, zamówieniu ani rabatach (wzorzec Decorator).

### W4. Koszyk (rola 3 - Kwatermistrz)

**Historyjka:** Jako klient chcę zebrać kilka produktów w koszyku, żeby zamówić je razem.

1. `[Event-driven]` GDY klient doda produkt z ilością, system POWINIEN umieścić go w koszyku.
2. `[Unwanted]` JEŚLI ilość jest mniejsza niż 1, TO system POWINIEN odrzucić pozycję.
3. `[Ubiquitous]` System POWINIEN pozwalać usunąć pozycję z koszyka.
4. `[Ubiquitous]` System POWINIEN pokazywać wartość każdej pozycji i sumę koszyka; produkty w koszyku są pokazane razem z dodatkami (etap 3).
5. `[Unwanted]` JEŚLI usuwana pozycja nie należy do koszyka, TO system POWINIEN zgłosić błąd i nie zmieniać koszyka.
6. `[Ubiquitous]` System POWINIEN liczyć wartość pozycji i sumę koszyka dokładnie, bez błędów zaokrągleń (N5), np. 1,10 zł + 2,20 zł = 3,30 zł.

### W5. Rabaty (rola 3 - Kwatermistrz) (etap 3)

**Historyjka:** Jako klient chcę wpisać kod rabatowy i skorzystać z rabatu za większe zamówienie, żeby zapłacić mniej.

1. `[Ubiquitous]` System POWINIEN mieć co najmniej 3 rodzaje rabatu poza brakiem rabatu: kod procentowy (np. `AHOJ15`: −15%), kod kwotowy (np. `SKARB10`: −10 zł) i rabat za kwotę (−10% od zamówienia o wartości co najmniej 150 zł).
2. `[Ubiquitous]` System POWINIEN wczytywać kody rabatowe i próg rabatu za kwotę z pliku `dane/rabaty.json`; nowy kod dodaje się samym wpisem w pliku.
3. `[State-driven]` PODCZAS gdy wartość koszyka wynosi co najmniej 150 zł, system POWINIEN automatycznie naliczać rabat za kwotę.
4. `[Event-driven]` GDY klient wpisze poprawny kod, system POWINIEN dołączyć go do zamówienia; wielkość liter i spacje na brzegach nie mają znaczenia.
5. `[Ubiquitous]` System POWINIEN dopuszczać w zamówieniu najwyżej jeden kod rabatowy; nowy poprawny kod zastępuje poprzedni, a klient może kod usunąć.
6. `[Unwanted]` JEŚLI klient wpisze nieistniejący kod, TO system POWINIEN pokazać komunikat o błędnym kodzie i nie zmieniać rabatów zamówienia.
7. `[Ubiquitous]` System POWINIEN łączyć kod rabatowy z rabatem za kwotę w ustalonej kolejności: najpierw rabat za kwotę od wartości koszyka, potem kod od kwoty pomniejszonej o ten rabat (np. 160 zł → −16 zł → 144 zł → kod −15% → −21,60 zł → do zapłaty 122,40 zł).
8. `[Unwanted]` JEŚLI rabaty przekraczają wartość zamówienia, TO system POWINIEN ustalić kwotę do zapłaty na 0 zł.
9. `[Event-driven]` GDY zmieni się zawartość koszyka lub kod rabatowy, system POWINIEN przeliczyć i pokazać wartość koszyka, każdy naliczony rabat z opisem, łączną kwotę rabatu i kwotę do zapłaty.
10. `[Ubiquitous]` System NIE POWINIEN sprawdzać rodzaju rabatu instrukcjami warunkowymi w kodzie liczącym kwotę do zapłaty; nowy rodzaj rabatu dodaje się nową klasą, bez zmian w istniejącym kodzie (wzorzec Strategy).

### W6. Zamówienie (rola 3 - Kwatermistrz) (etap 3)

**Historyjka:** Jako klient chcę złożyć zamówienie i dostać jego numer.

1. `[Ubiquitous]` System POWINIEN prowadzić bieżące zamówienie od początku sesji: produkty dodawane do koszyka i kod rabatowy należą do tego zamówienia.
2. `[Event-driven]` GDY klient złoży zamówienie, system POWINIEN nadać mu numer w formacie `CT-RRRR-NNNN` (rok złożenia i kolejny numer, np. `CT-2026-0001`) oraz datę i godzinę złożenia.
3. `[Ubiquitous]` System POWINIEN numerować zamówienia bez zerowania licznika - także po zmianie roku i po ponownym uruchomieniu aplikacji (ostatni numer odczytany z historii, W7.4).
4. `[Unwanted]` JEŚLI koszyk jest pusty, TO system POWINIEN uniemożliwić złożenie zamówienia (nieaktywny przycisk w interfejsie, błąd w logice).
5. `[Unwanted]` JEŚLI ktoś próbuje zmienić złożone zamówienie (dodać lub usunąć produkt, zmienić kod rabatowy, złożyć je ponownie), TO system POWINIEN odrzucić tę zmianę.
6. `[Event-driven]` GDY zamówienie zostanie złożone, system POWINIEN rozpocząć nowe, puste zamówienie z tymi samymi obserwatorami.
7. `[Event-driven]` GDY zamówienie zostanie złożone, system POWINIEN nadać mu status „W realizacji” (decyzja 2026-12-07).
8. `[Ubiquitous]` System POWINIEN pozwalać obsłudze zmieniać status złożonego zamówienia o jeden krok: „W realizacji” → „Do odbioru” → „Zrealizowano”, a także cofnąć „Do odbioru” do „W realizacji” (pomyłka obsługi); „Zrealizowano” jest statusem końcowym.
9. `[Unwanted]` JEŚLI ktoś próbuje zmienić status zamówienia niezłożonego albo zrealizowanego lub przeskoczyć status (np. „W realizacji” → „Zrealizowano”), TO system POWINIEN odrzucić tę zmianę.

### W7. Powiadomienia o zamówieniu (rola 4 - Szyper; podmiot - rola 3) (etap 3)

**Historyjka:** Jako tawerna chcę, żeby kuchnia, dziennik zamówień i statystyki same dowiadywały się o zamówieniach, bez przepisywania ich przez obsługę.

1. `[Event-driven]` GDY w zamówieniu zostanie dodany lub usunięty produkt, zmieni się kod rabatowy, zamówienie zostanie złożone albo zmieni się jego status, system POWINIEN powiadomić o tym zdarzeniu wszystkich zarejestrowanych obserwatorów.
2. `[Ubiquitous]` System POWINIEN pozwalać podpiąć do zamówienia dowolnych obserwatorów tak, żeby zamówienie nie wiedziało, jacy obserwatorzy są do niego podłączeni; nowego obserwatora dodaje się bez zmian w klasie zamówienia (wzorzec Observer).
3. `[Event-driven]` GDY zamówienie zostanie złożone, Kambuz POWINIEN dopisać je do listy zamówień do przygotowania (numer, godzina, produkty z dodatkami i ilościami), widocznej na stronie obsługi (W9.11).
4. `[Event-driven]` GDY zamówienie zostanie złożone, Dziennik pokładowy POWINIEN dopisać je do pliku `dane/historia/zamowienia.jsonl` (numer, data i godzina, produkty z dodatkami, wartość, rabaty, kwota do zapłaty).
5. `[Event-driven]` GDY zamówienie zostanie złożone, Statystyki POWINNY uwzględnić je w podsumowaniu sprzedaży: liczba zamówień, utarg, łączna kwota rabatów, najczęściej zamawiane pozycje i dodatki.
6. `[Event-driven]` GDY aplikacja startuje, Statystyki POWINNY odtworzyć się z pliku historii, żeby obejmowały wszystkie zamówienia od początku działania tawerny.
7. `[Ubiquitous]` System POWINIEN dzielić Kambuz, Dziennik i Statystyki między wszystkie otwarte kioski (jedna kuchnia i jedna historia dla całej tawerny).
8. `[Event-driven]` GDY zamówienie zostanie złożone albo zmieni się jego status, Kambuz i tablica zamówień POWINNY pokazać aktualny status; zamówienie ze statusem „Zrealizowano” POWINNO zniknąć z obu.
9. `[Ubiquitous]` System POWINIEN trzymać statusy zamówień w pamięci aplikacji; po ponownym uruchomieniu Kambuz i tablica zaczynają od pustej listy, a historia i statystyki zostają (decyzja 2026-12-07).

### W8. Paragon PDF (rola 4 - Szyper) - planowane (poczekalnia)

**Historyjka:** Jako klient chcę dostać paragon, żeby mieć potwierdzenie zamówienia.

1. `[Event-driven]` GDY zamówienie zostanie złożone, system POWINIEN pozwolić pobrać paragon w formacie PDF.
2. `[Ubiquitous]` System POWINIEN umieszczać na paragonie numer zamówienia, produkty z dodatkami, ilości, ceny, sumę, rabaty z opisem i kwotę do zapłaty.
3. `[Ubiquitous]` System POWINIEN poprawnie wyświetlać polskie znaki na paragonie.

### W9. Interfejs: kiosk, strona obsługi i tablica zamówień (rola 4 - Szyper) (etap 2: W9.1-9.3, W9.5-9.7; etap 3: W9.4, W9.8-9.18)

**Historyjka:** Jako klient chcę obsługiwać kiosk w przeglądarce bez instrukcji.

1. `[Ubiquitous]` System POWINIEN mieć interfejs graficzny w Streamlit z trzema stronami: kiosk dla klienta (menu w zakładkach kategorii, koszyk w panelu bocznym), strona obsługi (W9.11) i tablica zamówień (W9.16).
2. `[State-driven]` PODCZAS jednej sesji przeglądarki system POWINIEN zachowywać bieżące zamówienie (koszyk i kod rabatowy) między przeładowaniami strony.
3. `[Ubiquitous]` System POWINIEN pokazywać kwoty w formacie „14,50 zł”.
4. `[Ubiquitous]` System POWINIEN pokazywać w Kambuzie status każdego zamówienia i przyciski zmiany statusu: „Do odbioru” przy zamówieniu w realizacji oraz „Zrealizowano” i „Cofnij do realizacji” przy zamówieniu do odbioru (etap 3, decyzja 2026-12-07).
5. `[Ubiquitous]` System POWINIEN pokazywać menu jako kafelki z grafiką poglądową pozycji; grafika to plik `dane/zdjecia/<id>.jpg`, a jej pochodzenie (generowanie AI) jest opisane w `dane/zdjecia/ZRODLA.md` i w sprawozdaniu (etap 2).
6. `[Unwanted]` JEŚLI dla pozycji nie ma pliku zdjęcia, TO system POWINIEN pokazać grafikę zastępczą `dane/zdjecia/brak.jpg` (dodanie pozycji nadal wymaga tylko zmiany `dane/menu.json`, W1.7).
7. `[Ubiquitous]` System POWINIEN mieć zakładkę „O twórcach” (ostatnią) z krótkim opisem projektu i kartami członków zespołu: imię i nazwisko, piracka rola, obszar w projekcie, a na dole obrazek załogi `dane/zdjecia/crew.png`; bez numerów albumów (etap 2). Od etapu 3 zakładka jest na stronie obsługi, nie w kiosku (decyzja 2026-12-06).
8. `[Event-driven]` GDY klient zmieni wybór dodatków przy pozycji, system POWINIEN od razu pokazać cenę produktu z dodatkami (etap 3).
9. `[Ubiquitous]` System POWINIEN mieć w koszyku pole kodu rabatowego oraz podsumowanie: wartość koszyka, naliczone rabaty, łączna kwota rabatu i kwota do zapłaty (etap 3).
10. `[State-driven]` PODCZAS gdy koszyk jest pusty, system POWINIEN pokazywać nieaktywny przycisk „Zamawiam” (etap 3).
11. `[Ubiquitous]` System POWINIEN mieć stronę obsługi pod adresem `/obsluga` z zakładkami „Kambuz” (zamówienia do przygotowania), „Statystyki” (podsumowanie sprzedaży) i „O twórcach”; kiosk nie pokazuje linku do tej strony ani tych zakładek (etap 3, decyzja 2026-12-06).
12. `[State-driven]` PODCZAS gdy w danej sesji przeglądarki nie podano poprawnego hasła obsługi, system POWINIEN pokazywać na stronie obsługi tylko pole hasła - bez loginu i kont pracowników (jedno wspólne hasło).
13. `[Unwanted]` JEŚLI podane hasło jest błędne, TO system POWINIEN pokazać komunikat „Błędne hasło” i nie wpuścić na stronę obsługi.
14. `[Unwanted]` JEŚLI hasło obsługi nie jest skonfigurowane, TO system POWINIEN pokazać na stronie obsługi informację, jak je ustawić, zamiast błędu; kiosk działa normalnie.
15. `[Event-driven]` GDY pracownik kliknie „Wyloguj”, system POWINIEN zamknąć dostęp do strony obsługi w tej sesji.
16. `[Ubiquitous]` System POWINIEN mieć tablicę zamówień dla klientów pod adresem `/tablica` - bez hasła i bez linku w kiosku - z dwiema kolumnami „W realizacji” i „Do odbioru”, w których są tylko numery zamówień, pisane dużą czcionką (etap 3, decyzja 2026-12-07).
17. `[State-driven]` PODCZAS gdy tablica zamówień jest otwarta, system POWINIEN odświeżać ją sam co 5 sekund; Kambuz odświeża się co 10 sekund (W9.11).
18. `[Event-driven]` GDY obsługa zmieni status zamówienia, system POWINIEN pokazać zmianę na tablicy przy najbliższym odświeżeniu; zamówienie zrealizowane znika z tablicy.

## Wymagania niefunkcjonalne

| Nr | Wymaganie |
|---|---|
| N1 | Python 3.10+, Streamlit, pytest, fpdf2 - technologia zadeklarowana w etapie 1, bez zmian w kolejnych etapach. |
| N2 | Logika jest oddzielona od interfejsu: pakiet `czarna_tawerna` nie importuje Streamlita. |
| N3 | Stosujemy tylko wzorce Fabryka (fabryka prosta z rejestrem typów, ang. Simple Factory), Decorator, Strategy i Observer (decyzja zespołu; wariant fabryki ustalony 2026-11-02, zadanie 8.2). |
| N4 | Kod przestrzega zasad SOLID od początku; klasy abstrakcyjne przez `ABC` i `@abstractmethod`. W końcowej wersji zasady SOLID są wskazane w kodzie. |
| N5 | Kwoty są liczone w groszach (`int`), żeby uniknąć błędów zaokrągleń typu `float` (np. `1.10 + 2.20 = 3.3000000000000003`); rabaty procentowe zaokrągla się w dół do pełnego grosza. |
| N6 | Każda część ma testy jednostkowe pytest; wszystkie testy przechodzą. Od etapu 2 co najmniej 6 testów logiki (fabryka, koszyk, przypadki błędne); od etapu 3 łącznie co najmniej 14 testów, w tym ceny produktów z dodatkami (także kilkoma naraz), kwoty po każdym rabacie (także błędny kod), składanie zamówienia (także pustego), powiadamianie obserwatorów oraz zmiany statusu (także niedozwolone). Każdy test sprawdza konkretny wynik, a nie tylko brak wyjątku. |
| N7 | Archiwum do oddania (od etapu 2) nie zawiera `.venv/`, `__pycache__/` ani plików tymczasowych; od etapu 3 nie zawiera też historii zamówień (`dane/historia/`). Od etapu 3 zawiera `.streamlit/secrets.toml` ze skrótem hasła strony obsługi, a samo hasło podaje sprawozdanie - żeby prowadzący mógł obejrzeć Kambuz i Statystyki (W9.11). |
| N8 | Każda osoba z zespołu rozumie cały kod i potrafi go obronić. |
| N9 | `README.md` zawiera imiona, nazwiska i numery albumów całego zespołu oraz polecenia instalacji zależności, uruchomienia aplikacji i uruchomienia testów; zależności są w `requirements.txt` (etap 2). |
| N10 | Nazwy klas, metod i funkcji są po angielsku, a styl kodu zgodny z PEP 8 (etap 2). Decyzja zespołu (2026-11-02): zmieniamy tylko te nazwy; pakiety, pliki, atrybuty, parametry, zmienne, stałe enumów, klucze JSON, nazwy testów, komentarze i teksty interfejsu zostają po polsku. PEP 8 sprawdza `pycodestyle` (konfiguracja w `setup.cfg`: linie do 99 znaków, komentarze i docstringi do 72 - limit dopuszczony przez PEP 8). Wymaganie dotyczy kodu aplikacji i testów; generator sprawozdania to narzędzie spoza archiwum do oddania. |
| N11 | Sprawozdanie rośnie z etapami: w każdym etapie dochodzi nowy rozdział, a poprzednie są poprawiane wg uwag prowadzącego; oddaje się je jako PDF. |
| N12 | Historia zamówień jest zapisywana w pliku tekstowym JSON Lines (jedno zamówienie w wierszu), bez bazy danych; katalog `dane/historia/` jest poza repozytorium i archiwum do oddania; testy zapisują historię do katalogu tymczasowego, nie do `dane/historia/` (etap 3). |
| N13 | Hasło obsługi nie jest zapisane otwartym tekstem: w `st.secrets` (klucz `haslo` w sekcji `[obsluga]`) jest tylko skrót PBKDF2-SHA256 z losową solą; lokalnie w `.streamlit/secrets.toml` (poza repozytorium), na Streamlit Community Cloud w ustawieniach aplikacji (Secrets). Porównanie skrótów przez `hmac.compare_digest`; skrót tworzy `python -m czarna_tawerna.interfejs.haslo` (etap 3). |

## Wymagania etapów

Co z wymagań musi działać i być opisane w danym etapie. Kod w projekcie odpowiada zakresowi bieżącego etapu; wymagania późniejszych etapów czekają w poczekalni (`../Projekt_poczekalnia/`).

| Etap | Zakres z instrukcji | Wymagania | Sprawozdanie | Oddanie |
|---|---|---|---|---|
| 1 | zespół, technologia, koncepcja lokalu, wstępne menu | N1, N11 | strona tytułowa, rozdział 1 | `E1_Nazwisko_Imie_nralbumu.pdf` |
| 2 | menu i koszyk, fabryka, logika oddzielona od interfejsu, testy, README | W1, W4, W9.1-9.3, N2, N4, N5, N6, N9, N10 | rozdział 2 „Menu i koszyk”: diagram klas UML, fabryka w projekcie, oddzielenie logiki od interfejsu, decyzje projektowe z rozważanymi alternatywami, zrzuty ekranu (aplikacja i wynik testów); poprawki w rozdziale 1 | `E2_Nazwisko_Imie_nralbumu.zip` z kodem, testami, `README.md`, `requirements.txt` i `sprawozdanie.pdf` (rozdziały 1-2), bez plików tymczasowych (N7) |
| 3 (termin: koniec grudnia 2026) | dodatki (Decorator), rabaty (Strategy), składanie zamówienia, powiadomienia (Observer), co najmniej 14 testów; najpierw poprawki uwag do etapu 2 | W0, W3, W4.4, W5, W6, W7, W9.1-9.2, W9.4, W9.7-9.18, N6, N7, N12, N13 | rozdział 3 „Dodatki, rabaty i składanie zamówienia”: diagram klas uzupełniony o dodatki, rabaty, zamówienie i obserwatorów; Decorator, Strategy i Observer w projekcie; decyzje projektowe; zrzuty ekranu (produkt z dodatkami, koszyk z rabatem, złożenie zamówienia, efekt obserwatorów, w tym Kambuz ze statusami i tablica zamówień, wynik testów); poprawki w rozdziałach 1-2 | `E3_Nazwisko_Imie_nralbumu.zip` z kodem, testami, `README.md`, `requirements.txt` i `sprawozdanie.pdf` (rozdziały 1-3), bez plików tymczasowych i historii zamówień (N7) |
| 4 | po publikacji instrukcji | | | |

## Poza zakresem (na razie)

- Rozmiary napojów (W2) - przygotowane w projekcie produktu (W3.8), kod w poczekalni do czasu, aż obejmie je instrukcja.
- Statusy z poczekalni (Nowe, Opłacone, W przygotowaniu, Gotowe do odbioru, Wydane) i anulowanie zamówień - zastąpione trzema prostszymi statusami (W6.7-6.9, decyzja 2026-12-07); kod statusów z poczekalni nie wraca.
- Zapisywanie statusów w historii i odtwarzanie Kambuza i tablicy po ponownym uruchomieniu (W7.9).
- Konta i role pracowników - wystarcza jedno wspólne hasło obsługi (decyzja 2026-12-06).
- Program lojalnościowy (Karta Załogi) i zestawy - odłożone do instrukcji kolejnych etapów.
- Płatności, konta użytkowników i baza danych; trwała jest tylko historia zamówień w pliku (N12).
