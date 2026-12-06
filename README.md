# 🏴‍☠️ Czarna Tawerna

> *W czarnej tawernie nad urwiskiem stromej śmierci*<br>
> *Gdzie pirackie włóczęgi, lichwiarze, mordercy*<br>
> *Każdy kotwicę wbił w drewniany ołtarz baru*<br>
> *Brzęczą łańcuchy zardzewiałego koszmaru*
>
> \- Leniwiec, „Czarna tawerna”

System zamówień w pirackiej tawernie - projekt semestralny z przedmiotu **Programowanie obiektowe II** (Akademia Humanistyczno-Ekonomiczna w Łodzi, Informatyka, rok akademicki 2026/2027).

Aplikacja działa jak kiosk samoobsługowy w tawernie-kawiarni: klient przegląda menu, dobiera do pozycji dodatki („łupy”), wpisuje kod rabatowy i składa zamówienie, a kuchnia (Kambuz), dziennik zamówień i statystyki dowiadują się o nim same. Obsługa prowadzi zamówienie przez statusy, a klienci widzą swój numer na tablicy zamówień przy kasie.

> **Status:** etap 3 z 4 - dodatki, rabaty i składanie zamówienia.

**Chcesz uruchomić projekt?** Przejdź do sekcji [Uruchomienie z pliku ZIP](#uruchomienie-z-pliku-zip).

![Kiosk Czarnej Tawerny - menu w kafelkach i koszyk](sprawozdanie/zasoby/zrzut_kiosk_menu_koszyk.png)

## Spis treści

- [Uruchomienie z pliku ZIP](#uruchomienie-z-pliku-zip)
- [Funkcje](#funkcje)
- [Technologia](#technologia)
- [Praca z repozytorium (dla zespołu)](#praca-z-repozytorium-dla-zespołu)
- [Testy](#testy)
- [Konfiguracja](#konfiguracja)
- [Najczęstsze problemy](#najczęstsze-problemy)
- [Struktura projektu](#struktura-projektu)
- [Wzorce projektowe](#wzorce-projektowe)
- [Specyfikacja (Spec-Driven Development)](#specyfikacja-spec-driven-development)
- [Współpraca](#współpraca)
- [Autorzy](#autorzy)
- [Licencja i prawa](#licencja-i-prawa)

## Uruchomienie z pliku ZIP

Potrzebne są tylko **Python 3.10 lub nowszy** i internet przy pierwszym uruchomieniu. Git i konto GitHub nie są potrzebne.

### Windows 10/11

1. **Zainstaluj Pythona** (jeśli go nie masz): pobierz instalator z [python.org/downloads](https://www.python.org/downloads/), w pierwszym oknie **zaznacz „Add python.exe to PATH”** i kliknij „Install Now”.
2. **Rozpakuj ZIP:** kliknij plik prawym przyciskiem → **Wyodrębnij wszystkie…**. Nie uruchamiaj niczego z podglądu archiwum.
3. **Otwórz rozpakowany folder**, w którym leżą `app.py` i `uruchom.bat`.
4. **Kliknij dwukrotnie `uruchom.bat`.** Jeśli Windows ostrzeże o pliku z internetu, wybierz „Uruchom” albo „Więcej informacji → Uruchom mimo to”.
5. **Poczekaj.** Za pierwszym razem skrypt tworzy środowisko `.venv` i instaluje biblioteki, co trwa kilka minut. Potem kiosk otworzy się w przeglądarce; jeśli nie, wejdź na **http://localhost:8501**.

Nie zamykaj czarnego okna, dopóki korzystasz z kiosku. Aplikację zatrzymuje **Ctrl+C** albo zamknięcie tego okna. Kolejne uruchomienia to tylko krok 4 i trwają kilka sekund.

**Bez skryptu:** w rozpakowanym folderze kliknij prawym przyciskiem puste miejsce → **Otwórz w terminalu** i wpisz:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

Testy:

```powershell
.venv\Scripts\python -m pytest
```

### Linux i macOS

1. **Zainstaluj Pythona** (jeśli go nie masz): Ubuntu / Debian / Mint `sudo apt install python3 python3-venv`, Fedora `sudo dnf install python3`, Arch `sudo pacman -S python`, macOS - instalator z [python.org/downloads](https://www.python.org/downloads/macos/).
2. **Rozpakuj ZIP**, otwórz Terminal i przejdź do folderu, w którym leży `app.py` (np. `cd ~/Downloads/nazwa_folderu`).
3. **Zainstaluj biblioteki i uruchom kiosk:**

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   .venv/bin/python -m streamlit run app.py
   ```

Kiosk otworzy się w przeglądarce (albo wejdź na **http://localhost:8501**). Zatrzymanie: **Ctrl+C**. Następnym razem wystarczy ostatnie polecenie. Testy:

```bash
.venv/bin/python -m pytest
```

Coś nie działa? Zob. [Najczęstsze problemy](#najczęstsze-problemy).

## Funkcje

- Menu w zakładkach kategorii (5 kategorii, 25 pozycji) wczytywane z pliku `dane/menu.json`.
- Każda pozycja jako kafelek: grafika, nazwa, opis, rodzaj (napój / danie), oznaczenia (np. „wege”), cena.
- Dodawanie do koszyka z wyborem ilości (1-20).
- Dodatki („łupy”) w pięciu grupach: do kaw, do napojów z Tortugi, do zimnych trunków, do jedzenia wytrawnego i do jedzenia słodkiego (razem 26, wspólne - np. syrop - pasują do kilku grup); w oknie „Dobierz łupy” każdy dodatek od 0 do 5 razy, cena przeliczana na bieżąco.
- Koszyk w panelu bocznym: produkty z dodatkami, wartość, usuwanie pozycji.
- Rabaty: 10% od zamówienia za co najmniej 150 zł i jeden kod rabatowy (`AHOJ15` - 15%, `SKARB10` - 10 zł); podsumowanie z wartością koszyka, rabatami i kwotą do zapłaty.
- Składanie zamówienia: numer `CT-RRRR-NNNN`, data i godzina; potem zaczyna się nowe, puste zamówienie. Przy pustym koszyku przycisk „Zamawiam” jest nieaktywny.
- Strona obsługi pod adresem `/obsluga` (np. http://localhost:8501/obsluga), bez linku w kiosku, chroniona hasłem - zob. [Hasło strony obsługi](#hasło-strony-obsługi). Zakładki: „Kambuz” - zamówienia w realizacji i do odbioru z przyciskami zmiany statusu („Do odbioru”, „Zrealizowano”, „Cofnij do realizacji”), „Statystyki” - liczba zamówień, utarg, rabaty, najczęściej zamawiane pozycje i łupy (obie odświeżają się co 10 s i są wspólne dla wszystkich otwartych kiosków), „O twórcach” - opis projektu i karty zespołu.
- Statusy zamówienia: „W realizacji” po złożeniu → „Do odbioru” → „Zrealizowano” (z „Do odbioru” można cofnąć); niedozwolone zmiany są odrzucane. Statusy są w pamięci aplikacji - po ponownym uruchomieniu Kambuz i tablica zaczynają od pustej listy.
- Tablica zamówień pod adresem `/tablica` (np. http://localhost:8501/tablica) - ekran przy kasie, bez hasła i bez linku w kiosku: numery zamówień „W realizacji” i „Do odbioru” dużą czcionką, odświeżane co 5 s; zamówienia zrealizowane znikają.
- Historia zamówień w pliku `dane/historia/zamowienia.jsonl`; numeracja i statystyki przetrwają ponowne uruchomienie.
- Kwoty liczone dokładnie w groszach i wyświetlane w formacie „14,50 zł”.
- Bieżące zamówienie przetrwa przeładowania strony w ramach jednej sesji przeglądarki.

## Technologia

- Python 3.10+ (sprawdzone na 3.10, 3.11, 3.14 i 3.15)
- [Streamlit](https://streamlit.io/) 1.65+ - interfejs graficzny (starsze wersje nie obsługują części użytych funkcji)
- pytest - testy jednostkowe
- fpdf2 - pliki PDF (paragon - planowany)

Wszystkie biblioteki są w `requirements.txt` i instalują się jednym poleceniem do środowiska wirtualnego `.venv` w folderze projektu - niczego nie instaluje się globalnie poza samym Pythonem i Gitem.

## Praca z repozytorium (dla zespołu)

Ta część jest dla osób z dostępem do repozytorium na GitHubie. Do uruchomienia projektu z ZIP-a wystarczy sekcja [Uruchomienie z pliku ZIP](#uruchomienie-z-pliku-zip).

Polecenia wpisuje się w terminalu (Windows: **PowerShell**, Linux i macOS: **Terminal**). Bez instalacji czegokolwiek projekt można też uruchomić w przeglądarce - zob. [GitHub Codespaces](#bez-instalacji-github-codespaces).

### 1. Python i Git

**Windows 10/11**

1. Zainstaluj Pythona 3.10 lub nowszego ze strony [python.org/downloads](https://www.python.org/downloads/). W pierwszym oknie instalatora **zaznacz „Add python.exe to PATH”**, potem „Install Now”. Zamiast tego można użyć polecenia `winget install Python.Python.3.12`.
2. Zainstaluj Gita ze strony [git-scm.com](https://git-scm.com/download/win) (domyślne opcje są w porządku) albo `winget install Git.Git`.
3. Zamknij i otwórz PowerShell na nowo, a potem sprawdź:

   ```powershell
   python --version   # Python 3.10 lub nowszy
   git --version
   ```

   Jeśli `python` otwiera Microsoft Store albo nie jest znany, użyj zamiast niego `py` (launcher Pythona) we wszystkich poleceniach poniżej albo zainstaluj Pythona jeszcze raz z zaznaczonym „Add to PATH”.

**Linux** (Ubuntu / Debian / Mint)

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip git
python3 --version   # Python 3.10 lub nowszy
```

Fedora: `sudo dnf install python3 python3-pip git`, Arch: `sudo pacman -S python python-pip git`. Jeśli systemowy Python jest starszy niż 3.10, zainstaluj nowszy (np. Ubuntu 20.04: `sudo add-apt-repository ppa:deadsnakes/ppa` i `sudo apt install python3.12 python3.12-venv`, a potem używaj `python3.12` zamiast `python3`).

**macOS**

1. Zainstaluj [Homebrew](https://brew.sh) (polecenie ze strony głównej), a potem:

   ```bash
   brew install python git
   python3 --version   # Python 3.10 lub nowszy
   ```

2. Bez Homebrew: Pythona można pobrać z [python.org/downloads](https://www.python.org/downloads/macos/), a Gita zainstaluje system po pierwszym wpisaniu `git` w Terminalu (narzędzia Xcode Command Line Tools).

Na Linuksie i macOS polecenie nazywa się `python3`, a nie `python` (do czasu aktywacji `.venv`).

### 2. Pobranie projektu

Repozytorium jest prywatne - potrzebne jest konto GitHub z dostępem (zaproszenie do repozytorium). Najprościej przez Git (przy pierwszym pobraniu Git poprosi o zalogowanie do GitHuba w przeglądarce):

```bash
git clone https://github.com/krystianr84/czarna-tawerna.git
cd czarna-tawerna
```

Inne sposoby: `gh repo clone krystianr84/czarna-tawerna` (po `gh auth login` w [GitHub CLI](https://cli.github.com)) albo na stronie repozytorium **Code → Download ZIP** i rozpakowanie archiwum. Wszystkie dalsze polecenia wykonuje się w folderze projektu (tam, gdzie leży `app.py`).

### 3. Środowisko wirtualne i biblioteki

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Jeśli aktywacja kończy się błędem „running scripts is disabled on this system”, zezwól raz na lokalne skrypty i powtórz aktywację:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

W wierszu poleceń `cmd.exe` aktywacja to `.venv\Scripts\activate.bat`.

**Linux i macOS (Terminal)**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Po aktywacji na początku wiersza terminala pojawia się `(.venv)`, a polecenia `python`, `pip`, `streamlit` i `pytest` korzystają z bibliotek projektu. Aktywację powtarza się w każdym nowym oknie terminala (krok 3 bez tworzenia `.venv` i instalacji), a kończy poleceniem `deactivate`.

Instalacja z `requirements.txt` wystarczy raz; po zmianie tego pliku (np. po `git pull`) trzeba ją powtórzyć.

### 4. Uruchomienie aplikacji

Przy aktywnym środowisku `.venv`, we wszystkich systemach:

```bash
streamlit run app.py
```

Streamlit sam otworzy przeglądarkę z kioskiem; jeśli tego nie zrobi, wejdź na **http://localhost:8501**. Aplikację zatrzymuje się w terminalu skrótem **Ctrl+C**.

Bez aktywacji środowiska:

- Windows: `uruchom.bat` (sam tworzy `.venv` i instaluje biblioteki); dodatkowe argumenty przekazuje do Streamlita, np. `.\uruchom.bat --server.port 8502`,
- Windows, gdy biblioteki są już zainstalowane w `.venv`: `.\uruchom.ps1` - skrypt korzysta z Pythona w `.venv` i działa z dowolnego folderu (dodatkowe argumenty przekazuje do Streamlita, np. `.\uruchom.ps1 --server.port 8502`),
- Linux i macOS: `.venv/bin/python -m streamlit run app.py`.

### Bez instalacji: GitHub Codespaces

Repozytorium ma konfigurację środowiska deweloperskiego (`.devcontainer/devcontainer.json`, Python 3.11), więc projekt można uruchomić w przeglądarce, bez instalowania Pythona i Gita:

1. Na stronie repozytorium wybierz **Code → Codespaces → Create codespace on main**.
2. Codespaces sam zainstaluje biblioteki z `requirements.txt` i uruchomi `streamlit run app.py`.
3. Kiosk otworzy się w podglądzie (port 8501, karta **Ports** pokazuje adres do otwarcia w nowej karcie).

Codespaces dla prywatnych repozytoriów korzysta z darmowego limitu godzin konta GitHub osoby, która go uruchamia; nieużywany codespace warto zatrzymać lub usunąć (**Code → Codespaces**).

## Testy

Przy aktywnym środowisku `.venv` (polecenia bez aktywacji są w sekcji [Uruchomienie z pliku ZIP](#uruchomienie-z-pliku-zip)):

```bash
pytest                              # wszystkie testy (34)
pytest tests/test_zamowienia.py     # jeden plik
pytest -k test_suma_koszyka         # jeden test
pytest -v                           # lista testów z wynikami
```

Testy są w `tests/`, po jednym pliku na pakiet: `test_menu.py` (menu, dodatki, fabryka), `test_personalizacja.py` (ceny z dodatkami), `test_zamowienia.py` (koszyk, rabaty, składanie zamówienia, powiadomienia, statusy), `test_obserwatorzy.py` (Kambuz ze statusami, historia, statystyki), `test_tawerna.py` (stan sesji kiosku), `test_haslo.py` (hasło strony obsługi). Korzystają z prawdziwych `dane/menu.json` i `dane/rabaty.json`, więc zmiana danych może zmienić ich wyniki; historię zamówień zapisują do katalogu tymczasowego.

Sprawdzenie stylu PEP 8 (narzędzie spoza `requirements.txt`, konfiguracja w `setup.cfg`: linie do 99 znaków, komentarze i docstringi do 72):

```bash
pip install pycodestyle
pycodestyle czarna_tawerna app.py app_pages tests
```

## Konfiguracja

Aplikacja nie wymaga kluczy ani bazy danych - kiosk działa od razu po instalacji. Hasło potrzebne jest tylko do strony obsługi.

- `.streamlit/config.toml` - ustawienia kiosku: ukryty przycisk „Deploy” i menu dewelopera, wyłączone wysyłanie statystyk do Streamlita. Plik jest wczytywany, gdy aplikację uruchamia się z folderu projektu.
- `dane/menu.json` - menu (kategorie, pozycje, dodatki i ich grupy, ceny w złotych); nowe danie, kategorię lub dodatek dodaje się samą zmianą tego pliku, bez zmian w kodzie.
- `dane/rabaty.json` - rabat za kwotę (próg i procent) i kody rabatowe; nowy kod to nowy wpis w pliku.
- `dane/historia/zamowienia.jsonl` - historia złożonych zamówień (tworzona przy pierwszym zamówieniu, poza repozytorium). Usunięcie pliku zeruje numerację i statystyki.
- `dane/zdjecia/<id>.jpg` - grafika pozycji o danym `id` z menu; pozycja bez grafiki dostaje `brak.jpg`.
- Inny port niż 8501: `streamlit run app.py --server.port 8502`.

### Hasło strony obsługi

Strona `/obsluga` (Kambuz, Statystyki, O twórcach) wpuszcza po podaniu jednego wspólnego hasła. W konfiguracji jest tylko jego skrót (PBKDF2-SHA256 z solą), nigdy samo hasło.

1. Utwórz skrót - polecenie zapyta o hasło dwa razy i wypisze dwie linie do wklejenia:

   ```bash
   python -m czarna_tawerna.interfejs.haslo
   ```

2. **Lokalnie:** skopiuj `.streamlit/secrets.toml.example` jako `.streamlit/secrets.toml` i wklej skrót (plik `secrets.toml` jest w `.gitignore`).
3. **Streamlit Community Cloud:** w ustawieniach aplikacji otwórz **Settings → Secrets** i wklej te same dwie linie.

Bez ustawionego hasła strona obsługi pokazuje tę instrukcję, a kiosk działa normalnie.

## Najczęstsze problemy

| Problem | Rozwiązanie |
|---|---|
| `python` / `python3` nie jest rozpoznawany | Python nie jest w PATH - zainstaluj ponownie z „Add to PATH” (Windows) albo użyj `py` / `python3` |
| `uruchom.bat`: „Nie znaleziono Pythona 3.10 lub nowszego” | zainstaluj Pythona z „Add to PATH” i uruchom skrypt ponownie |
| `uruchom.bat`: „Środowisko .venv jest uszkodzone…” | usuń folder `.venv` i uruchom skrypt ponownie |
| „running scripts is disabled” przy aktywacji (Windows) | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `error: externally-managed-environment` przy `pip install` (Linux, macOS) | biblioteki instaluje się tylko w `.venv` - użyj `.venv/bin/python -m pip install -r requirements.txt` |
| `No module named venv` / `ensurepip is not available` (Debian, Ubuntu) | `sudo apt install python3-venv` |
| `streamlit: command not found` | środowisko nie jest aktywne - użyj `.venv\Scripts\python -m streamlit run app.py` (Windows) albo `.venv/bin/python -m streamlit run app.py` (Linux, macOS) |
| „Port 8501 is already in use” | aplikacja już działa w innym terminalu - zatrzymaj ją (Ctrl+C) albo użyj `--server.port 8502` |
| `TypeError: ... unexpected keyword argument` przy starcie | za stary Streamlit - `pip install -r requirements.txt --upgrade` (wymagany 1.65+) |
| Git przy `clone` zgłasza brak dostępu | repozytorium jest prywatne - zaakceptuj zaproszenie do repozytorium i zaloguj się do GitHuba |

## Struktura projektu

```text
app.py                    punkt wejścia Streamlit: kiosk, obsługa i tablica (bez widocznej nawigacji)
app_pages/                strony: kiosk.py (klient), obsluga.py (/obsluga, hasło), tablica.py (/tablica), wspolne.py
czarna_tawerna/           logika aplikacji (bez Streamlita)
  pieniadze.py            kwoty w groszach (int) i formatowanie „14,50 zł”
  menu/                   model menu i dodatków, wczytywanie z JSON, fabryka pozycji
  personalizacja/         produkt z dodatkami (Decorator)
  zamowienia/             koszyk, rabaty (Strategy), zamówienie (Observer - podmiot), numeracja
  obserwatorzy/           Kambuz, Dziennik pokładowy, Statystyki (Observer)
  interfejs/              Tavern (stan sesji kiosku), zasoby wspólne dla kiosków
dane/
  menu.json               menu: kategorie, pozycje i dodatki z cenami
  rabaty.json             rabat za kwotę i kody rabatowe
  historia/               historia zamówień (tworzona przez aplikację, poza repozytorium)
  zdjecia/                grafiki pozycji (<id>.jpg), brak.jpg, logo tawerny, crew.png;
                          pochodzenie grafik w ZRODLA.md
tests/                    testy pytest
specs/czarna-tawerna/     specyfikacja SDD: requirements.md, design.md, tasks.md
sprawozdanie/             generator DOCX, narzędzia i zasoby (w ZIP-ie tylko zrzut kiosku)
E3_*.pdf                  sprawozdanie (tylko w ZIP-ie)
.streamlit/config.toml    ustawienia Streamlit dla kiosku
.streamlit/secrets.toml.example  wzór pliku z hasłem strony obsługi
.devcontainer/            konfiguracja GitHub Codespaces
.github/                  szablony zgłoszeń (Issues) i pull requestów
CONTRIBUTING.md           zasady współpracy w zespole
CODE_OF_CONDUCT.md        kodeks postępowania
SECURITY.md               zgłaszanie problemów z bezpieczeństwem
LICENSE                   prawa autorskie (wszelkie prawa zastrzeżone)
requirements.txt          biblioteki aplikacji
pyproject.toml            metadane projektu i konfiguracja pytest
setup.cfg                 konfiguracja pycodestyle (PEP 8)
uruchom.bat               uruchomienie dwuklikiem z instalacją bibliotek (Windows)
uruchom.ps1               uruchomienie z gotowego .venv, bez aktywacji (Windows)
```

Logika w pakiecie `czarna_tawerna` nie zależy od Streamlita - strony w `app_pages/` korzystają z niej przez klasę `Tavern` i zasoby wspólne `SharedResources`. Zależności między pakietami idą w jedną stronę: `interfejs` → `obserwatorzy` → `zamowienia` → `personalizacja` → `menu` → `pieniadze`.

## Wzorce projektowe

| Wzorzec | Gdzie | Zastosowanie |
|---|---|---|
| Fabryka (fabryka prosta z rejestrem typów) | `menu/fabryka.py`, `zamowienia/katalog_rabatow.py` | tworzenie pozycji menu i rabatów na podstawie pola `typ` z pliku; nowe rodzaje przez `register()` |
| Decorator | `personalizacja/produkt.py` | każdy dodatek to warstwa owijająca produkt i doliczająca swoją cenę; dowolne kombinacje i powtórzenia bez osobnych klas |
| Strategy | `zamowienia/rabaty.py` | wymienne sposoby liczenia rabatu (rabat za kwotę, kod procentowy, kod kwotowy); zamówienie liczy kwotę do zapłaty bez sprawdzania rodzaju rabatu |
| Observer | `zamowienia/zamowienie.py`, `obserwatorzy/` | zamówienie powiadamia o dodaniu i usunięciu pozycji, zmianie kodu, złożeniu i zmianie statusu; obserwatorzy: Kambuz (także dla tablicy zamówień), Dziennik pokładowy, Statystyki |

## Specyfikacja (Spec-Driven Development)

Projekt prowadzimy metodą Spec-Driven Development. W katalogu `specs/czarna-tawerna/` są trzy pliki, które czyta się po kolei:

1. [`requirements.md`](specs/czarna-tawerna/requirements.md) - wymagania (historyjki użytkownika i kryteria akceptacji),
2. [`design.md`](specs/czarna-tawerna/design.md) - projekt: architektura, klasy, wzorce, diagramy,
3. [`tasks.md`](specs/czarna-tawerna/tasks.md) - lista zadań z podziałem na osoby.

Najpierw zmieniamy specyfikację, potem kod.

## Współpraca

Zasady pracy w zespole - konwencje kodu, Spec-Driven Development, testy, praca z gałęziami i pull requestami - opisuje **[CONTRIBUTING.md](CONTRIBUTING.md)**. W skrócie:

- nazwy klas, metod i funkcji po angielsku, wszystko inne po polsku;
- najpierw specyfikacja, potem kod;
- przed wysłaniem zmian: `git pull`, `pytest` i `pycodestyle czarna_tawerna app.py app_pages tests` bez błędów.

Błędy i zadania zgłaszamy w zakładce **Issues** (szablony „Błąd” i „Zadanie”), a pull requesty mają gotową listę kontrolną. Zasady komunikacji: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), zgłaszanie problemów z bezpieczeństwem: [SECURITY.md](SECURITY.md).

## Autorzy

| Osoba | Nr albumu | Rola | Zakres | Wzorce |
|---|---|---|---|---|
| Krystian Rutkowski (Szyper) | 167040 | kierownik, interfejs i integracja, obserwatorzy | `interfejs/`, `obserwatorzy/`, `app.py` | Observer |
| Katarzyna Pater (Kwatermistrz) | 167683 | koszyk, rabaty, zamówienia | `zamowienia/` | Strategy, Observer |
| Dariusz Lorenz (Kuk) | 167014 | dodatki do produktów, diagram klas | `personalizacja/` | Decorator |
| Wiktor Purgał (Nawigator) | 165328 | menu, dodatki i rabaty w plikach danych | `menu/`, `dane/` | Fabryka |

## Licencja i prawa

Projekt edukacyjny, przygotowany na zajęcia z Programowania obiektowego II w AHE w Łodzi. **Wszelkie prawa zastrzeżone** przez autorów - kod nie jest udostępniony na wolnej licencji (zob. [LICENSE](LICENSE)).

Treści osób trzecich:

- **Motto** - fragment tekstu utworu „Czarna tawerna” zespołu Leniwiec, przytoczony jako cytat; prawa należą do autorów utworu.
- **Grafiki** - logo tawerny, grafiki produktów i obrazek załogi (`crew.png`) wygenerowano modelem AI Nano Banana (Google Gemini); szczegóły w [`dane/zdjecia/ZRODLA.md`](dane/zdjecia/ZRODLA.md). Postacie na `crew.png` są inspirowane grą Among Us (Innersloth) - obrazek służy wyłącznie jako ilustracja w projekcie edukacyjnym.
- **Biblioteki** - Streamlit, pytest i fpdf2 mają własne licencje open source.
