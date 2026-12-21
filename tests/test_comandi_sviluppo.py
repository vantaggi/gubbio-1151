"""D113: nella ROM per chi gioca non ci sono i comandi di sviluppo.

In src/main.cpp ogni tasto tenuto all'avvio e il pannello di debug passano dalla costante SVILUPPO, vera
solo nelle ROM di prova (GUBBIO_AVVIO diverso da 0) o con -DGUBBIO_SVILUPPO.
"""

import re
import unittest
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
COMANDO = re.compile(r"keypad::(?:l|r|select)_held\(\)|debug\.aggiorna\(\)")


def comandi_aperti(testo):
    """Le righe che leggono un comando di sviluppo senza passare da SVILUPPO (A+B+Start+Select e' il riavvio
    di ogni gioco per GBA, non un comando di sviluppo)."""
    return [riga.strip() for riga in testo.splitlines()
            if COMANDO.search(riga) and "a_held()" not in riga and "SVILUPPO &&" not in riga]


class ComandiDiSviluppo(unittest.TestCase):
    def setUp(self):
        self.main = (RADICE / "src" / "main.cpp").read_text(encoding="utf-8")

    def test_tutti_dietro_la_costante(self):
        self.assertTrue(COMANDO.search(self.main), "main.cpp non legge piu' i comandi: test da rivedere")
        self.assertEqual(comandi_aperti(self.main), [])

    def test_la_costante_e_falsa_nel_gioco_vero(self):
        self.assertIn("constexpr bool SVILUPPO = GUBBIO_AVVIO != 0;", self.main)

    def test_negativa_un_comando_aperto_si_vede(self):
        rotto = self.main.replace("SVILUPPO && debug.aggiorna()", "debug.aggiorna()")
        self.assertEqual(len(comandi_aperti(rotto)), 1)


if __name__ == "__main__":
    unittest.main()
