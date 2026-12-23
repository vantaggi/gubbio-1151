"""I piani di C2, Le undici bandiere (dentro A1-01): l'esercito della coalizione che sale dalla conca,
l'araldo di Perugia a cavallo davanti al Palazzo dei Consoli, la pergamena insanguinata ai piedi di
Ubaldo e il colpo del pastorale sulla pietra (C2P).

Ogni figura e' disegnata alla sua misura (niente pixel ingranditi): i fanti lontani alti 8 px, quelli in
mezzo 12, quelli vicini 18. I fanti hanno due pose: le gambe di una posa nel colore 13, quelle
dell'altra nel 14, e dietro le gambe la fascia del prato nel colore 12; il 14 ha lo stesso colore del
12, e la scena scambia 13 e 14 (src/regia.cpp): le gambe che non ci sono spariscono nel prato. Le
bandiere e le tuniche vengono dagli stendardi dei dati (tools/stendardi.py).

Un pittore riceve il momento e ritorna (tela, palette, notte), come in tools/pittore_panorami.py.
"""
import math
import random

import stendardi as ST
from genera_battaglia import Tela
from pennelli import contorna, poligono

W, H = 512, 256
QUADRO = 112

# --- l'esercito -----------------------------------------------------------------------------------------
PALETTE_FANTI = [("neutri", 0), ("legno e cuoio", 0), ("vermiglio comunale", 1), ("vermiglio comunale", 2),
                 ("neutri", 4), ("oro e bronzo", 3), ("legno e cuoio", 2), ("cielo e acqua", 1), ("verde dei monti", 1),
                 ("neutri", 1), ("neutri", 2), ("pelle", 1), ("verde dei monti", 2), ("legno e cuoio", 1),
                 ("verde dei monti", 2), ("neutri", 3)]
F_NERO, F_FERRO_S, F_FERRO, F_FERRO_C, F_PELLE = 1, 9, 10, 15, 11
F_PRATO, F_GAMBE_A, F_GAMBE_B, F_ASTA = 12, 13, 14, 6
INDICI_FANTI = {r: i for i, r in reversed(list(enumerate(PALETTE_FANTI))) if i}
CON_PASSO = {"fanti_lontani", "fanti_medi", "fanti_vicini"}

# le tre file: (altezza dei fanti, piedi a y, passo fra due fanti, ogni quanti fanti un alfiere, drappo)
FILE = {"fanti_lontani": (8, 54, 7, 4, 8), "fanti_medi": (12, 80, 10, 4, 10), "fanti_vicini": (18, 110, 15, 3, 12)}


def fante(t, x, piedi, alto, tunica):
    """Un fante di profilo verso sinistra, alto 'alto': il cappello di ferro, il viso, la tunica coi
    colori della sua citta', la lancia; le gambe nelle due pose (colori 13 e 14)."""
    testa = max(2, alto // 5)
    busto = alto * 2 // 5
    gambe = alto - testa - busto
    largo = max(3, alto // 3)
    y_testa = piedi - alto
    # le gambe: la posa A a forbice (colore 13), la posa B unite (colore 14)
    grosse = 2 if alto >= 18 else 1
    posa_a, posa_b = set(), set()
    for k in range(gambe):
        apri = (k * largo) // (2 * gambe) + 1
        y = piedi - gambe + k
        for d in range(grosse):
            posa_a |= {(x - apri // 2 + d, y), (x + largo - 2 + apri // 2 - d, y)}
            posa_b |= {(x + 1 + d, y), (x + largo - 2 - d, y)}
    # i pixel comuni alle due pose sono fermi: prima la posa B copriva la A e le gambe si staccavano dal busto
    for posa, colore in ((posa_a - posa_b, F_GAMBE_A), (posa_b - posa_a, F_GAMBE_B), (posa_a & posa_b, F_NERO)):
        for px, py in posa:
            t.punto(px, py, colore)
    t.rett(x, piedi - gambe, largo, 1 + (alto >= 12), F_NERO)       # la cintura e il fondo della tunica
    # la tunica e il braccio
    t.rett(x, y_testa + testa, largo, busto, tuple(tunica) in INDICI_FANTI and INDICI_FANTI[tuple(tunica)] or F_FERRO)
    t.rett(x + largo - 1, y_testa + testa, 1, busto, F_NERO if alto >= 12 else F_FERRO_S)
    # la testa e il cappello di ferro a tesa larga
    t.rett(x + largo // 2 - testa // 2, y_testa + 1, testa, testa, F_PELLE)
    t.rett(x + largo // 2 - testa // 2 - 1, y_testa, testa + 2, max(1, testa // 2), F_FERRO)
    if alto >= 12:
        t.punto(x + largo // 2 - testa // 2 - 1, y_testa, F_FERRO_C)
    # la lancia, piu' alta del fante, la punta di ferro
    lx = x - 1
    t.rett(lx, y_testa - alto // 2, 1, alto + alto // 2 - 1, F_ASTA)
    t.rett(lx, y_testa - alto // 2 - max(1, alto // 8), 1, max(1, alto // 8), F_FERRO_C)


def fila(nome):
    """Una fila di fanti sul prato, con gli alfieri delle undici citta' a turno."""
    alto, piedi, passo, ogni, drappo = FILE[nome]
    t = Tela(W, H)
    gambe = alto - max(2, alto // 5) - alto * 2 // 5
    t.rett(0, piedi - gambe, W, gambe + 3, F_PRATO)
    for x in range(0, W, 5):                                   # i sassi del prato, di 2 px (P3)
        t.rett(x + (x // 5) % 3, piedi + 1, 2, 1, F_FERRO_S if alto >= 12 else F_PRATO)
    r = random.Random(len(nome))
    citta = ST.COALIZIONE
    k = 0
    for x in range(4 + (len(nome) % 3) * 3, W - passo, passo):
        c = citta[(k // ogni + len(nome)) % len(citta)]
        base = piedi + r.randint(-1, 0)
        fante(t, x, base, alto, c["gioco"]["campo"])
        if k % ogni == 0:
            # l'alfiere: l'asta alta e il drappo della sua citta'
            ax = x - 1
            cima = base - alto - drappo - alto // 2
            t.rett(ax, cima, 1, base - cima - 2, F_ASTA)
            ST.drappo(t, ax + 1, cima + 1, c["gioco"], INDICI_FANTI, drappo, drappo)
        k += 1
    return t


def fanti_lontani(momento):
    return fila("fanti_lontani"), PALETTE_FANTI, False


def fanti_medi(momento):
    return fila("fanti_medi"), PALETTE_FANTI, False


def fanti_vicini(momento):
    return fila("fanti_vicini"), PALETTE_FANTI, False


# --- la conca vista da Gubbio ---------------------------------------------------------------------------
PALETTE_COLLI = [("neutri", 0), ("neutri", 0), ("cielo e acqua", 2), ("cielo e acqua", 3), ("cielo e acqua", 4),
                 ("neutri", 4), ("verde dei monti", 0), ("verde dei monti", 1), ("verde dei monti", 2),
                 ("verde dei monti", 3), ("verde dei monti", 4), ("pietra calcarea", 2), ("pietra calcarea", 4),
                 ("cotto e coppi", 2), ("pelle", 1), ("legno e cuoio", 1)]


def colli(momento):
    """La conca a sud di Gubbio di mattina: il cielo, i colli lontani a strati sempre piu' chiari, la
    pianura a campi, la strada che sale verso la citta' e un borgo sul colle."""
    t = Tela(W, H, 4)
    for y in range(18):
        for x in range(W):
            t.punto(x, y, 2 if y < 6 or (y < 12 and (x + y) % 2) else 3)
    r = random.Random(4)
    for _ in range(5):
        cx, cy = r.randrange(W), r.randint(10, 26)
        for k in range(4):
            t.ellisse(cx + k * 7, cy - (k % 2) * 2, 8, 3, 5)
    for strato, (y0, ampio, colore) in enumerate(((44, 9, 9), (54, 7, 8), (64, 5, 7))):
        for x in range(W):
            top = int(y0 - ampio * (0.5 + 0.5 * math.sin(x / (40.0 - strato * 8) + strato)))
            for y in range(top, QUADRO):
                t.punto(x, y, colore)
            t.punto(x, top, colore + 1)
    for y in range(66, QUADRO):
        for x in range(W):
            campo = (x // 34 + (y - 66) // 9) % 3
            # i campi arati: i solchi orizzontali (niente tratteggio sul suolo, P5); il prato senza solchi
            solco = campo != 2 and (y - 66) % 3 == 2
            t.punto(x, y, (6, 7, 8)[campo] if solco else (7, 8, 9)[campo])
    for y in range(66, QUADRO):
        x = int(250 + (y - 66) * 2.2)
        t.rett(x, y, 3 + (y - 66) // 10, 1, 14)
    # un borgo sul colle a destra
    for k, (bx, alto) in enumerate(((400, 8), (409, 11), (418, 7), (426, 9))):
        t.rett(bx, 48 - alto, 8, alto, 12 if k % 2 else 11)
        t.rett(bx, 48 - alto - 1, 8, 1, 13)
    return t, PALETTE_COLLI, False


# --- l'araldo di Perugia ---------------------------------------------------------------------------------
def grifo(t, x, y, colore, secondo):
    """Il grifo di Perugia della tavola (8x8), nel punto (x, y)."""
    for r, riga in enumerate(ST.FIGURE["grifo"]):
        for k, v in enumerate(riga):
            if v == "#":
                t.punto(x + k, y + r, colore)
            elif v == "o":
                t.punto(x + k, y + r, secondo)


# la palette dell'araldo: quella dei fanti, col manto del cavallo e il rosso a tre toni pieni (C3) al posto dei
# verdi del prato, che qui non servono
PALETTE_ARALDO = list(PALETTE_FANTI)
PALETTE_ARALDO[8], PALETTE_ARALDO[12] = ("vermiglio comunale", 0), ("legno e cuoio", 3)
PALETTE_ARALDO[7] = ("pietra calcarea", 1)            # l'ombra portata sul lastricato (C4)
A_OMBRA, A_ROSSO_S, A_MANTO_L, A_MANTO, A_MANTO_S = 7, 8, 12, 6, 13


def araldo(momento):
    """L'araldo a cavallo, di profilo verso sinistra, al passo: il cavallo bruno col collo arcuato, la
    criniera, le gambe con ginocchio, garretto e zoccolo; la gualdrappa rossa a pieghe con l'orlo a denti
    d'oro e il grifo bianco; il cavaliere con l'elmo, la sopravveste di Perugia, il mantello corto, la lancia
    dritta col drappo del grifo al vento."""
    t = Tela(W, H)
    rosso, bianco, oro = INDICI_FANTI[("vermiglio comunale", 1)], INDICI_FANTI[("neutri", 4)], INDICI_FANTI[("oro e bronzo", 3)]
    luce_rossa = INDICI_FANTI[("vermiglio comunale", 2)]

    def zampa(punti, manto, luce):
        """Una gamba come catena di pezzi (x, y, larghezza): la luce sul bordo sinistro (L1)."""
        for (x0, y0, l0), (x1, y1, l1) in zip(punti, punti[1:]):
            for y in range(y0, y1 + 1):
                f = (y - y0) / max(1, y1 - y0)
                x, largo = round(x0 + (x1 - x0) * f), round(l0 + (l1 - l0) * f)
                t.rett(x, y, largo, 1, manto)
                t.punto(x, y, luce)
        x, y, largo = punti[-1]
        t.rett(x - 1, y + 1, largo + 2, 2, F_NERO)                       # lo zoccolo

    # le gambe lontane, in ombra; poi le vicine: l'anteriore alzata al passo, la posteriore in spinta
    zampa([(187, 82, 6), (188, 93, 3), (187, 103, 3)], A_MANTO_S, A_MANTO_S)
    zampa([(204, 82, 8), (207, 93, 4), (203, 103, 3)], A_MANTO_S, A_MANTO_S)
    poligono(t, [(177, 80), (185, 82), (177, 93), (171, 93), (171, 89)], A_MANTO)
    poligono(t, [(171, 90), (175, 92), (177, 99), (174, 101)], A_MANTO_S)
    t.rett(173, 100, 5, 2, F_NERO)
    zampa([(211, 80, 10), (216, 92, 4), (214, 103, 3)], A_MANTO, A_MANTO_L)
    # la coda che ricade
    poligono(t, [(219, 66), (225, 69), (228, 79), (227, 92), (224, 97), (224, 84), (220, 74)], A_MANTO_S)
    t.linea(222, 69, 225, 80, A_MANTO, 1)
    # il collo arcuato e il petto, la testa col muso, la guancia, l'orecchio
    poligono(t, [(190, 66), (180, 50), (172, 43), (167, 45), (168, 55), (172, 64), (174, 76), (180, 84), (192, 82)], A_MANTO)
    poligono(t, [(173, 42), (166, 42), (158, 51), (152, 57), (152, 61), (156, 63), (161, 60), (168, 57), (172, 52)], A_MANTO)
    poligono(t, [(168, 56), (172, 54), (178, 68), (178, 80), (174, 76), (172, 64)], A_MANTO_S)        # la gola in ombra
    t.linea(165, 43, 154, 56, A_MANTO_L)                                 # la luce sulla fronte e sul collo
    t.linea(168, 58, 173, 74, A_MANTO_L)
    t.rett(152, 60, 4, 2, A_MANTO_S)                                     # la bocca, la narice, l'occhio
    t.punto(153, 58, F_NERO)
    t.rett(163, 48, 2, 2, F_NERO)
    poligono(t, [(168, 43), (170, 36), (173, 43)], A_MANTO)
    for k in range(10):                                                  # la criniera a ciocche
        x, y = 173 + k * 1.7, 42 + k * 2.3
        t.rett(int(x), int(y), 4 + k % 2 * 2, 3, A_MANTO_S)
    # la testiera e la redine d'oro
    t.linea(158, 52, 160, 60, oro)
    t.linea(160, 59, 186, 62, rosso)
    # la gualdrappa: sale sulla groppa, scende a pieghe, l'orlo a denti col filo d'oro
    fondo = {}
    for x in range(179, 222):
        alto = 64 + (abs(x - 200) // 9) + (2 if x < 183 else 0) + (3 if x > 218 else 0)
        orlo = 89 + ((x - 179) % 9 > 1) + (2 <= (x - 179) % 9 <= 7) + ((x - 179) % 9 in (4, 5))
        fondo[x] = orlo
        piega = (x - 179) % 9
        t.rett(x, alto, 1, orlo - alto, rosso)
        if piega in (7, 8):
            t.rett(x, 72, 1, orlo - 72, A_ROSSO_S)                       # le pieghe
        elif piega == 1 and x < 205:
            t.rett(x, 72, 1, orlo - 72, luce_rossa)
        t.punto(x, alto, luce_rossa)
        t.rett(x, orlo, 1, 1, oro)
    t.rett(219, 70, 3, fondo[219] - 70, A_ROSSO_S)
    grifo(t, 207, 73, bianco, oro)
    # la sella
    poligono(t, [(184, 66), (184, 62), (188, 64), (201, 64), (204, 59), (206, 60), (205, 67)], A_MANTO_S)
    # il mantello corto, dietro le spalle
    poligono(t, [(199, 42), (204, 44), (210, 56), (208, 63), (203, 60), (199, 60)], A_ROSSO_S)
    # la gamba con lo stivale di maglia nella staffa
    poligono(t, [(190, 62), (199, 62), (197, 71), (192, 78), (188, 76), (189, 69)], F_FERRO)
    poligono(t, [(188, 75), (193, 77), (192, 86), (188, 86)], F_FERRO)
    poligono(t, [(184, 86), (192, 84), (193, 88), (184, 88)], F_FERRO_S)
    t.linea(189, 68, 188, 84, F_FERRO_C)
    t.rett(186, 89, 6, 1, oro)
    # la sopravveste col grifo, la cintura, lo spacco sulla coscia
    poligono(t, [(188, 43), (199, 43), (202, 47), (201, 58), (204, 68), (196, 70), (187, 67), (189, 57), (187, 48)], rosso)
    t.linea(188, 45, 189, 65, luce_rossa)
    poligono(t, [(200, 44), (202, 47), (201, 58), (204, 68), (201, 69), (199, 58)], A_ROSSO_S)
    t.rett(189, 58, 12, 1, oro)
    grifo(t, 191, 47, bianco, oro)
    # la lancia dritta e il drappo di Perugia al vento
    t.rett(184, 8, 2, 72, F_ASTA)
    t.rett(184, 8, 1, 72, A_MANTO_L)
    poligono(t, [(183, 8), (185, 2), (187, 8)], F_FERRO_C)
    for k in range(24):
        onda = int(round(1.4 * math.sin(k / 3.4)))
        alto = 15 - (max(0, k - 17))
        t.rett(186 + k, 10 + onda + (15 - alto) // 2, 1, alto, A_ROSSO_S if math.cos(k / 3.4) < -0.6 else rosso)
        t.punto(186 + k, 10 + onda + (15 - alto) // 2, luce_rossa)
    grifo(t, 193, 14, bianco, oro)
    # il braccio di maglia che la regge
    poligono(t, [(190, 44), (195, 46), (192, 55), (186, 58), (183, 55), (188, 52)], F_FERRO)
    t.linea(190, 45, 188, 52, F_FERRO_C)
    t.rett(182, 54, 5, 5, F_FERRO_S)
    t.rett(182, 54, 5, 1, F_FERRO_C)
    # l'elmo col nasale, la feritoia, il cimiero
    t.rett(191, 40, 7, 4, F_FERRO_S)
    poligono(t, [(189, 29), (192, 26), (198, 26), (201, 30), (201, 41), (190, 41)], F_FERRO)
    t.rett(199, 30, 2, 11, F_FERRO_S)
    t.rett(190, 28, 1, 6, F_FERRO_C)
    t.rett(191, 27, 5, 1, F_FERRO_C)
    t.rett(189, 33, 8, 2, F_NERO)
    t.rett(193, 35, 1, 6, oro)
    poligono(t, [(194, 26), (195, 20), (200, 19), (205, 22), (203, 25), (199, 24), (198, 26)], luce_rossa)
    contorna(t, F_NERO)
    # l'ombra portata sulla piazza (L4)
    for y in range(106, 110):
        for x in range(172, 236):
            if t.px[y][x] == 0 and (y > 106 or x > 176):
                t.punto(x, y, A_OMBRA)
    return t, PALETTE_ARALDO, False


# --- il Palazzo dei Consoli dalla piazza -----------------------------------------------------------------
PALETTE_LOGGIATO = [("neutri", 0), ("legno e cuoio", 0), ("cielo e acqua", 3), ("cielo e acqua", 4),
                    ("pietra calcarea", 1), ("pietra calcarea", 2), ("pietra calcarea", 3), ("pietra calcarea", 4),
                    ("pietra calcarea", 5), ("vermiglio comunale", 2), ("neutri", 4), ("legno e cuoio", 2),
                    ("cotto e coppi", 2), ("pietra calcarea", 0), ("oro e bronzo", 3), ("neutri", 2)]
L_CIELO, L_CIELO_C, L_OMBRA, L_PIETRA_S, L_PIETRA, L_PIETRA_M, L_PIETRA_L = 2, 3, 4, 5, 6, 7, 8
L_ROSSO, L_BIANCO, L_ASTA, L_BUIO = 9, 10, 11, 13


def loggiato(momento):
    """Piazza Grande davanti al Palazzo dei Consoli: la facciata di conci chiari coi merli guelfi, le
    bifore, il portale in cima alla scala a ventaglio, il campaniletto a vela; sopra, il drappo di Gubbio
    grande, rosso col monte a cinque cime. In basso il lastricato della piazza."""
    t = Tela(W, H, L_CIELO)
    for y in range(10, 30):
        for x in range(W):
            if (x + y) % 2 and y < 18:
                t.punto(x, y, L_CIELO_C)
            elif y >= 18:
                t.punto(x, y, L_CIELO_C)
    x0, x1, cima = 0, 330, 30
    # la facciata a conci irregolari in tre toni del calcare (F2): i giunti nel tono d'ombra, mai nel
    # nero; lo spigolo destro in ombra, lo zoccolo piu' scuro (L1); i toni medi, il chiaro resta ai
    # bordi in luce (C5)
    r = random.Random(41)
    y = cima
    while y < QUADRO - 6:
        alto = r.choice((5, 6, 6, 7))
        x = x0 - r.randint(0, 10)
        while x < x1:
            largo = r.randint(9, 16)
            tono = r.choice((L_PIETRA, L_PIETRA_M, L_PIETRA_M, L_PIETRA_M))
            t.rett(x, y, largo, alto, tono)
            t.rett(x + 1, y + 1, largo - 2, 1, min(L_PIETRA_L, tono + 1) if r.random() < 0.3 else tono)
            t.rett(x, y, largo, 1, L_PIETRA_S)
            t.rett(x, y, 1, alto, L_PIETRA_S)
            x += largo
        y += alto
    t.rett(x0, QUADRO - 14, x1 - x0, 8, L_PIETRA)                       # lo zoccolo
    t.rett(x0, QUADRO - 14, x1 - x0, 1, L_PIETRA_S)
    t.rett(x1 - 14, cima, 14, QUADRO - cima, L_PIETRA)
    t.rett(x1 - 3, cima, 3, QUADRO - cima, L_PIETRA_S)
    for k in range(x0, x1, 8):                                          # i merli guelfi, luce a sinistra
        t.rett(k, cima - 5, 5, 5, L_PIETRA_M)
        t.rett(k, cima - 5, 1, 5, L_PIETRA_L)
        t.rett(k + 4, cima - 5, 1, 5, L_PIETRA)
    t.rett(x0, cima, x1 - x0, 2, L_PIETRA)                              # l'ombra sotto i merli
    # le bifore della fila alta: la cornice di pietra con la luce sul bordo alto e sinistro, lo strombo
    # d'ombra in alto e a destra dentro il vano (F5)
    def vano(x, y, w, h, arco):
        t.rett(x, y, w, h, L_BUIO)
        t.ellisse(x + w / 2, y, w / 2, arco, L_BUIO)
        t.rett(x + w - 1, y, 1, h, L_PIETRA_S)
        for xx in range(x, x + w):
            for yy in range(int(y - arco), y + 1):
                if t.px[yy][xx] == L_BUIO and t.px[yy - 1][xx] != L_BUIO:
                    t.punto(xx, yy, L_PIETRA_S)
    for bx in range(x0 + 22, x1 - 30, 48):
        t.rett(bx - 1, cima + 7, 16, 22, L_PIETRA)
        t.rett(bx - 1, cima + 7, 16, 1, L_PIETRA_L)
        t.rett(bx - 1, cima + 7, 1, 22, L_PIETRA_L)
        t.rett(bx - 1, cima + 28, 16, 1, L_PIETRA_S)
        for lx in (bx + 1, bx + 8):
            vano(lx, cima + 12, 5, 14, 3)
        t.rett(bx + 6, cima + 10, 2, 16, L_PIETRA_L)
        t.rett(bx + 7, cima + 10, 1, 16, L_PIETRA)
    # il portale ad arco col portone di legno e il battente d'oro, e la scala a ventaglio
    px = 96
    t.rett(px - 14, cima + 40, 28, QUADRO - cima - 54, L_PIETRA)
    t.rett(px - 14, cima + 40, 1, QUADRO - cima - 54, L_PIETRA_L)
    t.ellisse(px, cima + 46, 14, 10, L_PIETRA)
    t.ellisse(px, cima + 46, 10, 7, L_BUIO)
    t.rett(px - 10, cima + 46, 20, QUADRO - cima - 60, L_BUIO)
    t.rett(px - 9, cima + 47, 18, QUADRO - cima - 61, 1)               # il portone (legno scuro)
    t.rett(px, cima + 47, 1, QUADRO - cima - 61, L_BUIO)
    t.rett(px - 3, cima + 56, 2, 2, 14)                                # i battenti d'oro
    t.rett(px + 2, cima + 56, 2, 2, 14)
    t.rett(px + 9, cima + 40, 1, QUADRO - cima - 54, L_PIETRA_S)
    for k in range(5):
        yk = QUADRO - 14 + k * 3
        t.rett(px - 18 - k * 8, yk, 36 + k * 16, 3, L_PIETRA_M)
        t.rett(px - 18 - k * 8, yk, 36 + k * 16, 1, L_PIETRA_L)        # l'alzata in luce, la pedata
        t.rett(px - 18 - k * 8, yk + 2, 36 + k * 16, 1, L_PIETRA)      # in ombra (L4, gradini)
    # il campaniletto a vela e il drappo di Gubbio sull'asta
    vx = x0 + 150
    t.rett(vx, cima - 20, 16, 16, L_PIETRA_M)
    t.trapezio(vx + 8, cima - 26, cima - 20, 2, 16, L_PIETRA_M)
    t.rett(vx, cima - 20, 1, 16, L_PIETRA_L)
    t.rett(vx + 14, cima - 20, 2, 16, L_PIETRA)
    t.rett(vx + 5, cima - 16, 6, 9, L_BUIO)
    t.ellisse(vx + 8, cima - 16, 3, 3, L_BUIO)
    t.rett(vx + 7, cima - 11, 2, 3, 14)                              # la campana
    ax = x0 + 30
    t.rett(ax, 0, 1, cima - 4, L_ASTA)
    ST.drappo(t, ax + 1, 3, ST.GUBBIO["gioco"], {("vermiglio comunale", 2): L_ROSSO, ("neutri", 4): L_BIANCO,
                                                ST.CONTORNO: 1}, 17, 11)
    # il lastricato
    # il lastricato in scorcio: lastre di due toni a file sfalsate, i giunti nel tono d'ombra (F3)
    for y in range(QUADRO - 6, H):
        fila = (y - QUADRO + 6) // 3
        for x in range(W):
            giunto = (y - QUADRO + 6) % 3 == 0 or (x + fila * 7) % 19 == 0
            t.punto(x, y, L_PIETRA_S if giunto else (L_PIETRA if ((x + fila * 7) // 19 + fila) % 3 else L_PIETRA_M))
    return t, PALETTE_LOGGIATO, False


# --- i dettagli: la pergamena a terra e il pastorale ---------------------------------------------------
PALETTE_DETTAGLIO = [("neutri", 0), ("legno e cuoio", 0), ("pietra calcarea", 1), ("pietra calcarea", 2),
                     ("pietra calcarea", 3), ("pietra calcarea", 4), ("pelle", 2), ("pelle", 1), ("legno e cuoio", 1),
                     ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("neutri", 4), ("neutri", 3),
                     ("oro e bronzo", 3), ("oro e bronzo", 2), ("legno e cuoio", 2)]
D_NERO, D_GIUNTO, D_LASTRA_S, D_LASTRA, D_LASTRA_L = 1, 2, 3, 4, 5
D_CARTA, D_CARTA_S, D_INCHIOSTRO, D_SANGUE, D_SIGILLO = 6, 7, 8, 9, 10
D_VESTE, D_VESTE_S, D_ORO, D_ORO_S, D_ASTA = 11, 12, 13, 14, 15


CENTRO_FUGA = 120                                   # il punto di fuga delle lastre, al centro dello schermo


def lastricato(t, r):
    """Le lastre della piazza viste dall'alto in scorcio: i corsi si stringono verso il fondo e i giunti vanno al
    punto di fuga. Prima erano rettangoli dritti e il pavimento sembrava un muro, con la pergamena appesa."""
    corsi, y, alto = [], 0, 9
    while y < QUADRO:
        corsi.append((y, min(QUADRO, y + alto), r.randint(0, 40)))
        y, alto = y + alto, alto + 5

    def larghezza(y):
        return 0.55 + 0.45 * y / QUADRO              # quanto e' vicina la riga: 1 davanti

    for y0, y1, sfasa in corsi:
        toni = {}
        for y in range(y0, y1):
            for x in range(W):
                u = (x - CENTRO_FUGA) / larghezza(y) + 2000 + sfasa
                lastra, dentro = int(u // 46), u % 46 * larghezza(y)      # in pixel veri
                fine = 46 * larghezza(y) - dentro
                tono = toni.setdefault(lastra, r.choice((D_LASTRA_S, D_LASTRA, D_LASTRA, D_LASTRA)))
                # lo smusso (L1, L2): in luce il bordo alto e sinistro, in ombra il basso e il destro; il giunto
                # nel tono piu' scuro della pietra, mai nel nero (F2, C4)
                if y == y0 or dentro < 2:
                    c = D_GIUNTO
                elif y == y0 + 1 or dentro < 4:
                    c = min(D_LASTRA_L, tono + 1)
                elif y == y1 - 1 or fine < 2:
                    c = max(D_LASTRA_S, tono - 1)
                else:
                    c = tono
                t.punto(x, y, c)


def veste(t, x0, verso, orlo=92):
    """Ubaldo dal ginocchio in giu', che entra da un lato: il piviale bianco a pieghe morbide con l'orlo d'oro
    ondulato, sotto il camice grigio e la punta della scarpa, l'ombra sulle lastre. x0 e' il bordo della veste in
    alto; verso 1 se la persona sta a sinistra del bordo, -1 se sta a destra. L'altro lato esce sempre dal quadro:
    prima finiva con un taglio dritto e sembrava un foglio."""
    largo = 130

    def bordo(y):
        return x0 + verso * int(10 * (y / orlo) ** 2)            # cade quasi dritta e si apre in fondo

    def dentro(k):
        return int(round(2.2 * math.sin(k / 6.5)))               # l'orlo che ondeggia sulle pieghe

    for k in range(-7, largo):                                   # l'ombra a terra
        for y in range(orlo + 9 + (k < -4), orlo + 13 - (k < -3)):
            t.punto(bordo(orlo) - verso * k, y, D_GIUNTO)
    for k in range(3, largo):                                    # il camice
        for y in range(orlo - 4, orlo + 9):
            piega = math.sin(k / 3.2)
            t.punto(bordo(orlo) - verso * k, y, D_LASTRA_S if piega < -0.6 or y == orlo + 8 else D_VESTE_S)
    for px in (12, 36):                                          # le punte delle scarpe
        for k in range(px, px + 13):
            for y in range(orlo + 5 + (k in (px, px + 12)), orlo + 11):
                t.punto(bordo(orlo) - verso * k, y, D_NERO if y == orlo + 10 or k in (px, px + 12) else D_INCHIOSTRO)
    for k in range(largo):                                       # il piviale: pieghe che nascono in alto
        fondo = orlo + dentro(k)
        for y in range(fondo + 1):
            onda = math.sin(k / 6.5 + 0.9) + 0.25 * math.sin(k / 2.9)
            piega = onda > 1.2 - 0.85 * (y / orlo) ** 0.6
            c = D_VESTE_S if piega else D_VESTE
            if k < 1 or y == fondo:
                c = D_NERO
            elif k < 4 or fondo - 5 <= y <= fondo - 3:
                c = D_ORO
            elif k == 4 or y == fondo - 2:
                c = D_ORO_S
            t.punto(bordo(y) - verso * k, y, c)


def pergamena_a_terra(momento):
    """La pergamena di Monaldo gettata sulle lastre ai piedi di Ubaldo: arrotolata a meta', le righe
    d'inchiostro, il sigillo rosso e le macchie di sangue."""
    t = Tela(W, H)
    lastricato(t, random.Random(2))
    cx, cy = 120, 64
    for k in range(60):                                   # l'ombra portata sulle lastre, in basso a destra (L4)
        t.rett(cx - 38 + k, cy - 9 + k // 3, 1, 22, D_GIUNTO)
    t.rett(cx + 24, cy + 8, 3, 24, D_GIUNTO)              # e quella del rotolo
    t.rett(178, 2, 4, 80, D_GIUNTO)                        # e quella dell'asta
    for k in range(60):
        y = cy - 12 + k // 3
        t.rett(cx - 40 + k, y, 1, 22, D_CARTA)
    for k in range(60):                                   # la carta arrotolata prende la luce in alto
        t.punto(cx - 40 + k, cy - 12 + k // 3, D_LASTRA_L if k % 7 else D_CARTA)
        t.rett(cx - 40 + k, cy + 8 + k // 3, 1, 2, D_CARTA_S)
    for k in range(4):
        t.linea(cx - 32, cy - 4 + k * 4, cx + 10, cy + 10 + k * 4, D_INCHIOSTRO)
    # Il rotolo visto di fianco, non di testa: un cilindro di carta lungo il bordo destro col lembo che si
    # avvolge, la luce sul dorso. Cioti (5 nov 2026) vedeva "una specie di bersaglio per terra": la testa del
    # rotolo ad anelli concentrici col sigillo tondo rosso accanto si leggeva come un bersaglio.
    t.rett(cx + 17, cy + 5, 6, 26, D_CARTA)
    t.rett(cx + 17, cy + 5, 1, 26, D_LASTRA_L)             # la luce sul dorso del rotolo
    t.rett(cx + 21, cy + 5, 2, 26, D_CARTA_S)              # e l'ombra dall'altra parte
    t.rett(cx + 17, cy + 5, 6, 1, D_CARTA_S)
    t.rett(cx + 17, cy + 30, 6, 1, D_CARTA_S)
    # il sigillo pendente: la ceralacca a goccia appesa a due nastri, non un disco
    t.rett(cx - 8, cy + 14, 2, 7, D_SIGILLO)
    t.rett(cx - 4, cy + 15, 2, 6, D_SANGUE)
    t.trapezio(cx - 5, cy + 21, cy + 27, 6, 3, D_SIGILLO)
    t.punto(cx - 6, cy + 22, D_CARTA)
    # il sangue: una macchia che intride il bordo in basso e due gocce (le strisciate sembravano cancellature)
    for y, a, b in ((-1, 5, 9), (0, 3, 12), (1, 1, 14), (2, 2, 15), (3, 0, 13), (4, 3, 16), (5, 5, 14), (6, 8, 12)):
        for x in range(a, b):
            if t.px[cy + 5 + y][cx - 38 + x] in (D_CARTA, D_CARTA_S, D_INCHIOSTRO):
                t.punto(cx - 38 + x, cy + 5 + y, D_SANGUE)
    t.rett(cx - 19, cy + 4, 3, 2, D_SANGUE)
    t.rett(cx - 14, cy, 2, 1, D_SANGUE)
    veste(t, 190, -1)
    t.rett(176, 0, 4, 80, D_ASTA)
    t.rett(175, 78, 6, 6, D_ORO)
    return t, PALETTE_DETTAGLIO, False


def pastorale(momento, colpito=True):
    """Il colpo del pastorale: la punta di ferro e d'oro piantata sulla lastra, le crepe che si aprono,
    la polvere; a sinistra l'orlo della veste. Prima del colpo il pastorale e' alzato e la lastra intera."""
    t = Tela(W, H)
    lastricato(t, random.Random(9))
    px, suolo = 130, 92 if colpito else 72
    if not colpito:
        t.ellisse(px + 3, 93, 6, 2, D_GIUNTO)              # la sua ombra sulla lastra
    t.rett(px - 3, 0, 7, suolo - 6, D_ASTA)
    t.rett(px + 2, 0, 2, suolo - 6, D_INCHIOSTRO)
    t.rett(px - 4, suolo - 26, 9, 4, D_ORO)
    t.rett(px - 4, suolo - 24, 9, 1, D_ORO_S)
    t.trapezio(px + 0.5, suolo - 8, suolo, 7, 3, D_ORO)
    if not colpito:
        veste(t, 56, 1)
        return t, PALETTE_DETTAGLIO, False
    r = random.Random(3)
    for angolo in (200, 230, 260, 290, 320, 340, 10):
        a = math.radians(angolo)
        x, y = px, suolo
        for k in range(r.randint(18, 30)):
            x += math.cos(a) * 1.5 + r.uniform(-0.6, 0.6)
            y -= math.sin(a) * 0.6
            t.punto(x, y, D_NERO)
    for _ in range(40):
        a = r.uniform(0, math.pi)
        d = r.uniform(10, 26)
        t.punto(px + math.cos(a) * d * 1.6, suolo - math.sin(a) * d * 0.5 - 4, D_LASTRA_L)
    veste(t, 56, 1)
    return t, PALETTE_DETTAGLIO, False


def pastorale_alzato(momento):
    return pastorale(momento, colpito=False)


PITTORI = {"fanti_lontani": fanti_lontani, "fanti_medi": fanti_medi, "fanti_vicini": fanti_vicini, "colli": colli,
           "araldo": araldo, "loggiato": loggiato, "pergamena_a_terra": pergamena_a_terra, "pastorale": pastorale,
           "pastorale_alzato": pastorale_alzato}
