#!/usr/bin/env python3
"""Cerca nei filmati del banco i difetti che una schermata ferma non mostra (lezione L20): i fotogrammi neri
nel mezzo di una scena e gli sfarfallii di un fotogramma solo.

    echo "foto_ogni 1 13500 f" > /tmp/copione.txt
    bash tools/banco.sh 10 /tmp/copione.txt /tmp/filmato      # tutte le cutscene, un fotogramma alla volta
    python3 tools/controlla_filmato.py /tmp/filmato

Il nero e' ammesso solo all'inizio di una cutscene (la riga "Cutscene CODICE" del log): e' la dissolvenza.
"""
import glob
import os
import re
import sys

from PIL import Image, ImageChops, ImageStat

QUADRO = (0, 24, 240, 136)      # fra le bande nere del narratore
NERO = 1                        # luminosita' media sotto cui il quadro e' nero
DOPO_L_INIZIO = 12              # entro quanti frame dall'inizio di una cutscene il nero e' la dissolvenza
SALTO = 3                       # differenza media fra due fotogrammi che si nota


def differenza(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3


def nero(q):
    return sum(ImageStat.Stat(q).mean) / 3 < NERO


def controlla(quadri, inizi):
    """I difetti di una sequenza di quadri: (frame, che cosa). 'inizi': i frame dove comincia una cutscene."""
    errori, prima, ora, era_nero = [], None, None, False
    for i, dopo in enumerate(quadri):
        buio = nero(dopo)
        if buio and not era_nero and not any(s - 2 <= i <= s + DOPO_L_INIZIO for s in inizi):
            errori.append((i, "quadro nero"))
        era_nero = buio
        if prima is not None:
            salto = min(differenza(prima, ora), differenza(ora, dopo))
            if salto > SALTO and differenza(prima, dopo) < 0.6 * salto:
                errori.append((i - 1, "sfarfallio di un fotogramma"))
        prima, ora = ora, dopo
    return errori


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    foto = sorted(glob.glob(os.path.join(argv[0], "f_*.p[np][gm]")), key=lambda p: int(re.findall(r"(\d+)\.", p)[-1]))
    if len(foto) < 3:
        print(f"[filmato] ERRORE: in {argv[0]} non c'e' un filmato (f_NNN.png)")
        return 1
    with open(os.path.join(argv[0], "log.txt"), encoding="utf-8", errors="replace") as f:
        inizi = [int(n) for n in re.findall(r"^\[(\d+)\] Cutscene \w+$", f.read(), re.M)]
    # la coda nera dopo l'ultima scena non e' un difetto
    quadri = [Image.open(p).convert("RGB").crop(QUADRO) for p in foto]
    while quadri and nero(quadri[-1]):
        quadri.pop()
    errori = controlla(quadri, inizi)
    for i, che in errori:
        print(f"[filmato] ERRORE: frame {i}: {che}")
    print(f"[filmato] {len(quadri)} fotogrammi, {len(errori)} difetti")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
