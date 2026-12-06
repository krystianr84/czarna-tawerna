"""Generuje sprawozdanie z projektu w formacie DOCX (do ręcznej edycji i eksportu do PDF).

Uruchomienie:  python sprawozdanie/generuj_sprawozdanie.py [--nadpisz | --robocza]

Bez --nadpisz skrypt nie nadpisze istniejącego pliku, żeby nie skasować ręcznych poprawek.
Z --robocza zapisuje wersję roboczą do osobnego pliku (zawsze nadpisywanego).
"""

import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Twips

ETAP = 3
KATALOG = Path(__file__).parent
WYJSCIE = KATALOG / "programowanie2_sprawozdanie.docx"
WYJSCIE_ROBOCZE = KATALOG / "programowanie2_sprawozdanie_robocza.docx"
ZASOBY = KATALOG / "zasoby"
LOGO = ZASOBY / "logo_ahe.png"
CZCIONKA_KODU = "Courier New"

CZCIONKA = "Times New Roman"
ROZMIAR_TEKSTU = Pt(12)
ROZMIAR_TABELI = Pt(10)
MARGINES = Cm(2)
SZEROKOSC_TEKSTU = 17.0  # cm: A4 (21 cm) minus marginesy

AKCENT = "1F1A17"   # tytuły
SZARY = RGBColor(0x55, 0x55, 0x55)

ZESPOL = [
    # (imię i nazwisko, piracka rola, nr albumu, rola, zakres prac, planowane wzorce)
    ("Krystian Rutkowski", "Szyper", "167040", "Interfejs i integracja",
     "interfejs Streamlit, paragon PDF, powiadomienia o zmianie statusu zamówienia, koordynacja sprawozdania",
     "Observer"),
    ("Katarzyna Pater", "Kwatermistrz", "167683", "Zamówienia",
     "koszyk, cykl życia zamówienia, promocje",
     "Strategy, Observer"),
    ("Dariusz Lorenz", "Kuk", "167014", "Personalizacja",
     "rozmiary napojów, dodatki, składanie produktu i wyliczanie ceny",
     "Decorator"),
    ("Wiktor Purgał", "Nawigator", "165328", "Menu",
     "model menu (klasy abstrakcyjne pozycji, kategorie), wczytywanie menu z pliku",
     "Fabryka"),
]
KIEROWNIK = ZESPOL[0][0]

# --- menu -----------------------------------------------------------------------
# (nazwa, krótki opis, oznaczenia, cena w zł); ceny napojów dla rozmiaru Szalupa
MENU = [
    ("Kawy z ładowni", [
        ("Espresso Kapitana", "mocne espresso", "", 9),
        ("Americano Rozbitka", "espresso z gorącą wodą", "", 11),
        ("Cappuccino Nawigatora", "espresso, mleczna pianka, kakao", "", 14),
        ("Latte Bosmana", "espresso z dużą ilością mleka", "", 15),
        ("Flat White Abordażu", "podwójne espresso z mlekiem", "", 15),
        ("Mokka Czarnej Bandery", "espresso, czekolada, mleko", "", 17),
        ("Latte Rajskiej Wyspy", "espresso z mlekiem kokosowym", "wege", 17),
    ]),
    ("Napoje z Tortugi", [
        ("Grog Bosmana", "korzenna herbata z pomarańczą", "", 14),
        ("Zielona Mgła", "matcha latte", "", 17),
        ("Złoty Dublon", "golden latte z kurkumą", "", 16),
        ("Czekolada Korsarza", "gorąca czekolada", "", 15),
        ("Herbata z Indii Wschodnich", "zielona herbata jaśminowa", "wege", 10),
    ]),
    ("Zimne trunki", [
        ("Cold Brew z Głębin", "kawa parzona na zimno", "wege", 16),
        ("Lemoniada Syreny", "niebieska lemoniada", "wege", 13),
        ("Frappe Krakena", "mrożona kawa z karmelem i chili", "ostre", 18),
        ("Poncz Karaibski", "ananas, mango, marakuja, limonka", "wege", 15),
    ]),
    ("Prowiant z kambuza", [
        ("Tost Kartografa", "tost z awokado i jajkiem", "", 19),
        ("Bajgiel Przemytnika", "bajgiel z łososiem i serkiem", "", 21),
        ("Wrap Bukaniera", "wrap z kurczakiem", "ostre", 23),
        ("Owsianka Majtka", "owsianka z mango i kokosem", "wege", 16),
        ("Rogalik Sternika", "maślany croissant", "", 11),
    ]),
    ("Skarby z kufra", [
        ("Skrzynia Skarbów", "brownie z orzechami", "", 14),
        ("Sernik Gubernatora", "sernik baskijski", "", 15),
        ("Cynamonowy Kompas", "bułka cynamonowa", "", 12),
        ("Banan Rozbitka", "karmelizowany banan", "wege", 13),
    ]),
]

# (nazwa, opis, dopłata)
ROZMIARY = [
    ("Szalupa", "250 ml", "-"),
    ("Bryg", "350 ml", "+3 zł"),
    ("Galeon", "450 ml", "+5 zł"),
]

# dodatki (łupy) jak w aplikacji - z dane/menu.json; grupy opisane słowami
GRUPY_DODATKOW = {"kawy": "kawy", "tortuga": "napoje z Tortugi", "zimne": "zimne trunki",
                  "wytrawne": "prowiant", "slodkie": "desery, owsianka, rogalik"}
PLIK_MENU = KATALOG.parent / "dane" / "menu.json"


def zl(cena):
    """Cena dodatku z pliku menu (w złotych) jako „+3 zł” albo „+0,50 zł”."""
    return f"+{cena:g} zł".replace(".", ",") if cena % 1 == 0 else f"+{cena:.2f} zł".replace(".", ",")


# (nazwa, do czego, cena)
LUPY = [(d["nazwa"], ", ".join(GRUPY_DODATKOW[g] for g in d["grupy"]), zl(d["cena"]))
        for d in json.loads(PLIK_MENU.read_text(encoding="utf-8"))["dodatki"]]


# --- pomocnicze -------------------------------------------------------------------

SIEROTKI = re.compile(r"(?<!\S)([aiouwzAIOUWZ]|za|na|do|od|po|we|ze) ")


def bez_sierotek(tekst):
    """Twarda spacja po krótkich słowach (i, w, z, za…), żeby nie zostawały na końcu wiersza."""
    return SIEROTKI.sub("\\1\u00a0", tekst)


def akapit(doc, tekst="", styl=None, size=None, italic=None):
    """Akapit z prostym formatowaniem: **pogrubienie** i `kod` (czcionka o stałej szerokości)."""
    p = doc.add_paragraph(style=styl)
    for i, kawalek in enumerate(bez_sierotek(tekst).split("**")):
        for j, czesc in enumerate(kawalek.split("`")):
            if not czesc:
                continue
            run = p.add_run(czesc)
            run.bold = i % 2 == 1
            run.italic = italic
            if j % 2 == 1:
                run.font.name = CZCIONKA_KODU
                run.font.size = Pt(11)
            elif size:
                run.font.size = size
    return p


def punkt(doc, tekst):
    """Punkt listy wypunktowanej."""
    return akapit(doc, tekst, styl="List Bullet")


def rysunek(doc, plik, szerokosc_cm, podpis):
    """Obrazek wyśrodkowany z podpisem pod spodem (podpis nie odrywa się od obrazka)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(6)
    p.add_run().add_picture(str(ZASOBY / plik), width=Cm(szerokosc_cm))
    podp = akapit(doc, podpis, size=Pt(10), italic=True)
    podp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    podp.paragraph_format.space_after = Pt(10)
    return podp


def rysunki_obok(doc, rysunki):
    """Kilka obrazków w jednym rzędzie (tabela bez obramowania), każdy z podpisem.

    rysunki - lista (plik, szerokość obrazka w cm, podpis).
    """
    t = doc.add_table(rows=1, cols=len(rysunki))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    nie_dziel = OxmlElement("w:cantSplit")
    t.rows[0]._tr.get_or_add_trPr().append(nie_dziel)
    for kom, (plik, szerokosc_cm, podpis) in zip(t.rows[0].cells, rysunki):
        kom.width = Cm(szerokosc_cm + 0.6)
        kom.vertical_alignment = WD_ALIGN_VERTICAL.BOTTOM
        p = kom.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(ZASOBY / plik), width=Cm(szerokosc_cm))
        podp = kom.add_paragraph()
        podp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        podp.paragraph_format.space_after = Pt(4)
        run = podp.add_run(bez_sierotek(podpis))
        run.italic, run.font.size = True, Pt(10)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def listing(doc, kod, podpis):
    """Fragment kodu: czcionka o stałej szerokości na jasnym tle, z podpisem."""
    podp = akapit(doc, podpis, size=Pt(10), italic=True)
    podp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    podp.paragraph_format.keep_with_next = True
    podp.paragraph_format.space_after = Pt(2)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.keep_together = True  # listing nie dzieli się między strony
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F3F3F3")
    p._p.get_or_add_pPr().append(shd)
    for i, linia in enumerate(kod.strip("\n").split("\n")):
        if i:
            p.add_run().add_break()
        run = p.add_run(linia)
        run.font.name = CZCIONKA_KODU
        run.font.size = Pt(9.5)
    return p


WYROWNANIE = {"L": WD_ALIGN_PARAGRAPH.LEFT, "C": WD_ALIGN_PARAGRAPH.CENTER, "R": WD_ALIGN_PARAGRAPH.RIGHT}


def tabela(doc, wiersze, szerokosci, pogrubiona_kolumna=None, wyrownanie=None, wysrodkuj=False):
    """Zwykła tabela jak w etapie 1: siatka, pogrubiony nagłówek bez tła, bez cieniowania;
    „\\n” w tekście komórki zaczyna nowy akapit.

    wyrownanie - np. "CCCLL": wyrównanie kolumn w wierszach danych (nagłówek jest wtedy wyśrodkowany);
    wysrodkuj  - tabela wyśrodkowana na stronie, a tekst w komórkach wyśrodkowany w pionie.
    """
    t = doc.add_table(rows=len(wiersze), cols=len(wiersze[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER if wysrodkuj else WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    for c, szer in enumerate(szerokosci):
        t.columns[c].width = Cm(szer)
    for wiersz_tabeli in t.rows:
        # wiersz nie dzieli się między strony
        nie_dziel = OxmlElement("w:cantSplit")
        wiersz_tabeli._tr.get_or_add_trPr().append(nie_dziel)
    for r, wiersz in enumerate(wiersze):
        for c, tekst in enumerate(wiersz):
            kom = t.cell(r, c)
            kom.width = Cm(szerokosci[c])
            if wysrodkuj:
                kom.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if wyrownanie:
                wyr = WYROWNANIE["C" if r == 0 else wyrownanie[c]]
            else:
                wyr = WD_ALIGN_PARAGRAPH.LEFT
            for i, linia in enumerate(str(tekst).split("\n")):
                p = kom.paragraphs[0] if i == 0 else kom.add_paragraph()
                p.alignment = wyr
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.keep_with_next = r == 0  # nagłówek nie zostaje sam
                run = p.add_run(linia)
                run.font.size = ROZMIAR_TABELI
                run.bold = r == 0 or c == pogrubiona_kolumna
    # nagłówek powtarzany na kolejnych stronach
    trPr = t.rows[0]._tr.get_or_add_trPr()
    naglowek = OxmlElement("w:tblHeader")
    naglowek.set(qn("w:val"), "true")
    trPr.append(naglowek)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def numer_strony(akapit_):
    for typ, tekst in (("begin", None), (None, "PAGE"), ("end", None)):
        run = akapit_.add_run()
        if typ:
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), typ)
            run._r.append(fld)
        else:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = tekst
            run._r.append(instr)


def przygotuj_dokument():
    doc = Document()
    # szablon python-docx ma <w:zoom> bez wymaganego atrybutu percent
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    sekcja = doc.sections[0]
    sekcja.page_width, sekcja.page_height = Cm(21), Cm(29.7)
    for bok in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sekcja, bok, MARGINES)

    normal = doc.styles["Normal"]
    normal.font.name = CZCIONKA
    normal.font.size = ROZMIAR_TEKSTU
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), CZCIONKA)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for nazwa, rozmiar, przed in (("Heading 1", 16, 0), ("Heading 2", 14, 12), ("Heading 3", 12, 8)):
        st = doc.styles[nazwa]
        st.font.name = CZCIONKA
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.font.size = Pt(rozmiar)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(AKCENT)
        st.paragraph_format.space_before = Pt(przed)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.keep_with_next = True
        for atr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            st.element.rPr.rFonts.attrib.pop(qn(atr), None)
    return doc


# --- treść ------------------------------------------------------------------------
def strona_tytulowa(doc):
    def srodek(tekst, rozmiar, odstep_przed=0, **kw):
        p = akapit(doc, tekst, size=Pt(rozmiar), **kw)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(odstep_przed)
        return p

    logo = doc.add_paragraph()
    logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo.paragraph_format.space_before = Pt(20)
    logo.add_run().add_picture(str(LOGO), width=Cm(14.9))
    srodek("Kierunek: Informatyka", 12)
    srodek("Programowanie obiektowe II - projekt semestralny", 12, odstep_przed=110)
    tytul = srodek("**Czarna Tawerna**", 28, odstep_przed=20)
    tytul.runs[0].font.color.rgb = RGBColor.from_string(AKCENT)
    srodek("System zamówień w pirackiej tawernie", 14)
    autorzy = srodek("**Autorzy**", 11, odstep_przed=110)
    autorzy.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for imie, _, album, *_ in ZESPOL:
        p = srodek(f"{imie} - nr albumu {album}", 11)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(2)
    srodek("Rok akademicki 2026/2027", 12, odstep_przed=90)

    # rozdział zaczyna się w nowej sekcji, żeby strona tytułowa nie miała stopki
    nowa = doc.add_section(WD_SECTION.NEW_PAGE)
    nowa.footer.is_linked_to_previous = False
    stopka = nowa.footer.paragraphs[0]
    stopka.alignment = WD_ALIGN_PARAGRAPH.LEFT
    tabulatory = stopka.paragraph_format.tab_stops
    # styl „Footer” z szablonu ma tabulatory pod marginesy 2,5 cm — usuwamy je
    for pozycja in (Twips(4680), Twips(9360)):
        tabulatory.add_tab_stop(pozycja, WD_TAB_ALIGNMENT.CLEAR)
    tabulatory.add_tab_stop(Cm(SZEROKOSC_TEKSTU), WD_TAB_ALIGNMENT.RIGHT)
    stopka.text = "Czarna Tawerna - sprawozdanie z projektu, PO II\t"
    numer_strony(stopka)
    for run in stopka.runs:
        run.font.size, run.font.color.rgb = Pt(9), SZARY


def rozdzial_1(doc):
    doc.add_heading("1. Koncepcja projektu", level=1)

    doc.add_heading("1.1. Zespół", level=2)
    akapit(doc, "Projekt realizuje czteroosobowy zespół. Kierownikiem projektu jest Krystian Rutkowski, "
                "który odpowiada za integrację części aplikacji i koordynację sprawozdania. Każda osoba "
                "odpowiada za wybrany obszar aplikacji, pisze do niego testy jednostkowe i opisuje go "
                "w sprawozdaniu; za całość projektu odpowiada cały zespół.")
    # kierownik ma rolę w tej samej linii, pozostali - w drugiej linii komórki
    osoby = [(f"{imie} ({piracka})" if imie == KIEROWNIK else f"{imie}\n({piracka})", *reszta)
             for imie, piracka, *reszta in ZESPOL]
    tabela(doc, [("Imię i nazwisko", "Nr albumu", "Rola", "Zakres prac", "Planowane wzorce")] + osoby,
           [3.4, 1.54, 2.5, 6.75, 2.81], wyrownanie="CCCCC", wysrodkuj=True)
    akapit(doc, "Podział jest wstępny i może zostać doprecyzowany w kolejnych etapach. Prace zaczynają się "
                "od modelu menu, na którym opierają się personalizacja i zamówienia; interfejs od początku "
                "powstaje równolegle na danych testowych. Logika aplikacji nie zależy od interfejsu.")

    doc.add_heading("1.2. Technologia", level=2)
    akapit(doc, "Projekt powstaje w zalecanej technologii: język **Python 3.10+**, interfejs graficzny "
                "**Streamlit**, testy jednostkowe **pytest**, generowanie plików PDF (paragonów) **fpdf2**. "
                "Klasy abstrakcyjne definiowane są za pomocą modułu **abc** (ABC, @abstractmethod).")

    doc.add_heading("1.3. Koncepcja lokalu", level=2)
    akapit(doc, "**Czarna Tawerna** to tawerna-kawiarnia w klimacie pirackich Karaibów z czasów złotej ery "
                "piractwa. Wnętrze przypomina portową tawernę z ciemnego drewna - latarnie, sieci i liny pod "
                "sufitem, mapy skarbów na ścianach, beczki zamiast stolików i szanty w tle. Napoje serwowane "
                "są w „rozmiarach statków” (Szalupa, Bryg, Galeon), a dodatki nazywane są „łupami”. W karcie "
                "są kawy z ziaren z Jamajki i Kolumbii, napoje bezkawowe (wszystkie bezalkoholowe), "
                "śniadania i przekąski z kuchnią karaibską w tle oraz desery.")
    akapit(doc, "Lokal jest skierowany do studentów, grup znajomych oraz miłośników przygody, filmów i gier "
                "o piratach - to miejsce spotkań „załóg” i wieczorów gier planszowych.")

    doc.add_heading("1.4. Wstępne menu", level=2)
    akapit(doc, "Menu obejmuje pięć kategorii i 25 pozycji, a także rozmiary napojów i dodatki. "
                "Ceny napojów podano dla rozmiaru Szalupa; większe rozmiary i dodatki zwiększają cenę. "
                "Rozmiary zostaną dodane do aplikacji w kolejnym etapie; listę dodatków zaktualizowano "
                "w etapie 3 - tabela pokazuje dodatki, które są w aplikacji (punkt 3.2). "
                "Espresso Kapitana występuje tylko w rozmiarach Szalupa i Bryg, a prowiant i desery nie mają "
                "rozmiarów. Oznaczenia: wege - pozycja wegańska, ostre - pozycja pikantna; wszystkie napoje "
                "są bezalkoholowe.")
    t = tabela_menu(doc)
    # jak w etapie 1: tabela menu zaczyna się w całości na nowej stronie
    t.rows[0].cells[0].paragraphs[0].paragraph_format.page_break_before = True


def tabela_menu(doc):
    """Menu jako zwykła tabela (jak w etapie 1); kategoria scalona w pionie i pogrubiona."""
    grupy = [(k, [(f"{n} ({u})" if u else n, o, f"{c} zł") for n, o, u, c in dania])
             for k, dania in MENU]
    grupy.append(("Rozmiary napojów", ROZMIARY))
    grupy.append(("Dodatki (łupy)", [(n, f"do: {d}", c) for n, d, c in LUPY]))

    szerokosci = (2.44, 6.5, 6.5, 1.56)
    wiersze = [("Kategoria", "Pozycja", "Opis", "Cena")]
    for kategoria, pozycje in grupy:
        wiersze += [(kategoria if i == 0 else "", *poz) for i, poz in enumerate(pozycje)]
    t = tabela(doc, wiersze, szerokosci, pogrubiona_kolumna=1)

    # scalenie komórek kategorii, ceny do prawej
    r = 1
    for kategoria, pozycje in grupy:
        for i in range(len(pozycje)):
            t.cell(r + i, 3).paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        scalona = t.cell(r, 0).merge(t.cell(r + len(pozycje) - 1, 0))
        for nadmiar in scalona.paragraphs[1:]:
            nadmiar._p.getparent().remove(nadmiar._p)
        scalona.paragraphs[0].runs[0].bold = True
        r += len(pozycje)
    return t


LISTING_FABRYKI = '''
class MenuItemFactory:
    def __init__(self) -> None:
        self._konstruktory: dict[str, ItemConstructor] = {
            "napoj": _create_drink,
            "danie": _create_dish,
        }

    def register(self, typ: str, konstruktor: ItemConstructor) -> None:
        self._konstruktory[typ] = konstruktor

    def create(self, dane: dict[str, Any], kategoria_id: str) -> MenuItem:
        typ = dane.get("typ")
        try:
            konstruktor = self._konstruktory[typ]
        except KeyError:
            raise ValueError(f"Nieznany typ pozycji: {typ!r}") from None
        return konstruktor(dane, kategoria_id)
'''

LISTING_NOWY_TYP = '''
@dataclass(frozen=True)
class ComboMeal(Dish):
    def kind(self) -> str:
        return "zestaw"

fabryka = MenuItemFactory()
fabryka.register("zestaw", utworz_zestaw)  # zwraca ComboMeal
menu = load_menu(PLIK_MENU, fabryka)
'''


def rozdzial_2(doc):
    tytul = doc.add_heading("2. Menu i koszyk", level=1)
    tytul.paragraph_format.page_break_before = True
    akapit(doc, "W etapie 2 powstała pierwsza działająca wersja aplikacji. Klient przegląda w kiosku menu "
                "podzielone na kategorie, dodaje pozycje do koszyka w wybranej ilości, usuwa je i widzi "
                "wartość koszyka. Kod obejmuje zakres tego etapu: łupy, rabaty i składanie zamówienia "
                "opisuje rozdział 3, a rozmiary napojów i śledzenie statusu zostaną dodane w kolejnym etapie. Zgodnie "
                "z konwencją Pythona (PEP 8) nazwy klas, metod i funkcji są po angielsku, a nazwy pól, "
                "zmiennych i modułów oraz komentarze - po polsku.")

    # --- 2.1 ---------------------------------------------------------------------
    doc.add_heading("2.1. Diagram klas", level=2)
    akapit(doc, "Rysunek 2.1 przedstawia klasy logiki aplikacji z pakietu `czarna_tawerna`. Centralną klasą "
                "menu jest abstrakcyjna klasa `MenuItem` (pozycja w karcie) z polami: identyfikator, nazwa, "
                "opis, cena, kategoria i oznaczenia (np. „wege”). Cena jest liczbą całkowitą w groszach. "
                "Klasa ma metodę `price()` oraz abstrakcyjną metodę `kind()`, którą nadpisują konkretne "
                "klasy `Drink` (napój) i `Dish` (danie). Dzięki temu nie da się utworzyć „pozycji w ogóle” - "
                "każda pozycja jest napojem albo daniem.")
    rysunek(doc, "diagram_klas_etap2.png", 10.5, "Rys. 2.1. Diagram klas logiki aplikacji (etap 2)")
    akapit(doc, "Klasa `Category` grupuje pozycje jednej kategorii (np. „Kawy z ładowni”), a `Menu` przechowuje "
                "listę kategorii i pozwala znaleźć pozycję po identyfikatorze (`item()`). Pozycje tworzy "
                "fabryka `MenuItemFactory` (punkt 2.2). Koszyk `Cart` składa się z wpisów `CartItem`; każdy "
                "wpis wskazuje pozycję menu i ilość, a jego wartość liczy metoda `value()`. Sumę koszyka "
                "zwraca `total()`. Klasa `Tavern` reprezentuje jedną sesję kiosku: łączy menu z koszykiem "
                "i udostępnia interfejsowi metodę `add_to_cart()`.")

    # --- 2.2 ---------------------------------------------------------------------
    doc.add_heading("2.2. Fabryka w projekcie", level=2)
    akapit(doc, "Menu jest zapisane w pliku `dane/menu.json`. Każda pozycja ma w nim pole `typ` o wartości "
                "„napoj” albo „danie”. Program musi na tej podstawie utworzyć obiekt właściwej klasy, a reszta "
                "kodu - wczytywanie menu, koszyk i interfejs - nie powinna znać konkretnych klas pozycji "
                "ani wywoływać ich konstruktorów. Tę odpowiedzialność przejmuje fabryka.")
    akapit(doc, "Wybraliśmy wariant **fabryki prostej z rejestrem typów** (ang. Simple Factory). Klasa "
                "`MenuItemFactory` przechowuje słownik, który przypisuje wartości pola `typ` funkcję tworzącą "
                "obiekt. Metoda `create()` wybiera funkcję na podstawie danych pozycji i zwraca gotowy obiekt "
                "typu `MenuItem`; nieznany typ kończy się wyjątkiem `ValueError` z nazwą tego typu. Metoda "
                "`register()` dopisuje do rejestru nowy rodzaj pozycji.")
    listing(doc, LISTING_FABRYKI, "Listing 2.1. Fabryka pozycji menu (menu/fabryka.py, fragment)")
    akapit(doc, "Role klas we wzorcu:")
    tabela(doc, [
        ("Element", "Rola"),
        ("MenuItemFactory", "fabryka - wybiera i tworzy obiekt na podstawie pola „typ”"),
        ("MenuItem", "wspólny, abstrakcyjny typ obiektów zwracanych przez fabrykę"),
        ("Drink, Dish", "konkretne produkty fabryki; tworzą je funkcje _create_drink i _create_dish"),
        ("load_menu()", "klient fabryki - czyta plik JSON i dla każdej pozycji wywołuje create(); "
                        "nie zna klas Drink i Dish"),
        ("Tavern, interfejs", "korzystają z gotowego obiektu Menu; nie tworzą pozycji samodzielnie"),
    ], [4.0, 13.0], pogrubiona_kolumna=0)
    akapit(doc, "Wariant z rejestrem odpowiada problemowi projektu: dane opisują rodzaj pozycji kluczem, więc "
                "potrzebne jest jedno miejsce, które zamienia klucz na klasę. Klasyczna metoda wytwórcza "
                "(Factory Method) wymagałaby hierarchii klas twórców, a w tawernie nie ma naturalnej rodziny "
                "twórców - przy dwóch rodzajach pozycji podklasy fabryki byłyby sztuczne. W Pythonie funkcję "
                "tworzącą można po prostu zapisać w słowniku. Pozostałe rozważane rozwiązania opisuje "
                "punkt 2.4.")
    akapit(doc, "**Co trzeba zmienić, żeby rozszerzyć menu:**")
    punkt(doc, "**nowe danie lub nowa kategoria** - wystarczy dopisać pozycję albo kategorię w pliku "
               "`dane/menu.json`; kod programu się nie zmienia;")
    punkt(doc, "**nowy rodzaj pozycji** (np. zestaw) - nowa podklasa `MenuItem` z własną metodą `kind()` "
               "i rejestracja jej funkcji tworzącej przez `register()` (listing 2.2). Kod fabryki, funkcja "
               "`load_menu()` i interfejs pozostają bez zmian, co jest zgodne z zasadą otwarte-zamknięte "
               "(Open/Closed).")
    listing(doc, LISTING_NOWY_TYP, "Listing 2.2. Dodanie nowego rodzaju pozycji bez zmiany fabryki")
    akapit(doc, "Oba przypadki sprawdzają testy jednostkowe w pliku `test_menu.py`: wczytanie nowej "
                "kategorii z samego pliku JSON oraz rejestracja nowego rodzaju pozycji.")

    # --- 2.3 ---------------------------------------------------------------------
    doc.add_heading("2.3. Oddzielenie logiki od interfejsu", level=2)
    akapit(doc, "Kod jest podzielony na dwie warstwy. Logika aplikacji znajduje się w pakiecie "
                "`czarna_tawerna` i nie importuje biblioteki Streamlit. Interfejs to plik `app.py`, który "
                "tylko wyświetla dane i wywołuje metody klas logiki. Pakiet logiki dzieli się na moduły "
                "odpowiadające rolom w zespole, a zależności między nimi idą w jedną stronę:")
    tabela(doc, [
        ("Moduł", "Zawartość", "Zależy od"),
        ("interfejs", "Tavern - stan sesji kiosku (menu i koszyk)", "zamowienia, menu"),
        ("zamowienia", "Cart, CartItem - koszyk", "menu"),
        ("menu", "MenuItem, Drink, Dish, Category, Menu, MenuItemFactory, load_menu()", "pieniadze"),
        ("pieniadze", "pln() - zamiana złotych na grosze, format_pln() - zapis „14,50 zł”", "-"),
    ], [3.0, 10.5, 3.5], pogrubiona_kolumna=0)
    akapit(doc, "Interfejs korzysta z logiki w następujący sposób:")
    punkt(doc, "przy pierwszym uruchomieniu `app.py` tworzy obiekt `Tavern` i zapisuje go w `st.session_state`. "
               "Streamlit wykonuje skrypt od nowa po każdym kliknięciu, a obiekt w stanie sesji przetrwa "
               "kolejne przeładowania - razem z koszykiem;")
    punkt(doc, "menu wyświetlane jest w zakładkach kategorii na podstawie `tawerna.menu.kategorie`; przy "
               "pozycji widać nazwę, opis, rodzaj (`kind()`) i cenę (`price()`, sformatowaną przez "
               "`format_pln()`);")
    punkt(doc, "przycisk „Do koszyka” wywołuje `tawerna.add_to_cart(id, ilosc)` - interfejs przekazuje tylko "
               "identyfikator pozycji i ilość;")
    punkt(doc, "panel koszyka pokazuje wpisy z `koszyk.pozycje` z wartościami `value()` i sumą `total()`, "
               "a przycisk „Usuń” wywołuje `koszyk.remove(wpis)`.")
    akapit(doc, "Interfejs nie liczy cen i nie sprawdza reguł - robią to klasy logiki. Niedozwolone operacje "
                "(ilość mniejsza niż 1, usunięcie pozycji spoza koszyka, nieznany typ pozycji w pliku) "
                "zgłaszają wyjątek `ValueError`, a brak pozycji o podanym identyfikatorze - `KeyError`. "
                "Interfejs nie dopuszcza do takich sytuacji, np. pole ilości przyjmuje tylko wartości od 1 "
                "do 20. Dzięki temu podziałowi całą logikę można testować bez uruchamiania interfejsu, "
                "a interfejs można by wymienić bez zmian w logice. W etapie 3 interfejs podzielono na "
                "plik `app.py` (punkt wejścia) i dwie strony w katalogu `app_pages/` - kiosk dla klienta "
                "i stronę obsługi (punkt 3.6); zasada podziału na logikę i interfejs się nie zmieniła.")

    # --- 2.4 ---------------------------------------------------------------------
    doc.add_heading("2.4. Decyzje projektowe", level=2)
    akapit(doc, "Najważniejszą decyzją etapu był sposób zapisu kwot. Liczby zmiennoprzecinkowe dają błędy "
                "zaokrągleń - w Pythonie `1.10 + 2.20` daje `3.3000000000000003`. Dlatego wszystkie kwoty "
                "są liczbami całkowitymi w groszach: ceny z pliku menu (w złotych) zamienia na grosze funkcja "
                "`pln()`, a złote pojawiają się dopiero przy wyświetlaniu (`format_pln()`). Dodawanie "
                "i mnożenie liczb całkowitych jest dokładne, co potwierdza test dokładności kwot "
                "w pliku `test_zamowienia.py` (1,10 zł + 2,20 zł = 3,30 zł). Pozostałe "
                "decyzje zestawia tabela 2.1.")
    podpis = akapit(doc, "Tabela 2.1. Decyzje projektowe etapu 2", size=Pt(10), italic=True)
    podpis.paragraph_format.keep_with_next = True
    podpis.paragraph_format.space_after = Pt(2)
    tabela(doc, [
        ("Decyzja", "Uzasadnienie", "Rozważane alternatywy"),
        ("Kwoty w groszach (int)", "dokładne obliczenia, prosty typ, łatwe testy",
         "float - błędy zaokrągleń; Decimal - dokładny, ale wymaga pilnowania konwersji przy każdej "
         "operacji"),
        ("Menu w pliku JSON", "zmiana karty bez zmiany kodu",
         "menu zapisane w kodzie - każda zmiana karty to zmiana programu; baza danych - zbędna przy tej "
         "skali"),
        ("Fabryka prosta z rejestrem typów", "jedno miejsce zamienia pole „typ” na klasę; nowe rodzaje "
         "pozycji bez zmiany fabryki",
         "instrukcja if/match w load_menu() - każdy nowy typ zmienia ten kod; Factory Method - sztuczna "
         "hierarchia twórców; Abstract Factory - brak rodzin produktów"),
        ("Klasa abstrakcyjna MenuItem", "wspólny typ dla fabryki, koszyka i interfejsu; nie da się "
         "utworzyć pozycji bez rodzaju",
         "jedna klasa z polem „rodzaj” - rozbudowa wymagałaby instrukcji warunkowych"),
        ("Moduły według ról w zespole, zależności w jedną stronę", "każda osoba ma swój moduł, brak cykli "
         "importów", "jeden moduł logiki; podział według warstw technicznych"),
        ("Koszyk jako lista wpisów (pozycja + ilość)", "każde dodanie to osobny wiersz, który klient może "
         "usunąć; gotowe na pozycje z różnymi dodatkami w kolejnych etapach",
         "słownik identyfikator → ilość - prostszy, ale nie odróżni wariantów tej samej pozycji"),
        ("Stan kiosku w obiekcie Tavern w st.session_state", "koszyk przetrwa przeładowania Streamlit",
         "zmienne globalne modułu - wspólne dla wszystkich użytkowników"),
        ("Nazwy klas i metod po angielsku, pozostałe po polsku", "wymóg konwencji PEP 8 przy zachowaniu "
         "polskich nazw dziedzinowych", "wszystko po polsku - niezgodne z wymaganiami; wszystko po "
         "angielsku - trudniejsze dla zespołu przy nazwach z karty"),
    ], [4.2, 5.8, 7.0], pogrubiona_kolumna=0)

    # --- 2.5 ---------------------------------------------------------------------
    doc.add_heading("2.5. Zrzuty ekranu", level=2)
    akapit(doc, "Rysunek 2.2 przedstawia kiosk: logo tawerny, menu w zakładkach kategorii w postaci kafelków "
                "z grafikami produktów oraz koszyk w panelu bocznym z trzema pozycjami i wartością koszyka.")
    akapit(doc, "Logo tawerny i grafiki produktów wygenerowano modelem AI Nano Banana (Google Gemini). "
                "Grafiki produktów są poglądowe i nie przedstawiają prawdziwych potraw ani napojów. Plik grafiki nazywa się tak jak "
                "identyfikator pozycji w menu, a pozycja bez grafiki dostaje grafikę zastępczą. Pochodzenie "
                "grafik opisuje też plik `ZRODLA.md` w katalogu z grafikami.")
    rysunek(doc, "zrzut_kiosk_menu_koszyk.png", 17.0,
            "Rys. 2.2. Kiosk Czarnej Tawerny - menu i koszyk")
    akapit(doc, "Rysunek 2.3 przedstawia wynik testów jednostkowych z etapu 2: 12 testów w trzech plikach: "
                "`test_menu.py` (menu i fabryka), `test_zamowienia.py` (koszyk i dokładność kwot) oraz "
                "`test_tawerna.py` (stan sesji kiosku). Cztery z nich sprawdzają przypadki błędne, a każdy test "
                "porównuje konkretny wynik z oczekiwanym. Wszystkie testy przechodzą.")
    rysunek(doc, "zrzut_pytest.png", 17.0, "Rys. 2.3. Wynik testów jednostkowych (pytest -v)")


LISTING_DEKORATORA = '''
class AddOnDecorator(Product):
    def __init__(self, produkt: Product, dodatek: AddOn) -> None:
        if not dodatek.fits(produkt.item):
            raise ValueError(f"{dodatek.nazwa} nie pasuje do: "
                             f"{produkt.item.nazwa}")
        if produkt.add_on_counts().get(dodatek, 0) >= MAX_SZTUK_DODATKU:
            raise ValueError(f"{dodatek.nazwa}: najwyżej "
                             f"{MAX_SZTUK_DODATKU} sztuk")
        self._produkt = produkt
        self._dodatek = dodatek

    def price(self) -> int:
        return self._produkt.price() + self._dodatek.cena

    def add_ons(self) -> list[AddOn]:
        return self._produkt.add_ons() + [self._dodatek]


def compose(pozycja: MenuItem,
            dodatki: Mapping[AddOn, int] | None = None) -> Product:
    produkt: Product = BaseProduct(pozycja)
    for dodatek, sztuki in (dodatki or {}).items():
        for _ in range(sztuki):
            produkt = AddOnDecorator(produkt, dodatek)
    return produkt
'''

LISTING_RABATOW = '''
def applied_discounts(self) -> list[AppliedDiscount]:
    kwota, wynik = self.total(), []
    for strategia in (self._rabat_za_kwote, self._kod or NoDiscount()):
        rabat = min(strategia.discount(kwota), kwota)  # nie poniżej 0 zł
        if rabat:
            wynik.append(AppliedDiscount(strategia.description, rabat))
        kwota -= rabat
    return wynik
'''

LISTING_NOWY_RABAT = '''
class CodeCentsDiscount(DiscountStrategy):
    """Kod rabatowy: grosze gratis (kwota zaokrąglona w dół do złotówki)."""

    def __init__(self, kod: str) -> None:
        self.kod = kod

    def discount(self, kwota: int) -> int:
        return kwota % 100

    @property
    def description(self) -> str:
        return f"Kod {self.kod} (grosze gratis)"

# open_tavern(): rejestracja nowego typu i przekazanie fabryki
fabryka = DiscountFactory()
fabryka.register("kod_grosze",
                 lambda d: CodeCentsDiscount(normalize_code(d["kod"])))
rabaty = load_discounts(katalog_danych / "rabaty.json", fabryka)

# dane/rabaty.json, lista "kody":
{"typ": "kod_grosze", "kod": "GROSZE"}
'''

LISTING_OBSERWATORA = '''
class Order:
    def add_observer(self, obserwator: OrderObserver) -> None:
        self._obserwatorzy.append(obserwator)

    def _notify(self, zdarzenie: OrderEvent) -> None:
        for obserwator in list(self._obserwatorzy):
            obserwator.update(self, zdarzenie)

    def place(self, numeracja: OrderNumbering, chwila: datetime) -> None:
        self._check_open()
        if self.is_empty():
            raise ValueError("Nie można złożyć pustego zamówienia")
        self.numer = numeracja.next_number(chwila.year)
        self.data_zlozenia = chwila
        self._notify(OrderEvent.ZLOZONO)


class Galley(OrderObserver):
    def update(self, zamowienie: Order, zdarzenie: OrderEvent) -> None:
        with self._blokada:
            if zdarzenie is OrderEvent.ZLOZONO:
                self._zamowienia.append(zamowienie)
            elif (zdarzenie is OrderEvent.ZMIENIONO_STATUS
                  and zamowienie.status is OrderStatus.ZREALIZOWANO
                  and zamowienie in self._zamowienia):
                self._zamowienia.remove(zamowienie)
'''

LISTING_STATUSOW = '''
DOZWOLONE_PRZEJSCIA: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.W_REALIZACJI: frozenset({OrderStatus.DO_ODBIORU}),
    OrderStatus.DO_ODBIORU: frozenset({OrderStatus.ZREALIZOWANO,
                                       OrderStatus.W_REALIZACJI}),
    OrderStatus.ZREALIZOWANO: frozenset(),
}


class Order:
    def change_status(self, nowy: OrderStatus) -> None:
        if self.status is None:
            raise ValueError("Status ma tylko złożone zamówienie")
        if nowy not in DOZWOLONE_PRZEJSCIA[self.status]:
            raise ValueError(f"Zamówienie {self.numer}: nie można zmienić "
                             f"statusu „{self.status.value}” na „{nowy.value}”")
        self.status = nowy
        self._notify(OrderEvent.ZMIENIONO_STATUS)
'''

LISTING_HISTORII = '''
{"numer": "CT-2026-0002", "data": "2026-12-07T00:30:34",
 "pozycje": [{"id": "grog_bosmana", "nazwa": "Grog Bosmana",
              "opis": "Grog Bosmana + 2× Miód",
              "dodatki": [{"id": "miod", "nazwa": "Miód", "sztuk": 2}],
              "ilosc": 2, "cena": 1800, "wartosc": 3600}],
 "wartosc": 3600,
 "rabaty": [{"opis": "Kod SKARB10 (−10 zł)", "kwota": 1000}],
 "do_zaplaty": 2600}
'''

# hasło strony obsługi do punktu 3.6 - w pliku poza repozytorium (publiczne repo
# nie może go zdradzać; to samo hasło działa w Streamlit Cloud)
PLIK_HASLA = KATALOG / "haslo_obslugi.txt"
HASLO_OBSLUGI = (PLIK_HASLA.read_text(encoding="utf-8").strip() if PLIK_HASLA.exists()
                 else "[uzupełnij - brak sprawozdanie/haslo_obslugi.txt]")


def podpis_tabeli(doc, tekst):
    podpis = akapit(doc, tekst, size=Pt(10), italic=True)
    podpis.paragraph_format.keep_with_next = True
    podpis.paragraph_format.space_after = Pt(2)


def rozdzial_3(doc):
    tytul = doc.add_heading("3. Dodatki, rabaty i składanie zamówienia", level=1)
    tytul.paragraph_format.page_break_before = True
    akapit(doc, "W etapie 3 kiosk pozwala dobrać do pozycji dodatki („łupy”) w dowolnych ilościach, "
                "naliczyć rabaty, złożyć zamówienie z numerem, datą i godziną oraz przekazać je kuchni, "
                "dziennikowi i statystykom sprzedaży. W kodzie pracują teraz wszystkie cztery wzorce "
                "przyjęte przez zespół: Fabryka (z etapu 2, teraz także dla rabatów), Dekorator, "
                "Strategia i Obserwator. Interfejs dostał dwie nowe strony: stronę obsługi z hasłem, "
                "na której pracownik widzi Kambuz i Statystyki oraz zmienia status zamówień, i tablicę "
                "zamówień przy kasie, na której klient widzi, czy jego zamówienie jest gotowe (punkt 3.6).")

    # --- 3.1 ---------------------------------------------------------------------
    doc.add_heading("3.1. Diagram klas", level=2)
    akapit(doc, "Rysunek 3.1 przedstawia wszystkie klasy logiki aplikacji i powiązania między nimi. "
                "Żeby diagram zmieścił się na stronie, pokazuje same nazwy klas; pola i metody klas "
                "każdego wzorca przedstawiają rysunki 3.2-3.4 w kolejnych punktach.")
    rysunek(doc, "diagram_klas_etap3.png", 17.0,
            "Rys. 3.1. Diagram klas logiki aplikacji (etap 3) - przegląd")
    akapit(doc, "W porównaniu z etapem 2 doszły dwa pakiety i kilka nowych klas. Zależności między "
                "pakietami nadal idą w jedną stronę:")
    tabela(doc, [
        ("Pakiet", "Nowe w etapie 3", "Zależy od"),
        ("interfejs", "SharedResources (zasoby wspólne dla kiosków), open_tavern(); Tavern trzyma "
                      "bieżące Order", "obserwatorzy, zamowienia, personalizacja, menu"),
        ("obserwatorzy", "Galley (Kambuz), Logbook (dziennik pokładowy), SalesStats (statystyki), "
                         "order_record()", "zamowienia"),
        ("zamowienia", "Order, OrderEvent, OrderObserver, OrderNumbering; strategie rabatów, "
                       "DiscountFactory, DiscountCatalog", "personalizacja, pieniadze"),
        ("personalizacja", "Product, BaseProduct, AddOnDecorator, compose()", "menu"),
        ("menu", "AddOn, pole grupa_dodatkow w MenuItem, Menu.add_ons_for()", "pieniadze"),
    ], [3.0, 10.0, 4.0], pogrubiona_kolumna=0)
    akapit(doc, "Wpis koszyka `CartItem` wskazuje teraz produkt (`Product`), a nie samą pozycję menu - "
                "dzięki temu koszyk, zamówienie, rabaty i obserwatorzy nie muszą wiedzieć, czy "
                "pozycja ma dodatki. Koszyk jest częścią zamówienia `Order`, które istnieje od początku "
                "sesji klienta.")

    # --- 3.2 ---------------------------------------------------------------------
    doc.add_heading("3.2. Dekorator w projekcie", level=2)
    akapit(doc, "**Problem.** Cena i opis produktu zależą od wybranych dodatków, a klient może je dowolnie "
                "łączyć i powtarzać, np. Latte Bosmana z dwoma shotami espresso i syropem. Do kaw pasuje "
                "7 dodatków, każdy w liczbie od 0 do 5 sztuk, co daje 6⁷ = 279 936 wariantów jednej kawy. "
                "Gdyby każda kombinacja pozycji i dodatków była osobną klasą (np. „LatteZSyropem”), "
                "liczba klas rosłaby wykładniczo z każdym nowym dodatkiem, "
                "a zmiana ceny dodatku wymagałaby poprawek w tysiącach miejsc.")
    akapit(doc, "**Rozwiązanie.** Każda sztuka dodatku to osobna warstwa - obiekt `AddOnDecorator`, który "
                "owija dowolny produkt i ma ten sam interfejs co on. Metoda `price()` warstwy zwraca cenę "
                "owiniętego produktu powiększoną o cenę dodatku, a `add_ons()` - listę dodatków produktu "
                "z dopisanym swoim. Powtórzony dodatek to po prostu kilka warstw z tym samym `AddOn`. "
                "Opis „Latte Bosmana + 2× Shot espresso, Syrop smakowy” oraz liczby sztuk tworzy klasa "
                "bazowa `Product` na podstawie `add_ons()`, więc dekorator nie musi ich znać.")
    rysunek(doc, "diagram_dekorator.png", 15.0, "Rys. 3.2. Klasy Dekoratora (pakiet personalizacja)")
    podpis_tabeli(doc, "Tabela 3.1. Role klas we wzorcu Dekorator")
    tabela(doc, [
        ("Rola we wzorcu", "Klasa", "Zadanie"),
        ("komponent", "Product (ABC)", "wspólny interfejs: item, price(), add_ons(), description()"),
        ("komponent konkretny", "BaseProduct", "sama pozycja z menu; cena pozycji, brak dodatków"),
        ("dekorator", "AddOnDecorator", "owija produkt i dokłada jedną sztukę dodatku; sprawdza, czy "
                                        "dodatek pasuje i czy nie ma już 5 sztuk"),
        ("dane dekoratora", "AddOn", "dodatek z pliku menu: nazwa, cena, grupy, do których pasuje"),
        ("klient", "compose(), Tavern", "składa produkt z wyboru klienta; koszyk i zamówienie znają tylko "
                                        "Product"),
    ], [3.6, 3.6, 9.8], pogrubiona_kolumna=0)
    listing(doc, LISTING_DEKORATORA,
            "Listing 3.1. Dekorator dodatku i składanie produktu (personalizacja/produkt.py, fragment)")
    akapit(doc, "Przykład: `compose(latte, {shot: 2, syrop: 1})` tworzy trzy warstwy wokół "
                "`BaseProduct(latte)`; cena to 15 zł + 4 zł + 4 zł + 3 zł = 26 zł (rysunek 3.5). "
                "Dodatki są podzielone na pięć grup: kawy, napoje z Tortugi, zimne trunki, prowiant "
                "wytrawny i słodkie. Pozycja dziedziczy grupę po kategorii (pole `dodatki` w pliku menu), "
                "a pojedyncza pozycja może ją nadpisać - owsianka i rogalik dostają dodatki słodkie. "
                "Dodatek może należeć do kilku grup, np. syrop smakowy pasuje do kaw, Tortugi i zimnych "
                "trunków. Okno „Dobierz łupy” pokazuje tylko dodatki z grupy pozycji (`Menu.add_ons_for()`), "
                "a dekorator i tak odrzuca dodatek spoza grupy - reguły pilnuje logika, nie interfejs.")
    akapit(doc, "**Rozszerzanie.** Nowy dodatek to wpis w pliku `dane/menu.json` - kod się nie zmienia. "
                "Nowy rodzaj modyfikacji produktu (np. rozmiar napoju planowany w kolejnym etapie) to "
                "kolejna podklasa `Product`; koszyk, rabaty, zamówienie i obserwatorzy pozostaną bez zmian, "
                "bo korzystają tylko z interfejsu `Product`.")

    # --- 3.3 ---------------------------------------------------------------------
    doc.add_heading("3.3. Strategia w projekcie", level=2)
    akapit(doc, "**Problem.** Tawerna ma kilka rodzajów rabatu liczonych na różne sposoby: 10% za "
                "zamówienie od 150 zł, kod procentowy (AHOJ15 - 15%) i kod kwotowy (SKARB10 - 10 zł). "
                "Kody rabatowe nie łączą się ze sobą, ale kod łączy się z rabatem za kwotę. Lista rodzajów "
                "ma rosnąć bez zmian w kodzie zamówienia.")
    akapit(doc, "**Rozwiązanie.** Abstrakcyjna klasa `DiscountStrategy` ma metodę `discount(kwota)`, która "
                "zwraca kwotę rabatu w groszach, oraz właściwość `description` z opisem do podsumowania. "
                "Każdy rodzaj rabatu to podklasa licząca rabat po swojemu. Zamówienie (kontekst) trzyma "
                "dwie strategie: rabat za kwotę i kod klienta (albo `None`, gdy klient nie podał kodu - "
                "wtedy w obliczeniach zastępuje go `NoDiscount`). Kwotę do zapłaty liczy pętla z listingu "
                "3.2: najpierw rabat za kwotę, potem kod od kwoty już pomniejszonej.")
    rysunek(doc, "diagram_strategia.png", 13.0, "Rys. 3.3. Klasy Strategii (pakiet zamowienia)")
    podpis_tabeli(doc, "Tabela 3.2. Role klas we wzorcu Strategia")
    tabela(doc, [
        ("Rola we wzorcu", "Klasa", "Zadanie"),
        ("strategia", "DiscountStrategy (ABC)", "wspólny interfejs: discount(kwota), description"),
        ("strategie konkretne", "ThresholdDiscount", "procent od kwoty, gdy zamówienie osiąga próg; "
                                                     "poniżej progu zwraca 0"),
        ("", "CodePercentageDiscount", "kod rabatowy - procent od kwoty (zaokrąglenie w dół do grosza)"),
        ("", "CodeAmountDiscount", "kod rabatowy - stała kwota"),
        ("", "NoDiscount", "brak rabatu - zawsze 0"),
        ("kontekst", "Order", "trzyma strategie i liczy applied_discounts(), discount(), amount_due()"),
        ("tworzenie (Fabryka)", "DiscountFactory, DiscountCatalog", "tworzą strategie z pliku "
                                                                     "dane/rabaty.json; katalog wyszukuje kod"),
    ], [3.6, 4.6, 8.8], pogrubiona_kolumna=0)
    listing(doc, LISTING_RABATOW, "Listing 3.2. Naliczanie rabatów w zamówieniu (zamowienia/zamowienie.py)")
    akapit(doc, "Kod nie sprawdza rodzaju rabatu: pętla wywołuje na każdej strategii tę samą metodę "
                "`discount()`. Jedyny warunek, `if rabat`, sprawdza kwotę (żeby nie pokazywać pozycji "
                "„−0 zł”), a nie klasę obiektu. Przykład z rysunku 3.6: koszyk 157 zł, rabat za kwotę "
                "−15,70 zł, kod AHOJ15 liczony od 141,30 zł daje −21,19 zł, do zapłaty 120,11 zł. Błędny "
                "kod obsługuje katalog: `DiscountCatalog.code()` zgłasza `ValueError` z treścią "
                "„Nieznany kod rabatowy”, kiosk pokazuje ją pod polem kodu, a zamówienie się nie zmienia.")
    akapit(doc, "**Nowy rabat** dodaje się w trzech krokach (listing 3.3): nowa podklasa `DiscountStrategy`, "
                "rejestracja jej typu w fabryce metodą `register()` i wpis w pliku `dane/rabaty.json`. "
                "Klasa `Order`, istniejące strategie, kod fabryki i interfejs się nie zmieniają, bo "
                "zamówienie zna tylko abstrakcję `DiscountStrategy`, a kiosk tylko wyświetla opisy "
                "i kwoty. Jedyne dopisane miejsce to funkcja `open_tavern()`, która składa aplikację "
                "i przekazuje fabrykę do `load_discounts()`. To zasada otwarte-zamknięte (Open/Closed): "
                "kod jest otwarty na nowe rodzaje rabatów i zamknięty na zmiany.")
    listing(doc, LISTING_NOWY_RABAT, "Listing 3.3. Przykład dodania nowego rodzaju rabatu (nie ma go w projekcie)")

    # --- 3.4 ---------------------------------------------------------------------
    doc.add_heading("3.4. Obserwator w projekcie", level=2)
    akapit(doc, "**Problem.** Złożone zamówienie musi trafić do kuchni, zapisać się w historii i zwiększyć "
                "statystyki sprzedaży. Gdyby zamówienie wywoływało te klasy bezpośrednio, każda nowa "
                "reakcja (np. paragon PDF) wymagałaby zmiany klasy `Order`.")
    akapit(doc, "**Podmiotem** jest bieżące zamówienie `Order`. Trzyma listę obiektów typu `OrderObserver` "
                "i po każdym zdarzeniu wywołuje na każdym z nich `update(zamowienie, zdarzenie)`. "
                "Zamówienie importuje tylko abstrakcyjną klasę `OrderObserver` - nie zna klas `Galley`, "
                "`Logbook` ani `SalesStats`. Obserwatorów podpina `Tavern` przy tworzeniu każdego nowego "
                "zamówienia, biorąc ich listę z `SharedResources.observers()`.")
    rysunek(doc, "diagram_obserwator.png", 12.0, "Rys. 3.4. Klasy Obserwatora")
    podpis_tabeli(doc, "Tabela 3.3. Zdarzenia zamówienia")
    tabela(doc, [
        ("Zdarzenie (OrderEvent)", "Kiedy zamówienie je zgłasza"),
        ("DODANO_POZYCJE", "add() - klient dodał produkt do koszyka"),
        ("USUNIETO_POZYCJE", "remove() - klient usunął wpis z koszyka"),
        ("ZMIENIONO_KOD", "set_code(), remove_code() - klient podał albo usunął kod rabatowy"),
        ("ZLOZONO", "place() - zamówienie dostało numer, datę, godzinę i status „W realizacji”"),
        ("ZMIENIONO_STATUS", "change_status() - obsługa zmieniła status złożonego zamówienia"),
    ], [4.5, 12.5], pogrubiona_kolumna=0)
    podpis_tabeli(doc, "Tabela 3.4. Obserwatorzy i ich zadania")
    tabela(doc, [
        ("Obserwator", "Co robi po zdarzeniu", "Gdzie widać efekt"),
        ("Galley (Kambuz)", "ZLOZONO: dopisuje zamówienie do listy, od najstarszego; ZMIENIONO_STATUS "
                            "na „Zrealizowano”: usuwa je z listy",
         "zakładka „Kambuz” na stronie obsługi (rys. 3.8) i tablica zamówień (rys. 3.9)"),
        ("Logbook (dziennik pokładowy)", "dopisuje zamówienie jako wiersz JSON do pliku "
                                          "dane/historia/zamowienia.jsonl (ZLOZONO)", "plik historii (listing 3.6)"),
        ("SalesStats (statystyki)", "zwiększa liczbę zamówień, utarg, sumę rabatów i liczniki pozycji "
                                    "i dodatków (ZLOZONO)", "zakładka „Statystyki” (rys. 3.10)"),
    ], [3.8, 7.7, 5.5], pogrubiona_kolumna=0)
    akapit(doc, "Obserwatorzy otrzymują wszystkie zdarzenia, a każdy sam decyduje, na które reaguje - dziennik "
                "i statystyki tylko na złożenie zamówienia, Kambuz także na zmianę statusu. Wszyscy są wspólni dla wszystkich kiosków "
                "(jeden obiekt `SharedResources` na aplikację), więc kuchnia widzi zamówienia z każdego "
                "kiosku. Po ponownym uruchomieniu aplikacji statystyki i numeracja odtwarzają się "
                "z pliku historii - dziennik i statystyki używają tego samego formatu rekordu "
                "(`order_record()`).")
    listing(doc, LISTING_OBSERWATORA,
            "Listing 3.4. Powiadamianie obserwatorów i obserwator Kambuz (fragmenty)")
    akapit(doc, "**Statusy zamówienia.** Złożone zamówienie ma status „W realizacji”. Obsługa zmienia go "
                "w Kambuzie przyciskami na „Do odbioru”, a po wydaniu na „Zrealizowano”; z „Do odbioru” "
                "można wrócić do „W realizacji”, gdy pracownik kliknie przez pomyłkę. Statusy to typ "
                "wyliczeniowy `OrderStatus`, a dozwolone przejścia zapisano jako dane - słownik "
                "`DOZWOLONE_PRZEJSCIA` (listing 3.5). Metoda `change_status()` odrzuca zmianę zamówienia "
                "niezłożonego, przeskok statusu i każdą zmianę po „Zrealizowano” (`ValueError`), "
                "a po udanej zmianie powiadamia obserwatorów zdarzeniem `ZMIENIONO_STATUS`. Zmiana statusu "
                "nie narusza zasady, że złożonego zamówienia nie można zmieniać - pozycje, kwoty i kod "
                "zostają takie same.")
    listing(doc, LISTING_STATUSOW,
            "Listing 3.5. Dozwolone przejścia i zmiana statusu (zamowienia/zamowienie.py, fragment)")
    akapit(doc, "Kambuz reaguje na `ZMIENIONO_STATUS` tak samo bez względu na to, kto zmienił status: "
                "zamówienie zrealizowane usuwa z listy (listing 3.4). Tablica zamówień przy kasie nie jest "
                "osobnym obserwatorem - czyta tę samą listę z Kambuza i dzieli ją na kolumny metodą "
                "`with_status()`, więc kuchnia i tablica nie mogą pokazać różnych stanów. Statusy są "
                "przechowywane tylko w pamięci aplikacji; po ponownym uruchomieniu Kambuz i tablica są "
                "puste, a historia i statystyki zostają w pliku.")
    akapit(doc, "**Nowy obserwator** (np. drukarka paragonów) to nowa podklasa `OrderObserver` z metodą "
                "`update()` i dopisanie jej obiektu do zasobów wspólnych: pole w `SharedResources`, "
                "utworzenie w `open_tavern()` i pozycja na liście `observers()`. Klasa `Order` się nie "
                "zmienia, bo powiadamia każdy obiekt z listy w ten sam sposób.")
    akapit(doc, "**Składanie zamówienia.** Przycisk „Zamawiam” jest nieaktywny, gdy koszyk jest pusty, "
                "a sama logika też odrzuca puste zamówienie (`ValueError`). `Order.place()` nadaje numer "
                "w postaci `CT-RRRR-NNNN` (np. CT-2026-0001; licznik nie zeruje się i jest odtwarzany "
                "z historii) oraz datę i godzinę. Po złożeniu każda próba zmiany zamówienia zgłasza "
                "`ValueError`, a `Tavern` od razu zaczyna nowe, puste zamówienie z tymi samymi "
                "obserwatorami.")

    # --- 3.5 ---------------------------------------------------------------------
    doc.add_heading("3.5. Decyzje projektowe", level=2)
    akapit(doc, "Tabela 3.5 zestawia najważniejsze decyzje etapu 3 z uzasadnieniem i rozważanymi "
                "alternatywami.")
    podpis_tabeli(doc, "Tabela 3.5. Decyzje projektowe etapu 3")
    tabela(doc, [
        ("Decyzja", "Uzasadnienie", "Rozważane alternatywy"),
        ("Dekorator na jedną sztukę dodatku, powtórzenie = kolejna warstwa",
         "jedna klasa obsługuje dowolne kombinacje i powtórzenia; cena liczy się sama przez złożenie "
         "warstw", "dekorator z polem „sztuk” - dwie drogi na to samo; klasy dla kombinacji - eksplozja "
                   "klas; lista dodatków w produkcie liczona pętlą - każdy nowy rodzaj modyfikacji "
                   "zmieniałby tę klasę"),
        ("Pięć grup dodatków; grupa pozycji z kategorii z możliwością nadpisania; dodatek z listą grup",
         "do grogu i lemoniady nie pasuje mleko ani shot espresso; wyjątki (owsianka, rogalik) bez "
         "zmiany kodu; dodatek wspólny jest w pliku raz i liczy się w statystykach razem",
         "dwie grupy (napoje, jedzenie) - pierwsza wersja, okazała się za szeroka; osobny wpis "
         "dodatku w każdej grupie - powtórzone dane"),
        ("Zamówienie (Order) istnieje od początku sesji i zawiera koszyk",
         "powiadomienia o dodaniu pozycji i zmianie kodu wymagają podmiotu przed złożeniem",
         "zamówienie tworzone z koszyka dopiero przy „Zamawiam” - przed złożeniem nie byłoby kogo "
         "obserwować"),
        ("Dwie strategie w stałej kolejności: rabat za kwotę, potem kod",
         "realizuje regułę „kody się nie łączą, kod łączy się z rabatem za kwotę” bez sprawdzania "
         "rodzaju rabatu", "lista dowolnych strategii - łatwo połączyć dwa kody; rabat liczony od "
                           "pełnej kwoty dla obu - łączny rabat byłby wyższy, niż ustalił zespół"),
        ("Kod rabatowy wpisywany przez klienta, rabat za kwotę naliczany sam",
         "w kiosku samoobsługowym klient nie może sam wybrać np. rabatu studenckiego - kod jest "
         "dowodem uprawnienia; próg nie wymaga żadnej akcji", "lista rabatów do wyboru - każdy "
                                                             "klient wybrałby najwyższy"),
        ("Kody w pliku dane/rabaty.json tworzone przez fabrykę z rejestrem",
         "nowy kod bez zmiany programu; ten sam wariant fabryki co dla menu",
         "kody w kodzie programu; if/match po polu „typ”"),
        ("Numer CT-RRRR-NNNN, licznik bez zerowania odtwarzany z historii",
         "czytelny dla klienta i unikalny; bez osobnego pliku licznika",
         "numer od 1 w każdej sesji - powtarzałby się; zerowanie co rok - ryzyko pomyłek"),
        ("Historia w JSON Lines, statystyki odtwarzane z historii",
         "dopisanie jednego wiersza bez przepisywania pliku; jedno źródło danych",
         "jeden plik JSON - przepisywany przy każdym zamówieniu; osobny plik statystyk - dwa źródła "
         "mogą się rozjechać; baza danych - zbędna przy tej skali"),
        ("Obserwatorzy i numeracja wspólne dla aplikacji (st.cache_resource), zamówienie w sesji",
         "jedna kuchnia i jedna historia dla wszystkich kiosków, a każdy klient ma swój koszyk",
         "obserwatorzy w sesji - każdy kiosk miałby własną kuchnię"),
        ("Osobna strona obsługi z jednym wspólnym hasłem, bez linku w kiosku",
         "klient widzi tylko menu i koszyk; utarg i kuchnia nie są dla klientów",
         "zakładki w kiosku (pierwsza wersja) - każdy widział utarg; konta pracowników - zbędne przy "
         "jednej obsłudze"),
        ("Hasło zapisane tylko jako skrót PBKDF2 w pliku konfiguracji (st.secrets)",
         "hasła nie ma w kodzie ani w repozytorium; skrót z solą", "hasło otwartym tekstem w kodzie"),
        ("Trzy statusy jako typ wyliczeniowy ze słownikiem dozwolonych przejść; cofnięcie o jeden krok",
         "tyle potrzebuje kuchnia i klient przy kasie; reguła zapisana jako dane, bez łańcucha if; "
         "cofnięcie naprawia pomyłkę obsługi", "pięć statusów z opłaceniem i anulowaniem - płatności są "
                                               "poza kioskiem; wzorzec State - spoza czterech wzorców "
                                               "przyjętych przez zespół i za ciężki na trzy statusy; "
                                               "dowolna zmiana statusu bez reguł"),
        ("Tablica zamówień jako osobna strona bez hasła, czytająca listę z Kambuza",
         "pokazuje tylko numery, więc nie ma czego chronić; jedna lista dla kuchni i tablicy",
         "osobny obserwator tablicy - druga lista tych samych zamówień mogłaby się rozjechać "
         "z kuchnią; tablica jako zakładka kiosku"),
        ("Statusy tylko w pamięci aplikacji",
         "restart zdarza się rzadko, a kod zostaje prosty; historia i statystyki są w pliku",
         "zapis zmian statusu w historii i odtwarzanie Kambuza po restarcie - więcej kodu i testów"),
    ], [4.4, 6.1, 6.5], pogrubiona_kolumna=0)

    # --- 3.6 ---------------------------------------------------------------------
    doc.add_heading("3.6. Zrzuty ekranu", level=2)
    akapit(doc, "Rysunek 3.5 przedstawia okno „Dobierz łupy”, które kiosk otwiera po kliknięciu „Do koszyka” "
                "przy pozycji z dodatkami. Klient wybiera liczbę sztuk każdego dodatku pasującego do "
                "pozycji, a opis i cena pod listą przeliczają się po każdej zmianie. Rysunek 3.6 "
                "przedstawia panel koszyka z trzema pozycjami z dodatkami: wartość koszyka przekracza "
                "150 zł, więc naliczył się rabat za kwotę, a klient dodał kod AHOJ15. Podsumowanie "
                "pokazuje wartość koszyka, każdy rabat osobno, rabat łącznie i kwotę do zapłaty.")
    rysunki_obok(doc, [
        ("zrzut_dodatki.png", 8.0, "Rys. 3.5. Okno „Dobierz łupy” - cena na żywo"),
        ("zrzut_koszyk_rabat.png", 4.0, "Rys. 3.6. Koszyk z rabatami"),
    ])
    akapit(doc, "Po kliknięciu „Zamawiam” kiosk pokazuje numer zamówienia, datę, godzinę i kwotę do "
                "zapłaty, a koszyk jest znowu pusty - zaczyna się nowe zamówienie (rysunek 3.7).")
    akapit(doc, "Efekt pracy obserwatorów widać na stronie obsługi. Do strony prowadzi adres `/obsluga` "
                "(lokalnie http://localhost:8501/obsluga); kiosk nie ma do niej linku. Wejście wymaga "
                "hasła obsługi. W archiwum z projektem jest już plik z jego skrótem "
                "(`.streamlit/secrets.toml`), więc nic nie trzeba konfigurować.")
    akapit(doc, f"**Hasło do sprawdzenia projektu: {HASLO_OBSLUGI}**")
    akapit(doc, "Rysunek 3.8 przedstawia Kambuz po dwóch zamówieniach złożonych w kiosku: pierwsze "
                "obsługa oznaczyła jako „Do odbioru”, drugie jest „W realizacji”. Przy każdym zamówieniu są "
                "przyciski dozwolonych zmian statusu. Kambuz i Statystyki odświeżają się co 10 sekund.")
    rysunki_obok(doc, [
        ("zrzut_zlozone.png", 4.0, "Rys. 3.7. Złożone zamówienie"),
        ("zrzut_kambuz.png", 11.5, "Rys. 3.8. Strona obsługi - Kambuz (obserwator Galley)"),
    ])
    akapit(doc, "Rysunek 3.9 przedstawia tablicę zamówień przy kasie w tej samej chwili. Tablica jest pod "
                "adresem `/tablica` (lokalnie http://localhost:8501/tablica), nie wymaga hasła i odświeża "
                "się co 5 sekund. Pokazuje tylko numery - bez cen i zawartości zamówień; po kliknięciu "
                "„Zrealizowano” w Kambuzie numer znika z tablicy. Rysunek 3.10 przedstawia Statystyki "
                "sprzedaży po tych dwóch zamówieniach.")
    rysunek(doc, "zrzut_tablica.png", 14.0, "Rys. 3.9. Tablica zamówień przy kasie")
    rysunek(doc, "zrzut_statystyki.png", 15.0, "Rys. 3.10. Strona obsługi - Statystyki (obserwator SalesStats)")
    akapit(doc, "Trzeci obserwator zapisuje każde zamówienie w pliku `dane/historia/zamowienia.jsonl`, "
                "po jednym wierszu JSON na zamówienie. Listing 3.6 przedstawia drugi wiersz tego pliku "
                "(sformatowany dla czytelności). Kwoty są w groszach.")
    listing(doc, LISTING_HISTORII, "Listing 3.6. Wiersz historii zamówień (obserwator Logbook)")
    akapit(doc, "Rysunek 3.11 przedstawia wynik testów jednostkowych. Projekt ma 40 testów w sześciu plikach, "
                "wszystkie przechodzą. Nowe testy sprawdzają m.in. ceny z jednym i z kilkoma dodatkami "
                "(także powtórzonymi), odrzucenie dodatku z innej grupy i szóstej sztuki, kwotę po każdym "
                "rabacie i po ich połączeniu, błędny kod, kwotę do zapłaty nie mniejszą niż zero, złożenie "
                "zamówienia (numer, data, brak zmian po złożeniu), odrzucenie pustego zamówienia, "
                "powiadamianie obserwatorów o zdarzeniach, zmiany statusu (dozwolone przejścia, cofnięcie, "
                "odrzucenie przeskoku i zmian po realizacji) i znikanie zrealizowanych zamówień z Kambuza, "
                "zapis historii z odtworzeniem statystyk "
                "i numeracji oraz hasło strony obsługi.")
    rysunek(doc, "zrzut_pytest_etap3.png", 17.0, "Rys. 3.11. Wynik testów jednostkowych (pytest -v)")


def main():
    robocza = "--robocza" in sys.argv
    wyjscie = WYJSCIE_ROBOCZE if robocza else WYJSCIE
    if not robocza and WYJSCIE.exists() and "--nadpisz" not in sys.argv:
        sys.exit(f"{WYJSCIE} już istnieje — może zawierać ręczne poprawki. "
                 f"Uruchom z --nadpisz, żeby wygenerować go od nowa, albo z --robocza.")
    doc = przygotuj_dokument()
    doc.core_properties.title = f"Czarna Tawerna - sprawozdanie, etap {ETAP}"
    doc.core_properties.author = ", ".join(z[0] for z in ZESPOL)
    strona_tytulowa(doc)
    rozdzial_1(doc)
    rozdzial_2(doc)
    rozdzial_3(doc)
    doc.save(wyjscie)
    print(wyjscie)
    if not PLIK_HASLA.exists():
        print(f"UWAGA: brak {PLIK_HASLA.name} - w punkcie 3.6 nie ma hasła obsługi")


if __name__ == "__main__":
    main()
