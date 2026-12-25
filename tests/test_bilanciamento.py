"""F8: gli obiettivi del bilanciamento (docs/bilanciamento.md) con tools/bilanciamento.py."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import bilanciamento as B  # noqa: E402
import battaglia_mirror as M  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VECCHIA_ESPERIENZA = [15, 25, 200, 12, 30, 0, 0]  # prima di F8 (i nemici di F10 non c'erano): a Corrado al livello 3


class Bilanciamento(unittest.TestCase):
    def test_livelli_lungo_la_storia(self):
        self.assertEqual(B.livelli_lungo_la_storia(), {0: 1, 1: 3, 3: 4, 4: 5, 2: 5})
        # con le tre quest e tutte le facoltative (le guardie delle fornaci, l'infiltrato): 6, mai 7
        self.assertEqual(B.livelli_lungo_la_storia(con_quest=True)[2], 6)

    def test_negativa_facoltative_troppo_generose(self):
        # se una guardia della fornace desse quanto un Fante (35), con tutto si arriverebbe a Corrado al 7
        xp = B.leggi_tabella("ESPERIENZA_NEMICO")
        xp[5] = 35
        self.assertEqual(B.livelli_lungo_la_storia(xp, con_quest=True)[2], 7)
        self.assertEqual(B.livelli_lungo_la_storia(xp)[2], 5, "senza quest le facoltative non contano")

    def test_negativa_guerrieri_troppo_generosi(self):
        # se i Guerrieri di B-03 dessero 80 ciascuno, senza quest si arriverebbe a Corrado al 6
        xp = B.leggi_tabella("ESPERIENZA_NEMICO")
        xp[5] = 80
        self.assertEqual(B.livelli_lungo_la_storia(xp)[2], 6)

    def test_facoltative_al_livello_piu_basso(self):
        for i, liv in B.LIVELLO_FACOLTATIVI.items():
            for p in ("forte", "medio"):
                v, r = B.misura(i, liv, p, semi=100)
                self.assertGreaterEqual(v, 90, (i, p))
                self.assertTrue(3 <= r <= 6, (i, p, r))

    def test_negativa_vecchia_esperienza(self):
        self.assertEqual(B.livelli_lungo_la_storia(VECCHIA_ESPERIENZA)[2], 3)

    def test_scontri_normali(self):
        for i in (0, 1, 3, 4):
            liv = B.livelli_lungo_la_storia()[i]
            for p in ("forte", "medio"):
                v, r = B.misura(i, liv, p, semi=100, ceri=i in B.DOPO_I_CERI)
                self.assertGreaterEqual(v, 90, (i, p))
                self.assertTrue(3 <= r <= 6, (i, p, r))

    def test_corrado_al_livello_atteso(self):
        """A Corrado si arriva dopo il rito di A1-08: coi Ceri risvegliati (DOPO_I_CERI)."""
        self.assertIn(2, B.DOPO_I_CERI)
        senza = B.misura(2, B.livelli_lungo_la_storia()[2], "medio", ceri=True)[0]
        con = B.misura(2, B.livelli_lungo_la_storia(con_quest=True)[2], "medio", scudo_meno=1, ceri=True)[0]
        self.assertTrue(55 <= senza <= 75, senza)
        self.assertTrue(55 <= con <= 80, con)

    # Il Fervore (D151): nei duelli tutti e tre arrivano alla mossa finale, e conviene usarla.
    def scenari_di_corrado(self):
        return ((B.livelli_lungo_la_storia()[2], 0), (B.livelli_lungo_la_storia(con_quest=True)[2], 1))

    def test_la_mossa_finale_si_paga(self):
        for liv, scudo in self.scenari_di_corrado():
            for e, percento in enumerate(B.pagabile(2, liv, "medio", scudo_meno=scudo, ceri=True)):
                self.assertGreaterEqual(percento, 80, (liv, e))

    def test_si_parte_sempre_sotto_il_costo(self):
        """pagabile() legge i guadagni: se si partisse gia' oltre il costo non lo vedrebbe."""
        for u, e in zip(M.Battaglia(2, 1, ceri=True).eroi, range(M.EROI)):
            self.assertLess(u.fervore, B.costo_finale(e))

    def test_negativa_senza_il_fervore_a_turno(self):
        vecchio = M.FERVORE_A_TURNO
        try:
            M.FERVORE_A_TURNO = 0
            self.assertLess(min(B.pagabile(2, 5, "medio", ceri=True)), 80)
        finally:
            M.FERVORE_A_TURNO = vecchio

    def test_chi_carica_appena_puo(self):
        for liv, scudo in self.scenari_di_corrado():
            v = B.misura(2, liv, "curioso", scudo_meno=scudo, ceri=True)[0]
            self.assertTrue(55 <= v <= 80, (liv, v))

    def test_la_mossa_finale_conviene(self):
        """Chi gioca accorto vince anche senza, ma con la mossa finale lo scontro non si allunga."""
        for liv, scudo in self.scenari_di_corrado():
            con = B.misura(2, liv, "accorto", semi=100, scudo_meno=scudo, ceri=True)
            senza = B.misura(2, liv, "accorto_senza", semi=100, scudo_meno=scudo, ceri=True)
            self.assertGreaterEqual(con[0], senza[0] - 5)
            self.assertLessEqual(con[1], senza[1])

    def test_i_ceri_aiutano_poco(self):
        """I Ceri alzano la percentuale di Corrado al livello atteso, ma di poco (non piu' di 5 punti)."""
        liv = B.livelli_lungo_la_storia()[2]
        senza, con = B.misura(2, liv, "medio")[0], B.misura(2, liv, "medio", ceri=True)[0]
        self.assertTrue(0 < con - senza <= 5, (senza, con))

    def test_negativa_ceri_spenti(self):
        """Con FERVORE_CERI a 0 la manopola non fa niente: la differenza misurata sopra viene dai Ceri."""
        vecchio = B.M.FERVORE_CERI
        liv = B.livelli_lungo_la_storia()[2]
        try:
            B.M.FERVORE_CERI = 0
            con = B.misura(2, liv, "medio", ceri=True)
        finally:
            B.M.FERVORE_CERI = vecchio
        self.assertEqual(con, B.misura(2, liv, "medio"))

    def test_negativa_corrado_troppo_presto(self):
        self.assertLess(B.misura(2, 3, "medio")[0], 55)
        self.assertLess(B.misura(2, 3, "medio", ceri=True)[0], 55, "i Ceri non bastano a battere Corrado al 3")

    def test_corrado_non_si_vince_con_un_solo_comando(self):
        for liv in range(1, 9):
            self.assertEqual(B.misura(2, liv, "debole", semi=50)[0], 0, liv)
            self.assertEqual(B.misura(2, liv, "debole", semi=50, ceri=True)[0], 0, liv)

    def test_lo_scudo_in_meno_aiuta(self):
        liv = B.livelli_lungo_la_storia()[2]
        self.assertGreater(B.misura(2, liv, "medio", scudo_meno=1)[0], B.misura(2, liv, "medio")[0])

    # MNEG: il Venditore delle Logge (include/negozio.h). Con tutte le scorte comprate si arriva a Corrado con la
    # bisaccia piena, e Corrado resta nella fascia di F8.
    def test_corrado_con_la_bisaccia_piena(self):
        senza = B.misura(2, B.livelli_lungo_la_storia()[2], "medio", ceri=True, scorte=B.BISACCIA_PIENA)[0]
        con = B.misura(2, B.livelli_lungo_la_storia(con_quest=True)[2], "medio", scudo_meno=1, ceri=True,
                       scorte=B.BISACCIA_PIENA)[0]
        self.assertTrue(55 <= senza <= 75, senza)
        self.assertTrue(55 <= con <= 80, con)

    # INTB: i doni di Padellino e Valenza, coi forzieri della gola, stanno dentro la bisaccia piena (al massimo
    # che si porta): con tutte le scorte Corrado non cambia, senza negozio i doni aiutano ma restano nella fascia.
    def test_doni_e_forzieri_dentro_la_bisaccia(self):
        import genera_storia as GS
        regalati = {}
        for d in GS.FORZIERI + [d for d in GS.DONI if d["npc"] != "Vecchio eremita"]:     # lui e' dell'Atto II
            regalati[d["oggetto"]] = regalati.get(d["oggetto"], 0) + d["quanti"]
        self.assertEqual(regalati, {"CRESCIA": 3, "BISCOTTI": 5})
        self.assertLessEqual(regalati["CRESCIA"], B.BISACCIA_PIENA[M.CRESCIA])
        self.assertLessEqual(regalati["BISCOTTI"], B.BISACCIA_PIENA[M.BISCOTTI])
        regalo = {M.CRESCIA: regalati["CRESCIA"], M.BISCOTTI: regalati["BISCOTTI"]}
        solo_regali = B.misura(2, B.livelli_lungo_la_storia()[2], "medio", ceri=True, scorte=regalo)[0]
        self.assertTrue(55 <= solo_regali <= 75, solo_regali)

    def test_il_medio_mangia_davvero(self):
        """La prova sopra non e' vuota: col pilota medio le Crescia si mangiano contro Corrado."""
        cura = M.EVENT_KINDS.index("CURA")
        liv = B.livelli_lungo_la_storia()[2]
        mangiate = sum(1 for s in range(1, 51)
                       for ev in B.gioca(2, liv, "medio", s, ceri=True, scorte=B.BISACCIA_PIENA).lista if ev[0] == cura)
        self.assertGreater(mangiate, 25)

    def test_la_cenere_aiuta_ma_il_duello_resta(self):
        """La Crescia sotto la cenere (il premio di Q-SP01) si sente contro Corrado, e chi usa solo Attacco perde lo stesso.
        Negativa: con meta' dei PV invece di un quarto il duello non si perde quasi piu'."""
        liv = B.livelli_lungo_la_storia(con_quest=True)[2]
        senza = B.misura(2, liv, "medio", ceri=True)[0]
        con = B.misura(2, liv, "medio", ceri=True, cenere=1)[0]
        self.assertTrue(senza + 15 <= con <= 95, (senza, con))
        self.assertLessEqual(B.misura(2, liv, "debole", semi=50, ceri=True, cenere=1)[0], 5)

    def test_senza_scorte_niente_cambia(self):
        liv = B.livelli_lungo_la_storia()[2]
        self.assertEqual(B.misura(2, liv, "medio", semi=50, ceri=True),
                         B.misura(2, liv, "medio", semi=50, ceri=True, scorte={}))

    def test_bisaccia_piena_come_il_cxx(self):
        import re
        dati = open(os.path.join(RADICE, "include", "battaglia_dati.h"), encoding="utf-8").read()
        righe = re.findall(r"\{ (true|false), (\d+), (true|false), (\d+), (\d+) \},\s*// (\w+)", dati)
        oggetti = {nome: (int(cura), purifica == "true", int(prio), int(massimo))
                   for _, cura, purifica, prio, massimo, nome in righe}
        for oggetto, nome in ((M.CRESCIA, "Crescia"), (M.BISCOTTI, "Biscotti")):
            self.assertEqual(M.OGGETTI[oggetto], oggetti[nome][:3], nome)
            self.assertEqual(B.BISACCIA_PIENA[oggetto], oggetti[nome][3], nome)


class AttoSecondo(unittest.TestCase):
    """Il primo capo dell'atto II (Valerio di Cagli, due ondate) ai livelli con cui ci si arriva."""

    ARRIVI = ((False, False), (False, True), (True, True))

    def test_i_livelli_di_arrivo(self):
        self.assertEqual([B.livello_da_valerio(*a) for a in self.ARRIVI], [6, 7, 8])

    def test_le_vedette_sono_uno_scontro_normale(self):
        for p in ("forte", "medio"):
            v, r = B.misura(7, 6, p, semi=100, ceri=True)
            self.assertGreaterEqual(v, 90, p)
            self.assertTrue(3 <= r <= 6, (p, r))

    def test_valerio(self):
        for a, (basso, alto) in zip(self.ARRIVI, ((60, 85), (65, 90), (80, 97))):
            liv = B.livello_da_valerio(*a)
            self.assertTrue(basso <= B.misura(B.VALERIO, liv, "medio", ceri=True)[0] <= alto, liv)
            self.assertEqual(B.misura(B.VALERIO, liv, "forte", semi=50, ceri=True)[0], 100, liv)
            self.assertEqual(B.misura(B.VALERIO, liv, "debole", semi=50, ceri=True)[0], 0, liv)

    def test_la_mossa_finale_si_paga_e_conviene(self):
        for a in self.ARRIVI:
            liv = B.livello_da_valerio(*a)
            for e, percento in enumerate(B.pagabile(B.VALERIO, liv, "medio", ceri=True)):
                self.assertGreaterEqual(percento, 80, (liv, e))
            self.assertGreater(B.misura(B.VALERIO, liv, "curioso", ceri=True)[0],
                               B.misura(B.VALERIO, liv, "medio", ceri=True)[0], liv)

    def test_il_passo(self):
        """Il secondo scontro con Corrado: ci si arriva a livello 7 o 8, chi gioca bene vince, chi usa solo Attacco no;
        avvisati (la seconda ondata sola) e' piu' corto."""
        self.assertEqual([B.livello_al_passo(*a) for a in self.ARRIVI], [7, 8, 8])
        for liv in (7, 8):
            for i in (B.PASSO, B.PASSO_CORRADO):
                self.assertTrue(75 <= B.misura(i, liv, "medio", semi=100, ceri=True)[0] <= 97, (i, liv))
                self.assertEqual(B.misura(i, liv, "forte", semi=50, ceri=True)[0], 100, (i, liv))
                self.assertLessEqual(B.misura(i, liv, "debole", semi=50, ceri=True)[0], 5, (i, liv))
            self.assertLess(B.misura(B.PASSO_CORRADO, liv, "medio", semi=100, ceri=True)[1],
                            B.misura(B.PASSO, liv, "medio", semi=100, ceri=True)[1], liv)

    def test_il_riparo_ferma_il_fuoco(self):
        """Al riparo (Scudo Alto, un round si' e uno no) Corrado non prende fuoco; negativa: scoperto si'."""
        for guardia, atteso in ((1, 0), (0, 1)):
            b = M.Battaglia(B.PASSO_CORRADO, 1)
            n = b.nemici[0]
            n.guardia, n.ustione_cariche = guardia, 0
            b.esegui((False, M.ANTONIO, (M.T_ABILITA, M.FUOCO, 0, 0), 0))
            self.assertEqual(int(n.ustione_cariche > 0), atteso, guardia)

    def test_negativa_valerio_senza_la_prima_ondata(self):
        vecchio = M.INCONTRO[8], M.ONDATE[8]
        con = B.misura(B.VALERIO, 6, "medio", ceri=True)[1]
        try:
            M.INCONTRO[8], M.ONDATE[8] = [7], []
            self.assertLess(B.misura(B.VALERIO, 6, "medio", ceri=True)[1], con)
        finally:
            M.INCONTRO[8], M.ONDATE[8] = vecchio


class AttoTerzo(unittest.TestCase):
    """L'atto III, sui tre percorsi: chi gioca bene vince sempre, chi usa le abilita' senza calcolo quasi sempre, il Grifo
    chiede di piu'; chi usa solo Attacco non passa."""

    def test_i_livelli(self):
        self.assertEqual([B.livelli_atto_terzo(p)[1] for p in ("corto", "lungo", "tutto")], [9, 10, 11])
        self.assertEqual([B.livelli_atto_terzo(p)[0][-1] for p in ("corto", "lungo", "tutto")],
                         [(B.GRIFO, 9), (B.GRIFO, 9), (B.GRIFO, 11)])

    def test_ogni_scontro_si_vince(self):
        for percorso in B.PERCORSI_ATTO_III:
            for i, liv in dict(B.livelli_atto_terzo(percorso)[0]).items():
                self.assertEqual(B.misura(i, liv, "forte", semi=40, ceri=True)[0], 100, (percorso, i))
                self.assertGreaterEqual(B.misura(i, liv, "medio", semi=100, ceri=True)[0], 55 if i == B.GRIFO else 70, (percorso, i))

    def test_solo_attacco_non_basta(self):
        for i in (B.TORRE, B.GEMELLI, B.GRIFO):
            self.assertEqual(B.misura(i, 9, "debole", semi=40, ceri=True)[0], 0, i)

    def test_le_misure_brevi_sono_piu_corte(self):
        for lunga, breve in ((B.TORRE, B.TORRE_BREVE), (B.PORTA, B.PORTA_BREVE)):
            self.assertLess(B.misura(breve, 9, "medio", semi=100, ceri=True)[1], B.misura(lunga, 9, "medio", semi=100, ceri=True)[1])

    def test_insieme_conviene(self):
        """Le tre mosse finali nello stesso round: chi segue il consiglio finisce prima di chi le spende appena puo'."""
        self.assertLess(B.misura(B.GRIFO, 9, "insieme", semi=60, ceri=True)[1], B.misura(B.GRIFO, 9, "curioso", semi=60, ceri=True)[1])


if __name__ == "__main__":
    unittest.main()
