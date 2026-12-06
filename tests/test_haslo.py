import pytest

from czarna_tawerna.interfejs.haslo import check_password, hash_password

# mało iteracji - test ma być szybki; aplikacja używa domyślnych 600 000
ITERACJE = 1000


def test_poprawne_haslo_przyjete_bledne_odrzucone():
    zapisany = hash_password("ahoj-kapitanie", iteracje=ITERACJE)
    assert zapisany.startswith("pbkdf2_sha256$1000$")
    assert "ahoj-kapitanie" not in zapisany  # hasło nie jest jawne
    assert check_password("ahoj-kapitanie", zapisany)
    assert not check_password("Ahoj-kapitanie", zapisany)
    assert not check_password("", zapisany)


def test_losowa_sol_i_uszkodzony_zapis():
    pierwszy = hash_password("grog", iteracje=ITERACJE)
    drugi = hash_password("grog", iteracje=ITERACJE)
    assert pierwszy != drugi  # ta sama treść, inna sól
    assert check_password("grog", pierwszy) and check_password("grog", drugi)
    for zly in ("", "grog", "md5$1$00$00", "pbkdf2_sha256$x$zz$zz", pierwszy[:-2]):
        assert not check_password("grog", zly)
    with pytest.raises(ValueError):
        hash_password("")
