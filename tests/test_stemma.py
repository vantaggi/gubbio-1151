"""Lo stemma di Mad Town Games: allineato al generatore, 16 colori della Guida, doppio contorno, pagina web."""
import os
import sys
import unittest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(RADICE, "tools"), os.path.join(RADICE, "stile")]
import genera_bmp as B  # noqa: E402
import genera_stemma as G  # noqa: E402


def sul_bordo(t):
    """I colori dei pixel dello stemma che toccano il trasparente."""
    return {c for (x, y), c in t.px.items()
            if any((x + a, y + b) not in t.px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


class Stemma(unittest.TestCase):
    def test_file_allineati(self):
        for nome, dati in G.file_gioco().items():
            with open(nome, "rb") as f:
                self.assertEqual(f.read().replace(b"\r\n", b"\n"), dati.replace(b"\r\n", b"\n"), nome)

    def test_sprite_64_a_16_colori(self):
        for proposta in G.PROPOSTE.values():
            indici, palette = B.indicizza(G.colori(proposta()))
            self.assertEqual((len(indici), len(indici[0])), (64, 64))
            self.assertLessEqual(len(palette), 16)

    def test_stacca_dal_nero(self):
        t = G.PROPOSTE[G.SCELTA]()
        self.assertEqual(sul_bordo(t), {"n4"})
        t.bordo("n0")       # prova negativa: un contorno nero sul nero si vede
        self.assertNotEqual(sul_bordo(t), {"n4"})


if __name__ == "__main__":
    unittest.main()
