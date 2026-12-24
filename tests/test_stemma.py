"""Lo stemma di Mad Town Games: allineato al generatore, sprite 64x64, a posto sul nero dell'accensione."""
import os
import sys
import unittest

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(RADICE, "tools"), os.path.join(RADICE, "stile")]
import genera_bmp as B  # noqa: E402
import genera_stemma as G  # noqa: E402


def sul_bordo(t):
    """I colori dei pixel dello stemma che toccano il trasparente."""
    def opaco(x, y):
        return 0 <= y < len(t) and 0 <= x < len(t[0]) and t[y][x] is not None
    return {t[y][x] for y in range(len(t)) for x in range(len(t[0])) if opaco(x, y)
            and not all(opaco(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


class Stemma(unittest.TestCase):
    def test_file_allineati(self):
        for nome, dati in G.file_gioco().items():
            with open(nome, "rb") as f:
                self.assertEqual(f.read().replace(b"\r\n", b"\n"), dati.replace(b"\r\n", b"\n"), nome)

    def test_sprite_64_con_tre_colori(self):
        w, h, _, palette = B.leggi_bmp_4bpp(G.file_gioco()[G.BASE + ".bmp"])
        self.assertEqual((w, h), (64, 64))
        self.assertEqual(set(palette[1:4]), {G.BIANCO, G.ROSSO, G.INCHIOSTRO})

    def test_stacca_dal_nero(self):
        t = G.stemma()
        self.assertEqual(sul_bordo(t), {G.BIANCO, G.ROSSO})
        t[0][0] = G.INCHIOSTRO       # prova negativa: un pixel scuro sul nero si vede
        self.assertNotEqual(sul_bordo(t), {G.BIANCO, G.ROSSO})


if __name__ == "__main__":
    unittest.main()
