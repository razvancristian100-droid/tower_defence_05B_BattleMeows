import json
import os


def valideaza_configurare(date):
    """Valideaza structura, tipurile si intervalele din fisierul JSON de configurare."""
    if not isinstance(date, dict):
        raise ValueError("Configurarea trebuie sa fie un obiect JSON.")

    chei_obligatorii = ("harta", "tipuri_inamici", "tipuri_turnuri", "valuri")
    for cheie in chei_obligatorii:
        if cheie not in date:
            raise ValueError(f"Lipseste sectiunea obligatorie: '{cheie}'.")

    harta = date["harta"]
    dimensiune = harta.get("dimensiune_ecran")
    if (
        not isinstance(dimensiune, list)
        or len(dimensiune) != 2
        or any(not isinstance(v, (int, float)) or v <= 0 for v in dimensiune)
    ):
        raise ValueError("Dimensiunea ecranului trebuie sa fie o lista [latime, inaltime] pozitiva.")

    traseu = harta.get("puncte_traseu")
    if not isinstance(traseu, list) or len(traseu) < 2:
        raise ValueError("Traseul trebuie sa contina cel putin 2 puncte.")
    for punct in traseu:
        if not isinstance(punct, list) or len(punct) != 2:
            raise ValueError("Fiecare punct de pe traseu trebuie sa fie de forma [x, y].")

    if harta.get("viata_baza_initiala", 0) <= 0:
        raise ValueError("viata_baza_initiala trebuie sa fie strict pozitiva.")
    if harta.get("monede_initiale", -1) < 0:
        raise ValueError("monede_initiale nu poate fi negativa.")

    tipuri_inamici = date["tipuri_inamici"]
    if not isinstance(tipuri_inamici, list) or len(tipuri_inamici) < 2:
        raise ValueError("Trebuie definite cel putin 2 tipuri de inamici.")

    id_inamici = set()
    for inamic in tipuri_inamici:
        for camp in ("tip_id", "nume", "viata_max", "viteza_baza", "recompensa"):
            if camp not in inamic:
                raise ValueError(f"Inamicul nu are campul obligatoriu '{camp}'.")
        if inamic["viata_max"] <= 0 or inamic["viteza_baza"] <= 0 or inamic["recompensa"] < 0:
            raise ValueError(f"Valori invalide pentru inamicul '{inamic['tip_id']}'.")
        id_inamici.add(inamic["tip_id"])

    tipuri_turnuri = date["tipuri_turnuri"]
    if not isinstance(tipuri_turnuri, list) or len(tipuri_turnuri) < 2:
        raise ValueError("Trebuie definite cel putin 2 tipuri de turnuri.")

    for turn in tipuri_turnuri:
        for camp in ("tip_id", "tip_comportament", "cost", "raza", "cooldown", "daune"):
            if camp not in turn:
                raise ValueError(f"Turnul nu are campul obligatoriu '{camp}'.")
        if turn["tip_comportament"] not in ("direct", "incetinire"):
            raise ValueError(f"Comportament invalid pentru turnul '{turn['tip_id']}'.")
        if turn["cost"] <= 0 or turn["raza"] <= 0 or turn["cooldown"] <= 0 or turn["daune"] < 0:
            raise ValueError(f"Parametri invalizi pentru turnul '{turn['tip_id']}'.")

        factor = turn.get("factor_incetinire", 0.0)
        durata = turn.get("durata_incetinire", 0.0)
        if not (0.0 <= factor < 1.0) or durata < 0.0:
            raise ValueError(f"Parametri de incetinire invalizi pentru turnul '{turn['tip_id']}'.")

        upgrade = turn.get("upgrade")
        if not isinstance(upgrade, dict) or upgrade.get("cost_upgrade", 0) <= 0:
            raise ValueError(f"Sectiune 'upgrade' invalida pentru turnul '{turn['tip_id']}'.")

    valuri = date["valuri"]
    if not isinstance(valuri, list) or len(valuri) < 1:
        raise ValueError("Trebuie definit cel putin un val.")

    for val in valuri:
        grupuri = val.get("grupuri")
        if not isinstance(grupuri, list) or len(grupuri) < 1:
            raise ValueError("Fiecare val trebuie sa contina cel putin un grup de inamici.")
        for grup in grupuri:
            if grup.get("tip_inamic") not in id_inamici:
                raise ValueError(f"Tip de inamic necunoscut in val: '{grup.get('tip_inamic')}'.")
            if grup.get("numar_inamici", 0) <= 0 or grup.get("interval_spawn", 0) <= 0:
                raise ValueError("numar_inamici si interval_spawn trebuie sa fie pozitive.")

    return date


def incarca_configurare(cale_fisier="data_demo/config_nivel.json"):
    """Citeste si valideaza datele din fisierul JSON de configurare."""
    if not os.path.exists(cale_fisier):
        raise FileNotFoundError(f"Fisierul {cale_fisier} nu exista!")

    try:
        with open(cale_fisier, "r", encoding="utf-8") as f:
            date = json.load(f)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Fisierul {cale_fisier} nu are un format JSON valid!") from exc

    return valideaza_configurare(date)


def salveaza_rezultat(
    rezultat,
    val_atins,
    eliminari,
    monede_cheltuite,
    viata_baza,
    cale_fisier="output/rezultat_partida.json",
):
    """Salveaza statisticile finale ale partidei in format JSON."""
    folder = os.path.dirname(cale_fisier)
    if folder:
        os.makedirs(folder, exist_ok=True)

    scor = eliminari * 100 + viata_baza * 10
    date_salvare = {
        "rezultat": rezultat,
        "scor": scor,
        "val_atins": val_atins,
        "eliminari_totale": eliminari,
        "monede_cheltuite": monede_cheltuite,
        "viata_baza_ramasa": viata_baza,
    }

    with open(cale_fisier, "w", encoding="utf-8") as f:
        json.dump(date_salvare, f, indent=4)

    return date_salvare