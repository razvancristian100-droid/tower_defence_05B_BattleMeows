import math
import sys
import pygame

from app.interfata import Interfata
from app.modele import Baza, Inamic
from app.reguli import (
    actiune_turnuri,
    aplica_upgrade_turn,
    colecteaza_recompense,
    construieste_turn,
    misca_inamic,
    pozitie_valida_turn,
)
from app.stocare import incarca_configurare, salveaza_rezultat


def init_stare_partida(config):
    harta = config["harta"]
    return {
        "puncte_traseu": harta["puncte_traseu"],
        "dimensiune": harta["dimensiune_ecran"],
        "baza": Baza(harta["viata_baza_initiala"]),
        "monede": harta["monede_initiale"],
        "monede_cheltuite": 0,
        "eliminari_totale": 0,
        "valuri": config["valuri"],
        "sabloane_inamici": {tip["tip_id"]: tip for tip in config["tipuri_inamici"]},
        "sabloane_turnuri": {tip["tip_id"]: tip for tip in config["tipuri_turnuri"]},
        "inamici": [],
        "turnuri": [],
        "index_val": 0,
        "index_grup": 0,
        "generati_in_grup": 0,
        "urmator_id_inamic": 1,
        "timp_spawn": 0.0,
        "asteapta_val": False,
        "turn_in_drag": None,
        "turn_selectat": None,
        "mesaj_feedback": "",
        "timp_feedback": 0.0,
        "statistici_finale": {},
    }


def seteaza_feedback(partida, mesaj, durata=2.0):
    partida["mesaj_feedback"] = mesaj
    partida["timp_feedback"] = durata


def main():
    mesaj_eroare_start = None
    try:
        config = incarca_configurare()
        dimensiune = config["harta"]["dimensiune_ecran"]
    except (FileNotFoundError, ValueError) as exc:
        config = None
        dimensiune = [1024, 768]
        mesaj_eroare_start = str(exc)

    ui = Interfata(dimensiune[0], dimensiune[1])
    stare_joc = "MENIU"
    partida = init_stare_partida(config) if config else None

    def porneste_partida_noua():
        nonlocal config, partida, stare_joc, mesaj_eroare_start
        try:
            config = incarca_configurare()
            partida = init_stare_partida(config)
            mesaj_eroare_start = None
            stare_joc = "JOC_ACTIV"
        except (FileNotFoundError, ValueError) as exc:
            mesaj_eroare_start = str(exc)
            stare_joc = "MENIU"

    def finalizeaza_partida(rezultat):
        nonlocal stare_joc
        stare_joc = rezultat
        val_atins = min(partida["index_val"] + 1, len(partida["valuri"]))
        if rezultat == "VICTORIE":
            val_atins = len(partida["valuri"])
        partida["statistici_finale"] = salveaza_rezultat(
            rezultat=rezultat,
            val_atins=val_atins,
            eliminari=partida["eliminari_totale"],
            monede_cheltuite=partida["monede_cheltuite"],
            viata_baza=partida["baza"].viata,
        )

    running = True
    while running:
        delta_timp = min(ui.ceas.get_time() / 1000.0, 0.1)
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if stare_joc == "JOC_ACTIV":
                        stare_joc = "PAUZA"
                    elif stare_joc == "PAUZA":
                        stare_joc = "JOC_ACTIV"
                    else:
                        running = False
                elif event.key == pygame.K_p and stare_joc in ("JOC_ACTIV", "PAUZA"):
                    stare_joc = "PAUZA" if stare_joc == "JOC_ACTIV" else "JOC_ACTIV"
                elif event.key == pygame.K_r and stare_joc in ("JOC_ACTIV", "PAUZA", "VICTORIE", "INFRANGERE"):
                    porneste_partida_noua()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if stare_joc == "MENIU":
                    if ui.rect_btn_start.collidepoint(mouse_x, mouse_y):
                        porneste_partida_noua()
                    elif ui.rect_btn_iesire_meniu.collidepoint(mouse_x, mouse_y):
                        running = False

                elif stare_joc == "PAUZA":
                    if ui.rect_btn_continua.collidepoint(mouse_x, mouse_y):
                        stare_joc = "JOC_ACTIV"
                    elif ui.rect_btn_repornire_pauza.collidepoint(mouse_x, mouse_y):
                        porneste_partida_noua()
                    elif ui.rect_btn_meniu_pauza.collidepoint(mouse_x, mouse_y):
                        stare_joc = "MENIU"

                elif stare_joc in ("VICTORIE", "INFRANGERE"):
                    if ui.rect_btn_rejoaca.collidepoint(mouse_x, mouse_y):
                        porneste_partida_noua()
                    elif ui.rect_btn_meniu_final.collidepoint(mouse_x, mouse_y):
                        stare_joc = "MENIU"
                    elif ui.rect_btn_iesire_final.collidepoint(mouse_x, mouse_y):
                        running = False

                elif stare_joc == "JOC_ACTIV":
                    if ui.rect_btn_pauza.collidepoint(mouse_x, mouse_y):
                        stare_joc = "PAUZA"
                    elif ui.rect_btn_repornire.collidepoint(mouse_x, mouse_y):
                        porneste_partida_noua()
                    elif ui.rect_meniu_clasic.collidepoint(mouse_x, mouse_y):
                        partida["turn_in_drag"] = "turn_clasic"
                        partida["turn_selectat"] = None
                    elif ui.rect_meniu_gheata.collidepoint(mouse_x, mouse_y):
                        partida["turn_in_drag"] = "turn_gheata"
                        partida["turn_selectat"] = None
                    elif partida["turn_selectat"] and ui.rect_btn_upgrade.collidepoint(mouse_x, mouse_y):
                        succes, monede_noi, cost_platit, mesaj = aplica_upgrade_turn(
                            partida["turn_selectat"], partida["monede"]
                        )
                        partida["monede"] = monede_noi
                        partida["monede_cheltuite"] += cost_platit
                        seteaza_feedback(partida, mesaj)
                    else:
                        # Selectam un turn plasat pentru upgrade sau deselectam
                        turn_gasit = None
                        for turn in partida["turnuri"]:
                            if math.hypot(mouse_x - turn.x, mouse_y - turn.y) <= 24:
                                turn_gasit = turn
                                break
                        partida["turn_selectat"] = turn_gasit

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if stare_joc == "JOC_ACTIV" and partida["turn_in_drag"]:
                    tip_drag = partida["turn_in_drag"]
                    partida["turn_in_drag"] = None
                    if mouse_y > 105:
                        sablon = partida["sabloane_turnuri"][tip_drag]
                        nou_turn, monede_noi, cost_platit, eroare = construieste_turn(
                            mouse_x,
                            mouse_y,
                            sablon,
                            partida["monede"],
                            partida["puncte_traseu"],
                            partida["turnuri"],
                            partida["dimensiune"][0],
                            partida["dimensiune"][1],
                        )
                        if nou_turn is not None:
                            partida["monede"] = monede_noi
                            partida["monede_cheltuite"] += cost_platit
                            partida["turn_selectat"] = nou_turn
                        elif eroare:
                            seteaza_feedback(partida, eroare)

        # --- ACTUALIZARE LOGICA (exclusiv in JOC_ACTIV; in PAUZA timpul este inghetat) ---
        if stare_joc == "JOC_ACTIV" and partida is not None:
            if partida["timp_feedback"] > 0:
                partida["timp_feedback"] -= delta_timp
                if partida["timp_feedback"] <= 0:
                    partida["mesaj_feedback"] = ""

            # 1. Generare valuri
            if not partida["asteapta_val"] and partida["index_val"] < len(partida["valuri"]):
                val_curent = partida["valuri"][partida["index_val"]]
                grup_curent = val_curent["grupuri"][partida["index_grup"]]
                partida["timp_spawn"] += delta_timp

                if partida["timp_spawn"] >= grup_curent["interval_spawn"]:
                    tip_id = grup_curent["tip_inamic"]
                    sablon = partida["sabloane_inamici"][tip_id]
                    nou_inamic = Inamic(
                        id_inamic=partida["urmator_id_inamic"],
                        nume=sablon["nume"],
                        viata_max=sablon["viata_max"],
                        viteza_baza=sablon["viteza_baza"],
                        recompensa=sablon["recompensa"],
                        tip_id=tip_id,
                    )
                    partida["urmator_id_inamic"] += 1
                    nou_inamic.x, nou_inamic.y = partida["puncte_traseu"][0]
                    partida["inamici"].append(nou_inamic)

                    partida["generati_in_grup"] += 1
                    partida["timp_spawn"] = 0.0

                    if partida["generati_in_grup"] >= grup_curent["numar_inamici"]:
                        partida["index_grup"] += 1
                        partida["generati_in_grup"] = 0
                        if partida["index_grup"] >= len(val_curent["grupuri"]):
                            partida["asteapta_val"] = True

            # 2. Efecte 05B si miscare pe traseu
            for inamic in partida["inamici"][:]:
                inamic.actualizeaza_efecte(delta_timp)
                if misca_inamic(inamic, partida["puncte_traseu"], delta_timp):
                    partida["baza"].incaseaza_daune(10)
                    partida["inamici"].remove(inamic)
                    if partida["baza"].viata <= 0:
                        finalizeaza_partida("INFRANGERE")
                        break

            # 3. Atac turnuri si recompense
            if stare_joc == "JOC_ACTIV":
                actiune_turnuri(partida["turnuri"], partida["inamici"], delta_timp)
                inamici_ramasi, monede_noi, eliminari_noi = colecteaza_recompense(partida["inamici"])
                partida["inamici"] = inamici_ramasi
                partida["monede"] += monede_noi
                partida["eliminari_totale"] += eliminari_noi

                # 4. Trecere la valul urmator sau Victorie
                if partida["asteapta_val"] and len(partida["inamici"]) == 0:
                    partida["index_val"] += 1
                    if partida["index_val"] >= len(partida["valuri"]):
                        finalizeaza_partida("VICTORIE")
                    else:
                        partida["index_grup"] = 0
                        partida["asteapta_val"] = False

        # --- DESENARE ---
        if stare_joc == "MENIU":
            ui.deseneaza_meniu_principal(mesaj_eroare_start)
        elif partida is not None:
            ui.deseneaza_harta(partida["puncte_traseu"])
            ui.deseneaza_turnuri(partida["turnuri"], partida["turn_selectat"])
            ui.deseneaza_inamici(partida["inamici"])

            val_afisat = min(partida["index_val"] + 1, len(partida["valuri"]))
            ui.deseneaza_hud(
                monede=partida["monede"],
                viata_baza=partida["baza"].viata,
                val_curent=val_afisat,
                total_valuri=len(partida["valuri"]),
                eliminari=partida["eliminari_totale"],
                sabloane_turnuri=partida["sabloane_turnuri"],
                este_pauza=(stare_joc == "PAUZA"),
            )

            if stare_joc == "JOC_ACTIV":
                ui.deseneaza_panou_upgrade(partida["turn_selectat"], partida["monede"])
                if partida["turn_in_drag"]:
                    sablon = partida["sabloane_turnuri"][partida["turn_in_drag"]]
                    valid_loc, _ = pozitie_valida_turn(
                        mouse_x,
                        mouse_y,
                        partida["puncte_traseu"],
                        partida["turnuri"],
                        partida["dimensiune"][0],
                        partida["dimensiune"][1],
                    )
                    valid_total = valid_loc and partida["monede"] >= sablon["cost"]
                    ui.deseneaza_turn_in_drag(
                        partida["turn_in_drag"], mouse_x, mouse_y, sablon["raza"], valid_total
                    )
                ui.deseneaza_mesaj_feedback(partida["mesaj_feedback"])

            elif stare_joc == "PAUZA":
                ui.deseneaza_ecran_pauza()
            elif stare_joc in ("VICTORIE", "INFRANGERE"):
                ui.deseneaza_ecran_final(stare_joc, partida["statistici_finale"])

        ui.actualizeaza_ecran()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()