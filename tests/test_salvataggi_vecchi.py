"""Le partite degli amici continuano con ogni ROM nuova (D139).

tests/dati/salvataggi_1_0 ha i .sav veri scritti dalla ROM 1.0 mandata agli amici (SHA-256 in atteso.json), a sette
punti della storia, l'ultimo finito, e tre partite finite con scelte diverse. atteso.json dice, coi nomi, che cosa vuol dire ogni bit: se una scena, una
bandiera, una cutscene o un'area cambia posto, i nomi non tornano. Le cose nuove si aggiungono solo in coda.

`python3 tests/test_salvataggi_vecchi.py --scrivi` rifa' atteso.json: solo per aggiungere .sav, mai per far tornare
una prova rossa.
"""
import glob
import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import genera_storia as GS  # noqa: E402
import test_save_system as T  # noqa: E402
from _stile import RADICE  # noqa: E402

CARTELLA = os.path.join(RADICE, "tests", "dati", "salvataggi_1_0")
ATTESO = os.path.join(CARTELLA, "atteso.json")
# Le partite salvate con le ROM di prova del 25 dicembre 2026, date solo a Cioti: tre alla fine dell'assaggio
# dell'atto II e tre dei tre atti (le partenze preparate, a meta' dell'atto III, a gioco finito): anche quelle
# continuano. Li' la storia finiva dopo A2-05, e le scene, le bandiere e le aree venute dopo sono in coda.
ASSAGGIO = os.path.join(RADICE, "tests", "dati", "salvataggi_assaggio")
ATTESO_ASSAGGIO = os.path.join(ASSAGGIO, "atteso.json")
# Le partite salvate con la 2.0 pubblicata (SHA-256 in atteso.json): a meta', nell'atto III e a gioco finito.
DUE_ZERO = os.path.join(RADICE, "tests", "dati", "salvataggi_2_0")
ATTESO_DUE_ZERO = os.path.join(DUE_ZERO, "atteso.json")
ROM_2_0 = "94b280fc5756cfc6629e8f9bce1acd8aa4f0bd4062c47d008b5f7fc1817fb056"
ROM_1_0 = "49e8e742767b54cc1e03c4ab77af5b73ca41b75c046b53c15732d0fff3b130aa"


def leggi(nome):
    with open(os.path.join(RADICE, "include", nome), encoding="utf-8") as f:
        return f.read()


def elenco(nome, tipo):
    corpo = re.search(r"enum class " + tipo + r" : uint8_t\n\{(.*?)\};", leggi(nome), re.S).group(1)
    return re.findall(r"^\s+([A-Z_0-9]+)\b", corpo, re.M)


def accesi(byte, nomi, primo=0):
    return [nomi[primo + i] for i in range(len(byte) * 8) if byte[i // 8] >> (i % 8) & 1]


def racconta(stato):
    aree = elenco("mondo.h", "AreaId")
    scene = [s["codice"] for s in GS.leggi_copione()[0]]
    cutscene = re.findall(r'^    \{ "(\w+)", \d+, \d+, \d+ \}', leggi("regia.h").split("CUTSCENE_DATI[CUTSCENE]")[1], re.M)
    return {"area": aree[stato[18]], "bandiere": accesi(stato[34:42], GS.TUTTE),
            "scene": accesi(stato[42:46] + stato[T.OFF_SCENE_CODA:T.OFF_AREE_CODA], scene),
            "cutscene": accesi(stato[46:48] + stato[T.OFF_CUTSCENE_CODA:T.OFF_AIUTI_VISTI], cutscene),
            "quest": accesi(stato[48:56], GS.TUTTE, 64),
            "aree_viste": accesi(stato[60:63] + stato[T.OFF_AREE_CODA:T.OFF_CUTSCENE_CODA], aree), "livelli": list(stato[19:22])}


def tutti(cartella=CARTELLA):
    fuori = {}
    for p in sorted(glob.glob(os.path.join(cartella, "*.sav"))):
        with open(p, "rb") as f:
            dati = f.read()
        for slot in range(T.SLOT):
            b = T.banche(dati, slot)
            k = T.banca_da_caricare(*b)
            if k is not None:
                fuori[f"{os.path.basename(p)} slot {slot + 1}"] = racconta(T.estrai(b[k]))
    return fuori


class TestSalvataggiVecchi(unittest.TestCase):
    def test_gli_indici_non_si_spostano(self):
        with open(ATTESO, encoding="utf-8") as f:
            atteso = json.load(f)
        self.assertEqual(atteso["rom"], ROM_1_0)
        self.assertEqual(len(atteso["partite"]), 19)
        self.assertEqual(tutti(), atteso["partite"])

    def test_anche_l_assaggio_dell_atto_ii(self):
        with open(ATTESO_ASSAGGIO, encoding="utf-8") as f:
            self.assertEqual(tutti(ASSAGGIO), json.load(f)["partite"])

    def test_anche_la_2_0(self):
        with open(ATTESO_DUE_ZERO, encoding="utf-8") as f:
            atteso = json.load(f)
        self.assertEqual(atteso["rom"], ROM_2_0)
        self.assertGreaterEqual(len(atteso["partite"]), 3)
        self.assertEqual(tutti(DUE_ZERO), atteso["partite"])

    def test_negativa(self):
        """Una bandiera infilata in mezzo si vede."""
        vere = GS.TUTTE
        try:
            GS.TUTTE = vere[:3] + ["INTRUSA"] + vere[3:]
            storti = tutti()
        finally:
            GS.TUTTE = vere
        self.assertNotEqual(storti, tutti())


if __name__ == "__main__":
    if "--scrivi" in sys.argv:
        with open(ATTESO, "w", encoding="utf-8") as f:
            json.dump({"rom": ROM_1_0, "partite": tutti()}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        with open(ATTESO_ASSAGGIO, "w", encoding="utf-8") as f:
            json.dump({"partite": tutti(ASSAGGIO)}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        with open(ATTESO_DUE_ZERO, "w", encoding="utf-8") as f:
            json.dump({"rom": ROM_2_0, "partite": tutti(DUE_ZERO)}, f, indent=1, ensure_ascii=False)
            f.write("\n")
    else:
        unittest.main()
