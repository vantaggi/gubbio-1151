#!/usr/bin/env python3
"""I fondali della battaglia allo standard grafico (/mnt/project-files/stile_dati/STANDARD_GRAFICO.md).

Prima i fondali erano un orizzonte a 76 pixel con il profilo piatto dietro, e le figure delle file alte
stavano in piedi sul cielo o sulle mura. Qui il terreno comincia a 30 pixel: tutte e tre le file poggiano
sul suolo, che scende verso chi guarda con corsi e macchie che crescono (la prospettiva). Il fondo lontano
(mura, monte, palazzo, navata, gola) sta nella fascia alta, con la luce da sinistra (L1), le ombre portate a
destra e in basso (L4), i giunti nel tono d'ombra e mai nel nero (C4, F2), i toni medi sulle superfici grandi
(C5).

Ogni fondale ha la sua palette di 16 colori, tutti della Guida: si dipinge con i riferimenti (rampa, tono) e
la palette nasce da quelli usati. Le voci 0-2 sono sempre quelle del pannello dei comandi (PANNELLO), cosi'
il pannello e' uguale in ogni scontro.

    python tools/fondali_battaglia.py tavola.png      # la tavola dei fondali (serve Pillow)
"""
import math
import os
import random
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "stile"))

W, H = 256, 256
VISTO_W, VISTO_H = 240, 160
PANNELLO_Y = 104
ORIZZONTE = 30                    # da qui in giu' il suolo: tutte e tre le file ci poggiano

NERO = ("neutri", 0)
# le voci fisse del pannello: il fondo nero, il tratteggio, il bordo di pietra
PANNELLO = [NERO, ("legno e cuoio", 1), ("pietra calcarea", 5)]


def r(rampa, tono):
    return (rampa, tono)


PIETRA = [r("pietra calcarea", i) for i in range(6)]
COTTO = [r("cotto e coppi", i) for i in range(6)]
VERDE = [r("verde dei monti", i) for i in range(5)]
CIELO = [r("cielo e acqua", i) for i in range(5)]
LEGNO = [r("legno e cuoio", i) for i in range(4)]
ORO = [r("oro e bronzo", i) for i in range(4)]
VERMIGLIO = [r("vermiglio comunale", i) for i in range(4)]
NEUTRI = [r("neutri", i) for i in range(5)]


class Tela:
    """Una tela di riferimenti della Guida (None = non dipinto)."""

    def __init__(self):
        self.px = [[None] * W for _ in range(H)]

    def punto(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < VISTO_W and 0 <= y < PANNELLO_Y:
            self.px[y][x] = c

    def leggi(self, x, y):
        if 0 <= x < VISTO_W and 0 <= y < PANNELLO_Y:
            return self.px[y][x]
        return None

    def rett(self, x0, y0, w, h, c):
        for y in range(int(y0), int(y0 + h)):
            for x in range(int(x0), int(x0 + w)):
                self.punto(x, y, c)

    def ellisse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                    self.punto(x, y, c)

    def scurisci(self, x, y, rampa_toni, passi=1):
        """Il pixel prende il tono piu' scuro di 'passi' nella sua rampa (le ombre portate, L4)."""
        c = self.leggi(x, y)
        if c is None or c == NERO:
            return
        rampa, tono = c
        self.punto(x, y, (rampa, max(0, tono - passi)) if rampa != "neutri" else c)


# --- pennelli ------------------------------------------------------------------------------------------
def cielo(t, y0, y1, toni):
    """Il cielo a fasce dal piu' scuro (in alto) al piu' chiaro, col retino solo sul passaggio (P5)."""
    n = len(toni)
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0) * n
        i = min(n - 1, int(f))
        sopra = f - i > 0.75 and i + 1 < n
        for x in range(VISTO_W):
            t.punto(x, y, toni[i + 1] if sopra and (x + y) % 2 == 0 else toni[i])


def conci(t, x0, y0, w, h, toni, rng, alto=4, largo=(5, 10), luce_sx=True):
    """Un muro a conci irregolari: tre toni (ombra, base, luce), i giunti nel tono d'ombra; lo spigolo
    sinistro in luce e il destro in ombra; ogni concio ha la luce in alto a sinistra (F2)."""
    ombra, base, luce = toni
    y = y0
    corso = 0
    while y < y0 + h:
        hh = min(alto, y0 + h - y)
        x = x0 - (corso % 2) * (largo[0] // 2 + 1)
        while x < x0 + w:
            ll = rng.randint(*largo)
            tono = base if rng.random() < 0.7 else luce
            for yy in range(y, y + hh):
                for xx in range(max(x, x0), min(x + ll, x0 + w)):
                    giunto = yy == y + hh - 1 or xx == x + ll - 1
                    c = ombra if giunto else (luce if (yy == y or xx == x) and tono == base else tono)
                    t.punto(xx, yy, c)
            x += ll
        y += hh
        corso += 1
    for yy in range(y0, y0 + h):
        if luce_sx:
            t.punto(x0, yy, luce)
        t.punto(x0 + w - 1, yy, ombra)


def merli(t, x0, x1, y_base, alto, largo, vuoto, toni):
    """I merli guelfi (squadrati) sopra un muro: la faccia sinistra in luce, la destra in ombra."""
    ombra, base, luce = toni
    x = x0
    while x < x1:
        for yy in range(y_base - alto, y_base):
            for xx in range(x, min(x + largo, x1)):
                t.punto(xx, yy, luce if xx == x or yy == y_base - alto else (ombra if xx == x + largo - 1 else base))
        x += largo + vuoto


def torre(t, x0, y_cima, y_base, w, toni, rng, finestre=True):
    conci(t, x0, y_cima, w, y_base - y_cima, toni, rng, alto=3, largo=(4, 7))
    merli(t, x0 - 1, x0 + w + 1, y_cima, 3, 3, 2, toni)
    if finestre:
        fx = x0 + w // 2 - 1
        t.rett(fx, y_cima + 4, 2, 4, NERO)
        t.punto(fx + 2, y_cima + 4, toni[0])            # lo strombo a destra in ombra (F5)
    # l'ombra della torre sul muro alla sua destra (L4)
    for yy in range(y_cima + 6, y_base):
        for xx in range(x0 + w, x0 + w + 3):
            t.scurisci(xx, yy, None)


def ombra_portata_sotto(t, x0, x1, y, alto):
    """L'ombra di un muro sul suolo: una fascia sotto la base che si accorcia verso sinistra (luce da
    sinistra e dall'alto: l'ombra va a destra e in basso)."""
    for xx in range(x0, x1):
        for yy in range(y, y + alto):
            t.scurisci(xx, yy, None)


def suolo_prospettico(t, y0, y1, toni, rng, pietre=True, ciuffi=None, corsi=True):
    """Il suolo che scende verso chi guarda: corsi di lastre sempre piu' alti, o una terra battuta con
    macchie che crescono. Restano fra il secondo e il quarto tono (C5, F3)."""
    ombra, base, luce = toni
    y = y0
    h = 3
    corso = 0
    while y < y1:
        hh = min(h, y1 - y)
        if corsi:
            largo = 6 + 2 * h
            x = -(corso * 7) % largo
            x -= largo
            while x < VISTO_W:
                tono = base if rng.random() < 0.75 else luce
                ll = largo + rng.randint(-2, 2)
                for yy in range(y, y + hh):
                    for xx in range(x, x + ll):
                        if 0 <= xx < VISTO_W:
                            giunto = yy == y + hh - 1 or xx == x + ll - 1
                            t.punto(xx, yy, ombra if giunto else (luce if (yy == y or xx == x) and tono == base else tono))
                x += ll
        else:
            for yy in range(y, y + hh):
                for xx in range(VISTO_W):
                    t.punto(xx, yy, base)
            # le macchie di terra piu' chiara e piu' scura, larghe quanto la profondita'
            for _ in range(9):
                cx = rng.randint(0, VISTO_W)
                ll = rng.randint(h, 3 * h)
                yy = y + rng.randint(0, max(0, hh - 1))
                for xx in range(cx, cx + ll):
                    t.punto(xx, yy, luce if rng.random() < 0.5 else ombra)
        y += hh
        h += 1 if corso % 2 else 0
        corso += 1
    if ciuffi:
        for _ in range(ciuffi):
            cx, cy = rng.randint(2, VISTO_W - 3), rng.randint(y0 + 2, y1 - 2)
            s = 1 + (cy - y0) // 25
            ciuffo(t, cx, cy, s)


def margine(y, passo, seme):
    """Di quanti pixel (-1..1) un bordo naturale esce dalla sua riga: a tratti, mai a caso riga per riga."""
    return (0, 1, 1, 0, -1, 0, 1, -1)[(y // passo * 5 + seme) % 8]


def strada(t, lati, toni, rng, solchi=True):
    """Una strada battuta che viene verso chi guarda: lati(y) = (x a sinistra, x a destra). I bordi mangiati
    dall'erba, i solchi dei carri in prospettiva, la ghiaia a trattini che crescono con la vicinanza (mai un
    retino regolare: P5)."""
    ombra, base, luce = toni
    for y in range(ORIZZONTE, PANNELLO_Y):
        a, b = lati(y)
        x0, x1 = int(a) + margine(y, 3, 1), int(b) + margine(y, 3, 4)
        solco = [a + (b - a) * k for k in (0.3, 0.7)] if solchi else []
        for x in range(x0, x1):
            c = ombra if x in (x0, x1 - 1) or any(0 <= x - k < 1 + (y - ORIZZONTE) // 30 for k in solco) else base
            t.punto(x, y, c)
    for y in range(ORIZZONTE + 1, PANNELLO_Y - 1):
        a, b = lati(y)
        vicino = 1 + (y - ORIZZONTE) // 22
        for _ in range(int(b - a) // 22 + 1):
            x = rng.randint(int(a) + 3, max(int(a) + 3, int(b) - 5 - vicino))
            c = luce if rng.random() < 0.6 else ombra
            for xx in range(x, x + vicino + rng.randint(0, 1)):
                t.punto(xx, y, c)


def torrente(t, lati, rng):
    """L'acqua che scende: la sponda in ombra a sinistra e quella chiara a destra, la corrente a filetti
    orizzontali, la schiuma dove tocca i sassi."""
    for y in range(ORIZZONTE, PANNELLO_Y):
        a, b = lati(y)
        x0, x1 = int(a) + margine(y, 4, 2), int(b) + margine(y, 4, 6)
        riva = 1 + (y - ORIZZONTE) // 25
        for x in range(x0 - riva, x1 + riva):
            t.punto(x, y, PIETRA[1] if x < x0 else (PIETRA[4] if x >= x1 else (CIELO[2] if x < x0 + riva + 1 else CIELO[3])))
    for y in range(ORIZZONTE + 2, PANNELLO_Y - 1, 2):
        a, b = lati(y)
        lungo = 2 + (y - ORIZZONTE) // 12
        for _ in range(1 + (y - ORIZZONTE) // 30):
            x = rng.randint(int(a) + 3, max(int(a) + 3, int(b) - lungo - 1))
            c = CIELO[4] if rng.random() < 0.65 else CIELO[2]
            for xx in range(x, min(x + lungo, int(b) - 1)):
                t.punto(xx, y, c)


def ciuffo(t, cx, cy, s):
    """Un ciuffo d'erba: tre fili, il piu' chiaro a sinistra, l'ombra sotto a destra."""
    for k, (dx, c) in enumerate(((-1, VERDE[3]), (0, VERDE[2]), (1, VERDE[1]))):
        for dy in range(s + (1 if k == 1 else 0)):
            t.punto(cx + dx * (1 if s < 2 else 2), cy - dy, c)
    t.punto(cx + 1, cy + 1, VERDE[0])


def sasso(t, cx, cy, rx, ry, toni):
    ombra, base, luce = toni
    t.ellisse(cx, cy, rx, ry, base)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if t.leggi(x, y) == base:
                if x < cx - rx / 3 and y < cy:
                    t.punto(x, y, luce)
                elif x > cx + rx / 3 or y > cy + ry / 2:
                    t.punto(x, y, ombra)
    for x in range(int(cx - rx / 2), int(cx + rx) + 2):        # l'ombra portata a destra
        t.scurisci(x, int(cy + ry) + 1, None)


def chioma(t, cx, cy, rx, ry, rng):
    """Una chioma d'albero: tre toni di verde a grumi, la luce in alto a sinistra."""
    t.ellisse(cx, cy, rx, ry, VERDE[1])
    for _ in range(int(rx * ry / 3)):
        x = cx + rng.uniform(-rx, rx)
        y = cy + rng.uniform(-ry, ry)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 0.8:
            luce = (x - cx) / rx + (y - cy) / ry < -0.3
            ombra = (x - cx) / rx + (y - cy) / ry > 0.6
            t.ellisse(x, y, 1.6, 1.2, VERDE[3] if luce else (VERDE[0] if ombra else VERDE[2]))


# --- i fondali -------------------------------------------------------------------------------------------
def pattuglia(t, rng):
    """Fuori dalle mura, davanti alla porta: il monte dietro, le mura con le torri, la strada bianca."""
    cielo(t, 0, 16, [CIELO[2], CIELO[3], CIELO[4]])
    # il Monte Ingino dietro le mura, a sinistra piu' alto
    for x in range(VISTO_W):
        cima = 3 + int(9 * (x / VISTO_W) ** 1.4)
        for y in range(cima, 18):
            t.punto(x, y, VERDE[1] if (x + y) % 9 else VERDE[0])
        t.punto(x, cima, VERDE[2])
    conci(t, 0, 13, VISTO_W, ORIZZONTE - 13, (PIETRA[2], PIETRA[3], PIETRA[4]), rng, alto=3, largo=(5, 9))
    merli(t, 0, VISTO_W, 13, 3, 4, 3, (PIETRA[2], PIETRA[3], PIETRA[4]))
    for x0 in (14, 176):
        torre(t, x0, 2, ORIZZONTE, 18, (PIETRA[2], PIETRA[3], PIETRA[4]), rng)
    # la porta: l'arco a tutto sesto, il vano buio, la ghiera chiara
    cx = 112
    for y in range(14, ORIZZONTE):
        for x in range(cx - 10, cx + 11):
            dentro = y > 20 or ((x - cx) / 8.5) ** 2 + ((y - 21) / 7) ** 2 <= 1
            ghiera = (not dentro) and ((x - cx) / 10.5) ** 2 + ((y - 21) / 9) ** 2 <= 1
            if dentro and abs(x - cx) <= 8:
                t.punto(x, y, NERO if x > cx - 6 else LEGNO[0])
            elif ghiera:
                t.punto(x, y, PIETRA[4] if x < cx else PIETRA[3])
    # il suolo: prato con la strada bianca che esce dalla porta e si allarga verso chi guarda
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (VERDE[1], VERDE[2], VERDE[3]), rng, corsi=False, ciuffi=40)
    strada(t, lambda y: (cx - 9 - (y - ORIZZONTE) * 0.55, cx + 9 + (y - ORIZZONTE) * 0.55),
           (PIETRA[2], PIETRA[3], PIETRA[4]), random.Random(1160))
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE, 2)
    for _ in range(7):
        sasso(t, rng.randint(6, VISTO_W - 6), rng.randint(ORIZZONTE + 8, PANNELLO_Y - 4), 2.5, 1.6,
              (PIETRA[1], PIETRA[2], PIETRA[4]))


def imboscata(t, rng):
    """Sul Monte Ingino, a una svolta degli stradoni: i monti lontani, il bosco, la ghiaia della strada."""
    cielo(t, 0, 14, [CIELO[2], CIELO[3], CIELO[4]])
    for x in range(VISTO_W):                         # i monti lontani, azzurrati
        cima = 6 + int(4 * abs(((x / 70.0) % 2) - 1)) + int(3 * abs(((x / 23.0) % 2) - 1))
        for y in range(cima, 20):
            t.punto(x, y, CIELO[1] if y > cima else CIELO[2])
    for x in range(VISTO_W):                         # il bosco sul pendio vicino
        for y in range(16, ORIZZONTE + 2):
            t.punto(x, y, VERDE[1])
    fusti = random.Random(1153)                      # il sottobosco: i tronchi in ombra, non una fascia nera (C4)
    x = 3
    while x < VISTO_W:
        t.rett(x, 22, fusti.choice((2, 3)), ORIZZONTE - 21, VERDE[0])
        x += fusti.randint(7, 13)
    for k in range(22):
        chioma(t, k * 11 + rng.randint(-3, 3), 18 + rng.randint(-2, 4), 7, 5, rng)
    # il suolo: l'erba dei prati e la ghiaia dello stradone in diagonale
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (VERDE[1], VERDE[2], VERDE[3]), rng, corsi=False, ciuffi=35)
    def stradone(y):
        p = (y - ORIZZONTE) / (PANNELLO_Y - ORIZZONTE)
        return -30 + 150 * p, 40 + 220 * p
    strada(t, stradone, (LEGNO[1], LEGNO[2], LEGNO[3]), random.Random(1161))
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE + 2, 2)
    for _ in range(6):
        sasso(t, rng.randint(6, VISTO_W - 6), rng.randint(ORIZZONTE + 8, PANNELLO_Y - 4), 3, 2,
              (PIETRA[1], PIETRA[2], PIETRA[4]))


def duello(t, rng):
    """Piazza Grande: la facciata del Palazzo dei Consoli con le bifore e il portale, il lastrico."""
    cielo(t, 0, 20, [CIELO[2], CIELO[3], CIELO[4]])
    # la facciata sta un tono sotto al lastrico: se no muro e piazza erano la stessa pietra e chi sta nella
    # fila alta sembrava incollato al muro
    toni = (PIETRA[1], PIETRA[2], PIETRA[3])
    x0, x1 = 40, 200
    conci(t, x0, 4, x1 - x0, ORIZZONTE - 4, toni, rng, alto=3, largo=(6, 11))
    merli(t, x0 - 2, x1 + 2, 4, 3, 4, 3, toni)
    # le bifore del piano nobile e il cornicione
    for x in range(x0 + 1, x1 - 1):
        t.punto(x, 12, PIETRA[3])
        t.punto(x, 13, PIETRA[1])
    for bx in range(x0 + 10, x1 - 10, 22):
        if abs(bx + 4 - 120) < 12:
            continue
        for k in (0, 5):
            t.rett(bx + k, 6, 3, 5, NEUTRI[1])
            t.punto(bx + k + 3, 6, PIETRA[1])
        t.punto(bx + 4, 6, PIETRA[3])
    # il portale con la scalinata a ventaglio
    for y in range(14, ORIZZONTE - 3):
        for x in range(114, 127):
            arco = ((x - 120) / 6.5) ** 2 + ((y - 19) / 5) ** 2 <= 1 or y >= 19
            if arco:
                t.punto(x, y, NERO if x > 115 else LEGNO[0])
    for k in range(3):
        y = ORIZZONTE - 3 + k
        for x in range(110 - 3 * k, 131 + 3 * k):
            t.punto(x, y, PIETRA[4] if x < 116 else PIETRA[3])
    # ai lati la citta': case a schiera coi tetti a capanna, la falda di sinistra in luce
    for a, b in ((0, x0), (x1, VISTO_W)):
        for n, casa in enumerate(range(a, b, 20)):
            alto = (9, 13)[n % 2]
            conci(t, casa, alto + 8, 20, ORIZZONTE - alto - 8, toni, rng, alto=3, largo=(4, 6))
            for x in range(casa, casa + 20):
                colmo = alto + abs(2 * (x - casa) - 19) // 5
                for y in range(colmo, alto + 9):
                    luce = 3 if x < casa + 10 else 2
                    t.punto(x, y, COTTO[luce + 1] if y == colmo else COTTO[luce - 1 if (y - colmo) % 3 == 0 else luce])
            for x in (casa + 4, casa + 13):
                t.rett(x, alto + 11, 3, 4, NEUTRI[1])
    # il lastrico a corsi
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (PIETRA[2], PIETRA[3], PIETRA[4]), rng)
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE, 3)


def rito(t, rng):
    """Dentro la Basilica: le colonne nella penombra, le finestre alte con la luce che entra da sinistra,
    il pavimento di cotto; le macchie di luce sul pavimento cadono verso destra."""
    for y in range(0, ORIZZONTE + 2):
        for x in range(VISTO_W):
            # il muro nella penombra a grandi conci: il tratteggio di prima pareva pioggia e confondeva gli spettri
            giunto = y % 8 == 7 or (x + (y // 8) * 11) % 22 == 0
            t.punto(x, y, NEUTRI[1] if giunto else PIETRA[0])
    for fx in (19, 99, 179):                     # fra colonna e colonna: le finestre alte, la vetrata piu' chiara al centro
        for y in range(3, 18):
            for x in range(fx, fx + 12):
                arco = ((x + 0.5 - fx - 6) / 6) ** 2 + ((y + 0.5 - 9) / 6) ** 2 <= 1 or y >= 9
                if arco:
                    c = CIELO[3] if (x + y) % 4 else ORO[2]
                    t.punto(x, y, CIELO[4] if x < fx + 3 else c)
        t.rett(fx + 5, 3, 2, 15, PIETRA[1])
    for cx in range(0, VISTO_W + 40, 40):        # le colonne: luce a sinistra, ombra a destra
        for y in range(0, ORIZZONTE):
            for x in range(cx, cx + 10):
                t.punto(x, y, PIETRA[3] if x < cx + 2 else (PIETRA[1] if x > cx + 6 else PIETRA[2]))
        t.rett(cx - 1, ORIZZONTE - 3, 12, 3, PIETRA[2])
        t.rett(cx - 1, ORIZZONTE - 3, 2, 3, PIETRA[3])
    # il pavimento: le pianelle di cotto a corsi
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (COTTO[1], COTTO[2], COTTO[3]), rng)
    # le macchie di luce delle finestre, oblique verso destra
    for fx in (19, 99, 179):
        for y in range(ORIZZONTE + 4, PANNELLO_Y):
            d = (y - ORIZZONTE) * 0.6
            for x in range(int(fx + d), int(fx + d + 10 + d / 3)):
                c = t.leggi(x, y)
                if c is not None and c[0] == "cotto e coppi" and (x + y) % 2 == 0:
                    t.punto(x, y, ("cotto e coppi", min(4, c[1] + 1)))


def gola(t, rng):
    """La gola del Bottaccione: le pareti di scaglia a strati rossi e bianchi inclinati, la striscia nera
    del limite fra le ere, il filo di cielo, il greto col torrente."""
    cielo(t, 0, 12, [CIELO[3], CIELO[4]])
    fasce = (COTTO[2], COTTO[3], PIETRA[3], COTTO[2], PIETRA[4], PIETRA[3], COTTO[3], COTTO[1])
    for x in range(VISTO_W):
        cielo_fino = max(0, 12 - abs(x - 120) // 6)
        for y in range(cielo_fino, ORIZZONTE + 4):
            # gli strati scendono verso il fondo della gola dalle due parti: con una sola pendenza le due pareti
            # non combaciavano e in mezzo si vedeva un taglio verticale
            strato = (y - (119 - abs(x - 120)) // 10) // 3
            c = fasce[strato % len(fasce)]
            # luce sulla parete di sinistra, ombra su quella di destra
            if x >= 120 + (y - 12) // 3 * 2 and c[1] > 1:
                c = (c[0], c[1] - 1)
            t.punto(x, y, c)
    for x in range(VISTO_W):                        # il limite K-Pg: una riga d'argilla scura
        t.punto(x, 18 + (119 - abs(x - 120)) // 10, NEUTRI[1])
    edera = [((k * 47 + 9) % VISTO_W, 22 + (k * 13) % 8) for k in range(10)]
    for cx, cy in edera + [(128, 27)]:              # un ciuffo copre l'angolo in fondo
        t.ellisse(cx, cy, 4, 3, VERDE[1])
        t.ellisse(cx - 1, cy - 1, 2, 1, VERDE[2])
    # il greto: ghiaia, e il torrente in diagonale
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (PIETRA[1], PIETRA[2], PIETRA[3]), rng, corsi=False)
    def alveo(y):
        p = (y - ORIZZONTE) / (PANNELLO_Y - ORIZZONTE)
        x = 152 - 44 * p + 7 * math.sin(p * 5.5)
        return x, x + 7 + 17 * p
    torrente(t, alveo, random.Random(1162))
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE + 4, 2)
    for _ in range(12):
        sasso(t, rng.randint(6, VISTO_W - 6), rng.randint(ORIZZONTE + 6, PANNELLO_Y - 4), 3, 2,
              (PIETRA[2], PIETRA[3], PIETRA[4]))


def campo(t, rng):
    """Il campo degli assedianti nella nebbia: il cielo basso, le tende in fila che schiariscono con la
    distanza, una palizzata, l'erba calpestata e la pista dei carri fino a noi."""
    cielo(t, 0, 14, [CIELO[3], CIELO[4], PIETRA[4]])
    # la nebbia si mangia l'orizzonte: una fascia chiara dove le cose lontane perdono il contorno
    for y in range(12, ORIZZONTE):
        for x in range(VISTO_W):
            t.punto(x, y, PIETRA[4] if y < 22 or (x + 2 * y) % 5 else PIETRA[3])
    # le tende lontane (senza ombre), poi quelle vicine con la falda in luce e quella in ombra
    for cx in range(8, VISTO_W, 26):
        alto = 6 + (cx // 26) % 3
        for y in range(24 - alto, 25):
            m = (y - 24 + alto) + 1
            for x in range(cx - m, cx + m + 1):
                t.punto(x, y, PIETRA[3])
    for n, cx in enumerate((26, 84, 158, 214)):
        base, alto = ORIZZONTE + 1, 15 + n % 2 * 3
        for y in range(base - alto, base):
            m = int((y - base + alto) * 0.95) + 1
            for x in range(cx - m, cx + m + 1):
                riga = (x - cx) % 6 == 0 and y > base - alto + 3
                c = PIETRA[5] if x < cx else PIETRA[2]
                t.punto(x, y, PIETRA[1] if x == cx + m else (VERMIGLIO[1] if riga and n % 2 == 0 else c))
            if y > base - alto // 2:                       # l'ingresso buio
                for x in range(cx - (y - base + alto // 2) // 2, cx + 1 + (y - base + alto // 2) // 2):
                    t.punto(x, y, LEGNO[0])
        t.punto(cx, base - alto - 1, LEGNO[1])
        t.punto(cx, base - alto - 2, LEGNO[1])
    # la palizzata fra le tende, piu' bassa: i pali a punta
    for x in range(108, 134):
        cima = 21 + (x % 4 in (0, 3))
        for y in range(cima, ORIZZONTE + 1):
            t.punto(x, y, LEGNO[0] if x % 4 == 3 else LEGNO[2 if x % 4 == 0 else 1])
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (VERDE[0], VERDE[1], VERDE[2]), rng, corsi=False)

    def pista(y):
        p = (y - ORIZZONTE) / (PANNELLO_Y - ORIZZONTE)
        return 112 - 30 * p, 130 + 34 * p
    strada(t, pista, (LEGNO[1], LEGNO[2], PIETRA[2]), rng)
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE, 2)
    for _ in range(16):
        x, y = rng.randint(4, VISTO_W - 5), rng.randint(ORIZZONTE + 6, PANNELLO_Y - 4)
        a, b = pista(y)
        if not a - 6 < x < b + 6:
            ciuffo(t, x, y, 1 + (y - ORIZZONTE) // 25)


def mura(t, rng):
    """Sul cammino di ronda di Porta Romana: oltre i merli la piana col campo lontano, sotto i piedi le lastre."""
    cielo(t, 0, 13, [CIELO[2], CIELO[3], CIELO[4]])
    for x in range(VISTO_W):                         # le colline in fondo alla piana, poi i campi
        cima = 9 + int(3 * abs(((x / 61.0) % 2) - 1))
        for y in range(cima, 23):
            t.punto(x, y, VERDE[2] if y == cima else (VERDE[1] if y < 14 else VERDE[2 + (y // 3 + x // 34) % 2]))
    for n, cx in enumerate(range(13, VISTO_W, 22)):  # le tende, piccole, una o due in ogni vuoto fra i merli
        for dx, y0 in ((0, 16),) if n % 3 else ((-2, 15), (3, 18)):
            for y in range(4):
                for x in range(cx + dx - y, cx + dx + y + 1):
                    t.punto(x, y0 + y, PIETRA[4] if x <= cx + dx else VERMIGLIO[1])
    toni = (PIETRA[2], PIETRA[3], PIETRA[4])
    conci(t, 0, 23, VISTO_W, ORIZZONTE - 23, toni, rng, alto=4, largo=(7, 12))
    merli(t, -4, VISTO_W, 23, 9, 13, 9, toni)
    for x in range(-4, VISTO_W, 22):                 # la feritoia di ogni merlo
        t.rett(x + 6, 17, 1, 5, NERO)
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, toni, rng)
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE, 3)
    # sul bordo in basso lo spigolo interno del cammino; frecce spezzate e sassi per terra
    for x, y in ((38, 62), (118, 46), (196, 84), (96, 92)):
        for k in range(9):
            t.punto(x + k, y - k // 3, LEGNO[1])
        t.punto(x + 9, y - 3, PIETRA[1])
        t.punto(x, y + 1, PIETRA[2])
    for _ in range(7):
        sasso(t, rng.randint(6, VISTO_W - 6), rng.randint(ORIZZONTE + 8, PANNELLO_Y - 4), 2.5, 1.6,
              (PIETRA[1], PIETRA[2], PIETRA[4]))


def grotta(t, rng):
    """La grotta della pece: la roccia al buio, i calderoni sul fuoco, le botti, le pozze nere per terra."""
    for y in range(0, ORIZZONTE + 2):
        for x in range(VISTO_W):
            piega = (x + int(5 * math.sin(y / 5.0)) + (x // 37) * 9) % 23
            t.punto(x, y, NEUTRI[1] if piega < 3 else (PIETRA[1] if piega in (9, 10, 11) and y > 8 else PIETRA[0]))
    for k in range(17):                              # le stalattiti
        cx, lungo = k * 15 + rng.randint(-4, 4), rng.randint(5, 12)
        for y in range(lungo):
            m = (lungo - y) // 3
            for x in range(cx - m, cx + m + 1):
                t.punto(x, y, PIETRA[1] if x <= cx - m + 1 else NERO)
    suolo_prospettico(t, ORIZZONTE, PANNELLO_Y, (PIETRA[0], PIETRA[1], PIETRA[2]), rng, corsi=False)
    ombra_portata_sotto(t, 0, VISTO_W, ORIZZONTE, 3)
    for cx in (52, 128, 204):                        # il riverbero del fuoco sulla roccia, poi il calderone
        for y in range(6, ORIZZONTE + 7):
            for x in range(cx - 24, cx + 25):
                d = ((x - cx) / 24.0) ** 2 + ((y - 25) / 18.0) ** 2
                if d < 0.35 or (d < 1 and (x + y) % 2 == 0):
                    t.punto(x, y, COTTO[1])
        t.ellisse(cx, 30, 10, 2.5, ORO[2])
        for k, x in enumerate(range(cx - 8, cx + 9, 4)):
            for y in range(24 + k % 2 * 2, 31):
                t.punto(x, y, ORO[3] if y > 27 else ORO[2])
                t.punto(x + 1, y + 1, ORO[2])
        t.ellisse(cx, 20, 9, 6.5, NEUTRI[1])
        t.ellisse(cx - 4, 19, 2, 3.5, PIETRA[1])
        t.rett(cx - 10, 13, 21, 2, PIETRA[2])
        t.rett(cx - 8, 13, 17, 1, NERO)
        for x, y in ((cx - 3, 10), (cx + 2, 7), (cx + 1, 11)):
            t.punto(x, y, PIETRA[1])
    for cx in (14, 90, 166, 230):                    # le botti, in piedi, coi cerchi
        for y in range(16, ORIZZONTE + 3):
            m = 8 if 20 < y < 28 else 7
            for x in range(cx - m, cx + m + 1):
                cerchio = y in (19, 28)
                t.punto(x, y, PIETRA[2] if cerchio and x < cx else (NEUTRI[1] if cerchio or x > cx + 4 or (x - cx) % 4 == 3
                                                                    else LEGNO[2 if x < cx - 3 else 1]))
        t.rett(cx - 6, 16, 13, 1, NERO)
    for cx, cy, rx in ((40, 52, 13), (150, 44, 10), (120, 84, 20), (214, 72, 16), (20, 92, 15)):   # le pozze di pece
        t.ellisse(cx, cy, rx, rx / 4.0, PIETRA[0])
        t.ellisse(cx, cy, rx - 1, rx / 4.0 - 0.8, NERO)
        for x in range(cx - rx // 2, cx - rx // 5):
            t.punto(x, cy - 1, PIETRA[2])
    for _ in range(9):
        sasso(t, rng.randint(6, VISTO_W - 6), rng.randint(ORIZZONTE + 8, PANNELLO_Y - 4), 3, 2,
              (PIETRA[0], PIETRA[1], PIETRA[3]))


PITTORI = (pattuglia, imboscata, duello, rito, gola, campo, mura, grotta)

# La luce di un fondale: la stessa pittura con un'altra palette. Di notte come le figure sulla mappa; nella nebbia
# rossa delle tende di Monaldo il cielo, la nebbia e la pietra passano alla rampa del cotto (come nella cinematica C14).
GIORNO, NOTTE, ROSSO = range(3)


def colore_di(palette_stile, rif, luce):
    """Il colore BGR555 di un riferimento con quella luce. Le voci del pannello non cambiano: le salta chi chiama."""
    import stile as S
    if luce == GIORNO or rif == NERO:
        return S.colore(palette_stile, rif)
    if rif[0] == "cielo e acqua" and luce == NOTTE:         # il cielo di notte e' scuro, non un azzurro acceso
        return S.colore(palette_stile, (rif[0], max(0, rif[1] - 2)), True)
    if luce == ROSSO and rif[0] in ("cielo e acqua", "pietra calcarea"):
        return S.colore(palette_stile, ("cotto e coppi", max(0, rif[1] - 1)))
    return S.colore_figura_notte(palette_stile, rif)


def pannello(t):
    """Il pannello in basso: fondo scuro tratteggiato e cornice di pietra chiara (voci 0, 1, 2)."""
    for y in range(PANNELLO_Y, VISTO_H):
        for x in range(VISTO_W):
            bordo = y in (PANNELLO_Y, PANNELLO_Y + 1, VISTO_H - 2, VISTO_H - 1) or x in (0, 1, VISTO_W - 2, VISTO_W - 1)
            t.px[y][x] = PANNELLO[2] if bordo else (NERO if (y + x) % 7 else PANNELLO[1])
    # il tremito scopre fino a 3 righe sotto la scena: continuano il suolo, non la cornice
    for y in range(PANNELLO_Y, PANNELLO_Y + 3):
        t.px[y][:VISTO_W] = t.px[PANNELLO_Y - 1][:VISTO_W]


def fondale(indice):
    """(griglia 256x256 di indici, palette di 16 riferimenti) del fondale 'indice'."""
    t = Tela()
    PITTORI[indice](t, random.Random(1151 + indice))
    pannello(t)
    # fuori dallo schermo: sotto il pannello si ripete il suo fondo (il tremito mostra 3 righe in piu'),
    # in fondo alla mappa la prima riga del cielo (il tremito verso il basso), a destra la colonna 239
    for y in range(VISTO_H, W):
        for x in range(VISTO_W):
            t.px[y][x] = t.px[0][x] if y >= 248 else (NERO if (y + x) % 7 else PANNELLO[1])
    for y in range(H):
        for x in range(VISTO_W, W):
            t.px[y][x] = t.px[y][VISTO_W - 1 - (x - VISTO_W)]
    palette = list(PANNELLO)
    uso = {}
    for riga in t.px:
        for c in riga:
            if c is None:
                raise ValueError(f"fondale {indice}: pixel non dipinto")
            uso[c] = uso.get(c, 0) + 1
            if c not in palette:
                palette.append(c)
    # troppi colori: il tono meno usato passa al tono vicino della stessa rampa (le ombre portate e le
    # luci piccole possono cadere su toni che il resto del fondale non usa)
    while len(palette) > 16:
        raro = min(palette[len(PANNELLO):], key=lambda c: uso[c])
        vicini = [c for c in palette if c != raro and c[0] == raro[0]]
        if not vicini:
            break
        sostituto = min(vicini, key=lambda c: abs(c[1] - raro[1]))
        palette.remove(raro)
        uso[sostituto] += uso.pop(raro)
        t.px = [[sostituto if c == raro else c for c in riga] for riga in t.px]
    if len(palette) > 16:
        raise ValueError(f"fondale {PITTORI[indice].__name__}: {len(palette)} colori, al massimo 16")
    palette += [NERO] * (16 - len(palette))
    indice_di = {c: i for i, c in reversed(list(enumerate(palette)))}
    return [[indice_di[c] for c in riga] for riga in t.px], palette


def tavola(percorso):
    from PIL import Image
    import stile as S
    pal = S.carica("palette")
    quadri = [(i, GIORNO) for i in range(len(PITTORI))] + [(0, NOTTE), (4, NOTTE), (5, NOTTE), (5, ROSSO)]
    out = Image.new("RGB", (VISTO_W * 2 * 2 + 4, (PANNELLO_Y * 2 + 4) * ((len(quadri) + 1) // 2)), (255, 255, 255))
    for n, (i, luce) in enumerate(quadri):
        px, palette = fondale(i)
        rgb = [S.rgb_di(colore_di(pal, rif, GIORNO if k < len(PANNELLO) else luce)) for k, rif in enumerate(palette)]
        im = Image.new("RGB", (VISTO_W, PANNELLO_Y))
        im.putdata([rgb[px[y][x]] for y in range(PANNELLO_Y) for x in range(VISTO_W)])
        out.paste(im.resize((VISTO_W * 2, PANNELLO_Y * 2), Image.NEAREST),
                  (n % 2 * (VISTO_W * 2 + 4), n // 2 * (PANNELLO_Y * 2 + 4)))
    out.save(percorso)


if __name__ == "__main__":
    tavola(sys.argv[1] if len(sys.argv) > 1 else "fondali.png")
