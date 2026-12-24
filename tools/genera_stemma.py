"""Il marchio dello studio, Mad Town Games, a pixel: lo sprite 64x64 dell'accensione e dei crediti.

    python3 tools/genera_stemma.py             # scrive graphics/stemma_mad_town.bmp e .json
    python3 tools/genera_stemma.py --verifica  # esce con 1 se graphics/ non e' allineata

E' la scritta «Mad Town» con le lettere-palazzo, la torre sulla M e la O che cambia per divisione (qui Games: rossa, con la
croce dei tasti), ridisegnata a mano per 64 pixel e non rimpicciolita dal vettoriale (P6). Sta su nero pieno.
Il marchio non e' un oggetto del mondo di gioco: usa i suoi colori ufficiali e non le rampe della Guida.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stile"))
import genera_bmp as B  # noqa: E402

N = 64
BASE = os.path.join(B.USCITA, "stemma_mad_town")
JSON = '{\n    "type": "sprite",\n    "height": 64,\n    "bpp_mode": "bpp_4"\n}\n'


def bgr555(esadecimale):
    r, g, b = (int(esadecimale[i:i + 2], 16) >> 3 for i in (0, 2, 4))
    return r | (g << 5) | (b << 10)


BIANCO, ROSSO, INCHIOSTRO = bgr555("FFFFFF"), bgr555("F5333F"), bgr555("16161D")

PICCOLE = {        # le lettere della targa, 5x7
    "G": ".####,#....,#....,#..##,#...#,#...#,.####",
    "A": ".###.,#...#,#...#,#####,#...#,#...#,#...#",
    "M": "#...#,##.##,#.#.#,#.#.#,#...#,#...#,#...#",
    "E": "#####,#....,#....,####.,#....,#....,#####",
    "S": ".####,#....,#....,.###.,....#,....#,####.",
}


def dipingi(t, x0, y0, w, h, colore, dentro):
    for y in range(h):
        for x in range(w):
            if dentro(x, y):
                t[y0 + y][x0 + x] = colore


def tondo_a_destra(x, y, w, h, r):
    """Vero se il pixel sta in un rettangolo coi due angoli di destra arrotondati."""
    dx, dy = x - (w - 1 - r), max(r - y, y - (h - 1 - r))
    return dx <= 0 or dy <= 0 or dx * dx + dy * dy <= (r + .4) ** 2


def stemma():
    t = B.vuota(N, N)
    y1, y2, y3 = 9, 33, 53
    # la torre campanaria dei Consoli sulla gamba della M: tre merli, l'arco e la campana rossa
    dipingi(t, 0, 0, 6, y1, BIANCO, lambda x, y: not (x in (1, 4) and y < 2) and not (2 <= x <= 3 and 4 <= y <= 7))
    dipingi(t, 2, 5, 2, 2, ROSSO, lambda x, y: True)
    # MAD, alta 22: la A e' una casa con la porta, e il tetto sale di un pixel
    dipingi(t, 0, y1, 21, 22, BIANCO, lambda x, y: not (y < 5 and 6 + y <= x <= 14 - y) and not (x in (6, 14) and y >= 10))
    dipingi(t, 22, y1 - 1, 20, 23, BIANCO, lambda x, y: 9 - y <= x <= 10 + y
            and not (y >= 16 and 8 <= x <= 11) and not (y == 15 and 9 <= x <= 10))
    dipingi(t, 43, y1, 21, 22, BIANCO, lambda x, y: tondo_a_destra(x, y, 21, 22, 10) and not (9 <= x <= 10 and 7 <= y <= 14))
    # TOWN, alta 18: la O e' il disco rosso col segno dei tasti decentrato
    dipingi(t, 0, y2, 14, 18, BIANCO, lambda x, y: y < 7 or 4 <= x <= 9)
    dipingi(t, 14, y2, 18, 18, ROSSO, lambda x, y: (x - 8.5) ** 2 + (y - 8.5) ** 2 <= 82)
    dipingi(t, 20, y2 + 3, 9, 9, INCHIOSTRO, lambda x, y: 3 <= x < 6 or 3 <= y < 6)
    dipingi(t, 33, y2, 17, 18, BIANCO, lambda x, y: not (x in (5, 11) and y < 9)
            and not (y >= 14 and 5 + (17 - y) <= x <= 11 - (17 - y)))
    dipingi(t, 51, y2, 13, 18, BIANCO, lambda x, y: not (x == 4 and y >= 8) and not (x == 8 and y < 10))
    # la targa
    dipingi(t, 0, y3, 64, 11, ROSSO, lambda x, y: True)
    for k, ch in enumerate("GAMES"):
        righe = PICCOLE[ch].split(",")
        dipingi(t, 14 + k * 8, y3 + 2, 5, 7, BIANCO, lambda x, y: righe[y][x] == "#")
    return t


def file_gioco():
    indici, palette = B.indicizza(stemma())
    return {BASE + ".bmp": B.bmp_4bpp(N, N, indici, palette), BASE + ".json": JSON.encode()}


def main():
    diversi = 0
    for nome, dati in file_gioco().items():
        if "--verifica" not in sys.argv:
            with open(nome, "wb") as f:
                f.write(dati)
            continue
        vecchi = b""
        if os.path.exists(nome):
            with open(nome, "rb") as f:
                vecchi = f.read()
        if vecchi != dati:
            print("non allineato:", nome)
            diversi = 1
    return diversi


if __name__ == "__main__":
    sys.exit(main())
