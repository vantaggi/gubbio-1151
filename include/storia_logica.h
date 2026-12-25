#ifndef GUBBIO_STORIA_LOGICA_H
#define GUBBIO_STORIA_LOGICA_H

#include "battaglia_dati.h"
#include "game_state.h"
#include "mondo_logica.h"
#include "progressione.h"
#include "regia_logica.h"
#include "storia.h"

// Il motore della storia, tutto constexpr: le bandiere nello stato di partita, quale scena del copione
// parte in un'area, cosa accende quando finisce, la fase degli NPC. Lo usano la scena del gioco, la
// prova sul GBA (GUBBIO_AVVIO=8) e l'autotest a tempo di compilazione (src/autotest_storia.cpp), che
// fa girare la storia dalla prima battuta ai titoli di coda senza camminare.
namespace gubbio::storia
{

// Fin dove arriva la cronaca di questa ROM. Senza flag e' la versione 1: le scene dopo E-02 ci sono nelle tabelle ma
// non partono mai. Con GUBBIO_ATTO_II la storia arriva alla fine del secondo atto, con GUBBIO_ATTO_III alla fine.
#ifdef GUBBIO_ATTO_III
inline constexpr bool ATTO_III = true;
#else
inline constexpr bool ATTO_III = false;
#endif
#ifdef GUBBIO_ATTO_II
inline constexpr bool ATTO_II = true;
#else
inline constexpr bool ATTO_II = ATTO_III;
#endif
inline constexpr int SCENE_APERTE = ATTO_III ? SCENE : (ATTO_II ? SCENE_ATTO_II : SCENE_ATTO_I);
// Quante scene conta la storia da un capo all'altro: quelle facoltative sono in coda a tutte e non si aspettano.
inline constexpr int SCENE_DELLA_STORIA = ATTO_III ? PRIMA_FACOLTATIVA : SCENE_APERTE;

// L'indice della scena col codice dato, a tempo di compilazione; un codice che non c'e' non compila.
void codice_di_scena_sconosciuto();     // mai definita: chiamarla ferma la compilazione

consteval int scena_del_copione(const char* codice)
{
    for(int k = 0; k < SCENE; ++k)
    {
        const char* a = SCENA[k].codice;
        const char* b = codice;

        while(*a && *a == *b)
        {
            ++a;
            ++b;
        }

        if(*a == *b)
        {
            return k;
        }
    }

    codice_di_scena_sconosciuto();
    return -1;
}

[[nodiscard]] constexpr uint64_t bandiere(const GameState& p)
{
    uint64_t v = 0;

    for(int i = 0; i < 8; ++i)
    {
        v |= uint64_t(p.storia[i]) << (8 * i);
    }

    return v;
}

constexpr void accendi(GameState& p, uint64_t maschera)
{
    uint64_t v = bandiere(p) | maschera;

    for(int i = 0; i < 8; ++i)
    {
        p.storia[i] = uint8_t(v >> (8 * i));
    }
}

[[nodiscard]] constexpr bool accesa(const GameState& p, Bandiera b)
{
    return (bandiere(p) >> int(b)) & 1;
}

// Una bandiera qualunque per indice: 0-63 la storia, 64-127 le quest e gli indizi (GameState::quest).
[[nodiscard]] constexpr bool accesa(const GameState& p, int b)
{
    return b < 64 ? ((bandiere(p) >> b) & 1) : ((p.quest[(b - 64) / 8] >> ((b - 64) % 8)) & 1);
}

constexpr void accendi_una(GameState& p, int b)
{
    if(b == NESSUNA_BANDIERA)
    {
        return;
    }

    if(b < 64)
    {
        accendi(p, uint64_t(1) << b);
    }
    else
    {
        p.quest[(b - 64) / 8] = uint8_t(p.quest[(b - 64) / 8] | (1 << ((b - 64) % 8)));
    }
}

// Quanti pezzi dell'obiettivo della quest q sono raccolti: le sue bandiere consecutive da primo_pezzo accese
// (i blocchi di ferro, le radici, la Rosa). E' il contatore delle quest, fatto di bandiere (SV2c): nessun
// campo nuovo in GameState, il salvataggio resta v3.
[[nodiscard]] constexpr int pezzi_raccolti(const GameState& p, int q)
{
    const QuestGioco& g = QUEST_GIOCO[q];
    int n = 0;

    for(int i = 0; i < g.pezzi; ++i)
    {
        n += accesa(p, g.primo_pezzo + i) ? 1 : 0;
    }

    return n;
}

// Una condizione di una guardia TUTTE: una bandiera accesa, o spenta col bit NEGATA; NESSUNA_BANDIERA vale sempre.
[[nodiscard]] constexpr bool condizione(const GameState& p, uint8_t c)
{
    return c == NESSUNA_BANDIERA || accesa(p, c & ~NEGATA) == ! (c & NEGATA);
}

// La guardia di una battuta vale? 'scelta' e' la voce scelta nell'ultimo menu della recita (-1 nessuno).
[[nodiscard]] constexpr bool vale(const GameState& p, const Guardia& g, int scelta)
{
    switch(g.tipo)
    {
        case TipoGuardia::SEMPRE:
            return true;
        case TipoGuardia::BANDIERA:
        case TipoGuardia::VARIANTE_BANDIERA:
            return accesa(p, int(g.a));
        case TipoGuardia::NON_BANDIERA:
        case TipoGuardia::VARIANTE_NON_BANDIERA:
            return ! accesa(p, int(g.a));
        case TipoGuardia::SCELTA:
            return scelta == int(g.a);
        case TipoGuardia::SCELTA_E_BANDIERA:
            return scelta == int(g.a) && condizione(p, g.b);
        case TipoGuardia::ALMENO_DUE:
            return int(accesa(p, int(g.a))) + int(accesa(p, int(g.b))) + int(accesa(p, int(g.c))) >= 2;
        case TipoGuardia::OGGETTO_E_NON_BANDIERA:
            return p.oggetti[g.a] > 0 && ! accesa(p, int(g.b));
        case TipoGuardia::CONTEGGIO:
            return pezzi_raccolti(p, g.a) == g.b && (g.c == NESSUNA_BANDIERA || accesa(p, int(g.c)));
        case TipoGuardia::CONTEGGIO_E_NON_BANDIERA:
            return pezzi_raccolti(p, g.a) == g.b && ! accesa(p, int(g.c));
        case TipoGuardia::TUTTE:
            return condizione(p, g.a) && condizione(p, g.b) && condizione(p, g.c);
        default:
            break;
    }

    return false;
}

[[nodiscard]] constexpr bool vale(const GameState& p, int guardia, int scelta)
{
    return vale(p, GUARDIA[guardia], scelta);
}

// La voce scelta dopo una battuta che non vale: un menu saltato la azzera, se no i suoi blocchi («Se «voce»:»)
// seguirebbero la risposta del menu di prima.
[[nodiscard]] constexpr int scelta_dopo_il_salto(const Battuta& b, int scelta)
{
    return b.tipo == TipoBattuta::SCELTA ? -1 : scelta;
}

[[nodiscard]] constexpr bool variante(int guardia)
{
    TipoGuardia t = GUARDIA[guardia].tipo;
    return t == TipoGuardia::VARIANTE_BANDIERA || t == TipoGuardia::VARIANTE_NON_BANDIERA;
}

// La voce di un NPC in una fase: la prima variante "(se BANDIERA)" che vale parla da sola (ritorna il suo
// indice); se nessuna vale, -1 e parlano le altre righe della fase, in ordine.
[[nodiscard]] constexpr int variante_che_vale(const GameState& p, const Battuta* tabella, int prima, int quante)
{
    for(int i = prima; i < prima + quante; ++i)
    {
        if(variante(tabella[i].guardia) && vale(p, tabella[i].guardia, -1))
        {
            return i;
        }
    }

    return -1;
}

// --- L'obiettivo della cronaca e le aree viste (MOB, menu/PROPOSTA.md sez. 4 e 5) ---------------------------

// Le aree gia' visitate: un bit per mondo::AreaId in GameState::aree_viste (la nebbia della mappa). La nebbia e'
// solo all'aperto: gli interni (mondo::Area::interno: BASILICA_INTERNO oggi, i *_INTERNO e SALA_CONSOLI che
// verranno, accodati dopo le aree di oggi) non segnano niente, cosi' possono avere un indice oltre i 48 bit.
inline constexpr int BIT_AREE_VISTE = 8 * int(sizeof(GameState::aree_viste) + sizeof(GameState::aree_coda));

[[nodiscard]] constexpr bool nella_nebbia(int area)
{
    return area >= 0 && area < mondo::AREE_CONTEGGIO && ! mondo::area(mondo::AreaId(area)).interno;
}

// Ogni area all'aperto ha il suo bit nei 6 byte.
[[nodiscard]] constexpr bool aperte_nei_bit()
{
    for(int a = 0; a < mondo::AREE_CONTEGGIO; ++a)
    {
        if(nella_nebbia(a) && a >= BIT_AREE_VISTE)
        {
            return false;
        }
    }

    return true;
}

static_assert(aperte_nei_bit(), "un'area all'aperto ha un indice oltre i 48 bit di aree_viste e aree_coda");

constexpr void segna_area_vista(GameState& p, int area)
{
    if(nella_nebbia(area) && area < BIT_AREE_VISTE)
    {
        accendi_bit(p.aree_viste, p.aree_coda, area);
    }
}

[[nodiscard]] constexpr bool area_vista(const GameState& p, int area)
{
    return nella_nebbia(area) && area < BIT_AREE_VISTE && bit_acceso(p.aree_viste, p.aree_coda, area);
}

[[nodiscard]] constexpr int aree_viste(const GameState& p)
{
    int n = 0;

    for(int a = 0; a < mondo::AREE_CONTEGGIO; ++a)
    {
        n += area_vista(p, a) ? 1 : 0;
    }

    return n;
}

// La riga di OBIETTIVO (storia.h) che ha questo testo, -1 se nessuna.
[[nodiscard]] constexpr int obiettivo_del_testo(testi::TestoId testo)
{
    for(int i = 0; i < OBIETTIVI; ++i)
    {
        if(OBIETTIVO[i].testo == testo)
        {
            return i;
        }
    }

    return -1;
}

// Una battuta OBIETTIVO di una scena recitata: diventa l'obiettivo della cronaca. Quelle delle quest (nelle
// proposte di 04_quest.md) restano dell'incarico: la cronaca e' la storia (il diario le elenca a parte, MDI).
// True se l'obiettivo e' cambiato.
constexpr bool segna_obiettivo(GameState& p, const Battuta& b)
{
    if(b.tipo != TipoBattuta::OBIETTIVO)
    {
        return false;
    }

    int i = obiettivo_del_testo(b.testo);

    if(i < 0 || OBIETTIVO[i].quest >= 0 || p.obiettivo == i)
    {
        return false;
    }

    p.obiettivo = uint8_t(i);
    return true;
}

// La bandiera che chiude il gioco intero: da li' in poi niente obiettivi ne' freccia. Nella versione 1 e' anche la fine
// dell'Atto I (titoli di coda, mattino in citta'), che resta su CRONACA_V1_FINITA anche quando arrivano gli atti dopo.
inline constexpr Bandiera FINE_DEL_GIOCO = ATTO_III ? Bandiera::CRONACA_FINITA :
                                             (ATTO_II ? Bandiera::ATTO_II_COMPLETATO : Bandiera::CRONACA_V1_FINITA);

// L'area dove porta l'obiettivo della cronaca (mondo::AreaId), -1 se non c'e' obiettivo. Dopo i titoli di coda non ce
// n'e' piu': l'ultimo, gia' fatto, continuava a dire «raggiungi Piazza Grande».
[[nodiscard]] constexpr int area_dell_obiettivo(const GameState& p)
{
    return p.obiettivo < OBIETTIVI && ! accesa(p, FINE_DEL_GIOCO) ? int(OBIETTIVO[p.obiettivo].area) : -1;
}

// La voce di un menu SCELTA gia' fatto, ricavata dalle bandiere: quella la cui bandiera e' accesa, o quella
// senza bandiera se la bandiera dell'altra e' spenta. -1 se non si sa.
[[nodiscard]] constexpr int voce_dalle_bandiere(const GameState& p, const Battuta& b)
{
    for(int v = 0; v < 2; ++v)
    {
        if(b.accende[v] != NESSUNA_BANDIERA && accesa(p, int(b.accende[v])))
        {
            return v;
        }
    }

    for(int v = 0; v < 2; ++v)
    {
        if(b.accende[v] == NESSUNA_BANDIERA && b.accende[1 - v] != NESSUNA_BANDIERA && ! accesa(p, int(b.accende[1 - v])))
        {
            return v;
        }
    }

    return -1;
}

// Una scelta fatta: accende la bandiera della voce e, per la prima voce, consuma l'oggetto.
constexpr void scegli(GameState& p, const Battuta& b, int voce)
{
    accendi_una(p, b.accende[voce]);

    if(voce == 0 && b.consuma >= 0 && p.oggetti[b.consuma] > 0)
    {
        --p.oggetti[b.consuma];
    }
}

// Le scelte di una scena senza recitarla (il giro di tutta la storia): ogni menu prende la voce data. Le
// righe OBIETTIVO che valgono aggiornano l'obiettivo della cronaca, come nella recita.
constexpr void scegli_tutto(GameState& p, int k, int voce, const Scena* tabella = SCENA)
{
    const Scena& s = tabella[k];
    int scelta = -1;

    for(int i = s.prima_battuta; i < s.prima_battuta + s.battute; ++i)
    {
        const Battuta& b = BATTUTA[i];

        if(b.tipo == TipoBattuta::SCELTA && vale(p, b.guardia, scelta))
        {
            scelta = voce;
            scegli(p, b, voce);
        }
        else if(b.tipo == TipoBattuta::OBIETTIVO && vale(p, b.guardia, scelta))
        {
            segna_obiettivo(p, b);      // come nella recita (Storia::recita_battute)
        }
        else if(! vale(p, b.guardia, scelta))
        {
            scelta = scelta_dopo_il_salto(b, scelta);
        }
    }
}

// Entrando in un'area: chi sale agli Stradoni durante il digiuno senza aver deciso del borgo l'ha
// lasciato fuori (copione v2, A1-05b). Fuori dalle stanze della gola le ferite dei miasmi guariscono (T2).
// L'area e' vista (MOB).
constexpr void all_ingresso(GameState& p, int area)
{
    segna_area_vista(p, area);

    if(area == int(mondo::AreaId::MONTE_INGINO) && accesa(p, Bandiera::CITTA_IN_DIGIUNO) &&
       ! accesa(p, Bandiera::BORGO_DENTRO) && ! accesa(p, Bandiera::BORGO_FUORI))
    {
        accendi(p, uint64_t(1) << int(Bandiera::BORGO_FUORI));
    }

    if(area >= 0 && area < mondo::AREE_CONTEGGIO && ! mondo::area(mondo::AreaId(area)).cupa)
    {
        for(uint8_t& f : p.ferite)
        {
            f = 0;
        }
    }
}

[[nodiscard]] constexpr bool fatta(const GameState& p, int scena)
{
    return bit_acceso(p.scene_fatte, p.scene_coda, scena);
}

// L'obiettivo della cronaca ricavato dalle scene fatte (un salvataggio v3 non l'ha): l'ultima riga OBIETTIVO
// che vale nell'ultima scena fatta, nell'ordine del copione, che ne ha una. NESSUN_OBIETTIVO se nessuna.
[[nodiscard]] constexpr uint8_t ricava_obiettivo(const GameState& p)
{
    uint8_t trovato = NESSUN_OBIETTIVO;

    for(int k = 0; k < SCENE; ++k)
    {
        if(! fatta(p, k))
        {
            continue;
        }

        const Scena& s = SCENA[k];
        int scelta = -1;

        for(int i = s.prima_battuta; i < s.prima_battuta + s.battute; ++i)
        {
            const Battuta& b = BATTUTA[i];

            if(b.tipo == TipoBattuta::SCELTA && vale(p, b.guardia, scelta))
            {
                scelta = voce_dalle_bandiere(p, b);
            }
            else if(b.tipo == TipoBattuta::OBIETTIVO && vale(p, b.guardia, scelta))
            {
                int o = obiettivo_del_testo(b.testo);
                trovato = o >= 0 && OBIETTIVO[o].quest < 0 ? uint8_t(o) : trovato;
            }
            else if(! vale(p, b.guardia, scelta))
            {
                scelta = scelta_dopo_il_salto(b, scelta);
            }
        }
    }

    return trovato;
}

// Dopo aver caricato uno slot: l'area dove si riprende e quelle delle scene fatte sono viste;
// l'obiettivo si ricava sempre dalle scene fatte: il numero salvato vale solo per la ROM che l'ha scritto (il 21
// dicembre 2026 gli obiettivi sono passati da 10 a 12). Non cambia nulla in uno
// stato gia' coerente: ricaricare due volte da' lo stesso stato.
constexpr void dopo_il_caricamento(GameState& p)
{
    segna_area_vista(p, p.area);

    for(int k = 0; k < SCENE; ++k)
    {
        if(fatta(p, k))
        {
            segna_area_vista(p, SCENA[k].area);
        }
    }

    p.obiettivo = ricava_obiettivo(p);
}

static_assert(SCENE <= 64, "le scene fatte stanno in 8 byte di GameState");
static_assert(int(Bandiera::CONTEGGIO) <= 64, "le bandiere della storia stanno in 8 byte di GameState");

// La scena k parte nell'area 'area' (NESSUNA_AREA per quelle a schermo intero)? Le scene degli atti che questa ROM non
// racconta (SCENE_APERTE) non sono mai pronte.
[[nodiscard]] constexpr bool pronta(const GameState& p, int k, int area, const Scena* tabella = SCENA)
{
    const Scena& s = tabella[k];
    uint64_t v = bandiere(p);
    return (tabella != SCENA || k < SCENE_APERTE) && ! fatta(p, k) && s.area == area && (v & s.richieste) == s.richieste && (v & s.vietate) == 0 &&
           (s.segue < 0 || fatta(p, s.segue));
}

// La prima scena pronta nell'area, -1 se nessuna.
[[nodiscard]] constexpr int prossima_scena(const GameState& p, int area, const Scena* tabella = SCENA, int quante = SCENE)
{
    for(int k = 0; k < quante; ++k)
    {
        if(pronta(p, k, area, tabella))
        {
            return k;
        }
    }

    return -1;
}

// La cartolina del luogo che parte entrando nell'area (INGRESSO; C7S agli Stradoni, F10): la cutscene
// (regia::CUTSCENE_DATI) se la sua scena e' pronta in quest'area e la cutscene non e' ancora vista, -1 se
// nessuna. Vista una volta (regia::segna_vista) non riparte, ne' qui ne' come inserto della scena.
[[nodiscard]] constexpr int cutscene_all_ingresso(const GameState& p, int area)
{
    for(int i = 0; i < INGRESSI; ++i)
    {
        const Ingresso& n = INGRESSO[i];

        if(n.scena >= 0 && pronta(p, n.scena, area) && ! regia::vista(p, n.regia))
        {
            return n.regia;
        }
    }

    return -1;
}

// --- Le battaglie a meta' scena (F10, B-03) ------------------------------------------------------------
// L'indice in BATTAGLIA_A_META della scena k, -1 se la sua battaglia (se ne ha una) si combatte alla fine.
[[nodiscard]] constexpr int a_meta_della_scena(int k)
{
    for(int i = 0; i < BATTAGLIE_A_META; ++i)
    {
        if(BATTAGLIA_A_META[i].scena == k)
        {
            return i;
        }
    }

    return -1;
}

// Prima di quale battuta (indice in BATTUTA) si combatte la battaglia della scena k: a meta', o dopo l'ultima.
[[nodiscard]] constexpr int battuta_della_battaglia(int k)
{
    int i = a_meta_della_scena(k);
    return i >= 0 ? int(BATTAGLIA_A_META[i].battuta) : SCENA[k].prima_battuta + SCENA[k].battute;
}

// La battaglia della scena k e' ancora da combattere: ce l'ha, e se e' a meta' scena non e' gia' vinta (i
// Guerrieri della Roccia di B-03 si battono una volta sola, GUERRIERI_VINTI).
[[nodiscard]] constexpr bool battaglia_da_combattere(const GameState& p, int k)
{
    int i = a_meta_della_scena(k);
    return SCENA[k].battaglia >= 0 && (i < 0 || BATTAGLIA_A_META[i].vinta == NESSUNA_BANDIERA ||
                                       ! accesa(p, int(BATTAGLIA_A_META[i].vinta)));
}

// La battaglia a meta' della scena k vinta: la sua bandiera, se ne ha una, si accende. Nulla per le altre scene.
constexpr void vinta_a_meta(GameState& p, int k)
{
    int i = a_meta_della_scena(k);

    if(i >= 0)
    {
        accendi_una(p, BATTAGLIA_A_META[i].vinta);
    }
}

// I Guerrieri di B-03 non sono uno scontro sulla mappa (SCONTRI_SULLA_MAPPA): la scena parte sotto l'arco
// (INNESCO), e Storia::aggiorna lo riconosce perche' il suo incontro non e' in quella tabella.
static_assert(progressione::scontro_dell_incontro(battaglia::INCONTRO_GUERRIERI) < 0 &&
              progressione::scontro_dell_incontro(battaglia::INCONTRO_FORNACE) < 0 &&
              progressione::scontro_dell_incontro(battaglia::INCONTRO_INFILTRATO) < 0, "un incontro di F10 si scambia per uno sulla mappa");

// Ogni battaglia di una scena sta fra due battute: prima le parole che la aprono, dopo quelle della vittoria. Una
// battaglia dopo l'ultima battuta vorrebbe dire leggere com'e' finita prima di combatterla.
[[nodiscard]] constexpr bool battaglie_fra_le_battute()
{
    for(int k = 0; k < SCENE; ++k)
    {
        int b = battuta_della_battaglia(k);

        if(SCENA[k].battaglia >= 0 && (b <= SCENA[k].prima_battuta || b >= SCENA[k].prima_battuta + SCENA[k].battute))
        {
            return false;
        }
    }

    return true;
}

static_assert(battaglie_fra_le_battute(), "una scena racconta la battaglia prima di combatterla");

// La scena finita (battute lette, battaglia vinta): accende le sue bandiere e si segna fatta. Una battaglia a
// meta' scena e' vinta anche nel giro senza camminare (gioca_tutta), dove le battaglie si danno per vinte.
constexpr void chiudi_scena(GameState& p, int k, const Scena* tabella = SCENA)
{
    accendi(p, tabella[k].imposta);

    if(tabella == SCENA)
    {
        vinta_a_meta(p, k);
    }

    accendi_bit(p.scene_fatte, p.scene_coda, k);
}

// La scena che contiene uno scontro sulla mappa (battaglia::INCONTRO), -1 se nessuna.
[[nodiscard]] constexpr int scena_dello_scontro(int incontro, const Scena* tabella = SCENA, int quante = SCENE)
{
    for(int k = 0; k < quante; ++k)
    {
        if(tabella[k].battaglia == incontro)
        {
            return k;
        }
    }

    return -1;
}

// Un nemico sulla mappa c'e' solo quando la sua scena e' pronta: niente Pattuglia al Teatro prima che
// la storia ci porti, niente doppia battaglia dopo. Toccarlo fa partire la scena (con la battaglia).
// La bandiera della storia che dice uno scontro vinto: con lei accesa il nemico non torna, anche se
// la scena fosse ancora da chiudere (un salvataggio a meta').
inline constexpr Bandiera BANDIERA_DELLO_SCONTRO[] = {      // nell'ordine di progressione::SCONTRI_SULLA_MAPPA
    Bandiera::ANTONIO_NEL_GRUPPO,
    Bandiera::IMBOSCATA_STRADONI,
    Bandiera::CORRADO_SCONFITTO,
    Bandiera::VALERIO_SCONFITTO,
};

static_assert(int(sizeof(BANDIERA_DELLO_SCONTRO) / sizeof(BANDIERA_DELLO_SCONTRO[0])) == progressione::SCONTRI,
              "uno scontro sulla mappa senza la bandiera che lo dice vinto");

[[nodiscard]] constexpr bool scontro_attivo(const GameState& p, int incontro)
{
    int k = scena_dello_scontro(incontro);
    int s = progressione::scontro_dell_incontro(incontro);
    return k >= 0 && s >= 0 && pronta(p, k, SCENA[k].area) && ! accesa(p, BANDIERA_DELLO_SCONTRO[s]);
}

// La battaglia della scena k adesso (battaglia::INCONTRO): al passo (A2-10), con GIUSTIZIA_OFFERTA, i tre sono avvisati
// e arrivano prima degli uomini di Corrado, e resta la seconda ondata sola.
[[nodiscard]] constexpr int incontro_della_scena_ora(const GameState& p, int k)
{
    int b = SCENA[k].battaglia;
    bool giustizia = accesa(p, Bandiera::GIUSTIZIA_OFFERTA);

    switch(b)
    {
        case battaglia::INCONTRO_PASSO:
            return giustizia ? battaglia::INCONTRO_PASSO_CORRADO : b;

        case battaglia::INCONTRO_TORRE:             // A3-02: la porta rinforzata col ferro di Q-SM01, un'ondata in meno
            return accesa(p, int(Q_SM01_CONSEGNATA)) ? battaglia::INCONTRO_TORRE_BREVE : b;

        case battaglia::INCONTRO_PORTA:             // A3-05: Rinaldo secondo D4 e D6; avvisati, non si combatte
        {
            bool vescovo = accesa(p, Bandiera::ILARIO_AL_VESCOVO);
            return giustizia && vescovo ? -1 : (giustizia || vescovo ? battaglia::INCONTRO_PORTA_BREVE : b);
        }

        default:
            return b;
    }
}

// La cutscene della scena k adesso: il secondo vetro (A2-13) cambia secondo chi ha giudicato Ilario (D6).
[[nodiscard]] constexpr int regia_della_scena(const GameState& p, int k)
{
    int r = SCENA[k].regia;
    bool solo = accesa(p, Bandiera::ILARIO_AI_CONSOLI);         // il canonico nel secondo vetro (D6)

    if(r == int(regia::CutsceneId::C12))
    {
        return solo ? int(regia::CutsceneId::C12S) : r;
    }

    if(r == int(regia::CutsceneId::C15))                        // la fine: anche il vetro della porta (D8)
    {
        bool giudizio = accesa(p, Bandiera::GIUDIZIO_PROMESSO);
        return int(giudizio ? (solo ? regia::CutsceneId::C15GS : regia::CutsceneId::C15G) :
                              (solo ? regia::CutsceneId::C15S : regia::CutsceneId::C15));
    }

    return r;
}

inline constexpr int INCONTRO_DEL_TEATRO = 0;     // la Pattuglia Perugina che circonda Antonio (A1-04)

// Chi c'e' nel gruppo in battaglia: Ubaldo sempre, Giorgio dall'ultimatum, Antonio da quando e' salvato
// (al Teatro, nella sua battaglia, e' gia' li': c'e' da ospite).
[[nodiscard]] constexpr uint8_t gruppo(const GameState& p, int incontro)
{
    uint8_t g = 1;
    g = uint8_t(g | (accesa(p, Bandiera::GIORGIO_NEL_GRUPPO) ? 2 : 0));
    bool antonio = accesa(p, Bandiera::ANTONIO_NEL_GRUPPO) || incontro == INCONTRO_DEL_TEATRO;
    return uint8_t(g | (antonio ? 4 : 0));
}

// La fase degli NPC dalle bandiere (README del copione): FESTA a porte aperte, FAME dall'Atto III, ASSEDIO dall'Atto II, MATTINO dopo i titoli di coda, NOTTE dal
// rientro da Porta Metauro, DIGIUNO da quando la citta' si chiude, prima ULTIMATUM.
[[nodiscard]] constexpr Fase fase_npc(const GameState& p)
{
    if(accesa(p, Bandiera::GUBBIO_SALVA))
    {
        return Fase::FESTA;
    }

    if(accesa(p, Bandiera::ATTO_III_INIZIATO))
    {
        return Fase::FAME;
    }

    if(accesa(p, Bandiera::ATTO_II_INIZIATO))
    {
        return Fase::ASSEDIO;
    }

    if(accesa(p, Bandiera::CRONACA_V1_FINITA))
    {
        return Fase::MATTINO;
    }

    if(accesa(p, Bandiera::RIENTRO_PORTA_METAURO))
    {
        return Fase::NOTTE;
    }

    return accesa(p, Bandiera::CITTA_IN_DIGIUNO) ? Fase::DIGIUNO : Fase::ULTIMATUM;
}

// Un NPC d'ambiente che la storia ha portato via: Ilario, giudicato dai consoli, sta nelle celle fino alla festa.
[[nodiscard]] constexpr bool npc_assente(const GameState& p, int npc)
{
    return npc == NPC_ILARIO && accesa(p, Bandiera::ILARIO_AI_CONSOLI) && ! accesa(p, Bandiera::GUBBIO_SALVA);
}

// Quelli del borgo (Npc::del_borgo) stanno dentro le mura, in Sant'Andrea: dal digiuno con BORGO_DENTRO, dalla prima notte
// d'assedio se gli si e' aperto allora (BORGO_ACCOLTO, la scena facoltativa A2-03b), dal primo sasso
// (A2-12, Guido apre Porta Romana) comunque; alla festa tornano a casa.
[[nodiscard]] constexpr bool borgo_dentro(const GameState& p)
{
    return ! accesa(p, Bandiera::GUBBIO_SALVA) &&
           (accesa(p, Bandiera::ATTO_II_COMPLETATO) || accesa(p, Bandiera::BORGO_ACCOLTO) ||
            (accesa(p, Bandiera::BORGO_DENTRO) && fase_npc(p) != Fase::ULTIMATUM));
}

// Quando in citta' e' notte: da una tappa della storia a un'altra. La tappa e' una bandiera accesa o una scena
// fatta. Non e' la fase degli NPC: negli atti II e III la notte cade dentro una fase, e una fase ha giorno e notte.
struct Tappa
{
    enum class Tipo : uint8_t { ACCESA, FATTA };

    Tipo tipo;
    uint8_t indice;         // Bandiera (0-127), o l'indice in SCENA
};

struct Intervallo
{
    Tappa da;
    Tappa a;                // escluso: arrivati qui l'intervallo e' finito
};

inline constexpr Intervallo NOTTE[] = {
    { { Tappa::Tipo::ACCESA, uint8_t(Bandiera::RIENTRO_PORTA_METAURO) },
      { Tappa::Tipo::ACCESA, uint8_t(Bandiera::CRONACA_V1_FINITA) } },
    // la prima notte d'assedio: dalle mura (A2-03) alle prime luci, dopo l'incontro sulla strada (A2-06)
    { { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A2-03")) },
      { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A2-06")) } },
    // la seconda: dal Duomo (A2-07b) al ritorno dal passo (A2-10b)
    { { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A2-07b")) },
      { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A2-10b")) } },
    // Atto III: la quarta notte, dal Teatro a Porta Metauro (A3-06, A3-05)
    { { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A3-06")) },
      { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A3-05")) } },
    // la quinta: dalla processione (A3-07) all'alba nel campo (A3-10)
    { { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A3-07")) },
      { Tappa::Tipo::FATTA, uint8_t(scena_del_copione("A3-10")) } },
};

[[nodiscard]] constexpr bool passato(const GameState& p, const Tappa& m)
{
    return m.tipo == Tappa::Tipo::FATTA ? fatta(p, int(m.indice)) : accesa(p, int(m.indice));
}

[[nodiscard]] constexpr bool dentro(const GameState& p, const Intervallo& i)
{
    return passato(p, i.da) && ! passato(p, i.a);
}

[[nodiscard]] constexpr bool di_notte(const GameState& p)
{
    for(const Intervallo& i : NOTTE)
    {
        if(dentro(p, i))
        {
            return true;
        }
    }

    return false;
}

inline constexpr int INCONTRO_DI_CORRADO = 2;     // il duello sul Condotto (B-04)

// Gli scudi in meno dei nemici di uno scontro (Battaglia::ricomincia): Corrado ne ha uno in meno se Q-SM01
// e' consegnata (il ferro di Raniero torna alle fornaci della citta') o se Rufino ha detto che col calore il
// ferro si apre (RUFINO_ASCOLTATO). Le due cose non si sommano (copione 02 e 04, «uno scudo in meno»).
[[nodiscard]] constexpr int scudi_in_meno(const GameState& p, int incontro)
{
    return incontro == INCONTRO_DI_CORRADO && (accesa(p, int(RUFINO_ASCOLTATO)) || accesa(p, int(Q_SM01_CONSEGNATA)))
           ? 1 : 0;
}

// Chi e' a digiuno in battaglia (un bit per Santo, Battaglia::ricomincia): Ubaldo nel DIGIUNO, da
// CITTA_IN_DIGIUNO al rientro da Porta Metauro (B-05, RIENTRO_PORTA_METAURO), non usa il cibo e nessuno
// glielo da' (README del copione: «durante il DIGIUNO Ubaldo non puo' usare il cibo fino al rientro in
// citta'»; A1-05: «Il digiuno e' per chi prega. Chi combatte, mangi»).
[[nodiscard]] constexpr uint8_t a_digiuno(const GameState& p)
{
    return accesa(p, Bandiera::CITTA_IN_DIGIUNO) && ! accesa(p, Bandiera::RIENTRO_PORTA_METAURO)
           ? uint8_t(1 << battaglia::UBALDO) : uint8_t(0);
}

// I Ceri risvegliati in battaglia (Battaglia::ricomincia(..., ceri)): da A1-08 (CERI_RISVEGLIATI) il Fervore dei
// Santi parte piu' alto (battaglia::FERVORE_CERI). La bandiera si accende a fine scena: gli Spettri del Dubbio,
// nella stessa scena, si combattono ancora senza.
[[nodiscard]] constexpr bool ceri_accesi(const GameState& p)
{
    return accesa(p, Bandiera::CERI_RISVEGLIATI);
}

// I tre ceri sui supporti davanti all'altare della Basilica (le celle 'e' di mondo/aree/basilica_interno.area,
// 2x4 celle ciascuno: qui la cella in alto a sinistra). Con i Ceri risvegliati sopra ognuno arde una fiamma
// (FIGURA_FIAMMA_CERO, uno sprite 16x16 come i forzieri); prima restano spenti. Regola di Cioti: i ceri stanno
// solo dentro la Basilica. tests/test_storia_v2.py controlla le celle sulla griglia dell'area.
struct CeroAltare
{
    int8_t area;                  // mondo::AreaId
    uint8_t tx;
    uint8_t ty;
};

inline constexpr int CERI_ALTARE = 3;
inline constexpr CeroAltare CERO_ALTARE[CERI_ALTARE] = {
    { int8_t(mondo::AreaId::BASILICA_INTERNO), 9, 10 },
    { int8_t(mondo::AreaId::BASILICA_INTERNO), 15, 10 },
    { int8_t(mondo::AreaId::BASILICA_INTERNO), 21, 10 },
};

// Quante fiamme ardono nell'area: tre nella Basilica con i Ceri risvegliati, altrimenti nessuna.
[[nodiscard]] constexpr int fiamme_dei_ceri(const GameState& p, int area)
{
    int quante = 0;

    for(int k = 0; k < CERI_ALTARE; ++k)
    {
        quante += CERO_ALTARE[k].area == area && ceri_accesi(p);
    }

    return quante;
}

// Una quest si consegna se e' gia' stata data (la sua bandiera di partenza), prima della sua scadenza
// (ATTO_I_COMPLETATO: la conferma dell'alba che avvia E-01; regola «nessuna quest si perde») e una volta sola.
[[nodiscard]] constexpr bool quest_consegnabile(const GameState& p, int q)
{
    const Quest& d = QUEST_V1[q];
    return accesa(p, d.da) && ! accesa(p, d.entro) && ! accesa(p, int(d.consegnata));
}

// Presa e mai consegnata, e il suo tempo e' passato: il datore non c'e' piu', e il diario non manda piu' a riferire.
[[nodiscard]] constexpr bool quest_scaduta(const GameState& p, int q)
{
    const Quest& d = QUEST_V1[q];
    return accesa(p, int(QUEST_GIOCO[q].presa)) && accesa(p, d.entro) && ! accesa(p, int(d.consegnata));
}

// Quanti pezzi del premio di una quest non entrano nella bisaccia: glieli paga in denari negozio::paga_l_avanzo().
[[nodiscard]] constexpr int avanzo_del_premio(const GameState& p, int q)
{
    const Quest& d = QUEST_V1[q];
    int troppi = p.oggetti[d.oggetto] + d.quanti - battaglia::OGGETTI[d.oggetto].massimo;
    return troppi > 0 ? troppi : 0;
}

// La quest q e' stata presa dal datore (la sua proposta e' stata detta).
[[nodiscard]] constexpr bool presa(const GameState& p, int q)
{
    return accesa(p, int(QUEST_GIOCO[q].presa));
}

// L'obiettivo e' finito: tutti i pezzi raccolti (3 blocchi, 4 radici, la Rosa).
[[nodiscard]] constexpr bool obiettivo_fatto(const GameState& p, int q)
{
    return pezzi_raccolti(p, q) == QUEST_GIOCO[q].pezzi;
}

// Si puo' consegnare adesso: nel suo tempo, non ancora consegnata, presa e con l'obiettivo finito.
[[nodiscard]] constexpr bool quest_pronta(const GameState& p, int q)
{
    return quest_consegnabile(p, q) && presa(p, q) && obiettivo_fatto(p, q);
}

// La consegna di una quest (presa e con l'obiettivo finito, quest_pronta): accende la sua bandiera, da' il
// premio (fino al massimo che se ne porta) e ESPERIENZA_QUEST a ogni Santo. Ritorna false, e non cambia
// nulla, se la quest non si puo' consegnare (fuori tempo, gia' consegnata, non presa, obiettivo a meta').
// 'saliti' dice chi e' salito.
constexpr bool consegna_quest(GameState& p, int q, bool (&saliti)[battaglia::EROI])
{
    for(bool& s : saliti)
    {
        s = false;
    }

    if(q < 0 || q >= QUEST || ! quest_pronta(p, q))
    {
        return false;
    }

    const Quest& d = QUEST_V1[q];
    accendi_una(p, d.consegnata);
    int quanti = p.oggetti[d.oggetto] + d.quanti;
    int massimo = battaglia::OGGETTI[d.oggetto].massimo;
    p.oggetti[d.oggetto] = uint8_t(quanti > massimo ? massimo : quanti);
    progressione::assegna_esperienza_fissa(p, progressione::ESPERIENZA_QUEST, saliti);
    return true;
}

// --- I datori, gli oggetti da raccogliere, gli indizi e l'infiltrato (SV2c) -----------------------------

// Cosa dice il datore di una quest adesso. ASSENTE: prima che la quest si prenda (o dopo E-01) non c'e'.
enum class Momento : uint8_t
{
    ASSENTE,
    PROPOSTA,
    ATTESA,
    CONSEGNA,
    DOPO,
};

[[nodiscard]] constexpr Momento momento_del_datore(const GameState& p, int q)
{
    if(accesa(p, int(QUEST_V1[q].consegnata)))
    {
        return Momento::DOPO;
    }

    if(! quest_consegnabile(p, q))
    {
        return Momento::ASSENTE;
    }

    if(! presa(p, q))
    {
        return Momento::PROPOSTA;
    }

    return obiettivo_fatto(p, q) ? Momento::CONSEGNA : Momento::ATTESA;
}

// La proposta detta: la quest e' presa. False (e nulla cambia) se il datore non era alla proposta.
constexpr bool prendi_quest(GameState& p, int q)
{
    if(momento_del_datore(p, q) != Momento::PROPOSTA)
    {
        return false;
    }

    accendi_una(p, QUEST_GIOCO[q].presa);
    return true;
}

// Le righe di FRASE_QUEST che il datore dice in quel momento (il dopo secondo la fase).
[[nodiscard]] constexpr Righe righe_del_datore(const GameState& p, int q, Momento m)
{
    const QuestGioco& g = QUEST_GIOCO[q];

    switch(m)
    {
        case Momento::PROPOSTA:
            return g.proposta;
        case Momento::ATTESA:
            return g.attesa;
        case Momento::CONSEGNA:
            return g.consegna;
        case Momento::DOPO:
            return g.dopo[int(fase_npc(p))];
        case Momento::ASSENTE:
        default:
            break;
    }

    return Righe{ 0, 0 };
}

// Il contatto con un oggetto da raccogliere: i piedi a meno di tanti pixel dal centro della sua cella.
inline constexpr int DISTANZA_RACCOLTA = 10;

// Un oggetto c'e' finche' non e' raccolto, anche se la quest non e' presa (regola «nessuna quest si perde»):
// non legge la fase, quindi le radici della gola ci sono anche dopo B-05. Se ne va quando la quest scade.
// Gli oggetti degli incarichi degli atti nuovi invece ci sono solo a incarico preso, finche' si puo' consegnare.
[[nodiscard]] constexpr bool raccolta_presente(const GameState& p, int k)
{
    int q = RACCOLTA[k].quest;
    return ! accesa(p, int(RACCOLTA[k].bandiera)) &&
           (q < QUEST_ATTO_I ? ! accesa(p, QUEST_V1[q].entro) : presa(p, q) && quest_consegnabile(p, q));
}

// --- Le guardie delle fornaci (F10, Q-SM01) -------------------------------------------------------------
// Un Guerriero della Roccia davanti a ogni blocco di ferro: c'e' finche' non e' battuto (la sua bandiera), anche
// se la quest non e' presa, come il blocco. Quando la quest scade se ne vanno tutti e due: «Ancora 2» prometterebbe una
// consegna che non c'e' piu'. Toccarlo avvia la battaglia (INCONTRO_FORNACE); vinta, non torna.
static_assert(INCONTRO_FORNACE == battaglia::INCONTRO_FORNACE, "la guardia della fornace e' l'incontro della fornace");

[[nodiscard]] constexpr bool guardia_presente(const GameState& p, int k)
{
    const GuardiaFornace& g = GUARDIA_FORNACE[k];
    return ! accesa(p, int(g.bandiera)) && ! accesa(p, QUEST_V1[RACCOLTA[g.raccolta].quest].entro);
}

// La guardia che il giocatore tocca nell'area (la distanza degli scontri sulla mappa), -1 se nessuna.
[[nodiscard]] constexpr int guardia_toccata(const GameState& p, int area, int x, int y)
{
    for(int k = 0; k < GUARDIE_FORNACE; ++k)
    {
        const GuardiaFornace& g = GUARDIA_FORNACE[k];
        int dx = x - mondo::piedi_x(g.tx);
        int dy = y - mondo::piedi_y(g.ty);

        if(g.area == area && guardia_presente(p, k) && dx > -progressione::DISTANZA_CONTATTO &&
           dx < progressione::DISTANZA_CONTATTO && dy > -progressione::DISTANZA_CONTATTO &&
           dy < progressione::DISTANZA_CONTATTO)
        {
            return k;
        }
    }

    return -1;
}

// La battaglia con la guardia k vinta: la bandiera si accende. False (e nulla cambia) se era gia' battuta.
constexpr bool batti_la_guardia(GameState& p, int k)
{
    if(k < 0 || k >= GUARDIE_FORNACE || ! guardia_presente(p, k))
    {
        return false;
    }

    accendi_una(p, GUARDIA_FORNACE[k].bandiera);
    return true;
}

// --- Le vedette degli atti II e III ---------------------------------------------------------------------------------
[[nodiscard]] constexpr bool vedetta_presente(const GameState& p, int k)
{
    const Vedetta& v = VEDETTA[k];
    return fatta(p, int(v.da)) && ! accesa(p, int(v.bandiera)) && ! accesa(p, int(v.fino)) &&
           (v.solo == NESSUNA_BANDIERA || accesa(p, int(v.solo)));
}

// La vedetta che il giocatore tocca nell'area, -1 se nessuna.
[[nodiscard]] constexpr int vedetta_toccata(const GameState& p, int area, int x, int y)
{
    for(int k = 0; k < VEDETTE; ++k)
    {
        const Vedetta& v = VEDETTA[k];
        int dx = x - mondo::piedi_x(v.tx);
        int dy = y - mondo::piedi_y(v.ty);

        if(v.area == area && vedetta_presente(p, k) && dx > -progressione::DISTANZA_CONTATTO &&
           dx < progressione::DISTANZA_CONTATTO && dy > -progressione::DISTANZA_CONTATTO &&
           dy < progressione::DISTANZA_CONTATTO)
        {
            return k;
        }
    }

    return -1;
}

constexpr void batti_la_vedetta(GameState& p, int k)
{
    accendi_una(p, VEDETTA[k].bandiera);
}

// Il trasporto dopo la scena k (indice in TRASPORTO), -1 se si resta dove si e'.
[[nodiscard]] constexpr int trasporto_dopo(const GameState& p, int k)
{
    for(int i = 0; i < TRASPORTI; ++i)
    {
        if(int(TRASPORTO[i].scena) == k && accesa(p, int(TRASPORTO[i].bandiera)))
        {
            return i;
        }
    }

    return -1;
}

// L'oggetto k si puo' prendere: c'e', e nessuna guardia ancora in piedi lo guarda («battuto il guerriero, il
// blocco si raccoglie toccando la fornace»). Le radici non hanno guardie.
[[nodiscard]] constexpr bool raccolta_libera(const GameState& p, int k)
{
    if(! raccolta_presente(p, k))
    {
        return false;
    }

    for(int g = 0; g < GUARDIE_FORNACE; ++g)
    {
        if(GUARDIA_FORNACE[g].raccolta == k && guardia_presente(p, g))
        {
            return false;
        }
    }

    return true;
}

// L'oggetto che il giocatore tocca nell'area, -1 se nessuno (o se una guardia lo guarda ancora).
[[nodiscard]] constexpr int raccolta_toccata(const GameState& p, int area, int x, int y)
{
    for(int k = 0; k < RACCOLTE; ++k)
    {
        const Raccolta& r = RACCOLTA[k];
        int dx = x - mondo::piedi_x(r.tx);
        int dy = y - mondo::piedi_y(r.ty);

        if(r.area == area && raccolta_libera(p, k) && dx > -DISTANZA_RACCOLTA && dx < DISTANZA_RACCOLTA &&
           dy > -DISTANZA_RACCOLTA && dy < DISTANZA_RACCOLTA)
        {
            return k;
        }
    }

    return -1;
}

// Raccoglie l'oggetto k: accende la sua bandiera (il contatore della quest sale). False se era gia' preso o se
// la sua guardia e' ancora in piedi. Dopo, le righe di raccolta della quest (QUEST_GIOCO[q].raccolta) valgono
// secondo il nuovo contatore.
constexpr bool raccogli(GameState& p, int k)
{
    if(k < 0 || k >= RACCOLTE || ! raccolta_libera(p, k))
    {
        return false;
    }

    accendi_una(p, RACCOLTA[k].bandiera);
    return true;
}

// Gli indizi di una quest (Q-SP01, le strofe di Q-SM02) si chiedono finche' e' presa, l'obiettivo non e' finito e si
// consegna.
[[nodiscard]] constexpr bool indizi_attivi(const GameState& p, int q)
{
    return presa(p, q) && ! obiettivo_fatto(p, q) && quest_consegnabile(p, q);
}

// L'indizio che l'NPC d'ambiente 'npc' dice dopo le sue battute, -1 se nessuno (o se gli indizi non sono attivi).
[[nodiscard]] constexpr int indizio_dell_npc(const GameState& p, int npc)
{
    for(int k = 0; k < INDIZI; ++k)
    {
        if(INDIZIO[k].npc == npc && indizi_attivi(p, INDIZIO[k].quest))
        {
            return k;
        }
    }

    return -1;
}

[[nodiscard]] constexpr int indizi_trovati(const GameState& p, int q)
{
    int n = 0;

    for(const Indizio& i : INDIZIO)
    {
        n += i.quest == q && accesa(p, int(i.bandiera)) ? 1 : 0;
    }

    return n;
}

[[nodiscard]] constexpr int indizi_in_tutto(int q)
{
    int n = 0;

    for(const Indizio& i : INDIZIO)
    {
        n += i.quest == q ? 1 : 0;
    }

    return n;
}

// Accende l'indizio k. True se e' quello che li completa (la prima volta): allora si dicono le righe
// 'completi' della sua quest.
constexpr bool trova_indizio(GameState& p, int k)
{
    int q = INDIZIO[k].quest;
    int tutti = indizi_in_tutto(q);
    bool tutti_prima = indizi_trovati(p, q) == tutti;
    accendi_una(p, INDIZIO[k].bandiera);
    return ! tutti_prima && indizi_trovati(p, q) == tutti;
}

// L'infiltrato sta sotto le Logge con i tre indizi, finche' la Rosa non e' ripresa.
[[nodiscard]] constexpr bool infiltrato_presente(const GameState& p)
{
    return indizi_attivi(p, QUEST_DEGLI_INDIZI) &&
           indizi_trovati(p, QUEST_DEGLI_INDIZI) == indizi_in_tutto(QUEST_DEGLI_INDIZI);
}

// L'area dove andare per la quest q, presa e ancora in tempo: il segnalino della mappa. Con l'obiettivo finito da chi l'ha
// chiesta; se no dal primo pezzo che manca (un oggetto, o l'NPC che sa la strofa). Per la Rosa la citta' stessa, a partire
// dal datore: chi sa qualcosa non si dice (D157); coi tre indizi le Logge, che la riga dell'ultimo indizio nomina.
[[nodiscard]] constexpr int area_dell_incarico(const GameState& p, int q)
{
    if(obiettivo_fatto(p, q))
    {
        return QUEST_V1[q].consegna;
    }

    if(q == QUEST_DEGLI_INDIZI)
    {
        return infiltrato_presente(p) ? INFILTRATO.area : QUEST_GIOCO[q].area;
    }

    for(const Raccolta& r : RACCOLTA)
    {
        if(r.quest == q && ! accesa(p, int(r.bandiera)))
        {
            return r.area;
        }
    }

    for(const Indizio& i : INDIZIO)
    {
        if(i.quest == q && ! accesa(p, int(i.bandiera)))
        {
            return NPC_AMBIENTE[i.npc].area;
        }
    }

    return QUEST_V1[q].consegna;
}

static_assert(QUEST_GIOCO[QUEST_DEGLI_INDIZI].primo_pezzo == ROSA_RIPRESA && QUEST_GIOCO[QUEST_DEGLI_INDIZI].pezzi == 1,
              "l'obiettivo di Q-SP01 e' la Rosa");

static_assert(INFILTRATO.incontro == battaglia::INCONTRO_INFILTRATO, "l'infiltrato ha la sua battaglia (F10)");

// La battaglia con l'infiltrato vinta: la Rosa e' ripresa (l'obiettivo di Q-SP01). False se non c'era.
constexpr bool riprendi_la_rosa(GameState& p)
{
    if(! infiltrato_presente(p))
    {
        return false;
    }

    accendi_una(p, ROSA_RIPRESA);
    return true;
}

// Il giro senza camminare, quando nessuna scena e' pronta: la prima scelta di un NPC della fase che
// accende una bandiera ancora spenta prende la prima voce. E' la conferma dell'alba del console Guido
// (ALBA_CONFERMATA) per chi in B-05 ha detto «Non ancora». Ritorna true se ha acceso qualcosa.
constexpr bool risposta_di_un_npc(GameState& p)
{
    int fase = int(fase_npc(p));

    for(int i = 0; i < NPC; ++i)
    {
        const Npc& n = NPC_AMBIENTE[i];

        for(int j = n.prima_frase[fase]; n.frasi[fase] > 0 && j < n.prima_frase[fase] + n.frasi[fase]; ++j)
        {
            const Battuta& b = FRASE_NPC[j];

            if(b.tipo == TipoBattuta::SCELTA && b.accende[0] != NESSUNA_BANDIERA && vale(p, b.guardia, -1) &&
               ! accesa(p, int(b.accende[0])))
            {
                scegli(p, b, 0);
                return true;
            }
        }
    }

    return false;
}

// Il giro di tutta la storia senza camminare: si gioca la prima scena pronta nell'ordine del copione
// (ognuna nella sua area), finche' non ne resta nessuna. Ritorna quante scene sono state visitate; 'p' e'
// lo stato finale. Ogni menu di scelta prende la voce 'voce'.
constexpr int gioca_tutta(GameState& p, const Scena* tabella = SCENA, int quante = SCENE, int voce = 0)
{
    int visitate = 0;
    bool avanti = true;

    while(avanti)
    {
        avanti = false;

        for(int k = 0; k < quante && ! avanti; ++k)
        {
            if(pronta(p, k, tabella[k].area, tabella))
            {
                if(tabella == SCENA)
                {
                    scegli_tutto(p, k, voce, tabella);
                }

                chiudi_scena(p, k, tabella);
                ++visitate;
                avanti = true;
            }
        }

        // ferma la storia, si va a parlare con chi rifa' una domanda (la conferma dell'alba)
        if(! avanti && tabella == SCENA)
        {
            avanti = risposta_di_un_npc(p);
        }
    }

    return visitate;
}

// --- La gola del Bottaccione (T2) ----------------------------------------------------------------------

// La cella che fa partire la scena k (INNESCO: B-02 sulla prima nebbia, B-03 sotto l'arco), -1 se la scena
// parte entrando nell'area come le altre.
[[nodiscard]] constexpr int cella_dell_innesco(int k)
{
    for(int i = 0; i < INNESCHI; ++i)
    {
        if(INNESCO[i].scena == k)
        {
            return int(INNESCO[i].cella);
        }
    }

    return -1;
}

// La scena k parte adesso, con il giocatore sulla cella 'cella' dell'area? Come pronta(), e per una scena con
// un innesco anche sulla cella giusta. Il giro senza camminare (gioca_tutta) usa pronta(): le celle d'innesco
// sbarrano la via (tools/disegna_gola.py), quindi camminando la scena parte comunque.
[[nodiscard]] constexpr bool pronta_qui(const GameState& p, int k, int area, int cella)
{
    int c = cella_dell_innesco(k);
    return pronta(p, k, area) && (c < 0 || c == cella);
}

// I soldati di B-03 stanno oltre l'arco finche' il piano di Corrado non e' ascoltato: poi uno e' fuggito al
// Condotto (dove Corrado aspetta) e l'altro e' il ragazzo del dilemma.
[[nodiscard]] constexpr bool sentinelle_presenti(const GameState& p)
{
    return ! accesa(p, Bandiera::PIANO_DI_CORRADO);
}

// La bottega dei conti sbarrata (INTp): col borgo dentro le mura Fazio e i suoi stanno in Sant'Andrea e la
// porta della bottega, in Sant'Agostino, non si apre.
[[nodiscard]] constexpr bool bottega_sbarrata(const GameState& p)
{
    return borgo_dentro(p);
}

// Il duello da cui non si fugge: dall'incontro con Corrado (CORRADO_INCONTRATO, acceso quando parte il duello) finche'
// non e' battuto. Persa la battaglia si torna all'ingresso del Condotto e Corrado e' ancora li': si riprova a PV pieni.
[[nodiscard]] constexpr bool duello_in_corso(const GameState& p)
{
    return accesa(p, Bandiera::CORRADO_INCONTRATO) && ! accesa(p, Bandiera::CORRADO_SCONFITTO);
}

[[nodiscard]] constexpr unsigned bit_del_varco(mondo::AreaId da, mondo::AreaId a)
{
    int v = mondo::varco_verso(da, a);
    return v >= 0 ? 1u << v : 0u;
}

// I varchi chiusi nell'area, un bit per varco (0 nessuno): la bottega sbarrata, l'uscita del Condotto durante il duello,
// la bocca delle grotte finche' la storia non ci porta (A2-04).
[[nodiscard]] constexpr unsigned varchi_chiusi(const GameState& p, int area)
{
    if(area == int(mondo::AreaId::SANT_AGOSTINO))
    {
        constexpr unsigned BOTTEGA = bit_del_varco(mondo::AreaId::SANT_AGOSTINO, mondo::AreaId::BOTTEGA_CONTI_INTERNO);
        return bottega_sbarrata(p) ? BOTTEGA : 0u;
    }

    // la strada del passo (A2-10): ci si arriva sul carro, si combatte e si riparte; a piedi, dopo
    if(area == int(mondo::AreaId::GROTTA_PECE) || area == int(mondo::AreaId::PASSO_SCHEGGIA))
    {
        constexpr unsigned SALITA = bit_del_varco(mondo::AreaId::GROTTA_PECE, mondo::AreaId::PASSO_SCHEGGIA);
        constexpr unsigned DISCESA = bit_del_varco(mondo::AreaId::PASSO_SCHEGGIA, mondo::AreaId::GROTTA_PECE);
        return accesa(p, Bandiera::CORRADO_PRESO) ? 0u : (area == int(mondo::AreaId::GROTTA_PECE) ? SALITA : DISCESA);
    }

    // dalle mura di Porta Romana e dal campo (Atto III) si esce solo con la storia, a cose fatte: tutti i varchi verso la
    // citta' chiusi; dal campo nella nebbia alle tende di Monaldo invece si passa a piedi
    if(area == int(mondo::AreaId::MURA_ROMANA))
    {
        return bit_del_varco(mondo::AreaId::MURA_ROMANA, mondo::AreaId::SANT_ANDREA);
    }

    if(area == int(mondo::AreaId::CAMPO_NEBBIA))
    {
        return bit_del_varco(mondo::AreaId::CAMPO_NEBBIA, mondo::AreaId::TEATRO_ROMANO);
    }

    if(area != int(mondo::AreaId::CONDOTTO))
    {
        return 0u;
    }

    constexpr unsigned USCITA = bit_del_varco(mondo::AreaId::CONDOTTO, mondo::AreaId::GOLA_ARCO);
    constexpr unsigned GROTTE = bit_del_varco(mondo::AreaId::CONDOTTO, mondo::AreaId::GROTTE_EREMITI);
    return (duello_in_corso(p) ? USCITA : 0u) | (fatta(p, scena_del_copione("A2-04")) ? 0u : GROTTE);
}

// Le bandiere che una scena con battaglia accende gia' quando la battaglia parte, non alla fine: l'incontro
// con Corrado (B-04). Accese, al secondo tentativo le battute non si ripetono: si torna dritti al duello.
inline constexpr uint64_t BANDIERE_ALL_INCONTRO = uint64_t(1) << int(Bandiera::CORRADO_INCONTRATO);

[[nodiscard]] constexpr uint64_t incontro_della_scena(int k)
{
    return SCENA[k].battaglia >= 0 ? SCENA[k].imposta & BANDIERE_ALL_INCONTRO : 0;
}

// La scena k e' gia' stata incontrata (le sue bandiere d'incontro accese): le battute si saltano.
[[nodiscard]] constexpr bool gia_incontrata(const GameState& p, int k)
{
    uint64_t m = incontro_della_scena(k);
    return m != 0 && (bandiere(p) & m) == m;
}

constexpr void all_incontro(GameState& p, int k)
{
    accendi(p, incontro_della_scena(k));
}

// I miasmi (B-02, «Restate nel mio passo. Finche' mi siete vicini, la benedizione vi copre»). La regola:
//  - solo dopo l'avviso di Ubaldo (MIASMI_VISTI, la scena B-02 sulla prima nebbia);
//  - solo sulla nebbia, e solo correndo (B): chi corre lascia indietro Ubaldo e la sua benedizione;
//  - ogni FRAME_PER_FERITA frame cosi', PV_PER_FERITA PV a Giorgio e ad Antonio (se sono nel gruppo); Ubaldo no;
//  - mai oltre FERITE_PERCENTO_MAX dei PV al loro livello, e in battaglia mai sotto 1 PV: nessuno muore.
// Le ferite pesano sulla prossima battaglia (Battaglia::ricomincia(..., ferite)), poi si azzerano; fuori dalla
// gola (all_ingresso) l'aria pulita le guarisce.
inline constexpr int FRAME_PER_FERITA = 30;
inline constexpr int PV_PER_FERITA = 4;
inline constexpr int FERITE_PERCENTO_MAX = 15;

[[nodiscard]] constexpr int ferite_massime(const GameState& p, int e)
{
    if(e == battaglia::UBALDO)
    {
        return 0;
    }

    int livello = p.livello[e] < 1 ? 1 : (p.livello[e] > progressione::LIVELLO_MAX ? progressione::LIVELLO_MAX : p.livello[e]);
    return progressione::statistiche_al_livello(battaglia::STATISTICHE_EROI[e], livello).pv * FERITE_PERCENTO_MAX / 100;
}

// Un frame nell'esplorazione: 'cella' quella sotto il giocatore, 'corre' se corre. 'respiro' conta i frame di
// fila nella nebbia (lo tiene chi chiama). True se i miasmi hanno appena ferito qualcuno (il lampo).
constexpr bool respira_i_miasmi(GameState& p, int cella, bool corre, int& respiro)
{
    if(! accesa(p, Bandiera::MIASMI_VISTI) || cella != int(mondo::Cella::MIASMA) || ! corre)
    {
        respiro = 0;
        return false;
    }

    if(++respiro < FRAME_PER_FERITA)
    {
        return false;
    }

    respiro = 0;
    bool ferito = false;
    uint8_t chi = gruppo(p, -1);

    for(int e = 0; e < battaglia::EROI; ++e)
    {
        int massimo = ferite_massime(p, e);

        if(((chi >> e) & 1) && p.ferite[e] < massimo)
        {
            int f = p.ferite[e] + PV_PER_FERITA;
            p.ferite[e] = uint8_t(f > massimo ? massimo : f);
            ferito = true;
        }
    }

    return ferito;
}

constexpr void guarisci(GameState& p)
{
    for(uint8_t& f : p.ferite)
    {
        f = 0;
    }
}

// I forzieri negli slarghi della gola: ci sono (chiusi) finche' la loro bandiera e' spenta; aperti restano li'.
[[nodiscard]] constexpr bool forziere_chiuso(const GameState& p, int k)
{
    return ! accesa(p, int(FORZIERE[k].bandiera));
}

// Il forziere chiuso che il giocatore tocca nell'area (come un oggetto da raccogliere), -1 se nessuno.
[[nodiscard]] constexpr int forziere_toccato(const GameState& p, int area, int x, int y)
{
    for(int k = 0; k < FORZIERI; ++k)
    {
        const Forziere& f = FORZIERE[k];
        int dx = x - mondo::piedi_x(f.tx);
        int dy = y - mondo::piedi_y(f.ty);

        if(f.area == area && forziere_chiuso(p, k) && dx > -DISTANZA_RACCOLTA && dx < DISTANZA_RACCOLTA &&
           dy > -DISTANZA_RACCOLTA && dy < DISTANZA_RACCOLTA)
        {
            return k;
        }
    }

    return -1;
}

// Apre il forziere k: l'oggetto (fino al massimo che se ne porta) e la bandiera. False se era gia' aperto.
constexpr bool apri_forziere(GameState& p, int k)
{
    if(k < 0 || k >= FORZIERI || ! forziere_chiuso(p, k))
    {
        return false;
    }

    const Forziere& f = FORZIERE[k];
    int quanti = p.oggetti[f.oggetto] + f.quanti;
    int massimo = battaglia::OGGETTI[f.oggetto].massimo;
    p.oggetti[f.oggetto] = uint8_t(quanti > massimo ? massimo : quanti);
    accendi_una(p, f.bandiera);
    return true;
}


// Le cose da esaminare negli interni (INTC): la prima a portata di parola nell'area, -1 se nessuna. Si leggono
// sempre, non cambiano niente.
inline constexpr int DISTANZA_COSA = 14;    // come DISTANZA_PAROLA in storia_scena.cpp

[[nodiscard]] constexpr int cosa_a_portata(int area, int x, int y)
{
    for(int k = 0; k < COSE; ++k)
    {
        const Cosa& c = COSA[k];
        int dx = x - mondo::piedi_x(c.tx);
        int dy = y - mondo::piedi_y(c.ty);

        if(c.area == area && dx > -DISTANZA_COSA && dx < DISTANZA_COSA && dy > -DISTANZA_COSA && dy < DISTANZA_COSA)
        {
            return k;
        }
    }

    return -1;
}

// Il dono che l'NPC d'ambiente 'npc' fa dopo le sue battute, la prima volta; -1 se nessuno o gia' fatto.
[[nodiscard]] constexpr int dono_dell_npc(const GameState& p, int npc)
{
    for(int k = 0; k < DONI; ++k)
    {
        if(DONO[k].npc == npc && ! accesa(p, int(DONO[k].bandiera)))
        {
            return k;
        }
    }

    return -1;
}

// Fa il dono k: l'oggetto (fino al massimo che se ne porta) e la bandiera. False se era gia' fatto.
constexpr bool dai_dono(GameState& p, int k)
{
    if(k < 0 || k >= DONI || accesa(p, int(DONO[k].bandiera)))
    {
        return false;
    }

    const Dono& d = DONO[k];
    int quanti = p.oggetti[d.oggetto] + d.quanti;
    int massimo = battaglia::OGGETTI[d.oggetto].massimo;
    p.oggetti[d.oggetto] = uint8_t(quanti > massimo ? massimo : quanti);
    accendi_una(p, d.bandiera);
    return true;
}


// La variante di fase della stanza (mondo::VARIANTE), -1 se nessuna: la taverna nel digiuno (vuota, gli sgabelli
// sui tavoli), la bottega dei conti dalla notte in poi con BORGO_FUORI («l'hanno rovesciata»), il passo coi carri bruciati.
[[nodiscard]] constexpr int variante_dell_area(const GameState& p, int area)
{
    if(area == int(mondo::AreaId::TAVERNA_INTERNO) && fase_npc(p) == Fase::DIGIUNO)
    {
        return int(mondo::VarianteId::TAVERNA_INTERNO_DIGIUNO);
    }

    if(area == int(mondo::AreaId::BOTTEGA_CONTI_INTERNO) && accesa(p, Bandiera::RIENTRO_PORTA_METAURO) &&
       accesa(p, Bandiera::BORGO_FUORI) && ! accesa(p, Bandiera::GUBBIO_SALVA))
    {
        return int(mondo::VarianteId::BOTTEGA_CONTI_INTERNO_ROVESCIATA);
    }

    if(area == int(mondo::AreaId::PASSO_SCHEGGIA) && accesa(p, Bandiera::CORRADO_PRESO))
    {
        return int(mondo::VarianteId::PASSO_SCHEGGIA_BRUCIATO);
    }

    if(area == int(mondo::AreaId::CAMPO_GRIFO) && accesa(p, Bandiera::MONALDO_VINTO))
    {
        return int(mondo::VarianteId::CAMPO_GRIFO_ALBA);
    }

    return -1;
}

}

#endif
