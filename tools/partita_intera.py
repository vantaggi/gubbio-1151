#!/usr/bin/env python3
"""Le partite intere nella ROM vera: il giocatore automatico (tools/giocatore.cpp) la finisce coi soli tasti, da
«Nuova partita» ai titoli di coda, con scelte, piloti e salvataggi diversi.

    python3 tools/partita_intera.py                # tutte le partite di PARTITE, in parallelo
    python3 tools/partita_intera.py prime tutto    # quelle nominate
    opzioni: -j N, --foto CARTELLA (una schermata a ogni scena: attenzione, sono spoiler)

La ROM e' quella dei giocatori (GUBBIO_AVVIO 0, nessun flag), compilata da tools/prove_mgba.py. Il giocatore legge
lo stato dalla memoria agli indirizzi del file .map e non scrive mai. Fallisce se una partita non arriva in fondo,
se c'e' un assert o un errore di mGBA, se un salvataggio non torna uguale o se una meta non si raggiunge.
"""
import argparse
import concurrent.futures
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prove_mgba as P  # noqa: E402

# nome: argomenti di tools/giocatore.cpp
PARTITE = {
    "prime": ["voce=0", "pilota=medio", "salva=1", "seme=1"],
    "seconde": ["borgo=1", "voce=1", "pilota=medio", "salva=1", "seme=2"],
    "incarichi": ["borgo=1", "voce=0", "pilota=medio", "quest=1", "salva=1", "seme=3"],
    "tutto": ["borgo=1", "voce=0", "pilota=medio", "quest=1", "gente=1", "seme=4"],
    "tutto_seconde": ["borgo=1", "voce=1", "pilota=medio", "quest=1", "gente=1", "seme=5"],
    "caso_1": ["borgo=1", "voce=11", "pilota=medio", "seme=6"],
    "caso_2": ["borgo=1", "voce=12", "pilota=medio", "quest=1", "seme=7"],
    "forte": ["voce=0", "pilota=forte", "seme=8"],
}


def indirizzi():
    """(GameState, Battaglia) dal .map e dall'oggetto della battaglia della ROM dei giocatori."""
    cartella = os.path.join(P.RADICE, "banco_obj0")
    mappa = open(os.path.join(cartella, "banco_rom0.map"), encoding="utf-8", errors="replace").read()
    stato = re.search(r"^\s+(0x[0-9a-f]+)\s+gubbio::g_game_state$", mappa, re.M).group(1)
    base = re.search(r"^ \.ewram\s+(0x[0-9a-f]+)\s+0x[0-9a-f]+ scena_battaglia\.o$", mappa, re.M).group(1)
    simboli = subprocess.run(["readelf", "-s", "-W", os.path.join(cartella, "scena_battaglia.o")],
                             capture_output=True, text=True, check=True).stdout
    scarto = re.search(r"([0-9a-f]{8})\s+\d+ OBJECT .*g_scenaE?$", simboli, re.M).group(1)
    return stato, hex(int(base, 16) + int(scarto, 16))


def compila():
    os.makedirs(P.CARTELLA, exist_ok=True)
    uscita = os.path.join(P.CARTELLA, "giocatore")
    b = os.path.join(P.RADICE, "butano", "butano")
    subprocess.run(["g++", "-std=c++20", "-O2", "-w", "-fpermissive", "-fconstexpr-ops-limit=1073741824",
                    "-DBN_CFG_ASSERT_ENABLED=0", "-I" + os.path.join(P.RADICE, "include"), f"-I{b}/include",
                    f"-I{b}/hw/include", os.path.join(P.RADICE, "tools", "giocatore.cpp"), "-o", uscita, "-lmgba"],
                   check=True)
    return uscita


def gioca(nome, argomenti, giocatore, rom, dove, foto=None):
    t0 = time.perf_counter()
    log = os.path.join(P.LOG, f"partita_{nome}.txt")
    with tempfile.TemporaryDirectory() as tmp:
        if foto:
            cartella = os.path.join(foto, nome)
            os.makedirs(cartella, exist_ok=True)
            argomenti = argomenti + ["foto=" + cartella]
        with open(log, "w", encoding="utf-8") as f:
            r = subprocess.run([giocatore, rom, os.path.join(tmp, "partita.sav"), *dove, *argomenti], stdout=f,
                               stderr=subprocess.STDOUT)
    testo = open(log, encoding="utf-8", errors="replace").read()
    esito = re.search(r"ESITO (.*)", testo)
    buona = r.returncode == 0 and esito is not None and "finita 1 titoli 1 errori 0 guida 0 " in esito.group(1)
    return nome, buona, esito.group(1) if esito else "non finita", testo, time.perf_counter() - t0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("nomi", nargs="*")
    a.add_argument("-j", type=int, default=os.cpu_count() or 4)
    a.add_argument("--foto")
    o = a.parse_args()
    ignote = [n for n in o.nomi if n not in PARTITE]
    if ignote:
        a.error("partite sconosciute: " + ", ".join(ignote))
    manca = P.manca_qualcosa()
    if manca:
        print("[partita] saltate:", manca)
        return 0
    os.makedirs(P.LOG, exist_ok=True)
    rom = P.rom(0)[0]
    dove = indirizzi()
    giocatore = compila()
    fallite = 0
    with concurrent.futures.ThreadPoolExecutor(o.j) as gruppo:
        lavori = [gruppo.submit(gioca, n, PARTITE[n], giocatore, rom, dove, o.foto) for n in o.nomi or PARTITE]
        for lavoro in concurrent.futures.as_completed(lavori):
            nome, buona, esito, testo, secondi = lavoro.result()
            fallite += not buona
            print(f"[partita] {'ok     ' if buona else 'FALLITA'} {nome:14} {secondi:5.1f} s  {esito}")
            for riga in re.findall(r".*(?:ERRORE|GUIDA:|ASSERT|MGBA |FINE ).*", testo)[:8]:
                print("           ", riga)
    print(f"[partita] {fallite} fallite")
    return 1 if fallite else 0


if __name__ == "__main__":
    sys.exit(main())
