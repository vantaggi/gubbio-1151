// Autotest dei consumabili in battaglia a tempo di compilazione (OGGETTI in battaglia_dati.h,
// TipoComando::OGGETTO in battaglia.h): la Crescia cura un alleato senza superare i suoi PV massimi,
// i Biscotti purificano, un oggetto non ancora usabile non fa nulla. Il pilota non usa oggetti: le
// battaglie del mirror non cambiano.

#include "battaglia.h"
#include "vista_battaglia.h"

namespace gubbio
{

namespace
{
    using namespace battaglia;

    struct Esito1
    {
        bool trovato = false;
        int bersaglio = -1;
        int quantita = 0;
        int pv_dopo = 0;
        int pv_prima = 0;
        int pv_max = 0;
        int cure = 0;
        int purifiche = 0;
    };

    // Gioca col pilota finche' un Santo e' ferito, poi al round dopo Ubaldo usa l'oggetto su di lui.
    consteval Esito1 usa(OggettoId oggetto, uint32_t seme)
    {
        Battaglia b(0, seme);
        Esito1 r;

        for(int round = 0; round < 10; ++round)
        {
            b.avanza();     // SCELTA_COMANDI
            int ferito = -1;

            for(int e = 0; e < EROI; ++e)
            {
                if(b.eroe(e).vivo() && b.eroe(e).pv < b.eroe(e).pv_max && ferito < 0)
                {
                    ferito = e;
                }
            }

            if(ferito >= 0 && b.eroe(UBALDO).vivo())
            {
                Comando c;
                c.tipo = TipoComando::OGGETTO;
                c.bersaglio = ferito;
                c.oggetto = oggetto;
                b.imposta_comando(UBALDO, c);
                r.bersaglio = ferito;
                r.pv_max = b.eroe(ferito).pv_max;
            }

            b.avanza();     // CODA
            b.avanza();     // ESECUZIONE

            for(int i = 0; i < b.eventi_round(); ++i)
            {
                const Evento& e = b.evento(i);

                if(e.kind == EventKind::CURA)
                {
                    r.trovato = true;
                    r.quantita = e.quantita;
                    r.pv_dopo = e.pv_dopo;
                    r.cure += 1;
                }

                if(e.kind == EventKind::PURIFICA)
                {
                    r.purifiche += 1;
                }
            }

            b.avanza();     // FINE_ROUND

            if(! b.avanza() || r.bersaglio >= 0)   // ESITO
            {
                break;
            }
        }

        return r;
    }

    constexpr Esito1 CRESCIA = usa(OggettoId::CRESCIA, 1);

    static_assert(CRESCIA.trovato && CRESCIA.cure == 1, "la Crescia non ha curato");
    static_assert(CRESCIA.quantita > 0 && CRESCIA.quantita <= OGGETTI[int(OggettoId::CRESCIA)].cura_pv,
                  "la Crescia cura al massimo i suoi PV");
    static_assert(CRESCIA.pv_dopo <= CRESCIA.pv_max, "la Crescia porta oltre i PV massimi");
    static_assert(usa(OggettoId::BISCOTTI, 1).purifiche == 1 && usa(OggettoId::BISCOTTI, 1).cure == 0,
                  "i Biscotti non purificano");

    // Negativa: la Crescia sotto la Cenere non si sceglie nel menu: nessun evento, nulla si consuma.
    static_assert(! OGGETTI[int(OggettoId::CENERE)].usabile && usa(OggettoId::CENERE, 1).cure == 0 &&
                  usa(OggettoId::CENERE, 1).purifiche == 0, "un oggetto non usabile ha fatto qualcosa");

    // La Crescia sotto la Cenere rialza da sola: contro Corrado, col pilota debole, i Santi cadono. Ritorna quanti si sono
    // rialzati, -1 se qualcosa non torna: un quarto dei PV, in piedi nel modello e nella vista, mai un digiuno o un assente.
    consteval int rialzati(int cenere, uint8_t presenti, uint8_t digiuno)
    {
        Battaglia b(2, 1);
        b.ricomincia(2, 1, true, nullptr, presenti, 0, digiuno);
        b.porta_cenere(cenere);
        VistaBattaglia v;
        v.inizia(b, b.nemici());
        int quanti = 0;
        bool avanti = true;

        while(avanti)
        {
            b.avanza();     // SCELTA_COMANDI
            b.avanza();     // CODA
            b.avanza();     // ESECUZIONE
            b.avanza();     // FINE_ROUND

            for(int i = 0; i < b.eventi_round(); ++i)
            {
                const Evento& e = b.evento(i);
                bool prima = v.caduto(e.bersaglio);
                v.consuma(e);

                if(e.kind == EventKind::RIALZATO)
                {
                    ++quanti;
                    const Unita& u = b.eroe(e.bersaglio);

                    if(! prima || v.caduto(e.bersaglio) || v.pv(e.bersaglio) != u.pv || u.pv != u.pv_max / CENERE_PV ||
                       ! ((presenti >> e.bersaglio) & 1) || ((digiuno >> e.bersaglio) & 1))
                    {
                        return -1;
                    }
                }
            }

            avanti = b.avanza();    // ESITO
        }

        return quanti;
    }

    static_assert(rialzati(1, TUTTI_PRESENTI, 0) == 1 && rialzati(2, TUTTI_PRESENTI, 0) == 2, "la Cenere non rialza chi cade");
    static_assert(rialzati(1, 1 << GIORGIO, 0) == 1 && rialzati(2, TUTTI_PRESENTI, 1 << UBALDO) == 2,
                  "la Cenere rialza un assente o chi e' a digiuno");
    static_assert(rialzati(0, TUTTI_PRESENTI, 0) == 0 && rialzati(1, 1 << UBALDO, 1 << UBALDO) == 0,
                  "negativa: qualcuno si rialza senza la Cenere, o a digiuno");

    // I Biscotti sono un consumabile rapido: la loro priorita' supera quella del Bastione.
    static_assert(OGGETTI[int(OggettoId::BISCOTTI)].priorita > ABILITA[int(AbilitaId::BASTIONE_AZZURRO)].priorita,
                  "i Biscotti devono precedere il Bastione");

    // Il digiuno (Ubaldo da CITTA_IN_DIGIUNO al rientro di B-05, storia::a_digiuno()): chi e' a digiuno
    // non usa consumabili e nessuno li usa su di lui. Al primo round 'chi' usa la Crescia su 'su_chi':
    // ritorna chi e' stato curato (anche di 0 PV, se era intero), -1 se nessuno.
    consteval int crescia_al_primo_round(int chi, int su_chi, uint8_t digiuno)
    {
        Battaglia b(0, 1);
        b.ricomincia(0, 1, false, nullptr, TUTTI_PRESENTI, 0, digiuno);
        b.avanza();     // SCELTA_COMANDI
        Comando c;
        c.tipo = TipoComando::OGGETTO;
        c.bersaglio = su_chi;
        c.oggetto = OggettoId::CRESCIA;
        b.imposta_comando(chi, c);
        b.avanza();     // CODA
        b.avanza();     // ESECUZIONE

        for(int i = 0; i < b.eventi_round(); ++i)
        {
            if(b.evento(i).kind == EventKind::CURA)
            {
                return b.evento(i).bersaglio;
            }
        }

        return -1;
    }

    constexpr uint8_t UBALDO_A_DIGIUNO = 1 << UBALDO;

    // Negativa: senza digiuno Giorgio da' la Crescia a Ubaldo, e Ubaldo la da' a Giorgio.
    static_assert(crescia_al_primo_round(GIORGIO, UBALDO, 0) == UBALDO && crescia_al_primo_round(UBALDO, GIORGIO, 0) == GIORGIO,
                  "senza digiuno la Crescia va a chi la riceve");
    // Col digiuno Ubaldo non la riceve (va al piu' ferito fra chi mangia) e non la da'.
    static_assert(crescia_al_primo_round(GIORGIO, UBALDO, UBALDO_A_DIGIUNO) >= 0 &&
                  crescia_al_primo_round(GIORGIO, UBALDO, UBALDO_A_DIGIUNO) != UBALDO, "Ubaldo a digiuno ha mangiato");
    static_assert(crescia_al_primo_round(UBALDO, GIORGIO, UBALDO_A_DIGIUNO) == -1, "Ubaldo a digiuno ha usato il cibo");
    // Gli altri mangiano: il digiuno e' solo di Ubaldo.
    static_assert(crescia_al_primo_round(ANTONIO, GIORGIO, UBALDO_A_DIGIUNO) == GIORGIO, "il digiuno di Ubaldo tocca gli altri");

    // Il Baccala' restituisce tutto il Fervore: se ne porta uno solo (dal prototipo).
    static_assert(OGGETTI[int(OggettoId::BACCALA)].massimo == 1, "il Baccala' si porta uno solo");
}

}
