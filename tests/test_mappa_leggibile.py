"""Guardando lo schermo si capisce dove si puo' andare e dove no (Cioti, 23 dic 2026): le regole uscite dai giri di
controllo con chi vedeva la mappa per la prima volta, scritte come prove. E il segnavia, la freccia d'oro della
storia (include/segnavia.h): i suoi limiti reggono in tutte le aree.
"""
import os
import re
import sys
import unittest
from collections import deque

from _stile import RADICE

sys.path.insert(0, os.path.join(RADICE, "tools"))
import genera_mondo as G  # noqa: E402
import pittore_citta as PC  # noqa: E402
import pittore_monumenti as PM  # noqa: E402

VICINI = ((1, 0), (-1, 0), (0, 1), (0, -1))


def aree():
    if not aree.fatte:
        mondo = G.mondo_del_repo()
        for nome, testo in G.sorgenti_del_repo():
            a = G.leggi_area(nome, testo)
            G.prepara_area(a, mondo)
            aree.fatte[a["id"]] = a
    return aree.fatte


aree.fatte = {}


def libera(a, x, y):
    return 0 <= x < a["larghezza"] and 0 <= y < a["altezza"] and not G.solida(a["griglia"][y][x])


def prati_senza_siepe(a):
    """Le celle di prato chiuso che toccano, anche d'angolo, una cella dove si cammina."""
    return [(x, y) for y, r in enumerate(a["griglia"]) for x, c in enumerate(r) if c == "D" and any(
        libera(a, x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1))]


class Porte(unittest.TestCase):

    def test_sotto_la_porta_continua_la_strada(self):
        # dove non si vede la faccia di dentro: fra le due torri si vede il suolo per tutta la profondita', mai nero
        for lato, w, h, passaggio in (("basso", 14, 5, (4, 9)), ("destra", 5, 12, (4, 8)), ("sinistra", 5, 12, (4, 8))):
            t = PM.porta_passante(w, h, lato, passaggio)
            a0, a1 = passaggio[0] * 8, passaggio[1] * 8 + 8
            for y in range(h * 8):
                for x in range(w * 8):
                    if lato != "basso" and x in (4, w * 8 - 5):
                        soglia = t.px[y][x] == PM.PIETRA_CHIARA
                        self.assertEqual(soglia or not a0 <= y < a1, True, (lato, x, y))
                    elif a0 <= (x if lato == "basso" else y) < a1:
                        base = PC.colore_suolo("strada", x, y)
                        self.assertIn(t.px[y][x], (base, PC.scuro(base, 1)), (lato, x, y))
            self.assertEqual(t.elementi["spalle"], 2)

    def test_il_suolo_e_quello_della_strada_che_arriva(self):
        t = PM.porta_passante(14, 5, "basso", (4, 9), "breccia", (3, 7))
        self.assertEqual(t.px[2][40], PC.colore_breccia(3 * 8 + 40, 7 * 8 + 2))

    def test_portone_chiuso_coi_battenti(self):
        t = PM.Tela(4, 5)
        PM.portale_in_scala(t, 16, 40, 0)
        colonna = [t.px[y][16] for y in range(20, 38)]
        self.assertEqual(set(colonna[:7] + colonna[9:]), {PM.CONTORNO})     # la fessura fra i battenti
        self.assertEqual(colonna[7:9], [PM.LEGNO] * 2)              # la stanga di traverso
        assi = [t.px[y][x] for y in range(16, 38) for x in range(10, 22)]
        self.assertGreater(assi.count(PM.LEGNO), len(assi) // 3)    # le assi, non un vano liscio


class Scale(unittest.TestCase):

    def test_i_gradini_stanno_di_traverso_a_chi_passa(self):
        passa = lambda g: lambda x, y: not G.solida(g[y][x])  # noqa: E731
        lungo = ["#####", ",SSS,", ",SSS,", "#####"]
        self.assertTrue(PC.di_traverso(lungo, 2, 1, "S", passa(lungo)))
        in_su = ["#,,#", "#SS#", "#SS#", "#,,#"]
        self.assertFalse(PC.di_traverso(in_su, 1, 1, "S", passa(in_su)))
        # la rampa che gira: si scende dalla strada e si esce di lato
        gira = [",,,,", "ASS#", "ASS#", "####"]
        self.assertTrue(PC.di_traverso(gira, 1, 2, "S", passa(gira), G.VARCHI))
        self.assertFalse(PC.di_traverso(gira, 1, 2, "S", passa(gira)))


class Prati(unittest.TestCase):

    def test_la_siepe_chiude_ogni_prato_dove_non_si_va(self):
        for a in aree().values():
            self.assertEqual(prati_senza_siepe(a), [], a["id"])

    def test_negativa_un_angolo_aperto(self):
        a = {"griglia": ["YY#", "DDY", "DDZ"], "larghezza": 3, "altezza": 3}
        self.assertEqual(prati_senza_siepe(a), [(1, 1), (1, 2)])
        G.chiudi_aiuole(a)
        self.assertEqual(prati_senza_siepe(a), [])

    def test_l_aiuola_non_sembra_prato(self):
        def scuri(colore):
            return sum(colore(x, y)[1] <= 1 for y in range(16) for x in range(16)) / 256
        q = PC.Quadro(2, 2)
        for y in range(2):
            for x in range(2):
                PC.dipingi_aiuola(q, x, y)
        self.assertGreater(scuri(lambda x, y: q.px[y][x]), scuri(lambda x, y: PC.colore_verde("prato", x, y)) + 0.25)

    def test_le_uscite_della_gola_hanno_il_cordolo(self):
        for nome in sorted(G.AREE_GOLA):
            g = aree()[nome]["griglia"]
            for y, r in enumerate(g):
                for x, c in enumerate(r):
                    if c in G.VARCHI and c != "I":
                        dentro = [xx for xx in (x - 1, x + 1) if 0 <= xx < len(r) and r[xx] != c]
                        nome_tile = G.TILE_FONDALI[G.tile_per_cella(g, x, y, "gola")][0]
                        self.assertEqual(nome_tile.startswith("GHIAIA_SOGLIA"), bool(dentro), (nome, x, y, nome_tile))

    def test_i_sentieri_arrivano(self):
        con_sentiero = [a for a in aree().values() if a.get("sentieri")]
        self.assertGreaterEqual(len(con_sentiero), 2)
        for a in con_sentiero:
            self.assertNotIn("sentieri_mancati", a, a["id"])

    def test_negativa_un_sentiero_che_non_arriva(self):
        a = {"griglia": ["A#B"], "larghezza": 3, "altezza": 1, "sentieri": [("A", "B"), ("A", "E")], "file": "x"}
        G.traccia_sentieri(a)
        self.assertEqual(a["sentieri_mancati"], [("A", "B"), ("A", "E")])


class Toni(unittest.TestCase):

    def test_facciate_piu_chiare_della_strada(self):
        media = lambda nome: sum(PC.colore_suolo(nome, x, y)[1] for y in range(64) for x in range(64)) / 4096  # noqa: E731
        for suolo in ("strada", "suolo", "lastrico"):
            self.assertGreater(media(PM.MURO_MEDIO), media(suolo) + 0.3, suolo)

    def test_sotto_l_arco_della_gola_si_vede_la_via(self):
        for tile in (G.tile_arco_gola, G.tile_arco_gola_s, G.tile_arco_gola_d):
            self.assertLessEqual({tile(x, y) for y in range(8) for x in range(8)}, {2, 3, 4})

    def test_la_parete_della_chiesa_e_piu_scura_del_pavimento(self):
        media = lambda f: sum(f(x, y) for y in range(8) for x in range(8)) / 64  # noqa: E731
        self.assertLess(media(G.tile_muro_interno) + 0.8, media(G.tile_lastrico))
        self.assertGreater(media(G.tile_corso), media(G.tile_muro_interno) + 0.5)


class Segnavia(unittest.TestCase):
    """I numeri di src/segnavia.cpp valgono per ogni area e ogni meta."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(RADICE, "src", "segnavia.cpp"), encoding="utf-8") as f:
            cls.cpp = f.read()

    def numero(self, nome):
        return eval(re.search(rf"constexpr int {nome} = ([0-9 *]+);", self.cpp).group(1))

    def test_la_freccia_non_resta_sempre(self):
        # D135: si vede per qualche secondo, torna da fermi e sparisce ripartendo
        self.assertLessEqual(self.numero("SI_VEDE"), 240)
        self.assertLessEqual(self.numero("DA_FERMO"), 120)
        self.assertLessEqual(self.numero("DOPO_IL_PASSO"), 60)
        self.assertIn("bool si_vede = _acceso && _mostra > 0;", self.cpp)

    def test_ogni_area_entra_nella_tabella(self):
        for a in aree().values():
            self.assertLessEqual(a["larghezza"] * a["altezza"], self.numero("CELLE_MAX"), a["id"])

    def test_dal_bordo_non_si_esce(self):
        # la ricerca passa da una cella a quella prima e dopo nella riga: sul bordo non ci dev'essere niente di libero
        for a in aree().values():
            g, w, h = a["griglia"], a["larghezza"], a["altezza"]
            for y in range(h):
                for x in (0, w - 1):
                    self.assertTrue(G.solida(g[y][x]) or g[y][x] in G.VARCHI, (a["id"], x, y))

    def test_l_onda_sta_nella_coda_e_arriva_ovunque(self):
        coda_max = self.numero("CODA")
        self.assertEqual(coda_max & (coda_max - 1), 0)
        for a in aree().values():
            g, w, h = a["griglia"], a["larghezza"], a["altezza"]
            mete = {c for r in g for c in r if c in G.VARCHI} | {c for c in "gJ" if a["id"].startswith("gola") and any(c in r for r in g)}
            for meta in sorted(mete):
                coda = deque((x, y) for y in range(h) for x in range(w) if g[y][x] == meta)
                viste, largo = set(coda), len(coda)
                while coda:
                    x, y = coda.popleft()
                    for i, j in VICINI:
                        c = (x + i, y + j)
                        if c not in viste and libera(a, *c) and g[c[1]][c[0]] not in G.VARCHI:
                            viste.add(c)
                            coda.append(c)
                    largo = max(largo, len(coda))
                self.assertLessEqual(largo, coda_max, (a["id"], meta))
                if meta in G.VARCHI:
                    for s, posto in a["spawn"].items():
                        self.assertIn(tuple(posto), viste, (a["id"], meta, s))


if __name__ == "__main__":
    unittest.main()
