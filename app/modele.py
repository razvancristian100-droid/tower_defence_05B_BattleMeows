import math


class Baza:
    def __init__(self, viata_maxima):
        self.viata_maxima = viata_maxima
        self.viata = viata_maxima

    def incaseaza_daune(self, daune):
        self.viata -= daune
        if self.viata < 0:
            self.viata = 0


class Inamic:
    def __init__(
        self,
        id_inamic,
        nume,
        viata_max,
        viteza_baza,
        recompensa,
        tip_id="inamic_simplu",
    ):
        self.id = id_inamic
        self.tip_id = tip_id
        self.nume = nume
        self.viata_max = viata_max
        self.viata = viata_max
        self.viteza_baza = viteza_baza
        self.viteza_curenta = viteza_baza
        self.recompensa = recompensa

        # Coordonatele pe harta si progresul pe traseu
        self.x = 0.0
        self.y = 0.0
        self.index_punct_tinta = 1
        self.distanta_parcursa = 0.0


        self.factor_incetinire_activ = 0.0
        self.timp_incetinire_ramas = 0.0

    @property
    def este_incetinit(self):
        return self.timp_incetinire_ramas > 0 and self.factor_incetinire_activ > 0

    def aplica_incetinire(self, factor, durata):
        """
        Regula 05B:
        - Efectele simultane NU se cumuleaza/multiplica.
        - Se aplica/pastreaza efectul cel mai puternic si se reimprospateaza durata.
        - Viteza nu poate deveni negativa.
        """
        if factor <= 0 or durata <= 0:
            return

        factor = min(factor, 0.99)
        if factor > self.factor_incetinire_activ:
            self.factor_incetinire_activ = factor

        self.viteza_curenta = max(0.0, self.viteza_baza * (1.0 - self.factor_incetinire_activ))
        self.timp_incetinire_ramas = max(self.timp_incetinire_ramas, durata)

    def actualizeaza_efecte(self, delta_timp):
        """Scade timpul simulat al efectului si revine exact la viteza de baza la expirare."""
        if delta_timp <= 0 or self.timp_incetinire_ramas <= 0:
            return

        self.timp_incetinire_ramas -= delta_timp
        if self.timp_incetinire_ramas <= 0:
            self.timp_incetinire_ramas = 0.0
            self.factor_incetinire_activ = 0.0
            self.viteza_curenta = self.viteza_baza


class Turn:
    def __init__(
        self,
        x,
        y,
        tip_id,
        tip_comportament,
        raza,
        cooldown,
        daune,
        factor_incetinire=0.0,
        durata_incetinire=0.0,
    ):
        self.x = x
        self.y = y
        self.tip_id = tip_id
        self.tip_comportament = tip_comportament  # "direct" sau "incetinire"
        self.raza = raza
        self.cooldown = cooldown
        self.timp_ramas_cooldown = 0.0
        self.daune = daune

        self.factor_incetinire = factor_incetinire
        self.durata_incetinire = durata_incetinire

    def poate_trage(self):
        return self.timp_ramas_cooldown <= 0

    def in_raza(self, inamic):
        distanta = math.hypot(self.x - inamic.x, self.y - inamic.y)
        return distanta <= self.raza