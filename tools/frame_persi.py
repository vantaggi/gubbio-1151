#!/usr/bin/env python3
"""Dove il gioco perde frame, e per colpa di chi.

    python3 tools/frame_persi.py 13 "caso 1 30000"            # modo GUBBIO_AVVIO e copione (righe divise da ;)
    python3 tools/frame_persi.py 0 percorso/copione.txt       # o un file
    opzioni: --visibili (salta gli schermi tutti di un colore), --catene N (quante catene per gruppo)

Compila la ROM del modo con -DGUBBIO_FRAME (src/limiti.cpp: "FRAME persi N", "FRAME pieno P"), la fa girare nel
banco con BANCO_PROFILO e, per ogni schermo saltato, prende dallo stack chi stava lavorando. I gruppi escono dal
piu' pesante, con le funzioni del gioco (gubbio::) dalla piu' interna alla piu' esterna.
"""
import argparse
import bisect
import collections
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prove_mgba  # noqa: E402

PERSI = re.compile(r"^\[(\d+)\] FRAME persi (\d+) area (-?\d+)")
CAMPIONE = re.compile(r"^\[(\d+)\] CAMPIONE (\d+) nero (\d)(.*)")


def simboli(elf):
    """Le funzioni dell'ELF: (indirizzi ordinati, nomi)."""
    r = subprocess.run(["nm", "-nC", elf], capture_output=True, text=True, check=True)
    ind, nomi = [], []
    for riga in r.stdout.splitlines():
        p = riga.split(" ", 2)
        if len(p) == 3 and p[1] in "tTwW" and not p[2].startswith("$"):
            ind.append(int(p[0], 16))
            nomi.append(re.sub(r"\(anonymous namespace\)::", "", p[2]).split("(")[0])
    return ind, nomi


def nome(tabella, pc):
    i = bisect.bisect_right(tabella[0], pc & ~1) - 1
    return tabella[1][i] if i >= 0 else hex(pc)


def misura(modo, copione, flag=("-DGUBBIO_FRAME",)):
    gba, _, _ = prove_mgba.rom(modo, flag)
    banco = prove_mgba.banco()
    with tempfile.TemporaryDirectory(prefix="frame_") as dove:
        p = os.path.join(dove, "copione.txt")
        with open(p, "w") as f:
            f.write(copione)
        r = subprocess.run([banco, gba, p], cwd=dove, capture_output=True, text=True, errors="replace",
                           env={**os.environ, "BANCO_PROFILO": "1"})
    return simboli(gba[:-4] + ".elf"), r.stderr.splitlines()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("modo", type=int)
    ap.add_argument("copione")
    ap.add_argument("--visibili", action="store_true")
    ap.add_argument("--catene", type=int, default=2)
    ap.add_argument("--log", help="salva qui il log intero")
    a = ap.parse_args()
    copione = open(a.copione).read() if os.path.exists(a.copione) else a.copione.replace(";", "\n") + "\n"
    tabella, righe = misura(a.modo, copione)
    if a.log:
        with open(a.log, "w") as f:
            f.write("\n".join(righe) + "\n")
    gruppi = collections.defaultdict(lambda: [0, 0, set(), collections.Counter(), []])
    eventi = visibili = pieni = 0
    for riga in righe:
        pieni += " FRAME pieno " in riga
        m = PERSI.match(riga)
        if m:
            eventi += 1
            area = int(m.group(3))
            continue
        m = CAMPIONE.match(riga)
        if not m:
            continue
        nero = m.group(3) == "1"
        visibili += not nero
        if a.visibili and nero:
            continue
        # l'ultimo campione puo' cadere gia' nell'attesa del vblank: quel frame non era perso
        catena = []
        for x in m.group(4).split():
            n = nome(tabella, int(x, 16))
            if not catena or catena[-1] != n:
                catena.append(n)
        gioco = [n for n in catena if n.startswith("gubbio::")] or catena[:3]
        # il gruppo e' la funzione del gioco piu' interna
        g = gruppi[gioco[0] if gioco else "?"]
        g[0] += 1
        g[1] += not nero
        g[2].add(area)
        g[3][" < ".join(catena[:7])] += 1
        g[4].append(int(m.group(2)))
    ultimo = next((x for x in reversed(righe) if x.startswith("[")), "")
    print(f"[frame] {eventi} impuntamenti, {visibili} schermi saltati a schermo acceso, {pieni} frame sopra l'85%; "
          f"ultima riga: {ultimo[:100]}")
    for n, g in sorted(gruppi.items(), key=lambda x: -x[1][0]):
        print(f"{g[0]:5d} schermi ({g[1]} visibili)  {n}  aree {sorted(g[2])[:12]}  frame {g[4][:4]}")
        for c, k in g[3].most_common(a.catene):
            print(f"         {k:4d}  {c[:260]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
