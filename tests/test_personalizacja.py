import pytest

from czarna_tawerna.personalizacja import AddOnDecorator, BaseProduct, compose


def test_cena_z_jednym_dodatkiem(menu):
    latte = menu.item("latte_bosmana")                      # 15 zł
    produkt = AddOnDecorator(BaseProduct(latte), menu.add_on("syrop_smakowy"))  # +3 zł
    assert produkt.price() == 1800
    assert produkt.description() == "Latte Bosmana + Syrop smakowy"


def test_cena_z_kilkoma_dodatkami_i_powtorzeniami(menu):
    # 15 zł + 2 × 4 zł (shot) + 3 zł (syrop) + 3 × 0,50 zł (cukier)
    produkt = compose(menu.item("latte_bosmana"), {
        menu.add_on("shot_espresso"): 2,
        menu.add_on("syrop_smakowy"): 1,
        menu.add_on("cukier_trzcinowy"): 3,
    })
    assert produkt.price() == 1500 + 800 + 300 + 150
    assert produkt.description() == (
        "Latte Bosmana + 2× Shot espresso, Syrop smakowy, 3× Cukier trzcinowy")
    assert len(produkt.add_ons()) == 6  # każda sztuka to osobna warstwa


def test_dodatek_z_innej_grupy_odrzucony(menu):
    with pytest.raises(ValueError, match="nie pasuje"):
        compose(menu.item("latte_bosmana"), {menu.add_on("losos"): 1})


def test_szosta_sztuka_dodatku_odrzucona(menu):
    tost = menu.item("tost_kartografa")
    ser = menu.add_on("dodatkowy_ser")
    assert compose(tost, {ser: 5}).price() == 1900 + 5 * 300
    with pytest.raises(ValueError, match="najwyżej 5"):
        compose(tost, {ser: 6})
