"""I tre protagonisti in grande, per le cutscene (C3 a scala 3, C4 a scala 2).

Prima erano le figure della battaglia (tools/sagome_battaglia.py) ingrandite: li' la testa e' larga sette
pixel e i dettagli (occhio, sopracciglia, capelli) sono quadretti di un pixel, che a scala 3 diventavano
macchie, e l'asta e la spada passavano davanti al viso. Qui si disegnano per la scena, con le stesse vesti e gli
stessi emblemi e coi tratti e i colori dei ritratti del dialogo (tools/pittore_ritratti.py): Ubaldo con la
mitria fasciata d'oro, la barba grigia piena e il pastorale; Giorgio coi capelli biondi a ciuffi, la croce rossa
e lo scudo azzurro; Antonio col cappuccio, la lunga barba bianca e il bastone a tau.

Le coordinate sono quelle dello sprite 32x32, verso destra: la Figura le riempie alla scala della scena.
"""
import math

from sagome_battaglia import Figura, Materiale as M, OCCHIO, palette_di

LATO, PIEDI = 32, 30
PELLE = M("pelle", ("pelle", 1), ("pelle", 2), ("pelle", 2))
BIANCO = M("bianco", ("neutri", 3), ("neutri", 4), ("pietra calcarea", 5))


class Testa:
    """La testa: coordinate dal suo centro, in pixel di battaglia."""

    def __init__(self, f, cx, cy):
        self.f, self.k, self.cx, self.cy = f, f.k, cx, cy

    def parte(self, nome, materiale, punti):
        self.f.parte_nuova(nome, materiale).poligono([(self.cx + u, self.cy + v) for u, v in punti])

    def segno(self, u, v, largo, alto, colore):
        """Un tratto del viso in pixel veri della scena, col vertice in alto a sinistra in (u, v)."""
        x0, y0 = int(round((self.cx + u) * self.k)), int(round((self.cy + v) * self.k))
        self.f.dettagli += [(x, y, colore) for y in range(y0, y0 + alto) for x in range(x0, x0 + largo)]

    def viso(self, ciglio):
        """Il viso di profilo verso destra: fronte, naso, mento; l'occhio, il sopracciglio, l'orecchio."""
        self.parte("testa", "pelle", [(-3.2, -3), (-1, -4.2), (1.6, -4), (3, -2.8), (3.2, -0.6), (4.5, 1), (3.3, 1.5),
                                      (3.3, 2.7), (2.3, 4), (0, 4.4), (-2.4, 3.4), (-3.4, 1)])
        k = self.k
        self.segno(1.7, -0.6, k - 1, k, "occhio")
        self.segno(1.3, -1.7, 2 * k - 1, 1, ciglio)

    def orecchio(self):
        self.segno(-1.3, -0.4, self.k - 1, self.k, ("pelle", 0))


def testa_ubaldo(f, t):
    # le infule della mitria, dietro la nuca
    t.parte("infula", "bianco", [(-3.8, -2.4), (-2.2, -2.4), (-2.6, 4.6), (-4.6, 4.6)])
    t.viso(("barba", 0))
    t.parte("barba", "barba", [(-1.6, 0.4), (-0.4, 0.4), (0.4, 1.8), (3.4, 1.6), (3.7, 2.6), (3, 4.8), (1.6, 6), (0, 5),
                               (-1.4, 3.2)])
    t.segno(1.9, 2.5, t.k + 1, 1, ("barba", 0))
    t.orecchio()
    t.parte("mitria", "bianco", [(-3.8, -2), (3.6, -2), (4, -5), (2.8, -7.4), (0.4, -10), (-2, -7.4), (-4, -5)])
    t.parte("fascia", "oro", [(-3.8, -3.4), (3.8, -3.4), (3.6, -2), (-3.8, -2)])
    t.parte("palo", "oro", [(0, -8.4), (1.1, -8.4), (1.1, -3.4), (0, -3.4)])
    t.segno(-4.3, 3.6, t.k + 1, 1, ("oro", 2))


def testa_giorgio(f, t):
    t.viso(("biondi", 0))
    t.segno(2.1, 2.4, t.k, 1, ("pelle", 0))
    t.parte("capelli", "biondi", [(-3.9, 2), (-4.2, -1.4), (-3.2, -3.9), (-0.8, -5.1), (1.8, -5), (3.6, -3.6), (3.9, -1.7),
                                  (2.8, -2.6), (2, -1.6), (1.1, -2.5), (0.2, -1.4), (-0.2, 0.6), (-1.2, -0.6), (-1.6, 2),
                                  (-2.4, 3.4), (-3.4, 3)])
    t.orecchio()


def testa_antonio(f, t):
    t.viso(("bianco", 0))
    t.parte("barba", "bianco", [(-1, 0.8), (0.4, 1.9), (3.3, 1.6), (3.8, 2.8), (3.5, 5.2), (2.2, 8.4), (0.8, 7), (-0.6, 4.4)])
    t.segno(2, 2.6, t.k + 1, 1, ("bianco", 0))
    t.parte("cappuccio", "saio", [(-4.6, 4.6), (-5, -1.5), (-3.6, -4.2), (-1, -5.6), (1.8, -5.3), (3.6, -3.4), (3.4, -2.1),
                                  (1, -2.7), (-0.2, -1.4), (-0.7, 1), (-0.8, 4.6), (-2.4, 5.6)])



# --- i corpi -----------------------------------------------------------------------------------------
def tratto(f, x0, y0, x1, y1, largo, colore, sopra):
    """Una riga d'emblema (croce, stolone, cordone) larga 'largo' pixel veri della scena, cucita sulla parte
    'sopra': quello che ci passa davanti (una manica, lo scudo) la copre. Si chiama a figura finita."""
    k = f.k
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * k) + 1
    for i in range(n + 1):
        x, y = (x0 + (x1 - x0) * i / n) * k, (y0 + (y1 - y0) * i / n) * k
        lungo_x = abs(x1 - x0) > abs(y1 - y0)
        for d in range(largo):
            u, v = int(x) + (0 if lungo_x else d), int(y) + (d if lungo_x else 0)
            if (f.parte[v][u] or "").split("#")[0] == sopra:
                f.dettagli.append((u, v, colore))


def braccio(f, manica, spalla, gomito, mano, spessore=3):
    f.parte_nuova("braccio", manica).arto([spalla, gomito, mano], spessore)
    f.parte_nuova("mano", "pelle").rett(mano[0] - 1, mano[1] - 1, 2.2, 2.4)


def ubaldo(k):
    ORO = M("oro", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    CAMICE = M("camice", ("neutri", 1), ("neutri", 2), ("neutri", 2))
    LEGNO = M("legno", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 2))
    BARBA = M("barba", ("neutri", 2), ("neutri", 3), ("neutri", 3))
    pal, ind, sing = palette_di([PELLE, BIANCO, ORO, CAMICE, BARBA, LEGNO], [OCCHIO])
    f = Figura(LATO, pal, ind, sing, k)
    f.parte_nuova("veste", "camice").poligono([(9, 15), (17, 15), (18, 22), (19, PIEDI), (7, PIEDI), (8, 22)])
    # il piviale a campana, aperto davanti: l'orlo e lo stolone d'oro
    f.parte_nuova("piviale", "bianco").poligono([(8.6, 14.4), (16.6, 14.4), (17, 18), (16.2, 27.2), (6, 28.2), (7.4, 20)])
    testa_ubaldo(f, Testa(f, 14, 10.5))
    # il pastorale, lontano dal viso: l'asta di legno, come in citta', il nodo e il ricciolo che si chiude in avanti
    x = 23
    f.parte_nuova("asta", "legno").rett(x - 0.5, 8, 1, PIEDI - 8)
    f.parte_nuova("nodo", "oro").rett(x - 1.2, 8.2, 2.4, 1.3)
    f.parte_nuova("ricciolo", "oro")
    cx, cy = x + 2, 5.2
    passi = 60
    for i in range(passi + 1):
        a = math.pi - i / passi * math.pi * 2.3
        r = 2.5 - max(0, i / passi - 0.55) * 3
        f.ellisse(cx + math.cos(a) * r, cy - math.sin(a) * r, 0.55, 0.55)
    f.rett(x - 0.5, 5, 1, 3.4)
    braccio(f, "bianco", (14.5, 16.8), (17.5, 20.3), (x, 21.3))
    tratto(f, 15.6, 16, 14.8, 27, k, ("oro", 1), "piviale")
    tratto(f, 15.3, 16, 14.5, 27, 1, ("oro", 2), "piviale")
    return f


def giorgio(k, spada_levata=False):
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    AZZURRO = M("azzurro", ("cielo e acqua", 1), ("cielo e acqua", 2), ("cielo e acqua", 3))
    BIONDI = M("biondi", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, FERRO, BIANCO, AZZURRO, BIONDI], [OCCHIO, ("rosso", ("vermiglio comunale", 2))])
    f = Figura(LATO, pal, ind, sing, k)
    for piede, dx in ((10, -1), (16, 1)):
        f.parte_nuova("gamba", "ferro").arto([(13 + dx, 22), ((13 + dx + piede) / 2 + 0.6, 26), (piede, 28)], 3)
        f.parte_nuova("scarpa", "ferro").rett(piede - 1.4, 28, 4.4, 2.2)
    # la cotta di maglia, la sopravveste con la croce, la cintura
    f.parte_nuova("cotta", "ferro").poligono([(9, 15), (17, 15), (17, 25.4), (9, 25.4)])
    f.parte_nuova("sopravveste", "bianco").poligono([(10, 15.4), (16.4, 15.4), (18, 26), (8, 26)])
    f.parte_nuova("collo", "pelle").rett(12, 13, 3.4, 2.6)
    testa_giorgio(f, Testa(f, 14, 9.7))
    # lo scudo a goccia con la croce chiara
    sx, sy = 8, 19.5
    f.parte_nuova("scudo", "azzurro").poligono([(sx - 4, sy - 3.4), (sx + 3.4, sy - 3.4), (sx + 3.4, sy + 2.6),
                                               (sx - 0.3, sy + 7.6), (sx - 4, sy + 2.6)])
    # la spada: levata davanti al viso senza coprirlo, o bassa in guardia
    if spada_levata:
        gomito, mano, angolo = (19.4, 19), (22, 13), 72
    else:
        gomito, mano, angolo = (17, 20.4), (19.4, 22), 66
    a = math.radians(angolo)
    ca, sa = math.cos(a), -math.sin(a)
    punta = (mano[0] + ca * 12, mano[1] + sa * 12)
    f.parte_nuova("lama", "bianco").poligono([(mano[0] - sa * 0.6, mano[1] + ca * 0.6), (mano[0] + sa * 0.6, mano[1] - ca * 0.6),
                                             (punta[0] - ca + sa * 0.6, punta[1] - sa - ca * 0.6), punta,
                                             (punta[0] - ca - sa * 0.6, punta[1] - sa + ca * 0.6)])
    gx, gy = mano[0] + ca * 1.6, mano[1] + sa * 1.6
    f.parte_nuova("guardia", "ferro").poligono([(gx + sa * 2.4 - ca * 0.5, gy - ca * 2.4 - sa * 0.5),
                                               (gx + sa * 2.4 + ca * 0.5, gy - ca * 2.4 + sa * 0.5),
                                               (gx - sa * 2.4 + ca * 0.5, gy + ca * 2.4 + sa * 0.5),
                                               (gx - sa * 2.4 - ca * 0.5, gy + ca * 2.4 - sa * 0.5)])
    braccio(f, "ferro", (15, 17), gomito, mano)
    tratto(f, 13.9, 16.4, 13.9, 24.6, k - 1, "rosso", "sopravveste")
    tratto(f, 11, 19, 17, 19, k - 1, "rosso", "sopravveste")
    tratto(f, sx - 0.6, sy - 2.2, sx - 0.6, sy + 5, k - 1, ("bianco", 2), "scudo")
    tratto(f, sx - 2.8, sy + 0.2, sx + 2, sy + 0.2, k - 1, ("bianco", 2), "scudo")
    return f


def antonio(k, fiamma=False):
    SAIO = M("saio", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    FUOCO = M("fuoco", ("vermiglio comunale", 2), ("oro e bronzo", 2), ("oro e bronzo", 3))
    LEGNO = M("legno", ("cotto e coppi", 2), ("cotto e coppi", 3), ("cotto e coppi", 3))
    pal, ind, sing = palette_di([PELLE, SAIO, BIANCO, FUOCO, LEGNO], [OCCHIO, ("corda", ("legno e cuoio", 3))])
    f = Figura(LATO, pal, ind, sing, k)
    # il bastone a tau dietro le spalle, staccato dal cappuccio, col campanello
    x = 5.6
    f.parte_nuova("tau", "legno").rett(x - 0.5, 10, 1, PIEDI - 10)
    f.parte_nuova("traverso", "legno").rett(x - 2.8, 9.4, 5.6, 1.2)
    f.parte_nuova("campanello", "fuoco").poligono([(x - 2.6, 10.8), (x - 1.6, 10.8), (x - 1.2, 13), (x - 3, 13)])
    f.parte_nuova("veste", "saio").poligono([(9, 15), (17, 15), (18, 22), (19.4, PIEDI), (6.6, PIEDI), (8, 22)])
    f.parte_nuova("braccio", "saio").arto([(10, 16.6), (7.4, 19), (x + 0.6, 20)], 2.6)
    f.parte_nuova("mano", "pelle").rett(x - 0.9, 19, 1.9, 2.2)
    testa_antonio(f, Testa(f, 14, 11))
    if fiamma:
        mano = (22.6, 18.4)
        braccio(f, "saio", (14.4, 17.4), (18.6, 19), mano)
        hx, hy = mano[0] + 0.2, mano[1] - 1
        for nome, scala, tono in (("fuori", 1, 0), ("dentro", 0.68, 1), ("cuore", 0.36, 2)):
            ind[nome] = (ind["fuoco"][tono],) * 3
            f.parte_nuova("fiamma", nome).poligono([(hx + u * scala, hy + v * scala) for u, v in (
                (-1.4, 0), (-2.6, -2), (-2.3, -4), (-1.2, -5.6), (-0.8, -8), (0.6, -9.6), (0.6, -7), (2, -5.4), (2.7, -3), (2.2, -1), (1.2, 0))])
    else:
        braccio(f, "saio", (14.4, 17.4), (17, 20.8), (19, 22.4))
    tratto(f, 8.6, 22, 17.8, 22, k - 1, "corda", "veste")
    tratto(f, 15, 22.4, 15.8, 27.4, k - 1, "corda", "veste")
    return f


def specchia(f):
    """La figura girata verso sinistra. Si specchiano le parti prima dell'ombreggiatura, cosi' la luce resta a
    sinistra (L1); specchiare i pixel gia' ombreggiati la portava a destra."""
    for riga in f.parte:
        riga.reverse()
    f.dettagli = [(f.w - 1 - x, y, c) for x, y, c in f.dettagli]
    return f


def corrado():
    """Corrado per la presentazione, gia' alla misura della scena (100x100) e verso sinistra: gli stessi segni
    della battaglia, cioe' l'elmo chiuso col cimiero a ventaglio, gli spallacci, la gonnella, lo scudo con la
    croce, il martello d'assedio. In C3 si vede in controluce."""
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    pal, ind, sing = palette_di([FERRO], [])
    f = Figura(100, pal, ind, sing)

    def pezzo(nome, *punti):
        f.parte_nuova(nome, "ferro").poligono(list(punti))

    f.parte_nuova("manico", "ferro").linea(17, 72, 17, 14, 3)
    pezzo("mazza", (5, 5), (26, 5), (30, 8), (30, 17), (26, 20), (5, 20))
    pezzo("cimiero", (47, 17), (55, 17), (71, 13), (69, 5), (58, 3), (49, 7))
    for x in (34, 53):
        pezzo("gamba", (x, 80), (x + 13, 80), (x + 13, 94), (x, 94))
        pezzo("piede", (x - 5, 93), (x + 14, 93), (x + 14, 100), (x - 6, 100), (x - 6, 96))
    pezzo("corpo", (32, 44), (70, 44), (66, 66), (35, 66))
    pezzo("gonnella", (34, 65), (67, 65), (71, 85), (64, 82), (58, 86), (51, 82), (44, 86), (37, 82), (30, 85))
    pezzo("gorgiera", (39, 38), (62, 38), (66, 46), (36, 46))
    pezzo("elmo", (37, 41), (35, 27), (38, 19), (44, 14), (56, 14), (62, 19), (63, 41))
    f.parte_nuova("spallaccio", "ferro").ellisse(69, 50, 10, 8)
    pezzo("scudo", (62, 50), (90, 50), (90, 70), (76, 91), (62, 70))
    f.parte_nuova("braccio", "ferro").arto([(33, 52), (24, 64), (17, 52)], 9)
    f.parte_nuova("spallaccio", "ferro").ellisse(34, 50, 11, 9)
    f.parte_nuova("guanto", "ferro").rett(12, 46, 10, 9)
    return f


def testa_valerio(f, t):
    t.viso(("barba", 0))
    t.parte("barba", "barba", [(-1.4, 1), (0.6, 2.2), (3.4, 1.8), (3.8, 3), (4.4, 6), (2.6, 5.4), (0.4, 5), (-1.2, 3.4)])
    t.orecchio()
    # la berretta da speziale, col risvolto e la falda che cade dietro la nuca
    t.parte("falda", "veste", [(-3.4, -3.4), (-1.6, -2.4), (-3.2, 4), (-5.8, 4.8), (-5.4, -1.4)])
    t.parte("berretta", "veste", [(-4.4, -1.8), (3.6, -2.2), (4.6, -4.6), (2.6, -7), (-2.4, -7.2), (-5, -4.8)])
    t.parte("risvolto", "barba", [(-4.4, -2.8), (4, -3.2), (3.8, -1.9), (-4.2, -1.5)])


def valerio(k):
    """Valerio di Cagli, lo speziale: la veste lunga, il grembiule, la berretta con la falda, e il mestolo dal manico
    lungo teso in avanti, colmo di pece accesa."""
    VESTE = M("veste", ("cielo e acqua", 0), ("cielo e acqua", 1), ("cielo e acqua", 2))
    CUOIO = M("cuoio", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    BARBA = M("barba", ("neutri", 2), ("neutri", 3), ("neutri", 3))
    FUOCO = M("fuoco", ("vermiglio comunale", 2), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, VESTE, CUOIO, BARBA, FUOCO], [OCCHIO])
    f = Figura(LATO, pal, ind, sing, k)
    f.parte_nuova("veste", "veste").poligono([(9.4, 15), (16.8, 15), (17.6, 22), (18.8, PIEDI), (6.6, PIEDI), (8.4, 22)])
    f.parte_nuova("grembiule", "cuoio").poligono([(13, 16.6), (17, 16.6), (18, 22), (18.4, 28), (11.6, 28), (12.6, 22)])
    # il braccio dietro sul fianco: l'uomo che fa i conti, non un soldato
    f.parte_nuova("braccio", "veste").arto([(10.2, 16.8), (6.2, 20), (9.6, 22.6)], 2.6)
    testa_valerio(f, Testa(f, 14, 11))
    mano = (20.6, 20.2)
    f.parte_nuova("manico", "barba").arto([(15.4, 23.4), (26.4, 15.8)], 0.9)
    f.parte_nuova("coppa", "barba").poligono([(24.2, 14.2), (30, 14.2), (29.2, 16.6), (25.2, 16.6)])
    hx, hy = 27, 14.4
    for nome, scala, tono in (("fuori", 1, 0), ("dentro", 0.68, 1), ("cuore", 0.36, 2)):
        ind[nome] = (ind["fuoco"][tono],) * 3
        f.parte_nuova("fiamma", nome).poligono([(hx + u * scala, hy + v * scala) for u, v in (
            (-2, 0), (-2.8, -2), (-2.2, -4), (-1.2, -5.2), (-0.6, -7.6), (0.8, -9), (0.7, -6.6), (2, -5), (2.8, -2.8), (2.2, 0))])
    braccio(f, "veste", (14.6, 17.4), (17.6, 20.6), mano)
    return f


def testa_rinaldo(f, t):
    t.viso(("capelli", 0))
    t.parte("barba", "capelli", [(-1.6, 1.2), (0.4, 2.4), (3.2, 2), (3.6, 3), (3.4, 4.6), (1, 4.6), (-1.2, 3)])
    t.orecchio()
    # i capelli lunghi fino al collo, grigi, tirati indietro: a capo scoperto
    t.parte("capelli", "capelli", [(-3.4, 4.6), (-4.8, 1), (-4.6, -3), (-2.4, -5.6), (1.6, -5.8), (4, -3.8), (3.4, -2.6),
                                   (-0.6, -2.8), (-1.8, 0), (-2, 3.8)])


def rinaldo(k):
    """Rinaldo di Valmarcola, il capo degli esuli: il mantello buono ma vecchio, con la torre ricamata, le mani aperte
    e vuote davanti a se'. Nessun'arma."""
    MANTO = M("manto", ("cotto e coppi", 0), ("cotto e coppi", 1), ("cotto e coppi", 2))
    VESTE = M("veste", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    CAPELLI = M("capelli", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    pal, ind, sing = palette_di([PELLE, MANTO, VESTE, CAPELLI], [OCCHIO, ("torre", ("oro e bronzo", 2))])
    f = Figura(LATO, pal, ind, sing, k)
    f.parte_nuova("manto_dietro", "manto").poligono([(8.6, 14.6), (17, 14.6), (18, 22), (18.4, PIEDI), (5.2, PIEDI), (6.6, 22)])
    f.parte_nuova("veste", "veste").poligono([(12.8, 15), (17, 15), (17.6, 22), (18, PIEDI - 0.6), (12.4, PIEDI - 0.6), (12.4, 22)])
    f.parte_nuova("manto", "manto").poligono([(8.4, 14.8), (14, 14.6), (13.6, 22), (13.8, PIEDI), (4.8, PIEDI), (6.2, 22)])
    testa_rinaldo(f, Testa(f, 14, 10.6))
    # le due braccia avanti, i palmi aperti in alto
    braccio(f, "veste", (15.4, 17), (18.6, 19.6), (23.4, 17.2))
    braccio(f, "manto", (13.4, 17.6), (16.4, 21.6), (21.6, 21))
    # la torre sul mantello: il fusto, i tre merli, la porta
    for y in range(int(18 * k), int(22 * k)):
        tratto(f, 8.4, y / k, 10.8, y / k, 1, "torre", "manto")
    for x in (8.2, 9.4, 10.6):
        tratto(f, x, 17.2, x, 18, max(1, k - 1), "torre", "manto")
    tratto(f, 9.6, 20.6, 9.6, 22, 1, ("manto", 0), "manto")
    return f


def testa_gemello(f, t):
    """Lo stesso viso per tutti e due: i baffi, l'elmo aperto col nasale, il pennacchio."""
    t.viso(("baffi", 0))
    t.parte("baffi", "baffi", [(0.8, 1.9), (3.6, 1.7), (4.4, 2.6), (3.4, 3.2), (1.4, 2.9)])
    t.parte("pennacchio", "pennacchio", [(0.2, -7), (-1.4, -9.8), (-4.8, -10), (-7, -7.6), (-7.2, -3.6), (-5.6, -5.6), (-3.4, -6.6)])
    t.parte("elmo", "ferro", [(-3.9, 1.6), (-4.4, -2), (-3, -5.4), (0, -7.4), (2.8, -5.6), (4, -2.2), (1, -2.2), (-0.8, -1.4),
                              (-1.4, 1.8)])
    t.parte("nasale", "ferro", [(3.1, -2.4), (4.2, -2.4), (4.3, 0.4), (3.5, 0.4)])


def gemelli(k):
    """Berardo e Berardino, i signori di Foligno e di Todi: la stessa faccia, la stessa armatura e lo stesso pennacchio;
    uno tiene la mazza sulla spalla, l'altro l'arco. Berardo sta davanti: e' nato prima."""
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    ROSSO = M("rosso", ("vermiglio comunale", 0), ("vermiglio comunale", 1), ("vermiglio comunale", 2))
    LEGNO = M("legno", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    BAFFI = M("baffi", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 2))
    PENNE = M("pennacchio", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, FERRO, ROSSO, LEGNO, BAFFI, PENNE], [OCCHIO])
    f = Figura(LATO + 14, pal, ind, sing, k)
    piedi = PIEDI + 0
    for dx, arciere in ((0, True), (15, False)):
        for piede in (10.4, 15.6):
            f.parte_nuova("gamba", "ferro").arto([(dx + 13, 22), (dx + piede + 0.8, 26), (dx + piede, 28)], 3)
            f.parte_nuova("scarpa", "ferro").rett(dx + piede - 1.4, 28, 4.4, piedi - 27.8)
        f.parte_nuova("corpo", "ferro").poligono([(dx + 9, 15), (dx + 17, 15), (dx + 17, 23), (dx + 9, 23)])
        f.parte_nuova("tunica", "rosso").poligono([(dx + 9.6, 15.4), (dx + 16.6, 15.4), (dx + 17.8, 25.6), (dx + 8.2, 25.6)])
        f.parte_nuova("cintura", "legno").rett(dx + 9, 21, 8.4, 1.2)
        testa_gemello(f, Testa(f, dx + 14, 10.4))
        if arciere:
            for a in range(-60, 61, 2):                         # l'arco davanti a se', la corda dritta
                f.parte_nuova("arco", "legno") if a == -60 else None
                f.ellisse(dx + 17.4 + 5 * math.cos(math.radians(a)), 19.5 + 9 * math.sin(math.radians(a)), 0.55, 0.55)
            f.parte_nuova("corda", "baffi").rett(dx + 19.7, 11.8, 0.35, 15.4)
            braccio(f, "ferro", (dx + 14.4, 17.2), (dx + 17.8, 19.4), (dx + 21.8, 19.4))
        else:
            f.parte_nuova("manico", "legno").arto([(dx + 20.6, 22), (dx + 23.4, 9)], 1.1)
            f.parte_nuova("mazza", "ferro").ellisse(dx + 23.8, 7, 2.7, 2.9)
            braccio(f, "ferro", (dx + 14.4, 17.2), (dx + 17.4, 21), (dx + 20.8, 20.6))
    return f


FIGURE = {"gemelli": gemelli, "ubaldo": ubaldo, "giorgio": giorgio, "antonio": antonio, "valerio": valerio, "rinaldo": rinaldo}
