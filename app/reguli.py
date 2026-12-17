import math


def misca_inamic(inamic, puncte_traseu, delta_timp):
    """
    Deplaseaza inamicul pe traseul fix in functie de timpul simulat.
    Returneaza True daca inamicul a ajuns la baza, altfel False.
    """
    if inamic.index_punct_tinta >= len(puncte_traseu):
        return True
    if delta_timp <= 0:
        return False

    deplasare_ramasa = inamic.viteza_curenta * delta_timp

    while deplasare_ramasa > 0 and inamic.index_punct_tinta < len(puncte_traseu):
        tinta_x, tinta_y = puncte_traseu[inamic.index_punct_tinta]
        dx = tinta_x - inamic.x
        dy = tinta_y - inamic.y
        distanta = math.hypot(dx, dy)

        if distanta == 0:
            inamic.index_punct_tinta += 1
            continue

        if deplasare_ramasa >= distanta:
            inamic.x = float(tinta_x)
            inamic.y = float(tinta_y)
            inamic.distanta_parcursa += distanta
            deplasare_ramasa -= distanta
            inamic.index_punct_tinta += 1
        else:
            raport = deplasare_ramasa / distanta
            inamic.x += dx * raport
            inamic.y += dy * raport
            inamic.distanta_parcursa += deplasare_ramasa
            deplasare_ramasa = 0.0

    return inamic.index_punct_tinta >= len(puncte_traseu)


def _cheie_id(id_inamic):
    if isinstance(id_inamic, (int, float)):
        return (0, id_inamic)
    return (1, str(id_inamic))


def selecteaza_tinta(turn, lista_inamici):
    """
    Alege inamicul viu din raza cel mai avansat pe traseu.
    La egalitate de avans, departajeaza determinist dupa cel mai mic ID.
    """
    candidati = [i for i in lista_inamici if i.viata > 0 and turn.in_raza(i)]
    if not candidati:
        return None

    return min(
        candidati,
        key=lambda i: (-round(i.distanta_parcursa, 6), -i.index_punct_tinta, _cheie_id(i.id)),
    )


def actiune_turnuri(lista_turnuri, lista_inamici, delta_timp):
    """Actualizeaza cooldown-urile, alege tintele si aplica daunele + incetinirea (05B)."""
    for turn in lista_turnuri:
        if turn.timp_ramas_cooldown > 0:
            turn.timp_ramas_cooldown = max(0.0, turn.timp_ramas_cooldown - delta_timp)

        if turn.poate_trage():
            tinta = selecteaza_tinta(turn, lista_inamici)
            if tinta is not None:
                tinta.viata -= turn.daune
                turn.timp_ramas_cooldown = turn.cooldown

                if turn.tip_comportament == "incetinire":
                    tinta.aplica_incetinire(turn.factor_incetinire, turn.durata_incetinire)