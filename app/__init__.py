def __init__(self, latime, inaltime):
    pygame.init()
    self.ecran = pygame.display.set_mode((latime, inaltime))
    pygame.display.set_caption("Tower Defense - Varianta 05B")
    self.ceas = pygame.time.Clock()

    cale_imagine = "assets/harta_fundal.jpg"

    try:
        self.imagine_harta = pygame.image.load(cale_imagine).convert()
        self.imagine_harta = pygame.transform.scale(self.imagine_harta, (latime, inaltime))
    except FileNotFoundError:
        print(f"Eroare: Nu găsesc imaginea la calea: {cale_imagine}")
        self.imagine_harta = pygame.Surface((latime, inaltime))

    self.culoare_baza = (0, 0, 255)  # Albastru pentru baza ta

    # --- Inițializare text pentru HUD ---
    pygame.font.init()
    self.font_text = pygame.font.SysFont("Arial", 24, bold=True)