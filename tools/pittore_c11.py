"""I piani di C11, il primo sasso (atto II, A2-12): di giorno, dalla piana verso Gubbio. Davanti il mangano solo, di
spalle, col braccio carico e i serventi; poi il sasso che cade sulle mura e la polvere che si alza col colpo (effetto
"colpo cade" di tools/genera_regia.py: il sasso e' il penultimo piano, la polvere l'ultimo).

Un pittore riceve il momento e ritorna (tela, palette, notte), come in tools/pittore_panorami.py.
"""
import math
import random

from genera_battaglia import Tela

W, H = 512, 256
QUADRO = 112
PALETTE = [("neutri", 0), ("neutri", 0), ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2),
           ("legno e cuoio", 3), ("pietra calcarea", 0), ("pietra calcarea", 1), ("pietra calcarea", 3),
           ("pietra calcarea", 5), ("neutri", 1), ("neutri", 2), ("vermiglio comunale", 1), ("vermiglio comunale", 2),
           ("verde dei monti", 0), ("verde dei monti", 1)]
C, L0, L1, L2, L3, P0, P1, P2, P3, F0, F1, R0, R1, V0, V1 = range(1, 16)
SASSO = (152, 90)            # dove cade: le mura basse, verso San Pietro
POLVERE_Y = 101


def trave(t, x0, y0, x1, y1, largo=4):
    """Una trave col contorno, la faccia in luce sopra e in ombra sotto (L1, L2)."""
    t.linea(x0, y0, x1, y1, C, largo + 2)
    t.linea(x0, y0, x1, y1, L1, largo)
    t.linea(x0, y0 - 1, x1, y1 - 1, L2, max(1, largo - 2))


def servente(t, x, y, tira=0):
    """Un soldato di spalle: l'elmo, la giubba, le braccia verso la fune."""
    t.rett(x - 4, y - 15, 9, 13, C)
    t.rett(x - 3, y - 14, 7, 9, R1)
    t.rett(x + 1, y - 14, 3, 9, R0)
    t.rett(x - 3, y - 5, 3, 5, L0)
    t.rett(x + 1, y - 5, 3, 5, L0)
    t.ellisse(x + 0.5, y - 18, 4, 4, C)
    t.ellisse(x + 0.5, y - 18, 3, 3, F1)
    t.rett(x - 2, y - 17, 6, 1, F0)
    if tira:
        t.linea(x + 3 * tira, y - 13, x + 8 * tira, y - 18, C, 3)
        t.linea(x + 3 * tira, y - 13, x + 8 * tira, y - 18, R1, 1)


def mangano(momento):
    """Il mangano in primo piano: due cavalletti, l'asse, il braccio lungo col cucchiaio basso a sinistra, il
    contrappeso a destra in alto, le ruote; tre serventi."""
    t = Tela(W, H)
    for x in range(W):                                           # il ciglio della piana
        alto = 103 + int(2 * math.sin(x / 17))
        for y in range(alto, H):
            t.punto(x, y, V1 if y < alto + 2 and x % 5 else V0)
    trave(t, 58, 102, 142, 102, 5)                               # il telaio
    for x in (84, 116):                                          # i cavalletti, dietro e davanti
        trave(t, x - 14, 100, x, 58)
        trave(t, x + 14, 100, x, 58)
    trave(t, 44, 92, 138, 38, 5)                                 # il braccio
    t.ellisse(43, 91, 9, 6, C)                                   # il cucchiaio col sasso
    t.ellisse(43, 92, 8, 4, L0)
    t.ellisse(43, 86, 7, 6, C)
    t.ellisse(43, 86, 6, 5, P1)
    t.ellisse(41, 84, 3, 2, P2)
    t.rett(129, 38, 20, 22, C)                                   # il cassone del contrappeso
    t.rett(130, 39, 18, 20, L1)
    t.rett(130, 39, 18, 3, L3)
    t.rett(130, 48, 18, 1, C)
    t.rett(143, 42, 5, 17, L0)
    t.rett(80, 56, 40, 5, C)                                     # l'asse
    t.rett(81, 57, 38, 3, F1)
    for x in (66, 134):                                          # le ruote
        t.ellisse(x, 103, 9, 9, C)
        t.ellisse(x, 103, 8, 8, L2)
        t.ellisse(x, 103, 5, 5, L0)
        t.rett(x - 7, 102, 15, 2, L2)
        t.rett(x - 1, 96, 2, 15, L2)
        t.ellisse(x, 103, 2, 2, F1)
    servente(t, 24, 110, 1)
    servente(t, 164, 110, -1)
    servente(t, 182, 111)
    return t, PALETTE, False


def sasso(momento):
    """Il sasso, grosso come un vitello: il piano cade tutto, la mappa ha solo lui."""
    t = Tela(W, H)
    x, y = SASSO
    t.ellisse(x, y, 9, 8, C)
    t.ellisse(x, y, 8, 7, P1)
    t.ellisse(x - 2, y - 2, 5, 4, P2)
    t.ellisse(x - 3, y - 3, 2, 2, P3)
    t.rett(x + 2, y + 2, 4, 2, P0)
    return t, PALETTE, False


def polvere(momento):
    """Il colpo sulle mura: lo sbuffo di polvere, le schegge che volano, il muro segnato."""
    t = Tela(W, H)
    r = random.Random(11)
    x0 = SASSO[0]
    nuvole = [(x0 + r.randint(-26, 26), POLVERE_Y - r.randint(0, 20), r.randint(5, 10)) for _ in range(16)]
    for x, y, raggio in nuvole:
        t.ellisse(x, y, raggio + 1, raggio, P1)
    for x, y, raggio in nuvole:
        t.ellisse(x - 1, y - 1, raggio - 1, raggio - 2, P2)
    for x, y, raggio in nuvole[::2]:
        t.ellisse(x - 2, y - 3, raggio // 2, raggio // 3, P3)
    for k in range(14):                                          # le schegge
        a = math.pi * (0.08 + 0.84 * k / 13)
        d = r.randint(30, 46)
        x, y = int(x0 + d * math.cos(a)), int(POLVERE_Y - 4 - d * 0.8 * math.sin(a))
        t.rett(x, y, 3, 3, P0)
        t.rett(x, y, 2, 2, P1)
    return t, PALETTE, False


PITTORI = {"c11_mangano": mangano, "c11_sasso": sasso, "c11_polvere": polvere}
