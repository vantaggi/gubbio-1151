// Autotest della battaglia a tempo di compilazione: ogni incontro, ogni seme, la firma della
// sequenza di eventi del C++ (include/battaglia.h) deve essere quella del mirror Python
// (include/battaglia_attese.h, scritto da tools/battaglia_mirror.py). Se una differisce, la ROM non
// compila, sul nome di battaglia_diversa_dal_mirror(indice).

#include "battaglia_attese.h"

namespace gubbio
{

// Mai definite: chiamarle in un consteval ferma la compilazione e il messaggio dice l'indice della battaglia.
// Fuori dallo spazio anonimo, se no gcc avvisa (-Wunused-function) che non sono definite.
void battaglia_diversa_dal_mirror(int indice);
void scudo_in_meno_diverso_dal_mirror(int indice);
void ceri_diversi_dal_mirror(int indice);
void ondate_diverse_dal_mirror(int indice);

namespace
{
    consteval int verifica_battaglie()
    {
        for(int i = 0; i < battaglia::ATTESE_CONTEGGIO; ++i)
        {
            const battaglia::Attesa& a = battaglia::ATTESE[i];
            battaglia::Firma f = battaglia::gioca(a.incontro, a.seme, a.pilota_debole);

            if(f.hash != a.hash || f.eventi != a.eventi || f.round != a.round || f.esito != a.esito ||
               f.tipi != a.tipi || f.traboccato)
            {
                battaglia_diversa_dal_mirror(i);
            }
        }

        return battaglia::ATTESE_CONTEGGIO;
    }

    static_assert(verifica_battaglie() > 0, "autotest della battaglia");

    // Ogni incontro, anche quelli di F10 (i Guerrieri della Roccia, la guardia della fornace, l'infiltrato), ha le
    // sue 100 firme confrontate: 50 semi per due piloti.
    consteval bool ogni_incontro_confrontato()
    {
        for(int incontro = 0; incontro < battaglia::INCONTRI; ++incontro)
        {
            int quante = 0;

            for(int i = 0; i < battaglia::ATTESE_CONTEGGIO; ++i)
            {
                quante += battaglia::ATTESE[i].incontro == incontro;
            }

            if(quante != 100)
            {
                return false;
            }
        }

        return battaglia::ATTESE_CONTEGGIO == 100 * battaglia::INCONTRI;
    }

    static_assert(ogni_incontro_confrontato(), "un incontro non ha le sue firme del mirror");

    // Negativa: una firma attesa alterata (un nemico di F10) non torna con il C++.
    consteval bool firma_torna(const battaglia::Attesa& a)
    {
        battaglia::Firma f = battaglia::gioca(a.incontro, a.seme, a.pilota_debole);
        return f.hash == a.hash && f.eventi == a.eventi && f.round == a.round && f.esito == a.esito && f.tipi == a.tipi;
    }

    consteval battaglia::Attesa alterata(int i)
    {
        battaglia::Attesa a = battaglia::ATTESE[i];
        a.hash ^= 1u;
        return a;
    }

    static_assert(battaglia::ATTESE[600].incontro == battaglia::INCONTRO_INFILTRATO && firma_torna(battaglia::ATTESE[600]) &&
                  ! firma_torna(alterata(600)) && battaglia::ATTESE[400].incontro == battaglia::INCONTRO_GUERRIERI &&
                  ! firma_torna(alterata(400)), "negativa: una firma alterata torna lo stesso");

    // Il duello con Corrado con uno scudo in meno (Q-SM01 o RUFINO_ASCOLTATO): le firme del C++ con
    // scudi_in_meno = 1 sono quelle del mirror con la stessa manopola.

    consteval int verifica_scudo_in_meno()
    {
        for(int i = 0; i < battaglia::ATTESE_SCUDO_IN_MENO_CONTEGGIO; ++i)
        {
            const battaglia::Attesa& a = battaglia::ATTESE_SCUDO_IN_MENO[i];
            battaglia::Firma f = battaglia::gioca(a.incontro, a.seme, a.pilota_debole, 1);

            if(f.hash != a.hash || f.eventi != a.eventi || f.round != a.round || f.esito != a.esito ||
               f.tipi != a.tipi || f.traboccato)
            {
                scudo_in_meno_diverso_dal_mirror(i);
            }
        }

        return battaglia::ATTESE_SCUDO_IN_MENO_CONTEGGIO;
    }

    static_assert(verifica_scudo_in_meno() == 100, "autotest dello scudo in meno di Corrado");

    // Negativa: lo scudo in meno cambia davvero la battaglia (stesso seme, firma diversa), e senza
    // la manopola la firma e' quella delle 400 di sempre.
    consteval bool scudo_in_meno_conta()
    {
        int diverse = 0;

        for(uint32_t seme = 1; seme <= 50; ++seme)
        {
            diverse += battaglia::gioca(2, seme, false, 1).hash != battaglia::gioca(2, seme, false).hash;
        }

        return diverse > 0 && battaglia::gioca(2, 7, false, 0).hash == battaglia::gioca(2, 7, false).hash;
    }

    static_assert(scudo_in_meno_conta(), "lo scudo in meno di Corrado non cambia la battaglia");

    // Gli scudi in meno non vanno mai sotto zero, e toccano solo i nemici.
    consteval bool scudi_di_corrado(int in_meno, int atteso)
    {
        battaglia::Battaglia b(2, 1);
        b.ricomincia(2, 1, false, nullptr, battaglia::TUTTI_PRESENTI, in_meno);
        return b.nemico(0).scudo == atteso && b.nemico(0).scudo_max == atteso && b.eroe(0).scudo == 0;
    }

    static_assert(battaglia::NEMICI[int(battaglia::NemicoId::CORRADO_DI_SPOLETO)].statistiche.scudo == 4 &&
                  scudi_di_corrado(0, 4) && scudi_di_corrado(1, 3) && scudi_di_corrado(9, 0),
                  "gli scudi di Corrado");
    static_assert(! scudi_di_corrado(1, 4), "negativa: con uno scudo in meno Corrado non ne ha 4");

    // Le ondate, su uno scontro finto a tre ondate (INCONTRO_DI_PROVA): le firme sono quelle del mirror.
    consteval int verifica_ondate()
    {
        for(int i = 0; i < battaglia::ATTESE_ONDATE_CONTEGGIO; ++i)
        {
            const battaglia::Attesa& a = battaglia::ATTESE_ONDATE[i];
            battaglia::Firma f = battaglia::Battaglia(battaglia::INCONTRO_DI_PROVA, a.seme, a.pilota_debole).gioca();

            if(f.hash != a.hash || f.eventi != a.eventi || f.round != a.round || f.esito != a.esito ||
               f.tipi != a.tipi || f.traboccato)
            {
                ondate_diverse_dal_mirror(i);
            }
        }

        return battaglia::ATTESE_ONDATE_CONTEGGIO;
    }

    static_assert(verifica_ondate() == 100, "autotest delle ondate");

    // Quando entra un'ondata i Santi hanno i PV e il Fervore di un attimo prima, i nemici sono quelli giusti e interi,
    // con gli scudi in meno dello scontro; l'evento e' l'ultimo del round; la vittoria arriva solo dopo la terza.
    consteval bool ondate_in_fila(int scudi_in_meno)
    {
        battaglia::Battaglia b(battaglia::INCONTRO_DI_PROVA, 3);
        b.ricomincia(battaglia::INCONTRO_DI_PROVA, 3, false, nullptr, battaglia::TUTTI_PRESENTI, scudi_in_meno);
        int entrate = 0;
        bool santi_provati = false;

        while(b.avanza())
        {
            if(b.fase() != battaglia::Fase::ESITO || b.ondata() == entrate)
            {
                continue;
            }

            ++entrate;
            const battaglia::Evento& e = b.evento(b.eventi_round() - 1);
            const battaglia::Ondata& o = battaglia::ondata_dell_incontro(battaglia::INCONTRO_DI_PROVA, entrate);

            if(e.kind != battaglia::EventKind::NUOVA_ONDATA || e.quantita != entrate || e.pv_dopo != o.nemici ||
               b.ondata() != entrate || b.nemici() != o.nemici)
            {
                return false;
            }

            for(int n = 0; n < o.nemici; ++n)
            {
                const battaglia::Statistiche& s = battaglia::NEMICI[int(o.schieramento[n])].statistiche;

                if(b.nemico(n).pv != s.pv || b.nemico(n).scudo != s.scudo - scudi_in_meno || b.nemico(n).ustione_turni)
                {
                    return false;
                }
            }

            for(int eroe = 0; eroe < battaglia::EROI; ++eroe)
            {
                santi_provati = santi_provati || (b.eroe(eroe).pv > 0 && b.eroe(eroe).pv < b.eroe(eroe).pv_max);
            }
        }

        return entrate == 2 && santi_provati && b.firma().esito == battaglia::Esito::VITTORIA && b.nemici() == 2;
    }

    static_assert(ondate_in_fila(0) && ondate_in_fila(1), "le ondate non arrivano come devono");

    // Negativa: negli scontri dell'Atto I non arriva nessuna ondata; nel resto del gioco solo con Valerio (A2-05), al
    // passo della Scheggia (A2-10), dalla torre (A3-02), alla porta (A3-05), col Grifo (A3-10) e nel borgo di notte (A2-03b).
    consteval bool atto_uno_senza_ondate()
    {
        for(int i = 0; i < battaglia::INCONTRI; ++i)
        {
            if((battaglia::INCONTRO[i].altre_ondate > 0) !=
               (i == battaglia::INCONTRO_VALERIO || i == battaglia::INCONTRO_PASSO || i == battaglia::INCONTRO_TORRE ||
                i == battaglia::INCONTRO_TORRE_BREVE || i == battaglia::INCONTRO_PORTA || i == battaglia::INCONTRO_GRIFO ||
                i == battaglia::INCONTRO_BORGO))
            {
                return false;
            }
        }

        return ! (battaglia::gioca(0, 1).tipi & (1u << int(battaglia::EventKind::NUOVA_ONDATA)));
    }

    static_assert(atto_uno_senza_ondate(), "uno scontro dell'Atto I ha preso un'ondata");

    // I Ceri risvegliati (CERI_RISVEGLIATI, storia::ceri_accesi()): Corrado e i Guerrieri di B-03 con il Fervore
    // iniziale piu' alto. Le firme del C++ con ceri = true sono quelle del mirror con la stessa manopola.

    consteval int verifica_ceri()
    {
        for(int i = 0; i < battaglia::ATTESE_CERI_CONTEGGIO; ++i)
        {
            const battaglia::Attesa& a = battaglia::ATTESE_CERI[i];
            battaglia::Firma f = battaglia::gioca(a.incontro, a.seme, a.pilota_debole, 0, true);

            if(f.hash != a.hash || f.eventi != a.eventi || f.round != a.round || f.esito != a.esito ||
               f.tipi != a.tipi || f.traboccato)
            {
                ceri_diversi_dal_mirror(i);
            }
        }

        return battaglia::ATTESE_CERI_CONTEGGIO;
    }

    static_assert(verifica_ceri() == 200, "autotest dei Ceri risvegliati");

    // Negativa: le firme dei Ceri non tornano senza la manopola (i Ceri cambiano davvero la battaglia), e
    // ceri = false da' la firma di sempre.
    consteval bool ceri_contano()
    {
        int diverse = 0;

        for(int i = 0; i < battaglia::ATTESE_CERI_CONTEGGIO; ++i)
        {
            const battaglia::Attesa& a = battaglia::ATTESE_CERI[i];
            diverse += battaglia::gioca(a.incontro, a.seme, a.pilota_debole).hash != a.hash;
        }

        return diverse > 0 && battaglia::gioca(2, 7, false, 0, false).hash == battaglia::gioca(2, 7, false).hash;
    }

    static_assert(ceri_contano(), "i Ceri risvegliati non cambiano la battaglia");

    // La Crescia sotto la cenere (il premio di Q-SP01): le firme del C++ con porta_cenere(1) sono quelle del mirror, qualcuno
    // si rialza davvero, e mai due volte con una sola.
    consteval bool verifica_cenere()
    {
        int rialzati = 0;

        for(const battaglia::Attesa& a : battaglia::ATTESE_CENERE)
        {
            battaglia::Firma f = battaglia::gioca(a.incontro, a.seme, a.pilota_debole, 0, false, 1);

            if(f.hash != a.hash || f.eventi != a.eventi || f.round != a.round || f.esito != a.esito || f.tipi != a.tipi ||
               f.traboccato)
            {
                return false;
            }

            rialzati += (f.tipi >> int(battaglia::EventKind::RIALZATO)) & 1;
        }

        return rialzati > 0;
    }

    static_assert(battaglia::ATTESE_CENERE_CONTEGGIO == 100 && verifica_cenere(), "autotest della Crescia sotto la cenere");

    // Il Fervore iniziale: meta' barra per tutti senza i Ceri, il 65 per cento con.
    consteval bool fervore_iniziale(int eroe, bool ceri, int percento)
    {
        battaglia::Battaglia b(2, 1);
        b.ricomincia(2, 1, false, nullptr, battaglia::TUTTI_PRESENTI, 0, 0, nullptr, ceri);
        return b.eroe(eroe).fervore == b.eroe(eroe).fervore_max * percento / 100;
    }

    static_assert(battaglia::FERVORE_CERI == 15 && fervore_iniziale(0, false, 50) && fervore_iniziale(0, true, 65) &&
                  fervore_iniziale(1, true, 65) && fervore_iniziale(2, true, 65) && fervore_iniziale(2, false, 50),
                  "il Fervore dei Ceri");
    static_assert(! fervore_iniziale(1, true, 50) && ! fervore_iniziale(1, false, 65),
                  "negativa: con i Ceri il Fervore di Giorgio parte come senza");

    // La mossa finale di Giorgio non viene mai respinta da Corrado, anche se non brucia; il Fendente e l'Attacco si'.
    consteval bool colpo_su_corrado(bool suprema)
    {
        battaglia::Statistiche eroi[battaglia::EROI] = { battaglia::STATISTICHE_EROI[0], battaglia::STATISTICHE_EROI[1],
                                                         battaglia::STATISTICHE_EROI[2] };
        eroi[battaglia::GIORGIO].pv = 9999;
        battaglia::Battaglia b(battaglia::INCONTRO[2], 1);
        b.ricomincia(2, 1, false, eroi, 1 << battaglia::GIORGIO, 0, 0, nullptr, true);

        // Giorgio da solo, nessun fuoco: Bastione mai, solo la Carica quando si puo' e poi la Suprema
        for(int round = 0; round < 12; ++round)
        {
            b.avanza();
            const battaglia::Unita& g = b.eroe(battaglia::GIORGIO);
            battaglia::Comando c(battaglia::TipoComando::USA_ABILITA, battaglia::AbilitaId::ATTACCO, 0, 0);

            if(suprema && g.carica)
            {
                c = battaglia::Comando(battaglia::TipoComando::SUPREMA, battaglia::AbilitaId::FENDENTE_DEL_DRAGO, 0, battaglia::BOOST_SUPREMA);
            }
            else if(suprema && g.fervore >= 120)
            {
                c = battaglia::Comando(battaglia::TipoComando::CARICA, battaglia::AbilitaId::FENDENTE_DEL_DRAGO, -1, 0);
            }

            b.imposta_comando(battaglia::GIORGIO, c);

            while(b.avanza() && b.fase() != battaglia::Fase::SCELTA_COMANDI)
            {
            }
        }

        return b.nemico(0).pv < b.nemico(0).pv_max;
    }

    static_assert(colpo_su_corrado(true), "Corrado respinge la mossa finale di Giorgio");
    static_assert(! colpo_su_corrado(false), "negativa: senza fuoco l'Attacco non deve scalfire Corrado");
}

}
