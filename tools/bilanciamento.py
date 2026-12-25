#!/usr/bin/env python3
"""Il bilanciamento della v1 (F8): gioca gli scontri del mirror (tools/battaglia_mirror.py) ai livelli
che i Santi hanno davvero in quel punto della storia, con questi piloti:

- forte: il pilota del mirror (quasi ottimo);
- medio: un giocatore plausibile, sceglie a caso fra le mosse sensate (stesso caso per ogni seme);
- debole: solo l'Attacco, sempre;
- curioso: come il medio, ma carica la mossa finale appena la puo' pagare;
- accorto e accorto_senza: un gioco ordinato (il Bastione, il fuoco su chi non brucia), con e senza la mossa finale.

Per ogni Santo si conta anche in quante partite, almeno una volta, ha avuto il Fervore per la mossa finale (pagabile).

L'esperienza e la crescita si leggono da include/progressione.h, cosi' i numeri non si sdoppiano.
I risultati vanno in docs/bilanciamento.md; tests/test_bilanciamento.py controlla gli obiettivi.

    python tools/bilanciamento.py      # stampa la tabella
"""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import battaglia_mirror as M  # noqa: E402

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRESSIONE = os.path.join(RADICE, "include", "progressione.h")
ORDINE_STORIA = [0, 1, 3, 4, 2]       # Pattuglia, Imboscata, Spettri, Guerrieri di B-03, Corrado (indici di INCONTRO)
QUEST = 3
# Le battaglie facoltative (F10): le tre guardie delle fornaci di Q-SM01 e l'infiltrato di Q-SP01. Con le quest
# si contano tutte, e all'inizio: il caso peggiore per il livello con cui si arriva agli scontri della storia.
FACOLTATIVI = [5, 5, 5, 6]
# Il livello piu' basso con cui si puo' affrontare una facoltativa: le fornaci si raggiungono dall'ultimatum
# (livello 1), l'infiltrato dal digiuno, dopo la Pattuglia (livello 3).
LIVELLO_FACOLTATIVI = {5: 1, 6: 3}
# Gli scontri della storia dopo il rito di A1-08 (CERI_RISVEGLIATI accesa a fine scena): si combattono coi Ceri,
# il Fervore iniziale piu' alto (FERVORE_CERI del mirror). Gli Spettri, dentro A1-08, ancora senza.
DOPO_I_CERI = (4, 2, *range(7, 20))
# L'atto II: le due vedette di Cagli (7) si possono schivare, Valerio (8) no.
VEDETTE, VALERIO = [7, 7], 8
# La pattuglia di notte nel borgo (A2-03b): facoltativa, prima delle vedette. La si conta in chi fa tutto.
BORGO = 19
# Il secondo scontro con Corrado, al passo (A2-10): due ondate (9), o la seconda sola se i tre sono stati avvisati (10).
PASSO, PASSO_CORRADO = 9, 10
# L'atto III: la torre e la porta in due misure (le decidono le scelte e le quest), i Gemelli, le sentinelle e i carri del
# campo (si schivano), il Grifo. I percorsi: tutto corto, tutto lungo, tutto fatto.
TORRE, TORRE_BREVE, GEMELLI, PORTA, PORTA_BREVE, CAMPO, CARRI, GRIFO = range(11, 19)
PERCORSI_ATTO_III = {"corto": (False, [TORRE_BREVE, GEMELLI, PORTA_BREVE, GRIFO]),
                     "lungo": (False, [TORRE, GEMELLI, PORTA, GRIFO]),
                     "tutto": (True, [TORRE, GEMELLI, PORTA, CAMPO, CAMPO, CARRI, GRIFO])}


def leggi_tabella(nome, testo=None):
    testo = testo or open(PROGRESSIONE, encoding="utf-8").read()
    m = re.search(nome + r"\[[^\]]*\]\s*=\s*\{([^}]*)\}", testo)
    return [int(x) for x in m.group(1).split(",")]


def leggi_costante(nome, testo=None):
    testo = testo or open(PROGRESSIONE, encoding="utf-8").read()
    return int(re.search(r"inline constexpr int " + nome + r"\s*=\s*(\d+);", testo).group(1))


ESPERIENZA_QUEST = leggi_costante("ESPERIENZA_QUEST")     # ricompensa di ogni quest (docs/bilanciamento.md)


def livello(esperienza, soglie):
    return sum(1 for s in soglie if esperienza >= s)


def livelli_lungo_la_storia(esperienza_nemico=None, con_quest=False):
    """{incontro: livello con cui lo si affronta} seguendo l'ordine della storia."""
    xp_nemico = esperienza_nemico or leggi_tabella("ESPERIENZA_NEMICO")
    soglie = leggi_tabella("ESPERIENZA_PER_LIVELLO")
    xp, livelli = (ESPERIENZA_QUEST * QUEST if con_quest else 0), {}
    if con_quest:
        xp += sum(xp_nemico[n] for i in FACOLTATIVI for n in M.INCONTRO[i])
    for i in ORDINE_STORIA:
        livelli[i] = livello(xp, soglie)
        xp += sum(xp_nemico[n] for n in M.INCONTRO[i])
    return livelli


def livello_da_valerio(con_quest=False, vedette=True):
    """Il livello con cui si arriva a Valerio di Cagli: tutto l'atto I, poi le vedette battute o schivate."""
    xp_nemico = leggi_tabella("ESPERIENZA_NEMICO")
    incontri = ORDINE_STORIA + (FACOLTATIVI if con_quest else []) + (VEDETTE if vedette else [])
    xp = sum(xp_nemico[n] for i in incontri for n in M.INCONTRO[i]) + (ESPERIENZA_QUEST * QUEST if con_quest else 0)
    return livello(xp, leggi_tabella("ESPERIENZA_PER_LIVELLO"))


def livello_al_passo(con_quest=False, vedette=True):
    """Il livello con cui si arriva al passo della Scheggia: come da Valerio, piu' lui e i suoi (le due ondate)."""
    xp_nemico = leggi_tabella("ESPERIENZA_NEMICO")
    incontri = ORDINE_STORIA + (FACOLTATIVI if con_quest else []) + (VEDETTE if vedette else []) + [VALERIO]
    nemici = [n for i in incontri for ondata in [M.INCONTRO[i]] + list(M.ONDATE.get(i, [])) for n in ondata]
    xp = sum(xp_nemico[n] for n in nemici) + (ESPERIENZA_QUEST * QUEST if con_quest else 0)
    return livello(xp, leggi_tabella("ESPERIENZA_PER_LIVELLO"))


def livelli_atto_terzo(percorso):
    """[(incontro, livello con cui ci si arriva)] lungo l'atto III, e il livello alla fine."""
    tutto, scontri = PERCORSI_ATTO_III[percorso]
    xp_nemico, soglie = leggi_tabella("ESPERIENZA_NEMICO"), leggi_tabella("ESPERIENZA_PER_LIVELLO")

    def vale(i):
        return sum(xp_nemico[n] for ondata in [M.INCONTRO[i]] + list(M.ONDATE.get(i, [])) for n in ondata)
    prima = ORDINE_STORIA + (FACOLTATIVI + VEDETTE + [BORGO] if tutto else []) + [VALERIO, PASSO_CORRADO if percorso == "corto" else PASSO]
    xp = sum(vale(i) for i in prima) + (ESPERIENZA_QUEST * QUEST if tutto else 0)
    livelli = []
    for i in scontri:
        livelli.append((i, livello(xp, soglie)))
        xp += vale(i)
    return livelli, livello(xp, soglie)


# La bisaccia piena del Venditore (MNEG, include/negozio.h): con tutte le scorte comprate si arriva a Corrado col
# massimo che si porta (battaglia_dati.h, OGGETTI[].massimo), cinque Crescia e cinque Biscotti.
BISACCIA_PIENA = {M.CRESCIA: 5, M.BISCOTTI: 5}


class Medio(M.Battaglia):
    """Un giocatore plausibile: usa le abilita' ma senza calcolo. Con 'scorte' ({OggettoId: quanti}) mangia anche:
    una Crescia a chi e' sotto un terzo dei PV, un Biscotto a chi brucia forte; un viveri per round."""

    scorte = None

    def _viveri(self, e):
        if not self.scorte or self._mangiato:
            return None
        f = self.piu_ferito()
        if (self.scorte.get(M.CRESCIA, 0) > 0 and f >= 0 and
                M.idiv(self.eroi[f].pv * 100, self.eroi[f].pv_max) < 33 and self.rng.random() < 0.7):
            return (M.CRESCIA, f)
        ustionato = [k for k, u in enumerate(self.eroi) if u.vivo() and u.ustione_cariche >= 2]
        if self.scorte.get(M.BISCOTTI, 0) > 0 and ustionato and self.rng.random() < 0.5:
            return (M.BISCOTTI, ustionato[0])
        return None

    def pilota(self):
        rng = self.rng
        self._mangiato = False
        for e, eroe in enumerate(self.eroi):
            if not eroe.vivo():
                self.comandi[e] = (M.T_ABILITA, M.ATTACCO, -1, 0)
                continue
            viveri = self._viveri(e)
            if viveri:
                self.scorte[viveri[0]] -= 1
                self._mangiato = True
                self.comandi[e] = (M.T_OGGETTO, viveri[0], viveri[1], 0)
                continue
            t = rng.choice([n for n, u in enumerate(self.nemici) if u.vivo()])
            firma = M.ABILITA_FIRMA[e]
            costo = M.ABILITA[firma][3]
            if eroe.carica:
                self.comandi[e] = (M.T_SUPREMA, firma, t, M.BOOST_SUPREMA)
                continue
            if e == M.UBALDO:
                f = self.piu_ferito()
                if (f >= 0 and eroe.fervore >= M.ABILITA[M.MURO_DELLA_FEDE][3] and
                        M.idiv(self.eroi[f].pv * 100, self.eroi[f].pv_max) < 50 and rng.random() < 0.6):
                    self.comandi[e] = (M.T_ABILITA, M.MURO_DELLA_FEDE, -1, 0)
                    continue
            opz = [(M.T_ABILITA, M.ATTACCO, t, 0)]
            if eroe.fervore >= costo:
                opz += [(M.T_ABILITA, firma, t, 0)] * 2
            if e == M.GIORGIO and eroe.fervore >= M.ABILITA[M.BASTIONE_AZZURRO][3] and rng.random() < 0.25:
                opz.append((M.T_ABILITA, M.BASTIONE_AZZURRO, -1, 0))
            if eroe.fervore >= costo + M.BOOST_COSTO[M.BOOST_SUPREMA] and rng.random() < 0.3:
                opz.append((M.T_CARICA, firma, -1, 0))
            self.comandi[e] = rng.choice(opz)


def costo_finale(e):
    return M.ABILITA[M.ABILITA_FIRMA[e]][3] + M.BOOST_COSTO[M.BOOST_SUPREMA]


class Curioso(Medio):
    def pilota(self):
        super().pilota()
        for e, eroe in enumerate(self.eroi):
            if eroe.vivo() and not eroe.carica and eroe.fervore >= costo_finale(e):
                self.comandi[e] = (M.T_CARICA, M.ABILITA_FIRMA[e], -1, 0)


class Accorto(M.Battaglia):
    finale = True

    def pilota(self):
        vivi = [n for n, u in enumerate(self.nemici) if u.vivo()]
        for e, eroe in enumerate(self.eroi):
            firma = M.ABILITA_FIRMA[e]
            c = (M.T_ABILITA, M.ATTACCO, vivi[0], 0)
            if eroe.vivo():
                if eroe.carica:
                    c = (M.T_SUPREMA, firma, vivi[0], M.BOOST_SUPREMA)
                elif self.finale and eroe.fervore >= costo_finale(e):
                    c = (M.T_CARICA, firma, -1, 0)
                elif e == M.GIORGIO and eroe.fervore >= M.ABILITA[M.BASTIONE_AZZURRO][3]:
                    c = (M.T_ABILITA, M.BASTIONE_AZZURRO, -1, 0)
                elif e == M.ANTONIO and eroe.fervore >= M.ABILITA[firma][3]:
                    spenti = [n for n in vivi if self.nemici[n].ustione_cariche == 0]
                    if spenti or not self.finale:
                        c = (M.T_ABILITA, firma, spenti[0] if spenti else vivi[0], 0)
                elif e == M.UBALDO and not self.finale and eroe.fervore >= M.ABILITA[firma][3]:
                    c = (M.T_ABILITA, firma, vivi[0], 0)
            self.comandi[e] = c


class AccortoSenza(Accorto):
    finale = False


class Insieme(Accorto):
    """Il consiglio di Giorgio davanti al Grifo (atto III): si tiene il Fervore finche' tutti e tre possono caricare, poi si
    carica e si scatena nello stesso round. Contro lo stendardo solo il fuoco, intanto il Muro sul piu' ferito."""

    def pilota(self):
        super().pilota()
        vivi = [n for n, u in enumerate(self.nemici) if u.vivo()]
        in_piedi = [e for e, u in enumerate(self.eroi) if u.vivo()]
        stoffa = self.nemici[vivi[0]].tratti & M.TRATTO_SOLO_FUOCO
        pronti = not stoffa and all(self.eroi[e].fervore >= costo_finale(e) for e in in_piedi)
        for e in in_piedi:
            if self.eroi[e].carica:
                continue
            c = (M.T_ABILITA, M.ATTACCO, vivi[0], 0)
            if pronti:
                c = (M.T_CARICA, M.ABILITA_FIRMA[e], -1, 0)
            elif stoffa and e == M.ANTONIO and self.eroi[e].fervore >= M.ABILITA[M.FUOCO][3]:
                c = (M.T_ABILITA, M.FUOCO, vivi[0], 0)
            elif not stoffa and e == M.UBALDO:
                c = (M.T_ABILITA, M.MURO_DELLA_FEDE, -1, 0)         # il Muro rende piu' Fervore di quanto costa
            self.comandi[e] = c


PILOTI = {"insieme": Insieme, "medio": Medio, "curioso": Curioso, "accorto": Accorto, "accorto_senza": AccortoSenza}


def gioca(incontro, liv, pilota, seme, scudo_meno=0, ceri=False, scorte=None, cenere=0):
    crescita = leggi_tabella("CRESCITA_PERCENTO")
    base = M.STATISTICHE_EROI
    try:
        M.STATISTICHE_EROI = [tuple(v * crescita[liv - 1] // 100 if k < 6 and k != 1 else v for k, v in enumerate(s))
                              for s in base]
        # lo scudo in meno passa dalla stessa manopola del C++ (Battaglia::ricomincia, scudi_in_meno)
        if pilota in PILOTI:
            b = PILOTI[pilota](incontro, seme, scudi_in_meno=scudo_meno, ceri=ceri, cenere=cenere)
            b.rng = random.Random(seme * 7919)
            b.scorte = dict(scorte) if scorte else None
        else:
            b = M.Battaglia(incontro, seme, pilota_debole=(pilota == "debole"), scudi_in_meno=scudo_meno, ceri=ceri, cenere=cenere)
        return b.gioca()
    finally:
        M.STATISTICHE_EROI = base


def misura(incontro, liv, pilota, semi=200, scudo_meno=0, ceri=False, scorte=None, cenere=0):
    """(percentuale di vittorie, round mediano delle vittorie)."""
    vinte = sorted(f.round for f in (gioca(incontro, liv, pilota, s, scudo_meno, ceri, scorte, cenere)
                                     for s in range(1, semi + 1))
                   if f.esito == M.VITTORIA)
    return len(vinte) * 100 // semi, (vinte[len(vinte) // 2] if vinte else None)


def pagabile(incontro, liv, pilota, semi=200, scudo_meno=0, ceri=False):
    """Per ogni Santo, la percentuale di partite in cui almeno una volta ha il Fervore per la mossa finale: si legge
    dagli eventi, che dicono il Fervore dopo ogni guadagno (si parte sempre sotto il costo: lo prova il test)."""
    guadagno = M.EVENT_KINDS.index("FERVOR_GAIN")
    partite = [0] * M.EROI
    for s in range(1, semi + 1):
        massimo = [0] * M.EROI
        for kind, _, b, _, _, _, dopo in gioca(incontro, liv, pilota, s, scudo_meno, ceri).lista:
            if kind == guadagno:
                massimo[b] = max(massimo[b], dopo)
        for e in range(M.EROI):
            partite[e] += massimo[e] >= costo_finale(e)
    return [p * 100 // semi for p in partite]


def main():
    for con_quest in (False, True):
        livelli = livelli_lungo_la_storia(con_quest=con_quest)
        print("con le quest" if con_quest else "senza quest")
        for i in ORDINE_STORIA:
            riga = [f"{M.NOMI_INCONTRI[i]:26} liv {livelli[i]}"]
            ceri = i in DOPO_I_CERI
            for p in ("forte", "medio", "debole"):
                v, r = misura(i, livelli[i], p, ceri=ceri)
                riga.append(f"{p} {v:3}% r{r}")
            if i == 2:
                v, r = misura(i, livelli[i], "medio", scudo_meno=1, ceri=True)
                riga.append(f"medio scudo-1 {v}% r{r}")
                v, r = misura(i, livelli[i], "medio")
                riga.append(f"medio senza ceri {v}% r{r}")
                v, r = misura(i, livelli[i], "medio", ceri=True, scorte=BISACCIA_PIENA)
                riga.append(f"medio bisaccia piena {v}% r{r}")
                v, r = misura(i, livelli[i], "medio", ceri=True, cenere=1)
                riga.append(f"medio con la cenere {v}% r{r}")
            print("  " + " | ".join(riga))
        for scudo in (0, 1):
            liv = livelli[2]
            riga = [f"Corrado liv {liv}, scudi in meno {scudo}"]
            for p in ("curioso", "accorto", "accorto_senza"):
                v, r = misura(2, liv, p, scudo_meno=scudo, ceri=True)
                riga.append(f"{p} {v}% r{r}")
            riga.append("mossa finale pagabile (medio): " + "/".join(str(x) for x in pagabile(2, liv, "medio", scudo_meno=scudo, ceri=True)))
            print("  " + " | ".join(riga))
    print("atto II")
    for con_quest, vedette in ((False, False), (False, True), (True, True)):
        liv = livello_da_valerio(con_quest, vedette)
        riga = [f"{M.NOMI_INCONTRI[VALERIO]:26} liv {liv}"]
        for p in ("forte", "medio", "curioso", "debole"):
            v, r = misura(VALERIO, liv, p, ceri=True)
            riga.append(f"{p} {v}% ({r} round)")
        riga.append(f"mossa finale pagabile {pagabile(VALERIO, liv, 'medio', ceri=True)}")
        print("  ".join(riga))
    for con_quest, vedette in ((False, False), (True, True)):
        liv = livello_al_passo(con_quest, vedette)
        for i in (PASSO, PASSO_CORRADO):
            riga = [f"{M.NOMI_INCONTRI[i]:26} liv {liv}"]
            for p in ("forte", "medio", "curioso", "debole"):
                v, r = misura(i, liv, p, ceri=True)
                riga.append(f"{p} {v}% ({r} round)")
            print("  ".join(riga))
    print("atto III")
    for percorso in PERCORSI_ATTO_III:
        livelli, fine = livelli_atto_terzo(percorso)
        print(f"  percorso {percorso}, livello alla fine {fine}")
        for i, liv in dict(livelli).items():
            riga = [f"{M.NOMI_INCONTRI[i]:26} liv {liv}"]
            for p in ("forte", "medio", "curioso", "insieme", "debole"):
                v, r = misura(i, liv, p, ceri=True)
                riga.append(f"{p} {v}% ({r} round)")
            print("    " + "  ".join(riga))
    print("facoltative, al livello piu' basso")
    for i, liv in LIVELLO_FACOLTATIVI.items():
        riga = [f"{M.NOMI_INCONTRI[i]:26} liv {liv}"]
        for p in ("forte", "medio", "debole"):
            v, r = misura(i, liv, p)
            riga.append(f"{p} {v:3}% r{r}")
        print("  " + " | ".join(riga))
    return 0


if __name__ == "__main__":
    sys.exit(main())
