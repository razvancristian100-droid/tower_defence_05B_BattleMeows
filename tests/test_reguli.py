import pytest

from app.modele import Inamic, Turn
from app.reguli import actiune_turnuri, misca_inamic, selecteaza_tinta


def test_misca_inamic_in_timp_simulat():
    traseu = [[0, 0], [100, 0], [100, 100]]
    inamic = Inamic(1, "Simplu", viata_max=30.0, viteza_baza=50.0, recompensa=10)
    inamic.x, inamic.y = 0.0, 0.0

    ajuns = misca_inamic(inamic, traseu, delta_timp=1.0)
    assert ajuns is False
    assert inamic.x == pytest.approx(50.0)
    assert inamic.y == pytest.approx(0.0)
    assert inamic.distanta_parcursa == pytest.approx(50.0)

    ajuns = misca_inamic(inamic, traseu, delta_timp=3.0)
    assert ajuns is True
    assert inamic.x == pytest.approx(100.0)
    assert inamic.y == pytest.approx(100.0)


def test_tintire_cel_mai_avansat_si_departajare_dupa_id():
    turn = Turn(100, 100, "turn_clasic", "direct", raza=200.0, cooldown=1.0, daune=10.0)

    i1 = Inamic(2, "A", 30.0, 50.0, 10)
    i1.x, i1.y, i1.distanta_parcursa = 120.0, 100.0, 80.0

    i2 = Inamic(1, "B", 30.0, 50.0, 10)
    i2.x, i2.y, i2.distanta_parcursa = 120.0, 100.0, 80.0

    i3 = Inamic(3, "C", 30.0, 50.0, 10)
    i3.x, i3.y, i3.distanta_parcursa = 120.0, 100.0, 40.0

    # La egalitate de avans intre i1 (id=2) si i2 (id=1), castiga id=1
    assert selecteaza_tinta(turn, [i1, i2, i3]) is i2

    # Daca i3 avanseaza cel mai mult, castiga i3
    i3.distanta_parcursa = 150.0
    assert selecteaza_tinta(turn, [i1, i2, i3]) is i3


def test_varianta_05b_incetiniri_simultane_si_expirare():
    inamic = Inamic(1, "Rapid", viata_max=50.0, viteza_baza=100.0, recompensa=15)

    # Aplicam incetinire de 30% pentru 2.0s
    inamic.aplica_incetinire(0.3, 2.0)
    assert inamic.viteza_curenta == pytest.approx(70.0)
    assert inamic.este_incetinit is True

    # Dupa 0.5s loveste un efect mai puternic (50% pentru 2.0s)
    inamic.actualizeaza_efecte(0.5)
    inamic.aplica_incetinire(0.5, 2.0)

    # NU se multiplica (nu devine 100 * 0.7 * 0.5 = 35), ci ramane 50%
    assert inamic.viteza_curenta == pytest.approx(50.0)
    assert inamic.timp_incetinire_ramas == pytest.approx(2.0)

    # Dupa 1.0s loveste un efect mai slab (30% pentru 2.0s):
    # pastreaza 50% si reimprospateaza durata la 2.0s
    inamic.actualizeaza_efecte(1.0)
    inamic.aplica_incetinire(0.3, 2.0)
    assert inamic.viteza_curenta == pytest.approx(50.0)
    assert inamic.timp_incetinire_ramas == pytest.approx(2.0)

    # La expirarea completa, revine exact la viteza_baza
    inamic.actualizeaza_efecte(2.0)
    assert inamic.viteza_curenta == pytest.approx(100.0)
    assert inamic.este_incetinit is False


def test_varianta_05b_viteza_nu_devine_negativa():
    inamic = Inamic(1, "Simplu", viata_max=30.0, viteza_baza=80.0, recompensa=10)

    inamic.aplica_incetinire(1.5, 2.0)
    assert inamic.viteza_curenta >= 0.0

    inamic.actualizeaza_efecte(2.0)
    assert inamic.viteza_curenta == pytest.approx(80.0)


def test_actiune_turn_gheata_aplica_daune_si_incetinire():
    turn = Turn(
        100,
        100,
        "turn_gheata",
        "incetinire",
        raza=150.0,
        cooldown=1.5,
        daune=5.0,
        factor_incetinire=0.4,
        durata_incetinire=2.0,
    )
    inamic = Inamic(1, "Simplu", viata_max=30.0, viteza_baza=100.0, recompensa=10)
    inamic.x, inamic.y = 120.0, 100.0

    actiune_turnuri([turn], [inamic], delta_timp=0.1)
    assert inamic.viata == pytest.approx(25.0)
    assert inamic.viteza_curenta == pytest.approx(60.0)
    assert turn.timp_ramas_cooldown == pytest.approx(1.5)