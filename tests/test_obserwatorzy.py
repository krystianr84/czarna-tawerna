from datetime import datetime
from pathlib import Path

from czarna_tawerna.interfejs import Tavern, open_tavern
from czarna_tawerna.obserwatorzy import Logbook

KATALOG_DANYCH = Path(__file__).parent.parent / "dane"


def test_kambuz_dostaje_tylko_zlozone_zamowienia(tawerna, zasoby):
    tawerna.add_to_cart("tost_kartografa", 2, {"dodatkowe_jajko": 1})
    assert zasoby.kambuz.to_prepare() == []  # samo dodanie nie trafia do kuchni
    zlozone = tawerna.place_order(datetime(2026, 12, 6, 12, 0))
    assert zasoby.kambuz.to_prepare() == [zlozone]
    assert zlozone.pozycje[0].produkt.description() == "Tost Kartografa + Dodatkowe jajko"


def test_historia_w_pliku_i_odtworzenie_statystyk_i_numeracji(tmp_path):
    tawerna = Tavern(open_tavern(KATALOG_DANYCH, tmp_path))
    tawerna.add_to_cart("latte_bosmana", 1, {"shot_espresso": 2})   # 23 zł
    tawerna.apply_code("SKARB10")
    tawerna.place_order(datetime(2026, 12, 6, 14, 35))
    tawerna.add_to_cart("sernik_gubernatora", 2)                    # 30 zł
    tawerna.place_order(datetime(2026, 12, 31, 23, 59))

    rekordy = Logbook(tmp_path).records()
    assert [r["numer"] for r in rekordy] == ["CT-2026-0001", "CT-2026-0002"]
    assert rekordy[0]["data"] == "2026-12-06T14:35:00"
    assert rekordy[0]["pozycje"][0]["opis"] == "Latte Bosmana + 2× Shot espresso"
    assert (rekordy[0]["wartosc"], rekordy[0]["do_zaplaty"]) == (2300, 1300)

    # ponowne uruchomienie aplikacji: statystyki i numeracja z historii
    po_restarcie = open_tavern(KATALOG_DANYCH, tmp_path)
    statystyki = po_restarcie.statystyki
    assert (statystyki.liczba_zamowien, statystyki.utarg, statystyki.rabaty) == (2, 4300, 1000)
    assert statystyki.top_items() == [("Sernik Gubernatora", 2), ("Latte Bosmana", 1)]
    assert statystyki.top_add_ons() == [("Shot espresso", 2)]
    assert po_restarcie.numeracja.next_number(2027) == "CT-2027-0003"
