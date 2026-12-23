#!/usr/bin/env python3
"""I monumenti disegnati in pixel, con la sola palette dei fondali (PALETTE_FONDALI di genera_mondo.py).

Ogni edificio posato dal generatore ha la sua tela: larghezza x altezza in tile, 8 pixel per tile,
vista dall'alto in 3/4 come il resto del mondo. La facciata vista di fronte sta sul lato basso
quando facciata_lato_schermo = basso (o quando il monumento ha una facciata da mostrare e il
censimento non da' il lato); sopra c'e' il tetto con la gronda; un fianco, se la facciata e' a
sinistra o a destra, e' la striscia di quel lato. Il generatore taglia la tela in tile 8x8 e li
mette in comune con il suolo dell'area: i moduli ripetuti (conci, coppi, finestre uguali) diventano
lo stesso tile.

Ogni pittore annota gli elementi che disegna (archi, portali, merli...): genera_mondo.py li
confronta con REQUISITI e rifiuta un monumento canonico a cui manca un elemento.

Indici della palette: 1 contorno, 2..5 pietra calcarea dalla piu' scura alla piu' chiara, 6..9
cotto e coppi, 10 e 11 verde, 12 e 13 cielo e acqua, 14 e 15 legno.
"""
from collections import Counter

import pittore_citta as PC

PALETTE_RIF = PC.PALETTE_BASE      # indice di sempre -> (rampa, tono)

CONTORNO, PIETRA_SCURA, PIETRA, PIETRA_CHIARA, PIETRA_LUCE = 1, 2, 3, 4, 5
COTTO_SCURO, COTTO, COTTO_CHIARO, COTTO_LUCE = 6, 7, 8, 9
VERDE_SCURO, VERDE = 10, 11
ACQUA_SCURA, ACQUA = 12, 13
LEGNO_SCURO, LEGNO = 14, 15

# Elementi che ogni monumento canonico del primo lotto deve avere sulla tela.
REQUISITI = {
    "consoli": {"finestra_arco": 6, "lesena": 5, "portale_gotico": 1, "bifora": 2, "merlatura": 1,
                "campanile_vela": 1},
    "pretorio": {"facciata": 1, "portale": 1, "finestra_arco": 4},
    "bargello": {"portale": 1, "porta_del_morto": 1},
    "san_domenico": {"facciata_incompiuta": 1, "portale": 1},
    "basilica": {"scalinata": 1, "portale": 1},
    "teatro_romano": {"gradinate": 1},
}

# Il lato della facciata quando il censimento non lo da': i monumenti che si riconoscono dal fronte.
FACCIATA_DI_DEFAULT = {"san_domenico": "basso", "basilica": "basso"}

# Tinte della pietra: (conci, giunti, luce). Variano da monumento a monumento.
TINTE = [(PIETRA_CHIARA, PIETRA, PIETRA_LUCE), (PIETRA, PIETRA_SCURA, PIETRA_CHIARA),
         (PIETRA_LUCE, PIETRA_CHIARA, PIETRA_LUCE)]


VUOTI_BUI = (CONTORNO, LEGNO_SCURO, ("neutri", 0))


# Il muro dei monumenti: chiaro, un tono sopra il selciato. Coi conci medi (il motivo "muro") le grandi facciate cieche
# (Duomo, San Domenico, San Francesco) avevano gli stessi toni della strada e sembravano una piazza (23 dic 2026).
MURO_MEDIO = "muro_chiaro"


class Tela:
    def __init__(self, w, h, fondo=COTTO):
        self.w, self.h = w * 8, h * 8
        self.px = [[fondo] * self.w for _ in range(self.h)]
        self.elementi = Counter()
        self.vani = []          # (x0, y0, x1, y1) di ogni arco buio: finestre e portali (tests/test_aperture.py)

    def punto(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rett(self, x0, y0, w, h, c):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.punto(x, y, c)

    def conci(self, x0, y0, w, h, tinta, passo=8):
        """Muro di conci irregolari (STANDARD_GRAFICO F2, pezzo EDI): il motivo del muro di
        tools/pittore_citta.py a coordinate della tela, file di 3-4 pixel e conci di 5-10, il giunto nel tono
        d'ombra; la tinta sceglie il motivo chiaro (pietra luce o chiara) o quello medio."""
        nome = "muro_chiaro" if tinta[0] in (PIETRA_CHIARA, PIETRA_LUCE) else MURO_MEDIO
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.punto(x, y, PC.colore_suolo(nome, x, y))

    def coppi(self, x0, y0, w, h, scuro=COTTO_SCURO):
        """Tetto di coppi visto dall'alto: canali verticali, luce a sinistra del colmo."""
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.punto(x, y, scuro if y % 4 == 3 else [COTTO_LUCE, COTTO_CHIARO, COTTO, scuro][x % 4])

    def falde(self, x0, y0, w, h):
        """Tetto di un monumento: due falde di coppi con il colmo lungo l'asse lungo (F1, il pennello dei tetti di
        tools/pittore_citta.py), piu' chiaro delle case intorno perche' il monumento e' piu' alto."""
        if w <= 0 or h <= 0:
            return
        PC.dipingi_tetto(self, x0, x0 + w - 1, y0, y0 + h - 1, 3, w * 31 + h, gronda=False, verticale=w < h)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            v = self.px[y][x]
            return PALETTE_RIF[v] if isinstance(v, int) else v
        return None

    def contorno(self):
        """Il bordo del monumento non e' piu' una riga nera (STANDARD_GRAFICO P2): lo fa il contorno selettivo di
        tools/pittore_citta.py, nel tono scuro del materiale, dove il monumento tocca il suolo o le case."""
        self.elementi["contorno"] += 1

    def gronda(self, x0, y, w):
        """La gronda: il bordo del tetto, un tono scuro, e sotto l'ombra sul muro (L4), mai nera (C4)."""
        self.rett(x0, y, w, 1, ("cotto e coppi", 2))
        self.rett(x0, y + 1, w, 1, ("cotto e coppi", 0))
        self.rett(x0, y + 2, w, 2, ("pietra calcarea", 1))

    def arco(self, x0, y0, w, h, vuoto=CONTORNO, cornice=PIETRA_LUCE):
        """Apertura ad arco a tutto sesto (finestra o portale)."""
        if vuoto in VUOTI_BUI:
            self.vani.append((x0, y0, x0 + w - 1, y0 + h - 1))
        r = w // 2
        for y in range(h):
            for x in range(w):
                dx = x - (w - 1) / 2
                if y < r and dx * dx + (r - y) ** 2 > r * r:
                    continue
                bordo = x in (0, w - 1) or (y < r and dx * dx + (r - y) ** 2 > (r - 1) ** 2)
                self.punto(x0 + x, y0 + y, cornice if bordo else vuoto)

    def arco_acuto(self, x0, y0, w, h, vuoto=LEGNO_SCURO, cornice=PIETRA_LUCE):
        """Arco gotico: due archi che si incontrano in punta."""
        if vuoto in VUOTI_BUI:
            self.vani.append((x0, y0, x0 + w - 1, y0 + h - 1))
        for y in range(h):
            for x in range(w):
                rientro = max(0, (w // 2) - (y * w) // max(1, w)) if y < w // 2 else 0
                if x < rientro or x >= w - rientro:
                    continue
                bordo = x in (rientro, w - 1 - rientro) or y == 0
                self.punto(x0 + x, y0 + y, cornice if bordo else vuoto)

    def merli(self, x0, y0, w, tinta):
        """Merlatura guelfa: denti di 4 pixel ogni 8."""
        concio, giunto, luce = tinta
        for x in range(x0, x0 + w):
            dente = (x - x0) % 8 < 4
            for y in range(y0, y0 + 8):
                if y - y0 < 4 and not dente:
                    continue
                self.punto(x, y, luce if (x - x0) % 8 == 0 else concio)
        self.rett(x0, y0 + 7, w, 1, giunto)

    def tagli(self):
        """La tela in tile 8x8, per righe di tile."""
        return [[[self.px[ty * 8 + y][tx * 8:tx * 8 + 8] for y in range(8)] for tx in range(self.w // 8)]
                for ty in range(self.h // 8)]


def altezza_facciata(h, altezza_m=None, minimo=3):
    """Righe di tile della facciata in 3/4: un terzo dell'altezza vera, entro l'impronta."""
    if altezza_m:
        return max(minimo, min(h - 3, int(round(altezza_m / 1.5 / 3))))
    return max(minimo, min(h - 3, int(round(h * 0.4))))


def portale_in_scala(t, cx, base, cima_libera, largo=16, alto=28):
    """M2: il portale frontale in scala col giocatore (alto 22-24 pixel): 28 pixel, o fin dove la facciata lo
    lascia (sotto finestre e occhi, 'cima_libera'), largo 2 celle (16 pixel, quanto il portale aperto degli
    interni). Ritorna l'altezza; i test vogliono almeno 26."""
    hp = max(8, min(alto, base - cima_libera))
    if abs(cx - t.w / 2) <= 8:
        # il portale al centro sta sulle due celle 'd' del generatore (w//2 - 1 e w//2): li' si entra
        cx = (t.w // 16) * 8
    x0 = cx - largo // 2
    t.arco(x0, base - hp, largo, hp, LEGNO_SCURO)
    # chiuso: due battenti di assi chiare, la fessura in mezzo, due bandelle di ferro. Un vano marrone liscio non si
    # capiva se era aperto (23 dic 2026). Dove si entra davvero lo riapre pittore_interni.apri_portali
    for y in range(base - hp + 1, base - 1):
        for x in range(x0 + 1, x0 + largo - 1):
            if t.px[y][x] != LEGNO_SCURO:
                continue
            u = x - x0
            if u == largo // 2:
                t.px[y][x] = CONTORNO
            elif (base - y) % 11 not in (5, 6) and u % 3 != (0 if u < largo // 2 else 2):
                t.px[y][x] = LEGNO
    # la stanga di traverso: chiuso, si vede da lontano
    if hp >= 20:
        for x in range(x0 + 1, x0 + largo - 1):
            for y, c in ((base - 13, LEGNO), (base - 12, LEGNO), (base - 11, CONTORNO)):
                t.px[y][x] = c
    return hp


def tetto_e_facciata(t, w, h, fh, tinta):
    """Tetto a falde sopra, gronda, facciata di conci sotto: la base comune."""
    t.falde(0, 0, w * 8, (h - fh) * 8)
    t.gronda(0, (h - fh) * 8 - 3, w * 8)
    t.conci(0, (h - fh) * 8, w * 8, fh * 8, tinta)


# --- primo lotto -------------------------------------------------------------------------------

def consoli(w, h, info):
    """Palazzo dei Consoli (giro 1 della fedelta', 5 nov 2026). I tratti che lo fanno riconoscere, presi da
    it.wikipedia e dal metodo dei landmark (silhouette e proporzioni esagerate, pochi segni unici):
    - e' il piu' alto della piazza: la facciata prende quasi tutta l'impronta, il tetto e' una striscia;
    - la merlatura guelfa sostenuta da archetti ogivali, in alto su tutto il fronte;
    - il campanile del Campanone che sporge sopra il tetto, sull'angolo, con la cella della campana;
    - sei finestre a tutto sesto a coppie fra lesene; marcapiano;
    - il portale gotico con la lunetta affrescata fra due bifore, rialzato su una scalinata a ventaglio."""
    t = Tela(w, h)
    tinta = TINTE[0]
    largo, base = w * 8, h * 8
    fh = max(altezza_facciata(h, info.get("altezza_m")), h - 4)
    tetto_e_facciata(t, w, h, fh, tinta)
    y0 = (h - fh) * 8
    # coronamento: archetti ogivali sotto i merli (la merlatura sporge di poco dal muro: ombra sotto)
    t.merli(0, y0, largo, tinta)
    for x in range(0, largo - 5, 6):
        t.arco_acuto(x + 1, y0 + 8, 5, 4, PIETRA_SCURA, PIETRA_LUCE)
    t.rett(0, y0 + 12, largo, 1, PIETRA)
    t.elementi["merlatura"] += 1
    t.elementi["archetti"] += 1
    # il campanile del Campanone sull'angolo sinistro: torre che sale sopra il tetto, cella ad arco, merli
    cx, cw = 8, 24
    t.conci(cx, 6, cw, y0 - 6, tinta)
    t.rett(cx + cw - 2, 6, 2, y0 - 6, PIETRA)          # L1: il lato destro in ombra
    t.merli(cx, 0, cw, tinta)
    t.arco(cx + 7, 12, 10, 14, CONTORNO)
    t.rett(cx + 10, 18, 4, 5, ("oro e bronzo", 2))        # la campana nella cella
    t.rett(cx + 11, 17, 2, 1, ("oro e bronzo", 3))
    t.elementi["campanile_vela"] += 1
    # lesene: tre campate
    alto_f = base - y0
    for k in range(6):
        x = min((largo * k) // 5 if k < 5 else largo - 4, largo - 4)
        t.rett(x, y0 + 13, 4, alto_f - 13, PIETRA_LUCE)
        t.rett(x + 3, y0 + 13, 1, alto_f - 13, PIETRA)
    t.elementi["lesena"] += 5
    # piano alto: 6 finestre a tutto sesto, a coppie
    piano = y0 + 18
    alte = max(20, min(32, (alto_f - 66) // 2))
    campata = largo / 3
    for c in range(3):
        mezzo = int(campata * c + campata / 2)
        for k in (-1, 1):
            t.arco(mezzo + (k * 9) - (6 if k < 0 else -3) - 3, piano, 12, alte, CONTORNO)
            t.elementi["finestra_arco"] += 1
    # cornice marcapiano
    terra = piano + alte + 5
    t.rett(0, terra - 3, largo, 3, PIETRA_LUCE)
    t.rett(0, terra, largo, 1, PIETRA_SCURA)
    # scalinata a ventaglio: gradini a semicerchio che si allargano verso la piazza
    gradini, alzata = 5, 3
    cxp = (t.w // 16) * 8
    for g in range(gradini):
        y = base - (gradini - g) * alzata
        mezza = 16 + g * 5
        t.rett(cxp - mezza, y, 2 * mezza, alzata - 1, PIETRA_LUCE)
        t.rett(cxp - mezza, y + alzata - 1, 2 * mezza, 1, PIETRA)
        t.rett(cxp - mezza, y, 2, alzata, PIETRA_CHIARA)
    t.elementi["scalinata_ventaglio"] += 1
    soglia = base - gradini * alzata
    # portale gotico rialzato, strombato come quello del Duomo (custode visivo, 5 nov): tre ghiere di pietra
    # digradanti, la lunetta di pietra chiara sopra il vano e l'architrave
    alto_p = min(soglia - terra - 2, 40)
    for k, c in enumerate((PIETRA_LUCE, PIETRA_CHIARA, PIETRA)):
        t.arco_acuto(cxp - 14 + 2 * k, soglia - alto_p + 2 * k, 28 - 4 * k, alto_p - 2 * k, c, c)
    t.arco_acuto(cxp - 8, soglia - alto_p + 6, 16, alto_p - 6)
    t.arco_acuto(cxp - 6, soglia - alto_p + 8, 12, 9, PIETRA_CHIARA, PIETRA_CHIARA)   # lunetta
    t.rett(cxp - 7, soglia - alto_p + 17, 14, 1, PIETRA_LUCE)                            # architrave
    t.elementi["portale_gotico"] += 1
    t.elementi["lunetta"] += 1
    hb = max(12, min(alto_p - 8, 30))
    for mezzo in (largo // 4, 3 * largo // 4):
        t.arco(mezzo - 11, soglia - hb - 4, 10, hb, CONTORNO)
        t.arco(mezzo + 1, soglia - hb - 4, 10, hb, CONTORNO)
        t.rett(mezzo - 1, soglia - hb - 4, 2, hb, PIETRA_LUCE)
        t.elementi["bifora"] += 1
    t.contorno()
    return t


def pretorio(w, h, info):
    """Pretorio: col nord in alto (4 nov 2026) la facciata si disegna verso il basso, sulla piazza: il
    palazzo gotico rimasto a meta', conci grezzi, due file di finestre ad arco e il portale al centro.
    Con la facciata in alto (il vecchio orientamento) se ne vede il retro, tetto e muro."""
    t = Tela(w, h)
    if info.get("faccia", "basso") == "basso":
        fh = altezza_facciata(h, info.get("altezza_m"), 5)
        tetto_e_facciata(t, w, h, fh, TINTE[1])
        y0, largo, base = (h - fh) * 8, w * 8, h * 8
        # il bordo alto irregolare: il palazzo non fu mai finito
        for x in range(largo):
            for y in range(y0, y0 + (x * 5 + (x // 7) * 3) % 5):
                t.punto(x, y, COTTO)
        centro = (w // 2) * 8
        for k, y in enumerate((y0 + 8, y0 + 8 + max(14, fh * 8 // 3))):
            if y + 12 > base - 30:
                break
            for fx in range(12, largo - 12, 24):
                if k == 1 and abs(fx - centro) < 18:
                    continue
                t.arco(fx - 4, y, 8, 12, CONTORNO)
                t.elementi["finestra_arco"] += 1
        portale_in_scala(t, centro, base, y0 + 10)
        t.elementi["portale"] += 1
        t.elementi["facciata"] += 1
        t.contorno()
        return t
    t.falde(0, 0, w * 8, (h - 2) * 8)
    t.gronda(0, (h - 2) * 8 - 3, w * 8)
    t.conci(0, (h - 2) * 8, w * 8, 16, TINTE[1])
    t.elementi["retro"] += 1
    t.contorno()
    return t


def bargello(w, h, info):
    """Bargello: stretto e alto, frontale; il portale e accanto la porta del morto, stretta e rialzata."""
    t = Tela(w, h)
    tinta = TINTE[2]
    # col nord in alto l'impronta e' bassa (6 righe): la facciata prende quasi tutto, il tetto e' una gronda
    fh = max(min(6, h - 1), min(h - 2, h * 6 // 10))
    tetto_e_facciata(t, w, h, fh, tinta)
    y0 = (h - fh) * 8
    largo = w * 8
    hf = max(6, min(14, fh * 8 - 32))   # le finestre si accorciano perche' il portale resti di 26 pixel
    for k in range(2):
        t.arco(largo // 2 - 17 + k * 22, y0 + 3, 12, hf, CONTORNO)
        # giro 2: la finestra centinata, col davanzale su una mensola di pietra
        t.rett(largo // 2 - 18 + k * 22, y0 + 3 + hf, 14, 1, PIETRA_LUCE)
        t.rett(largo // 2 - 14 + k * 22, y0 + 4 + hf, 6, 1, PIETRA_SCURA)
    t.elementi["finestra_centinata"] += 1
    # le cornici marcapiano che dividono i piani, a tutta larghezza
    for y in (y0 + 1, y0 + 6 + hf):
        t.rett(0, y, largo, 1, PIETRA_LUCE)
        t.rett(0, y + 1, largo, 1, PIETRA)
    t.elementi["marcapiano"] += 2
    base = y0 + fh * 8
    portale_in_scala(t, largo // 2 - 4, base, y0 + 5 + hf)
    t.elementi["portale"] += 1
    t.arco(largo // 2 + 7, base - 24, 8, 16, LEGNO)
    t.rett(largo // 2 + 7, base - 8, 8, 8, PIETRA_SCURA)
    t.elementi["porta_del_morto"] += 1
    t.contorno()
    return t


def san_domenico(w, h, info):
    """San Domenico: la facciata incompiuta, muratura grezza con il bordo alto irregolare e brani di
    cotto, un portale e l'occhio."""
    t = Tela(w, h)
    tinta = TINTE[1]
    fh = altezza_facciata(h, None, 5)
    tetto_e_facciata(t, w, h, fh, tinta)
    y0 = (h - fh) * 8
    largo = w * 8
    for x in range(largo):
        dente = (6, 2, 4, 8, 3, 7, 2, 5)[(x // 6) % 8]    # a corsi di mattoni: a punte sembrava vernice colata
        for y in range(y0, y0 + dente):
            t.punto(x, y, COTTO)
    for k in range(0, largo, 24):
        t.rett(k + 4, y0 + 16, 8, 8, COTTO_CHIARO)
    t.elementi["facciata_incompiuta"] += 1
    t.arco(largo // 2 - 6, y0 + 12, 12, 12, CONTORNO)
    base = y0 + fh * 8
    portale_in_scala(t, largo // 2, base, y0 + 26)
    t.elementi["portale"] += 1
    t.contorno()
    return t


def basilica(w, h, info):
    """Basilica di Sant'Ubaldo: in basso la scalinata larga, sopra la facciata con il portale."""
    t = Tela(w, h)
    tinta = TINTE[0]
    fh = altezza_facciata(h, None, 6)
    tetto_e_facciata(t, w, h, fh, tinta)
    largo = w * 8
    base = h * 8
    for k in range(4):
        y = base - 16 + k * 4
        t.rett(0, y, largo, 3, PIETRA_LUCE)
        t.rett(0, y + 3, largo, 1, PIETRA)
    t.elementi["scalinata"] += 1
    t.arco(largo // 2 - 8, base - 16 - 26, 16, 26, LEGNO_SCURO)
    t.elementi["portale"] += 1
    t.arco(largo // 2 - 5, (h - fh) * 8 + 8, 10, 10, CONTORNO)
    t.contorno()
    return t


def teatro_romano(w, h, info):
    """Teatro Romano: le gradinate a semicerchio sul prato, aperte verso la scena."""
    t = Tela(w, h, VERDE)
    for y in range(t.h):
        for x in range(t.w):
            if (x * 3 + y * 5) % 13 == 0:
                t.punto(x, y, VERDE_SCURO)
    cx, cy = t.w // 2, t.h - 8
    r_esterno = min(t.w // 2 - 2, t.h - 16)
    r_interno = r_esterno // 3
    for y in range(t.h):
        for x in range(t.w):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if y <= cy and r_interno <= d <= r_esterno:
                anello = int(d) % 6
                t.punto(x, y, PIETRA_LUCE if anello < 3 else (PIETRA if anello < 5 else PIETRA_SCURA))
    t.rett(cx - r_esterno, cy, 2 * r_esterno, 4, PIETRA_SCURA)
    t.elementi["gradinate"] += 1
    return t


# --- gli altri, per ruolo ------------------------------------------------------------------------

def ruolo(nome):
    n = nome.lower()
    if any(p in n for p in ("porta", "torre")):
        return "porta"
    if any(p in n for p in ("chiesa", "san ", "santa ", "sant'", "basilica", "cattedrale", "duomo", "eremo")):
        return "chiesa"
    return "palazzo"


def generico(mid, nome, w, h, faccia, n):
    """Tetto distinto e muro di pietra con la porta; tinta e tetto cambiano con il ruolo."""
    r = ruolo(nome)
    tinta = TINTE[n % len(TINTE)]
    t = Tela(w, h)
    # M2: la facciata frontale alta almeno 4 tile, perche' il portone sia di 26-28 pixel
    fh = 2 if faccia != "basso" else max(2, min(h - 1, max(4, h // 3)))
    if r == "porta":
        t.conci(0, 0, w * 8, h * 8, tinta)
        t.merli(0, 0, w * 8, tinta)
        t.elementi["merlatura"] += 1
    elif r == "chiesa":
        # tetto a capanna: due falde, colmo al centro dell'asse lungo
        lungo_orizzontale = w >= h
        PC.dipingi_tetto(t, 0, w * 8 - 1, 0, (h - fh) * 8 - 1, 3, w * 7 + h, gronda=False,
                         verticale=not lungo_orizzontale)
    else:
        t.falde(0, 0, w * 8, (h - fh) * 8)
    if r != "porta":
        t.gronda(0, (h - fh) * 8 - 3, w * 8)
        t.conci(0, (h - fh) * 8, w * 8, fh * 8, tinta)
    if faccia == "basso":
        largo = w * 8
        # M2: il portone in scala col giocatore (alto 22-24): 28 pixel, o quanto la facciata permette
        ap = portale_in_scala(t, largo // 2, h * 8, (h - fh) * 8 + 4, largo=16 if largo >= 24 else 10)
        t.elementi["porta"] += 1
        if r == "chiesa" and fh * 8 - ap >= 12:
            # la finestra sopra il portone, se c'e' posto
            t.arco(largo // 2 - 4, (h - fh) * 8 + 3, 8, 8, CONTORNO)
    elif faccia in ("sinistra", "destra"):
        x = 0 if faccia == "sinistra" else w * 8 - 8
        t.conci(x, 0, 8, h * 8, tinta)
        for y in range(8, h * 8 - 16, 24):
            t.arco(x + 2, y, 4, 8, CONTORNO)
        t.arco(x + 1, (h * 8) // 2 - 7, 6, 14, LEGNO_SCURO)
        t.elementi["porta"] += 1
    t.elementi["tetto_" + r] += 1
    t.contorno()
    return t


def fontana_dei_matti(w, h):
    """La Fontana dei Matti vista dall'alto: vasca di pietra, acqua, il fusto al centro."""
    t = Tela(w, h, PIETRA)
    cx, cy = t.w / 2 - 0.5, t.h / 2 - 0.5
    r = min(t.w, t.h) / 2
    for y in range(t.h):
        for x in range(t.w):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            c = PIETRA if d > r else (PIETRA_LUCE if d > r - 2 else (ACQUA if (x + y) % 5 else ACQUA_SCURA))
            if d < 3:
                c = PIETRA_CHIARA
            t.punto(x, y, c)
    t.elementi["vasca"] += 1
    return t


PITTORI = {"consoli": consoli, "pretorio": pretorio, "bargello": bargello, "san_domenico": san_domenico,
           "basilica": basilica, "teatro_romano": teatro_romano}


def dipingi(mid, nome, w, h, faccia, info, n):
    """La tela del monumento mid, larga w e alta h tile."""
    if mid in PITTORI:
        return PITTORI[mid](w, h, dict(info, faccia=faccia))
    return generico(mid, nome, w, h, faccia, n)


def elementi_mancanti(mid, elementi):
    """Gli elementi richiesti che la tela non ha (vuoto: tutto c'e')."""
    return {k: v for k, v in REQUISITI.get(mid, {}).items() if elementi.get(k, 0) < v}


def facciata_di_lato(t, w, h, lato, tinta, larga=3):
    """Tetto a falde e, sul lato sinistro o destro, la facciata vista di scorcio: una striscia di conci
    larga 'larga' tile. Ritorna (x0, larghezza in pixel) della striscia."""
    t.falde(0, 0, w * 8, h * 8)
    x0 = 0 if lato == "sinistra" else (w - larga) * 8
    t.conci(x0, 0, larga * 8, h * 8, tinta)
    # il muro di scorcio: verso sinistra prende la luce (L1), verso destra sta in ombra; la gronda lo separa
    # dal tetto con un tono scuro, non nero (C4, L3)
    if lato == "sinistra":
        for y in range(h * 8):
            t.punto(x0, y, ("pietra calcarea", 5))
        t.rett(x0 + larga * 8 - 2, 0, 1, h * 8, ("cotto e coppi", 2))
        t.rett(x0 + larga * 8 - 1, 0, 1, h * 8, ("cotto e coppi", 0))
    else:
        for y in range(h * 8):
            for x in range(x0, x0 + larga * 8):
                c = t.get(x, y)
                if c and c[0] == "pietra calcarea":
                    t.punto(x, y, ("pietra calcarea", max(1, c[1] - 1)))
        t.rett(x0, 0, 1, h * 8, ("cotto e coppi", 0))
    return x0, larga * 8


def solo_retro(t, w, h, tinta):
    """La facciata guarda in alto: si vedono il tetto e il muro di dietro."""
    t.falde(0, 0, w * 8, (h - 2) * 8)
    t.gronda(0, (h - 2) * 8 - 3, w * 8)
    t.conci(0, (h - 2) * 8, w * 8, 16, tinta)
    t.elementi["retro"] += 1


# --- secondo lotto -----------------------------------------------------------------------------

def rosone(t, cx, cy, r):
    """Il rosone: cerchio di pietra con i raggi."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= r:
                raggio = (x - cx) * (y - cy) == 0 or abs(x - cx) == abs(y - cy)
                t.punto(x, y, PIETRA_LUCE if d > r - 1.5 or raggio else CONTORNO)


def duomo(w, h, info):
    """Duomo: facciata semplice con il portale a sesto acuto e il rosone sopra. La facciata guarda la
    via in salita: di fronte in basso, o di scorcio a sinistra o a destra."""
    t = Tela(w, h)
    tinta = TINTE[1]
    faccia = info.get("faccia", "basso")
    if faccia == "alto":
        solo_retro(t, w, h, tinta)
        t.contorno()
        return t
    if faccia in ("sinistra", "destra"):
        x0, larga = facciata_di_lato(t, w, h, faccia, tinta)
        mezzo = h * 8 // 2
        t.arco_acuto(x0 + larga // 2 - 8, mezzo, 16, 24)
        rosone(t, x0 + larga // 2, mezzo - 14, 7)
    else:
        fh = altezza_facciata(h, None, 6)
        tetto_e_facciata(t, w, h, fh, tinta)
        largo, base = w * 8, h * 8
        # portale strombato alla scala dei Consoli e del Bargello (custode visivo, 4 nov): tre ghiere
        # digradanti, la lunetta chiara, i battenti chiusi (il Duomo si apre piu' avanti) e lo scalino
        cx = largo // 2
        for k, c in enumerate((PIETRA_LUCE, PIETRA_CHIARA, PIETRA)):
            t.arco_acuto(cx - 15 + 2 * k, base - 36 + 2 * k, 30 - 4 * k, 34 - 2 * k, c, c)
        t.arco_acuto(cx - 9, base - 30, 18, 28, LEGNO_SCURO, PIETRA_LUCE)
        t.arco_acuto(cx - 7, base - 28, 14, 9, PIETRA_CHIARA, PIETRA_CHIARA)   # lunetta
        t.rett(cx - 8, base - 19, 16, 1, PIETRA_LUCE)                            # architrave
        for x in range(cx - 7, cx + 8):
            for y in range(base - 18, base - 2):
                t.punto(x, y, LEGNO_SCURO if x in (cx - 7, cx, cx + 7) or x % 3 == 0 else LEGNO)
        t.rett(cx - 17, base - 2, 34, 1, PIETRA_LUCE)                            # scalino
        t.rett(cx - 18, base - 1, 36, 1, PIETRA_CHIARA)
        # giro 5 della fedelta' (it.wikipedia): sopra il portale la grande finestra attorniata da cinque
        # bassorilievi (i simboli dei quattro evangelisti e l'Agnus Dei): quattro formelle agli angoli e una in cima
        ry = (h - fh) * 8 + 16
        rosone(t, cx, ry, 10)
        for dx, dy in ((-18, -9), (14, -9), (-18, 5), (14, 5), (-2, -17)):
            t.rett(cx + dx, ry + dy, 5, 5, PIETRA_LUCE)
            t.rett(cx + dx + 1, ry + dy + 1, 3, 3, PIETRA)
            t.punto(cx + dx + 2, ry + dy + 2, PIETRA_CHIARA)
        t.elementi["bassorilievi"] += 5
        # la robusta torre campanaria medievale accanto alla chiesa, che sale sopra il tetto (silhouette)
        tx, tw = largo - 40, 24
        t.conci(tx, 4, tw, (h - fh) * 8 - 4, TINTE[0])
        t.rett(tx + tw - 2, 4, 2, (h - fh) * 8 - 4, PIETRA)
        t.merli(tx, 0, tw, TINTE[0])
        t.arco(tx + 3, 12, 8, 12, CONTORNO)
        t.arco(tx + 13, 12, 8, 12, CONTORNO)
        t.rett(tx + 2, 25, tw - 4, 1, PIETRA_LUCE)
        t.elementi["campanile"] += 1
    t.elementi["portale_acuto"] += 1
    t.elementi["rosone"] += 1
    t.contorno()
    return t


def ducale(w, h, info):
    """Palazzo Ducale: dall'alto il cortile rinascimentale, con il portico su quattro lati. Con la
    facciata di lato (sinistra o destra) si vede di scorcio il fronte sulla stradina del Duomo:
    le finestre regolari a cornice di pietra e il portale."""
    t = Tela(w, h)
    faccia = info.get("faccia")
    spostamento = 0
    if faccia in ("sinistra", "destra"):
        x0, larga = facciata_di_lato(t, w, h, faccia, TINTE[2])
        for y in range(12, h * 8 - 12, 14):
            t.rett(x0 + larga // 2 - 4, y - 1, 8, 10, PIETRA_LUCE)
            t.rett(x0 + larga // 2 - 3, y, 6, 8, CONTORNO)
        t.arco(x0 + larga // 2 - 5, h * 4 - 8, 10, 16, LEGNO_SCURO)
        t.elementi["facciata"] += 1
        spostamento = (larga // 2) * (1 if faccia == "sinistra" else -1)
    else:
        t.falde(0, 0, w * 8, (h - 2) * 8)
        t.gronda(0, (h - 2) * 8 - 3, w * 8)
        t.conci(0, (h - 2) * 8, w * 8, 16, TINTE[2])
        # il fronte di dietro non resta una banda liscia (F3): finestre basse a cornice di pietra
        for x in range(6, w * 8 - 10, 16):
            t.rett(x - 1, (h - 2) * 8 + 3, 7, 9, PIETRA_LUCE)
            t.rett(x, (h - 2) * 8 + 4, 5, 6, PIETRA_SCURA)
            t.rett(x, (h - 2) * 8 + 4, 5, 1, CONTORNO)
            t.rett(x - 2, (h - 2) * 8 + 12, 9, 1, PIETRA_CHIARA)
        t.elementi["finestre_retro"] += 1
    cw, ch = (w * 8) * 2 // 5, (h * 8) * 2 // 5
    cx0, cy0 = (w * 8 - cw) // 2 + spostamento, (h * 8 - ch) // 2
    cortile_ducale(t, cx0, cy0, cw, ch)
    t.elementi["cortile"] += 1
    t.contorno()
    return t


def cortile_ducale(t, x0, y0, cw, ch):
    """Il cortile d'onore del Ducale (giro 5 della fedelta'): visto dall'alto in 3/4 si vede in piedi la parete di
    fondo, col portico ad archi su colonne di pietra serena (grigia) e sopra il piano nobile di mattoni con le
    finestre fra le lesene; ai lati i portici di scorcio (le colonne in fila); in mezzo il lastrico chiaro."""
    serena, serena_luce, serena_ombra = PIETRA, PIETRA_CHIARA, PIETRA_SCURA
    # il bordo del tetto intorno, nel tono scuro del cotto (niente nero: P2)
    t.rett(x0 - 3, y0 - 3, cw + 6, ch + 6, COTTO_SCURO)
    t.rett(x0 - 1, y0 - 1, cw + 2, ch + 2, ("cotto e coppi", 1))
    for y in range(y0, y0 + ch):
        for x in range(x0, x0 + cw):
            t.punto(x, y, PC.colore_suolo("lastrico", x, y))
    # la parete di fondo: piano nobile di mattoni (meta' alta) e portico (meta' bassa)
    alta = min(40, ch // 2)
    nobile = alta * 2 // 5
    for y in range(y0, y0 + nobile):
        for x in range(x0, x0 + cw):
            t.punto(x, y, COTTO_CHIARO if (y % 3 and (x + (y // 3) * 3) % 6) else COTTO)
    passo = 12
    campate = (cw - 2) // passo
    inizio = x0 + (cw - campate * passo) // 2
    for x in range(inizio, inizio + campate * passo, passo):
        t.rett(x + 3, y0 + 2, 6, nobile - 5, serena_luce)          # la cornice della finestra
        t.rett(x + 4, y0 + 3, 4, nobile - 7, CONTORNO)
        t.rett(x, y0, 1, nobile, serena)                           # le lesene
    t.rett(x0, y0 + nobile - 2, cw, 2, serena_luce)                 # la cornice fra i piani
    t.rett(x0, y0 + nobile, cw, alta - nobile, PIETRA_SCURA)       # il buio del portico
    for x in range(inizio, inizio + campate * passo, passo):
        t.arco(x + 1, y0 + nobile + 1, passo - 2, alta - nobile - 1, PIETRA_SCURA, serena_luce)
        t.rett(x, y0 + nobile, 2, alta - nobile, serena_luce)     # la colonna, in luce a sinistra
        t.rett(x + 1, y0 + nobile, 1, alta - nobile, serena_ombra)
    x = inizio + campate * passo
    t.rett(x, y0 + nobile, 2, alta - nobile, serena_luce)
    t.rett(x + 1, y0 + nobile, 1, alta - nobile, serena_ombra)
    t.rett(x0, y0 + alta, cw, 1, PIETRA)                            # il gradino del portico
    # i portici ai lati, di scorcio: le colonne in fila sul bordo
    t.rett(x0, y0 + alta, 6, ch - alta, PIETRA_SCURA)
    t.rett(x0 + cw - 6, y0 + alta, 6, ch - alta, PIETRA_SCURA)
    for y in range(y0 + alta + 4, y0 + ch - 3, 10):
        for x in (x0 + 4, x0 + cw - 7):
            t.rett(x, y, 3, 4, PIETRA_LUCE)
            t.rett(x + 2, y, 1, 4, PIETRA)
    t.elementi["portico"] += 1
    t.elementi["pietra_serena"] += 1


def san_francesco(w, h, info):
    """San Francesco: la facciata guarda in alto, se ne vede il retro: il tetto a capanna e l'abside
    semicircolare, verso est (in basso)."""
    t = Tela(w, h)
    t.falde(0, 0, w * 8, h * 8 - 16)
    raggio = min(w * 8 // 3, 20)
    cx, cy = w * 8 // 2, h * 8 - 16
    t.rett(0, cy, w * 8, 16, COTTO)
    t.conci(0, cy, w * 8, 16, TINTE[0])
    for y in range(cy - raggio, cy + 1):
        for x in range(cx - raggio, cx + raggio + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= raggio:
                spicchio = int((x - cx + raggio) / 4) % 2
                t.punto(x, y, CONTORNO if d > raggio - 1 else (COTTO_CHIARO if spicchio else COTTO))
    t.elementi["abside"] += 1
    t.elementi["retro"] += 1
    t.contorno()
    return t


def loggia_tiratori(w, h, info):
    """Loggia dei Tiratori della Lana: sopra il colonnato, la loggia con le sue arcate; il fianco
    destro e' il lato che si vede."""
    t = Tela(w, h)
    t.falde(0, 0, w * 8, (h - 4) * 8)
    t.gronda(0, (h - 4) * 8 - 3, w * 8)
    y0 = (h - 4) * 8
    t.conci(0, y0, w * 8, 32, TINTE[0])
    for x in range(2, w * 8 - 12, 12):
        t.arco(x, y0 + 2, 10, 14, LEGNO_SCURO)
        t.elementi["arcata"] += 1
    t.rett(0, y0 + 17, w * 8, 2, PIETRA_LUCE)
    x = w * 8 - 8
    t.conci(x, 0, 8, h * 8, TINTE[0])
    t.arco(x + 1, (h * 8) // 2 - 7, 6, 14, LEGNO_SCURO)
    t.elementi["fianco"] += 1
    t.contorno()
    return t


def sant_agostino(w, h, info):
    """Sant'Agostino: facciata semplice a capanna, portale e occhio; se guarda in alto (a ovest, verso
    il piazzale) se ne vede il retro."""
    t = Tela(w, h)
    if info.get("faccia", "basso") == "alto":
        solo_retro(t, w, h, TINTE[2])
        t.contorno()
        return t
    fh = altezza_facciata(h, None, 6)   # 6 righe: sotto l'occhio il portale resta di 28 pixel
    tetto_e_facciata(t, w, h, fh, TINTE[2])
    largo, base = w * 8, h * 8
    portale_in_scala(t, largo // 2, base, (h - fh) * 8 + 18)
    t.elementi["portale"] += 1
    t.arco(largo // 2 - 4, (h - fh) * 8 + 8, 8, 8, CONTORNO)
    t.contorno()
    return t


def san_pietro(w, h, info):
    """San Pietro: la facciata dell'abbazia con le arcate cieche e il portale, verso la piazza: di
    fronte in basso o di scorcio a sinistra o a destra."""
    t = Tela(w, h)
    faccia = info.get("faccia", "basso")
    if faccia in ("sinistra", "destra"):
        x0, larga = facciata_di_lato(t, w, h, faccia, TINTE[1])
        passo = h * 8 // 6
        for k in range(1, 6):
            if k == 3:
                t.arco(x0 + 3, k * passo, larga - 6, passo, LEGNO_SCURO)
                t.elementi["portale"] += 1
            else:
                t.arco(x0 + 5, k * passo + 2, larga - 10, passo - 4, PIETRA_SCURA)
                t.elementi["arcata_cieca"] += 1
        t.contorno()
        return t
    fh = altezza_facciata(h, None, 6)
    tetto_e_facciata(t, w, h, fh, TINTE[1])
    largo, base = w * 8, h * 8
    passo = largo // 5
    for k in range(5):
        if k == 2:
            continue
        t.arco(k * passo + 3, base - 26, passo - 6, 22, PIETRA_SCURA)
        t.elementi["arcata_cieca"] += 1
    # la campata di mezzo: l'arcata piu' alta e dentro il portone chiuso, in scala con chi gioca
    t.arco(2 * passo + 1, base - 34, passo - 2, 34, PIETRA_SCURA)
    portale_in_scala(t, 2 * passo + passo // 2, base, base - 28)
    t.elementi["portale"] += 1
    t.contorno()
    return t


def porta(w, h, info):
    """Una porta delle mura: torre di conci con i merli e il fornice ad arco."""
    t = Tela(w, h, PIETRA)
    tinta = TINTE[1]
    t.conci(0, 0, w * 8, h * 8, tinta)
    t.merli(0, 0, w * 8, tinta)
    t.elementi["merlatura"] += 1
    largo, alto = w * 8, h * 8
    if largo >= alto:
        fx, fy, fw = largo // 2 - 6, alto - 16, 12
    else:
        fx, fy, fw = largo // 2 - min(6, largo // 2 - 1), alto // 2 - 8, min(12, largo - 2)
    # il fornice e' murato per l'assedio (conci chiari a corsi): il nero aperto e' riservato agli
    # ingressi veri (custode visivo, 4 nov); i varchi percorribili delle mura li disegna genera_mondo
    t.arco(fx, fy, fw, 16, PIETRA_CHIARA)
    for y in range(fy + 1, fy + 16):
        corso = (y - fy) // 4
        for x in range(fx + 1, fx + fw - 1):
            if t.px[y][x] != PIETRA_CHIARA:
                continue
            if (y - fy) % 4 == 0 or (x - fx + 3 * corso) % 6 == 0:
                t.punto(x, y, PIETRA_SCURA)          # giunti P2, sfalsati come il muro accanto
            elif (y - fy) % 4 == 1:
                t.punto(x, y, PIETRA_LUCE)           # luce dall'alto sul concio
    t.elementi["fornice"] += 1
    t.contorno()
    return t


PITTORI.update({"duomo": duomo, "ducale": ducale, "san_francesco": san_francesco,
                "loggia_tiratori": loggia_tiratori, "sant_agostino": sant_agostino, "san_pietro": san_pietro,
                "porta_metauro": porta, "porta_romana": porta})
REQUISITI.update({
    "duomo": {"portale_acuto": 1, "rosone": 1},
    "ducale": {"cortile": 1},
    "san_francesco": {"abside": 1, "retro": 1},
    "loggia_tiratori": {"arcata": 6, "fianco": 1},
    "sant_agostino": {"portale": 1},
    "san_pietro": {"portale": 1, "arcata_cieca": 4},
    "porta_metauro": {"merlatura": 1, "fornice": 1},
    "porta_romana": {"merlatura": 1, "fornice": 1},
})
FACCIATA_DI_DEFAULT.update({"duomo": "basso", "sant_agostino": "basso", "san_pietro": "basso"})


# --- terzo lotto -------------------------------------------------------------------------------

def san_marziale(w, h, info):
    """San Marziale (in origine Sant'Andrea): chiesetta romanica, tetto a capanna, campanile a vela e
    portale."""
    t = Tela(w, h)
    fh = altezza_facciata(h, None, 4)
    tetto_e_facciata(t, w, h, fh, TINTE[0])
    largo, base = w * 8, h * 8
    t.conci(largo // 2 - 8, (h - fh) * 8 - 20, 16, 18, TINTE[0])
    t.arco(largo // 2 - 4, (h - fh) * 8 - 17, 8, 10)
    t.elementi["campanile_vela"] += 1
    portale_in_scala(t, largo // 2, base, (h - fh) * 8 + 4)
    t.elementi["portale"] += 1
    t.contorno()
    return t


def santa_maria_nuova(w, h, info):
    """Santa Maria Nuova: chiesa semplice, tetto a capanna, portale ad arco e una monofora."""
    t = Tela(w, h)
    fh = altezza_facciata(h, None, 4)
    tetto_e_facciata(t, w, h, fh, TINTE[1])
    largo, base = w * 8, h * 8
    portale_in_scala(t, largo // 2, base, (h - fh) * 8 + 17)
    t.elementi["portale"] += 1
    t.arco(largo // 2 - 2, (h - fh) * 8 + 5, 4, 10, CONTORNO)
    t.elementi["monofora"] += 1
    t.contorno()
    return t


def capitano_popolo(w, h, info):
    """Palazzo del Capitano del Popolo: blocco gotico di pietra, merlato, con le finestre ad arco
    acuto e il portale."""
    t = Tela(w, h)
    tinta = TINTE[1]
    fh = altezza_facciata(h, None, min(6, h - 2))
    tetto_e_facciata(t, w, h, fh, tinta)
    y0 = (h - fh) * 8
    largo, base = w * 8, h * 8
    t.merli(0, y0, largo, tinta)
    t.elementi["merlatura"] += 1
    for k in range(3):
        t.arco_acuto(8 + k * (largo - 16) // 3, y0 + 8, 8, 10, CONTORNO)
        t.elementi["finestra_acuta"] += 1
    portale_in_scala(t, largo // 2, base, y0 + 20)
    t.elementi["portale"] += 1
    t.contorno()
    return t


def ranghiasci(w, h, info):
    """Palazzo Ranghiasci-Brancaleoni: la facciata neoclassica guarda a sud, cioe' a sinistra: una
    lunga fila regolare di finestre rettangolari e il portone al centro."""
    t = Tela(w, h)
    if info.get("faccia", "basso") == "basso":
        return ranghiasci_di_fronte(t, w, h)
    faccia = info.get("faccia") if info.get("faccia") in ("sinistra", "destra") else "sinistra"
    x0, larga = facciata_di_lato(t, w, h, faccia, TINTE[2], 2)
    # di scorcio le finestre sono strette (M2, F5): il vano scuro, lo stipite in luce, il davanzale e la sua ombra
    for y in range(8, h * 8 - 8, 14):
        if abs(y + 4 - h * 4) < 14:
            continue
        for fx in (x0 + 4, x0 + larga - 8):
            t.rett(fx, y, 3, 8, CONTORNO)
            t.rett(fx - 1, y, 1, 8, PIETRA_LUCE)
            t.rett(fx + 2, y + 1, 1, 7, ("legno e cuoio", 0))
            t.rett(fx - 1, y + 8, 5, 1, PIETRA_LUCE)
            t.rett(fx, y + 9, 4, 1, ("pietra calcarea", 1))
            t.elementi["finestra_regolare"] += 1
    t.rett(x0 + 3, h * 8 // 2 - 8, larga - 6, 16, LEGNO_SCURO)
    t.rett(x0 + 2, h * 8 // 2 - 9, 1, 17, PIETRA_LUCE)
    t.rett(x0 + 3, h * 8 // 2 - 9, larga - 6, 1, PIETRA_LUCE)
    t.punto(x0 + larga // 2, h * 8 // 2, ("oro e bronzo", 2))
    t.elementi["portone"] += 1
    t.contorno()
    return t


def ranghiasci_di_fronte(t, w, h):
    """Col nord in alto la facciata si vede di fronte, in basso (4 nov 2026): la lunga fila regolare di
    finestre rettangolari a cornice chiara, su due piani, e il portone al centro sulle celle d."""
    fh = altezza_facciata(h, None, 4)
    tetto_e_facciata(t, w, h, fh, TINTE[2])
    y0, largo, base = (h - fh) * 8, w * 8, h * 8
    piani = [y0 + 5] + ([y0 + 18] if fh * 8 >= 36 else [])
    centro = (w // 2) * 8
    for y in piani:
        for fx in range(6, largo - 8, 14):
            if abs(fx + 2 - centro) < 14 and y == piani[-1]:
                continue
            t.rett(fx - 1, y - 1, 6, 1, PIETRA_LUCE)
            t.rett(fx, y, 4, 8, CONTORNO)
            t.rett(fx + 1, y + 1, 2, 6, ("legno e cuoio", 0))
            t.rett(fx - 1, y + 8, 6, 1, PIETRA_LUCE)
            t.rett(fx, y + 9, 5, 1, ("pietra calcarea", 1))
            t.elementi["finestra_regolare"] += 1
    portale_in_scala(t, centro, base, piani[-1] + 10)
    t.elementi["portone"] += 1
    t.contorno()
    return t


def sant_ambrogio(w, h, info):
    """Eremo di Sant'Ambrogio: muri di pietra addossati alla roccia della gola, tetto basso, la
    cappella con la porta."""
    t = Tela(w, h, PIETRA_SCURA)
    for y in range(t.h):
        for x in range(t.w):
            if (x * 5 + y * 3) % 9 == 0:
                t.punto(x, y, CONTORNO)
    fh = max(2, h // 3)
    t.falde(8, 8, w * 8 - 16, (h - fh) * 8 - 8)
    t.elementi["roccia"] += 1
    t.conci(8, (h - fh) * 8, w * 8 - 16, fh * 8, TINTE[1])
    portale_in_scala(t, w * 4, h * 8, (h - fh) * 8 + 4)
    t.elementi["porta"] += 1
    t.contorno()
    return t


PITTORI.update({"san_marziale": san_marziale, "santa_maria_nuova": santa_maria_nuova,
                "capitano_popolo": capitano_popolo, "ranghiasci": ranghiasci, "sant_ambrogio": sant_ambrogio})
REQUISITI.update({
    "san_marziale": {"campanile_vela": 1, "portale": 1},
    "santa_maria_nuova": {"portale": 1, "monofora": 1},
    "capitano_popolo": {"merlatura": 1, "finestra_acuta": 3, "portale": 1},
    "ranghiasci": {"finestra_regolare": 10, "portone": 1},
    "sant_ambrogio": {"roccia": 1, "porta": 1},
    # col nord in alto la facciata di Sant'Agostino si vede di fronte, sul piazzale (4 nov 2026)
    "sant_agostino": {"portale": 1},
})
FACCIATA_DI_DEFAULT.update({"san_marziale": "basso", "santa_maria_nuova": "basso", "capitano_popolo": "basso",
                            "sant_ambrogio": "basso"})


# --- la citta': porte, pozzi, Teatro con la sua forma, ritocchi ai monumenti delle piazze ---------

def _arco_ribassato(t, x0, y0, w, h):
    """Un arco a sesto ribassato (un segmento di cerchio largo e basso): il buio dentro, la ghiera chiara."""
    freccia = min(12, h // 2)
    r = (w * w / 4 + freccia * freccia) / (2 * freccia)
    cx, cy = x0 + (w - 1) / 2, y0 + r
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if y >= y0 + freccia or d <= r:
                bordo = x in (x0, x0 + w - 1) or (y < y0 + freccia and d > r - 1.5)
                t.punto(x, y, PIETRA_LUCE if bordo else CONTORNO)


def porta_frontale(w, h, passaggio):
    """La porta della citta' vista da dentro, di fronte (giro 7 della fedelta', 5 nov 2026; Cioti: <<le porte sono
    una torre alta con l'arco>>): la faccia della torre in piedi su tutta l'impronta, i merli in cima che ne fanno la
    sagoma, le feritoie, e il grande arco a tutto sesto sul passaggio: in alto il buio della volta, in basso la strada
    in ombra che passa sotto. passaggio = (prima, ultima) colonna di tile del passaggio, dentro la tela."""
    t = Tela(w, h, PIETRA)
    W, H = w * 8, h * 8
    tinta = TINTE[1]
    t.conci(0, 0, W, H, tinta)
    t.rett(0, 0, 2, H, PIETRA_CHIARA)                     # L1: lo spigolo a sinistra in luce
    t.rett(W - 2, 0, 2, H, PIETRA_SCURA)                  # e a destra in ombra
    for x in range(W):                                    # i merli: denti di 4 su 8, fra i denti l'ombra
        if (x // 4) % 2 == 1:
            t.rett(x, 0, 1, 4, PIETRA_SCURA)
    t.rett(0, 4, W, 1, PIETRA_LUCE)
    t.rett(0, 5, W, 1, PIETRA)
    t.elementi["merlatura"] += 1
    a0, a1 = passaggio[0] * 8, passaggio[1] * 8 + 8
    largo = a1 - a0
    cima = max(7, H - largo - 18)
    if largo > 40:
        # un passaggio largo (Porta Romana): l'arco si ribassa, la torre resta alta
        cima = max(7, H - 34)
    t.arco(a0, cima, largo, H - cima, CONTORNO, PIETRA_LUCE) if largo <= 40 else _arco_ribassato(t, a0, cima, largo, H - cima)
    # la chiave dell'arco e la ghiera
    t.rett(a0 + largo // 2 - 2, cima - 2, 4, 3, PIETRA_LUCE)
    t.rett(a0 + largo // 2 - 1, cima - 1, 2, 1, PIETRA)
    # sotto la volta la strada che passa, in ombra: si vede che si va di la'
    for x in range(a0 + 1, a1 - 1):
        buio = [y for y in range(cima, H) if t.px[y][x] == CONTORNO]
        if not buio:
            continue
        for y in range(max(buio[0] + 7, H - 22), H):
            if t.px[y][x] == CONTORNO:
                c = PC.scuro(PC.colore_suolo("strada", x, y), 2 if y < H - 8 else 1)
                t.punto(x, y, c)
    t.elementi["arco"] += 1
    # le feritoie sui piloni
    for fx in (a0 // 2 - 1, (a1 + W) // 2 - 1):
        if 2 <= fx < W - 4:
            t.rett(fx, 10, 2, 8, CONTORNO)
            t.rett(fx - 1, 9, 4, 1, PIETRA_LUCE)
    t.elementi["feritoie"] += 1
    t.rett(0, H - 2, a0, 2, PIETRA)                       # lo zoccolo
    t.rett(a1, H - 2, W - a1, 2, PIETRA)
    return t


def _torre_di_fronte(t, x0, y0, w, h, sopra):
    """Una spalla di torre in 3/4 (M2): il piano coi merli visto dall'alto ('sopra' pixel), poi la faccia di conci
    in piedi con la feritoia, lo spigolo sinistro in luce, il destro e il piede in ombra (L1, F2)."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            t.punto(x, y, PC.colore_suolo("muro_chiaro", x, y))
    if sopra > 8:
        t.rett(x0, y0, w, sopra, PIETRA)
        for x in range(w):                                # i merli dietro, visti da dentro
            t.rett(x0 + x, y0, 1, 3, PIETRA_LUCE if (x // 4) % 2 == 0 else PIETRA_SCURA)
        t.rett(x0, y0 + 3, w, 1, PIETRA_SCURA)
        t.rett(x0, y0, 2, sopra, PIETRA_LUCE)
        t.rett(x0 + w - 2, y0, 2, sopra, PIETRA_CHIARA)
    m = y0 + max(0, sopra - 5)
    for x in range(w):                                    # i merli davanti: denti di 4 su 8, fra i denti l'ombra
        t.rett(x0 + x, m, 1, 4, PIETRA_LUCE if (x // 4) % 2 == 0 else PIETRA_SCURA)
    t.rett(x0, m + 4, w, 1, PIETRA_LUCE)
    t.rett(x0, m + 5, w, 1, PIETRA)
    t.rett(x0, m + 4, 1, y0 + h - m - 4, PIETRA_LUCE)
    t.rett(x0 + w - 2, m + 5, 2, y0 + h - m - 5, PIETRA)
    alto = y0 + h - m - 6
    if alto >= 12:
        fx, fy = x0 + w // 2 - 1, m + 6 + max(1, alto // 2 - 5)
        t.rett(fx - 1, fy - 1, 4, 1, PIETRA_LUCE)
        t.rett(fx, fy, 2, min(7, alto - 5), CONTORNO)
    t.rett(x0, y0 + h - 2, w, 2, PIETRA_SCURA)            # lo zoccolo


def porta_passante(w, h, lato, passaggio, suolo="strada", origine=(0, 0)):
    """La porta della citta' sui lati dove non si vede la faccia di dentro (destra, sinistra, basso): due spalle di
    torre in piedi e in mezzo il selciato che continua fino all'uscita, con la fascia d'ombra della volta. Prima era
    la torre vista dall'alto e girata di 90 gradi: una fessura nera, e chi gioca non capiva da dove si usciva
    (23 dic 2026). passaggio = (prima, ultima) riga o colonna di tile del varco, dentro la tela; suolo = quello
    della strada che ci arriva; origine = il tile dell'area in alto a sinistra."""
    t = Tela(w, h, PIETRA)
    W, H = w * 8, h * 8
    a0, a1 = passaggio[0] * 8, passaggio[1] * 8 + 8
    fondo = {"basso": H, "destra": W, "sinistra": W}[lato]
    for y in range(H):
        for x in range(W):
            lungo = {"basso": y, "destra": x, "sinistra": W - 1 - x}[lato]     # 0 dentro la citta', in fondo l'uscita
            X, Y = origine[0] * 8 + x, origine[1] * 8 + y
            c = PC.colore_breccia(X, Y) if suolo == "breccia" else PC.colore_suolo(suolo, X, Y)
            if lungo >= (fondo // 2 if lato == "basso" else 4) and lungo < fondo - 4:
                c = PC.scuro(c, 1)                        # sotto la volta, col bordo netto
            if lato != "basso" and lungo in (4, fondo - 5):
                c = PIETRA_CHIARA                         # la soglia, ai due capi
            t.punto(x, y, c)
    if lato == "basso":
        _torre_di_fronte(t, 0, 0, a0, H, 16)
        _torre_di_fronte(t, a1, 0, W - a1, H, 16)
    else:
        _torre_di_fronte(t, 0, 0, W, a0, 5)
        _torre_di_fronte(t, 0, a1, W, H - a1, 11)
    t.elementi["merlatura"] += 1
    t.elementi["spalle"] += 2
    t.elementi["feritoie"] += 1
    return t


def pozzo(w, h):
    """Un pozzo di pietra in 3/4 (M6d): la vera tonda che si alza da terra coi suoi conci e l'acqua in fondo. Visto
    dritto dall'alto sembrava un tombino. Solo pietra e acqua: ogni tile sta in un banco."""
    pietra, luce, ombra = ("pietra calcarea", 3), ("pietra calcarea", 4), ("pietra calcarea", 1)
    t = Tela(w, h, pietra)
    cx, cy, rx = t.w / 2 - 0.5, 5, t.w / 2 - 1
    for y in range(t.h):
        for x in range(t.w):
            u = ((x - cx) / rx) ** 2
            if u + ((y - cy) / 4.4) ** 2 <= 1:
                dentro = ((x - cx) / (rx - 2)) ** 2 + ((y - cy) / 2.8) ** 2 <= 1
                t.punto(x, y, (("cielo e acqua", 1) if y < cy else ("cielo e acqua", 2)) if dentro else luce)
            elif u <= 1 and cy < y <= cy + 6 + 3.4 * (1 - u) ** 0.5:
                giunto = y % 4 == 3 or (x + (y // 4) * 3) % 6 == 5
                t.punto(x, y, ombra if giunto or x > cx + rx * 0.7 else ("pietra calcarea", 2 if x > cx else 3))
    t.elementi["pozzo"] += 1
    return t


def teatro_romano(w, h, info):
    """Teatro Romano, con la stessa forma della griglia (geometria_teatro di genera_mondo.py): scena sul bordo
    sinistro, orchestra a semicerchio, gradinate concentriche, l'anello esterno di arcate di pietra, il prato
    intorno. Allo standard (pezzo EDI): i gradini sono anelli veri di 5 pixel, ognuno con lo spigolo chiaro, la
    pedata nel tono medio e l'alzata d'ombra (F2, C5); l'anello delle arcate ha i fornici scuri con l'arco (F5);
    la scena e' un muro di conci con le nicchie; il prato e' quello dei giardini. Col nord in alto (4 nov 2026)
    il rettangolo e' largo: si dipinge alto e si gira di 90 gradi in senso antiorario, scena in basso e cavea
    che sale verso l'alto."""
    if w > h:
        alto = teatro_romano(h, w, info)
        t = Tela(w, h, VERDE)
        for y in range(t.h):
            for x in range(t.w):
                t.px[y][x] = alto.px[x][alto.w - 1 - y]
        t.elementi.update(alto.elementi)
        return t
    t = Tela(w, h, VERDE)
    cx, cy = 2.0 * 8 + 4, h * 4 - 0.5     # centro fra due righe di pixel: la cavea e' simmetrica (tile specchiati)
    r = min(w - 3, h / 2 - 1)
    r_int = r / 3
    R, RI, RA = (r - 1.5) * 8 + 4, r_int * 8 + 4, r * 8 + 4
    import math as _m
    for y in range(h * 8):
        for x in range(w * 8):
            ty, tx = y // 8, x // 8
            d_t = ((tx - 2.0) ** 2 + (ty - (h / 2 - 0.5)) ** 2) ** 0.5
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if tx < 2.0:
                if abs(ty - (h / 2 - 0.5)) <= r:
                    c = PC.colore_suolo("muro_chiaro", x, y)
                    if ty % 3 == 0 and 2 <= x % 8 <= 5 and 1 <= y % 8 <= 7:
                        c = ("pietra calcarea", 1) if x % 8 == 5 or y % 8 == 1 else CONTORNO
                    if x % 16 == 15:
                        c = ("pietra calcarea", 1)
                else:
                    c = PC.colore_verde("prato", x, y)
            elif d <= RI:
                c = PC.colore_suolo("lastrico", x, y)
            elif d <= R:
                k = (d - RI) % 5
                # un tono sotto le scale vere, col bordo d'ombra largo: qui non si sale
                c = ("pietra calcarea", 3) if k < 1 else (("pietra calcarea", 2) if k < 3 else ("pietra calcarea", 0))
                if k >= 1 and k < 3 and (int(d) * 7 + int(abs(_m.atan2(y - cy, x - cx)) * 40)) % 23 == 0:
                    c = ("pietra calcarea", 1)
            elif d <= RA:
                ang = abs(_m.atan2(y - cy, x - cx))
                u = (ang * RA) % 12
                k = d - (r - 1.5) * 8
                c = ("pietra calcarea", 2)
                if 3 <= u <= 9 and k > 3:
                    c = CONTORNO if 4 <= u <= 8 and k > 5 else ("pietra calcarea", 1)
                if k <= 2:
                    c = ("pietra calcarea", 4) if k <= 1 else ("pietra calcarea", 3)
                # giro 4: delle arcate superiori resta solo una parte; dove sono crollate, il rudere basso e l'erba
                tratto = int(ang * RA) // 12
                if tratto % 7 in (2, 5) and k > 2:
                    c = ("pietra calcarea", 2) if (x * 3 + y) % 5 else ("pietra calcarea", 1)
                    t.elementi["arcate_crollate"] += 1
            else:
                c = PC.colore_verde("prato", x, y)
            t.punto(x, y, c)
    t.elementi["gradinate"] += 1
    t.elementi["arcate"] += 1
    t.elementi["scena"] += 1
    return t


def san_francesco_di_fronte(w, h, info):
    """Col nord in alto (4 nov 2026) la facciata di San Francesco si vede di fronte, in basso: il portale
    sulle celle d, il rosone, il campanile al fianco destro alto sopra il tetto; in cima l'abside."""
    t = Tela(w, h)
    largo, alto = w * 8, h * 8
    raggio = min(largo // 3, 20)
    cx, cy = largo // 2, 4 + raggio
    t.falde(0, 0, largo, alto)
    for y in range(cy - raggio, cy + 1):
        for x in range(cx - raggio, cx + raggio + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= raggio:
                spicchio = int((x - cx + raggio) / 4) % 2
                t.punto(x, y, CONTORNO if d > raggio - 1 else (COTTO_CHIARO if spicchio else COTTO))
    t.elementi["abside"] += 1
    fh = altezza_facciata(h, None, 5)
    y0 = alto - fh * 8
    t.gronda(0, y0 - 3, largo)
    t.conci(0, y0, largo, fh * 8, TINTE[0])
    # giro 6 della fedelta' (it.wikipedia): la facciata tripartita, due lesene la dividono in tre campi, il rosone
    # grande nel campo di mezzo e il portale gotico con le ghiere
    for lx in (largo // 3 - 2, 2 * largo // 3 - 2):
        t.rett(lx, y0 + 2, 4, fh * 8 - 2, PIETRA_LUCE)
        t.rett(lx + 3, y0 + 2, 1, fh * 8 - 2, PIETRA)
    t.elementi["tripartita"] += 1
    rosone(t, cx, y0 + 12, 9)
    t.elementi["facciata"] += 1
    px = (w // 2) * 8
    t.arco_acuto(px - 13, alto - 34, 26, 34, PIETRA_CHIARA, PIETRA_LUCE)
    portale_in_scala(t, px, alto, y0 + 24)
    t.elementi["portale"] += 1
    # il campanile, a destra della facciata, alto sopra il tetto
    t.conci(largo - 24, y0 - 40, 20, 40 + fh * 8 - 8, TINTE[1])
    t.merli(largo - 24, y0 - 48, 20, TINTE[1])
    t.arco(largo - 18, y0 - 34, 8, 10)
    t.elementi["campanile"] += 1
    t.contorno()
    return t


def san_francesco(w, h, info):
    """San Francesco: la facciata guarda la piazza (in alto), con il portale, il rosone e il campanile
    al fianco; il tetto a capanna e, in fondo, l'abside semicircolare. Con la facciata in basso (nord in
    alto) la disegna san_francesco_di_fronte."""
    if info.get("faccia", "basso") == "basso":
        return san_francesco_di_fronte(w, h, info)
    t = Tela(w, h)
    t.falde(0, 24, w * 8, h * 8 - 40)
    t.conci(0, 0, w * 8, 24, TINTE[0])
    t.rett(0, 22, w * 8, 2, COTTO_CHIARO)
    largo = w * 8
    t.arco(largo // 2 - 6, 6, 12, 18, LEGNO_SCURO)
    t.elementi["portale"] += 1
    rosone(t, largo // 2, 4, 3)
    t.elementi["facciata"] += 1
    # il campanile, a destra della facciata, alto sopra il tetto
    t.conci(largo - 24, 0, 20, 48, TINTE[1])
    t.merli(largo - 24, 0, 20, TINTE[1])
    t.arco(largo - 18, 14, 8, 10)
    t.elementi["campanile"] += 1
    raggio = min(largo // 3, 20)
    cx, cy = largo // 2, h * 8 - 16
    t.conci(0, cy, largo, 16, TINTE[0])
    for y in range(cy - raggio, cy + 1):
        for x in range(cx - raggio, cx + raggio + 1):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= raggio:
                spicchio = int((x - cx + raggio) / 4) % 2
                t.punto(x, y, CONTORNO if d > raggio - 1 else (COTTO_CHIARO if spicchio else COTTO))
    t.elementi["abside"] += 1
    t.contorno()
    return t


def loggia_tiratori(w, h, info):
    """Loggia dei Tiratori della Lana: in basso il portico dell'antico ospedale di Santa Maria della
    Misericordia, sopra la lunga loggia di legno dove si stendevano i panni; il fianco destro e' il
    lato che si vede."""
    t = Tela(w, h)
    t.falde(0, 0, w * 8, (h - 6) * 8)
    t.gronda(0, (h - 6) * 8 - 3, w * 8)
    y0 = (h - 6) * 8
    t.conci(0, y0, w * 8, 48, TINTE[0])
    # la loggia: pilastrini di legno e il loggiato in ombra, non nero (il nero aperto e' delle porte vere,
    # custode visivo 4 nov); qua e la' un panno di lana steso ad asciugare
    # giro 6 della fedelta': il tiratoio e' una galleria lunga e aperta sotto il tetto, con i ritti di legno fitti,
    # la trave in alto e il parapetto; dentro, in ombra, le pezze di lana tese sui telai ad asciugare
    t.rett(0, y0, w * 8, 18, PIETRA_SCURA)
    t.rett(0, y0, w * 8, 2, LEGNO_SCURO)                    # la trave sotto la gronda
    for i, x in enumerate(range(0, w * 8 - 4, 10)):
        if i % 2 == 1:
            lana = (PIETRA_LUCE, COTTO_CHIARO, PIETRA_CHIARA)[(i // 2) % 3]
            t.rett(x + 2, y0 + 3, 7, 9, lana)                 # la pezza tesa
            t.rett(x + 2, y0 + 3, 7, 1, LEGNO_SCURO)          # il telaio
            t.rett(x + 8, y0 + 4, 1, 8, PIETRA)               # e la sua ombra a destra (L1)
        t.rett(x, y0 + 2, 2, 14, LEGNO)                       # il ritto
        t.punto(x + 1, y0 + 2, LEGNO_SCURO)
        t.elementi["arcata"] += 1
    t.elementi["tiratoio"] += 1
    t.rett(0, y0 + 14, w * 8, 1, LEGNO)                       # il parapetto
    t.rett(0, y0 + 16, w * 8, 3, LEGNO)
    t.rett(0, y0 + 18, w * 8, 1, LEGNO_SCURO)
    # l'ospedale sotto: portico ad archi di pietra
    for x in range(4, w * 8 - 16, 16):
        t.arco(x, y0 + 22, 12, 24, PIETRA_SCURA)
        for yy in range(y0 + 23, y0 + 46):                    # murati a corsi: vuoti e grigi sembravano un portico
            for xx in range(x + 1, x + 11):
                if t.px[yy][xx] == PIETRA_SCURA:
                    t.px[yy][xx] = PC.scuro(PC.colore_suolo("muro_scuro", xx, yy), 1) if (yy - y0) % 4 else PIETRA_SCURA
    t.elementi["ospedale"] += 1
    if w < h:
        # coricata in verticale (la citta' di prima, tag citta-v1) si vedeva anche il fianco destro
        x = w * 8 - 8
        t.conci(x, 0, 8, h * 8, TINTE[0])
        t.arco(x + 1, (h * 8) // 2 - 7, 6, 14, LEGNO_SCURO)
        t.elementi["fianco"] += 1
    t.contorno()
    return t


_san_pietro_base = san_pietro


def san_pietro(w, h, info):
    """San Pietro: la facciata con le arcate cieche romaniche e il portale verso la piazza, e il
    campanile sul fianco."""
    t = _san_pietro_base(w, h, info)
    largo = w * 8
    x0 = largo - 28
    t.conci(x0, 8, 20, 40, TINTE[1])
    t.merli(x0, 0, 20, TINTE[1])
    t.arco(x0 + 6, 16, 8, 12)
    t.elementi["campanile"] += 1
    t.contorno()
    return t


PITTORI.update({"teatro_romano": teatro_romano, "san_francesco": san_francesco,
                "loggia_tiratori": loggia_tiratori, "san_pietro": san_pietro})
REQUISITI.update({
    "teatro_romano": {"gradinate": 1, "arcate": 1, "scena": 1},
    "san_francesco": {"facciata": 1, "portale": 1, "campanile": 1, "abside": 1},
    "loggia_tiratori": {"arcata": 6, "ospedale": 1},
    "san_pietro": {"portale": 1, "arcata_cieca": 4, "campanile": 1},
})


# --- il Monte e la Basilica: cappellette, chiostro, interno -----------------------------------------

def cappelletta(w, h):
    """Una cappelletta degli stradoni vista dall'alto: il tettuccio di coppi a capanna, la fronte di
    pietra con l'arco dell'edicola e la croce sul colmo."""
    t = Tela(w, h, VERDE)
    largo, alto = w * 8, h * 8
    # il tetto a capanna di coppi, col colmo in mezzo e la croce di pietra sopra
    t.falde(2, 0, largo - 4, alto - 12)
    t.rett(largo // 2 - 1, 1, 2, 7, PIETRA_LUCE)
    t.rett(largo // 2 - 3, 3, 6, 2, PIETRA_LUCE)
    t.punto(largo // 2, 8, CONTORNO)
    # la fronte bianca con l'arco dell'edicola, l'immagine del santo dentro
    t.conci(2, alto - 12, largo - 4, 8, TINTE[0])
    t.arco(largo // 2 - 4, alto - 12, 8, 8, CONTORNO)
    t.rett(largo // 2 - 1, alto - 9, 2, 3, COTTO_LUCE)
    # il gradino davanti
    t.rett(4, alto - 4, largo - 8, 3, PIETRA_LUCE)
    t.rett(4, alto - 1, largo - 8, 1, PIETRA)
    t.elementi["edicola"] += 1
    t.elementi["croce"] += 1
    t.elementi["gradino"] += 1
    return t


def altare(w, h):
    """L'altare maggiore con l'urna di vetro del santo sopra: mensa di marmo, l'urna al centro."""
    t = Tela(w, h, PIETRA_LUCE)
    t.rett(0, 0, w * 8, 2, PIETRA)
    t.rett(0, h * 8 - 2, w * 8, 2, PIETRA_SCURA)
    x0, largo = w * 2, w * 4
    t.rett(x0, 3, largo, h * 8 - 7, CONTORNO)
    t.rett(x0 + 1, 4, largo - 2, h * 8 - 9, ACQUA)
    t.rett(x0 + 3, h * 4 - 2, largo - 6, 3, COTTO_LUCE)
    t.elementi["mensa"] += 1
    t.elementi["urna"] += 1
    return t


def cero(w, h):
    """Un cero esposto, visto dall'alto in tre quarti: il supporto di legno (la barella), i due prismi
    ottagonali sovrapposti e, in cima, la statuina del santo."""
    t = Tela(w, h, PIETRA_CHIARA)
    largo, alto = w * 8, h * 8
    cx = largo // 2
    t.rett(1, alto - 6, largo - 2, 4, LEGNO_SCURO)
    t.rett(1, alto - 2, largo - 2, 1, CONTORNO)
    for y in range(8, alto - 6):
        banda = ((y - 8) // ((alto - 14) // 2)) % 2
        meta = 5 if (y - 8) % ((alto - 14) // 2) in (0, 1) else 6
        t.rett(cx - meta, y, 2 * meta, 1, LEGNO if banda else COTTO_LUCE)
        t.punto(cx - meta, y, CONTORNO)
        t.punto(cx + meta - 1, y, CONTORNO)
    t.rett(cx - 3, 1, 6, 7, COTTO)
    t.rett(cx - 2, 0, 4, 3, PIETRA_LUCE)
    t.punto(cx - 1, 1, CONTORNO)
    t.elementi["supporto"] += 1
    t.elementi["prismi"] += 1
    t.elementi["santo"] += 1
    return t


def basilica(w, h, info):
    """Basilica di Sant'Ubaldo: il tetto a capanna della chiesa, il campanile alto in cima a destra
    con la sua ombra lunga, la facciata con il portale a vista e, sotto, la scalinata. Il chiostro
    sta accanto, a sinistra (cella h, pittore chiostro)."""
    t = Tela(w, h)
    largo, alto = w * 8, h * 8
    facciata = 9 * 8
    t.falde(0, 0, largo, alto - facciata)
    t.gronda(0, alto - facciata - 3, largo)
    # il campanile: alto, a conci, la cella delle campane, la cuspide e l'ombra sul tetto
    cx0, cw, ch = largo - 34, 26, 64
    t.rett(cx0 - 6, 8, 6, ch, COTTO_SCURO)
    t.conci(cx0, 0, cw, ch, TINTE[1])
    t.merli(cx0, 0, cw, TINTE[1])
    for k in range(2):
        t.arco(cx0 + 4 + k * 10, 14, 8, 14)
    t.rett(cx0 + 4, 36, cw - 8, 2, PIETRA_LUCE)
    t.arco(cx0 + 8, 42, 10, 12, PIETRA_SCURA)   # nicchia cieca in ombra: non e' un ingresso (custode visivo)
    t.elementi["campanile"] += 1
    # la facciata: conci chiari, il rosone, il portale grande in cima alla scalinata
    y0 = alto - facciata
    t.conci(0, y0, largo, facciata - 16, TINTE[0])
    t.rett(0, y0, largo, 2, PIETRA_LUCE)
    rosone(t, largo // 2, y0 + 12, 6)
    t.arco(largo // 2 - 10, y0 + 24, 20, facciata - 40, LEGNO_SCURO)
    t.rett(largo // 2 - 1, y0 + 30, 2, facciata - 46, LEGNO)
    # le monofore ai lati: un muro chiaro senza aperture sembrava il lastrico del sagrato
    for fx in (largo // 2 - 60, largo // 2 + 52):
        if fx > 8 and fx + 8 < largo - 8:
            t.arco(fx, y0 + 18, 8, 20, PIETRA_SCURA)
            t.rett(fx - 1, y0 + 38, 10, 2, PIETRA_CHIARA)
    t.elementi["facciata"] += 1
    t.elementi["portale"] += 1
    # i gradini solo davanti al portale, larghi quanto la rampa del sagrato (S): lungo tutta la facciata sembrava che si
    # salisse ovunque; di fianco il muro coi conci e lo zoccolo
    t.conci(0, alto - 16, largo, 16, TINTE[0])
    t.rett(0, alto - 3, largo, 3, PIETRA)
    for k in range(4):
        y = alto - 16 + k * 4
        t.rett(largo // 2 - 36, y, 72, 3, PIETRA_LUCE)
        t.rett(largo // 2 - 36, y + 3, 72, 1, PIETRA)
    t.elementi["scalinata"] += 1
    t.contorno()
    return t


def chiostro(w, h):
    """Il chiostro della Basilica visto dall'alto: il tetto del loggiato tutto intorno, le colonne
    sul giardino, il pozzo al centro del prato."""
    t = Tela(w, h)
    largo, alto = w * 8, h * 8
    t.falde(0, 0, largo, alto)
    gx0, gy0, gx1, gy1 = 16, 16, largo - 16, alto - 16
    t.rett(gx0 - 6, gy0 - 6, gx1 - gx0 + 12, gy1 - gy0 + 12, PIETRA)
    for y in range(gy0, gy1):                 # l'erba come negli altri prati, coi vialetti a croce verso il pozzo
        for x in range(gx0, gx1):
            vialetto = abs(x - largo // 2) < 4 or abs(y - alto // 2) < 4
            t.punto(x, y, PC.colore_breccia(x, y) if vialetto else PC.colore_verde("prato", x, y))
    for x in range(gx0 - 4, gx1 + 4, 7):
        for y in (gy0 - 4, gy1 + 1):
            t.rett(x, y, 3, 3, PIETRA_LUCE)
            t.punto(x + 2, y + 2, CONTORNO)
    for y in range(gy0 + 3, gy1, 7):
        for x in (gx0 - 4, gx1 + 1):
            t.rett(x, y, 3, 3, PIETRA_LUCE)
            t.punto(x + 2, y + 2, CONTORNO)
    t.elementi["loggiato"] += 1
    cx, cy = largo // 2, alto // 2
    for y in range(cy - 7, cy + 8):
        for x in range(cx - 7, cx + 8):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= 7:
                t.punto(x, y, PIETRA_LUCE if d > 4 else ACQUA_SCURA)
    t.rett(cx - 7, cy, 15, 1, LEGNO)
    t.elementi["pozzo"] += 1
    t.elementi["giardino"] += 1
    t.contorno()
    return t


def pilastro(w, h):
    """Un pilastro della navata in 3/4 (M6): il capitello largo in alto, il fusto in piedi con la luce a sinistra,
    la base che poggia a terra e la sua ombra. Visto dall'alto sembrava una lastra del pavimento."""
    t = Tela(w, h, PIETRA_CHIARA)
    largo, alto = w * 8, h * 8
    t.rett(0, 0, largo, alto, PIETRA)
    t.rett(1, 1, largo - 2, 3, PIETRA_LUCE)               # il capitello
    t.rett(0, 4, largo - 1, 1, PIETRA_SCURA)
    t.rett(2, 5, largo - 5, alto - 8, PIETRA_CHIARA)      # il fusto a fascio
    t.rett(2, 5, 2, alto - 8, PIETRA_LUCE)
    t.rett(largo // 2 - 1, 5, 1, alto - 8, PIETRA)
    t.rett(largo - 6, 5, 3, alto - 8, PIETRA_SCURA)
    t.rett(1, 5, 1, alto - 8, PIETRA_SCURA)
    t.rett(0, alto - 4, largo - 1, 3, PIETRA)             # la base
    t.rett(0, alto - 4, largo - 1, 1, PIETRA_LUCE)
    t.rett(0, alto - 1, largo, 1, PIETRA_SCURA)
    t.rett(largo - 1, 3, 1, alto - 3, PIETRA_SCURA)
    t.elementi["base"] += 1
    t.elementi["fusto"] += 1
    return t


PITTORI["basilica"] = basilica
REQUISITI.update({"basilica": {"scalinata": 1, "portale": 1, "facciata": 1, "campanile": 1}})




# --- alberi grandi ----------------------------------------------------------------------------------

def chioma(tipo, fondo=VERDE):
    """Una chioma di 2x2 tile vista dall'alto: il leccio scuro e compatto, la roverella chiara a lobi;
    la luce in alto a sinistra, l'ombra che cade in basso a destra sul terreno."""
    t = Tela(2, 2, fondo)
    cx, cy, r = 7.0, 7.0, 6.6
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            ombra = ((x - cx - 2) ** 2 + (y - cy - 2) ** 2) ** 0.5
            lobi = 0.9 * ((x * 5 + y * 3) % 4 == 0) if tipo == "roverella" else 0
            if d <= r - lobi:
                luce = (x - cx) + (y - cy) < -3
                if tipo == "roverella":
                    c = VERDE if luce or (x * 3 + y * 5) % 7 == 0 else VERDE_SCURO
                else:
                    c = VERDE if luce and (x + y) % 3 == 0 else VERDE_SCURO
                if d > r - 1.2 - lobi and not luce:
                    c = CONTORNO
                t.punto(x, y, c)
            elif ombra <= r:
                t.punto(x, y, CONTORNO)
    t.elementi["chioma"] += 1
    return t


def cipresso(fondo=VERDE):
    """Un cipresso di 1x2 tile: il fuso scuro e stretto, la punta in alto, l'ombra lunga a destra."""
    t = Tela(1, 2, fondo)
    for y in range(16):
        meta = 1 if y < 3 else (2 if y < 6 or y > 13 else 3)
        for x in range(8):
            if abs(x - 3.5) <= meta - 0.5:
                t.punto(x, y, VERDE if x < 3 and y % 3 == 0 else VERDE_SCURO)
            elif x == int(3.5 + meta) and y > 2:
                t.punto(x, y, CONTORNO)
    t.elementi["cipresso"] += 1
    return t


# --- gli edifici della storia v2 (le schede degli amici, copione/05_npc_amici.md) ----------------------
def _cerchio(t, cx, cy, r, c, pieno=True):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
            if (d <= r if pieno else abs(d - r) < 0.7):
                t.punto(x, y, c)


def _facciata(w, h, faccia):
    """Il rettangolo (x, y, larghezza, altezza) in pixel della facciata che si vede."""
    fh = max(2, min(h - 2, h // 3))
    if faccia == "basso":
        return 0, (h - fh) * 8, w * 8, fh * 8
    if faccia == "destra":
        return w * 8 - 8, 0, 8, h * 8
    return 0, 0, 8, h * 8


def _ruota(t, cx, cy, r):
    _cerchio(t, cx, cy, r, LEGNO_SCURO, pieno=False)
    for dx, dy in ((0, 1), (1, 0), (1, 1), (1, -1)):
        for k in range(-r + 1, r):
            t.punto(cx + dx * k, cy + dy * k, LEGNO)
    t.punto(cx, cy, CONTORNO)


def casa_medico(w, h, info):
    """La casa del medico a San Martino: una casa di pietra col portone e, accanto, l'insegna col vaso
    delle urine, il segno del medico medievale."""
    t = generico("casa_medico", "Casa del medico", w, h, info["faccia"], 1)
    x, y, fw, fh = _facciata(w, h, info["faccia"])
    sx, sy = x + fw // 2 + 8, y + 3
    t.rett(sx - 1, sy, 9, 1, LEGNO_SCURO)
    t.rett(sx, sy + 1, 7, 7, LEGNO)
    _cerchio(t, sx + 3.5, sy + 5, 2, ACQUA)
    t.rett(sx + 3, sy + 1, 1, 2, ACQUA)
    t.elementi["insegna"] += 1
    t.contorno()
    return t


def bottega_carradore(w, h, info):
    """La bottega del carradore a Quaranta Martiri: il portone largo da cui escono i carri, le ruote
    cerchiate di ferro appoggiate al muro, il carro."""
    t = generico("bottega_carradore", "Bottega del carradore", w, h, info["faccia"], 3)
    x, y, fw, fh = _facciata(w, h, info["faccia"])
    if fw > fh:
        t.rett(x + fw // 2 - 8, y + fh - 14, 16, 14, LEGNO_SCURO)
        for k, cx in enumerate((x + 6, x + fw - 7)):
            _ruota(t, cx, y + fh - 6, 4)
    else:
        t.rett(x + 1, y + fh // 2 - 8, 6, 16, LEGNO_SCURO)
        for cy in (y + 6, y + fh - 7):
            _ruota(t, x + 4, cy, 3)
    t.elementi["ruote"] += 1
    t.contorno()
    return t


def spezieria(w, h, info):
    """La spezieria con l'ospizio a San Pietro: la vetrina coi vasi colorati sugli scaffali e, a destra,
    il portico ad archi dell'ospizio dove si curano i malati."""
    t = generico("spezieria", "Spezieria e ospizio", w, h, info["faccia"], 2)
    x, y, fw, fh = _facciata(w, h, info["faccia"])
    vx, vy = x + 4, y + 3
    t.rett(vx, vy, fw // 2 - 8, 10, LEGNO_SCURO)
    for r in range(2):
        t.rett(vx, vy + 4 + r * 5, fw // 2 - 8, 1, LEGNO)
        for k in range(vx + 1, vx + fw // 2 - 9, 3):
            t.punto(k, vy + 3 + r * 5, (ACQUA, COTTO_LUCE, VERDE, PIETRA_LUCE)[(k + r) % 4])
            t.punto(k, vy + 2 + r * 5, (ACQUA, COTTO_LUCE, VERDE, PIETRA_LUCE)[(k + r) % 4])
    for k in range(2):
        # il portico dell'ospizio: muro di fondo in ombra e parapetto chiaro, non un vano nero (custode
        # visivo, 4 nov: il nero aperto e' riservato alle porte vere)
        ax, ay = x + fw // 2 + 4 + k * 12, y + fh - 14
        t.arco(ax, ay, 10, 14, PIETRA_SCURA)
        t.rett(ax + 1, ay + 9, 8, 1, PIETRA_LUCE)
        t.rett(ax + 1, ay + 10, 8, 4, PIETRA_CHIARA)
        t.rett(ax + 4, ay + 10, 2, 4, PIETRA)
    t.elementi["vasi"] += 1
    t.elementi["portico"] += 1
    t.contorno()
    return t


def taverna(w, h, info):
    """La taverna del corso a San Pietro, di Padellino: la frasca verde appesa sopra la porta (il segno
    dell'osteria) e la botte accanto."""
    t = generico("taverna", "Taverna del corso", w, h, info["faccia"], 4)
    x, y, fw, fh = _facciata(w, h, info["faccia"])
    fx, fy = x + fw // 2 + 7, y + 2
    t.rett(fx, fy, 1, 3, LEGNO_SCURO)
    _cerchio(t, fx + 0.5, fy + 6, 3, VERDE)
    _cerchio(t, fx - 1, fy + 5, 1.5, VERDE_SCURO)
    _cerchio(t, x + 7, y + fh - 5, 4, LEGNO)
    t.rett(x + 3, y + fh - 6, 9, 1, LEGNO_SCURO)
    t.rett(x + 3, y + fh - 3, 9, 1, LEGNO_SCURO)
    t.elementi["frasca"] += 1
    t.contorno()
    return t


def bottega_conti(w, h, info):
    """La bottega dei conti e dei congegni a Sant'Agostino, di Fazio e Lauretta: la porta e l'insegna con
    la ruota dentata di un congegno."""
    t = generico("bottega_conti", "Bottega dei conti e dei congegni", w, h, info["faccia"], 5)
    x, y, fw, fh = _facciata(w, h, info["faccia"])
    cx, cy = (x + fw // 2, y + 6) if fw > fh else (x + 4, y + fh // 2 - 14)
    _cerchio(t, cx, cy, 3.2, PIETRA_LUCE)
    for dx, dy in ((0, -4), (0, 4), (-4, 0), (4, 0), (3, 3), (-3, -3), (3, -3), (-3, 3)):
        t.punto(cx + dx, cy + dy, PIETRA_LUCE)
    t.punto(cx, cy, CONTORNO)
    t.elementi["congegno"] += 1
    t.contorno()
    return t


def calcara(w, h, info):
    """La calcara fuori Porta Romana, di Ragnetto: il forno di pietre a secco dove si cuoce il calcare, visto di
    fronte come le case: la cupola di conci, la bocca accesa in basso, il fumo in cima. Prima era visto dall'alto, un
    disco grigio con una macchia bianca che nessuno riconosceva (23 dic 2026)."""
    t = Tela(w, h, PIETRA_SCURA)                          # il cortile in ombra dietro il forno
    W, H = w * 8, h * 8
    cx, alto, mezza = W // 2, H - 8, W // 2 - 2
    for y in range(H - alto, H):
        v = (H - 1 - y) / (alto - 1)                      # 0 a terra, 1 in cima
        largo = int(mezza * (1 - v ** 2.6) ** 0.5) if v < 1 else 3
        for x in range(cx - largo, cx + largo):
            riga = (H - 1 - y) // 4
            giunto = (H - 1 - y) % 4 == 3 or (x + riga * 3) % 7 == 0
            c = PIETRA if giunto else PIETRA_CHIARA
            if x < cx - largo + 2:
                c = PIETRA_LUCE
            elif x > cx + largo * 0.55:
                c = PIETRA_SCURA if giunto or x > cx + largo - 3 else PIETRA
            t.punto(x, y, c)
    # il camino e due sbuffi di fumo
    t.rett(cx - 4, H - alto - 1, 8, 3, CONTORNO)
    for sx, sy, r in ((cx + 1, H - alto - 4, 2), (cx + 4, H - alto - 7, 1)):
        _cerchio(t, sx, max(r, sy), r, PIETRA_LUCE)
    # la bocca: il vano nero col fuoco basso
    # (rialzata e piena di fuoco: raso terra e nera sembrava una porta aperta)
    t.arco(cx - 5, H - 17, 10, 10, CONTORNO)
    for x in range(cx - 4, cx + 4):
        fiamma = 5 + (x * 5) % 3
        t.rett(x, H - 7 - fiamma, 1, fiamma, COTTO_CHIARO)
        t.rett(x, H - 10, 1, 3, COTTO_LUCE)
    t.rett(cx - 7, H - 7, 14, 2, PIETRA_LUCE)
    t.elementi["bocca"] += 1
    t.contorno()
    return t


def banco_montano(w, h, info):
    """Il banco di Montano sotto le case di via dei Consoli: la tenda a strisce, il tavolo con le pinze del
    cavadenti e una tavoletta dipinta."""
    t = Tela(w, h)
    for x in range(w * 8):
        for y in range(6):
            t.punto(x, y, COTTO_CHIARO if (x // 4) % 2 else PIETRA_LUCE)
    for x in range(0, w * 8, 4):
        t.punto(x, 6, COTTO_SCURO)
    t.rett(1, 6, 1, h * 8 - 6, LEGNO_SCURO)
    t.rett(w * 8 - 2, 6, 1, h * 8 - 6, LEGNO_SCURO)
    t.rett(2, 10, w * 8 - 4, 4, LEGNO)
    t.rett(5, 8, 7, 5, PIETRA_LUCE)
    t.rett(6, 9, 5, 3, ACQUA)
    t.punto(8, 10, VERDE)
    t.rett(18, 9, 4, 1, PIETRA_SCURA)
    t.punto(21, 8, PIETRA_SCURA)
    t.elementi["tenda"] += 1
    t.contorno()
    return t


PITTORI.update({"casa_medico": casa_medico, "bottega_carradore": bottega_carradore, "spezieria": spezieria,
                "taverna": taverna, "bottega_conti": bottega_conti, "calcara": calcara, "banco_montano": banco_montano})


# --- le botteghe leggibili (SV2b3): insegne grandi e oggetti davanti alla porta -------------------------
# Nei fondali 1 tile = 8 px: i segni del mestiere di SV2b2 erano di 3-7 px e dalla vista di gioco le
# botteghe sembravano case qualsiasi. Qui ogni bottega riceve un'insegna appesa di 14x12 px sul bordo
# del tetto, con un'icona che si legge da lontano, e due o tre oggetti a misura di personaggio (8-12 px)
# sulla facciata, accanto alla porta. tests/test_mondo.py (Botteghe) conta i pixel dei segni.
SEGNI_MINIMI = 60          # pixel di insegna e oggetti che ogni bottega deve avere almeno


def _insegna(t, x, y, icona):
    """Il cartello appeso: staffa di ferro, tavola di legno incorniciata, l'icona dentro (10x8)."""
    t.rett(x + 6, y, 2, 2, CONTORNO)
    t.rett(x, y + 2, 14, 12, CONTORNO)
    t.rett(x + 1, y + 3, 12, 10, LEGNO)
    icona(t, x + 2, y + 4)
    t.segni += 14 * 12


def _icona_vaso(t, x, y):          # il medico: l'ampolla
    t.rett(x + 4, y, 2, 3, PIETRA_LUCE)
    _cerchio(t, x + 5, y + 5, 3, ACQUA)
    t.punto(x + 4, y + 4, PIETRA_LUCE)


def _icona_ruota(t, x, y):         # il carradore
    _ruota(t, x + 5, y + 4, 4)


def _icona_mortaio(t, x, y):       # la spezieria: mortaio e pestello
    t.rett(x + 1, y + 4, 8, 4, PIETRA_LUCE)
    t.rett(x + 2, y + 7, 6, 1, PIETRA)
    t.rett(x + 6, y, 1, 5, LEGNO_SCURO)
    t.rett(x + 5, y, 3, 1, LEGNO_SCURO)


def _icona_frasca(t, x, y):        # la taverna: la frasca e il fiasco
    _cerchio(t, x + 3, y + 3, 3, VERDE)
    t.punto(x + 2, y + 2, VERDE_SCURO)
    t.rett(x + 7, y + 2, 2, 2, PIETRA_LUCE)
    t.rett(x + 6, y + 4, 4, 4, VERDE_SCURO)


def _icona_abaco(t, x, y):         # i conti: l'abaco
    t.rett(x, y, 10, 8, LEGNO_SCURO)
    t.rett(x + 1, y + 1, 8, 6, LEGNO)
    for r in range(3):
        t.rett(x + 1, y + 2 + r * 2, 8, 1, PIETRA_SCURA)
        for k in range(r % 2, 4, 1):
            t.punto(x + 2 + k * 2 - r % 2, y + 2 + r * 2, COTTO_LUCE)


def _icona_dente(t, x, y):         # Montano: il dente e la cornice
    t.rett(x, y, 10, 8, COTTO_CHIARO)
    t.rett(x + 3, y + 1, 4, 4, PIETRA_LUCE)
    t.punto(x + 3, y + 5, PIETRA_LUCE)
    t.punto(x + 6, y + 5, PIETRA_LUCE)
    t.punto(x + 3, y + 6, PIETRA_LUCE)
    t.punto(x + 6, y + 6, PIETRA_LUCE)


def _botte(t, x, y):
    t.rett(x, y, 8, 10, LEGNO)
    t.rett(x, y + 2, 8, 1, LEGNO_SCURO)
    t.rett(x, y + 7, 8, 1, LEGNO_SCURO)
    t.rett(x + 3, y + 4, 2, 2, LEGNO_SCURO)
    t.segni += 80


def _vaso_erbe(t, x, y):
    t.rett(x + 1, y + 4, 6, 6, COTTO_LUCE)
    t.rett(x + 1, y + 4, 6, 1, COTTO_SCURO)
    _cerchio(t, x + 4, y + 2, 2.5, VERDE)
    t.segni += 50


def _panca(t, x, y, w):
    t.rett(x, y, w, 2, LEGNO)
    t.rett(x + 1, y + 2, 1, 3, LEGNO_SCURO)
    t.rett(x + w - 2, y + 2, 1, 3, LEGNO_SCURO)
    t.segni += w * 2


def _fumo(t, x, y):
    for k, (dx, r) in enumerate(((0, 2.5), (2, 3), (-1, 3.5), (2, 4))):
        _cerchio(t, x + dx, y - k * 5, r, PIETRA_LUCE if k % 2 else PIETRA_CHIARA)
    t.segni += 120


def _con_segni(pittore, icona, oggetti):
    def disegna(w, h, info):
        t = pittore(w, h, info)
        t.segni = 0
        x, y, fw, fh = _facciata(w, h, info["faccia"])
        # l'insegna pende dal bordo del tetto, sopra la facciata e lontana dalla porta
        if info["faccia"] == "basso":
            _insegna(t, max(1, w * 8 - 18), max(0, y - 6), icona)
        elif info["faccia"] == "sinistra":
            _insegna(t, 1, max(0, h * 4 - 22), icona)
        else:
            _insegna(t, w * 8 - 15, max(0, h * 4 - 22), icona)
        oggetti(t, w, h, info["faccia"], x, y, fw, fh)
        t.elementi["insegna_grande"] += 1
        t.contorno()
        return t
    disegna.__doc__ = pittore.__doc__
    return disegna


def _ogg_medico(t, w, h, faccia, x, y, fw, fh):
    # la porta del medico e' di un altro colore (cotto chiaro), con la panca per chi aspetta
    t.arco(w * 4 - 5, h * 8 - 14, 10, 14, COTTO_LUCE)
    t.segni += 60
    _panca(t, 3, h * 8 - 6, 12)


def _ogg_carradore(t, w, h, faccia, x, y, fw, fh):
    for k in range(3):
        _ruota(t, x + 4, y + 12 + k * 12, 5)
    t.segni += 3 * 40


def _ogg_spezieria(t, w, h, faccia, x, y, fw, fh):
    t.arco(x + fw // 2 - 14, h * 8 - 14, 10, 14, ACQUA_SCURA)
    for k in range(3):
        _vaso_erbe(t, x + 3 + k * 9, h * 8 - 10)


def _ogg_taverna(t, w, h, faccia, x, y, fw, fh):
    _botte(t, x + 2, h * 8 - 11)
    _botte(t, x + 11, h * 8 - 11)
    _panca(t, w * 8 - 16, h * 8 - 6, 14)


def _ogg_conti(t, w, h, faccia, x, y, fw, fh):
    # la bilancia appesa accanto alla porta
    bx = x - 1 if faccia == "destra" else x + 1
    t.rett(bx + 3, y + 8, 1, 8, CONTORNO)
    t.rett(bx, y + 9, 7, 1, CONTORNO)
    t.rett(bx, y + 10, 2, 2, PIETRA_LUCE)
    t.rett(bx + 5, y + 10, 2, 2, PIETRA_LUCE)
    _vaso_erbe(t, bx, h * 8 - 12)
    t.segni += 30


def _ogg_calcara(t, w, h, faccia, x, y, fw, fh):
    _fumo(t, w * 4, h * 4 - 4)
    for k in range(2):
        t.rett(2 + k * 7, h * 8 - 8, 6, 6, PIETRA_LUCE)
        t.rett(2 + k * 7, h * 8 - 8, 6, 1, PIETRA)
    t.segni += 72


def _ogg_montano(t, w, h, faccia, x, y, fw, fh):
    # lo sgabello e la tavoletta dipinta grande appoggiata al banco
    t.rett(w * 8 - 10, h * 8 - 6, 6, 2, LEGNO)
    t.rett(w * 8 - 9, h * 8 - 4, 1, 3, LEGNO_SCURO)
    t.rett(w * 8 - 6, h * 8 - 4, 1, 3, LEGNO_SCURO)
    t.segni += 20


BOTTEGHE = {"casa_medico": (_icona_vaso, _ogg_medico), "bottega_carradore": (_icona_ruota, _ogg_carradore),
            "spezieria": (_icona_mortaio, _ogg_spezieria), "taverna": (_icona_frasca, _ogg_taverna),
            "bottega_conti": (_icona_abaco, _ogg_conti), "calcara": (_icona_frasca, _ogg_calcara),
            "banco_montano": (_icona_dente, _ogg_montano)}
BOTTEGHE["calcara"] = (None, _ogg_calcara)
BOTTEGHE_BASE = {m: PITTORI[m] for m in BOTTEGHE}     # i pittori di SV2b2, per le negative
for _mid, (_icona, _ogg) in BOTTEGHE.items():
    if _icona is None:
        _base = PITTORI[_mid]

        def _solo_oggetti(w, h, info, _base=_base, _ogg=_ogg):
            t = _base(w, h, info)
            t.segni = 0
            x, y, fw, fh = _facciata(w, h, info["faccia"])
            _ogg(t, w, h, info["faccia"], x, y, fw, fh)
            t.elementi["insegna_grande"] += 1
            t.contorno()
            return t
        PITTORI[_mid] = _solo_oggetti
    else:
        PITTORI[_mid] = _con_segni(PITTORI[_mid], _icona, _ogg)
