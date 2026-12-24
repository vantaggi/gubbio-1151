#!/usr/bin/env python3
"""Le immagini e il font della pagina per scaricare il gioco (pagina/), presi dalla grafica del gioco.

    python3 tools/genera_pagina.py        # serve Pillow e fonttools (pip install fonttools brotli)

La pagina ha l'aspetto del gioco: il titolo di notte in alto, i tetti della citta' come fondo, i riquadri a vetrata
coi cartigli vermigli, i ritratti dei dialoghi e il font «Gubbio 5x7» come font web. Qui non si disegna niente di
nuovo: si ritagliano mappa, cornice e ritratti e si convertono i glifi.
"""
import json
import os
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image

RADICE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(RADICE, "tools"))
import istantanee as I  # noqa: E402

G = I.G
USCITA = os.path.join(RADICE, "pagina", "img")
UNITA = 100                                 # unita' del font per pixel del gioco: 1 em = 10 px


def dati(nome):
    with open(os.path.join(RADICE, "stile", "dati", nome + ".json"), encoding="utf-8") as f:
        return json.load(f)


def salva(img, nome):
    img.save(os.path.join(USCITA, nome), optimize=True)


def rgb(c):
    return tuple(((c >> s) & 31) * 255 // 31 for s in (0, 5, 10))


def font():
    f = dati("font")
    base = f["linea_base"] + 1              # la riga linea_base sta sopra la linea del font
    glifi, mappa, misure = {}, {}, {}
    glifi[".notdef"] = TTGlyphPen(None).glyph()
    misure[".notdef"] = (6 * UNITA, 0)

    for carattere, righe in f["glifi"].items():
        nome = f"u{ord(carattere):04X}"
        penna = TTGlyphPen(None)

        for y, riga in enumerate(righe):
            x = 0
            while x < len(riga):
                if riga[x] != "#":
                    x += 1
                    continue
                fine = x
                while fine < len(riga) and riga[fine] == "#":
                    fine += 1
                a, b = (base - y - 1) * UNITA, (base - y) * UNITA
                penna.moveTo((x * UNITA, a))
                penna.lineTo((x * UNITA, b))
                penna.lineTo((fine * UNITA, b))
                penna.lineTo((fine * UNITA, a))
                penna.closePath()
                x = fine

        glifi[nome] = penna.glyph()
        mappa[ord(carattere)] = nome
        misure[nome] = ((len(righe[0]) + f["spaziatura"]) * UNITA, 0)

    for altro, uguale in f["equivalenze"].items():
        if ord(uguale) in mappa:
            mappa[ord(altro)] = mappa[ord(uguale)]

    fb = FontBuilder(10 * UNITA, isTTF=True)
    fb.setupGlyphOrder(list(glifi))
    fb.setupCharacterMap(mappa)
    fb.setupGlyf(glifi)
    fb.setupHorizontalMetrics({n: (w, glifi[n].xMin if hasattr(glifi[n], "xMin") else 0) for n, (w, _) in misure.items()})
    fb.setupHorizontalHeader(ascent=base * UNITA, descent=-(10 - base) * UNITA)
    fb.setupNameTable({"familyName": "Gubbio 5x7", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=base * UNITA, sTypoDescender=-(10 - base) * UNITA, usWinAscent=base * UNITA,
                usWinDescent=(10 - base) * UNITA)
    fb.setupPost()
    fb.font.flavor = "woff2"
    fb.save(os.path.join(USCITA, "gubbio.woff2"))


def cornice():
    c, palette = dati("cornice"), G.S.carica("palette")
    colori = [None if r is None else rgb(G.S.colore(palette, r, False)) for r in c["colori"]]

    def tile(nome, hflip=False, vflip=False):
        img = Image.new("RGBA", (8, 8))
        for y, riga in enumerate(c["tile"][nome]):
            for x, k in enumerate(riga):
                if int(k, 16):
                    img.putpixel((x, y), colori[int(k, 16)] + (255,))
        if hflip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        if vflip:
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
        return img

    r = Image.new("RGBA", (40, 40), colori[2] + (255,))
    for x, y in ((0, 0), (32, 0), (0, 32), (32, 32)):
        r.paste(tile("angolo", x > 0, y > 0), (x, y))
    for k in range(3):
        for z in (0, 32):
            r.paste(tile(f"oriz_{k}"), (8 + 8 * k, z))
            r.paste(tile(f"vert_{k}"), (z, 8 + 8 * k))
    salva(r, "vetrata.png")

    print("[pagina] inchiostro", colori[1], "fondo", colori[2], "vermiglio", colori[3], "oro", colori[4])


def mappa():
    banchi = I.rgb_banchi(False)
    a = [x for x in I.aree_finali() if x["id"] == "san_martino"][0]
    # i tetti sopra San Martino, a destra della salita: 40x32 tile di soli coppi
    x0, y0, w, h = 40, 25, 40, 32
    img = Image.new("RGB", (w * 8, h * 8))
    specchi = a.get("specchi", [0] * len(a["indici"]))
    for cy in range(h):
        for cx in range(w):
            k = (y0 + cy) * a["larghezza"] + x0 + cx
            t, sp, b = a["tile"][a["indici"][k]], specchi[k], banchi[a["banchi"][a["indici"][k]]]
            for y in range(8):
                for x in range(8):
                    img.putpixel((cx * 8 + x, cy * 8 + y), b[t[7 - y if sp & 2 else y][7 - x if sp & 1 else x]])
    salva(img, "tetti.png")


def senza_fondo(img):
    """Il colore 0 della tavolozza diventa trasparente, come sul GBA."""
    pieno = Image.frombytes("L", img.size, img.tobytes()).point(lambda i: 255 if i else 0)
    img = img.convert("RGBA")
    img.putalpha(pieno)
    return img.crop(pieno.getbbox())


def ritratti():
    for nome in ("ubaldo", "giorgio", "antonio"):
        img = Image.open(os.path.join(RADICE, "graphics", f"ritratto_{nome}.bmp"))
        salva(senza_fondo(img.crop((0, 0, 32, 32))), nome + ".png")


def titolo():
    """La notte del titolo senza la scritta, che nella pagina sta per conto suo."""
    salva(Image.open(os.path.join(RADICE, "graphics", "titolo_fondo.bmp")).convert("RGB").crop((0, 0, 240, 160)),
          "notte.png")
    salva(senza_fondo(Image.open(os.path.join(RADICE, "graphics", "logo.bmp"))), "logo.png")


def main():
    os.makedirs(USCITA, exist_ok=True)
    font()
    cornice()
    mappa()
    ritratti()
    titolo()
    print("[pagina] scritte in pagina/img/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
