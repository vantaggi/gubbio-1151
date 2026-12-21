// Autotest del lettore delle cutscene a tempo di compilazione (include/regia_logica.h): nessuna
// cutscene oltre i 60 s, senza tasti si arriva in fondo nel suo tempo esatto, Start salta tutto al
// primo frame, A avanza il testo (e accorcia), la dissolvenza c'e' solo all'inizio e alla fine, gli
// stacchi sono netti, il primo piano scorre piu' veloce di quelli dietro. Ogni prova ha la negativa.

#include "regia_logica.h"

namespace gubbio
{

namespace
{
    using namespace regia;

    consteval bool durate_entro_il_minuto()
    {
        for(int c = 0; c < CUTSCENE; ++c)
        {
            int somma = 0;

            for(int i = 0; i < CUTSCENE_DATI[c].inquadrature; ++i)
            {
                somma += INQUADRATURA[CUTSCENE_DATI[c].prima_inquadratura + i].frame;
            }

            if(somma != CUTSCENE_DATI[c].frame || somma > SECONDI_MAX * FRAME_PER_SECONDO)
            {
                return false;
            }
        }

        return true;
    }

    static_assert(durate_entro_il_minuto(), "una cutscene supera i 60 s");

    // Quanti frame dura con una sequenza di tasti: A ogni 'ogni_a' frame (0 mai), Start al frame 'start'.
    consteval int dura(int cutscene, int ogni_a, int start)
    {
        Lettore l;
        l.inizia(cutscene);
        int f = 0;

        while(l.passo(ogni_a > 0 && f % ogni_a == ogni_a - 1, f == start))
        {
            ++f;
        }

        return f + 1;
    }

    static_assert(dura(0, 0, -1) == CUTSCENE_DATI[0].frame, "senza tasti la cutscene non dura il suo tempo");
    static_assert(dura(0, 0, 0) == 1, "Start non salta tutto al primo frame");
    static_assert(dura(0, 30, -1) < CUTSCENE_DATI[0].frame, "A non porta avanti il testo");
    // negativa: Start premuto a meta' non arriva in fondo
    static_assert(dura(0, 0, 100) == 101 && dura(0, 0, 100) < dura(0, 0, -1), "la negativa del salto non regge");

    // La dissolvenza solo all'inizio e alla fine; stacchi netti nel mezzo (al cambio d'inquadratura
    // il buio e' 0). Il primo piano scorre piu' veloce dei piani dietro.
    consteval bool luce_e_stacchi()
    {
        Lettore l;
        l.inizia(0);

        if(l.buio() != FRAME_DISSOLVENZA)
        {
            return false;
        }

        int stacchi = 0;

        while(l.passo(false, false))
        {
            if(l.stacco())
            {
                ++stacchi;

                if(l.buio() != 0)
                {
                    return false;
                }
            }

            if(l.indice_inquadratura() > 0 && l.indice_inquadratura() < CUTSCENE_DATI[0].inquadrature - 1 && l.buio() != 0)
            {
                return false;
            }
        }

        return stacchi == CUTSCENE_DATI[0].inquadrature - 1;
    }

    static_assert(luce_e_stacchi(), "dissolvenze nel mezzo o stacchi mancanti");

    consteval bool parallasse()
    {
        Lettore l;
        l.inizia(0);

        for(int f = 0; f < 120; ++f)
        {
            l.passo(false, false);
        }

        // 2 s a 12 px/s: il primo piano e' scorso di 24 px, gli altri di 18, 12 e 6
        return l.scorrimento(3, 4) == 24 && l.scorrimento(2, 4) == 18 && l.scorrimento(1, 4) == 12 &&
               l.scorrimento(0, 4) == 6;
    }

    static_assert(parallasse(), "la parallasse non va a 1/4, 1/2, 3/4 e 1");

    // Le cutscene viste: segnata una, solo quella; una vista non riparte da sola. Anche oltre l'ottava
    // (il secondo byte).
    consteval bool viste()
    {
        GameState p = {};
        segna_vista(p, 0);
        segna_vista(p, 9);
        return vista(p, 0) && ! vista(p, 1) && vista(p, 9) && ! vista(p, 8) && p.cutscene_viste[1] == 2;
    }

    static_assert(viste(), "le cutscene viste");

    // Il colpo (C2P): a FRAME_COLPO il lampo pieno e la scossa, poi si spengono; prima niente. In
    // un'inquadratura senza colpo (C0) mai.
    consteval bool colpo(int cutscene)
    {
        Lettore l;
        l.inizia(cutscene);
        bool lampo = false;
        bool scossa = false;

        for(int f = 0; f < CUTSCENE_DATI[cutscene].frame - 1; ++f)
        {
            if(f < FRAME_COLPO && (l.lampo() || l.scossa()))
            {
                return false;
            }

            lampo = lampo || (f == FRAME_COLPO && l.lampo() == FRAME_LAMPO);
            scossa = scossa || (f > FRAME_COLPO && l.scossa() != 0);

            if(f >= FRAME_COLPO + FRAME_SCOSSA && (l.lampo() || l.scossa()))
            {
                return false;
            }

            l.passo(false, false);
        }

        return lampo && scossa;
    }

    static_assert(colpo(int(CutsceneId::C2P)), "il colpo del pastorale: niente lampo o scossa al momento giusto");
    static_assert(! colpo(0), "la negativa del colpo: C0 non ha colpo");

    // Il passo dei fanti: la posa cambia ogni FRAME_PASSO frame.
    consteval bool passo()
    {
        Lettore l;
        l.inizia(int(CutsceneId::C2));
        int prima = l.posa();

        for(int f = 0; f < FRAME_PASSO; ++f)
        {
            l.passo(false, false);
        }

        return prima == 0 && l.posa() == 1;
    }

    static_assert(passo(), "i fanti non cambiano posa");

    // Un'inquadratura che "segue": al cambio nessun piano salta (al massimo il pixel di un frame), anche se A
    // ha accorciato quella prima; e quella prima ha finito di portare i suoi colori a quelli nuovi.
    consteval bool segue_senza_salti(int ogni_a)
    {
        Lettore l;
        l.inizia(int(CutsceneId::C1));
        int provate = 0;

        for(int f = 0; ; ++f)
        {
            int piani = quanti_piani(l.inquadratura());
            int prima[PIANI_PER_INQUADRATURA] = {};

            for(int k = 0; k < piani; ++k)
            {
                prima[k] = l.scorrimento(k, piani);
            }

            int sera = l.sera();
            bool a = ogni_a > 0 && f % ogni_a == ogni_a - 1;

            if(! l.passo(a, false))
            {
                return provate == 2;
            }

            if(l.stacco() && l.inquadratura().segue)
            {
                ++provate;

                for(int k = 0; k < piani; ++k)
                {
                    int salto = l.scorrimento(k, piani) - prima[k];

                    if(salto < 0 || salto > 1 || l.scorrimento(k, piani) == 0)
                    {
                        return false;
                    }
                }

                if(! a && sera != PASSI_SERA - 1 && sera != PASSI_SERA)
                {
                    return false;
                }
            }
        }
    }

    static_assert(segue_senza_salti(0), "C1: la carrellata su Gubbio salta o i colori non arrivano");
    static_assert(segue_senza_salti(170), "C1: la carrellata su Gubbio salta quando A accorcia");

    // Il danno compare col colpo (C2P); la figura che entra arriva al suo posto e ci resta (C3U).
    consteval bool compare_col_colpo()
    {
        Lettore l;
        l.inizia(int(CutsceneId::C2P));
        bool prima = l.visibile(0, 2) && ! l.visibile(1, 2);

        for(int f = 0; f < FRAME_COLPO; ++f)
        {
            l.passo(false, false);
        }

        return prima && l.visibile(1, 2) && l.lampo() == FRAME_LAMPO;
    }

    static_assert(compare_col_colpo(), "il danno del pastorale non compare col colpo");

    consteval bool entra(int cutscene)
    {
        Lettore l;
        l.inizia(cutscene);
        int distanza = l.entrata(1, 2);

        if(distanza != CORSA_ENTRA || l.entrata(0, 2) != 0)
        {
            return false;
        }

        for(int f = 0; f < FRAME_ENTRA; ++f)
        {
            l.passo(false, false);

            if(l.entrata(1, 2) > distanza)
            {
                return false;
            }

            distanza = l.entrata(1, 2);
        }

        return distanza == 0;
    }

    static_assert(entra(int(CutsceneId::C3U)), "la figura non entra o non si ferma al suo posto");
    static_assert(! entra(int(CutsceneId::C2P)), "la negativa dell'entrata: C2P non fa entrare nessuno");
}

}
