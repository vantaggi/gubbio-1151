"""I piani delle cutscene dell'atto III.

- C13, i fuochi sui monti (A3-08): la cresta del Monte Ingino vista dal campo, prima sette fuochi e poi tutti.
- C14, il Grifo di Sangue (A3-10): la nebbia rossa, l'ombra con le ali, poi le ali da vicino.
- C15, l'ultima vetrata (E-03): la porta spalancata, il corteo dell'imperatore. I vetri stanno in
  tools/pittore_panorami.py (vetrata_disegno).

Un pittore riceve il momento e ritorna (tela, palette, notte), come in tools/pittore_panorami.py.
"""
import math
import random

from genera_battaglia import Tela

W, H = 512, 256
QUADRO = 112


# --- C13: i fuochi ------------------------------------------------------------------------------------
def cresta(x):
    """Il profilo del Monte Ingino, lo stesso di pittore_panorami.monte()."""
    d = abs(x - 330) / 260.0
    return int(14 + 50 * d * d + 3 * math.sin(x / 13.0))


def _fuochi(posti):
    import pittore_panorami as PP
    t = Tela(W, H)
    for x, y in posti:
        PP.fuoco(t, x, y)
    return t, PP.PALETTE_PANORAMA, True


def fuochi_sette(momento):
    """I primi sette, in fila sulla cresta lunga."""
    return _fuochi([(x, cresta(x) + 1) for x in range(28, 217, 31)])


def fuochi_tutti(momento):
    """Dieci per uomo: la cresta intera e due file piu' in basso, come se il monte fosse pieno di gente."""
    r = random.Random(1151)
    posti = [(x, cresta(x) + 1) for x in range(6, W - 8, 11)]
    posti += [(x + r.randint(-3, 3), cresta(x) + 13 + r.randint(-3, 3)) for x in range(12, W - 8, 17)]
    posti += [(x + r.randint(-4, 4), cresta(x) + 27 + r.randint(-3, 4)) for x in range(4, W - 8, 26)]
    return _fuochi([(x, y) for x, y in posti if y < QUADRO - 20])


# --- C14: il Grifo ------------------------------------------------------------------------------------
PALETTE_GRIFO = [("neutri", 0), ("neutri", 0), ("vermiglio comunale", 0), ("vermiglio comunale", 1), ("vermiglio comunale", 2),
                 ("vermiglio comunale", 3), ("cotto e coppi", 1), ("cotto e coppi", 2), ("cotto e coppi", 3), ("cotto e coppi", 4),
                 ("oro e bronzo", 2), ("oro e bronzo", 3), ("legno e cuoio", 0), ("legno e cuoio", 1), ("neutri", 1), ("neutri", 2)]
NERO, R0, R1, R2, R3, C0, C1, C2, C3, O0, O1, L0, L1, N1, N2 = range(1, 16)


def nebbia_rossa(momento):
    """La nebbia accesa da sotto dal fuoco delle tende rosse: fasce che si scaldano verso il basso, i bordi delle fasce
    a onde lunghe; in basso le punte delle tende, scure."""
    t = Tela(W, H, R0)
    fasce = (R0, C0, R1, C1, C2, C3)
    for x in range(W):
        for y in range(QUADRO):
            v = y + 4 * math.sin(x / 23.0 + y / 9.0) + 3 * math.sin(x / 41.0)
            i = max(0, min(len(fasce) - 1, int(v / 19)))
            vicino = v / 19 - i > 0.86 and i + 1 < len(fasce) and (x + y) % 2
            t.punto(x, y, fasce[i + 1] if vicino else fasce[i])
    for k, cx in enumerate(range(18, W, 58)):
        alto = 13 + 5 * (k % 3)
        for y in range(QUADRO - alto, QUADRO):
            m = int((y - QUADRO + alto) * 1.1) + 1
            t.rett(cx - m, y, 2 * m + 1, 1, NERO)
        t.rett(cx, QUADRO - alto - 4, 1, 4, NERO)
    return t, PALETTE_GRIFO, False


# il Grifo in piedi, di fronte, col capo voltato a sinistra: meta' ala a destra dell'asse, l'altra si specchia
ALA = [(8, 60), (14, 40), (26, 24), (42, 12), (62, 5), (84, 3), (74, 14), (90, 17), (76, 27), (88, 34), (71, 40),
       (80, 50), (62, 52), (66, 63), (48, 62), (46, 73), (30, 70), (20, 78), (8, 80)]
CORPO = [(-10, 40), (-13, 52), (-17, 68), (-15, 84), (-20, 98), (-24, 108), (-9, 108), (-6, 94), (0, 90), (6, 94), (9, 108),
         (24, 108), (20, 98), (15, 84), (17, 68), (13, 52), (10, 40)]
CAPO = [(-6, 44), (-10, 34), (-14, 30), (-26, 29), (-31, 34), (-30, 26), (-22, 19), (-14, 14), (-6, 12), (-4, 3), (0, 11),
        (5, 4), (6, 14), (10, 24), (11, 44)]
CODA = [(14, 96), (30, 92), (38, 80), (36, 72), (42, 66), (46, 74), (43, 86), (34, 98), (18, 103)]
ZAMPE = [[(-12, 56), (-26, 62), (-36, 56), (-42, 60), (-37, 64), (-41, 69), (-33, 69), (-26, 72), (-13, 66)],
         [(12, 56), (26, 62), (36, 56), (42, 60), (37, 64), (41, 69), (33, 69), (26, 72), (13, 66)]]


def _dentro(punti, x, y):
    dentro = False
    for (x0, y0), (x1, y1) in zip(punti, punti[1:] + punti[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            dentro = not dentro
    return dentro


def _grifo(cx, y0):
    """Le parti del Grifo: {(x, y): parte}, le ultime davanti."""
    parti = [("ala", [(-u, v) for u, v in ALA]), ("ala", ALA), ("coda", CODA), ("corpo", CORPO), ("zampa", ZAMPE[0]),
             ("zampa", ZAMPE[1]), ("capo", CAPO)]
    out = {}
    for nome, punti in parti:
        xs, ys = [p[0] for p in punti], [p[1] for p in punti]
        for y in range(min(ys), max(ys) + 1):
            for x in range(min(xs), max(xs) + 1):
                if _dentro(punti, x + 0.5, y + 0.5):
                    out[(cx + x, y0 + y)] = nome
    return out


def ombra(momento):
    """La prima volta e' solo un'ombra: la sagoma nera e gli occhi."""
    t = Tela(W, H)
    figura = _grifo(120, 4)
    for x, y in figura:
        t.punto(x, y, NERO)
    t.rett(120 - 17, 4 + 22, 4, 2, O1)
    return t, PALETTE_GRIFO, False


def ali(momento):
    """Da vicino: il rosso, le penne, il becco d'oro. Chi guarda bene vede le cuciture, le pieghe e le due aste che
    lo tengono su: e' stoffa (lo dice Antonio subito dopo)."""
    t = Tela(W, H)
    cx, y0 = 120, 4
    figura = _grifo(cx, y0)
    for ax in (cx - 70, cx + 70):                                # le due aste, dietro
        t.rett(ax - 1, 6, 4, QUADRO, NERO)
        t.rett(ax, 6, 1, QUADRO, L1)
    for (x, y), nome in figura.items():
        u, v = x - cx, y - y0
        piega = math.sin(abs(u) / 5.5 + v / 16.0)
        if nome == "ala":
            c = R3 if piega > 0.72 else (R1 if piega < -0.45 else R2)
        elif nome == "capo":
            c = R3 if u < -6 and v < 26 else R2
        else:
            c = R3 if piega > 0.8 else (R1 if u > 4 else R2)
        t.punto(x, y, c)
    for (x, y), nome in figura.items():                          # il contorno e gli stacchi fra una parte e l'altra
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            altro = figura.get((x + dx, y + dy))
            if altro is None or (altro != nome and nome in ("ala", "coda")):
                t.punto(x, y, NERO)
                break
    for lato in (-1, 1):                                         # le nervature delle penne, cucite in oro
        for punta in ((78, 5), (82, 18), (80, 34), (72, 50), (59, 61)):
            for k in range(14, 90, 2):
                u = 12 + (punta[0] - 12) * k / 100
                v = 58 + (punta[1] - 58) * k / 100
                if figura.get((int(cx + lato * u), int(y0 + v))) == "ala" and k % 6:
                    t.punto(int(cx + lato * u), int(y0 + v), O0)
    for (x, y), nome in figura.items():                          # il becco e gli artigli d'oro
        u, v = x - cx, y - y0
        if t.px[y][x] == NERO:
            continue
        if (nome == "capo" and u < -20) or (nome == "zampa" and abs(u) > 33) or (nome == "corpo" and v > 101):
            t.punto(x, y, O1 if v % 3 else O0)
    t.rett(cx - 18, y0 + 21, 6, 4, NERO)
    t.rett(cx - 17, y0 + 22, 4, 2, O1)
    for v in range(46, 88, 4):                                   # la cucitura in mezzo al petto
        t.rett(cx, y0 + v, 1, 2, O0)
    return t, PALETTE_GRIFO, False


# --- C15: la porta aperta e il corteo ------------------------------------------------------------------
PALETTE_PORTA = [("neutri", 0), ("neutri", 0), ("pietra calcarea", 0), ("pietra calcarea", 1), ("pietra calcarea", 2),
                 ("pietra calcarea", 4), ("pietra calcarea", 5), ("cielo e acqua", 3), ("cielo e acqua", 4), ("verde dei monti", 1),
                 ("verde dei monti", 2), ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2), ("oro e bronzo", 3),
                 ("vermiglio comunale", 2)]
P_NERO, P0, P1, P2, P4, P5, CE, CC, V1, V2, LE0, LE1, LE2, ORO, ROSSO = range(1, 16)


def persona(t, x, y, alto, veste, bastone=False, fagotto=False):
    """Una figura in controluce che viene verso di noi: il capo, la veste, l'ombra lunga davanti ai piedi."""
    largo = max(3, alto // 3)
    for k in range(alto // 2):                                   # l'ombra, verso chi guarda
        t.rett(x - largo // 2 - k // 3, y + k, largo + 2 * (k // 3), 1, P0)
    corpo = alto * 7 // 10
    for k in range(corpo):
        m = largo // 2 + k * largo // (4 * corpo)
        t.rett(x - m, y - corpo + k, 2 * m + 1, 1, veste)
        t.punto(x - m, y - corpo + k, P4)                        # il filo di luce alle spalle
    r = max(1.5, alto / 9)
    t.ellisse(x + 0.5, y - corpo - r + 0.5, r + 0.6, r + 0.6, veste)
    t.rett(int(x - r), int(y - corpo - 2 * r), int(2 * r), 1, P4)
    if bastone:
        t.rett(x + largo, y - corpo, 1, corpo, P_NERO)
    if fagotto:
        t.ellisse(x - largo, y - corpo + 4, largo * 0.8, largo * 0.7, LE1)


def porta(momento):
    """La porta vista da dentro: il muro in ombra, tutti e due i battenti spalancati, la luce della piana e la gente che
    entra."""
    t = Tela(W, H)
    r = random.Random(8)
    for y in range(0, QUADRO, 8):                                # il muro in penombra, a conci
        x = -r.randint(0, 14)
        while x < W:
            largo = r.randint(12, 20)
            t.rett(x, y, largo, 8, P1 if r.random() < 0.7 else P0)
            t.rett(x, y, largo, 1, P2)
            t.rett(x + largo - 1, y, 1, 8, P_NERO)
            t.rett(x, y + 7, largo, 1, P0)
            x += largo
    cx, mezzo, imposta = 120, 46, 50

    def vano(x, y):
        return abs(x + 0.5 - cx) < mezzo and (y >= imposta or (x + 0.5 - cx) ** 2 + (y + 0.5 - imposta) ** 2 < mezzo ** 2)
    for y in range(QUADRO):
        for x in range(cx - mezzo - 8, cx + mezzo + 8):
            ghiera = (x + 0.5 - cx) ** 2 + (y + 0.5 - imposta) ** 2 < (mezzo + 7) ** 2 or (y >= imposta and abs(x + 0.5 - cx) < mezzo + 7)
            if vano(x, y):                                       # fuori: il cielo, i colli, la piana
                colle = 62 + int(5 * math.sin(x / 11.0))
                c = CE if y < 26 else (CC if y < colle else (V1 if y < colle + 9 else V2))
                strada = y >= colle + 7 and abs(x - cx) < 4 + (y - colle - 7) * 0.62
                t.punto(x, y, P5 if strada else c)
            elif ghiera:
                a = math.atan2(y - imposta, x - cx)
                giunto = int(a * 9) != int((a + 0.02) * 9) if y < imposta else y % 10 == 0
                t.punto(x, y, P0 if giunto else (P4 if x < cx else P2))
    for lato in (-1, 1):                                         # i battenti aperti verso di noi, di sbieco
        for k in range(26):
            x = cx + lato * (mezzo + k) - (1 if lato < 0 else 0)
            cima = 24 - k // 3 + (6 if k < 3 else 0)
            for y in range(cima, QUADRO):
                asse = k % 6 == 0
                c = LE0 if asse else (LE2 if lato < 0 else LE1)
                if (y - cima) in range(14, 18) or (y - cima) in range(56, 60):
                    c = P0 if (y - cima) % 4 else P2             # le bandelle di ferro
                t.punto(x, y, P_NERO if k in (0, 25) or y == cima else c)
    for y in range(QUADRO - 14, H):                              # il selciato dentro, con la lama di luce
        for x in range(W):
            luce = abs(x - cx) < mezzo - 8 + (y - QUADRO + 14) * 1.5
            giunto = (y - QUADRO) % 5 == 0 or (x + (y // 5) * 7) % 17 == 0
            t.punto(x, y, (P4 if giunto else P5) if luce else (P0 if giunto else P1))
    gente = ((117, 74, 10, LE0, 0, 0), (126, 76, 11, P0, 1, 0), (106, 80, 13, LE1, 0, 1), (134, 82, 14, LE0, 0, 0),
             (120, 86, 17, P0, 0, 1), (100, 91, 19, LE0, 1, 0), (111, 93, 11, ROSSO, 0, 0), (141, 95, 21, LE1, 0, 1))
    for x, y, alto, veste, bastone, fagotto in gente:
        persona(t, x, y, alto, veste, bastone, fagotto)
    return t, PALETTE_PORTA, False


def cavaliere(t, x, y, manto, asta=None):
    """Un cavaliere di profilo verso sinistra: il cavallo, l'uomo, e se c'e' l'asta col vessillo."""
    t.ellisse(x, y - 9, 9, 5, LE1)                               # il cavallo
    t.rett(x - 8, y - 12, 15, 2, LE2)
    t.linea(x - 7, y - 11, x - 13, y - 19, LE1, 4)
    t.rett(x - 18, y - 21, 7, 4, LE1)
    t.rett(x - 12, y - 23, 2, 3, LE0)
    for dx in (-7, -4, 4, 7):
        t.rett(x + dx, y - 6, 2, 7, LE0)
    t.linea(x + 8, y - 11, x + 12, y - 4, LE0, 2)
    t.rett(x - 3, y - 14, 8, 6, manto)                           # la gualdrappa e l'uomo
    t.rett(x - 2, y - 22, 6, 9, manto)
    t.ellisse(x + 1, y - 25, 3, 3, P2)
    t.rett(x - 2, y - 26, 5, 1, P4)
    if asta:
        t.rett(x - 5, y - 46, 1, 34, LE0)
        for k in range(12):
            t.rett(x - 4, y - 46 + k, 16 - abs(k - 6) // 2 - (3 if 4 < k < 8 else 0), 1, asta)
        t.rett(x - 4, y - 41, 13, 2, P5)


def corteo(momento):
    """Il corteo dell'imperatore che passa sulla strada della piana, e non si ferma."""
    t = Tela(W, H)
    for y in range(QUADRO - 12, H):
        for x in range(W):
            t.punto(x, y, V1 if (x + 3 * y) % 11 < 2 else V2)
    for x in range(W):
        for y in range(QUADRO - 9, QUADRO - 3):
            t.punto(x, y, P4 if (x // 2 * 3 + y * 7) % 13 else P2)
    vessilli = (ORO, None, ROSSO, None, None, ORO, None, ROSSO, None)
    for k, v in enumerate(vessilli):
        cavaliere(t, 96 + 44 * k, QUADRO - 5, (ROSSO, P1, LE0)[k % 3] if k != 3 else ORO, v)
    return t, PALETTE_PORTA, False


PITTORI = {"c13_sette": fuochi_sette, "c13_tutti": fuochi_tutti, "c14_nebbia": nebbia_rossa, "c14_ombra": ombra,
           "c14_ali": ali, "c15_porta": porta, "c15_corteo": corteo}
