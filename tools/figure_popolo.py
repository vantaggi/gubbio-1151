#!/usr/bin/env python3
"""La gente della citta' (pezzo VIVA): NPC, amici, mestieri e passanti ridisegnati allo standard grafico.

Prima (tools/figure_npc.py) gli NPC erano cinque sagome piatte alte 16 pixel, con due toni per materiale e
nessuna posa. Qui ogni persona nasce dallo scheletro della Guida di stile (stile/dati/pose.json, scelta 11:
testa, collo, bacino, mani, piedi in uno sprite 16x32) e da un COSTUME: veste, capelli, copricapo, grembiule,
accessorio del mestiere. Le passate di ombreggiatura, separazione e contorno sono quelle della classe Figura
di tools/sagome_battaglia.py (STANDARD_GRAFICO.md, regole L1, L2, L3, P1), cosi' la gente della mappa sta
allo stesso livello delle sagome della battaglia.

Regole dello standard che valgono qui:
  M1  sprite 16x32, persona alta 22-24 pixel, piedi alla riga 31 (un bambino due terzi, chi e' bassa 2 px meno)
  A5  da fermo il respiro: 2 fotogrammi da 30 vblank, il corpo si abbassa di 1 pixel
  A6  camminata in 3 direzioni (giu', su, destra; sinistra specchiata), 6 fotogrammi da 6 vblank
  A7  chi parla si gira: ogni NPC ha anche la posa di riposo di schiena e di lato
  L4  sotto i piedi un'ombra ellittica 10x3 nel tono d'ombra del suolo (pietra calcarea 1)
  C1  tutti i colori dalle rampe della Guida; una palette sola per tutta la gente (PALETTE_POPOLO), che di
      notte prende le rampe 'notte' (L5)

La palette (16 voci, la stessa per tutti: il GBA ha 16 palette di sprite e in una piazza stanno 15 persone):
  0 trasparente, 1 contorno (neutri 0), 2 azzurro di guado (cielo e acqua 2), 3-4 pelle (gli stessi due toni di
  Ubaldo, Giorgio e Antonio), 5-7 legno e cuoio 1-3, 8 ombra del suolo (pietra 1),
  9-11 neutri 2-4 (lana, ferro, lino), 12-13 vermiglio 1-2, 14-15 verde dei monti 1-2.

    python3 tools/figure_popolo.py tavola.png        # la tavola di controllo (Pillow)
"""
import json
import math
import os
import sys

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RADICE, "tools"))
import sagome_battaglia as SB  # noqa: E402
sys.path.insert(0, os.path.join(RADICE, "stile"))
import stile as S  # noqa: E402

LATO_W, LATO_H = 16, 32
POSE_JSON = json.load(open(os.path.join(RADICE, "stile", "dati", "pose.json"), encoding="utf-8"))

PALETTE_POPOLO = [
    ("neutri", 0), ("neutri", 0),
    ("cielo e acqua", 2), ("pelle", 1), ("pelle", 2),
    ("legno e cuoio", 1), ("legno e cuoio", 2), ("legno e cuoio", 3),
    ("pietra calcarea", 1),
    ("neutri", 2), ("neutri", 3), ("neutri", 4),
    ("vermiglio comunale", 1), ("vermiglio comunale", 2),
    ("verde dei monti", 1), ("verde dei monti", 2),
]
OMBRA_SUOLO = 8
# i materiali: (ombra, base, luce) come indici di PALETTE_POPOLO
MATERIALI = {
    "pelle": (3, 4, 4),         # come SB.PELLE: la gente ha la faccia chiara dei protagonisti
    "cuoio": (5, 6, 7),         # legno, cuoio, saio, capelli castani
    "scuro": (5, 5, 6),         # capelli neri e mori, ferro brunito
    "lana": (9, 10, 11),        # lana grezza, ferro, lino
    "grigio": (9, 9, 10),       # ferro, capelli grigi
    "lino": (10, 11, 11),       # bianco: veli, camicie, barbe bianche
    "rosso": (12, 13, 3),       # vermiglio comunale (la luce e' il rosa della pelle, quasi lo stesso del tono 3)
    "verde": (14, 15, 7),       # il verde dei monti (luce sul cuoio chiaro)
    "blu": (9, 2, 10),          # panno tinto col guado (una voce sola: ombra e luce sui neutri)
    "biondo": (6, 7, 7),        # paglia e legno chiaro: solo oggetti, mai vesti ne' capelli (e' il tono del lastrico)
}
SINGOLI = {"occhio": 1, "oro": 7, "brace": 13, "bianco": 11, "ombra": OMBRA_SUOLO}
DIREZIONI = ("giu", "su", "destra")
FOTOGRAMMI_CAMMINATA = len(POSE_JSON["animazioni"]["camminata"]["fotogrammi"])


def _indici():
    return {nome: t for nome, t in MATERIALI.items()}


# --- lo scheletro dai giunti di pose.json ---------------------------------------------------------------
class Giunti:
    """I giunti di un fotogramma in una direzione, abbassati di 'giu' pixel sopra il bacino (chi e' bassa) e
    rimpiccioliti verso i piedi con 'scala' (il bambino)."""

    def __init__(self, g, giu=0, scala=1.0):
        piedi = POSE_JSON["linea_piedi"]

        def p(nome, sopra=True):
            x, y = g[nome]
            if scala != 1.0 and sopra:
                y = piedi - (piedi - y) * scala
                x = 8 + (x - 8) * (0.85 + 0.15 * scala)
            if sopra:
                y += giu
            return (x, y)

        self.testa, self.collo, self.bacino = p("testa"), p("collo"), p("bacino")
        self.mano_a, self.mano_b = p("mano_a"), p("mano_b")
        self.piede_a, self.piede_b = p("piede_a", False), p("piede_b", False)
        self.scala = scala


def giunti_di(animazione, fotogramma, direzione, giu=0, scala=1.0):
    f = POSE_JSON["animazioni"][animazione]["fotogrammi"][fotogramma]["giunti"]
    return Giunti(f.get(direzione, f.get("giu", f)), giu, scala)


# --- il costume ----------------------------------------------------------------------------------------
class Costume:
    def __init__(self, veste="cuoio", lunga=False, calze="cuoio", scarpe="scuro", capelli=("cuoio", "corti"),
                 barba=None, grembiule=None, cintura=None, mantello=None, giu=0, scala=1.0, largo=0,
                 accessorio=None, maniche=None, sotto="scuro"):
        self.veste, self.lunga, self.calze, self.scarpe = veste, lunga, calze, scarpe
        self.capelli, self.barba, self.grembiule, self.cintura = capelli, barba, grembiule, cintura
        self.mantello, self.giu, self.scala, self.largo = mantello, giu, scala, largo
        self.accessorio = accessorio
        self.maniche = maniche or veste
        self.sotto = sotto              # i capelli che escono dal copricapo o attorno alla testa calva

    def con(self, **kw):
        c = Costume.__new__(Costume)
        c.__dict__.update(self.__dict__)
        c.__dict__.update(kw)
        if "veste" in kw and "maniche" not in kw:
            c.maniche = kw["veste"]
        return c


def _gambe(f, s, c, direzione):
    bx, by = s.bacino
    if direzione == "destra":
        anche = ((bx - 0.5, by), (bx + 0.5, by))
    else:
        anche = ((bx - 2, by), (bx + 1.5, by))
    for (ax, ay), piede in zip(anche, (s.piede_b, s.piede_a) if direzione == "destra" else (s.piede_a, s.piede_b)):
        f.parte_nuova("gamba", c.calze).arto([(ax, ay), (piede[0], piede[1] - 1.5)], 2)
    f.parte_nuova("scarpa", c.scarpe)
    for x, y in (s.piede_a, s.piede_b):
        if direzione == "destra":
            f.rett(x - 1, y - 1, 3, 2)
        else:
            f.rett(x - 1, y - 1, 2.5, 2)


def _busto(f, s, c, direzione, passo=False):
    cx, cy = s.collo
    bx, by = s.bacino
    # di lato le spalle sono larghe 7-8 px come il profilo di Ubaldo (M2, revisione del custode visivo 4 nov),
    # la vita un po' meno; di fronte 8 px
    mezzo = (3.5 if direzione == "destra" else 3.8) + c.largo
    vita = (2.9 if direzione == "destra" else 3.8) + c.largo
    if direzione == "destra":
        cx += 1.5 if passo else 1   # il busto di lato e' inclinato in avanti, un po' di piu' nel passo
    if c.lunga:
        orlo = max(s.piede_a[1], s.piede_b[1]) - 1.5
        largo_orlo = (3.6 if direzione == "destra" else 4.8) + c.largo
        if direzione == "destra":
            # di lato la veste lunga segue il passo: l'orlo va dal piede dietro a quello davanti
            avanti = max(s.piede_a[0], s.piede_b[0]) + 1.5
            dietro = min(s.piede_a[0], s.piede_b[0]) - 1.5
            punti = [(cx - mezzo, cy), (cx + mezzo, cy), (bx + vita, by), (max(avanti, bx + 3), orlo),
                     (min(dietro, bx - 3), orlo), (bx - vita, by)]
        else:
            punti = [(cx - mezzo, cy), (cx + mezzo, cy), (bx + mezzo, by), (bx + largo_orlo, orlo),
                     (bx - largo_orlo, orlo), (bx - mezzo, by)]
    else:
        orlo = by + 3.5 * s.scala
        largo_orlo = vita + 1
        punti = [(cx - mezzo, cy), (cx + mezzo, cy), (bx + largo_orlo, orlo), (bx - largo_orlo, orlo)]
    f.parte_nuova("veste", c.veste).poligono(punti)
    if c.grembiule and direzione != "su":
        g0 = by - 4
        f.parte_nuova("grembiule", c.grembiule).poligono(
            [(bx - 2.5, g0), (bx + 2.5, g0), (bx + 3, orlo - 0.5), (bx - 3, orlo - 0.5)] if direzione == "giu" else
            [(bx + 0.5, g0), (bx + 2.8, g0), (bx + 3.4, orlo - 0.5), (bx + 1, orlo - 0.5)])
    if c.cintura:
        f.dettaglio_rett(bx - mezzo + 0.5, by - 1, 2 * mezzo, 1, c.cintura)
    return orlo


def _braccio(f, s, c, spalla, mano):
    f.parte_nuova("braccio", c.maniche).arto([spalla, mano], 2)
    f.parte_nuova("mano", "pelle").rett(mano[0] - 1, mano[1] - 0.5, 2, 2)


# Le teste sono disegnate a mano, un modello per direzione e stile: a 6 pixel di faccia un'ellisse ombreggiata non
# basta a dire chi e' (revisione del 23 dic 2026: nuche color pelle, capelli del tono del lastrico, visi scuri).
# Prima colonna = testa - 4, prima riga = testa - 4. L M N = luce, base e ombra del copricapo o dei capelli;
# q r = i capelli sotto il copricapo (base, ombra); s d = pelle (base, ombra); e = occhio; il resto e' vuoto.
_VISO = [".sessed.", ".sssssd.", "..ssdd..", "...dd..."]
_VISO_LATO = [".qqdses..", ".qqsssss.", "..qssdd..", "...ddd..."]
TESTE = {
    "corti": {
        "giu": ["..LLMM..", ".LMMMMN.", ".MMMMMN.", ".MssssN."] + _VISO,
        "su": ["..LLMM..", ".LMMMMN.", ".MMMMMN.", ".MMMMMN.", ".MMMMMN.", ".MMMMNN.", "..MNNN..", "...dd..."],
        "destra": ["..LLMM...", ".LMMMMM..", ".MMMMMN..", ".MMMsss..", ".MMdses..", ".MMsssss.", "..Nssdd..", "...ddd..."],
    },
    "berretto": {
        "giu": ["..LMMM..", ".LMMMMN.", ".MMMMMN.", "NNNNNNNN"] + _VISO,
        "su": ["..LMMM..", ".LMMMMN.", ".MMMMMN.", "NNNNNNNN", ".qqqqqr.", ".qqqqrr.", "..qrrr..", "...dd..."],
        "destra": ["..LMMM...", ".LMMMMN..", ".MMMMMN..", "NNNNNNNN."] + _VISO_LATO,
    },
    "elmo": {
        "giu": ["...LM...", "..LMMN..", ".LMMMMN.", "NLMMMMNN"] + _VISO,
        "su": ["...LM...", "..LMMN..", ".LMMMMN.", "NLMMMMNN", ".MMMMMN.", ".MMMMMN.", "..NNNN..", "...dd..."],
        "destra": ["...LM....", "..LMMN...", ".LMMMMN..", "NLMMMMNN.", ".MNdses..", ".MNsssss.", "..Nssdd..", "...ddd..."],
    },
    "calvo": {
        "giu": ["..ssss..", ".ssssss.", ".sssssd.", "qssssssr", "qsessedr", ".sssssd.", "..ssdd..", "...dd..."],
        "su": ["..ssss..", ".ssssss.", ".sssssd.", "qsssssdr", "qqqqqqqr", ".qqqqrr.", "..dddd..", "...dd..."],
        "destra": ["..ssss...", ".ssssss..", ".ssssss..", ".qqssss..", ".qqdses..", ".qqsssss.", "..rssdd..", "...ddd..."],
    },
    "velo": {
        "giu": ["..LMMM..", ".LMMMMN.", "LMMMMMNN", "MssssssN", "MsessedN", "MsssssdN", "MMssddNN", "MMMddNNN", ".MMMNNN."],
        "su": ["..LMMM..", ".LMMMMN.", "LMMMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMNNN", ".MMMNNN."],
        "destra": ["..LMMM...", ".LMMMMM..", "LMMMMMM..", "MMMMNss..", "MMMNses..", "MMMNssss.", "MMMNsdd..", "MMMNNd...", ".MMMNN..."],
    },
    "cappuccio": {
        "giu": ["...LM...", "..LMMN..", ".LMMMMN.", "LMNNNNMN", "MsessedN", "MsssssdN", "MMNsddNN", ".MMNNNN.", ".MMMMNN."],
        "su": ["...LM...", "..LMMN..", ".LMMMMN.", "LMMMMMNN", "MMMMMMNN", "MMMMMMNN", ".MMMMNN.", "..MMNN..", "...MN..."],
        "destra": ["..LMM....", ".LMMMM...", "LMMMMMN..", "MMMMNNs..", "MMMNdes..", "MMMNssss.", "MMMNsdd..", ".MMNNN...", "..MMNN..."],
    },
    "lunghi": {
        "giu": ["..LLMM..", ".LMMMMN.", "LMMMMMMN", "MMssssNN", "MsessedN", "MsssssdN", "MMssddNN", "MM.dd.NN", "MM....NN", "MN....NN", ".N....N."],
        "su": ["..LLMM..", ".LMMMMN.", "LMMMMMNN", "MMLMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMMNN", "MMMMMMNN", ".MMMMNN.", "..MNNN.."],
        "destra": ["..LLMM...", ".LMMMMN..", "LMMMMMM..", "MMMMMss..", "MMMdses..", "MMMsssss.", "MMMNsdd..", "MMMNdd...", "MMMN.....", ".MMN.....", "..N......"],
    },
}
# la barba: sotto la bocca, coi basettoni; la riga sotto gli occhi resta di pelle. b B = base e ombra
BARBE = {
    "giu": {6: ".b....B.", 7: ".bbbbbB.", 8: "..bbbB..", 9: "...bB..."},
    "destra": {6: "....b....", 7: "....bbbB.", 8: ".....bbB.", 9: "......B.."},
}


def _testa(f, s, c, direzione):
    x0, y0 = int(math.floor(s.testa[0])) - 4, int(math.floor(s.testa[1])) - 4
    mat, stile = c.capelli
    colori = {"L": (mat, 2), "M": (mat, 1), "N": (mat, 0), "q": (c.sotto, 1), "r": (c.sotto, 0),
              "s": ("pelle", 1), "d": ("pelle", 0), "e": "occhio"}
    righe = dict(enumerate(TESTE[stile][direzione]))
    f.parte_nuova("testa", "pelle")
    for strato, tinte in ((righe, colori),
                          (BARBE.get(direzione, {}) if c.barba else {}, {"b": (c.barba, 1), "B": (c.barba, 0)})):
        for j, riga in strato.items():
            for i, ch in enumerate(riga):
                if ch != ".":
                    f.punto(x0 + i, y0 + j)
                    f.dettaglio(x0 + i, y0 + j, tinte[ch])


LUCI = {}   # luce -> basi dei materiali che la usano (i toni sono condivisi: una luce puo' essere la base di un altro)
for _nome, (_o, _b, _l) in MATERIALI.items():
    if _l != _b and _nome != "pelle":
        LUCI.setdefault(_l, set()).add(_b)
del _nome, _o, _b, _l


def base_se_orfana(px, x, y):
    """P3: la base a cui deve tornare la luce in (x, y), o None. E' orfana se nessuno degli 8 vicini ha il suo tono e
    almeno 5 sono la base dello stesso materiale; con meno e' un dettaglio disegnato (fibbia, vetro), non una luce."""
    v = px[y][x]
    if v not in LUCI:
        return None
    vicini = [px[y + j][x + i] for j in (-1, 0, 1) for i in (-1, 0, 1)
              if (i or j) and 0 <= x + i < len(px[0]) and 0 <= y + j < len(px)]
    if v in vicini:
        return None
    return next((b for b in sorted(LUCI[v]) if vicini.count(b) >= 5), None)


def senza_orfani(px):
    """P3: la luce corre continua lungo il bordo o non c'e'. Occhi e contorno non si toccano."""
    out = [r[:] for r in px]
    for y in range(len(px)):
        for x in range(len(px[0])):
            b = base_se_orfana(px, x, y)
            if b is not None:
                out[y][x] = b
    return out


class Tela(SB.Figura):
    """La Figura di sagome_battaglia, dove un dettaglio ricorda la parte su cui e' dipinto: se poi un'altra parte gli
    passa davanti (il braccio sulla cintura, un vaso sul viso), il dettaglio sparisce. 'specchio' ribalta la tela."""

    specchio = False

    def _fine(self, x, y):
        super()._fine(LATO_W - 1 - x if self.specchio else x, y)

    def dettaglio(self, x, y, colore):
        x, y = int(math.floor(x)), int(math.floor(y))
        if self.specchio:
            x = LATO_W - 1 - x
        if 0 <= x < self.w and 0 <= y < self.h:
            self.dettagli.append((x, y, colore, self.parte[y][x]))

    def pixel(self):
        self.dettagli = [d[:3] for d in self.dettagli if self.parte[d[1]][d[0]] == d[3]]
        # le braccia contano come dietro alla veste: hanno gia' la loro luce e la loro ombra, e una seconda riga
        # scura sul petto (L3) lo riduceva a macchie
        self.ordine.sort(key=lambda nome: not nome.startswith("braccio#"))
        return super().pixel()


def _con_accessorio(f, s, porta, direzione):
    f.specchio = direzione == "su" and porta.in_mano
    porta(f, s, "giu" if f.specchio else direzione)
    f.specchio = False


def figura(c, direzione="giu", animazione="riposo", fotogramma=0):
    """Le 32 righe di 16 indici di PALETTE_POPOLO di una persona col costume c."""
    s = giunti_di(animazione, fotogramma, direzione, c.giu, c.scala)
    if direzione == "destra" and getattr(c.accessorio, "in_mano", False):
        # di lato chi porta qualcosa la tiene davanti a se', come Ubaldo il pastorale: sul fianco finiva sul petto e
        # non si capiva che cos'era
        s.mano_a = (s.collo[0] + 4, s.collo[1] + 4)
        s.mano_b = (s.collo[0] + 3, s.collo[1] + 5)
    elif animazione == "camminata" and getattr(c.accessorio, "in_mano", False):
        # chi porta una lancia o una lanterna la tiene ferma col corpo: oscilla solo la mano libera
        s.mano_b = (s.mano_b[0], s.collo[1] + 5)
        if direzione == "su":
            s.mano_a = (s.mano_a[0], s.collo[1] + 5)
    f = Tela(32, PALETTE_POPOLO, _indici(), SINGOLI)
    cx, cy = s.collo
    if direzione == "destra":
        spalla_a, spalla_b = (cx + 0.5, cy + 1), (cx - 0.5, cy + 1)
    else:
        spalla_a, spalla_b = (cx - 3.5 - c.largo, cy + 1), (cx + 3 + c.largo, cy + 1)
    if direzione == "destra":
        _braccio(f, s, c, spalla_b, s.mano_b)            # il braccio dietro, sotto a tutto
    if not c.lunga:
        _gambe(f, s, c, direzione)
    else:
        f.parte_nuova("scarpa", c.scarpe)
        for x, y in (s.piede_a, s.piede_b):
            f.rett(x - 1, y - 1, 2.5, 2)
    porta = c.accessorio
    dietro = porta and (porta.dietro if direzione != "su" else porta.in_mano)
    if dietro:
        # di schiena quel che si tiene davanti sta dietro al corpo, dalla parte opposta dello schermo
        _con_accessorio(f, s, porta, direzione)
    _busto(f, s, c, direzione, animazione == "camminata")
    if c.mantello:
        bx, by = s.bacino
        f.parte_nuova("mantello", c.mantello).poligono(
            [(cx - 4.5 - c.largo, cy - 0.5), (cx + 4.5 + c.largo, cy - 0.5), (bx + 5.5, by + 2), (bx - 5.5, by + 2)]
            if direzione != "destra" else [(cx - 3.5, cy - 0.5), (cx + 1.5, cy - 0.5), (bx - 0.5, by + 3), (bx - 4.5, by + 2)])
    if direzione != "destra":
        _braccio(f, s, c, spalla_a, s.mano_a)
        _braccio(f, s, c, spalla_b, s.mano_b)
    _testa(f, s, c, direzione)
    if direzione == "destra":
        _braccio(f, s, c, spalla_a, s.mano_a)
    if porta and not dietro:
        _con_accessorio(f, s, porta, direzione)
    out = senza_orfani([riga[:LATO_W] for riga in f.pixel()[:LATO_H]])
    # l'ombra portata sotto i piedi (L4): un'ellisse 10x3 al centro dei piedi, dietro alla figura
    ox = (s.piede_a[0] + s.piede_b[0]) / 2
    for y in (LATO_H - 2, LATO_H - 1):
        for x in range(LATO_W):
            u = (x + 0.5 - ox) / 5.0
            v = (y + 0.5 - (LATO_H - 1.0)) / 1.5
            if u * u + v * v <= 1 and out[y][x] == 0:
                out[y][x] = OMBRA_SUOLO
    return out


# --- gli accessori dei mestieri -------------------------------------------------------------------------
# Ogni accessorio disegna sulla tela nella posa e nella direzione date; si appoggia alle mani (mano_b e' la
# mano a destra dello schermo nella vista di fronte, quella davanti di lato e' mano_a).
def accessorio(dietro=False, addosso=False):
    """dietro: sta sulla schiena (arco, faretra); addosso: in testa, in spalla o sul viso, e si disegna da solo in
    ogni direzione; se no e' in mano o sul petto."""
    def deco(fn):
        fn.dietro = dietro
        fn.in_mano = not dietro and not addosso
        return fn
    return deco


def _mano(s, direzione):
    return s.mano_a if direzione == "destra" else s.mano_b


def _altra(s, direzione):
    return s.mano_b if direzione == "destra" else s.mano_a


# le cifre dei disegni a mano degli oggetti: '#' e' lo stacco quasi nero dentro la sagoma, '.' trasparente
_CIFRE = {"#": "occhio", "m": ("cuoio", 0), "n": ("cuoio", 1), "o": ("cuoio", 2), "g": ("lana", 0), "l": ("lana", 1),
          "w": "bianco", "R": ("rosso", 0), "r": ("rosso", 1), "V": ("verde", 0), "v": ("verde", 1), "b": ("blu", 1),
          "p": ("pelle", 0), "P": ("pelle", 1)}


def _disegno(f, nome, x, y, righe):
    """Un oggetto disegnato pixel per pixel con l'angolo in alto a sinistra in (x, y), sempre dentro le colonne 1-14:
    a questa misura le forme geometriche si somigliano tutte."""
    x, y = max(1, min(15 - len(righe[0]), int(math.floor(x)))), int(math.floor(y))
    parte = f.parte_nuova(nome, "lino")
    celle = [(x + i, y + j, ch) for j, riga in enumerate(righe) for i, ch in enumerate(riga) if ch != "."]
    for i, j, _ in celle:
        parte.punto(i, j)
    for i, j, ch in celle:
        f.dettaglio(i, j, _CIFRE[ch])


@accessorio()
def martello(f, s, d):
    # il martello impugnato sotto la testa, all'altezza del petto (davanti alla bocca pareva una tazza)
    x, y = _mano(s, d)
    f.parte_nuova("manico", "biondo").linea(x, y + 5, x, y - 1)
    f.parte_nuova("ferro", "lana").rett(x - 3, y - 4, 6, 3)


@accessorio()
def vaso(f, s, d):
    x, y = _mano(s, d)
    f.parte_nuova("collo", "rosso").rett(x - 1, y - 5, 2, 2)
    f.parte_nuova("vaso", "rosso").ellisse(x, y, 3, 3.6)
    f.parte_nuova("bocca", "rosso").rett(x - 2, y - 6, 4, 1)
    f.dettaglio_rett(x - 2, y, 4, 1, "bianco")


@accessorio(addosso=True)
def bilanciere(f, s, d):
    """l'acquaiolo: il bastone sulle spalle e due secchi di legno pieni"""
    cx, cy = s.collo
    f.parte_nuova("bastone", "scuro").rett(1, cy, 14, 1)
    for x in (1, 12):
        f.parte_nuova("corda", "scuro").rett(x + 1, cy + 1, 1, 3)
        f.parte_nuova("secchio", "cuoio").rett(x, cy + 4, 3, 5)
        f.dettaglio_rett(x, cy + 4, 3, 1, ("blu", 1))


@accessorio()
def matassa(f, s, d):
    # il rotolo di corda: un anello aperto (dal buco si vede la veste), le spire oblique e il capo che esce di lato
    x, y = _mano(s, d)
    x -= 2
    anello = f.parte_nuova("matassa", "biondo")
    for j, tratti in enumerate(((-1, 2), (-3, 4), (-3, 4), (-4, 5), (-4, 5), (-4, 5), (-3, 4), (-3, 4), (-1, 2))):
        for i in range(tratti[0], tratti[1]):
            if not (2 <= j <= 6 and -1 <= i <= 1):
                anello.punto(x + i, y - 3 + j)
                if (i + j) % 3 == 0:
                    f.dettaglio(x + i, y - 3 + j, ("cuoio", 1))
    capo = f.parte_nuova("capo", "biondo")
    for i, j in ((-3, 6), (-4, 7), (-3, 8)):
        capo.punto(x + i, y + j)


@accessorio()
def lana_cardata(f, s, d):
    # la rocca alta di lato col bioccolo legato dal nastro; di profilo piu' bassa, che non copra il viso
    x, y = _mano(s, d)
    _disegno(f, "rocca", x - 1, y - (7 if d == "destra" else 11), (
        ".n..", ".n..", ".ww.", "wwwl", "wwwl", "rrrr", "wwll", ".wl.", ".n..", ".n..", ".n..", ".n..", ".n.."))


@accessorio()
def pezza_rossa(f, s, d):
    # il panno per gli stendardi appena tolto dalla tinta: gocciola
    x, y = _mano(s, d)
    f.parte_nuova("pezza", "rosso").poligono([(x - 3, y - 1), (x + 2, y - 1), (x + 3, y + 6), (x - 2, y + 6)])


@accessorio()
def pelle_conciata(f, s, d):
    # la pelle intera aperta fra le mani: le quattro zampe, il collo e la coda (piegata pareva un sacco)
    x, y = s.collo
    _disegno(f, "pelle", x - 4.5 + (3 if d == "destra" else 0), y + 2, (
        "oo..o..oo",
        "ooooooooo",
        ".ooooonn.",
        ".onoooon.",
        ".oooonon.",
        ".ooooonn.",
        "ooooooonn",
        "on..n..nn",
        "....n...."))


@accessorio(dietro=True)
def sacco_in_spalla(f, s, d):
    cx, cy = s.collo
    if d == "su":
        f.parte_nuova("sacco", "lana").ellisse(cx + 1, cy + 1, 4, 3.4)
        f.dettaglio(cx + 1, cy - 2, ("cuoio", 0))
    elif d == "destra":
        f.parte_nuova("sacco", "lana").ellisse(cx - 3.5, cy + 1, 3.6, 4)
    else:
        f.parte_nuova("sacco", "lana").ellisse(cx + 4, cy - 1.5, 3, 3.6)


@accessorio()
def bastone_pastore(f, s, d):
    # il vincastro di legno chiaro col ricciolo largo e aperto in cima
    x, y = _mano(s, d)
    alto = 9 if d == "destra" else 11
    _disegno(f, "vincastro", x - 1, y - alto, (
        ".nnn", "nn.n", "n..n", "...n", "..nn", "..n.", "..n.") + ("..n.",) * (alto + 3))


@accessorio()
def prosciutto(f, s, d):
    # la mannaia alzata in una mano e il cosciotto con l'osso nell'altra (il cosciotto da solo pareva uno scudo)
    x, y = _altra(s, d)
    if d == "giu":
        _disegno(f, "cosciotto", x - 2, y - 2, (".rr..", "rwrR.", "rrrR.", "rrrR.", ".rR..", "..w..", ".www."))
    x, y = _mano(s, d)
    _disegno(f, "mannaia", x - 2, y - 5, ("wwwww", "wllll", "wllll", "ggggg", "...n.", "...n.", "...n.", "...m."))


@accessorio()
def pala_forno(f, s, d):
    # l'asse del forno con due pagnotte tonde, tenuta davanti al petto (la pala alzata pareva una brocca in spalla)
    x, y = _mano(s, d)
    x -= 2
    f.parte_nuova("asse", "scuro").rett(x - 4, y, 9, 2)
    for px in (x - 4, x + 1):
        f.parte_nuova("pane", "biondo").rett(px, y - 2, 4, 2)
        f.parte_nuova("pane", "biondo").rett(px + 1, y - 3, 2, 1)
        f.dettaglio_rett(px, y - 2, 3, 2, "oro")
        f.dettaglio(px + 1, y - 3, "bianco")
        f.dettaglio(px + 1, y - 1, ("cuoio", 0))


@accessorio()
def scarpa_lesina(f, s, d):
    # lo stivale finito tenuto di lato, scuro sulla veste chiara: risvolto, gambale, punta che sporge, tacco
    x, y = _mano(s, d)
    _disegno(f, "stivale", x - 4, y - 6, (
        "oooo...",
        "ommm...",
        ".nnm...",
        ".nnm...",
        ".nnm...",
        ".nnnm..",
        ".nnnnnm",
        ".nnnnnn",
        ".######",
        ".##...."))


@accessorio()
def penna_foglio(f, s, d):
    # il foglio scritto con una mano, la penna d'oca lunga nell'altra: e' cio' che lo separa dagli altri scrivani
    x, y = _altra(s, d)
    _disegno(f, "foglio", x - 3, y - 5, ("wwwwwww", "wgggggw", "wwwwwww", "wggggww", "wwwwwww", "wgggwww", "wwwwwww"))
    if d == "giu":
        x, y = _mano(s, d)
        _disegno(f, "penna", x - 1, y - 9, ("...w", "..ww", "..wl", ".wwl", ".wl.", ".wl.", "wwl.", "wl..", "m...", "m..."))


@accessorio()
def cesta_cavoli(f, s, d):
    x, y = _mano(s, d)
    f.parte_nuova("cavoli", "verde").ellisse(x - 1, y - 2, 2, 2.2)
    f.parte_nuova("cavoli", "verde").ellisse(x + 1.5, y - 2, 1.8, 2.2)
    f.parte_nuova("cesta", "biondo").rett(x - 3, y - 1, 6, 4)
    f.dettaglio_rett(x - 3, y + 1, 6, 1, ("cuoio", 1))


@accessorio(addosso=True)
def cesta_in_testa(f, s, d):
    tx, ty = s.testa
    f.parte_nuova("cesta", "biondo").rett(tx - 4, ty - 7, 8, 3)
    f.dettaglio_rett(tx - 3, ty - 6, 6, 1, ("cuoio", 1))
    f.parte_nuova("roba", "verde").rett(tx - 3, ty - 8, 3, 1)
    f.parte_nuova("roba", "lino").rett(tx, ty - 8, 3, 1)


@accessorio()
def sacco_carbone(f, s, d):
    # la cesta colma di carbone nero coi riflessi grigi, tenuta con le due mani (in spalla si vedeva appena)
    x, y = s.bacino
    _disegno(f, "cesta", x - 4 + (3 if d == "destra" else 0), y - 7, (
        "..#g##..", ".##g##g.", "#g###g##", "##g##g##", "oooooooo", "onomonom", "nomonomn", ".onomon."))


@accessorio()
def ascia(f, s, d):
    # la sega da falegname: la lama coi denti e l'impugnatura di legno (con l'ascia pareva un boscaiolo)
    x, y = s.bacino
    _disegno(f, "sega", x - 4 + (3 if d == "destra" else 0), y - 5, (
        "nnn.......",
        "n#nwwwwww.",
        "n#nlllllll",
        "nnnlllllll",
        "...g#g#g#g"))


@accessorio(dietro=True)
def faretra(f, s, d):
    cx, cy = s.collo
    x = cx - 4 if d != "su" else cx + 2
    f.parte_nuova("faretra", "cuoio").rett(x, cy - 1, 2.5, 8)
    for k in range(3):
        f.dettaglio(x + k * 0.9, cy - 2, "bianco")


@accessorio()
def fascio_frecce(f, s, d):
    # il fascio di frecce legato: le penne bianche e rosse in alto, le aste staccate, le punte di ferro in basso
    x, y = _mano(s, d)
    y += 3 if d == "destra" else 0
    f.parte_nuova("aste", "biondo").rett(x - 2, y - 5, 5, 8)
    for k in (-1, 1):
        f.dettaglio_rett(x + k, y - 5, 1, 8, "occhio")
    f.dettaglio_rett(x - 2, y - 1, 5, 1, ("cuoio", 0))
    f.parte_nuova("punte", "lana").rett(x - 2, y + 3, 5, 2)
    for k in (-1, 1):
        f.dettaglio_rett(x + k, y + 3, 1, 2, "occhio")
    f.parte_nuova("penne", "lino").rett(x - 2, y - 9, 5, 4)
    for k in (-1, 1):
        f.dettaglio_rett(x + k, y - 9, 1, 4, "occhio")
    for k in (-2, 0, 2):
        f.dettaglio(x + k, y - 7, ("rosso", 1))


@accessorio()
def campanella(f, s, d):
    # la campana di bronzo tenuta davanti: il manico ad anello, il corpo stretto, la bocca svasata, il batacchio
    x, y = _mano(s, d)
    _disegno(f, "campana", x - 5, y - (5 if d == "destra" else 7), (
        "...mm...",
        "..m##m..",
        "..#nn...",
        ".#onnm..",
        ".#onnm..",
        ".#onnm..",
        ".#onnm..",
        "#onnnnm.",
        "onnnnnmm",
        "...##...",
        "...nm..."))


@accessorio()
def bordone(f, s, d):
    x, y = _mano(s, d)
    f.parte_nuova("bordone", "cuoio").linea(x + 1, y - 10, x + 1, min(31, y + 8))
    f.parte_nuova("zucca", "biondo").ellisse(x + 1, y - 8, 1.2, 1.3)
    tx, ty = s.testa
    f.parte_nuova("cappello", "cuoio").rett(tx - 5, ty - 3, 10, 1.5)
    f.parte_nuova("cappello", "cuoio").rett(tx - 2.5, ty - 5, 5, 2)


@accessorio()
def pergamena_alta(f, s, d):
    # il bando col sigillo in una mano e la tromba lunga di chi grida gli ordini del Comune
    x, y = _altra(s, d)
    if d == "giu":
        _disegno(f, "pergamena", x - 2, y - 4, ("wwwww", "wgggw", "wwwww", "wggww", "wwwrw", "wwwRw"))
    x, y = s.testa
    _disegno(f, "tromba", x + 2, y + 1, (
        ".....oo",
        "...oowo",
        ".oownoo",
        "oonn..n",
        "nn....."))


@accessorio()
def staio(f, s, d):
    # lo staio di doghe col cerchio, colmo di grano, e nell'altra mano il covone legato (una spiga sola pareva un mazzuolo)
    x, y = _altra(s, d)
    if d == "giu":
        _disegno(f, "covone", x - 3, y - 7, (
            "o.o.o.", "ooooo.", "onono.", "nonon.", ".ono..", ".rrr..", ".nono.", "n.n.n."))
    x, y = _mano(s, d)
    _disegno(f, "staio", x - 5, y - 4, (
        "..ooo..",
        ".oonoo.",
        "oonoono",
        "mmmmmmm",
        "nonnonm",
        "ggggggg",
        "nonnonm",
        ".onnom."))


@accessorio()
def pennello_tavola(f, s, d):
    x, y = _altra(s, d)
    f.parte_nuova("tavola", "biondo").rett(x - 2, y - 3, 4, 5)
    f.dettaglio(x - 1, y - 2, ("rosso", 1))
    f.dettaglio(x, y - 1, ("verde", 1))
    xm, ym = _mano(s, d)
    f.parte_nuova("pennello", "cuoio").linea(xm, ym, xm + 1, ym - 4)


@accessorio()
def ingranaggio(f, s, d):
    # la ruota di ferro: otto denti, il foro dell'asse, e un bordo scuro che la stacca dalla veste
    x, y = _mano(s, d)
    _disegno(f, "ruota", x - 7, y - 5, (
        "..##ww##.",
        ".w#www#l.",
        "#wwwwwll#",
        "#wwl#lll#",
        "www###lll",
        "wwl###lgg",
        "#wll#lgg#",
        "#wllllgg#",
        ".l#lgg#g."))


@accessorio(addosso=True)
def occhiali(f, s, d):
    """le «pietre da leggere» di berillo che il fratello ha molato e legato a un archetto: due lenti chiare nella montatura di cuoio"""
    x, y = int(math.floor(s.testa[0])) - 4, int(math.floor(s.testa[1]))
    if d == "giu":
        # la montatura sopra e sotto l'occhio, il ponte in mezzo: azzurre parevano lacrime
        for lente in (1, 5):
            f.dettaglio_rett(x + lente, y - 1, 2, 1, "occhio")
            f.dettaglio_rett(x + lente, y, 2, 1, "bianco")
            f.dettaglio_rett(x + lente, y + 1, 2, 1, "occhio")
        f.dettaglio_rett(x + 3, y, 2, 1, "occhio")
        for occhio in (2, 5):
            f.dettaglio(x + occhio, y, ("blu", 1))
    elif d == "destra":
        f.dettaglio_rett(x + 2, y, 3, 1, "occhio")
        f.dettaglio_rett(x + 5, y - 1, 2, 1, "occhio")
        f.dettaglio(x + 5, y, "bianco")
        f.dettaglio(x + 6, y, ("blu", 1))
        f.dettaglio_rett(x + 5, y + 1, 2, 1, "occhio")


def con_occhiali_e_tavola(f, s, d):
    pennello_tavola(f, s, d)
    occhiali(f, s, d)


con_occhiali_e_tavola.dietro, con_occhiali_e_tavola.in_mano = False, True


@accessorio()
def lancia(f, s, d):
    x, y = _mano(s, d)
    f.parte_nuova("asta", "cuoio").linea(x, y - 14, x, min(31, y + 7))
    f.parte_nuova("punta", "grigio").poligono([(x - 1, y - 14), (x + 1.2, y - 14), (x + 0.2, y - 17)])


@accessorio()
def lanterna(f, s, d):
    x, y = _mano(s, d)
    f.parte_nuova("manico", "scuro").rett(x, y, 1, 1)
    f.parte_nuova("lanterna", "scuro").rett(x - 2, y + 1, 5, 5)
    f.dettaglio_rett(x - 1, y + 2, 3, 3, "oro")
    f.dettaglio_rett(x, y + 2, 1, 2, "bianco")
    f.dettaglio(x, y + 4, ("rosso", 1))


@accessorio(addosso=True)
def anfora_in_testa(f, s, d):
    tx, ty = s.testa
    f.parte_nuova("anfora", "rosso").ellisse(tx, ty - 6.5, 2.4, 2.6)
    f.parte_nuova("collo", "rosso").rett(tx - 1, ty - 10, 2, 1.5)


@accessorio()
def tamburo(f, s, d):
    # il tamburo a tracolla: la pelle chiara, il fusto azzurro con le corde a zigzag, le due bacchette alzate
    x, y = s.bacino
    _disegno(f, "tamburo", x - 4.5 + (3 if d == "destra" else 0), y - 6, (
        ".n.....n.",
        "..n...n..",
        ".wwwwwww.",
        "wwwwwwwww",
        "nnnnnnnnn",
        "wbbbwbbbw",
        "bwbwbwbwb",
        "bbwbbbwbb",
        "nnnnnnnnm"))


# gli accessori degli amici (gli stessi nomi di tools/figure_npc.py, dati/amici.json), ridisegnati sullo scheletro
@accessorio(dietro=True)
def arco_lungo(f, s, d):
    x = 14 if d != "su" else 1
    f.parte_nuova("arco", "cuoio").linea(x, 7, x + 1, 13)
    f.parte_nuova("arco", "cuoio").linea(x + 1, 13, x + 1, 23)
    f.parte_nuova("arco", "cuoio").linea(x + 1, 23, x, 29)
    f.dettaglio_linea(x - 1, 8, x - 1, 28, ("lana", 1))


@accessorio()
def salterio(f, s, d):
    # il salterio a trapezio: la cornice di legno e le corde chiare tese in verticale (di traverso pareva un'arnia)
    x, y = s.bacino
    _disegno(f, "salterio", x - 5 + (3 if d == "destra" else 0), y - 8, (
        "oooooooooo",
        "owmwmwmwmo",
        "nwmwmwmwmn",
        "nwmwmwmwmn",
        ".nmwmwmwn.",
        ".nmwmwmwn.",
        ".nmwmwmwn.",
        "..nnnnnn.."))


@accessorio()
def viella(f, s, d):
    # la viella di traverso sul petto: la cassa a otto coi fori, le corde chiare, il manico e il riccio
    x, y = s.bacino
    _disegno(f, "viella", x - 6 + (3 if d == "destra" else 0), y - 6, (
        ".nn..nn.....",
        "nnnnnnnn..mm",
        "nn##nnnnnnnm",
        "oowwwwwwwwwm",
        "oo##ooonnnnm",
        "ooonooon..mm",
        ".nn..nn....."))


@accessorio()
def borsa_medico(f, s, d):
    # il medico del tempo: l'ampolla di vetro tonda alzata per guardarla, e la borsa di cuoio al fianco
    x, y = _altra(s, d)
    if d == "giu":
        _disegno(f, "borsa", x - 2, y - 1, ("ooooo", "ommmo", "oomoo", "oowoo", "nnnnn"))
    x, y = _mano(s, d)
    _disegno(f, "ampolla", x - 2, y - 7, (".www.", "..l..", "..l..", ".wll.", "wlllg", "woooo", "ooonn", ".onn."))


@accessorio(addosso=True)
def fascia_gialla_rossa(f, s, d):
    if d == "su":
        return
    cx, cy = s.collo
    bx, by = s.bacino
    for k, colore in ((0, "oro"), (1, ("rosso", 1)), (2, "oro")):
        f.dettaglio_linea(cx - 3.5, cy + k, bx + 2, by - 3 + k, colore)


@accessorio()
def pinze_tavoletta(f, s, d):
    # il ritrattino dipinto in una mano (capelli, viso, veste rossa), le pinze da cavadenti aperte nell'altra
    x, y = _altra(s, d)
    _disegno(f, "tavoletta", x - 3, y - 6, (
        "oooooo", "obmmbo", "omppmo", "omPPmo", "obppbo", "orrrro", "orrrro", "oooooo"))
    if d == "giu":
        x, y = _mano(s, d)
        _disegno(f, "pinze", x, y - 5, ("w.l", "w.l", ".g.", "w.l", "w.l", "w.l", "w.l"))


@accessorio()
def ruota(f, s, d):
    x, y = _mano(s, d)
    x -= 1
    f.parte_nuova("ruota", "lana").ellisse(x + 0.5, y + 1.5, 4, 4)
    # i raggi: fra uno e l'altro si vede scuro, il cerchio e' di ferro
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                f.dettaglio(x + i, y + 1 + j, ("cuoio", 1) if i == 0 or j == 0 else ("cuoio", 0))
    f.dettaglio(x, y + 1, "oro")


@accessorio()
def secchio_corda(f, s, d):
    # il secchio pieno d'acqua appeso al manico tondo, e il rotolo di corda sulla spalla
    x, y = _mano(s, d)
    _disegno(f, "secchio", x - 3, y - 1, (
        "..gg..",
        ".g..g.",
        "g....g",
        "bwbbbb",
        "onnnnm",
        "gggggg",
        "onnnnm",
        ".onnm."))


@accessorio()
def balestra(f, s, d):
    # di fronte la si vede in piedi sul petto: il fusto, l'arco di ferro in cima e la corda tesa
    x, y = _mano(s, d) if d == "destra" else (s.collo[0] + 1, s.collo[1] + 6)
    if d == "destra":
        f.parte_nuova("teniere", "cuoio").rett(x - 4, y - 1, 7, 2)
        f.parte_nuova("arco", "lana").rett(x + 2, y - 5, 1, 9)
        f.dettaglio_linea(x + 1, y - 4, x - 1, y - 1.5, "bianco")
        return
    f.parte_nuova("teniere", "biondo").rett(x - 1, y - 4, 2, 9)
    f.parte_nuova("arco", "lana").rett(x - 5, y - 4, 10, 1)
    f.parte_nuova("arco", "lana").rett(x - 6, y - 3, 2, 1)
    f.parte_nuova("arco", "lana").rett(x + 4, y - 3, 2, 1)


@accessorio()
def carboncino(f, s, d):
    # il foglio grande col volto disegnato: capelli, occhi, bocca
    x, y = _altra(s, d)
    _disegno(f, "foglio", x - 3, y - (4 if d == "destra" else 6), (
        "wwwwwwwww", "ww#####ww", "w##www##w", "w#wwwww#w", "w#w#w#w#w", "wwwwwwwww", "www###www", "wwwwwwwww")
        if d == "destra" else (
        "wwwwwww", "w#####w", "##www##", "#wwwww#", "#w#w#w#", "wwwwwww", "ww###ww", "wwwwwww"))


@accessorio()
def tavoletta_cera(f, s, d):
    # la tavoletta di cera scura con le righe incise, e lo stilo d'osso di traverso
    x, y = _mano(s, d)
    _disegno(f, "tavoletta", x - 4, y - 6, (
        ".....w.",
        ".....w.",
        "ooooowo",
        "ommmmwo",
        "owwwmmo",
        "ommmmmo",
        "owwwwmo",
        "ommmmmo",
        "ooooooo"))


@accessorio()
def stampella(f, s, d):
    # la gruccia sotto il braccio
    x, y = _mano(s, d)
    _disegno(f, "stampella", x - 2, y - 5, ("ooooo", "..n..", "..n..", "..n..", "..n..", ".onn.") + ("..n..",) * 8)


@accessorio()
def libro(f, s, d):
    x, y = _altra(s, d)
    f.parte_nuova("libro", "rosso").rett(x - 2, y - 3, 6, 5)
    f.dettaglio_rett(x - 1, y - 2, 4, 3, "bianco")
    f.dettaglio_linea(x + 0.5, y - 2.5, x + 0.5, y - 0.5, ("lana", 0))


@accessorio()
def rotolo(f, s, d):
    # la pergamena lunga srotolata fra i due bastoni, piu' alta del foglio degli altri scrivani
    x, y = _mano(s, d)
    _disegno(f, "rotolo", x - 4, y - (4 if d == "destra" else 6), (
        "mnnnnnm", ".wwwww.", ".wgggw.", ".wwwww.", ".wggww.", ".wwwww.", ".wgggw.", ".wwwww.", ".wggww.",
        ".wwwrw.", "mnnnnnm"))


@accessorio()
def foglio_turni(f, s, d):
    # il foglio dei turni: la tabella rigata coi nomi e i segni, tenuto basso con una mano
    x, y = _mano(s, d)
    _disegno(f, "foglio", x - 4, y - 3, ("wwwwwww", "wggwrww", "wwwwwww", "wggwwrw", "wwwwwww", "wggwrww", "wwwwwww"))


@accessorio()
def ciotola(f, s, d):
    x, y = _altra(s, d)
    f.parte_nuova("ciotola", "cuoio").poligono([(x - 2, y - 2), (x + 4, y - 2), (x + 3, y + 1), (x - 1, y + 1)])
    f.dettaglio_rett(x - 1, y - 2, 4, 1, "bianco")


@accessorio()
def fiasco_grembiule(f, s, d):
    # il fiasco impagliato: il collo di vetro verde col tappo, la pancia, la paglia intrecciata sotto
    x, y = _mano(s, d)
    _disegno(f, "fiasco", x - 3, y - 6, (
        "..nn..",
        "..vV..",
        "..vV..",
        ".vvvV.",
        "vwvvVV",
        "vvvvVV",
        "onomon",
        "nonomo",
        ".nomo."))


@accessorio()
def tavoliere(f, s, d):
    # il tavoliere: la cornice di legno e le caselle chiare e scure, con una pedina rossa e una azzurra
    x, y = _mano(s, d)
    _disegno(f, "tavoliere", x - 5, y - 6, (
        "nnnnnnnn", "nwwmmwwn", "nwrmmwwn", "nmmwwmmn", "nmmwwbmn", "nwwmmwwn", "nwwmmwwn", "nnnnnnnn"))


@accessorio()
def chiave(f, s, d):
    # la chiave grande dell'argano: anello, canna e due denti
    x, y = _mano(s, d)
    y += 3 if d == "destra" else 1
    f.parte_nuova("canna", "lino").rett(x, y - 4, 1, 9)
    f.parte_nuova("anello", "lino").rett(x - 1, y - 8, 3, 4)
    f.dettaglio_rett(x, y - 7, 1, 2, ("cuoio", 0))
    f.parte_nuova("denti", "lino").rett(x + 1, y + 1, 2, 1)
    f.parte_nuova("denti", "lino").rett(x + 1, y + 3, 2, 1)


@accessorio()
def tavoletta_conti(f, s, d):
    # la tavoletta dei conti: le tacche a gruppi come sul muro, e il totale in rosso (l'abaco pareva un telaio)
    x, y = _altra(s, d)
    _disegno(f, "conti", x - 3, y - (4 if d == "destra" else 6), (
        "nnnnnnnnn", "nwwwwwwwn", "n#w#w#wwn", "n#w#w#wwn", "nwwwwwwwn", "n#w#w#w#n", "n#w#w#w#n", "nwwwwwwwn",
        "nwwwwrrrn", "nnnnnnnnn"))


@accessorio()
def lanterna_bastone(f, s, d):
    x, y = _altra(s, d)
    f.parte_nuova("bastone", "cuoio").linea(x, y - 9, x, min(31, y + 8))
    lanterna(f, s, d)


@accessorio(addosso=True)
def trave(f, s, d):
    # anche di lato la si vede per lungo, sulla spalla
    cx, cy = s.collo
    f.parte_nuova("trave", "biondo").rett(1, cy + 1, 14, 2)
    f.dettaglio_linea(2, cy + 1, 13, cy + 1, ("cuoio", 1))


@accessorio()
def scudo_monte(f, s, d):
    # lo scudo della citta': rosso col monte bianco, l'orlo chiaro lo stacca dalla sopravveste
    x, y = _altra(s, d)
    x += -1 if d == "destra" else 1
    f.parte_nuova("scudo", "rosso").poligono([(x - 3, y - 5), (x + 4, y - 5), (x + 4, y + 1), (x + 0.5, y + 5), (x - 3, y + 1)])
    f.dettaglio_rett(x, y - 3, 1, 1, "bianco")
    f.dettaglio_rett(x - 1, y - 2, 3, 1, "bianco")
    f.dettaglio_rett(x - 2, y - 1, 5, 1, "bianco")


ACCESSORI_AMICI = {n: globals()[n] for n in (
    "arco_lungo", "salterio", "viella", "borsa_medico", "fascia_gialla_rossa", "pinze_tavoletta", "ruota",
    "secchio_corda", "tamburo", "balestra", "carboncino", "tavoletta_cera", "libro", "rotolo", "foglio_turni", "ciotola",
    "fiasco_grembiule", "tavoliere", "chiave", "tavoletta_conti", "lanterna_bastone", "trave", "scudo_monte")}


# --- i costumi ------------------------------------------------------------------------------------------
POPOLANO = Costume(veste="cuoio", calze="lana", scarpe="scuro", capelli=("cuoio", "corti"), cintura=("cuoio", 0))
POPOLANA = Costume(veste="cuoio", lunga=True, capelli=("lino", "velo"), grembiule="lino")
FRATE = Costume(veste="cuoio", lunga=True, capelli=("cuoio", "cappuccio"), cintura="bianco")
SOLDATO = Costume(veste="rosso", calze="lana", scarpe="scuro", capelli=("grigio", "elmo"), cintura=("cuoio", 0))
MERCANTE = Costume(veste="cuoio", lunga=True, capelli=("scuro", "berretto"), cintura="oro", maniche="lana")
ANZIANO = Costume(veste="lana", lunga=True, capelli=("lino", "corti"), barba="lino", cintura=("cuoio", 0))

COSTUMI = {
    # le figure base degli NPC d'ambiente (copione/03_npc_ambiente.md)
    "popolana": POPOLANA,
    "frate": FRATE,
    "soldato": SOLDATO.con(accessorio=lancia),
    "mercante": MERCANTE,
    "anziano": ANZIANO,
    "anziano_glabro": ANZIANO.con(barba=None, capelli=("grigio", "corti")),
    "garzone": POPOLANO.con(veste="verde", grembiule="cuoio", capelli=("grigio", "berretto"), scala=0.72),
    "ricoverato": ANZIANO.con(veste="lana", barba=None, capelli=("lino", "corti"), accessorio=stampella),
    "soldato_nudo": POPOLANO.con(veste="lana", maniche="pelle"),
    "gabrione": POPOLANO.con(veste="verde", lunga=True, capelli=("cuoio", "calvo"), giu=-2),
    "bambino": POPOLANO.con(veste="blu", scala=0.68),
    # i mestieri (copione/06_npc_mestieri.md)
    "banditore": MERCANTE.con(veste="rosso", mantello="lana", accessorio=pergamena_alta),
    "misuratore": POPOLANO.con(veste="verde", lunga=True, capelli=("grigio", "berretto"), accessorio=staio),
    "fabbro": POPOLANO.con(veste="scuro", maniche="pelle", grembiule="cuoio", capelli=("scuro", "corti"),
                           barba="scuro", accessorio=martello),
    "vasaia": POPOLANA.con(veste="cuoio", grembiule="lana", capelli=("lana", "velo"), accessorio=vaso),
    "acquaiolo": POPOLANO.con(veste="lana", accessorio=bilanciere),
    "funaio": POPOLANO.con(veste="verde", capelli=("cuoio", "corti"), accessorio=matassa),
    "tintore": POPOLANO.con(veste="cuoio", maniche="rosso", grembiule="lino", accessorio=pezza_rossa),
    "conciatore": POPOLANO.con(veste="cuoio", maniche="pelle", grembiule="scuro", capelli=("scuro", "corti"),
                               accessorio=pelle_conciata),
    "mugnaio": POPOLANO.con(veste="lino", capelli=("lino", "berretto"), accessorio=sacco_in_spalla),
    "lanaiolo": POPOLANO.con(veste="blu", lunga=True, capelli=("cuoio", "berretto"), accessorio=lana_cardata),
    "pastore": POPOLANO.con(veste="lana", mantello="cuoio", capelli=("scuro", "corti"), barba="scuro",
                            accessorio=bastone_pastore),
    "macellaio": POPOLANO.con(veste="cuoio", grembiule="lino", capelli=("cuoio", "corti"), largo=0.6, accessorio=prosciutto),
    "fornaia": POPOLANA.con(veste="cuoio", grembiule="lino", capelli=("lino", "velo"), accessorio=pala_forno),
    "calzolaio": POPOLANO.con(veste="lana", grembiule="lino", capelli=("grigio", "calvo"), accessorio=scarpa_lesina),
    "notaio": MERCANTE.con(veste="scuro", capelli=("scuro", "berretto"), accessorio=penna_foglio),
    "ortolana": POPOLANA.con(veste="lana", grembiule="lana", capelli=("cuoio", "velo"), accessorio=cesta_cavoli),
    "carbonaio": POPOLANO.con(veste="lana", maniche="scuro", grembiule="scuro", calze="scuro", capelli=("scuro", "corti"), barba="scuro",
                              accessorio=sacco_carbone),
    "carpentiere": POPOLANO.con(veste="blu", capelli=("cuoio", "corti"), accessorio=ascia),
    "frecciaio": POPOLANO.con(veste="verde", capelli=("cuoio", "corti"), accessorio=fascio_frecce),
    "campanaro": FRATE.con(veste="lana", capelli=("lana", "cappuccio"), accessorio=campanella),
    "viandante": POPOLANO.con(veste="cuoio", lunga=True, mantello="lana", capelli=("cuoio", "corti"),
                               barba="cuoio", accessorio=bordone),
    # i fratelli di Ciotto (copione/05_npc_amici.md): Milia, bassa e mora, coi capelli lunghi e le sue lenti;
    # Michelino col berretto verde e l'ingranaggio
    "milia": POPOLANA.con(veste="verde", grembiule=None, capelli=("scuro", "lunghi"), giu=3,
                          accessorio=con_occhiali_e_tavola),
    "michelino": POPOLANO.con(veste="lana", capelli=("verde", "berretto"), cintura=("cuoio", 0), accessorio=ingranaggio),
    # chi si vede solo nelle scene degli atti II e III (ATTORI in tools/genera_storia.py): l'esule col mantello buono e
    # vecchio, l'ambasciatore ben vestito, il carrettiere
    "rinaldo": POPOLANO.con(veste="scuro", lunga=True, mantello="rosso", capelli=("grigio", "corti"), barba="grigio"),
    "ambasciatore": MERCANTE.con(veste="blu", mantello="lino", capelli=("rosso", "berretto")),
    "carrettiere": POPOLANO.con(veste="cuoio", maniche="lana", capelli=("cuoio", "berretto"), barba="cuoio"),
    # i passanti (src/folla.cpp): camminano in tre direzioni
    "portatore": POPOLANO.con(accessorio=sacco_in_spalla),
    "portatrice": POPOLANA.con(veste="blu", grembiule=None, accessorio=cesta_in_testa),
    "acquaiola": POPOLANA.con(veste="cuoio", grembiule="lino", accessorio=anfora_in_testa),
    "fante": SOLDATO.con(accessorio=lancia),
    "ragazzo": POPOLANO.con(veste="verde", scala=0.72),
    "penitente": FRATE.con(veste="lana", capelli=("lana", "cappuccio")),
    "ronda": SOLDATO.con(mantello="cuoio", accessorio=lanterna),
}
PASSANTI = ("portatore", "portatrice", "acquaiola", "fante", "ragazzo", "penitente", "ronda", "frate")


# --- gli animali: 16x16, disegnati a mano, due fotogrammi ------------------------------------------------
# cifre: indici di PALETTE_POPOLO in esadecimale, '.' trasparente
ANIMALI = {
    "gallina": [
        ["................", "................", "................", "................",
         "................", "..........dd....", ".........1bb1...", "..11....1b1b13..",
         ".1bb1...1bbb133.", ".1bbb111bbbd1...", ".1abbbbbbbb1....", "..1abbaabbb1....",
         "..1aabbaaab1....", "...11aaaa11.....", ".....3..3.......", "....883883......"],
        ["................", "................", "................", "................",
         "................", "................", "................", "..11............",
         ".1bb1..1111.....", ".1bbb11bbbb1....", ".1abbbbbbbb1....", "..1abbaabbb1dd..",
         "...1aabbaa1bbb1.", "....11aaa1.1b1b1", ".....3..3..1bbb1", "....883883..133."],
    ],
    "gatto": [
        ["................", "................", "................", "................",
         "................", "................", "..1..1.......1..", ".161161.....151.",
         ".166661.....151.", ".1f66f11111161..", ".166b665665661..", "..1bb66566561...",
         "...1666666661...", "...161161161....", "...1b11b11b1....", "..88888888888..."],
        ["................", "................", "................", "................",
         "................", "................", "..1..1..........", ".161161......1..",
         ".166661.....151.", ".1f66f11111161..", ".166b665665661..", "..1bb66566561...",
         "...1666666661...", "...161161161....", "...1b11b11b1....", "..88888888888..."],
    ],
    "cane": [
        ["................", "................", "................", "................",
         "................", "...1111.........", "..166651......1.", ".16166551....161",
         "1166666551111661", ".1bb66651666661.", "..11bb666666661.", "...1bb66666661..",
         "...1b6611116661.", "...1661...1661..", "...1bb1...1bb1..", "..8888888888888."],
        ["................", "................", "................", "................",
         "................", "...1111.........", "..166651........", ".16166551.....1.",
         "1166666551111161", ".1bb66651666661.", "..11bb666666661.", "...1bb66666661..",
         "...1b6611116661.", "..1661.....1661.", "..1bb1.....1bb1.", "..8888888888888."],
    ],
    "piccione": [
        ["................", "................", "................", "................",
         "................", "................", "................", "................",
         "................", "........111.....", ".......1a1a1....", "..111.1aaa133...",
         ".1999199aa91....", "..1999999a1.....", "...113113.......", ".....8888......."],
        ["................", "................", "................", "....11..........",
         "....1a1.........", "....1aa1........", "....19aa1.......", ".....1aaa1.11...",
         "..111.1aaa1aa1..", ".19a911aaaaa1a3.", "..1999aaabbaa1..", "...11999bbb11...",
         ".....111111.....", "................", "................", "................"],
    ],
    "pecora": [
        ["................", "................", "................", "................",
         "................", ".....111111.....", "...11bbbbbb1....", "..1bbbabbbbb111.",
         ".1bbabbbbabb5551", ".1bbbbbabbbb5b51", ".1abbabbbbab5551", "..1aabbbbaaa151.",
         "...1aaaaaaa11...", "...151..151.....", "...151..151.....", "..8888888888...."],
        ["................", "................", "................", "................",
         "................", ".....111111.....", "...11bbbbbb1....", "..1bbbabbbbb1...",
         ".1bbabbbbabb1...", ".1bbbbbabbbbb11.", ".1abbabbbbab5551", "..1aabbbbaaa5b51",
         "...1aaaaaaa15551", "...151..151.151.", "..151....151.1..", "..8888888888...."],
    ],
}


def animale(nome, fotogramma):
    return [[int(ch, 16) if ch != "." else 0 for ch in riga] for riga in ANIMALI[nome][fotogramma]]


# Le tinte delle vesti: chi ha la stessa figura base non veste uguale. La tinta viene dal nome, sempre la stessa
# (crc32), cosi' una piazza non e' tutta uguale. Il vermiglio comunale e' dei soldati e delle guardie del Comune (C1/C3,
# revisione del custode visivo 4 nov): la gente veste toni di bottega.
TINTE = {
    "mercante": ("cuoio", "verde", "scuro", "lana", "blu"),
    "popolana": ("blu", "cuoio", "verde", "lana", "scuro"),
    "anziano": ("lana", "cuoio", "scuro"),
    "anziano_glabro": ("lana", "cuoio", "scuro", "verde"),
}
BERRETTI = ("scuro", "verde", "cuoio", "lana")


# Gli amici di Cioti: ognuno il suo costume, perche' si riconosca da lontano e non si confonda con chi gli sta accanto
# (prima la tinta veniva dal nome, e in taverna e nella bottega tre su quattro erano verdi col berretto bianco).
# Chi non c'e' tiene la figura base. Il vermiglio resta a soldati e guardie.
AMICI = {
    "Ciaccio": dict(capelli=("verde", "berretto"), mantello=None),
    "Giuliana": dict(veste="blu", grembiule=None),
    "Flaviano": dict(veste="verde", lunga=False, calze="lana", capelli=("scuro", "berretto"), cintura=("cuoio", 0)),
    "Masio il Romano": dict(veste="scuro", capelli=("blu", "berretto"), cintura=("cuoio", 1)),
    "Montano": dict(veste="blu", capelli=("scuro", "corti"), barba="scuro", cintura=("cuoio", 0)),
    "Mastro Rufino": dict(veste="lana", lunga=False, maniche="pelle", grembiule="scuro", capelli=("cuoio", "corti"),
                          barba="cuoio", cintura=None),
    "Giordano": dict(veste="blu", lunga=False),
    "Febo": dict(capelli=("scuro", "corti")),
    "Giambono": dict(),
    "Ricciardo": dict(veste="cuoio", capelli=("blu", "berretto"), cintura=("cuoio", 0)),
    "Aurelia": dict(veste="verde", grembiule=None),
    "Leonora": dict(veste="scuro", grembiule=None, capelli=("blu", "velo")),
    "Valenza": dict(veste="blu", capelli=("lana", "velo")),
    "Padellino": dict(veste="cuoio", lunga=False, grembiule="lino", capelli=("lino", "berretto"), cintura=None),
    "Ciotto": dict(veste="verde", capelli=("scuro", "corti"), cintura=("cuoio", 0)),
    "Fazio": dict(veste="blu", capelli=("scuro", "berretto"), cintura=("cuoio", 0)),
    "Lauretta": dict(veste="cuoio", grembiule="lana"),
    "Renzo": dict(capelli=("scuro", "corti"), barba="scuro"),
    "Valeriana": dict(veste="lana", grembiule=None, mantello="scuro", capelli=("verde", "velo")),
    "Ragnetto": dict(largo=0.7, capelli=("scuro", "corti")),
    "Andreuccio": dict(veste="lana"),
    "Vanni": dict(veste="scuro", cintura=("cuoio", 2)),
}


def costume_npc(base, accessorio=None, nome=None):
    """Il costume di un NPC dal nome della sua figura (base), dall'accessorio degli amici (o None) e dal nome
    (la tinta della veste)."""
    import zlib
    c = COSTUMI[base]
    if nome in AMICI:
        c = c.con(**AMICI[nome])
    elif nome and base in TINTE:
        h = zlib.crc32(nome.encode("utf-8"))
        veste = TINTE[base][h % len(TINTE[base])]
        c = c.con(veste=veste)
        if base == "mercante":
            c = c.con(capelli=(BERRETTI[(h >> 8) % len(BERRETTI)], "berretto"))
    if accessorio:
        c = c.con(accessorio=ACCESSORI_AMICI[accessorio])
    return c


# --- uscita ---------------------------------------------------------------------------------------------
def fotogrammi_npc(base, accessorio=None, nome=None):
    """Le quattro pose di un NPC fermo: riposo e respiro di fronte (A5), riposo di schiena e di lato (A7)."""
    c = costume_npc(base, accessorio, nome)
    return [figura(c, "giu", "riposo", 0), figura(c, "giu", "riposo", 1),
            figura(c, "su", "riposo", 0), figura(c, "destra", "riposo", 0)]


def fotogrammi_passante(nome):
    """I 18 fotogrammi della camminata (A6): giu', su, destra, 6 ciascuno."""
    c = COSTUMI[nome]
    return [figura(c, d, "camminata", k) for d in DIREZIONI for k in range(FOTOGRAMMI_CAMMINATA)]


def parole(px):
    """Le tile 8x8 (mappatura 1D, righe di tile) di una tela in parole da 32 bit, 4 bit per pixel."""
    h, w = len(px), len(px[0])
    out = []
    for ty in range(h // 8):
        for tx in range(w // 8):
            for r in range(8):
                v = 0
                for c in range(8):
                    v |= (px[ty * 8 + r][tx * 8 + c] & 15) << (4 * c)
                out.append(v)
    return out


def rgb(rif, versione="giorno"):
    sys.path.insert(0, os.path.join(RADICE, "stile"))
    rampe = {r["nome"]: r for r in json.load(open(os.path.join(RADICE, "stile", "dati", "palette.json"),
                                                   encoding="utf-8"))["rampe"]}
    v = rampe[rif[0]][versione][rif[1]]
    return ((v & 31) * 255 // 31, ((v >> 5) & 31) * 255 // 31, ((v >> 10) & 31) * 255 // 31)


def colori(versione="giorno"):
    return [rgb(r, versione) for r in PALETTE_POPOLO]


def bgr555(versione="giorno"):
    rampe = {r["nome"]: r for r in json.load(open(os.path.join(RADICE, "stile", "dati", "palette.json"),
                                                   encoding="utf-8"))["rampe"]}
    if versione == "notte":
        return [S.colore_figura_notte({"rampe": list(rampe.values())}, r) for r in PALETTE_POPOLO]
    return [rampe[n][versione][t] for n, t in PALETTE_POPOLO]


def tavola(percorso, scala=4):
    from PIL import Image, ImageDraw
    pal = colori()
    nomi = list(COSTUMI)
    colonne = 4 + FOTOGRAMMI_CAMMINATA
    W = colonne * (LATO_W + 4) + 120
    H = len(nomi) * (LATO_H + 4) + 10 + 24
    img = Image.new("RGB", (W, H), (196, 186, 160))
    d = ImageDraw.Draw(img)
    for i, nome in enumerate(nomi):
        y0 = 4 + i * (LATO_H + 4)
        d.text((2, y0 + 10), nome, fill=(40, 30, 30))
        pose = fotogrammi_npc(nome) + [figura(COSTUMI[nome], "destra", "camminata", k)
                                       for k in range(FOTOGRAMMI_CAMMINATA)]
        for j, px in enumerate(pose):
            x0 = 120 + j * (LATO_W + 4)
            for y in range(LATO_H):
                for x in range(LATO_W):
                    if px[y][x]:
                        img.putpixel((x0 + x, y0 + y), pal[px[y][x]])
    y0 = H - 22
    for j, nome in enumerate(ANIMALI):
        for k in range(2):
            px = animale(nome, k)
            x0 = 120 + (j * 2 + k) * 20
            for y in range(16):
                for x in range(16):
                    if px[y][x]:
                        img.putpixel((x0 + x, y0 + y), pal[px[y][x]])
    img = img.resize((W * scala, H * scala), Image.NEAREST)
    img.save(percorso)


if __name__ == "__main__":
    tavola(sys.argv[1] if len(sys.argv) > 1 else "tavola_popolo.png")
