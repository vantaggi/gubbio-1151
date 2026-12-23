#!/usr/bin/env python3
"""I ritratti del dialogo dei quattro personaggi che li hanno nel copione (README del copione:
Ubaldo, Giorgio, Antonio, Guido), con le tre espressioni della scelta di stile 10.

Il pittore vero e' stile.componi_ritratto: sovrappone maschere di ruoli 32x32 e aggiunge il
contorno quasi nero. Qui stanno gli strati (visi, vesti, capelli, barbe, copricapi) dei quattro
ritratti del gioco; lo script li fonde in stile/dati/ritratti.json, che resta l'unico dato letto
da genera_bmp.py e dai controlli. Dal 23 dicembre 2026 anche Ubaldo passa da qui.

Le scelte di aspetto seguono gli sprite di battaglia (tools/genera_battaglia.py) e le sagome
di C3, cosi' il personaggio si riconosce da un riquadro all'altro:
  Giorgio  giovane cavaliere: cotta di maglia, sopravveste bianca con la croce rossa, capelli
           biondi con un ciuffo sulla fronte, senza barba.
  Antonio  eremita: saio col cappuccio, barba bianca lunga, il tau al petto (Sant'Antonio abate).
  Guido    console: berretto e mantello vermiglio del comune col bavero di pelliccia e il
           fermaglio d'oro, tempie grigie, rasato.
Nessun colore nuovo: ogni ruolo punta a una rampa della palette bloccata (controlla_ritratti).

    python3 tools/pittore_ritratti.py              # aggiorna stile/dati/ritratti.json
    python3 tools/pittore_ritratti.py --verifica   # esce con 1 se il dato non e' allineato
    python3 tools/pittore_ritratti.py --tavola t.png   # tavola di controllo (richiede Pillow)
Dopo l'aggiornamento: python3 stile/genera_bmp.py (graphics/ritratto_*.bmp).
"""
import copy
import os
import sys

RADICE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(RADICE, "stile"))

import stile as S  # noqa: E402

LATO = 32

# I personaggi con ritratto secondo il copione, nell'ordine dei cartigli.
CON_RITRATTO = ["Ubaldo", "Giorgio", "Antonio", "Guido"]


def maschera(righe):
    """Da {riga: stringa di 32 caratteri} alla maschera 32x32 dei dati ('.' = vuoto)."""
    m = ["." * LATO for _ in range(LATO)]
    for y, r in righe.items():
        if len(r) != LATO:
            raise ValueError(f"riga {y}: {len(r)} caratteri invece di {LATO}")
        m[y] = r
    return m


#           0         1         2         3
#           01234567890123456789012345678901
# Ogni materiale ha tre toni (STANDARD_GRAFICO C3): luce, base, ombra. Le lettere dei ruoli stanno in PERSONAGGI.
STRATI = {
    "veste": {
        # cotta di maglia sulle spalle (m, M, N: anelli a scacchi) e sopravveste con la croce (X in luce, x in ombra)
        "cotta_croce": {
            23: "............mM....MN............",
            24: "...........mMmMMMMNMN...........",
            25: "......mmmmmmMMMMMMMMNNNNNN......",
            26: "....mmMmMVVVVVVXxVVVvvMNMNNN....",
            27: "...mmMmMVVVXXXXXxXXxvvvNMNMNN...",
            28: "...mMmMmVVVVVVVXxVVVvvvMNMNMN...",
            29: "...mmMmMVVVVVVVXxVVVvvvNMNMNN...",
            30: "...mMmMmVVVVVVVXxVVVvvvMNMNMN...",
            31: "...mmMmMVVVVVVVXxVVVvvvNMNMNN...",
        },
        # saio con le spalle cadenti, le pieghe e il tau d'oro sul lato in luce
        "saio_tau": {
            25: "......LVVVVVVVVVVVVVVvvvvv......",
            26: "....LLVVVVVVVVVVVVVVVVvvvvvv....",
            27: "...LLVVoooooVVVVVVvVVVvvvvvvv...",
            28: "...LVVVVVoyVVVVVVVvVVVVvvvvvv...",
            29: "...LVVvVVoyVVVVVVVvVVVVvvvvvv...",
            30: "...LVVvVVoyVVVVVVVvVVVVvvKvvv...",
            31: "...LVVvVVVVVVVVVVVvVVVVvvKvvv...",
        },
        # mantello del console: bavero di pelliccia a ciuffi (w luce, g ombra), fermaglio d'oro
        "mantello_console": {
            23: "...........ww......gg...........",
            24: "........wwwwwgw..gwggggg........",
            25: ".....wwwwgwwwwgOogwgggGgggg.....",
            26: "....VLwwwwwgwwwoywggGggggvvv....",
            27: "...VLVVVwwwwgwwVvggggggvvvvvv...",
            28: "...LVVVVVVVwwVVVvvggvVVvvvKvv...",
            29: "...LVVVVVVVVVVVVvvvvvVVvvvKvv...",
            30: "...LVVvVVVVVVVVVvvvvvVVvvvKvv...",
            31: "...LVVvVVVVVVVVVvvvvvVVvvvKvv...",
        },
        # piviale bianco del vescovo: pieghe, bordo d'oro e stola con le croci
        "piviale": {
            24: "...........wooO..Oyyg...........",
            25: "......wwwwwwwooOOyygggggg.......",
            26: "....wwwwwwwwwwooOyggggggggGG....",
            27: "...wwwwwwwgwwwoOoywggggggGGGG...",
            28: "...wwwwwwwgwwwOXOywggggGgGGGG...",
            29: "...wwwgwwwgwwwoOoywggggGgGGGG...",
            30: "...wwwgwwwgwwwoOoywggggGgGGGG...",
            31: "...wwwgwwwgwwwoOoywggggGgGGGG...",
        },
    },
    "viso": {
        # il viso coi tre toni della pelle, il naso e l'ombra sotto il mento
        "vivo": {
            8: "............PPPPPPP.............",
            9: "...........PPPPPPPPpp...........",
            10: "..........PPPPPPPPPppp..........",
            11: "..........PPPPPPPPPPpp..........",
            12: "..........PPPPPPPPPPpp..........",
            13: ".........PPPPPPPPPPPPpp.........",
            14: ".........PPPPPPPPPPPPpp.........",
            15: ".........PPPPPPPPpPPPpp.........",
            16: ".........PPPPPPPPpPPPpp.........",
            17: ".........PPPPPPPpbPPPpp.........",
            18: ".........PPPPPPPPPPPppb.........",
            19: "..........PPPPPPPPPPpp..........",
            20: "..........PPPPPPPPPPpb..........",
            21: "...........PPPPPPPPpp...........",
            22: "............PPPPPPpb............",
            23: ".............bpppbb.............",
            24: ".............bbbbbb.............",
            25: ".............bpppbb.............",
        },
    },
    "occhi": {
        "vivi": {
            15: "...........wnn...nnw............",
            16: "...........wnn...nnw............",
        },
    },
    "bocca": {
        # preoccupato: gli angoli in giu' (la bocca storta di prima sembrava un sorrisetto)
        "preoccupato": {
            19: "..............nnnn..............",
            20: ".............n....n.............",
        },
    },
    "barba": {
        # lunga, bianca, a ciocche (B luce, Z base, z ombra), coi baffi sotto il naso
        "lunga": {
            16: ".........B...........Z..........",
            17: ".........BB.........ZZ..........",
            18: ".........BBBBBB..BBBZZ..........",
            19: ".........BBBBBBBBBBBZZ..........",
            20: ".........BBBBBBBBBBBZz..........",
            21: "..........BBBBBBBBBZZz..........",
            22: "..........BBZBBBBZBZZ...........",
            23: "...........BZBBBBZBZz...........",
            24: "...........BBZBBBZZz............",
            25: "............BZBBZBZz............",
            26: "............BBZBZZz.............",
            27: ".............BZBZz..............",
            28: "..............BZz...............",
            29: "...............z................",
        },
        # corta e grigia, come nelle figure di battaglia
        "corta_grigia": {
            16: ".........B...........Z..........",
            17: ".........BB.........ZZ..........",
            18: "..........BBBBB..BBZZ...........",
            19: "..........BBBBBBBBBBZZ..........",
            20: "..........BBZBBBBBZBZz..........",
            21: "...........BBBBBBBBZZ...........",
            22: "...........BBZBBBZBZz...........",
            23: "............BBBZBBZz............",
            24: ".............BBBZZz.............",
            25: "..............BZz...............",
        },
    },
    "capelli": {
        # biondi, il ciuffo che cade sulla fronte (H riflesso, C luce, c ombra a destra)
        "ciuffo": {
            4: "............CCCCCc..............",
            5: "..........CCHHHCCCcc............",
            6: ".........CHHHCCCCCCccc..........",
            7: "........CHHCCCCcCCCCccc.........",
            8: "........CHCCCcCCCCcCCcc.........",
            9: ".......CHCCCCCHCCCCcCccc........",
            10: ".......CHCCcCHCCcCCCcCcc........",
            11: ".......CCCc.CHCc..CCc.cc........",
            12: ".......CCc...Cc.....c.cc........",
            13: ".......CCc............cc........",
            14: ".......CC.............cc........",
            15: ".......Cc.............cc........",
            16: "........c.............c.........",
        },
        # solo le tempie grigie sotto il berretto
        "tempie": {
            11: "........CC............cc........",
            12: "........CCc..........ccc........",
            13: ".......CCc............cc........",
            14: ".......CC.............cc........",
            15: ".......Cc.............cc........",
            16: "........C.............c.........",
        },
    },
    "copricapo": {
        # cappuccio del saio, aperto sul viso (L luce, V base, v ombra; K il buio dentro il cappuccio)
        "cappuccio": {
            3: "............LLLVVV..............",
            4: "..........LLVVVVVVvv............",
            5: ".........LVVVVVVVVVvvv..........",
            6: "........LVVVVVVVVVVVvvv.........",
            7: ".......LVVVVvvvvvvVVVvvv........",
            8: ".......LVVVvKKKKKKvvVvvv........",
            9: "......LVVVvKKKKKKKKKvVvvv.......",
            10: "......LVVvKK........KvVvv.......",
            11: "......LVVvK..........KvVvv......",
            12: "......LVVvK..........KvVvv......",
            13: "......LVVK............KVvv......",
            14: "......LVVK............KVvv......",
            15: "......LVVK............KVvv......",
            16: "......LVVK............KVvv......",
            17: "......LVVK............KVvv......",
            18: "......LVVK............KVvv......",
            19: "......LVVK............KVvv......",
            20: "......LVVK............KVvv......",
            21: "......LVVvK..........KvVvv......",
            22: ".......LVVvK........KvVvv.......",
            23: ".......LVVVv........vVVvv.......",
            24: "......LVVVVVv......vVVVvvv......",
        },
        # berretto tondo del console con la tesa scura (K) e il riflesso (L)
        "berretto": {
            3: "..............VVVv..............",
            4: "...........LLVVVVVvv............",
            5: "..........LLVVVVVVVvvv..........",
            6: ".........LLVVVVVVVVVvvv.........",
            7: ".........LVVVVVVVVVVvvv.........",
            8: "........LVVVVVVVVVVVvvvv........",
            9: "........vvvvvvvvvvvKKKKK........",
            10: "........vKvvvvvvvvvKKKKK........",
        },
        # la mitra a punta con le due falde, la croce e la fascia d'oro
        "mitra_alta": {
            1: "...............wg...............",
            2: "..............wwgg..............",
            3: "............wwwOyggg............",
            4: "...........wwwwOyggGg...........",
            5: "..........wwwOOOyyygGg..........",
            6: "..........wwwoooyyygGG..........",
            7: ".........wwwwwwOyggggGG.........",
            8: ".........wwwwwwOyggggGG.........",
            9: ".........OOOOOooooooyyy.........",
            10: ".........ooXoooXoooXoyy.........",
            11: ".........oooooooooooyyy.........",
        },
    },
}

PERSONAGGI = {
    "Ubaldo": {
        "strati": {"veste": "piviale", "viso": "vivo", "occhi": "vivi", "barba": "corta_grigia",
                   "capelli": None, "copricapo": "mitra_alta"},
        "colori": {"S": ["neutri", 2], "B": ["neutri", 3], "Z": ["neutri", 2], "z": ["neutri", 1],
                   "O": ["oro e bronzo", 3], "y": ["oro e bronzo", 1], "G": ["neutri", 2],
                   "X": ["vermiglio comunale", 2]},
    },
    "Giorgio": {
        "strati": {"veste": "cotta_croce", "viso": "vivo", "occhi": "vivi", "barba": None,
                   "capelli": "ciuffo", "copricapo": None},
        "colori": {"V": ["neutri", 4], "v": ["neutri", 3], "X": ["vermiglio comunale", 2],
                   "x": ["vermiglio comunale", 1], "m": ["neutri", 3], "M": ["neutri", 2], "N": ["neutri", 1],
                   "S": ["oro e bronzo", 0], "H": ["oro e bronzo", 3], "C": ["oro e bronzo", 2],
                   "c": ["oro e bronzo", 1]},
    },
    "Antonio": {
        "strati": {"veste": "saio_tau", "viso": "vivo", "occhi": "vivi", "barba": "lunga",
                   "capelli": None, "copricapo": "cappuccio"},
        "colori": {"L": ["legno e cuoio", 3], "V": ["legno e cuoio", 2], "v": ["legno e cuoio", 1],
                   "K": ["legno e cuoio", 0], "S": ["neutri", 2], "B": ["neutri", 4], "Z": ["neutri", 3],
                   "z": ["neutri", 2], "y": ["oro e bronzo", 1]},
    },
    "Guido": {
        "strati": {"veste": "mantello_console", "viso": "vivo", "occhi": "vivi", "barba": None,
                   "capelli": "tempie", "copricapo": "berretto"},
        "colori": {"L": ["vermiglio comunale", 3], "V": ["vermiglio comunale", 2], "v": ["vermiglio comunale", 1],
                   "K": ["vermiglio comunale", 0], "S": ["neutri", 2], "C": ["neutri", 3],
                   "c": ["neutri", 2], "G": ["neutri", 2], "O": ["oro e bronzo", 3], "y": ["oro e bronzo", 1]},
    },
}


# Coppie (luce, ombra) degli strati nuovi: la luce viene da alto-sinistra (scelta 4), quindi in
# ogni maschera il tono in ombra sta in media a destra di quello in luce.
COPPIE_LUCE = [("V", "v"), ("C", "c"), ("B", "Z"), ("m", "M"), ("w", "g"), ("L", "V"), ("M", "N"), ("Z", "z"), ("g", "G")]


def controlla_luce(strati):
    err = []
    for s, varianti in strati.items():
        for v, righe in varianti.items():
            m = maschera(righe)
            for luce, ombra in COPPIE_LUCE:
                xl = [x for r in m for x, ch in enumerate(r) if ch == luce]
                xo = [x for r in m for x, ch in enumerate(r) if ch == ombra]
                if xl and xo and sum(xo) / len(xo) <= sum(xl) / len(xl):
                    err.append(f"strato {s}/{v}: l'ombra {ombra} non sta a destra della luce {luce}")
    return err


def parlanti_con_espressione(cartella):
    """I parlanti del copione che hanno almeno una battuta con espressione: '- NOME (espr): ...'."""
    import re
    esp = re.compile(r"\b([A-Z]{3,}) \((calmo|preoccupato|deciso)\)")
    trovati = set()
    for nome in sorted(os.listdir(cartella)):
        if nome.endswith(".md") and nome[0].isdigit():
            with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                trovati |= {m.group(1) for m in esp.finditer(f.read())}
    return trovati


def controlla_copertura(rt, parlanti):
    """Ogni parlante con espressione ha il suo ritratto, con le tre espressioni."""
    err = []
    nomi = {n.upper(): n for n in rt["personaggi"]}
    for chi in sorted(parlanti):
        if chi not in nomi:
            err.append(f"{chi} parla con espressione ma non ha ritratto")
    for n in CON_RITRATTO:
        if n not in rt["personaggi"]:
            err.append(f"manca il ritratto di {n}")
    return err


def dati_attesi(rt):
    """ritratti.json con gli strati e i personaggi di questo file fusi dentro."""
    out = copy.deepcopy(rt)
    for s, varianti in STRATI.items():
        for v, righe in varianti.items():
            out["strati"][s][v] = maschera(righe)
    for nome, p in PERSONAGGI.items():
        out["personaggi"][nome] = copy.deepcopy(p)
    return out


def tavola(percorso, z=4):
    """I quattro ritratti nelle tre espressioni, e ciascuno nel riquadro di dialogo."""
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(RADICE, "stile"))
    import anteprime as A

    rt, p = S.carica("ritratti"), S.carica("palette")
    fondo = S.rgb_di(S.colore(p, ["pietra calcarea", 4]))
    celle = Image.new("RGB", (3 * 36 + 4, len(CON_RITRATTO) * 36 + 4), fondo)
    for j, nome in enumerate(CON_RITRATTO):
        for i, e in enumerate(rt["espressioni"]):
            px, _ = S.componi_ritratto(rt, p, nome, e)
            for y, r in enumerate(px):
                for x, c in enumerate(r):
                    if c is not None:
                        celle.putpixel((4 + i * 36 + x, 4 + j * 36 + y), S.rgb_di(c))
    grande = celle.resize((celle.width * z, celle.height * z), Image.NEAREST)

    frasi = {"Ubaldo": ("preoccupato", "Undici città marciano su Gubbio. Chi può, resti al suo posto."),
             "Giorgio": ("deciso", "Datemi venti cavalieri e li ricaccio io giù per la piana."),
             "Antonio": ("calmo", "Fino al monte, poi vedremo. La legna non si accende da sola."),
             "Guido": ("preoccupato", "Grano per quaranta giorni, uomini per trenta. E poi?")}
    schermi = []
    for nome in CON_RITRATTO:
        e, frase = frasi[nome]
        schermi.append(schermo(A, rt, p, nome, e, frase))
    W = grande.width + 24 + 2 * (240 * 2) + 16
    H = max(grande.height, 2 * (160 * 2) + 16) + 70
    out = Image.new("RGB", (W, H), (245, 243, 238))
    d = ImageDraw.Draw(out)
    d.text((16, 10), "Ritratti del dialogo  -  calmo / preoccupato / deciso", fill=(40, 30, 30))
    out.paste(grande, (16, 40))
    for k, im in enumerate(schermi):
        out.paste(im.resize((480, 320), Image.NEAREST),
                  (16 + grande.width + 24 + (k % 2) * 496, 40 + (k // 2) * 336))
    out.save(percorso)


def schermo(A, rt, p, nome, e, frase):
    """Il riquadro di dialogo della scelta 9 con il ritratto (anteprime.schermo_dialogo, generico)."""
    from PIL import Image
    C = A.C
    img = Image.new("RGB", (240, 160), A.rgb(["pietra calcarea", 2]))
    dia = C["disposizione"]["dialogo"]
    A.cornice(img, dia["x"], dia["y"], dia["colonne"], dia["righe"])
    px, _ = S.componi_ritratto(rt, p, nome, e)
    for yy, riga in enumerate(px):
        for xx, c in enumerate(riga):
            if c is not None:
                img.putpixel((dia["ritratto"][0] + xx, dia["ritratto"][1] + 1 + yy), S.rgb_di(c))
    cn = C["disposizione"]["cartiglio_nome"]
    etichetta = {"Guido": "Console Guido"}.get(nome, nome)
    larghezza = sum(len(A.F["glifi"][ch][0]) + A.F["spaziatura"] for ch in S.normalizza(A.F, etichetta))
    A.cartiglio(img, cn["x"], cn["y"] - 4, max(5, (larghezza + 12 + 7) // 8))
    A.testo(img, cn["x"] + 6, cn["y"] + 1, etichetta, A.rgb(C["colori"][2]))
    for i, r in enumerate(S.a_capo(A.F, frase, 240 - 52 - 10)[:3]):
        A.testo(img, 50, dia["y"] + 9 + i * 10, r, A.rgb(C["colori"][1]))
    return img


def main():
    rt = S.carica("ritratti")
    nuovo = dati_attesi(rt)
    if "--tavola" in sys.argv:
        tavola(sys.argv[sys.argv.index("--tavola") + 1])
        return 0
    if "--verifica" in sys.argv:
        if nuovo != rt:
            print("stile/dati/ritratti.json non allineato: lanciare tools/pittore_ritratti.py")
            return 1
        print("ritratti allineati")
        return 0
    err = S.controlla_ritratti(nuovo, S.carica("palette"))
    if err:
        print("\n".join(err))
        return 1
    S.salva("ritratti", nuovo)
    print(f"ritratti.json aggiornato: {', '.join(nuovo['personaggi'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
