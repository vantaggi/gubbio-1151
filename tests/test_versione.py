"""Il numero di versione sul titolo del gioco e quello della pagina da cui lo si scarica sono lo stesso (D139)."""
import os
import re
import unittest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def leggi(*parti):
    with open(os.path.join(RADICE, *parti), encoding="utf-8") as f:
        return f.read()


class TestVersione(unittest.TestCase):
    def test_gioco_e_pagina_uguali(self):
        gioco = re.findall(r"^TITOLO_VERSIONE\s*\|\s*HUD\s*\|\s*Versione (\d+\.\d+)$", leggi("testi", "partita.testi"), re.M)
        pagina = re.findall(r"Versione (\d+\.\d+)", leggi("pagina", "index.html"))
        self.assertEqual(len(gioco), 1)
        self.assertEqual(gioco, pagina)


if __name__ == "__main__":
    unittest.main()
