#!/usr/bin/env python3
"""Le sagome della battaglia (pezzo SAG): i tre protagonisti e i nemici ridisegnati con volume e pose vere.

Le figure di prima (tools/genera_battaglia.py, prima di SAG) erano forme piatte con due pose: ferma e in
azione. Qui ogni figura nasce da uno scheletro (la Guida di stile, scelta 11: testa, collo, bacino, mani,
piedi) messo in posa, e da parti piene (veste, braccia, testa, arma) disegnate sopra lo scheletro. Poi tre
passate, sempre le stesse per tutti:

1. l'ombreggiatura: ogni parte ha tre toni della sua rampa (luce, base, ombra); la luce viene da sinistra
   (Guida, scelta 4): il bordo sinistro e quello in alto di ogni parte prendono la luce, i due pixel del
   bordo destro e l'ultima riga l'ombra;
2. la separazione: dove una parte sta sopra un'altra, la parte di sotto si scurisce lungo il confine (si
   legge il braccio davanti alla veste anche senza una linea nera);
3. il contorno quasi nero intorno alla sagoma (Guida, scelta 5).

Le pose, in quest'ordine in ogni figura (POSE): riposo e respiro (il ciclo di attesa, 2 x 30 vblank come
pose.json), anticipazione, colpo, colpito, potere (le braccia levate: abilita' e oggetti), caduto, passo e
slancio (la corsa verso il nemico e ritorno).

Ogni figura ha la sua palette di 16 colori (16 palette di sprite sul GBA: ne bastano 10), tutti dalla
Guida di stile. I disegni non usano foto ne' derivati: solo forme e la palette.

    python tools/sagome_battaglia.py tavola.png     # la tavola di controllo (serve Pillow)
"""
import math
import os
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "stile"))

POSE = ("riposo", "respiro", "anticipa", "colpo", "colpito", "potere", "caduto", "passo", "slancio")
POSA = {nome: i for i, nome in enumerate(POSE)}

TRASPARENTE, CONTORNO = 0, 1


# --- i materiali: tre toni (ombra, base, luce) da una rampa della Guida -------------------------------
class Materiale:
    def __init__(self, nome, ombra, base, luce):
        self.nome = nome
        self.toni = (ombra, base, luce)       # riferimenti (rampa, tono) della Guida


def palette_di(materiali, extra=()):
    """La palette di una figura: 0 trasparente, 1 contorno, poi i tre toni di ogni materiale, poi i
    colori singoli (emblemi). Un colore gia' presente si riusa (il quasi nero e' il contorno). Torna
    (lista dei riferimenti, {materiale: (i_ombra, i_base, i_luce)}, {singolo: indice})."""
    pal = [("neutri", 0), ("neutri", 0)]

    def posto(rif):
        if rif == ("neutri", 0):
            return CONTORNO
        if rif in pal[2:]:
            return pal.index(rif, 2)
        pal.append(rif)
        return len(pal) - 1

    indici = {m.nome: tuple(posto(r) for r in m.toni) for m in materiali}
    singoli = {nome: posto(rif) for nome, rif in extra}
    if len(pal) > 16:
        raise ValueError(f"palette di {len(pal)} colori: al massimo 16")
    pal += [("neutri", 0)] * (16 - len(pal))
    return pal, indici, singoli


# --- la tela a parti ---------------------------------------------------------------------------------
class Figura:
    """Una tela dove ogni pixel ricorda la parte che l'ha dipinto (per ombreggiare e separare) e, alla
    fine, l'indice di palette."""

    def __init__(self, lato, palette, indici, singoli, k=1):
        """k: la scala (1 in battaglia; 2 o 3 per le cutscene). Le coordinate dei disegni restano quelle
        dello sprite 32x32: la tela le moltiplica per k e riempie i pixel alla sua misura, cosi' le
        forme si ridisegnano piu' grandi (niente pixel ingranditi) e il contorno resta di un pixel."""
        self.k = k
        lato = int(lato * k)
        self.w = self.h = lato
        self.parte = [[None] * lato for _ in range(lato)]
        self.materiale = {}
        self.ordine = []
        self.palette, self.indici, self.singoli = palette, indici, singoli
        self.dettagli = []          # (x, y, indice) dipinti dopo l'ombreggiatura
        self.corrente = None
        self.profondi = False       # True: un dettaglio non passa sopra le parti dipinte dopo di lui
        self.inclina = 0            # gradi in piu' alle aste: chi viene colpito sbilancia l'arma all'indietro

    # le parti
    def parte_nuova(self, nome, materiale):
        nome = f"{nome}#{len(self.ordine)}"
        self.ordine.append(nome)
        self.materiale[nome] = materiale
        self.corrente = nome
        return self

    def _fine(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.parte[y][x] = self.corrente

    def punto(self, x, y):
        """Un pixel dello sprite 32x32: a scala k, un quadrato di k pixel."""
        k = self.k
        x, y = int(math.floor(x)), int(math.floor(y))
        for yy in range(y * k, y * k + k):
            for xx in range(x * k, x * k + k):
                self._fine(xx, yy)

    def rett(self, x0, y0, w, h):
        k = self.k
        for y in range(int(round(y0 * k)), int(round((y0 + h) * k))):
            for x in range(int(round(x0 * k)), int(round((x0 + w) * k))):
                self._fine(x, y)

    def ellisse(self, cx, cy, rx, ry):
        k = self.k
        cx, cy, rx, ry = cx * k, cy * k, rx * k, ry * k
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                    self._fine(x, y)

    def poligono(self, punti):
        punti = [(x * self.k, y * self.k) for x, y in punti]
        ys = [p[1] for p in punti]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(punti)):
                (x0, y0), (x1, y1) = punti[i], punti[(i + 1) % len(punti)]
                if (y0 <= y + 0.5 < y1) or (y1 <= y + 0.5 < y0):
                    xs.append(x0 + (y + 0.5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    self._fine(x, y)

    def linea(self, x0, y0, x1, y1, spessore=1):
        k = self.k
        if k > 1:
            # alla scala k la linea si ridisegna fine, spessa k volte
            x0, y0, x1, y1, spessore = x0 * k + (k - 1) / 2, y0 * k + (k - 1) / 2, x1 * k + (k - 1) / 2, y1 * k + (k - 1) / 2, spessore * k
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            t = i / max(n, 1)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if spessore == 1:
                self._fine(int(math.floor(x + 0.5)), int(math.floor(y + 0.5)))
            else:
                r = spessore / 2
                for yy in range(int(math.floor(y - r + 0.5)), int(math.floor(y + r + 0.5))):
                    for xx in range(int(math.floor(x - r + 0.5)), int(math.floor(x + r + 0.5))):
                        self._fine(xx, yy)

    def arto(self, punti, spessore):
        for a, b in zip(punti, punti[1:]):
            self.linea(a[0], a[1], b[0], b[1], spessore)

    # i dettagli piatti (occhi, emblemi): sopra l'ombreggiatura
    def dettaglio(self, x, y, colore):
        """colore: un materiale con tono ('oro', 2) o un colore singolo ('occhio'). A scala k, un quadrato."""
        k = self.k
        x, y = int(math.floor(x)), int(math.floor(y))
        for yy in range(y * k, y * k + k):
            for xx in range(x * k, x * k + k):
                self.dettagli.append((xx, yy, colore, len(self.ordine)))

    def dettaglio_rett(self, x0, y0, w, h, colore):
        for y in range(int(round(y0)), int(round(y0 + h))):
            for x in range(int(round(x0)), int(round(x0 + w))):
                self.dettaglio(x, y, colore)

    def dettaglio_linea(self, x0, y0, x1, y1, colore):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1):
            t = k / n
            self.dettaglio(x0 + (x1 - x0) * t + 0.5, y0 + (y1 - y0) * t + 0.5, colore)

    def indice(self, colore):
        if isinstance(colore, tuple):
            return self.indici[colore[0]][colore[1]]
        return self.singoli[colore]

    # le tre passate
    def taglia_a_terra(self, riga):
        """Toglie quello che finisce sotto la riga (dello sprite 32x32) dove poggiano i piedi: chi e' in ginocchio
        poggia a terra e il contorno si chiude anche sotto."""
        for y in range(riga * self.k, self.h):
            self.parte[y] = [None] * self.w
        self.dettagli = [d for d in self.dettagli if d[1] < riga * self.k]

    def pixel(self, specchiata=False):
        """specchiata: la figura verra' specchiata (i nemici guardano a sinistra): qui la luce si prende da
        destra, cosi' a schermo viene da sinistra come per tutti (STANDARD L1)."""
        v = -1 if specchiata else 1         # verso l'ombra
        w, h = self.w, self.h
        P = self.parte
        livello = {nome: i for i, nome in enumerate(self.ordine)}
        out = [[TRASPARENTE] * w for _ in range(h)]

        def stessa(x, y, p):
            return 0 <= x < w and 0 <= y < h and P[y][x] == p

        for y in range(h):
            for x in range(w):
                p = P[y][x]
                if p is None:
                    continue
                ombra, base, luce = self.indici[self.materiale[p]]
                tono = base
                # l'ombra: i due pixel del bordo destro (uno se la parte e' sottile) e l'ultima riga
                largo = sum(1 for k in range(-3, 4) if stessa(x + k, y, p)) >= 5
                if not stessa(x + v, y, p) or (largo and not stessa(x + 2 * v, y, p)) or not stessa(x, y + 1, p):
                    tono = ombra
                # la luce da sinistra e dall'alto
                elif not stessa(x - v, y, p) or not stessa(x, y - 1, p):
                    tono = luce
                # la separazione: sotto a una parte dipinta dopo, la parte si scurisce lungo il confine
                for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
                    a, b = x + dx, y + dy
                    if 0 <= a < w and 0 <= b < h and P[b][a] is not None and livello[P[b][a]] > livello[p]:
                        tono = ombra
                out[y][x] = tono
        for x, y, colore, *quando in self.dettagli:         # figure_grandi aggiunge i suoi senza il livello
            if 0 <= x < w and 0 <= y < h:
                if self.profondi and P[y][x] is not None and livello[P[y][x]] >= quando[0]:
                    continue
                out[y][x] = self.indice(colore)
        # il contorno quasi nero: ogni pixel vuoto accanto (in croce) a uno pieno
        pieni = {(x, y) for y in range(h) for x in range(w) if out[y][x]}
        for (x, y) in pieni:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u, v = x + dx, y + dy
                if 0 <= u < w and 0 <= v < h and (u, v) not in pieni and out[v][u] == 0:
                    out[v][u] = CONTORNO
        return out


# --- la posa: lo scheletro di una figura che guarda a destra -----------------------------------------
class Posa:
    """Lo scheletro in una posa. Le coordinate sono quelle dello sprite 32x32 (o del suo lato, scalate);
    'avanti' sposta il busto (positivo verso il nemico), 'giu' abbassa tutto il corpo sopra le gambe.
    'scarto' sposta tutta la figura dentro lo sprite per far posto all'arma (indietro nel colpo, avanti nella
    carica): la scena lo toglie (scarto() in include/animazione_battaglia.h), a schermo i piedi stanno fermi."""

    def __init__(self, nome, avanti=0, giu=0, testa_avanti=0, testa_giu=0, braccio="basso", gambe="ferme",
                 occhi="aperti", scarto=0):
        self.scarto = scarto
        self.nome = nome
        self.avanti, self.giu = avanti, giu
        self.testa_avanti, self.testa_giu = testa_avanti, testa_giu
        self.braccio, self.gambe, self.occhi = braccio, gambe, occhi


POSE_BASE = {
    "riposo": Posa("riposo"),
    "respiro": Posa("respiro", giu=1),
    "anticipa": Posa("anticipa", avanti=-2, giu=1, testa_avanti=0, braccio="dietro", gambe="raccolte", scarto=3),
    "colpo": Posa("colpo", avanti=3, giu=1, testa_avanti=1, braccio="avanti", gambe="affondo", scarto=-4),
    "colpito": Posa("colpito", avanti=-4, giu=1, testa_avanti=-2, testa_giu=1, braccio="basso", gambe="affondo",
                    occhi="chiusi", scarto=2),
    "potere": Posa("potere", avanti=0, giu=0, braccio="alto", gambe="ferme"),
    "caduto": Posa("caduto", avanti=2, giu=5, testa_avanti=1, testa_giu=3, braccio="giu", gambe="ginocchio",
                   occhi="chiusi"),
    # la corsa verso il nemico: il passo lungo (a terra) e lo slancio (le gambe si incrociano, il corpo sale)
    "passo": Posa("passo", avanti=2, giu=1, testa_avanti=1, braccio="basso", gambe="passo"),
    "slancio": Posa("slancio", avanti=2, giu=-1, testa_avanti=1, braccio="basso", gambe="slancio"),
}


class Scheletro:
    """I giunti di una figura umana di tre teste in 32 pixel, alta 'alto' pixel, coi piedi alla riga
    'piedi' e il centro a 'cx'."""

    def __init__(self, posa, cx=13, piedi=30, testa_r=3.6):
        p = posa
        self.posa = p
        cx += p.scarto
        self.cx, self.piedi = cx, piedi
        g = p.giu
        self.bacino = (cx + p.avanti * 0.5, 22 + g)
        self.collo = (cx + p.avanti, 15 + g)
        self.testa = (cx + 1 + p.avanti + p.testa_avanti, 10.5 + g + p.testa_giu)
        self.testa_r = testa_r
        self.spalla_a = (self.collo[0] + 1, self.collo[1] + 1.5)        # il braccio davanti (verso chi guarda)
        self.spalla_b = (self.collo[0] - 2, self.collo[1] + 1.5)        # il braccio dietro
        # i piedi: a = davanti (verso il nemico), b = dietro
        apertura = {"ferme": (3, -3), "raccolte": (2, -4), "affondo": (6, -5), "ginocchio": (5, -4), "passo": (6, -6),
                    "slancio": (1, -3)}[p.gambe]
        self.piede_a = (cx + apertura[0], piedi)
        # il piede dietro si stacca da terra nella corsa
        self.piede_b = (cx + apertura[1], piedi - {"passo": 1, "slancio": 3}.get(p.gambe, 0))
        sx, sy = self.spalla_a
        self.mano_a, self.gomito_a = {
            "basso": ((sx + 4, sy + 6), (sx + 2, sy + 4)),
            "dietro": ((sx - 4, sy - 3), (sx - 2, sy + 2)),
            "avanti": ((sx + 7, sy + 1), (sx + 4, sy + 1)),
            "alto": ((sx + 5, sy - 6), (sx + 4, sy - 1)),
            "giu": ((sx + 3, sy + 8), (sx + 2, sy + 4)),
        }[p.braccio]
        bx, by = self.spalla_b
        self.mano_b = {
            "basso": (bx - 1, by + 7), "dietro": (bx - 2, by + 6), "avanti": (bx - 3, by + 5),
            "alto": (bx - 3, by + 5), "giu": (bx - 1, min(by + 6, piedi - 5)),
        }[p.braccio]


def _i(v):
    """I dettagli stanno su righe intere: coi mezzi pixel la fascia della mitria spariva a ogni respiro."""
    return int(math.floor(v))


def veste_lunga(f, s, materiale, orlo_largo=7):
    """La veste fino ai piedi (vescovo, eremita): un trapezio dalle spalle all'orlo che segue i piedi."""
    cx, y_orlo = s.cx, s.piedi - 1
    c = s.collo
    if s.posa.gambe == "ginocchio":
        y_orlo = s.piedi - 1
        punti = [(c[0] - 4, c[1]), (c[0] + 4, c[1]), (s.piede_a[0] + 4, y_orlo), (s.piede_b[0] - 4, y_orlo)]
    else:
        sinistra = min(s.piede_b[0] - 3, cx - orlo_largo + 1)
        destra = max(s.piede_a[0] + 3, cx + orlo_largo - 1)
        punti = [(c[0] - 4, c[1]), (c[0] + 4, c[1]), (s.bacino[0] + 5, s.bacino[1]), (destra, y_orlo),
                 (sinistra, y_orlo), (s.bacino[0] - 5, s.bacino[1])]
    f.parte_nuova("veste", materiale).poligono(punti)
    return punti


def piedi_sotto(f, s, materiale):
    f.parte_nuova("piede", materiale)
    for (x, y) in (s.piede_b, s.piede_a):
        f.rett(x - 1, y - 1, 3, 2)


def gambe(f, s, calze, scarpe):
    """Le gambe fasciate del soldato: dal bacino ai piedi, il ginocchio un po' avanti."""
    bx, by = s.bacino
    for piede, dx in ((s.piede_b, -1), (s.piede_a, 1)):
        ginocchio = ((bx + dx + piede[0]) / 2 + 1, (by + piede[1]) / 2)
        if s.posa.gambe == "ginocchio" and dx > 0:
            ginocchio = (bx + 5, s.piedi - 1)
        f.parte_nuova("gamba", calze).arto([(bx + dx, by), ginocchio, (piede[0], piede[1] - 2)], 3)
    f.parte_nuova("scarpa", scarpe)
    for piede in (s.piede_b, s.piede_a):
        f.rett(piede[0] - 1, piede[1] - 1, 4, 2)


def ginocchio(f, s, calze, scarpa):
    """Chi e' caduto sta su un ginocchio: la coscia avanti, lo stinco dritto, il piede a terra."""
    if s.posa.gambe == "ginocchio":
        x = _i(s.bacino[0])
        f.parte_nuova("coscia", calze).poligono([(x + 1, 25), (x + 7, 25), (x + 8, 26), (x + 8, 30), (x + 5, 30), (x + 5, 28), (x + 1, 28)])
        f.parte_nuova("scarpa", scarpa).rett(x + 5, 29, 4, 2)


def testa(f, s, pelle, capelli=None, barba=None, rx=None, occhi=True):
    """La testa di tre quarti verso destra: il viso a destra, la nuca a sinistra; l'occhio e' un dettaglio."""
    tx, ty = s.testa
    r = rx or s.testa_r
    f.parte_nuova("testa", pelle).ellisse(tx, ty, r, r + 0.4)
    f.rett(tx + r - 0.5, ty + 0.5, 1, 1)     # il naso
    if capelli:
        f.parte_nuova("capelli", capelli).poligono([(tx - r - 0.3, ty + 1.5), (tx - r - 0.3, ty - 1.5),
                                                   (tx - 1, ty - r - 0.6), (tx + r, ty - r), (tx + r + 0.3, ty - 1.2),
                                                   (tx + 0.5, ty - 1.6), (tx - 0.5, ty + 2.5)])
    if barba:
        # la barba sulla mascella, sotto la bocca: la pelle resta fra il naso e la barba (prima la barba
        # copriva meta' viso e si leggeva come una maschera); la barba lunga scende sul petto
        lunga = barba == "bianco"
        f.parte_nuova("barba", barba).poligono([(tx - 1.4, ty + 1.6), (tx - 0.2, ty + 2.4), (tx + r - 0.4, ty + 2.6),
                                               (tx + r - 0.2, ty + 3.4), (tx + r - 1.2, ty + (5.4 if lunga else 4.2)),
                                               (tx + 0.6, ty + r + (3.4 if lunga else 1.6)), (tx - 0.8, ty + 3.4)])
        f.dettaglio(tx + r - 0.7, ty + 1.9, ("pelle", 0))   # la bocca
    if occhi:       # chi porta l'elmo o il cappello ridisegna l'occhio sotto la tesa
        occhio(f, s)


def occhio(f, s, dx=1.5):
    tx, ty = s.testa
    if s.posa.occhi == "chiusi":
        f.dettaglio(tx + dx, ty, "occhio")
        f.dettaglio(tx + dx + 1, ty, "occhio")
    else:
        f.dettaglio(tx + dx + 0.5, ty - 0.6, "occhio")
        f.dettaglio(tx + dx + 0.5, ty + 0.4, "occhio")


def braccio_a(f, s, manica, pelle):
    f.parte_nuova("braccio", manica).arto([s.spalla_a, s.gomito_a, s.mano_a], 3)
    f.parte_nuova("mano", pelle).rett(s.mano_a[0] - 1, s.mano_a[1] - 1, 2, 2)


def braccio_b(f, s, manica, pelle):
    f.parte_nuova("braccio", manica).arto([s.spalla_b, s.mano_b], 3)
    f.parte_nuova("mano", pelle).rett(s.mano_b[0] - 1, s.mano_b[1] - 1, 2, 2)


def angolo_arma(s):
    """Dove punta l'arma della mano davanti, in gradi (0 = verso il nemico, 90 = in alto)."""
    return {"basso": 75, "dietro": 135, "avanti": 10, "alto": 88, "giu": -60}[s.posa.braccio]


def dalla_mano(s, lunghezza, dietro=0, angolo=None):
    a = math.radians(angolo_arma(s) if angolo is None else angolo)
    hx, hy = s.mano_a
    return ((hx - math.cos(a) * dietro, hy + math.sin(a) * dietro),
            (hx + math.cos(a) * lunghezza, hy - math.sin(a) * lunghezza))


# --- le figure ---------------------------------------------------------------------------------------
M = Materiale
PELLE = M("pelle", ("pelle", 1), ("pelle", 2), ("pelle", 2))
OCCHIO = ("occhio", ("neutri", 0))

# Le armi sottili (aste, lame) sono larghe un pixel e l'ombreggiatura le farebbe tutte d'ombra: hanno un
# materiale loro, gia' chiaro, cosi' si staccano dal contorno.
LEGNO_ASTA = M("asta", ("legno e cuoio", 3), ("legno e cuoio", 3), ("legno e cuoio", 3))
FERRO_LAMA = M("lama", ("neutri", 4), ("neutri", 4), ("neutri", 4))


def asta(f, nome, materiale, mano, angolo, davanti, dietro, spessore=1):
    """Un'asta che passa per la mano: torna la punta. 'angolo' in gradi (0 = verso il nemico, 90 = in alto)."""
    a = math.radians(angolo + f.inclina)
    x, y = mano
    punta = (x + math.cos(a) * davanti, y - math.sin(a) * davanti)
    f.parte_nuova(nome, materiale).linea(x - math.cos(a) * dietro, y + math.sin(a) * dietro, *punta, spessore)
    return punta


def sposta_mano(s, dx=0, dy=0):
    s.mano_a = (s.mano_a[0] + dx, s.mano_a[1] + dy)


def ricciolo(f, materiale, x, y, angolo, verso=1):
    """Il ricciolo del pastorale: sale dall'asta (che finisce in x, y), gira verso il nemico e si chiude in
    dentro. 'angolo' e' quello dell'asta; verso -1 lo gira dall'altra parte (in su, quando l'asta e' distesa)."""
    a = math.radians(angolo - 90)
    punti = [(0, 0), (0, -3), (1, -4), (3, -4), (4, -3), (4, -2), (3, -1), (2, -1)]
    f.parte_nuova("ricciolo", materiale).arto(
        [(x + verso * px * math.cos(a) + py * math.sin(a), y - verso * px * math.sin(a) + py * math.cos(a)) for px, py in punti], 1)


def ubaldo(nome_posa, k=1):
    """Ubaldo, vescovo: la mitria bianca bordata d'oro, il piviale bianco con lo stolone d'oro, il camice
    grigio sotto, la barba grigia, il pastorale d'oro col ricciolo."""
    BIANCO = M("bianco", ("neutri", 3), ("neutri", 4), ("pietra calcarea", 5))
    ORO = M("oro", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    CAMICE = M("camice", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    BARBA = M("barba", ("neutri", 2), ("neutri", 3), ("neutri", 3))
    VERGA = M("verga", ("oro e bronzo", 2), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, BIANCO, ORO, CAMICE, BARBA, VERGA], [OCCHIO, ("rosso", ("vermiglio comunale", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "basso":
        sposta_mano(s, 2, -2)
    braccio_b(f, s, "bianco", "pelle")
    veste_lunga(f, s, "camice")
    # il piviale: il mantello a campana sopra il camice, aperto davanti
    c, b = s.collo, s.bacino
    orlo = min(s.piedi - 3, b[1] + 6)
    f.parte_nuova("piviale", "bianco").poligono([(c[0] - 4.5, c[1] - 0.5), (c[0] + 3.5, c[1] - 0.5),
                                               (b[0] + 3, b[1] + 2), (b[0] + 2, orlo - 1),
                                               (b[0] - 7, orlo), (b[0] - 5, b[1])])
    f.dettaglio_linea(c[0] + 2, c[1] + 1, b[0] + 2, orlo - 2, ("oro", 2))      # lo stolone d'oro
    f.dettaglio_linea(c[0] + 1, c[1] + 1, b[0] + 1, orlo - 2, ("oro", 1))
    testa(f, s, "pelle")
    tx, ty = s.testa
    # la barba grigia, piena, dalla guancia al petto
    f.parte_nuova("barba", "barba").poligono([(tx - 2.5, ty + 1.5), (tx - 0.5, ty + 1.5), (tx + 0.5, ty + 2.5),
                                             (tx + 4, ty + 2.5), (tx + 3.5, ty + 5), (tx + 1.5, ty + 7), (tx - 1.5, ty + 5)])
    # la mitria: due punte bianche, la fascia e la croce d'oro
    f.parte_nuova("mitria", "bianco").poligono([(tx - 3.6, ty - 1.5), (tx + 3.6, ty - 1.5), (tx + 3.6, ty - 5.5),
                                              (tx + 0.4, ty - 9), (tx - 3.8, ty - 5)])
    y0 = _i(ty - 2)
    f.dettaglio_rett(_i(tx) - 3, y0, 7, 1, ("oro", 1))
    f.dettaglio_rett(_i(tx) + 1, y0 - 5, 1, 5, ("oro", 1))
    f.dettaglio_rett(_i(tx), y0 - 3, 3, 1, ("oro", 1))
    occhio(f, s)
    # il pastorale nella mano davanti: in riposo dritto, nel colpo calato sul nemico, nel potere levato
    angolo = {"basso": 90, "dietro": 118, "avanti": 0, "alto": 90, "giu": 0}[b_]
    davanti, dietro = {"basso": (16, 9), "dietro": (8, 8), "avanti": (6, 6), "alto": (5, 17), "giu": (4, 6)}[b_]
    if b_ == "giu":
        s.mano_a = (s.mano_a[0] + 2, s.piedi)
    if nome_posa == "slancio":
        davanti -= 1            # il corpo sale: il ricciolo non deve uscire dallo sprite
    punta = asta(f, "asta", "verga", s.mano_a, angolo, davanti, dietro)
    ricciolo(f, "verga", *punta, angolo + f.inclina, -1 if angolo == 0 else 1)
    braccio_a(f, s, "bianco", "pelle")
    f.taglia_a_terra(31)
    return f


def giorgio(nome_posa, k=1):
    """Giorgio, giovane cavaliere: il ciuffo biondo, la cotta di maglia, la sopravveste bianca con la croce
    rossa, lo scudo azzurro a goccia, la spada."""
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    BIANCO = M("bianco", ("neutri", 3), ("neutri", 4), ("pietra calcarea", 5))
    AZZURRO = M("azzurro", ("cielo e acqua", 1), ("cielo e acqua", 2), ("cielo e acqua", 3))
    BIONDO = M("biondo", ("oro e bronzo", 2), ("oro e bronzo", 3), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, FERRO, BIANCO, AZZURRO, BIONDO, FERRO_LAMA],
                                [OCCHIO, ("rosso", ("vermiglio comunale", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    # lo scudo, sul braccio dietro: una goccia azzurra con la croce bianca
    mb = s.mano_b
    sx, sy = mb[0] - 1, min(mb[1] - 2, s.piedi - 8)
    gambe(f, s, "ferro", "ferro")
    c, b = s.collo, s.bacino
    f.parte_nuova("sopravveste", "bianco").poligono([(c[0] - 4, c[1]), (c[0] + 4, c[1]),
                                                    (b[0] + 5, b[1] + 4), (b[0] - 5, b[1] + 4)])
    # la croce rossa sul petto
    cx_, cy_ = _i(c[0]) + 1, _i(c[1])
    croce = [(cx_, cy_ + 2, 1, 6), (cx_ - 2, cy_ + 4, 5, 1)]
    for r in croce:
        f.dettaglio_rett(*r, "rosso")
    f.dettaglio_rett(_i(b[0]) - 4, cy_ + 8, 9, 1, ("ferro", 0))      # la cintura
    ginocchio(f, s, "ferro", "ferro")
    testa(f, s, "pelle")
    tx, ty = s.testa
    # i capelli: la chioma sulla nuca, il ciuffo mosso che ricade sulla fronte; il viso libero
    f.parte_nuova("nuca", "biondo").poligono([(tx - 4.5, ty - 1), (tx - 1, ty - 2), (tx - 1, ty + 1), (tx - 2, ty + 4.5),
                                            (tx - 5.2, ty + 3.5)])
    f.parte_nuova("ciuffo", "biondo").poligono([(tx - 4.8, ty - 0.5), (tx - 4.6, ty - 3.5), (tx - 2.5, ty - 5.6),
                                              (tx + 1.5, ty - 6), (tx + 4.8, ty - 5), (tx + 5, ty - 2.6), (tx + 3, ty - 3),
                                              (tx + 2, ty - 1.5), (tx + 0.5, ty - 2.6), (tx - 1, ty - 0.4)])
    for dx, dy in ((-3, -3), (-2, -4), (0, -4), (1, -5), (3, -4)):      # le ciocche
        f.dettaglio(_i(tx) + dx, _i(ty) + dy, ("biondo", 0))
    occhio(f, s)
    f.parte_nuova("scudo", "azzurro").poligono([(sx - 4, sy - 3), (sx + 3, sy - 3), (sx + 3, sy + 3),
                                              (sx - 0.5, sy + 8), (sx - 4, sy + 3)])
    f.dettaglio_rett(_i(sx) - 1, _i(sy) - 2, 1, 8, ("bianco", 2))
    f.dettaglio_rett(_i(sx) - 3, _i(sy), 5, 1, ("bianco", 2))
    # la spada nella mano davanti
    angolo = {"basso": 63.4, "dietro": 135, "avanti": 0, "alto": 90, "giu": 0}[b_]
    lunga = {"alto": 9, "avanti": 10, "giu": 9}.get(b_, 12)
    if b_ == "giu":
        s.mano_a = (s.mano_a[0] + 2, s.piedi - 1)
    asta(f, "lama", "lama", s.mano_a, angolo, lunga, 0)
    a = math.radians(angolo + f.inclina)
    gx, gy = math.sin(a) * 2, math.cos(a) * 2
    ox, oy = s.mano_a[0] + math.cos(a) * 2.5, s.mano_a[1] - math.sin(a) * 2.5
    f.parte_nuova("guardia", "biondo").linea(ox - gx, oy - gy, ox + gx, oy + gy, 1)
    braccio_a(f, s, "ferro", "pelle")
    if b_ == "basso":       # il braccio scende davanti al petto: la croce, il suo segno, resta in vista
        for r in croce:
            f.dettaglio_rett(*r, "rosso")
    f.taglia_a_terra(31)
    return f


def antonio(nome_posa, k=1, fiamma=None):
    """Antonio, eremita: il saio bruno col cappuccio, la barba bianca lunga, il bastone a tau col
    campanello. Nel colpo mena una bastonata (l'Attacco e' fisico), nel potere ha la fiamma in mano; con
    fiamma=True ce l'ha anche nel colpo (la presentazione C3, tools/pittore_c3.py)."""
    if fiamma is None:
        fiamma = nome_posa != "colpo"
    a_due_mani = nome_posa == "anticipa" or (nome_posa == "colpo" and not fiamma)
    SAIO = M("saio", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    BIANCO = M("bianco", ("neutri", 3), ("neutri", 4), ("pietra calcarea", 5))
    FUOCO = M("fuoco", ("oro e bronzo", 2), ("oro e bronzo", 3), ("oro e bronzo", 3))
    TAU = M("tau", ("cotto e coppi", 4), ("cotto e coppi", 4), ("cotto e coppi", 4))
    pal, ind, sing = palette_di([PELLE, SAIO, BIANCO, FUOCO, TAU], [OCCHIO, ("rosa", ("cotto e coppi", 3)), ("corda", ("legno e cuoio", 3)),
                                                                   ("rosso", ("vermiglio comunale", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "alto":
        sposta_mano(s, 3, 1)
    if not a_due_mani and b_ != "giu":
        s.mano_b = (s.mano_b[0] - 3, s.collo[1] + 6)
    braccio_b(f, s, "saio", "pelle")
    veste_lunga(f, s, "saio", orlo_largo=6)
    c, b = s.collo, s.bacino
    f.dettaglio_rett(_i(b[0]) - 4, _i(b[1]) - 1, 9, 1, "corda")          # il cordone
    f.dettaglio_linea(b[0] + 2, b[1], b[0] + 3, min(b[1] + 5, s.piedi - 3), "corda")
    testa(f, s, "pelle")
    tx, ty = s.testa
    # il cappuccio: copre la nuca e la fronte, il viso resta fuori a destra
    f.parte_nuova("cappuccio", "saio").poligono([(tx - 4.6, ty + 3.5), (tx - 4.8, ty - 1.5), (tx - 2, ty - 4.8),
                                                (tx + 2, ty - 4.8), (tx + 3.6, ty - 2.2), (tx + 0.6, ty - 2),
                                                (tx - 0.8, ty + 0.5), (tx - 0.6, ty + 4.2)])
    # la barba bianca lunga, fin sul petto (a braccio levato si ferma prima della manica)
    lunga = 6 if b_ == "alto" else 9
    f.parte_nuova("barba", "bianco").poligono([(tx - 1.2, ty + 1.5), (tx + 0.5, ty + 2.5), (tx + 4, ty + 2.5),
                                              (tx + 4, ty + 5), (tx + 2.5, ty + lunga), (tx + 1, ty + lunga), (tx - 0.5, ty + 5)])
    occhio(f, s)
    f.dettaglio_rett(_i(tx) + 1, _i(ty) - 2, 3, 1, ("bianco", 1))        # le sopracciglia bianche
    # il tau: un'asta col traverso e il campanello
    if a_due_mani or b_ == "giu":
        angolo, davanti, dietro = {"dietro": (135, 10, 6), "avanti": (0, 9, 7), "giu": (0, 7, 8)}[b_]
        if b_ == "giu":
            s.mano_a = (s.mano_a[0] + 2, s.piedi - 1)
        px, py = asta(f, "tau", "tau", s.mano_a, angolo, davanti, dietro)
        a = math.radians(angolo + 90)
        f.parte_nuova("tau_t", "tau").linea(px - math.cos(a) * 2.6, py + math.sin(a) * 2.6,
                                            px + math.cos(a) * 2.6, py - math.sin(a) * 2.6, 1)
    else:
        x0 = _i(s.mano_b[0] - 1)
        cima = _i(max(1, ty - 7))
        f.parte_nuova("tau", "tau").rett(x0, cima, 1, s.piedi - cima)
        f.parte_nuova("tau_t", "tau").rett(x0 - 3, cima, 7, 2)
        f.dettaglio(x0 - 2, cima + 2, ("tau", 0))            # il filo del campanello
        f.dettaglio(x0 - 2, cima + 3, ("tau", 0))
        f.parte_nuova("campanello", "fuoco").rett(x0 - 3, cima + 4, 2, 3)
        f.parte_nuova("mano", "pelle").rett(s.mano_b[0] - 2, s.mano_b[1] - 1, 3, 2)
    braccio_a(f, s, "saio", "pelle")
    if b_ in ("avanti", "alto") and fiamma:
        hx, hy = s.mano_a
        # la fiamma a gusci: rossa fuori, oro, il cuore giallo in basso
        x, y = _i(hx), _i(hy)
        f.parte_nuova("fiamma", "fuoco").poligono([(x - 2, y - 1), (x + 3, y - 1), (x + 3, y - 4), (x + 1.5, y - 8), (x - 0.5, y - 6),
                                                  (x - 2, y - 4)])
        for yy in range(y - 8, y - 1):
            for xx in range(x - 3, x + 4):
                cuore = abs(xx - x) <= 1 and yy >= y - 4
                if f.parte[yy * k][xx * k] == f.corrente:
                    f.dettaglio(xx, yy, ("fuoco", 1) if cuore and xx == x and yy > y - 4 or cuore and yy == y - 2 else
                                (("fuoco", 0) if cuore else "rosso"))
    f.taglia_a_terra(31)
    return f


# --- i nemici: si disegnano verso destra e si specchiano --------------------------------------------
def soldato_base(f, s, tunica, calze, scarpe, pelle="pelle"):
    gambe(f, s, calze, scarpe)
    c, b = s.collo, s.bacino
    f.parte_nuova("tunica", tunica).poligono([(c[0] - 4, c[1]), (c[0] + 4, c[1]), (b[0] + 5, b[1] + 3),
                                             (b[0] - 5, b[1] + 3)])
    ginocchio(f, s, calze, scarpe)
    testa(f, s, pelle, occhi=False)


def fante(nome_posa, k=1):
    """Fante di Perugia: la tunica rossa e bianca a quarti, l'elmo a coppo col nasale, la lancia."""
    ROSSO = M("rosso", ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("vermiglio comunale", 3))
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    LEGNO = M("legno", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    BIANCO = M("bianco", ("neutri", 3), ("neutri", 4), ("neutri", 4))
    pal, ind, sing = palette_di([PELLE, ROSSO, FERRO, LEGNO, BIANCO, LEGNO_ASTA, FERRO_LAMA], [OCCHIO])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "basso":
        sposta_mano(s, 3, -2)
    elif b_ == "dietro":
        sposta_mano(s, 1, 5)
    braccio_b(f, s, "rosso", "pelle")
    soldato_base(f, s, "rosso", "legno", "legno")
    c, b = s.collo, s.bacino
    # la tunica a quarti: bianco in alto dietro e in basso davanti
    f.parte_nuova("quarto", "bianco").poligono([(c[0] - 4, c[1]), (c[0], c[1]), (c[0] + 0.5 * (b[0] - c[0]), c[1] + 5),
                                              (c[0] - 4.5, c[1] + 5)])
    f.parte_nuova("quarto", "bianco").poligono([(b[0], b[1] - 2), (b[0] + 4.6, b[1] - 2), (b[0] + 5, b[1] + 3),
                                              (b[0], b[1] + 3)])
    tx, ty = s.testa
    f.parte_nuova("elmo", "ferro").poligono([(tx - 4.4, ty + 0.5), (tx - 4, ty - 3.5), (tx - 1, ty - 6),
                                            (tx + 1.5, ty - 6), (tx + 4, ty - 3), (tx + 4.4, ty - 0.8)])
    f.parte_nuova("nasale", "ferro").rett(_i(tx) + 4, _i(ty) - 1, 1, 3)
    occhio(f, s, dx=0.6)
    angolo = {"basso": 90, "dietro": 0, "avanti": 0, "alto": 90, "giu": 0}[b_]
    davanti, dietro = {"basso": (15, 9), "dietro": (9, 10), "avanti": (6, 12), "alto": (4, 16), "giu": (6, 10)}[b_]
    if b_ == "giu":
        s.mano_a = (s.mano_a[0], s.piedi - 1)
    px, py = asta(f, "asta", "asta", s.mano_a, angolo, davanti, dietro)
    a = math.radians(angolo + f.inclina)
    ux, uy = math.cos(a), -math.sin(a)
    # il ferro della lancia: una foglia larga due pixel, a punta
    f.parte_nuova("punta", "lama").linea(px, py, px + ux * 2, py + uy * 2, 2)
    f.linea(px, py, px + ux * 4, py + uy * 4, 1)
    braccio_a(f, s, "rosso", "pelle")
    f.taglia_a_terra(31)
    return f


def balestriere(nome_posa, k=1, gemello=False):
    """Balestriere pesante: la cervelliera, il gambeson imbottito color cuoio, la balestra. Mira con la
    balestra alla spalla e tira da fermo: non fa l'affondo."""
    CUOIO = M("cuoio", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    ROSSO = M("rosso", ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("vermiglio comunale", 3))
    if gemello:         # Berardo (atto III): la livrea azzurra e il pennacchio d'oro, gli stessi del fratello
        CUOIO = M("cuoio", ("cielo e acqua", 1), ("cielo e acqua", 2), ("cielo e acqua", 3))
        ROSSO = M("rosso", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    ARCO = M("arco", ("neutri", 2), ("neutri", 3), ("neutri", 4))
    FUSTO = M("fusto", ("cotto e coppi", 2), ("cotto e coppi", 3), ("cotto e coppi", 3))
    pal, ind, sing = palette_di([PELLE, CUOIO, FERRO, ROSSO, ARCO, FUSTO], [OCCHIO])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    p = POSE_BASE[nome_posa]
    mira = nome_posa in ("anticipa", "colpo")
    if mira:        # in piedi, ben piantato; nel tiro il rinculo lo spinge indietro
        p = Posa(p.nome, avanti=-1 if nome_posa == "colpo" else 0, giu=1, braccio="avanti", gambe="passo", scarto=p.scarto)
    s = Scheletro(p)
    if mira:
        s.piede_b = (s.piede_b[0] + 1, s.piedi)
        s.mano_a = (s.spalla_a[0] + 5, s.spalla_a[1] - 1)
        s.gomito_a = (s.spalla_a[0] + 3, s.spalla_a[1] + 2)
    elif p.braccio == "alto":
        sposta_mano(s, 3, 5)
    elif p.braccio == "basso":
        sposta_mano(s, 1, -3)
    braccio_b(f, s, "cuoio", "pelle")
    soldato_base(f, s, "cuoio", "rosso", "ferro")
    c, b = s.collo, s.bacino
    for x in (-2, 1):                                         # le cuciture dell'imbottitura, verticali
        f.dettaglio_rett(_i(c[0]) + x, _i(c[1]) + 2, 1, 5, ("cuoio", 0))
    f.dettaglio_rett(_i(b[0]) - 4, _i(b[1]), 9, 1, "occhio")
    tx, ty = s.testa
    f.parte_nuova("cervelliera", "ferro").poligono([(tx - 5, ty - 1), (tx - 3.5, ty - 4), (tx - 1, ty - 5.5),
                                                  (tx + 1.5, ty - 5.5), (tx + 4, ty - 3.5), (tx + 5.4, ty - 1)])
    if gemello:
        pennacchio(f, tx, max(ty, 11) if nome_posa == "slancio" else ty)
    occhio(f, s, dx=1)
    # la balestra: il fusto, l'arco di traverso in punta, la corda tesa in carica
    angolo = {"basso": 0, "avanti": 0, "alto": 90, "giu": 0, "dietro": 0}[p.braccio]
    a = math.radians(angolo)
    if p.braccio == "giu":
        s.mano_a = (s.mano_a[0] + 1, s.piedi - 3)
    px, py = asta(f, "fusto", "fusto", s.mano_a, angolo, 6, 5 if mira else 4, 2)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = -uy, ux
    f.parte_nuova("arco", "arco").arto([(px - nx * 5 - ux * 3, py - ny * 5 - uy * 3), (px - nx * 3 - ux, py - ny * 3 - uy),
                                       (px, py), (px + nx * 3 - ux, py + ny * 3 - uy),
                                       (px + nx * 5 - ux * 3, py + ny * 5 - uy * 3)], 1)
    braccio_a(f, s, "cuoio", "pelle")
    # la corda: tesa in carica fino alla mano, col verrettone pronto sul fusto; dritta dopo il tiro
    teso = 8 if nome_posa == "anticipa" else 3
    for v in (-1, 1):
        f.dettaglio_linea(px + v * nx * 5 - ux * 3 - 0.5, py + v * ny * 5 - uy * 3 - 0.5, px - ux * teso - 0.5, py - uy * teso - 0.5, ("cuoio", 2))
    if nome_posa == "anticipa":
        f.dettaglio_rett(_i(px) - 5, _i(py) - 1, 8, 1, ("arco", 2))
    f.taglia_a_terra(31)
    return f


def spia(nome_posa, k=1):
    """Spia umbra: il mantello verde scuro col cappuccio a punta, il viso in ombra con due occhi che
    brillano, il pugnale."""
    VERDE = M("verde", ("verde dei monti", 0), ("verde dei monti", 1), ("verde dei monti", 3))
    SCURO = M("scuro", ("neutri", 0), ("neutri", 1), ("neutri", 2))
    BUIO = M("buio", ("neutri", 0), ("neutri", 0), ("neutri", 0))
    pal, ind, sing = palette_di([PELLE, VERDE, SCURO, BUIO, FERRO_LAMA], [("occhio", ("oro e bronzo", 3)),
                                                                         ("elsa", ("oro e bronzo", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "basso":
        sposta_mano(s, 2, -2)
    elif b_ == "alto":
        sposta_mano(s, 3, 1)
    braccio_b(f, s, "verde", "pelle")
    gambe(f, s, "scuro", "scuro")
    c, b = s.collo, s.bacino
    f.parte_nuova("mantello", "verde").poligono([(c[0] - 4, c[1] - 1), (c[0] + 3, c[1] - 1), (b[0] + 5, s.piedi - 5),
                                                (b[0] - 1, s.piedi - 3), (b[0] - 8, s.piedi - 2)])
    tx, ty = s.testa
    f.parte_nuova("cappuccio", "verde").poligono([(tx - 4.5, ty + 3), (tx - 5, ty - 1), (tx - 5.5, ty - 6),
                                                 (tx + 0.5, ty - 5), (tx + 4, ty - 2.5), (tx + 4.4, ty + 3)])
    f.parte_nuova("viso", "buio").poligono([(tx - 0.5, ty - 1.5), (tx + 4.4, ty - 1.5), (tx + 4.4, ty + 2.5), (tx - 0.5, ty + 2.5)])
    for dx in (0, 3):
        f.dettaglio(_i(tx) + dx, _i(ty) + (1 if s.posa.occhi == "chiusi" else 0), "occhio")
    angolo = {"basso": 35, "dietro": 130, "avanti": 2, "alto": 60, "giu": 0}[b_]
    if b_ == "giu":
        s.mano_a = (s.mano_a[0] + 3, s.piedi - 1)
    asta(f, "pugnale", "lama", s.mano_a, angolo, 7, 0)
    a = math.radians(angolo)
    for v in (-1, 1):
        f.dettaglio(s.mano_a[0] + math.cos(a) * 1.8 + math.sin(a) * v, s.mano_a[1] - math.sin(a) * 1.8 + math.cos(a) * v, "elsa")
    braccio_a(f, s, "verde", "pelle")
    f.taglia_a_terra(31)
    return f


def pennacchio(f, tx, ty):
    """Il pennacchio dei due gemelli: due piume d'oro piegate all'indietro (il materiale e' "rosso", ma e' oro)."""
    f.parte_nuova("piuma", "rosso").poligono([(tx - 1, ty - 5), (tx + 1.5, ty - 5), (tx + 0.5, ty - 8), (tx - 3, ty - 9.5),
                                             (tx - 6.5, ty - 7.5), (tx - 7, ty - 4.5), (tx - 4.5, ty - 6.5)])


def guerriero(nome_posa, k=1, gemello=False):
    """Guerriero della Roccia di Spoleto: la corazza di ferro a fasce, l'elmo tondo col nasale, lo scudo
    lungo con la fascia rossa, il piccone da guerra."""
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    ROSSO = M("rosso", ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("vermiglio comunale", 3))
    LEGNO = M("legno", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    if gemello:         # Berardino (atto III): lo stesso azzurro e lo stesso oro del fratello, ma lui spinge con lo scudo
        FERRO = M("ferro", ("cielo e acqua", 1), ("cielo e acqua", 2), ("cielo e acqua", 3))
        ROSSO = M("rosso", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, FERRO, ROSSO, LEGNO, LEGNO_ASTA, FERRO_LAMA], [OCCHIO, ("fascia", ("neutri", 1)),
                                                                                      ("borchia", ("oro e bronzo", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "basso":
        sposta_mano(s, 4, -2)
    gambe(f, s, "legno", "ferro")
    c, b = s.collo, s.bacino
    f.parte_nuova("corazza", "ferro").poligono([(c[0] - 5, c[1] - 0.5), (c[0] + 5, c[1] - 0.5), (b[0] + 5, b[1] + 3),
                                               (b[0] - 5, b[1] + 3)])
    for y in range(_i(c[1]) + 3, _i(b[1]) + 3, 3):
        f.dettaglio_linea(c[0] - 4, y, c[0] + 4, y, "fascia")
    ginocchio(f, s, "legno", "ferro")
    testa(f, s, "pelle", occhi=False)
    tx, ty = s.testa
    f.parte_nuova("elmo", "ferro").poligono([(tx - 4.4, ty + 2), (tx - 4.2, ty - 3), (tx - 1, ty - 5.4), (tx + 2, ty - 5.4),
                                            (tx + 4.4, ty - 2.5), (tx + 4.4, ty - 0.8), (tx - 0.5, ty - 0.8), (tx - 0.5, ty + 2)])
    f.parte_nuova("nasale", "ferro").rett(_i(tx) + 4, _i(ty) - 1, 1, 3)
    if gemello:
        pennacchio(f, tx, max(ty, 11) if nome_posa == "slancio" else ty)
    occhio(f, s, dx=0.6)
    mb = (s.mano_b[0], min(s.mano_b[1], s.piedi - 5))
    f.parte_nuova("scudo", "rosso").rett(mb[0] - 4, mb[1] - 7, 6, 12)
    f.dettaglio_rett(_i(mb[0]) - 2, _i(mb[1]) - 6, 1, 10, "borchia")
    f.dettaglio_rett(_i(mb[0]) - 4, _i(mb[1]) - 2, 5, 1, "borchia")
    angolo = {"basso": 86, "dietro": 125, "avanti": 8, "alto": 88, "giu": 0}[b_]
    davanti, dietro = {"basso": (13, 4), "dietro": (9, 3), "avanti": (7, 4), "alto": (6, 9), "giu": (7, 5)}[b_]
    if b_ == "giu":
        s.mano_a = (s.mano_a[0] + 1, s.piedi - 1)
    px, py = asta(f, "manico", "asta", s.mano_a, angolo, davanti, dietro)
    a = math.radians(angolo + f.inclina)
    ux, uy = math.cos(a), -math.sin(a)
    nx, ny = -uy, ux                                        # il becco, dal lato del nemico
    f.parte_nuova("piccone", "lama").arto([(px - nx * 3 - ux * 1.5, py - ny * 3 - uy * 1.5), (px - nx, py - ny), (px + nx, py + ny),
                                         (px + nx * 4 - ux * 2, py + ny * 4 - uy * 2)], 1)
    f.parte_nuova("testa_ferro", "ferro").rett(_i(px), _i(py), 2, 2)
    braccio_a(f, s, "ferro", "pelle")
    f.taglia_a_terra(31)
    return f


def infiltrato(nome_posa, k=1):
    """L'infiltrato delle Logge: vestito da pellegrino (il cappello a tesa larga con la conchiglia, il
    mantello, il bordone); in azione il pugnale esce dal mantello."""
    MANTELLO = M("mantello", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    CAPPELLO = M("cappello", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    TESA = M("tesa", ("cotto e coppi", 1), ("cotto e coppi", 2), ("cotto e coppi", 3))
    pal, ind, sing = palette_di([PELLE, MANTELLO, CAPPELLO, TESA, FERRO_LAMA], [OCCHIO, ("conchiglia", ("pietra calcarea", 5)),
                                                                              ("zucca", ("oro e bronzo", 2))])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    mb = s.mano_b
    if b_ != "giu":
        x0, cima = _i(mb[0]) - 3, _i(s.testa[1]) - 6
        f.parte_nuova("bordone", "tesa").rett(x0, cima, 1, s.piedi - cima)
        f.parte_nuova("pomo", "tesa").rett(x0 - 1, cima, 3, 2)
        f.dettaglio_rett(x0 - 1, cima + 4, 2, 3, "zucca")
        s.mano_b = (x0 + 1, mb[1] - 2)
    braccio_b(f, s, "mantello", "pelle")
    gambe(f, s, "cappello", "cappello")
    veste_lunga(f, s, "mantello", orlo_largo=6)
    c = s.collo
    f.parte_nuova("mantellina", "cappello").poligono([(c[0] - 4.5, c[1] - 0.5), (c[0] + 4.5, c[1] - 0.5), (c[0] + 5, c[1] + 4),
                                                     (c[0], c[1] + 5.5), (c[0] - 5, c[1] + 4)])
    f.dettaglio_rett(_i(c[0]) + 1, _i(c[1]) + 2, 2, 2, "conchiglia")
    testa(f, s, "pelle", barba="cappello", occhi=False)
    tx, ty = s.testa
    f.parte_nuova("cupola", "tesa").ellisse(tx - 0.3, ty - 4, 3.8, 3)
    f.parte_nuova("cappello", "tesa").ellisse(tx, ty - 2, 7.2, 1.3)
    f.dettaglio_rett(_i(tx), _i(ty) - 5, 2, 2, "conchiglia")
    if s.posa.occhi == "chiusi":
        f.dettaglio_rett(_i(tx) + 1, _i(ty) + 1, 2, 1, "occhio")
    else:
        f.dettaglio_rett(_i(tx) + 2, _i(ty), 1, 2, "occhio")
    if b_ in ("avanti", "alto", "dietro"):
        angolo = {"dietro": 130, "avanti": 2, "alto": 60}[b_]
        asta(f, "pugnale", "lama", s.mano_a, angolo, 7, 0)
        braccio_a(f, s, "mantello", "pelle")
    f.taglia_a_terra(31)
    return f


def valerio(nome_posa, k=1):
    """Valerio di Cagli, lo speziale: la veste scura fino ai piedi, il grembiule di cuoio, la berretta piatta, la
    barba grigia corta; per arma il mestolo dal manico lungo, colmo di pece accesa."""
    VESTE = M("veste", ("cielo e acqua", 0), ("cielo e acqua", 1), ("cielo e acqua", 2))
    CUOIO = M("cuoio", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    GRIGIO = M("grigio", ("neutri", 2), ("neutri", 3), ("neutri", 4))
    PECE = M("pece", ("neutri", 0), ("neutri", 0), ("neutri", 0))
    FUOCO = M("fuoco", ("vermiglio comunale", 2), ("oro e bronzo", 2), ("oro e bronzo", 3))
    pal, ind, sing = palette_di([PELLE, VESTE, CUOIO, GRIGIO, PECE, FUOCO], [OCCHIO])
    f = Figura(32, pal, ind, sing, k)
    f.profondi = True
    f.inclina = 16 if nome_posa == "colpito" else 0
    s = Scheletro(POSE_BASE[nome_posa])
    b_ = s.posa.braccio
    if b_ == "basso":
        sposta_mano(s, 3, -2)
    elif b_ == "alto":
        sposta_mano(s, 1, 3)
    braccio_b(f, s, "veste", "pelle")
    piedi_sotto(f, s, "pece")
    veste_lunga(f, s, "veste", orlo_largo=6)
    c, b = s.collo, s.bacino
    # il grembiule: la pettorina e il telo, dal lato del nemico, con la macchia di pece
    f.parte_nuova("grembiule", "cuoio").poligono([(c[0] - 1.5, c[1] + 2), (c[0] + 4, c[1] + 2), (b[0] + 5, b[1]),
                                                 (b[0] + 5.5, s.piedi - 4), (b[0] - 2, s.piedi - 4), (b[0] - 1.5, b[1])])
    f.dettaglio_linea(b[0] - 5, b[1] - 1, b[0] + 5, b[1] - 1, ("cuoio", 0))
    f.dettaglio_rett(_i(b[0]) + 1, _i(b[1]) + 2, 2, 2, ("pece", 0))
    testa(f, s, "pelle", capelli="grigio", barba="grigio", occhi=False)
    tx, ty = s.testa
    f.parte_nuova("berretta", "veste").poligono([(tx - 5, ty - 1.4), (tx - 5.4, ty - 4), (tx - 2, ty - 5.6), (tx + 3, ty - 5.4),
                                                (tx + 4.6, ty - 3.6), (tx + 4.4, ty - 2)])
    f.dettaglio_linea(tx - 4.6, ty - 2, tx + 4, ty - 2.4, ("grigio", 1))
    occhio(f, s, dx=1)
    # il mestolo: il manico passa per la mano, la coppa in punta, la fiamma sopra la coppa
    angolo = {"basso": 60, "dietro": 135, "avanti": 4, "alto": 80, "giu": 0}[b_]
    davanti, dietro = {"basso": (8, 6), "dietro": (8, 4), "avanti": (7, 5), "alto": (5, 9), "giu": (6, 6)}[b_]
    if b_ == "giu":
        s.mano_a = (s.mano_a[0] + 1, s.piedi - 1)
    px, py = asta(f, "manico", "grigio", s.mano_a, angolo, davanti, dietro)
    x, y = _i(px), _i(py)
    f.parte_nuova("coppa", "grigio").poligono([(x - 2, y - 1), (x + 4, y - 1), (x + 3, y + 2), (x - 1, y + 2)])
    if b_ == "giu":                                           # rovesciato: la pece si spande e si spegne
        f.parte_nuova("pozza", "pece").rett(x + 1, s.piedi - 1, 7, 2)
    else:
        alta = 6 if b_ in ("avanti", "alto") else 4
        f.parte_nuova("fiamma", "fuoco").poligono([(x - 2, y - 1), (x + 4, y - 1), (x + 3.5, y - 3), (x + 1.5, y - 1 - alta),
                                                  (x + 0.5, y - alta + 1), (x - 1.5, y - 3.5)])
        f.dettaglio_rett(x, y - 3, 2, 2, ("fuoco", 2))
    braccio_a(f, s, "veste", "pelle")
    f.taglia_a_terra(31)
    return f


def spettro(nome_posa):
    """Spettro del Dubbio: un velo grigio che fluttua (nessun piede a terra) e finisce in tre code strappate
    che ondeggiano, due occhi vuoti che brillano, le mani lunghe; nel colpo si allungano. Non ha scheletro."""
    VELO = M("velo", ("neutri", 2), ("neutri", 3), ("neutri", 4))
    OMBRA = M("ombra", ("neutri", 0), ("neutri", 0), ("neutri", 0))
    LUCE = M("luce", ("cielo e acqua", 3), ("cielo e acqua", 4), ("cielo e acqua", 4))
    pal, ind, sing = palette_di([VELO, OMBRA, LUCE], [("occhio", ("cielo e acqua", 4)), ("piega", ("neutri", 1))])
    f = Figura(32, pal, ind, sing)
    f.profondi = True
    p = POSE_BASE[nome_posa]
    alto = 4 + p.giu - (1 if p.braccio == "alto" else 0)
    ox = 1 + p.scarto
    av = p.avanti + ox
    onda = (0, 1, -1, 2, -2, 0, 1, 1, -1)[POSA[nome_posa]]           # le code si spostano fra le pose
    # le code: tre, di lunghezze diverse, che restano indietro rispetto al corpo
    for x0, x1, lun, piega in ((5, 11, 28, -2), (10, 16, 30, -1), (15, 21, 27, 0)):
        xa, xb = x0 + ox, x1 + ox
        f.parte_nuova("coda", "velo").poligono([(xa, 20), (xb + 1, 20), (xb, 23), ((xa + xb) / 2 + piega + onda, min(30, lun)),
                                               (xa, 23)])
    f.parte_nuova("velo", "velo").poligono([(12 + av, alto + 1), (15 + av, alto - 1), (18 + av, alto + 1), (20 + av, alto + 6),
                                          (20 + av, alto + 11), (21 + ox, 22), (18 + ox, 24), (15 + ox, 22), (12 + ox, 24),
                                          (9 + ox, 22), (5 + ox, 23), (8 + av * 0.7, alto + 10), (10 + av, alto + 4)])
    for x, y0, y1 in ((9, 17, 22), (14, 18, 21)):                     # le pieghe del velo
        f.dettaglio_linea(x + av * 0.6 + ox * 0.4, y0 + p.giu * 0.5, x - 1 + ox, y1, "piega")
    f.parte_nuova("viso", "ombra").ellisse(16.5 + av, alto + 6, 3.2, 4.2)
    if p.occhi == "aperti":
        for x in (15, 18):
            f.dettaglio_rett(x + av, alto + 5, 1, 2, "occhio")
    else:
        for x in (14, 17):
            f.dettaglio_rett(x + av, alto + 6, 2, 1, "occhio")
    # le braccia magre con le dita chiare
    mani = {"avanti": [(28 + ox, alto + 9), (26 + ox, alto + 13)], "alto": [(25 + ox, alto + 1), (8 + ox, alto + 2)],
            "dietro": [(5 + ox, alto + 3), (22 + ox, alto + 12)], "basso": [(23 + ox, alto + 14)], "giu": [(22 + ox, 28)]}[p.braccio]
    for mx, my in mani:
        spalla = (18 + av, alto + 10) if mx > 14 + ox else (11 + av, alto + 9)
        f.parte_nuova("braccio", "velo").arto([spalla, (mx, my)], 2)
        f.parte_nuova("dita", "luce").rett(mx - 1, my - 1, 2, 2)
    f.taglia_a_terra(31)
    return f


def corrado(nome_posa, rifatto=False, monaldo=False):
    """Corrado di Spoleto, 'rifatto' al passo della Scheggia (senza cimiero, la corazza rappezzata di bronzo coi
    ribattini, lo scudo di ferro alto quanto lui). Corrado di Spoleto, 64x64: il colosso in armatura scura, l'elmo chiuso col cimiero rosso, lo scudo
    rosso con la fascia d'oro, il martello d'assedio. E' lo scheletro di 32 disegnato al doppio.
    'monaldo' (atto III): lo stesso scheletro, un po' meno colosso; il viso scoperto con la barba grigia e il cerchio d'oro,
    il mantello rosso, la spada, lo scudo rosso col grifo nero."""
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    ROSSO = M("rosso", ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("vermiglio comunale", 3))
    ORO = M("oro", ("oro e bronzo", 1), ("oro e bronzo", 2), ("oro e bronzo", 3))
    LEGNO = M("legno", ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3))
    ACCIAIO = M("acciaio", ("neutri", 2), ("neutri", 3), ("neutri", 4))
    if monaldo:
        LEGNO = PELLE_CHIARA
    pal, ind, sing = palette_di([FERRO, ROSSO, ORO, LEGNO, ACCIAIO], [("occhio", ("vermiglio comunale", 3)),
                                                                    ("buio", ("neutri", 0)), ("giunto", ("neutri", 1))])
    f = Figura(64, pal, ind, sing)
    f.profondi = True
    p = POSE_BASE[nome_posa]
    s = Scheletro(p)
    k = 1.9 if monaldo else 2.15      # piu' del doppio dello scheletro di 32: e' un colosso

    def X(v):
        return (v - 13) * k + 24

    def Y(v):
        return 62 - (30 - v) * k

    c = (X(s.collo[0]), Y(s.collo[1]) - 2)
    b = (X(s.bacino[0]), Y(s.bacino[1]))
    alza_a, alza_b = (X(s.piede_a[0]), Y(s.piede_a[1])), (X(s.piede_b[0]), Y(s.piede_b[1]))
    if monaldo:         # il mantello, dietro a tutto
        f.parte_nuova("mantello", "rosso").poligono([(c[0] - 8, c[1]), (c[0] + 7, c[1]), (b[0] + 6, b[1] + 8), (b[0] - 4, 60),
                                                    (b[0] - 17, 60), (b[0] - 14, b[1])])
    # il braccio dietro con lo scudo
    mb = (X(s.mano_b[0]), min(Y(s.mano_b[1]), 48))
    f.parte_nuova("braccio_b", "ferro").arto([(X(s.spalla_b[0]), Y(s.spalla_b[1])), mb], 7)
    # le gambe e gli schinieri
    for piede, dx in ((alza_b, -3), (alza_a, 3)):
        ginocchio = ((b[0] + dx + piede[0]) / 2 + 2, (b[1] + piede[1]) / 2)
        if p.gambe == "ginocchio" and dx > 0:
            ginocchio = (b[0] + 10, 61)
        f.parte_nuova("gamba", "ferro").arto([(b[0] + dx, b[1]), ginocchio, (piede[0], piede[1] - 3)], 7)
        f.parte_nuova("piede", "ferro").rett(piede[0] - 3, piede[1] - 4, 8, 4)
    # il corpo: spalle larghissime, la gorgiera che lega l'elmo al busto, le lame della corazza
    tx, ty = X(s.testa[0]), Y(s.testa[1])
    f.parte_nuova("gorgiera", "ferro").poligono([(tx - 7, ty + 4), (tx + 6, ty + 4), (c[0] + 9, c[1] + 3), (c[0] - 9, c[1] + 3)])
    f.parte_nuova("corpo", "ferro").poligono([(c[0] - 12, c[1] + 1), (c[0] + 11, c[1] + 1), (b[0] + 10, b[1] + 4),
                                            (b[0] - 10, b[1] + 4)])
    for v in (6, 10):
        f.dettaglio_rett(c[0] - 9, c[1] + v, 18, 1, "giunto")
    if rifatto:
        # la piastra nuova dove la corazza aveva ceduto, coi ribattini
        f.dettaglio_rett(c[0] - 4, c[1] + 3, 12, 9, ("oro", 1))
        for vx, vy in ((-3, 4), (6, 4), (-3, 10), (6, 10)):
            f.dettaglio_rett(c[0] + vx, c[1] + vy, 1, 1, ("oro", 2))
    f.parte_nuova("gonnella", "rosso").poligono([(b[0] - 10, b[1] + 1), (b[0] + 10, b[1] + 1), (b[0] + 12, b[1] + 10),
                                               (b[0] - 12, b[1] + 10)])
    for v in (-5, 0, 5):
        f.dettaglio_rett(_i(b[0]) + v, b[1] + 4, 1, 5, ("rosso", 0))
    f.parte_nuova("cintura", "oro").rett(b[0] - 10, b[1], 21, 2)
    f.parte_nuova("spallaccio", "ferro").ellisse(c[0] + 7, c[1] + 4, 7, 6)
    f.parte_nuova("spallaccio", "ferro").ellisse(c[0] - 8, c[1] + 4, 6, 5)
    if p.gambe == "ginocchio":
        f.parte_nuova("coscia", "ferro").poligono([(b[0], 48), (b[0] + 14, 48), (b[0] + 18, 51), (b[0] + 18, 60), (b[0] + 11, 60),
                                                  (b[0] + 11, 55), (b[0], 55)])
        f.parte_nuova("piede", "ferro").rett(b[0] + 10, 58, 11, 5)
    if monaldo:
        return monaldo_sopra(f, p, X, Y, s, c, tx, ty, mb)
    # l'elmo chiuso, la feritoia rossa che brilla, il cimiero
    f.parte_nuova("elmo", "ferro").poligono([(tx - 8, ty + 7), (tx - 8, ty - 5), (tx - 4, ty - 9), (tx + 5, ty - 9),
                                           (tx + 8, ty - 5), (tx + 8, ty + 7)])
    f.dettaglio_rett(tx - 1, ty - 2, 9, 3, "buio")
    if p.occhi == "aperti":
        f.dettaglio_rett(tx + 2, ty - 1, 2, 1, "occhio")
        f.dettaglio_rett(tx + 6, ty - 1, 2, 1, "occhio")
    for yy in range(int(ty + 3), int(ty + 7), 2):
        f.dettaglio_rett(tx + 3, yy, 4, 1, "buio")
    if rifatto:
        f.parte_nuova("cresta", "oro").rett(tx - 2, ty - 11, 3, 6)
    else:
        f.parte_nuova("cimiero", "rosso").poligono([(tx - 1, ty - 8), (tx + 3, ty - 8), (tx + 2, ty - 14), (tx - 4, ty - 16),
                                                  (tx - 10, ty - 13), (tx - 12, ty - 6), (tx - 8, ty - 8), (tx - 5, ty - 10)])
    # lo scudo a mandorla
    if rifatto:
        su, giu = mb[1] - 18, min(mb[1] + 14, 62)
        f.parte_nuova("scudo", "acciaio").rett(mb[0] - 10, su, 16, giu - su)
        for yy in (su + 3, giu - 6):
            f.dettaglio_rett(mb[0] - 9, yy, 14, 2, ("oro", 1))
        f.dettaglio_rett(mb[0] - 3, su + 1, 2, giu - su - 2, ("acciaio", 0))
    else:
        f.parte_nuova("scudo", "rosso").poligono([(mb[0] - 9, mb[1] - 12), (mb[0] + 5, mb[1] - 12), (mb[0] + 5, mb[1] + 4),
                                                (mb[0] - 2, mb[1] + 14), (mb[0] - 9, mb[1] + 4)])
        f.dettaglio_rett(mb[0] - 3, mb[1] - 11, 3, 22, ("oro", 2))
        f.dettaglio_rett(mb[0] - 8, mb[1] - 4, 13, 3, ("oro", 2))
    # il martello nella mano davanti
    ma = (X(s.mano_a[0]), Y(s.mano_a[1]))
    if p.braccio == "basso":
        ma = (ma[0] + (11 if nome_posa in ("passo", "slancio") else 6), ma[1] - 5)   # la mazza non tocca l'elmo
    angolo = {"basso": 84, "dietro": 118, "avanti": 12, "alto": 84, "giu": 0}[p.braccio]
    if p.braccio == "giu":
        ma = (ma[0], 57)
    a = math.radians(angolo)
    lungo = {"avanti": 11, "alto": 9, "basso": 24}.get(p.braccio, 14)
    fondo = (ma[0] - math.cos(a) * 8, ma[1] + math.sin(a) * 8)
    cima = (ma[0] + math.cos(a) * lungo, ma[1] - math.sin(a) * lungo)
    f.parte_nuova("manico", "legno").linea(fondo[0], fondo[1], cima[0], cima[1], 3)
    nx, ny = math.sin(a), math.cos(a)
    testa_m = [(cima[0] - nx * 7 - math.cos(a) * 3, cima[1] - ny * 7 + math.sin(a) * 3),
               (cima[0] + nx * 7 - math.cos(a) * 3, cima[1] + ny * 7 + math.sin(a) * 3),
               (cima[0] + nx * 7 + math.cos(a) * 4, cima[1] + ny * 7 - math.sin(a) * 4),
               (cima[0] - nx * 7 + math.cos(a) * 4, cima[1] - ny * 7 - math.sin(a) * 4)]
    f.parte_nuova("mazza", "acciaio").poligono(testa_m)
    f.parte_nuova("braccio_a", "ferro").arto([(X(s.spalla_a[0]), Y(s.spalla_a[1])), (X(s.gomito_a[0]), Y(s.gomito_a[1])),
                                             ma], 7)
    f.parte_nuova("guanto", "acciaio").rett(ma[0] - 3, ma[1] - 3, 6, 6)
    f.taglia_a_terra(63)
    return f


PELLE_CHIARA = M("legno", ("pelle", 0), ("pelle", 1), ("pelle", 2))


def monaldo_sopra(f, p, X, Y, s, c, tx, ty, mb):
    """Monaldo dal collo in su, lo scudo e la spada (il resto e' lo scheletro di corrado)."""
    f.parte_nuova("viso", "legno").ellisse(tx, ty, 7, 7.5)
    f.parte_nuova("capelli", "acciaio").poligono([(tx - 7.5, ty + 5), (tx - 8, ty - 4), (tx - 4, ty - 8.5), (tx + 4, ty - 8.5),
                                                 (tx + 7, ty - 4), (tx, ty - 4), (tx - 2.5, ty + 1), (tx - 3, ty + 5)])
    f.parte_nuova("barba", "acciaio").poligono([(tx - 3, ty + 3), (tx + 7, ty + 3), (tx + 6, ty + 9), (tx + 2, ty + 11),
                                               (tx - 2, ty + 8)])
    f.parte_nuova("cerchio", "oro").rett(tx - 8, ty - 5, 15, 2)
    if p.occhi == "aperti":
        f.dettaglio_rett(tx + 3, ty - 1, 2, 2, "buio")
        f.dettaglio_rett(tx + 1, ty - 3, 6, 1, ("acciaio", 0))
    else:
        f.dettaglio_rett(tx + 2, ty, 4, 1, "buio")
    f.parte_nuova("scudo", "rosso").poligono([(mb[0] - 9, mb[1] - 12), (mb[0] + 6, mb[1] - 12), (mb[0] + 6, mb[1] + 3),
                                            (mb[0] - 1.5, mb[1] + 13), (mb[0] - 9, mb[1] + 3)])
    grifo = ["..##...##.", ".####.###.", "..###.##.#", "..######.#", "#######..#", "..######.#", ".#.#..###.", "...#..#.#."]
    for j, r in enumerate(grifo):
        for i, ch in enumerate(r):
            if ch == "#":
                f.dettaglio_rett(mb[0] - 6 + i, mb[1] - 8 + j, 1, 1, "buio")
    ma = (X(s.mano_a[0]), Y(s.mano_a[1]))
    if p.braccio == "basso":
        ma = (ma[0] + 5, ma[1] - 4)
    angolo = {"basso": 70, "dietro": 125, "avanti": 4, "alto": 80, "giu": 0}[p.braccio]
    if p.braccio == "giu":
        ma = (ma[0], 57)
    a = math.radians(angolo)
    ux, uy = math.cos(a), -math.sin(a)
    lungo = {"avanti": 16, "alto": 20, "basso": 26}.get(p.braccio, 20)
    f.parte_nuova("lama", "acciaio").linea(ma[0], ma[1], ma[0] + ux * lungo, ma[1] + uy * lungo, 3)
    f.parte_nuova("punta", "acciaio").linea(ma[0] + ux * lungo, ma[1] + uy * lungo, ma[0] + ux * (lungo + 3), ma[1] + uy * (lungo + 3), 1)
    f.parte_nuova("elsa", "oro").linea(ma[0] + ux * 3 - uy * 5, ma[1] + uy * 3 + ux * 5, ma[0] + ux * 3 + uy * 5, ma[1] + uy * 3 - ux * 5, 2)
    f.parte_nuova("braccio_a", "ferro").arto([(X(s.spalla_a[0]), Y(s.spalla_a[1])), (X(s.gomito_a[0]), Y(s.gomito_a[1])), ma], 6)
    f.parte_nuova("guanto", "acciaio").rett(ma[0] - 3, ma[1] - 3, 5, 5)
    f.taglia_a_terra(63)
    return f


def monaldo(nome_posa):
    return corrado(nome_posa, monaldo=True)


def berardo(nome_posa, k=1):
    return balestriere(nome_posa, k, gemello=True)


def berardino(nome_posa, k=1):
    return guerriero(nome_posa, k, gemello=True)


# Il grifo dello stendardo, 44x29: la stessa figura di GRIFO in tools/pittore_interni.py, piu' piccola (o = l'occhio).
GRIFO = """
............................#...............
............##.........#####............#...
............###.##....######...........###..
.........#########...######.###......######.
....##############..######.###.......######.
...######oo#######.######.###........######.
..######################.###.###......#####.
..###..################.###.###........####.
...#......############.###.###..........###.
..........###############.###...........###.
...........##########.##.##.##..........###.
...........#########.##.##.##...........###.
...........###########.##.#............####.
...........#######.#######..###.......####..
..........#########.####..#########..#####..
....#####.###########...#################...
...#####################################....
#.#####################################.....
######.##############################.......
#####.....##.#########################......
####..........###########.############......
.###..........####........############......
.#............####.......#############......
..............####.......####..#######......
..............####.......###....#####.......
..............####......####....###.........
.............#####......####....####........
............#######.....####....#####.......
............########...######..#######......
""".split()


def stendardo(nome_posa):
    """Il grande stendardo sul carro (atto III), 64x64: la stoffa rossa col grifo nero fra due pali, le ruote, i due
    bracieri dietro. Respira col vento (l'onda dei bordi), nel colpo si piega in avanti; caduto, i pali neri e la stoffa giu'."""
    ROSSO = M("rosso", ("vermiglio comunale", 1), ("vermiglio comunale", 2), ("vermiglio comunale", 3))
    LEGNO = M("legno", ("legno e cuoio", 0), ("legno e cuoio", 1), ("legno e cuoio", 2))
    NERO = M("nero", ("neutri", 0), ("neutri", 0), ("neutri", 1))
    FUOCO = M("fuoco", ("vermiglio comunale", 2), ("oro e bronzo", 2), ("oro e bronzo", 3))
    FERRO = M("ferro", ("neutri", 1), ("neutri", 2), ("neutri", 3))
    pal, ind, sing = palette_di([ROSSO, LEGNO, NERO, FUOCO, FERRO], [("occhio", ("oro e bronzo", 3)), ("grifo", ("neutri", 0)),
                                                                   ("piega", ("vermiglio comunale", 1))])
    f = Figura(64, pal, ind, sing)
    f.profondi = True
    i = POSA[nome_posa]
    caduto = nome_posa == "caduto"
    # quanto pende in cima (positivo verso il nemico) e la fase dell'onda, posa per posa
    pende = {"anticipa": -4, "colpo": 4, "colpito": -3, "potere": 0, "passo": 1, "slancio": 2}.get(nome_posa, 0)
    su = 1 if nome_posa == "potere" else 0
    x0, x1, cima, fondo = 7, 57, 6 - su, 47

    def piega(y):
        return pende * (fondo - y) / (fondo - cima)

    for bx in (4, 59):                                               # i bracieri, dietro
        f.parte_nuova("palo", "ferro").rett(bx - 1, 34, 2, 24)
        if not caduto:
            f.parte_nuova("fiamma", "fuoco").poligono([(bx - 2, 34), (bx + 2, 34), (bx + 2, 30), (bx + (i % 2) * 2 - 1, 24 + i % 3),
                                                      (bx - 2, 30)])
    legno = "nero" if caduto else "legno"
    for px in (x0, x1):
        alto = cima - 3 if not caduto else 28 + (px > 30) * 8
        f.parte_nuova("asta", legno).linea(px + (piega(alto) if not caduto else 0), alto, px, 50, 2)
    if not caduto:
        f.parte_nuova("stoffa", "rosso")
        for y in range(cima, fondo):
            onda = round(1.4 * math.sin((y + i * 5) / 5))
            f.rett(x0 + 1 + piega(y) + max(0, onda), y, x1 - x0 - 1 - max(0, onda) + min(0, onda), 1)
        for px in (18, 31, 44):                                      # le pieghe
            f.dettaglio_linea(px + piega(cima + 2), cima + 2, px + 1, fondo - 3, "piega")
        for j, r in enumerate(GRIFO):
            y = cima + 6 + j
            for k_, ch in enumerate(reversed(r)):                    # il grifo guarda il nemico, a destra
                if ch != ".":
                    f.dettaglio(x0 + 4 + k_ + piega(y), y, "occhio" if ch == "o" else "grifo")
    else:
        f.parte_nuova("cenere", "nero").poligono([(12, 50), (16, 44), (28, 46), (38, 42), (50, 46), (54, 50)])
        f.parte_nuova("stoffa", "rosso").poligono([(18, 50), (24, 46), (34, 47), (44, 45), (49, 50)])
    f.parte_nuova("trave", "legno").rett(4, 49, 56, 5)
    for px in (14, 32, 50):
        f.parte_nuova("ruota", "ferro").ellisse(px, 57, 5.5, 5.5)
        f.parte_nuova("mozzo", "legno").ellisse(px, 57, 3, 3)
    f.taglia_a_terra(63)
    return f


def corrado_rifatto(nome_posa):
    return corrado(nome_posa, rifatto=True)


SANTI = (("UBALDO", ubaldo), ("GIORGIO", giorgio), ("ANTONIO", antonio))
NEMICI = (("FANTE", fante), ("BALESTRIERE", balestriere), ("CORRADO", corrado), ("SPIA", spia),
          ("SPETTRO", spettro), ("GUERRIERO", guerriero), ("INFILTRATO", infiltrato), ("VALERIO", valerio),
          ("CORRADO_RIFATTO", corrado_rifatto), ("BERARDO", berardo), ("BERARDINO", berardino), ("STENDARDO", stendardo),
          ("MONALDO", monaldo))


def pose_di(pittore, nemico):
    """Le pose di una figura come righe di indici, specchiate se e' un nemico (guarda a sinistra)."""
    out = []
    for nome in POSE:
        f = pittore(nome)
        px = f.pixel(specchiata=nemico)
        if nemico:
            px = [list(reversed(r)) for r in px]
        out.append((f.palette, px))
    return out


# --- gli effetti: 32x32, quattro fotogrammi ciascuno, una palette sola -----------------------------
# Nell'ordine di Effetto in include/animazione_battaglia.h (NESSUNO escluso). Disegnati verso destra:
# quando colpisce un nemico la scena li specchia.
PALETTE_EFFETTI = [("neutri", 0), ("neutri", 0), ("pietra calcarea", 5), ("oro e bronzo", 3), ("oro e bronzo", 2),
                   ("oro e bronzo", 1), ("cotto e coppi", 4), ("vermiglio comunale", 2), ("vermiglio comunale", 1),
                   ("cielo e acqua", 4), ("cielo e acqua", 3), ("cielo e acqua", 2), ("neutri", 3), ("neutri", 2),
                   ("pietra calcarea", 3), ("pietra calcarea", 2)]
E_BIANCO, E_GIALLO, E_ORO, E_ORO_S, E_ARANCIO, E_ROSSO, E_ROSSO_S = 2, 3, 4, 5, 6, 7, 8
E_CELESTE, E_AZZURRO, E_BLU, E_GRIGIO_L, E_GRIGIO, E_POLVERE_L, E_POLVERE = 9, 10, 11, 12, 13, 14, 15
FOTOGRAMMI_EFFETTO = 4


def _tela():
    return [[0] * 32 for _ in range(32)]


def _punto(t, x, y, c):
    x, y = int(math.floor(x)), int(math.floor(y))
    if 0 <= x < 32 and 0 <= y < 32:
        t[y][x] = c


def _anello(t, cx, cy, rx, ry, c, spessore=1.0, scacchi=False):
    for y in range(32):
        for x in range(32):
            d = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if abs(d - 1) * min(rx, ry) < spessore / 2 + 0.25 and (not scacchi or (x + y) % 2 == 0):
                t[y][x] = c


def _disco(t, cx, cy, r, c, scacchi=False):
    for y in range(32):
        for x in range(32):
            if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r and (not scacchi or (x + y) % 2 == 0):
                t[y][x] = c


def scia(k):
    """Il fendente: una mezzaluna affusolata dall'alto a destra verso il basso, bianca col filo celeste, che
    corre lungo l'arco, si assottiglia e si spegne."""
    t = _tela()
    inizio, fine, spessore = [(-110, -30, 3.5), (-105, 40, 6), (-60, 70, 4), (0, 80, 2)][k]
    for g in range(inizio, fine):
        # piu' grossa verso la testa del fendente, a punta alle due estremita'
        v = (g - inizio) / (fine - inizio)
        qui = spessore * min(1, v * 1.5, (1 - v) * 4)
        a = math.radians(g)
        for r10 in range(0, int(qui * 10) + 4):
            r = 13 - r10 / 10
            colore = E_AZZURRO if r10 < 7 else (E_CELESTE if r10 < 14 or k > 1 else E_BIANCO)
            _punto(t, 14 + math.cos(a) * r, 16 + math.sin(a) * r, E_BIANCO if k == 2 and 7 <= r10 < 20 else colore)
    return t


def scintilla(k):
    """L'impatto: un lampo a croce, la stella a otto punte, i punti che volano via."""
    t = _tela()
    cx, cy = 16, 16
    if k == 0:
        for d in range(-3, 4):
            _punto(t, cx + d, cy, E_BIANCO)
            _punto(t, cx, cy + d, E_BIANCO)
        _disco(t, cx + 0.5, cy + 0.5, 1.2, E_GIALLO)
    elif k == 1:
        for i in range(8):
            a = math.radians(i * 45 + 22.5)
            lun = 9 if i % 2 == 0 else 6
            for r in range(lun):
                _punto(t, cx + 0.5 + math.cos(a) * r, cy + 0.5 + math.sin(a) * r, E_GIALLO if r > 3 else E_BIANCO)
        _disco(t, cx + 0.5, cy + 0.5, 2.5, E_BIANCO)
    else:
        r = 9 if k == 2 else 12
        for i in range(8):
            a = math.radians(i * 45 + 22.5)
            c = E_GIALLO if k == 2 else E_ORO
            _punto(t, cx + 0.5 + math.cos(a) * r, cy + 0.5 + math.sin(a) * r, c)
            if k == 2:
                _punto(t, cx + 0.5 + math.cos(a) * (r - 1), cy + 0.5 + math.sin(a) * (r - 1), E_BIANCO)
    return t


def raggio(k):
    """Il Giudizio della Verga: la colonna di luce che cade sul bersaglio, si allarga e si spegne; scintille
    d'oro ai lati. Sopra la scena ci mette i pezzi RAGGIO_ALTO, cosi' viene dal cielo."""
    t = _tela()
    largo = [2, 10, 8, 3][k]
    _colonna(t, largo, k, 0, 24 if k == 0 else 31)
    if k in (1, 2):
        _anello(t, 16, 28.5, 9 + 2 * k, 2.5, E_ORO)
        for i, (x, y) in enumerate(((6, 10), (25, 14), (8, 21), (24, 5))):
            if (i + k) % 2 == 0:
                _stella(t, x, y)
    return t


def _stella(t, x, y):
    _punto(t, x, y, E_BIANCO)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        _punto(t, x + dx, y + dy, E_GIALLO)


def _colonna(t, largo, k, y0, y1):
    for y in range(y0, y1):
        for x in range(16 - largo // 2 - 1, 16 + (largo + 1) // 2 + 1):
            bordo = x < 16 - largo // 2 or x >= 16 + (largo + 1) // 2
            if k == 3 and (x + y) % 2:
                continue
            _punto(t, x, y, E_GIALLO if bordo or abs(x - 15.5) >= largo / 3 else E_BIANCO)


def raggio_alto(k):
    """Un pezzo della colonna di luce, largo come il RAGGIO: la scena ne mette quanti servono fino al cielo."""
    t = _tela()
    _colonna(t, [2, 10, 8, 3][k], k, 0, 32)
    return t


def fiamma(k):
    """Il fuoco: tre lingue che salgono dal basso, sfasate fra i fotogrammi (il ciclo e' di quattro)."""
    t = _tela()
    for i, (x0, alto) in enumerate(((10, 14), (16, 20), (22, 12))):
        h = alto + [0, 3, -2, 1][(k + i) % 4]
        for y in range(31 - h, 31):
            v = (y - (31 - h)) / h            # 0 in punta, 1 alla base
            mezza = 1 + v * 3.5
            sbanda = math.sin((y + k * 3 + i * 5) * 0.6) * (1 - v) * 1.5
            for x in range(int(x0 - mezza + sbanda), int(x0 + mezza + sbanda) + 1):
                d = abs(x - x0 - sbanda) / mezza
                c = E_ROSSO if d > 0.7 or v < 0.15 else (E_ARANCIO if d > 0.4 or v < 0.35 else E_GIALLO)
                _punto(t, x, y, c)
    for i in range(3):                       # le faville
        _punto(t, 8 + i * 7 + k * 2 % 5, 12 - k * 3 + i * 2, E_GIALLO)
    return t


def aura(k):
    """Il Fervore: due anelli d'oro che salgono dai piedi, le scintille che salgono con loro."""
    t = _tela()
    for j in range(2):
        y = 28 - ((k * 6 + j * 12) % 24)
        r = 10 - (28 - y) * 0.15
        _anello(t, 16, y, r, 2.2, E_GIALLO if j == 0 else E_ORO, scacchi=(k == 3))
    for i in range(5):
        x = 6 + i * 5
        y = 26 - ((k * 5 + i * 7) % 26)
        _punto(t, x, y, E_BIANCO)
        _punto(t, x, y + 1, E_GIALLO)
    return t


def scudo(k):
    """L'alone azzurro del Muro e del Bastione: si apre, pulsa, si sgrana."""
    t = _tela()
    r = [8, 13, 12, 13][k]
    _anello(t, 16, 16, r * 0.75, r, E_AZZURRO, spessore=2, scacchi=(k == 3))
    _anello(t, 16, 16, r * 0.75 - 1.5, r - 1.5, E_CELESTE, spessore=1, scacchi=(k >= 2))
    if k in (1, 2):
        for dy in (-5, 0, 5):
            _punto(t, 16 + r * 0.75 - 1, 16 + dy, E_BIANCO)
    return t


def schegge(k):
    """Lo scudo che si rompe: schegge di ferro e di vermiglio che volano via dal centro."""
    t = _tela()
    for i in range(7):
        a = math.radians(i * 51 + 10)
        r = 3 + k * 4
        x, y = 16 + math.cos(a) * r, 16 + math.sin(a) * r + k * k * 0.6
        c = (E_GRIGIO_L, E_ROSSO, E_GRIGIO)[i % 3]
        _punto(t, x, y, c)
        _punto(t, x + 1, y, c)
        if k < 2:
            _punto(t, x, y + 1, c)
    if k == 0:
        _disco(t, 16.5, 16.5, 3, E_BIANCO)
    return t


def polvere(k):
    """La polvere del passo e della caduta: due sbuffi tondi, chiari in alto a sinistra, che si gonfiano, si
    staccano da terra e si rompono in batuffoli."""
    t = _tela()
    if k < 2:
        r = 2.2 + k * 1.3
        for cx in (10 - k * 2, 22 + k * 2):
            _disco(t, cx, 29 - k, r, E_POLVERE)
            _disco(t, cx - 0.7, 28.4 - k, r - 0.8, E_POLVERE_L)
    else:
        for cx, cy, r in (((5, 26, 2.2), (11, 28, 1.6), (21, 28, 1.6), (27, 26, 2.2)) if k == 2 else
                          ((3, 24, 1.2), (9, 27, 1), (23, 27, 1), (29, 24, 1.2))):
            _disco(t, cx, cy, r, E_POLVERE)
            _disco(t, cx - 0.5, cy - 0.5, r - 0.6, E_POLVERE_L)
    return t


def palla(k):
    """Il fuoco che vola, verso destra: il cuore chiaro, l'arancio, il bordo rosso e la coda che guizza."""
    t = _tela()
    for x in range(2, 19):                      # la coda, a punta
        v = (x - 2) / 17
        cy = 16 + math.sin(x * 0.7 + k * math.pi / 2) * 1.8 * (1 - v)
        for y in range(32):
            d = abs(y + 0.5 - cy)
            if d <= 0.6 + v * 5:
                _punto(t, x, y, E_ROSSO if d > v * 3.4 else (E_ARANCIO if d > v * 1.8 else E_ORO))
    _disco(t, 20, 16, 6.2, E_ROSSO)
    _disco(t, 20.5, 16, 4.8, E_ARANCIO)
    _disco(t, 21, 16, 3.4, E_GIALLO)
    _disco(t, 21.5, 15.5, 1.8, E_BIANCO)
    for i in range(3):                          # le faville
        _punto(t, (3 + i * 5 - k * 2) % 14, 9 + (i * 7 + k) % 14, E_GIALLO)
    return t


def dardo(k):
    """Il verrettone della balestra in volo, verso destra (a sinistra lo specchia il gioco): la punta di ferro,
    l'asta, le alette vermiglie; dietro, due fili d'aria che si allungano e si accorciano (k)."""
    t = _tela()
    y = 15
    for x in range(10, 23):                     # l'asta: luce sopra, ombra sotto
        _punto(t, x, y, E_POLVERE_L)
        _punto(t, x, y + 1, E_POLVERE)
    for x, dy in ((23, 0), (24, 0), (25, 0), (23, -1), (23, 2), (24, 1)):
        _punto(t, x, y + dy, E_GRIGIO_L if dy <= 0 else E_GRIGIO)
    _punto(t, 26, y, E_BIANCO)
    for x in (9, 10, 11):                       # le alette
        _punto(t, x, y - 1, E_ROSSO)
        _punto(t, x, y + 2, E_ROSSO_S)
    contorna_effetto(t)
    scia = 3 + (k % 2) * 3 + k // 2
    for x in range(8 - scia, 8):                # i fili d'aria, senza contorno: sono aria
        if (x + k) % 2 == 0:
            _punto(t, x, y - 2, E_BIANCO)
        _punto(t, x + 1, y + 3, E_GRIGIO_L if (x + k) % 3 else 0)
    return t


def affondo(k):
    """La stoccata, verso destra: una riga di luce che corre alla punta, la stella dove tocca, poi si spegne."""
    t = _tela()
    da, a, mezza = [(0, 8, 1), (0, 16, 2), (4, 18, 1), (12, 18, 0)][k]
    for x in range(da, a):
        v = (x - da) / (a - da)
        for y in range(32):
            d = abs(y - 19)                     # all'altezza della lama tesa
            if d <= mezza * v:
                _punto(t, x, y, E_BIANCO if d == 0 else E_CELESTE)
    if k in (1, 2):
        for d in range(1, 6 if k == 1 else 4):
            for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                _punto(t, 14 + sx * d, 19 + sy * d, E_GIALLO if d > 2 else E_BIANCO)
        _disco(t, 14.5, 19.5, 2.6 if k == 1 else 1.6, E_BIANCO)
    elif k == 3:
        for x, y in ((8, 13), (19, 14), (8, 25), (19, 25)):
            _punto(t, x, y, E_ORO)
    return t


def urto(k):
    """La mazzata: il lampo, la stella grande a otto punte con l'anello che si allarga, le schegge di luce."""
    t = _tela()
    if k == 0:
        _disco(t, 16, 16, 5, E_GIALLO)
        _disco(t, 16, 16, 3.5, E_BIANCO)
        return t
    if k == 1:
        for i in range(8):
            a = math.radians(i * 45)
            lun = 15 if i % 2 == 0 else 10
            for r10 in range(lun * 2):
                r = r10 / 2
                for lato in (-1, 0, 1):
                    if abs(lato) * 1.2 <= 2.2 * (1 - r / lun):
                        _punto(t, 16 + math.cos(a) * r - math.sin(a) * lato, 16 + math.sin(a) * r + math.cos(a) * lato,
                               E_BIANCO if r < lun * 0.6 else E_GIALLO)
        _disco(t, 16, 16, 5, E_BIANCO)
        return t
    r = 11 if k == 2 else 14
    _anello(t, 16, 16, r, r, E_GIALLO if k == 2 else E_ORO, spessore=2 if k == 2 else 1)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        _punto(t, 16 + math.cos(a) * (r - 4), 16 + math.sin(a) * (r - 4), E_BIANCO)
    return t


def contorna_effetto(t, colore=CONTORNO):
    """Gli effetti di luce non hanno contorno (sono luce); le schegge e la polvere si'."""
    pieni = {(x, y) for y in range(32) for x in range(32) if t[y][x]}
    for (x, y) in pieni:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = x + dx, y + dy
            if 0 <= u < 32 and 0 <= v < 32 and (u, v) not in pieni:
                t[v][u] = colore
    return t


EFFETTI = (("SCIA", scia), ("SCINTILLA", scintilla), ("RAGGIO", raggio), ("FIAMMA", fiamma), ("AURA", aura),
           ("SCUDO", scudo), ("SCHEGGE", lambda k: contorna_effetto(schegge(k))), ("POLVERE", polvere), ("DARDO", dardo),
           ("RAGGIO_ALTO", raggio_alto), ("PALLA", palla), ("AFFONDO", affondo), ("URTO", urto))


def effetti():
    """Tutti i fotogrammi degli effetti, in ordine: effetto per effetto, quattro fotogrammi ciascuno."""
    return [pittore(k) for _, pittore in EFFETTI for k in range(FOTOGRAMMI_EFFETTO)]


# --- i lampi: una palette intera dello stesso colore (il contorno resta) -----------------------------
LAMPI = (("BIANCO", ("pietra calcarea", 5), ("neutri", 3)), ("FUOCO", ("vermiglio comunale", 3), ("vermiglio comunale", 2)),
         ("LUCE", ("oro e bronzo", 3), ("oro e bronzo", 2)))


def palette_lampo(chiaro, scuro):
    """Il lampo: tutta la figura del colore chiaro, il contorno del colore scuro (si legge ancora la sagoma)."""
    return [("neutri", 0), scuro] + [chiaro] * 14


# --- la tavola di controllo --------------------------------------------------------------------------
def tavola(percorso, scala=4):
    from PIL import Image, ImageDraw
    import stile as S
    pal_stile = S.carica("palette")
    gruppi = [(n, p, False) for n, p in SANTI] + [(n, p, True) for n, p in NEMICI]
    colonne = len(POSE)
    cella = 64 * scala + 8
    im = Image.new("RGB", (colonne * cella + 120, len(gruppi) * cella + 30), (232, 226, 210))
    d = ImageDraw.Draw(im)
    for j, nome in enumerate(POSE):
        d.text((120 + j * cella + 4, 8), nome, fill=(40, 30, 30))
    for i, (nome, pittore, nemico) in enumerate(gruppi):
        d.text((6, 30 + i * cella + 20), nome.lower(), fill=(40, 30, 30))
        for j, (pal, px) in enumerate(pose_di(pittore, nemico)):
            colori = [S.rgb_di(S.colore(pal_stile, r)) for r in pal]
            for y, riga in enumerate(px):
                for x, c in enumerate(riga):
                    if c:
                        x0, y0 = 120 + j * cella + x * scala, 30 + i * cella + y * scala
                        d.rectangle([x0, y0, x0 + scala - 1, y0 + scala - 1], fill=colori[c])
    im.save(percorso)


if __name__ == "__main__":
    tavola(sys.argv[1] if len(sys.argv) > 1 else "tavola_sagome.png")
