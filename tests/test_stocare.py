import json
import pytest

from app.stocare import incarca_configurare, salveaza_rezultat, valideaza_configurare


def test_incarca_configurare_valida():
    date = incarca_configurare("data_demo/config_nivel.json")
    assert len(date["valuri"]) == 5
    assert len(date["tipuri_inamici"]) >= 2
    assert len(date["tipuri_turnuri"]) >= 2


def test_incarca_configurare_invalida_ridica_value_error():
    with pytest.raises(ValueError):
        incarca_configurare("data_demo/config_invalid.json")


def test_incarca_fisier_inexistent():
    with pytest.raises(FileNotFoundError):
        incarca_configurare("data_demo/nu_exista.json")


def test_valideaza_factor_incetinire_invalid():
    date = incarca_configurare("data_demo/config_nivel.json")
    date["tipuri_turnuri"][1]["factor_incetinire"] = 1.2
    with pytest.raises(ValueError):
        valideaza_configurare(date)


def test_salveaza_rezultat(tmp_path):
    fisier_test = tmp_path / "rezultat_test.json"
    salvat = salveaza_rezultat(
        rezultat="VICTORIE",
        val_atins=5,
        eliminari=25,
        monede_cheltuite=210,
        viata_baza=80,
        cale_fisier=str(fisier_test),
    )

    assert fisier_test.exists()
    with open(fisier_test, "r", encoding="utf-8") as f:
        citit = json.load(f)

    assert citit == salvat
    assert citit["rezultat"] == "VICTORIE"
    assert citit["val_atins"] == 5
    assert citit["eliminari_totale"] == 25
    assert citit["monede_cheltuite"] == 210
    assert citit["viata_baza_ramasa"] == 80