#!/usr/bin/env python3
"""Le partite intere nella ROM vera: il giocatore automatico (tools/giocatore.cpp) la finisce coi soli tasti, da
«Nuova partita» ai titoli di coda, con scelte, piloti e salvataggi diversi.

    python3 tools/partita_intera.py                # tutte le partite di PARTITE, in parallelo
    python3 tools/partita_intera.py prime tutto    # quelle nominate
    opzioni: -j N, --foto CARTELLA (una schermata a ogni scena: attenzione, sono spoiler),
             --atto2 (la ROM e il giocatore con GUBBIO_ATTO_II: la storia continua dopo i titoli)
             --atto3 (con GUBBIO_ATTO_III: il gioco intero, fino all'ultima vetrata)

La ROM e' quella dei giocatori (GUBBIO_AVVIO 0, nessun flag), compilata da tools/prove_mgba.py. Il giocatore legge
lo stato dalla memoria agli indirizzi del file .map e non scrive mai. Fallisce se una partita non arriva in fondo,
se c'e' un assert o un errore di mGBA, se un salvataggio non torna uguale o se una meta non si raggiunge.
"""
import argparse
import concurrent.futures
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prove_mgba as P  # noqa: E402

sys.path.insert(0, os.path.join(P.RADICE, "tests"))
import test_save_system as T  # noqa: E402

# nome: argomenti di tools/giocatore.cpp
PARTITE = {
    "prime": ["voce=0", "pilota=medio", "salva=1", "seme=1"],
    "seconde": ["borgo=1", "voce=1", "pilota=medio", "salva=1", "seme=2"],
    "incarichi": ["borgo=1", "voce=0", "pilota=medio", "quest=1", "salva=1", "seme=3"],
    "tutto": ["borgo=1", "voce=0", "pilota=medio", "quest=1", "gente=1", "seme=4"],
    "tutto_seconde": ["borgo=1", "voce=1", "pilota=medio", "quest=1", "gente=1", "seme=5"],
    "caso_1": ["borgo=1", "voce=11", "pilota=medio", "seme=6"],
    "caso_2": ["borgo=1", "voce=12", "pilota=medio", "quest=1", "seme=7"],
    "mai_consegnati": ["borgo=1", "voce=0", "pilota=medio", "quest=2", "seme=11"],
    "all_ultimo": ["borgo=1", "voce=1", "pilota=medio", "quest=3", "seme=12"],
    "dieci_case": ["borgo=2", "voce=0", "pilota=medio", "salva=1", "seme=13"],      # il borgo fuori, poi accolto (A2-03b)
    "forte": ["voce=0", "pilota=forte", "seme=8"],
}


# le partite vere degli amici (tests/dati/salvataggi_1_0): si riprendono, si salvano nel formato di oggi e si finiscono
VECCHIE = os.path.join(P.RADICE, "tests", "dati", "salvataggi_1_0")
PARTITE |= {f"vecchia_{n[:-4]}": ["vecchia=1", "borgo=1", "pilota=medio", "seme=9"]
            for n in sorted(os.listdir(VECCHIE)) if n.endswith(".sav")}

# le partite salvate con le ROM di prova del 25 dicembre (l'assaggio dell'atto II e i tre atti, gia' nel formato 5): solo
# con --atto2 e --atto3, che continuano la storia da li'; quelle dei tre atti solo con --atto3
ASSAGGIO = os.path.join(P.RADICE, "tests", "dati", "salvataggi_assaggio")
DALL_ASSAGGIO = {f"assaggio_{n[:-4]}": ["vecchia=1", "borgo=1", "pilota=medio", "seme=10"]
                 for n in sorted(os.listdir(ASSAGGIO)) if n.endswith(".sav")}


def aggiornato(prima, dopo):
    """Perche' il .sav di una partita vecchia, risalvato nei due slot, non e' quello che deve essere; None se lo e'."""
    for slot in range(T.SLOT):
        vecchie, nuove = T.banche(prima, slot), T.banche(dopo, slot)
        k = T.banca_da_caricare(*vecchie)
        for n, r in enumerate(nuove):
            vuota = k is None and r[:4] != T.MAGIC      # lo slot era vuoto: basta una banca
            if not vuota and (not T.banca_valida(r) or T.versione(r) != T.VERSIONE):
                return f"slot {slot + 1} banca {n}: non e' del formato di oggi"
        copia = dopo[2048 + slot * T.RECORD:2048 + (slot + 1) * T.RECORD]
        if k is not None and copia != vecchie[k]:
            return f"slot {slot + 1}: la copia della partita vecchia non e' l'originale"
    return None


def indirizzi(rom):
    """(GameState, Battaglia) dal .map e dall'oggetto della battaglia della ROM dei giocatori."""
    nome = os.path.basename(rom).removeprefix("gubbio_avvio").removesuffix(".gba")
    cartella = os.path.join(P.RADICE, "banco_obj" + nome)
    mappa = open(os.path.join(cartella, f"banco_rom{nome}.map"), encoding="utf-8", errors="replace").read()
    stato = re.search(r"^\s+(0x[0-9a-f]+)\s+gubbio::g_game_state$", mappa, re.M).group(1)
    base = re.search(r"^ \.ewram\s+(0x[0-9a-f]+)\s+0x[0-9a-f]+ scena_battaglia\.o$", mappa, re.M).group(1)
    simboli = subprocess.run(["readelf", "-s", "-W", os.path.join(cartella, "scena_battaglia.o")],
                             capture_output=True, text=True, check=True).stdout
    scarto = re.search(r"([0-9a-f]{8})\s+\d+ OBJECT .*g_scenaE?$", simboli, re.M).group(1)
    return stato, hex(int(base, 16) + int(scarto, 16))


def compila(flag=()):
    os.makedirs(P.CARTELLA, exist_ok=True)
    uscita = os.path.join(P.CARTELLA, "giocatore" + "".join(f[len("-DGUBBIO"):].lower() for f in flag))
    b = os.path.join(P.RADICE, "butano", "butano")
    subprocess.run(["g++", "-std=c++20", "-O2", "-w", "-fpermissive", "-fconstexpr-ops-limit=1073741824",
                    "-DBN_CFG_ASSERT_ENABLED=0", *flag, "-I" + os.path.join(P.RADICE, "include"), f"-I{b}/include",
                    f"-I{b}/hw/include", os.path.join(P.RADICE, "tools", "giocatore.cpp"), "-o", uscita, "-lmgba"],
                   check=True)
    return uscita


def gioca(nome, argomenti, giocatore, rom, dove, foto=None, flag=()):
    t0 = time.perf_counter()
    log = os.path.join(P.LOG, f"partita_{nome}.txt")
    with tempfile.TemporaryDirectory() as tmp:
        if foto:
            cartella = os.path.join(foto, nome)
            os.makedirs(cartella, exist_ok=True)
            argomenti = argomenti + ["foto=" + cartella]
        sav = os.path.join(tmp, "partita.sav")
        vecchia = nome.startswith("vecchia_")
        if vecchia:
            shutil.copy(os.path.join(VECCHIE, nome.removeprefix("vecchia_") + ".sav"), sav)
            prima = open(sav, "rb").read()
        elif nome.startswith("assaggio_"):
            shutil.copy(os.path.join(ASSAGGIO, nome.removeprefix("assaggio_") + ".sav"), sav)
        with open(log, "w", encoding="utf-8") as f:
            r = subprocess.run([giocatore, rom, sav, *dove, *argomenti], stdout=f, stderr=subprocess.STDOUT)
            guasto = aggiornato(prima, open(sav, "rb").read()) if vecchia else None
            if guasto:
                f.write(f"ERRORE {guasto}\n")
    testo = open(log, encoding="utf-8", errors="replace").read()
    esito = re.search(r"ESITO (.*)", testo)
    titoli = "[01]" if "_finita" in nome else "1"      # una partita gia' finita non li rivede
    buona = (r.returncode == 0 and esito is not None and not guasto and
             re.search(rf"finita 1 titoli {titoli} errori 0 guida 0 ", esito.group(1)) is not None)
    quest = next((a[6:] for a in argomenti if a.startswith("quest=")), "0")
    if esito and quest != "0":      # gli incarichi: presi tutti, e consegnati tutti (o nessuno con quest=2)
        n = 5 if "-DGUBBIO_ATTO_III" in flag else 4 if "-DGUBBIO_ATTO_II" in flag else 3
        voluto = f"prese {n} consegnate {0 if quest == '2' else n}"
        if not esito.group(1).endswith(voluto):
            buona = False
            testo += f"ERRORE gli incarichi: aspettavo {voluto}\n"
    return nome, buona, esito.group(1) if esito else "non finita", testo, time.perf_counter() - t0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("nomi", nargs="*")
    a.add_argument("-j", type=int, default=os.cpu_count() or 4)
    a.add_argument("--foto")
    a.add_argument("--altro", nargs="*", default=[], help="argomenti in piu' per il giocatore, per esempio ogni=60 da=80000")
    a.add_argument("--atto2", action="store_true")
    a.add_argument("--atto3", action="store_true")
    o = a.parse_args()
    if o.atto2 or o.atto3:
        PARTITE.update({n: a for n, a in DALL_ASSAGGIO.items() if o.atto3 or "tre_atti" not in n})
    ignote = [n for n in o.nomi if n not in PARTITE]
    if ignote:
        a.error("partite sconosciute: " + ", ".join(ignote))
    manca = P.manca_qualcosa()
    if manca:
        print("[partita] saltate:", manca)
        return 0
    os.makedirs(P.LOG, exist_ok=True)
    flag = ("-DGUBBIO_ATTO_III",) if o.atto3 else ("-DGUBBIO_ATTO_II",) if o.atto2 else ()
    rom = P.rom(0, flag)[0]
    dove = indirizzi(rom)
    giocatore = compila(flag)
    fallite = 0
    with concurrent.futures.ThreadPoolExecutor(o.j) as gruppo:
        lavori = [gruppo.submit(gioca, n, PARTITE[n] + o.altro, giocatore, rom, dove, o.foto, flag) for n in o.nomi or PARTITE]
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
