"""I piani di C3, le presentazioni a fermo immagine (proposta approvata): Ubaldo e Giorgio in A1-01,
Antonio in A1-04, Corrado in B-04. Il personaggio in controluce, una sagoma scura col bordo acceso
dall'oro, davanti a un bagliore caldo che si spegne verso i margini; in basso a sinistra il cartiglio
vermiglio col nome (le due righe le dice il narratore nelle bande, testi/regia.testi).

Le sagome sono disegnate alla loro misura (niente pixel ingranditi). I nomi sono quelli dei cartigli
del copione (tools/genera_storia.py, PARLANTI).
"""
import math

from genera_battaglia import Tela

W, H = 512, 256
QUADRO = 112

PALETTE_RITRATTO = [("neutri", 0), ("neutri", 0), ("legno e cuoio", 0), ("oro e bronzo", 3), ("oro e bronzo", 2),
                    ("cotto e coppi", 5), ("cotto e coppi", 4), ("cotto e coppi", 3), ("vermiglio comunale", 2),
                    ("vermiglio comunale", 1), ("neutri", 4), ("legno e cuoio", 1), ("pelle", 2), ("cotto e coppi", 2),
                    ("vermiglio comunale", 3), ("neutri", 1)]
R_SAGOMA, R_SAGOMA_S, R_BORDO, R_ORO_S = 1, 2, 3, 4
R_CARTIGLIO, R_CARTIGLIO_S, R_NOME, R_FILO, R_CUORE = 8, 9, 10, 11, 12
R_LINEA, R_FERITOIA = 7, 5
ANELLI = [(18, 12), (30, 5), (44, 6), (60, 7), (80, 14), (999, 13)]      # (raggio, colore) dal centro
CENTRO = (150, 52)
SUOLO = 100

# il nome nel cartiglio: quello del copione (PARLANTI di tools/genera_storia.py)
NOMI = {"ubaldo": "Ubaldo", "giorgio": "Giorgio", "antonio": "Antonio", "corrado": "Corrado di Spoleto",
        "valerio": "Valerio di Cagli", "rinaldo": "Rinaldo di Valmarcola",
        "gemelli": "Berardo e Berardino"}


def bagliore(t):
    """Il controluce: anelli caldi dal centro dietro la figura verso i margini, a scacchiera sui bordi;
    in basso la linea scura del terreno."""
    cx, cy = CENTRO
    for y in range(QUADRO):
        for x in range(W):
            d = math.hypot((x - cx) * 0.8, y - cy)
            for k, (raggio, colore) in enumerate(ANELLI):
                if d < raggio:
                    vicino = k + 1 < len(ANELLI) and raggio - d < 2 and (x + y) % 2
                    t.punto(x, y, ANELLI[k + 1][1] if vicino else colore)
                    break
    for y in range(SUOLO, QUADRO):
        t.rett(0, y, W, 1, R_SAGOMA)


def bordo_di_luce(t, figura):
    """Il bordo acceso: i pixel della figura che toccano lo sfondo dalla parte del bagliore."""
    cx, cy = CENTRO
    accesi = []
    for (x, y) in figura:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in figura and y + dy < SUOLO:
                if math.hypot(x + dx - cx, y + dy - cy) < math.hypot(x - cx, y - cy) + 0.5:
                    accesi.append((x, y))
                    break
    for x, y in accesi:
        t.punto(x, y, R_BORDO)


def cartiglio(t, nome):
    """Il cartiglio vermiglio col nome, arrotolato alle due estremita'."""
    import pittore_panorami as PP
    largo = PP.larghezza(nome) + 16
    x0, y0, alto = 14, 76, 18
    t.rett(x0, y0, largo, alto, R_CARTIGLIO)
    t.rett(x0, y0 + alto - 2, largo, 2, R_CARTIGLIO_S)
    t.rett(x0, y0 - 1, largo, 1, R_FILO)
    t.rett(x0, y0 + alto, largo, 1, R_FILO)
    for ex in (x0 - 3, x0 + largo):
        t.ellisse(ex + 1.5, y0 + alto / 2, 3, alto / 2 + 1, R_FILO)
        t.ellisse(ex + 1.5, y0 + alto / 2, 2, alto / 2, R_CARTIGLIO_S)
        t.rett(ex + 1, y0 + 2, 1, alto - 4, R_FILO)
    PP.scrivi(t, x0 + 8, y0 + 4, nome, R_NOME)
    return (x0, y0, largo, alto)


def sagoma_corrado():
    """Corrado in controluce: i pixel della sua figura e, dentro, le linee che il bagliore accende appena
    (l'orlo dell'elmo, dello scudo, delle braccia), la croce dello scudo e la feritoia. Prima era un disegno a
    parte, frontale, col mantello e senza cimiero ne' scudo: non era il Corrado della battaglia."""
    import figure_grandi as FG
    f = FG.corrado()
    ox, oy = CENTRO[0] - 52, SUOLO - 100
    figura, accesi = set(), {}
    for y in range(f.h):
        for x in range(f.w):
            p = f.parte[y][x]
            if not p:
                continue
            figura.add((ox + x, oy + y))
            for u, v in ((x - 1, y), (x, y - 1)):          # la luce da sinistra e dall'alto sul pezzo davanti
                q = f.parte[v][u] if u >= 0 and v >= 0 else None
                if q and q != p and f.ordine.index(p) > f.ordine.index(q):
                    accesi[(ox + x, oy + y)] = R_LINEA
    for x, y, largo, alto in ((74, 54, 3, 28), (66, 62, 20, 3)):         # la croce dello scudo
        for yy in range(y, y + alto):
            for xx in range(x, x + largo):
                accesi[(ox + xx, oy + yy)] = R_LINEA
    for x in range(37, 51):                                               # la feritoia, accesa
        accesi[(ox + x, oy + 27)] = accesi[(ox + x, oy + 28)] = R_FERITOIA
    return figura, accesi


# La sagoma dei protagonisti e' il controluce della loro figura a colori (figura_luce), pixel per pixel:
# Cioti (5 nov 2026) vedeva una "doppia sagoma", perche' il controluce disegnato a parte aveva un'altra posa
# e un altro profilo della figura che compare subito dopo. Ora lo stacco accende la stessa forma. La fiamma di
# Antonio resta accesa anche nel controluce (il fuoco e' luce, non sagoma).
FIAMMA_ACCESA = {("vermiglio comunale", 2): 6, ("oro e bronzo", 2): R_ORO_S, ("oro e bronzo", 3): R_BORDO}
FIAMMA_X_MAX = {"antonio": 140, "valerio": 140}    # la fiamma sta nella mano tesa, a sinistra del viso


def sagoma_dalla_luce(chi):
    """I pixel della figura a colori (figura e, per Antonio, il maialino) e quelli della fiamma accesa."""
    tf, palette = figura_luce(chi)
    figura, accesi = set(), {}
    for y, riga in enumerate(tf.px):
        for x, c in enumerate(riga):
            if c:
                figura.add((x, y))
                if chi in FIAMMA_X_MAX and x < FIAMMA_X_MAX[chi] and palette[c] in FIAMMA_ACCESA:
                    accesi[(x, y)] = FIAMMA_ACCESA[palette[c]]
    for (x, y) in list(accesi):                          # il contorno della fiamma e' luce anche lui
        for u, v in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if tf.px[v][u] == 1 and (u, v) not in accesi:
                accesi[(u, v)] = FIAMMA_ACCESA[("vermiglio comunale", 2)]
    return figura, accesi


def ritratto(chi, solo_ombra=False):
    """La sagoma davanti al bagliore; con solo_ombra, la sagoma sola sul suo piano trasparente (entra
    scivolando davanti a sfondo_luce)."""
    t = Tela(W, H)
    if not solo_ombra:
        bagliore(t)
    accesi = {}
    figura, accesi = sagoma_corrado() if chi == "corrado" else sagoma_dalla_luce(chi)
    for (x, y) in figura:
        t.punto(x, y, R_SAGOMA)
    bordo_di_luce(t, figura)
    for (x, y), c in accesi.items():
        t.punto(x, y, c)
    if not solo_ombra:
        cartiglio(t, NOMI[chi])
    return t


def ritratto_ubaldo(momento):
    return ritratto("ubaldo"), PALETTE_RITRATTO, False


def ritratto_giorgio(momento):
    return ritratto("giorgio"), PALETTE_RITRATTO, False


def ritratto_antonio(momento):
    return ritratto("antonio"), PALETTE_RITRATTO, False


def ritratto_corrado(momento):
    return ritratto("corrado"), PALETTE_RITRATTO, False


def ritratto_valerio(momento):
    return ritratto("valerio"), PALETTE_RITRATTO, False


def ritratto_rinaldo(momento):
    return ritratto("rinaldo"), PALETTE_RITRATTO, False


# --- la luce (pezzo SAG): dopo la sagoma, lo stacco sul protagonista vero, a colori -----------------
# Cioti (4 nov 2026): le cutscene sono belle ma i protagonisti non si vedono mai. Dopo il controluce
# un secondo fermo immagine: lo stesso bagliore, il cartiglio, e davanti la figura a colori, la stessa
# della battaglia (tools/sagome_battaglia.py) ridisegnata tre volte piu' grande. Guarda a sinistra come
# la sagoma. (tools/figure_grandi.py). Due piani: il bagliore col cartiglio (palette del ritratto) e la figura (palette sua).
SCALA_LUCE = 3


def sfondo_luce(chi):
    t = Tela(W, H)
    bagliore(t)
    cartiglio(t, NOMI[chi])
    return t


# Giorgio con la spada levata, Antonio con la fiamma in mano e il maialino ai piedi, Ubaldo col pastorale
GESTO = {"ubaldo": {}, "giorgio": {"spada_levata": True}, "antonio": {"fiamma": True}, "valerio": {}, "rinaldo": {}, "gemelli": {}}


def maialino(t, x0, y0, indici):
    """Il maialino di Antonio a colori, di profilo verso sinistra come nella sagoma: il corpo rosa con la luce
    in alto a sinistra, il grugno, l'orecchio, quattro zampette, la coda a ricciolo; il contorno quasi nero."""
    ombra, base, luce = indici
    pieni = {}

    def tinta(x, y, c):
        pieni[(x, y)] = c

    for y in range(-6, 7):                                  # il corpo
        for x in range(-11, 12):
            if (x / 11) ** 2 + (y / 6) ** 2 <= 1:
                tinta(x0 + x, y0 + y, luce if x + y < -6 else (ombra if y > 3 or x > 8 else base))
    for y in range(-5, 6):                                  # la testa
        for x in range(-5, 6):
            if x * x + y * y <= 25:
                tinta(x0 - 12 + x, y0 - 1 + y, luce if x + y < -3 else base)
    for y in range(-2, 3):                                  # il grugno
        for x in range(-4, 0):
            tinta(x0 - 16 + x, y0 + y, base if x > -4 else ombra)
    for k in range(6):                                      # l'orecchio a punta (prima era a punta in giu')
        for x in range(max(1, (6 - k) // 2)):
            tinta(x0 - 12 + x, y0 - 6 - k, base)
    for zx in (-10, -5, 3, 8):                              # le zampette
        for y in range(5, 11):
            tinta(x0 + zx, y0 + y, ombra if zx > 0 else base)
            tinta(x0 + zx + 1, y0 + y, ombra)
    for x, y in ((12, -1), (13, -2), (14, -3), (15, -3), (16, -2), (16, -1), (15, 0)):
        tinta(x0 + x, y0 + y, base)                          # la coda a ricciolo
    for (x, y), c in pieni.items():
        t.punto(x, y, c)
    for (x, y) in pieni:                                    # il contorno
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in pieni:
                t.punto(x + dx, y + dy, 1)
    t.punto(x0 - 14, y0 - 3, 1)                             # l'occhio
    t.punto(x0 - 19, y0, ombra)                             # la narice


def figura_luce(chi):
    """La figura a colori sul suo piano trasparente, coi piedi sul terreno della sagoma e il centro
    sul bagliore; torna (tela, palette)."""
    import figure_grandi as FG
    f = FG.specchia(FG.FIGURE[chi](SCALA_LUCE, **GESTO[chi]))
    px = f.pixel()
    piedi = max(y for y, r in enumerate(px) if any(r))
    largo = [x for r in px for x, c in enumerate(r) if c]
    centro = (min(largo) + max(largo)) // 2
    t = Tela(W, H)
    ox, oy = CENTRO[0] - centro, SUOLO - 1 - piedi
    for y, riga in enumerate(px):
        for x, c in enumerate(riga):
            if c:
                t.punto(ox + x, oy + y, c)
    if chi == "antonio":
        # il rosa dalla palette di Antonio: l'ombra nel cotto, la base e la luce nella pelle
        rosa = [f.palette.index(rif) for rif in (("cotto e coppi", 3), ("pelle", 1), ("pelle", 2))]
        maialino(t, 199, SUOLO - 12, rosa)
    return t, f.palette


def luce(chi):
    return {f"ritratto_{chi}_sfondo": lambda momento: (sfondo_luce(chi), PALETTE_RITRATTO, False),
            f"ritratto_{chi}_luce": lambda momento: (*figura_luce(chi), False)}


PITTORI = {"ritratto_ubaldo": ritratto_ubaldo, "ritratto_giorgio": ritratto_giorgio,
           "ritratto_antonio": ritratto_antonio, "ritratto_corrado": ritratto_corrado,
           "ritratto_valerio": ritratto_valerio, "ritratto_rinaldo": ritratto_rinaldo,
           "ritratto_gemelli": lambda momento: (ritratto("gemelli"), PALETTE_RITRATTO, False)}
for _chi in ("ubaldo", "giorgio", "antonio", "valerio", "rinaldo", "gemelli"):
    PITTORI.update(luce(_chi))


def _ombra(chi):
    return lambda momento: (ritratto(chi, solo_ombra=True), PALETTE_RITRATTO, False)


for _chi in NOMI:
    PITTORI[f"ritratto_{_chi}_ombra"] = _ombra(_chi)
PITTORI["ritratto_corrado_sfondo"] = lambda momento: (sfondo_luce("corrado"), PALETTE_RITRATTO, False)
