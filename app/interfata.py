import os
import pygame


class Interfata:
    def __init__(self, latime, inaltime):
        pygame.init()
        self.latime = latime
        self.inaltime = inaltime
        self.ecran = pygame.display.set_mode((latime, inaltime))
        pygame.display.set_caption("Battle Meows - Varianta 05B")
        self.ceas = pygame.time.Clock()

        # --- INCARCARE TEXTURI DIN assets/ ---
        self.imagine_meniu = self._incarca_textura("meniu_principal", (latime, inaltime), transparent=False)

        self.imagine_harta = self._incarca_textura("harta_fundal", (latime, inaltime), transparent=False)
        self.are_imagine_harta = self.imagine_harta is not None
        if not self.are_imagine_harta:
            self.imagine_harta = pygame.Surface((latime, inaltime))
            self.imagine_harta.fill((34, 139, 34))

        # Cadre de animatie (idle / mers) + cadre de atac pentru turnuri
        self.cadre_turnuri = {
            "turn_clasic": self._incarca_cadre("turn_clasic", (54, 54)),
            "turn_gheata": self._incarca_cadre("turn_gheata", (54, 54)),
        }
        self.texturi_turnuri_atac = {
            "turn_clasic": self._incarca_textura("turn_clasic_atac", (58, 54)),
            "turn_gheata": self._incarca_textura("turn_gheata_atac", (58, 54)),
        }
        self.texturi_meniu = {
            "turn_clasic": self._incarca_textura("turn_clasic", (52, 52)),
            "turn_gheata": self._incarca_textura("turn_gheata", (52, 52)),
        }
        self.cadre_inamici = {
            "inamic_simplu": self._incarca_cadre("inamic_simplu", (46, 46)),
            "inamic_rapid": self._incarca_cadre("inamic_rapid", (48, 44)),
        }
        self.textura_baza = self._incarca_textura("baza", (66, 90))

        pygame.font.init()
        self.font_mic = pygame.font.SysFont("Arial", 16, bold=True)
        self.font_text = pygame.font.SysFont("Arial", 22, bold=True)
        self.font_titlu = pygame.font.SysFont("Arial", 68, bold=True)

        # Zone butoane HUD (sus)
        self.rect_btn_pauza = pygame.Rect(340, 24, 135, 48)
        self.rect_btn_repornire = pygame.Rect(490, 24, 150, 48)
        self.rect_meniu_clasic = pygame.Rect(745, 14, 58, 58)
        self.rect_meniu_gheata = pygame.Rect(875, 14, 58, 58)

        # Panou upgrade (stanga-jos)
        self.rect_panou_upgrade = pygame.Rect(15, inaltime - 115, 450, 100)
        self.rect_btn_upgrade = pygame.Rect(285, inaltime - 90, 165, 50)

        # Butoane meniu principal (pozitionate in zona rosie de sus, deasupra pisicilor)
        cx = latime // 2
        cy = inaltime // 2
        self.rect_btn_start = pygame.Rect(cx - 130, 190, 260, 56)
        self.rect_btn_iesire_meniu = pygame.Rect(cx - 130, 262, 260, 56)

        # Butoane ecran pauza
        self.rect_btn_continua = pygame.Rect(cx - 130, cy - 40, 260, 52)
        self.rect_btn_repornire_pauza = pygame.Rect(cx - 130, cy + 28, 260, 52)
        self.rect_btn_meniu_pauza = pygame.Rect(cx - 130, cy + 96, 260, 52)

        # Butoane ecran final
        self.rect_btn_rejoaca = pygame.Rect(cx - 130, cy + 85, 260, 50)
        self.rect_btn_meniu_final = pygame.Rect(cx - 130, cy + 148, 260, 50)
        self.rect_btn_iesire_final = pygame.Rect(cx - 130, cy + 211, 260, 50)

    def _incarca_textura(self, nume_baza, dimensiune, transparent=True):
        """Cauta <nume_baza>.png sau <nume_baza>.jpg in assets/ si o redimensioneaza."""
        for extensie in (".png", ".jpg", ".jpeg"):
            cale = os.path.join("assets", f"{nume_baza}{extensie}")
            if os.path.exists(cale):
                try:
                    img = pygame.image.load(cale)
                    img = img.convert_alpha() if transparent else img.convert()
                    return pygame.transform.smoothscale(img, dimensiune)
                except pygame.error:
                    return None
        return None

    def _incarca_cadre(self, nume_baza, dimensiune):
        """Incarca cadrul principal si eventuale cadre suplimentare (_2, _3) pentru animatie."""
        cadre = []
        primul = self._incarca_textura(nume_baza, dimensiune)
        if primul is not None:
            cadre.append(primul)
        for idx in (2, 3):
            cadru = self._incarca_textura(f"{nume_baza}_{idx}", dimensiune)
            if cadru is not None:
                cadre.append(cadru)
        return cadre

    def _deseneaza_buton(self, rect, text, culoare_fundal, culoare_text=(255, 255, 255)):
        pygame.draw.rect(self.ecran, culoare_fundal, rect, border_radius=10)
        pygame.draw.rect(self.ecran, (255, 255, 255), rect, 2, border_radius=10)
        randat = self.font_text.render(text, True, culoare_text)
        self.ecran.blit(randat, randat.get_rect(center=rect.center))

    def deseneaza_meniu_principal(self, mesaj_eroare=None):
        if self.imagine_meniu is not None:
            self.ecran.blit(self.imagine_meniu, (0, 0))
        else:
            self.ecran.blit(self.imagine_harta, (0, 0))
            overlay = pygame.Surface((self.latime, self.inaltime), pygame.SRCALPHA)
            overlay.fill((10, 15, 30, 195))
            self.ecran.blit(overlay, (0, 0))

        cx = self.latime // 2
        # Titlu cu umbra pentru contrast clar pe fundalul rosu
        titlu_umbra = self.font_titlu.render("BATTLE MEOWS", True, (25, 10, 10))
        titlu = self.font_titlu.render("BATTLE MEOWS", True, (255, 220, 70))
        self.ecran.blit(titlu_umbra, titlu_umbra.get_rect(center=(cx + 4, 94)))
        self.ecran.blit(titlu, titlu.get_rect(center=(cx, 90)))

        subtitlu = self.font_text.render("Tower Defense - Varianta 05B (5 valuri)", True, (255, 240, 225))
        self.ecran.blit(subtitlu, subtitlu.get_rect(center=(cx, 148)))

        self._deseneaza_buton(self.rect_btn_start, "Joc Nou", (40, 150, 70))
        self._deseneaza_buton(self.rect_btn_iesire_meniu, "Iesire", (45, 45, 55))

        if mesaj_eroare:
            err = self.font_mic.render(mesaj_eroare, True, (255, 220, 120))
            self.ecran.blit(err, err.get_rect(center=(cx, 340)))

    def deseneaza_harta(self, puncte_traseu):
        self.ecran.blit(self.imagine_harta, (0, 0))
        if not self.are_imagine_harta and len(puncte_traseu) > 1:
            pygame.draw.lines(self.ecran, (139, 69, 19), False, puncte_traseu, 42)
        if puncte_traseu:
            ultimul = puncte_traseu[-1]
            if self.textura_baza is not None:
                rect_baza = self.textura_baza.get_rect(center=(int(ultimul[0]) - 36, int(ultimul[1]) - 10))
                self.ecran.blit(self.textura_baza, rect_baza)
            else:
                pygame.draw.circle(self.ecran, (30, 90, 240), ultimul, 28)
                pygame.draw.circle(self.ecran, (255, 255, 255), ultimul, 28, 3)

    def deseneaza_inamici(self, lista_inamici):
        timp_ms = pygame.time.get_ticks()
        for inamic in lista_inamici:
            pos = (int(inamic.x), int(inamic.y))

            # Indicator vizual pentru efectul activ de incetinire (05B)
            if inamic.este_incetinit:
                pygame.draw.circle(self.ecran, (0, 235, 255), pos, 24, 4)

            cadre = self.cadre_inamici.get(inamic.tip_id, [])
            if cadre:
                idx = (timp_ms // 220) % len(cadre)
                img = cadre[idx]
                self.ecran.blit(img, img.get_rect(center=pos))
            else:
                culoare = (255, 145, 0) if inamic.tip_id == "inamic_rapid" else (220, 35, 35)
                pygame.draw.circle(self.ecran, culoare, pos, 15)
                pygame.draw.circle(self.ecran, (20, 20, 20), pos, 15, 2)

            # Bara de viata deasupra inamicului
            latime_bara = 36
            raport = max(0.0, min(1.0, inamic.viata / inamic.viata_max))
            x_bara = int(inamic.x) - latime_bara // 2
            y_bara = int(inamic.y) - 30
            pygame.draw.rect(self.ecran, (50, 50, 50), (x_bara, y_bara, latime_bara, 6))
            pygame.draw.rect(self.ecran, (40, 220, 70), (x_bara, y_bara, int(latime_bara * raport), 6))

    def deseneaza_turnuri(self, lista_turnuri, turn_selectat=None):
        if turn_selectat is not None:
            raza = int(turn_selectat.raza)
            suprafata = pygame.Surface((raza * 2, raza * 2), pygame.SRCALPHA)
            pygame.draw.circle(suprafata, (255, 255, 120, 65), (raza, raza), raza)
            pygame.draw.circle(suprafata, (255, 255, 120, 180), (raza, raza), raza, 2)
            self.ecran.blit(suprafata, (turn_selectat.x - raza, turn_selectat.y - raza))

        timp_ms = pygame.time.get_ticks()
        for turn in lista_turnuri:
            centru = (int(turn.x), int(turn.y))
            rect_turn = pygame.Rect(centru[0] - 20, centru[1] - 20, 40, 40)

            cadre = self.cadre_turnuri.get(turn.tip_id, [])
            img_atac = self.texturi_turnuri_atac.get(turn.tip_id)

            textura = None
            if turn.timp_laser > 0 and img_atac is not None:
                textura = img_atac
            elif cadre:
                idx = (timp_ms // 360) % len(cadre)
                textura = cadre[idx]

            if textura is not None:
                # Daca tinta e la stanga turnului, intoarcem pisica spre tinta
                if turn.tinta_x is not None and turn.tinta_x < turn.x:
                    textura = pygame.transform.flip(textura, True, False)
                self.ecran.blit(textura, textura.get_rect(center=centru))
                if turn.are_upgrade:
                    pygame.draw.circle(self.ecran, (255, 215, 0), centru, 28, 3)
            else:
                culoare_turn = (0, 210, 230) if turn.tip_id == "turn_gheata" else (115, 115, 125)
                pygame.draw.rect(self.ecran, culoare_turn, rect_turn, border_radius=6)
                contur = (255, 215, 0) if turn.are_upgrade else (25, 25, 25)
                grosime = 4 if turn.are_upgrade else 2
                pygame.draw.rect(self.ecran, contur, rect_turn, grosime, border_radius=6)

            if turn.are_upgrade:
                eticheta = self.font_mic.render("LV2", True, (255, 230, 80))
                self.ecran.blit(eticheta, eticheta.get_rect(center=(centru[0], centru[1] + 28)))

            if turn.timp_laser > 0 and turn.tinta_x is not None:
                culoare_laser = (255, 60, 60) if turn.tip_id == "turn_clasic" else (0, 180, 255)
                pygame.draw.line(
                    self.ecran,
                    culoare_laser,
                    centru,
                    (int(turn.tinta_x), int(turn.tinta_y)),
                    4,
                )

    def deseneaza_hud(
        self,
        monede,
        viata_baza,
        val_curent,
        total_valuri,
        eliminari,
        sabloane_turnuri,
        este_pauza=False,
    ):
        bara = pygame.Surface((self.latime, 105), pygame.SRCALPHA)
        bara.fill((15, 20, 30, 195))
        self.ecran.blit(bara, (0, 0))

        self.ecran.blit(self.font_text.render(f"Viata Baza: {viata_baza}", True, (255, 90, 90)), (16, 10))
        self.ecran.blit(self.font_text.render(f"Monede: {monede}$", True, (255, 215, 0)), (16, 38))
        self.ecran.blit(
            self.font_text.render(f"Val: {val_curent}/{total_valuri}  |  Eliminari: {eliminari}", True, (255, 255, 255)),
            (16, 68),
        )

        self._deseneaza_buton(
            self.rect_btn_pauza,
            "Continua" if este_pauza else "Pauza (P)",
            (180, 125, 30),
        )
        self._deseneaza_buton(self.rect_btn_repornire, "Repornire (R)", (70, 100, 175))

        for tip_id, rect, culoare_fallback in (
            ("turn_clasic", self.rect_meniu_clasic, (115, 115, 125)),
            ("turn_gheata", self.rect_meniu_gheata, (0, 210, 230)),
        ):
            textura = self.texturi_meniu.get(tip_id)
            if textura is not None:
                pygame.draw.rect(self.ecran, (35, 45, 60), rect, border_radius=6)
                self.ecran.blit(textura, textura.get_rect(center=rect.center))
            else:
                pygame.draw.rect(self.ecran, culoare_fallback, rect, border_radius=6)
            pygame.draw.rect(self.ecran, (255, 255, 255), rect, 2, border_radius=6)

        cost_clasic = sabloane_turnuri["turn_clasic"]["cost"]
        cost_gheata = sabloane_turnuri["turn_gheata"]["cost"]
        self.ecran.blit(
            self.font_mic.render(f"Clasic {cost_clasic}$", True, (255, 255, 255)),
            (self.rect_meniu_clasic.x - 10, self.rect_meniu_clasic.bottom + 5),
        )
        self.ecran.blit(
            self.font_mic.render(f"Gheata {cost_gheata}$", True, (255, 255, 255)),
            (self.rect_meniu_gheata.x - 12, self.rect_meniu_gheata.bottom + 5),
        )

    def deseneaza_panou_upgrade(self, turn, monede):
        if turn is None:
            return

        panou = pygame.Surface((self.rect_panou_upgrade.width, self.rect_panou_upgrade.height), pygame.SRCALPHA)
        panou.fill((15, 20, 30, 215))
        self.ecran.blit(panou, self.rect_panou_upgrade.topleft)
        pygame.draw.rect(self.ecran, (255, 215, 0), self.rect_panou_upgrade, 2, border_radius=8)

        nume = "Turn Gheata" if turn.tip_id == "turn_gheata" else "Turn Clasic"
        nivel = "LVL 2 (MAX)" if turn.are_upgrade else "LVL 1"
        self.ecran.blit(
            self.font_text.render(f"{nume} - {nivel}", True, (255, 255, 255)),
            (self.rect_panou_upgrade.x + 14, self.rect_panou_upgrade.y + 12),
        )
        self.ecran.blit(
            self.font_mic.render(f"Daune: {int(turn.daune)}  |  Raza: {int(turn.raza)}", True, (210, 230, 255)),
            (self.rect_panou_upgrade.x + 14, self.rect_panou_upgrade.y + 48),
        )

        if turn.are_upgrade:
            self._deseneaza_buton(self.rect_btn_upgrade, "UPGRADE MAX", (90, 90, 95))
        else:
            culoare_btn = (40, 155, 70) if monede >= turn.cost_upgrade else (130, 55, 55)
            self._deseneaza_buton(self.rect_btn_upgrade, f"Upgrade ({turn.cost_upgrade}$)", culoare_btn)

    def deseneaza_turn_in_drag(self, tip_turn, mouse_x, mouse_y, raza, pozitie_valida):
        culoare_raza = (40, 220, 80, 85) if pozitie_valida else (235, 50, 50, 95)

        r = int(raza)
        suprafata_raza = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(suprafata_raza, culoare_raza, (r, r), r)
        pygame.draw.circle(suprafata_raza, (255, 255, 255, 160), (r, r), r, 2)
        self.ecran.blit(suprafata_raza, (mouse_x - r, mouse_y - r))

        cadre = self.cadre_turnuri.get(tip_turn, [])
        if cadre:
            self.ecran.blit(cadre[0], cadre[0].get_rect(center=(mouse_x, mouse_y)))
        else:
            culoare_turn = (115, 115, 125) if tip_turn == "turn_clasic" else (0, 210, 230)
            rect_turn = pygame.Rect(mouse_x - 20, mouse_y - 20, 40, 40)
            pygame.draw.rect(self.ecran, culoare_turn, rect_turn, border_radius=6)
            pygame.draw.rect(self.ecran, (255, 255, 255), rect_turn, 2, border_radius=6)

    def deseneaza_mesaj_feedback(self, mesaj):
        if not mesaj:
            return
        randat = self.font_text.render(mesaj, True, (255, 240, 140))
        rect = randat.get_rect(center=(self.latime // 2, self.inaltime - 32))
        fundal = rect.inflate(24, 12)
        pygame.draw.rect(self.ecran, (20, 20, 25), fundal, border_radius=6)
        pygame.draw.rect(self.ecran, (255, 215, 0), fundal, 2, border_radius=6)
        self.ecran.blit(randat, rect)

    def deseneaza_ecran_pauza(self):
        overlay = pygame.Surface((self.latime, self.inaltime), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        self.ecran.blit(overlay, (0, 0))

        titlu = self.font_titlu.render("PAUZA", True, (255, 215, 0))
        self.ecran.blit(titlu, titlu.get_rect(center=(self.latime // 2, self.inaltime // 2 - 120)))

        self._deseneaza_buton(self.rect_btn_continua, "Continua Jocul", (40, 150, 70))
        self._deseneaza_buton(self.rect_btn_repornire_pauza, "Reporneste", (70, 100, 175))
        self._deseneaza_buton(self.rect_btn_meniu_pauza, "Meniu Principal", (150, 60, 60))

    def deseneaza_ecran_final(self, stare_joc, statistici):
        overlay = pygame.Surface((self.latime, self.inaltime), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 195))
        self.ecran.blit(overlay, (0, 0))

        if stare_joc == "VICTORIE":
            titlu = self.font_titlu.render("VICTORIE!", True, (60, 235, 90))
        else:
            titlu = self.font_titlu.render("GAME OVER", True, (245, 65, 65))

        cx = self.latime // 2
        cy = self.inaltime // 2
        self.ecran.blit(titlu, titlu.get_rect(center=(cx, cy - 170)))

        linii = [
            f"Scor final: {statistici.get('scor', 0)}",
            f"Val atins: {statistici.get('val_atins', 0)}",
            f"Inamici eliminati: {statistici.get('eliminari_totale', 0)}",
            f"Monede cheltuite: {statistici.get('monede_cheltuite', 0)}$",
            f"Viata baza ramasa: {statistici.get('viata_baza_ramasa', 0)}",
            "Rezultat salvat in output/rezultat_partida.json",
        ]
        for idx, linie in enumerate(linii):
            culoare = (170, 235, 170) if idx == len(linii) - 1 else (255, 255, 255)
            txt = self.font_text.render(linie, True, culoare)
            self.ecran.blit(txt, txt.get_rect(center=(cx, cy - 95 + idx * 28)))

        self._deseneaza_buton(self.rect_btn_rejoaca, "Joaca din nou", (40, 150, 70))
        self._deseneaza_buton(self.rect_btn_meniu_final, "Meniu Principal", (70, 100, 175))
        self._deseneaza_buton(self.rect_btn_iesire_final, "Iesire", (165, 50, 50))

    def actualizeaza_ecran(self):
        pygame.display.flip()
        self.ceas.tick(60)