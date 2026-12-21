"""Il controllo dei filmati del banco (tools/controlla_filmato.py): i neri e gli sfarfallii li trova, una scena
che scorre o uno stacco netto no."""
import importlib.util
import os
import unittest

from PIL import Image

from _stile import RADICE

_spec = importlib.util.spec_from_file_location("controlla_filmato", os.path.join(RADICE, "tools", "controlla_filmato.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def tinta(r, g, b):
    return Image.new("RGB", (24, 11), (r, g, b))


GIORNO, NOTTE, NERO = tinta(120, 160, 200), tinta(20, 30, 70), tinta(0, 0, 0)


class Filmato(unittest.TestCase):

    def test_uno_stacco_netto_e_una_dissolvenza_vanno_bene(self):
        alba = [tinta(k, k, k) for k in range(0, 100, 5)]
        self.assertEqual(F.controlla([NERO, NERO] + alba + [GIORNO] * 5 + [NOTTE] * 5, [0]), [])

    def test_negativa_il_nero_a_uno_stacco(self):
        self.assertEqual(F.controlla([GIORNO] * 20 + [NERO, NERO] + [NOTTE] * 5, [0]), [(20, "quadro nero")])

    def test_negativa_un_fotogramma_sbagliato(self):
        self.assertEqual(F.controlla([GIORNO] * 5 + [NOTTE] + [GIORNO] * 5, [0]), [(5, "sfarfallio di un fotogramma")])


if __name__ == "__main__":
    unittest.main()
