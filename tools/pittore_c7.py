"""I piani di C7, le presentazioni dei luoghi: due cartoline brevi, solo al primo ingresso.

C7S, Gli Stradoni del Monte (A1-07): il fianco del Monte Ingino nel pomeriggio che si fa sera (il cielo
di C4, gia' in ROM), i nove stradoni di ghiaia a zigzag, le tre cappellette al 3o, 6o e 7o tornante, la
Basilica col campanile in cima, i tre piccolissimi all'imbocco del primo stradone (in fila verso
destra: Ubaldo davanti, poi Giorgio, poi Antonio), davanti le fronde dei lecci; poi il primo piano di
una cappelletta col lumino acceso e sotto la valle coi tetti di Gubbio.

C7B, La gola del Bottaccione (B-01): una lama di cielo, la parete lontana cupa, la parete vicina a strati
inclinati di Scaglia rosata e grigia con, una volta sola, la riga scura sottile e l'argilla chiara sopra,
il condotto di pietra sugli archetti, il Camignano coi massi; poi il primo piano della parete.

Di giorno, senza luci accese. Dal mockup approvato (cutscene/v2, CUTM, aggiornato la mattina del 4 nov
con la regola dell'ordine).

Un pittore riceve il momento e ritorna (tela, palette, notte), come in tools/pittore_panorami.py.
"""
import math
import random

from genera_battaglia import Tela
from pennelli import chioma, contorna, poligono

W, H = 512, 256
QUADRO = 112
SW = 240                           # lo schermo: i primi piani fermi si vedono da x=0 a 240

# ======================================================================================================
# C7S · Gli Stradoni del Monte
# ======================================================================================================
PALETTE_STRADONI = [("neutri", 0), ("neutri", 0), ("verde dei monti", 0), ("verde dei monti", 1),
                    ("verde dei monti", 2), ("verde dei monti", 3), ("pietra calcarea", 2), ("pietra calcarea", 4),
                    ("pietra calcarea", 5), ("cotto e coppi", 2), ("cotto e coppi", 3), ("legno e cuoio", 1),
                    ("neutri", 4), ("oro e bronzo", 3), ("vermiglio comunale", 2), ("cielo e acqua", 2)]
ST_C, ST_V0, ST_V1, ST_V2, ST_V3, ST_P2, ST_GHIAIA, ST_GHIAIA_L = 1, 2, 3, 4, 5, 6, 7, 8
ST_COTTO_S, ST_COTTO, ST_LEGNO, ST_BIANCO, ST_ORO, ST_ROSSO, ST_AZZURRO = 9, 10, 11, 12, 13, 14, 15
# il primo piano della cappelletta: la ghiaia nel tono medio della pietra, come gli stradoni della mappa
# (tools/pittore_citta.py, area monte_ingino: fondo pietra 3, sassolini pietra 4, ombre pietra 2; C5)
PALETTE_CAPPELLA = PALETTE_STRADONI[:8] + [("pietra calcarea", 3)] + PALETTE_STRADONI[9:]
ST_GHIAIA_M = 8
CAPPELLE = {3: "Sant'Ubaldo", 6: "San Giorgio", 7: "Sant'Antonio"}


def fronda(t, masse, scuro, luce, seme):
    """Le fronde in primo piano, in ombra: una massa sola attaccata al bordo del quadro, con l'orlo a foglie e
    qualche foglia in luce. masse: [(x, y, raggio x, raggio y)]. Prima erano ovali sparsi col contorno nero e
    sembravano sassi."""
    r = random.Random(seme)
    for cx, cy, rx, ry in masse:
        for y in range(max(0, cy - ry - 2), min(QUADRO, cy + ry + 3)):
            for x in range(max(0, cx - rx - 2), min(W, cx + rx + 3)):
                a = math.atan2((y - cy) / ry, (x - cx) / rx)
                orlo = 0.88 + 0.12 * math.sin(a * 9 + cx) + 0.06 * math.sin(a * 23 + cy)
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < orlo * orlo:
                    t.punto(x, y, scuro)
        for _ in range(rx * ry // 5):                             # le foglie: sull'orlo in ombra, dentro in luce
            a, d = r.uniform(0, 2 * math.pi), r.uniform(0.2, 1)
            x, y = int(cx + rx * d * math.cos(a)), int(cy + ry * d * math.sin(a))
            if 0 <= x < W - 3 and 0 <= y < QUADRO - 1:
                for k in range(3):
                    t.punto(x + k, y + (k == 1) * r.choice((-1, 1)), scuro if d > 0.8 else luce)


def tornanti():
    """I nove stradoni a zigzag sul fianco del monte, dal basso: [(x0, y0, x1, y1)], tornante a ogni
    capo. Salgono verso destra e restringono: in cima la Basilica."""
    out = []
    y = 106
    for k in range(9):
        sx = 40 + k * 17
        dx = sx + 96
        a, b = (sx, dx) if k % 2 == 0 else (dx, sx + 17)
        out.append((a, y, b, y - 10))
        y -= 10
    return out


def c7_monte(m):
    t = Tela(W, H)
    def cresta(x):
        return int(2 + 0.0016 * (x - 300) ** 2 + 2 * math.sin(x / 9.0))
    def in_luce(x, y):
        return x < 300 + y * 1.6 + 5 * math.sin(y / 6.0)        # il costolone: a destra il fianco in ombra
    for x in range(W):                                                            # il fianco del monte
        top = cresta(x)
        for y in range(max(0, top), QUADRO):
            t.punto(x, y, ST_V1 if in_luce(x, y) else ST_V0)
        if top >= 0 and x < 300:
            t.punto(x, top, ST_V3)
    r = random.Random(17)
    for _ in range(300):                                     # il bosco: chiome di tre toni (L1, L2, L4)
        cx, cy = r.randrange(W), r.randrange(4, QUADRO + 3)
        if cy > cresta(cx) + 3:
            rx, ry = r.choice((3, 3, 4)), r.choice((2, 3))
            if in_luce(cx, cy):
                chioma(t, cx, cy, rx, ry, ST_V3, ST_V2, ST_V0)
            else:
                chioma(t, cx, cy, rx, ry, ST_V2, ST_V1, ST_V0)
    gir = tornanti()
    for k, (x0, y0, x1, y1) in enumerate(gir):                                    # gli stradoni di ghiaia
        n = abs(x1 - x0)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * i / n
            if y < cresta(int(x)) + 4:
                continue                                                  # niente strade nel cielo
            t.rett(x, y - 1, 1, 3, ST_GHIAIA)
            t.punto(x, y - 1, ST_GHIAIA_L)
            t.punto(x, y + 2, ST_V0)
        if k + 1 < len(gir):                                                      # il tornante: la strada
            xn = gir[k + 1][0]                                                    # prosegue fino al capo dopo
            for x in range(min(x1, xn), max(x1, xn) + 1):
                if y1 > cresta(x) + 4:
                    t.rett(x, y1 - 1, 1, 3, ST_GHIAIA)
                    t.punto(x, y1 - 1, ST_GHIAIA_L)
                    t.punto(x, y1 + 2, ST_V0)
            if y1 > cresta(xn) + 4:
                t.ellisse(xn, y1 + 0.5, 3, 2.5, ST_GHIAIA)
        if k + 1 in CAPPELLE:                                                     # la cappelletta
            cx, cy = int(x1) + (6 if x1 > x0 else -8), int(y1) - 1
            while cy < cresta(cx - 4) + 5:                                # mai fuori dal monte, sul cielo
                cx += 1
            t.rett(cx + 4, cy - 5, 2, 6, ST_V0)                           # l'ombra portata a destra (L4)
            t.rett(cx - 3, cy - 7, 7, 7, ST_BIANCO)
            t.rett(cx + 2, cy - 7, 2, 7, ST_P2)
            poligono(t, [(cx - 4, cy - 7), (cx, cy - 10), (cx + 5, cy - 7)], ST_COTTO)
            t.rett(cx - 1, cy - 5, 2, 4, ST_C)
            t.punto(cx, cy - 3, ST_ORO)
    # la Basilica in cima, col campanile, sopra l'ultimo stradone
    bx, by = 222, 22
    t.rett(bx + 36, by - 12, 5, 13, ST_V0)                                # l'ombra portata a destra (L4)
    t.rett(bx, by - 9, 30, 10, ST_BIANCO)
    t.rett(bx + 24, by - 9, 6, 10, ST_P2)
    poligono(t, [(bx - 1, by - 9), (bx + 15, by - 15), (bx + 31, by - 9)], ST_COTTO)
    t.rett(bx + 30, by - 16, 6, 17, ST_BIANCO)
    t.rett(bx + 34, by - 16, 2, 17, ST_P2)
    poligono(t, [(bx + 29, by - 16), (bx + 33, by - 21), (bx + 37, by - 16)], ST_COTTO)
    t.rett(bx + 32, by - 13, 2, 3, ST_C)
    for k in range(4):
        t.rett(bx + 3 + k * 6, by - 5, 3, 4, ST_C)
    # i tre all'imbocco del primo stradone, piccoli: la mitra bianca, i capelli biondi, il saio
    # vanno a destra: Ubaldo davanti, poi Giorgio, poi Antonio (la regola di Cioti, 4 nov)
    # col contorno: stanno sul filo del monte, contro il cielo giallo
    for i, (corpo, testa, segno) in enumerate(((ST_BIANCO, ST_BIANCO, ST_ORO), (ST_BIANCO, ST_ORO, ST_ROSSO),
                                               (ST_LEGNO, ST_LEGNO, ST_BIANCO))):
        x = 59 - i * 7
        figura = {(x + a, y): corpo for a in range(3) for y in range(99, 106)}
        figura.update({(x + a, y): testa for a in range(3) for y in (96, 97, 98)})
        figura[(x + 2, 98)] = ST_GHIAIA_L                                          # il viso, verso destra
        if i == 0:                                                                # la mitra a punta, lo stolone
            figura.update({(x + 1, 94): testa, (x, 95): testa, (x + 1, 95): segno, (x + 2, 95): testa,
                           (x + 2, 97): ST_GHIAIA_L, (x + 1, 100): segno, (x + 1, 101): segno, (x + 1, 102): segno})
        elif i == 1:                                                              # la croce rossa
            figura.update({(x + 1, y): segno for y in (100, 101, 102)})
        else:                                                                     # la barba
            figura.update({(x + 2, 99): segno, (x + 2, 100): segno})
        figura.update({(x - 1, y): corpo for y in range(101, 106)})              # la veste piu' larga della testa
        if i == 0:                                                                # il pastorale davanti
            figura.update({(x + 4, y): ST_LEGNO for y in range(97, 106)})
            figura.update({(x + 4, 96): ST_ORO, (x + 5, 96): ST_ORO})
        for (u, v) in figura:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (u + a, v + b) not in figura:
                    t.punto(u + a, v + b, ST_C)
        for (u, v), c in figura.items():
            t.punto(u, v, c)
    return t, PALETTE_STRADONI, False


def c7_fronde(m):
    """Davanti, agli angoli, le fronde dei lecci in ombra: incorniciano e danno la profondita'."""
    t = Tela(W, H)
    fronda(t, [(-4, -2, 34, 20), (22, -4, 26, 13), (252, 116, 44, 20), (226, 118, 26, 13), (330, -2, 40, 18),
               (505, 114, 40, 20)], ST_V0, ST_V1, 4)
    return t, PALETTE_STRADONI, False


def c7_cappella(m):
    """Il primo piano di una cappelletta al tornante, nella stessa luce della sera dell'inquadratura prima (il
    cielo e' il piano dietro): i colli lontani a strati, i tetti di Gubbio a valle con le torri, il muretto a
    secco, la ghiaia che gira, la nicchia col lumino acceso."""
    t = Tela(W, H)
    for x in range(W):                                                            # i colli, sempre piu' vicini
        for (y0, ampio, passo, fase), c in (((53, 3, 37.0, 0.6), ST_V2), ((57, 3, 23.0, 2.2), ST_V1),
                                            ((61, 2, 15.0, 4.0), ST_V0)):
            top = int(y0 - ampio * math.sin(x / passo + fase))
            t.rett(x, top, 1, QUADRO - top, c)
    r = random.Random(5)
    for _ in range(26):                                                           # i boschi sui colli
        x = r.randrange(0, 240)
        chioma(t, x, r.randrange(58, 64), 3, 2, ST_V2, ST_V1, ST_V0)
    for fila, (base, passo) in enumerate(((60, 11), (66, 13))):                    # le case giu' a valle
        x = 2 + fila * 5
        while x < 146:
            largo, alto = r.randint(8, 12), r.randint(5, 8)
            muro = r.choice((ST_GHIAIA, ST_GHIAIA_M, ST_GHIAIA_M))
            torre = r.random() < 0.16
            if torre:
                largo, alto = 6, 14
            t.rett(x, base - alto, largo, alto, muro)
            t.rett(x + largo - 2, base - alto, 2, alto, ST_P2)                      # il fianco in ombra (L1)
            t.rett(x - 1, base - alto - 3, largo + 2, 3, ST_COTTO)                  # il tetto: colmo, falda, gronda
            t.rett(x, base - alto - 4, largo, 1, ST_COTTO)
            t.rett(x + largo - 1, base - alto - 3, 2, 3, ST_COTTO_S)
            t.rett(x - 1, base - alto, largo + 2, 1, ST_COTTO_S)
            for k in range(2, largo - 3, 4):
                t.rett(x + k, base - alto + 2, 2, 2, ST_ORO if r.random() < 0.25 else ST_V0)
            x += largo + r.choice((0, 1, 1, passo // 2))
    poligono(t, [(0, 112), (0, 80), (60, 72), (140, 70), (240, 78), (240, 112)], ST_GHIAIA_M)
    def muretto(da, a):                                                         # il muretto a secco
        for x in range(da, a, 7):
            y = 64 + x // 40
            t.rett(x, y, 6, 4, ST_P2)
            t.rett(x, y, 5, 1, ST_GHIAIA)                                           # la luce sopra (L1)
            t.rett(x + 6, y, 1, 4, ST_V0)
            t.rett(x, y + 4, 7, 1, ST_P2)                                             # l'ombra sulla ghiaia

    muretto(0, 140)
    cx = 150
    # l'ombra portata della cappella e dei cipressi, verso destra sulla ghiaia (L4)
    poligono(t, [(cx + 40, 72), (cx + 62, 72), (cx + 70, 78), (cx + 40, 78)], ST_P2)
    # la ghiaia: sassolini di 2 px con la luce sopra e l'ombra sotto (niente pixel orfani, P3); piu'
    # radi e piu' piccoli lontano, piu' grossi davanti
    # l'erba che invade la ghiaia lungo il bordo in alto, a ciuffi di 2 px, come sugli stradoni della mappa
    for x in range(0, 240, 2):
        for y in range(68, 82):
            if t.px[y][x] == ST_GHIAIA_M and t.px[y - 1][x] != ST_GHIAIA_M:
                n = 1 + (x * 7 % 5 < 2) + (x * 13 % 7 < 2)
                t.rett(x, y, 2, n, ST_V2 if (x // 2) % 3 else ST_V1)
                break
    for _ in range(260):
        x, y = r.randrange(240), r.randrange(73, 112)
        if t.px[y][x] == ST_GHIAIA_M and t.px[y + 1][x] == ST_GHIAIA_M:
            largo = 2 if y < 95 else 3
            t.rett(x, y, largo, 1, ST_GHIAIA)
            t.rett(x, y + 1, largo, 1, ST_P2)
    # la cappella intonacata: il fronte in luce, il fianco destro in ombra, lo zoccolo piu' scuro, la
    # nicchia incassata con lo strombo, il tetto a coppi; il bordo e' il tono scuro del materiale, non
    # il nero (P2)
    t.rett(cx, 26, 40, 48, ST_BIANCO)
    t.rett(cx + 32, 26, 8, 48, ST_P2)
    t.rett(cx + 31, 26, 1, 48, ST_GHIAIA)
    t.rett(cx, 70, 32, 4, ST_P2)                                                  # lo zoccolo
    t.rett(cx, 70, 32, 1, ST_GHIAIA)
    t.rett(cx + 32, 70, 8, 4, ST_V0)
    poligono(t, [(cx - 4, 27), (cx + 20, 12), (cx + 44, 27)], ST_COTTO)
    poligono(t, [(cx + 20, 12), (cx + 44, 27), (cx + 36, 27)], ST_COTTO_S)
    for k in range(-2, 46, 3):                                                    # i coppi (F1)
        for yy in range(13, 28):
            if t.px[yy][cx + k] == ST_COTTO and (yy // 2) % 2 == 0:
                t.punto(cx + k, yy, ST_COTTO_S)
    t.rett(cx - 4, 27, 48, 1, ST_COTTO_S)                                         # la gronda
    t.rett(cx, 28, 32, 1, ST_GHIAIA)                                              # e la sua ombra
    t.rett(cx + 8, 38, 16, 24, ST_C)
    t.ellisse(cx + 16, 38, 8, 6, ST_C)
    t.rett(cx + 23, 38, 1, 24, ST_P2)                                             # lo strombo, a destra
    t.rett(cx + 7, 62, 18, 2, ST_GHIAIA)                                          # e il davanzale
    t.ellisse(cx + 16, 50, 6, 7, ST_LEGNO)                                        # il chiarore del lumino
    t.ellisse(cx + 16, 50, 4, 5, ST_COTTO_S)
    t.rett(cx + 14, 50, 4, 12, ST_ORO)                                            # il lumino
    t.rett(cx + 15, 47, 2, 3, ST_BIANCO)
    t.rett(cx + 19, 4, 2, 9, ST_C)                                                # la croce sul colmo
    t.rett(cx + 17, 6, 6, 2, ST_C)
    for i in range(3):                                                            # i cipressi dietro
        x = 206 + i * 12
        for yy in range(30):
            w = max(1, int(4 * math.sin(math.pi * (yy + 2) / 32)))
            t.rett(x - w, 44 + yy, 2 * w, 1, ST_V0)
            if w > 2:
                t.rett(x - w + 1, 44 + yy, 1, 1, ST_V2)                           # la luce a sinistra
        t.rett(x + 2, 72, 6, 2, ST_P2)                                            # l'ombra a terra
    muretto(196, 240)                                                             # davanti ai cipressi
    return t, PALETTE_CAPPELLA, False


# ======================================================================================================
# C7B · La gola del Bottaccione
# ======================================================================================================
PALETTE_GOLA = [("neutri", 0), ("neutri", 0), ("cielo e acqua", 1), ("cielo e acqua", 2), ("pietra calcarea", 1),
                ("pietra calcarea", 2), ("pietra calcarea", 3), ("cotto e coppi", 1), ("cotto e coppi", 2),
                ("cotto e coppi", 3), ("legno e cuoio", 0), ("verde dei monti", 0), ("verde dei monti", 1),
                ("cielo e acqua", 0), ("cielo e acqua", 1), ("pietra calcarea", 4)]
G_C, G_CIELO_S, G_CIELO, G_P1, G_P2, G_P3 = 1, 2, 3, 4, 5, 6
G_ROSA_S, G_ROSA, G_ROSA_C, G_NERA, G_V0, G_V1, G_ACQUA, G_ACQUA_C, G_P4 = 7, 8, 9, 10, 11, 12, 13, 14, 15


def strati(x, y, pendenza=0.18, scala=1.0):
    """Gli strati della Scaglia, inclinati e di spessore vario: rosati e grigi; la striscia nera,
    sottile, una volta sola."""
    s = (y + x * pendenza) / scala
    onda = 1.6 * math.sin(s / 7.0) + 0.8 * math.sin(s / 2.3)
    v = s + onda
    if 58 <= s < 59.6:
        return G_NERA
    if 59.6 <= s < 60.4:
        return G_P4                                                  # l'argilla chiara sopra la riga
    k = int(v // 3.4)
    base = (G_ROSA_S, G_P2, G_ROSA, G_P1, G_ROSA_S, G_ROSA_C, G_P2)[k % 7]
    # ogni strato e' un solido (L2): il ciglio in alto prende la luce, il sottosquadro in basso l'ombra
    f = v / 3.4 - k
    if f < 0.22:
        return LUCE_STRATO.get(base, base)
    if f > 0.8:
        return OMBRA_STRATO.get(base, base)
    return base


LUCE_STRATO = {G_ROSA_S: G_ROSA, G_ROSA: G_ROSA_C, G_P1: G_P2, G_P2: G_P3}
OMBRA_STRATO = {G_ROSA_C: G_ROSA, G_ROSA: G_ROSA_S, G_P2: G_P1, G_P3: G_P2}


def c7_gola_fondo(m):
    """Il fondo: una lama di cielo in alto e la parete lontana, cupa, che sale fuori dal quadro."""
    t = Tela(W, H, G_CIELO_S)
    for y in range(QUADRO):
        for x in range(W):
            if y > 6 or (y > 3 and (x + y) % 2):
                t.punto(x, y, G_CIELO)
    for x in range(W):
        top = 10 + int(6 * math.sin(x / 23.0) + 3 * math.sin(x / 7.0))
        for y in range(top, QUADRO):
            t.punto(x, y, G_P1 if int((y + x * 0.18) // 5) % 5 else G_ROSA_S)
    return t, PALETTE_GOLA, False


def c7_gola_parete(m):
    """La parete vicina, ripida, a strati con la striscia nera; a mezza costa il condotto, il canale
    di pietra sugli archetti che porta l'acqua a Gubbio."""
    t = Tela(W, H)
    utile = 336                     # 8 s a 12 px/s per 3/4: oltre x=312 il piano non si vede mai
    for x in range(utile):
        top = 16 + int(10 * math.sin(x / 41.0) + 4 * math.sin(x / 13.0 + 1))
        bot = 92 + int(3 * math.sin(x / 17.0))
        for y in range(top, bot):
            t.punto(x, y, strati(x, y))
        t.punto(x, top, G_P4)
    for x in range(0, utile, 14):                    # il condotto sugli archetti, come un solido (L1-L4)
        for k in range(1, 6):                                 # l'ombra portata sulla roccia, sotto a destra
            t.rett(x + 4, 74 + k, 10, 1, G_P1) if k < 3 else None
        t.rett(x, 70, 14, 4, G_P3)
        t.rett(x, 70, 14, 1, G_P4)
        t.rett(x + 13, 70, 1, 4, G_P2)
        t.rett(x, 74, 14, 1, G_P1)                            # la cornice d'ombra, non il nero (C4)
        t.rett(x + 1, 75, 3, 10, G_P2)                        # il pilastrino: luce a sinistra
        t.rett(x + 1, 75, 1, 10, G_P3)
        t.rett(x + 3, 75, 1, 10, G_P1)
        for dx in range(4, 14):                               # l'intradosso dell'archetto
            dy = int(3 * (1 - ((dx - 9) / 5.0) ** 2) ** 0.5)
            t.rett(x + dx, 75, 1, 3 - dy + 1, G_P2)
            t.punto(x + dx, 75 + 3 - dy + 1, G_P1)
    r = random.Random(8)
    for _ in range(30):                                                           # ciuffi aggrappati
        cx, cy = r.randrange(utile), r.randrange(24, 88)
        if t.px[cy][cx] and not 64 <= cy <= 88:                # mai sul condotto: li' si guarda l'acqua
            chioma(t, cx, cy, 3, 2, G_V1, G_V1 if r.random() < 0.5 else G_V0, G_V0)
    return t, PALETTE_GOLA, False


def c7_gola_torrente(m):
    """Il Camignano sul fondo, coi massi; davanti, agli angoli, edera e rovi in ombra."""
    t = Tela(W, H)
    for x in range(W):
        for y in range(94 + int(2 * math.sin(x / 17.0)), QUADRO):
            t.punto(x, y, G_ACQUA if (x // 6 + y * 2) % 7 else G_ACQUA_C)
    r = random.Random(9)
    for _ in range(18):
        cx = r.randrange(W)
        cy = 100 + r.randint(0, 8)
        chioma(t, cx, cy, r.randint(4, 8), r.randint(2, 3), G_P3, G_P2, G_P1)     # i massi (L2, L4)
    contorna(t, G_C)
    fronda(t, [(-4, -3, 32, 18), (20, -5, 24, 12), (302, -3, 40, 17), (276, -5, 24, 11)], G_V0, G_V1, 9)
    return t, PALETTE_GOLA, False


def c7_striscia(m):
    """Il primo piano della parete: gli strati rosati e grigi, la riga scura e l'argilla chiara sopra,
    le crepe, i licheni."""
    t = Tela(W, H)
    for y in range(QUADRO):
        for x in range(SW):
            t.punto(x, y, strati(x * 0.5, y * 0.5 + 20, 0.22))
    r = random.Random(3)
    for _ in range(260):                     # la grana della pietra: scaglie di 2-3 px lungo lo strato (P3)
        x, y = r.randrange(SW), r.randrange(QUADRO)
        c = t.px[y][x]
        if c not in (G_NERA, G_P4):
            g = OMBRA_STRATO.get(c, c) if r.random() < 0.6 else LUCE_STRATO.get(c, c)
            for k in range(r.choice((2, 3))):
                t.punto(x + k, y - k // 2 if r.random() < 0.3 else y, g)
    for _ in range(6):                                                            # le crepe
        x, y = r.randrange(SW), r.randrange(QUADRO)
        for k in range(14):
            t.punto(x, y, G_C)
            x += r.choice((0, 1))
            y += 1
    for _ in range(7):                                                            # i licheni
        chioma(t, r.randrange(SW), r.randrange(QUADRO), 4, 2, G_V1, G_V1, G_V0)
    return t, PALETTE_GOLA, False


PITTORI = {"c7_monte": c7_monte, "c7_fronde": c7_fronde, "c7_cappella": c7_cappella,
           "c7_gola_fondo": c7_gola_fondo, "c7_gola_parete": c7_gola_parete,
           "c7_gola_torrente": c7_gola_torrente, "c7_striscia": c7_striscia}
