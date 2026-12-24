"""Lo stemma dello studio, Mad Town Games: grafica procedurale, solo colori della Guida di stile (C1).

    python3 tools/genera_stemma.py             # scrive graphics/stemma_mad_town.bmp e .json (sprite 64x64)
    python3 tools/genera_stemma.py --verifica  # esce con 1 se graphics/ non e' allineata
    python3 tools/genera_stemma.py --web DIR   # SVG e PNG trasparenti per la pagina (512) e icona (180)

Il doppio contorno (scuro e poi chiaro) stacca sia dal nero dell'accensione sia dal bianco di una pagina.
Per cambiare stemma basta SCELTA.
"""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stile"))
import genera_bmp as B  # noqa: E402
import stile as S  # noqa: E402

N = 64
R = {"p": "pietra calcarea", "c": "cotto e coppi", "v": "vermiglio comunale", "g": "verde dei monti",
     "a": "cielo e acqua", "l": "legno e cuoio", "o": "oro e bronzo", "n": "neutri"}


class Tela:
    def __init__(s, n=N):
        s.n = n
        s.px = {}

    def forma(s, dentro, tono):
        """dentro(x, y) sul centro del pixel; tono e' un colore o una funzione (x, y) -> colore."""
        nuovi = [(x, y) for y in range(s.n) for x in range(s.n) if dentro(x + .5, y + .5)]
        for x, y in nuovi:
            s.px[x, y] = tono(x, y) if callable(tono) else tono
        return set(nuovi)

    def poli(s, punti, tono):
        def dentro(x, y):
            r = False
            for (x0, y0), (x1, y1) in zip(punti, punti[1:] + punti[:1]):
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    r = not r
            return r
        return s.forma(dentro, tono)

    def disco(s, cx, cy, r, tono, ry=None):
        ry = ry or r
        return s.forma(lambda x, y: ((x - cx) / r) ** 2 + ((y - cy) / ry) ** 2 <= 1, tono)

    def rett(s, x0, y0, x1, y1, tono):
        return s.forma(lambda x, y: x0 <= x < x1 and y0 <= y < y1, tono)

    def tubo(s, centri, toni):
        """Un corno: catena di dischi (x, y, r); luce a sinistra e in alto (L1), per parti (L2)."""
        presi = {}
        for cx, cy, r in centri:
            for y in range(int(cy - r) - 1, int(cy + r) + 2):
                for x in range(int(cx - r) - 1, int(cx + r) + 2):
                    d = math.hypot(x + .5 - cx, y + .5 - cy)
                    if d <= r:
                        u = ((x + .5 - cx) * .8 + (y + .5 - cy) * .45) / r
                        if (x, y) not in presi or d / r < presi[x, y][0]:
                            presi[x, y] = (d / r, u)
        for (x, y), (_, u) in presi.items():
            s.px[x, y] = toni[2] if u < -.35 else toni[0] if u > .4 else toni[1]
        return set(presi)

    def bordo(s, colore):
        pieni = set(s.px)
        for x, y in pieni:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if q not in pieni:
                    assert 0 <= q[0] < s.n and 0 <= q[1] < s.n, ("fuori", q)
                    s.px[q] = colore

    def stacca(s, parte, colore):
        """Separa una parte da quello che le sta dietro."""
        for x, y in parte:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if q not in parte and q in s.px:
                    s.px[q] = colore


def curva(p0, p1, p2, p3, r0, r1, n=90):
    fuori = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        a, b, c, d = u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3
        fuori.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                      a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1], r0 + (r1 - r0) * t))
    return fuori


def sonaglio(t, cx, cy, r=3.6):
    q = t.disco(cx, cy, r, lambda x, y: "o3" if (x + .5 - cx) + (y + .5 - cy) < -1 else "o1" if (x + .5 - cx) + (y + .5 - cy) > 2.2 else "o2")
    t.stacca(q, "n0")
    x, y = int(cx), int(cy)
    t.px[x, y + 1] = t.px[x, y + 2] = "n0"
    return q


def porta_matta():
    """A: la porta di una citta' col berretto da giullare: due finestre storte e l'arco che ride."""
    t = Tela()
    # corni: quello di mezzo dietro, i due di lato davanti
    b = t.tubo(curva((32, 32), (29, 24), (30, 18), (33, 9), 7.5, 2.4), ("o1", "o2", "o3"))
    t.stacca(b, "n0")
    s = t.tubo(curva((22, 30), (18, 12), (6, 10), (6, 24), 9, 2.2), ("v0", "v1", "v2"))
    t.stacca(s, "n0")
    d = t.tubo(curva((42, 30), (46, 12), (58, 10), (58, 24), 9, 2.2), ("a0", "a1", "a2"))
    t.stacca(d, "n0")
    # torre
    corpo = t.rett(14, 32, 50, 59, lambda x, y: "p5" if x < 17 else "p2" if x >= 46 else "p4")
    t.stacca(corpo, "n0")
    # merli: la fascia del berretto
    for i in range(5):
        x0 = 11 + i * 9
        m = t.rett(x0, 28, x0 + 6, 36, lambda x, y: "p5" if x == x0 or y == 28 else "p2" if x == x0 + 5 else "p4")
    f = t.rett(11, 33, 53, 38, lambda x, y: "p5" if x < 12 else "p2" if y == 37 or x > 51 else "p4")
    fascia = {q for q in t.px if 28 <= q[1] < 38 and 11 <= q[0] < 53 and t.px[q][0] == "p"}
    t.stacca(fascia, "n0")
    for x, y, w in ((18, 55, 4), (44, 41, 4), (15, 47, 3), (45, 50, 3)):
        t.rett(x, y, x + w, y + 1, "p2")
    # occhi: due finestre, una grande e una piccola
    t.disco(24, 44, 4.6, "n0")
    t.disco(24, 44, 3.2, "o3")
    t.rett(24, 43, 26, 46, "n0")
    t.disco(40, 44, 3.4, "n0")
    t.disco(40, 44, 2.2, "o3")
    t.rett(39, 43, 41, 45, "n0")
    # la bocca: un arco rovesciato coi denti della saracinesca
    def bocca(x, y):
        return 50 <= y and ((x - 32) / 12) ** 2 + ((y - 50) / 8) ** 2 <= 1
    t.forma(bocca, "n0")
    for x0 in (22, 27, 32, 37):
        t.rett(x0 + .5, 50, x0 + 4, 53, "n4")
    t.rett(29, 55, 35, 57, "v1")
    sonaglio(t, 6.5, 27)
    sonaglio(t, 57.5, 27)
    sonaglio(t, 34, 6.5)
    t.bordo("n0")
    t.bordo("n4")
    return t


def fontana():
    """B: la fontana coi tre giri della patente da matto, visti dall'alto come tre frecce."""
    t = Tela()
    t.disco(32, 32, 30, lambda x, y: "a0")
    for r, da, col in ((27, -60, "o3"), (22.5, 60, "o2"), (18, 180, "o1")):
        def arco(x, y):
            d = math.hypot(x - 32, y - 32)
            g = (math.degrees(math.atan2(y - 32, x - 32)) - da) % 360
            return abs(d - r) < 1.1 and g < 300
        t.forma(arco, col)
        g = math.radians(da + 306)
        cx, cy, tx, ty = 32 + r * math.cos(g), 32 + r * math.sin(g), -math.sin(g), math.cos(g)
        t.poli([(cx + tx * 4, cy + ty * 4), (cx - tx * 2 + ty * 4, cy - ty * 2 - tx * 4),
                (cx - tx * 2 - ty * 4, cy - ty * 2 + tx * 4)], col)
    q = t.rett(30, 27, 34, 40, lambda x, y: "p5" if x < 31 else "p2" if x > 32 else "p4")
    t.stacca(q, "n0")
    for sx in (-1, 1):
        t.tubo(curva((32, 27), (32 + sx * 2, 18), (32 + sx * 9, 19), (32 + sx * 9, 35), 1.4, 1.1), ("a4", "a4", "a4"))
    q = t.poli([(20, 36), (44, 36), (40, 45), (24, 45)], lambda x, y: "p5" if y < 38 or x < 24 else "p2" if x > 37 else "p4")
    t.stacca(q, "n0")
    t.bordo("n0")
    t.bordo("o2")
    return t


def sottosopra():
    """C: la carta del matto: la citta' di giorno e, capovolta, la stessa di notte."""
    t = Tela()
    X0, X1 = 10, 54
    t.forma(lambda x, y: X0 <= x < X1 and 2 <= y < 62 and not ((x < X0 + 2 or x >= X1 - 2) and (y < 4 or y >= 60)), "n4")
    dia = lambda x: 32 - (x - 32) * .28
    t.forma(lambda x, y: X0 + 3 <= x < X1 - 3 and 5 <= y < 59, lambda x, y: "a3" if y + .5 < dia(x + .5) else "a0")
    def citta(gira, muro, tetto, luce):
        def P(ps):
            return [(64 - x, 64 - y) if gira else (x, y) for x, y in ps]
        for x, w, h, tt in ((16, 7, 21, 7), (26, 9, 15, 8), (38, 7, 19, 7)):
            base = dia(x + w / 2) if not gira else 64 - dia(64 - x - w / 2)
            q = t.poli(P([(x, h), (x + w, h), (x + w, dia(x + w)), (x, dia(x))]),
                       lambda a, b: muro[1] if (a - (64 - x - w if gira else x)) < w * .65 else muro[0])
            t.stacca(q, "n0")
            q = t.poli(P([(x - 1.5, h), (x + w + 1.5, h), (x + w / 2 + 1, h - tt)]),
                       lambda a, b: tetto[1] if a < (64 - x - w / 2 if gira else x + w / 2) else tetto[0])
            t.stacca(q, "n0")
            fx, fy = x + w // 2 - 1, h + 4
            f = P([(fx, fy), (fx + 2, fy + 3)])
            t.rett(min(f[0][0], f[1][0]), min(f[0][1], f[1][1]), max(f[0][0], f[1][0]), max(f[0][1], f[1][1]), luce)
    citta(False, ("p2", "p4"), ("v0", "v1"), "n0")
    citta(True, ("p1", "p2"), ("a1", "a2"), "o3")
    t.forma(lambda x, y: X0 + 3 <= x < X1 - 3 and abs(y - dia(x)) < 1.2, "o2")
    t.disco(47, 11, 2.6, "o3")
    t.disco(17, 53, 2.6, "n4")
    t.bordo("n0")
    return t


PROPOSTE = {"A": porta_matta, "B": fontana, "C": sottosopra}
SCELTA = "A"
BASE = os.path.join(B.USCITA, "stemma_mad_town")
JSON = '{\n    "type": "sprite",\n    "height": 64,\n    "bpp_mode": "bpp_4"\n}\n'


def colori(t):
    p = S.carica("palette")
    return [[S.colore(p, [R[t.px[x, y][0]], int(t.px[x, y][1])]) if (x, y) in t.px else None
             for x in range(t.n)] for y in range(t.n)]


def file_gioco():
    indici, palette = B.indicizza(colori(PROPOSTE[SCELTA]()))
    return {BASE + ".bmp": B.bmp_4bpp(N, N, indici, palette), BASE + ".json": JSON.encode()}


def rgb(c):
    return tuple(B.a8((c >> k) & 31) for k in (0, 5, 10))


def svg(m):
    fuori = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" shape-rendering="crispEdges" '
             'role="img" aria-label="Mad Town Games">']
    for y, riga in enumerate(m):
        x = 0
        while x < N:
            fine = x + 1
            while fine < N and riga[fine] == riga[x]:
                fine += 1
            if riga[x] is not None:
                fuori.append('<path fill="#%02x%02x%02x" d="M%d %dh%dv1h-%dz"/>' % (*rgb(riga[x]), x, y, fine - x, fine - x))
            x = fine
    return "\n".join(fuori + ["</svg>", ""])


def png(m, zoom, lato, fondo=None):
    """PNG RGBA: ogni pixel ingrandito di un intero (P6), centrato in un quadrato di 'lato'."""
    o = (lato - N * zoom) // 2
    vuoto = bytes(fondo) + b"\xff" if fondo else b"\0\0\0\0"
    righe = []
    for y in range(lato):
        v = (y - o) // zoom
        r = b""
        for x in range(lato):
            u = (x - o) // zoom
            c = m[v][u] if 0 <= u < N and 0 <= v < N else None
            r += vuoto if c is None else bytes(rgb(c)) + b"\xff"
        righe.append(b"\0" + r)

    def pezzo(tipo, dati):
        return struct.pack(">I", len(dati)) + tipo + dati + struct.pack(">I", zlib.crc32(tipo + dati))
    return (b"\x89PNG\r\n\x1a\n" + pezzo(b"IHDR", struct.pack(">IIBBBBB", lato, lato, 8, 6, 0, 0, 0))
            + pezzo(b"IDAT", zlib.compress(b"".join(righe), 9)) + pezzo(b"IEND", b""))


def main():
    if "--web" in sys.argv:
        cartella = sys.argv[sys.argv.index("--web") + 1]
        os.makedirs(cartella, exist_ok=True)
        m = colori(PROPOSTE[SCELTA]())
        for nome, dati in (("stemma_mad_town.svg", svg(m).encode()), ("stemma_mad_town_512.png", png(m, 8, 512)),
                           ("icona_180.png", png(m, 2, 180, (0, 0, 0)))):
            with open(os.path.join(cartella, nome), "wb") as f:
                f.write(dati)
        return 0
    diversi = 0
    for nome, dati in file_gioco().items():
        if "--verifica" in sys.argv:
            vecchi = open(nome, "rb").read() if os.path.exists(nome) else b""
            if vecchi.replace(b"\r\n", b"\n") != dati.replace(b"\r\n", b"\n"):
                print("non allineato:", nome)
                diversi = 1
        else:
            with open(nome, "wb") as f:
                f.write(dati)
    return diversi


if __name__ == "__main__":
    sys.exit(main())
