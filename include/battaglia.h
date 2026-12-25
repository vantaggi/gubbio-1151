#ifndef GUBBIO_BATTAGLIA_H
#define GUBBIO_BATTAGLIA_H

#include "battaglia_dati.h"

// La battaglia a eventi (fase F4, parte 1: solo logica). Il modello si risolve tutto qui e lascia
// una sequenza di eventi: la vista, quando ci sara', leggera' solo quelli. Riscritta sul modello
// del prototipo (tag prototipo-v0: src/battle_scene.cpp), con le decisioni del piano F4:
//   - il boss agisce due volte per turno, i comuni una; lo Shield Break le annulla tutte e due;
//   - Corrado e' IMMUNE al taglio finche' non e' ustionato;
//   - il Muro della Fede va, per difetto, sull'alleato piu' ferito;
//   - la Suprema (Boost massimo) richiede sempre la carica: un turno prima, poi il colpo;
//   - l'IA dei nemici e' a regole (docs/piano_ia_boss.md del prototipo): tabelle REGOLE e SCRIPT.
// Niente heap: array fissi. Deterministica: l'unico caso e' un xorshift32 con il suo seme, lo
// stesso del mirror Python (tools/battaglia_mirror.py). Tutto constexpr: l'autotest confronta a
// tempo di compilazione ogni battaglia con le firme che il mirror ha scritto in
// include/battaglia_attese.h.
namespace gubbio::battaglia
{

enum class EventKind : uint8_t
{
    HIT,              // danno agli PV: quantita = danno, pv_dopo = PV rimasti
    SHIELD_BREAK,     // scudo azzerato colpendo la debolezza
    BARRIER_ABSORB,   // il Muro della Fede ha assorbito: quantita = punti assorbiti
    GUARD_REDIRECT,   // il Bastione ha preso il colpo: bersaglio = chi era puntato, quantita = chi lo prende
    FERVOR_GAIN,      // Fervore guadagnato: quantita = guadagno, pv_dopo = Fervore dopo (non PV)
    BURN_TICK,        // ustione di fine round
    DEFEAT,           // l'unita' e' caduta
    BARRIER_UP,       // Muro della Fede alzato: quantita = punti di barriera
    GUARD_UP,         // Bastione alzato: quantita = round di guardia
    CHARGE,           // carica della Suprema
    BREAK_SKIP,       // azione annullata dallo Shield Break
    IMMUNE,           // colpo fisico su Corrado non ustionato, che non sia la Suprema: nessun danno
    FERVOR_SPEND,     // un eroe spende Fervore per agire: quantita = spesa, pv_dopo = Fervore rimasto
    DEF_UP,           // Scudo di Forgia: quantita = percento di Difesa in piu'
    CURA,             // un consumabile cura un alleato: quantita = PV restituiti, pv_dopo = PV dopo
    PURIFICA,         // un consumabile toglie l'ustione a un alleato
    NUOVA_ONDATA,     // caduti tutti i nemici ne arrivano altri: quantita = quale ondata (da 1), pv_dopo = quanti sono
    FERVOR_LOSS,      // Fervore portato via da un nemico: quantita = quanto, pv_dopo = Fervore rimasto
    INFURIATO,        // un nemico rimasto solo: un'azione in piu' e meno Difesa (quantita, in percento)
    INSIEME,          // le tre Supreme nello stesso round: quantita = danno, pv_dopo = PV rimasti
    RIALZATO,         // la Crescia sotto la cenere rialza un caduto a fine round: quantita = pv_dopo = PV con cui torna
    COUNT,
};

inline constexpr uint8_t TUTTI_PRESENTI = 0b111;

// I tipi che il pilota puo' emettere: tutti tranne CURA, PURIFICA e RIALZATO (i consumabili li ha solo il
// giocatore). E' la copertura che prova_battaglia e il mirror controllano.
inline constexpr uint32_t TIPI_DEL_PILOTA = ((1u << int(EventKind::CURA)) - 1) | (1u << int(EventKind::NUOVA_ONDATA)) |
        (1u << int(EventKind::FERVOR_LOSS)) | (1u << int(EventKind::INFURIATO)) | (1u << int(EventKind::INSIEME));

struct Evento
{
    EventKind kind;
    uint8_t attore;
    uint8_t bersaglio;
    bool attore_nemico;
    bool bersaglio_nemico;
    int16_t quantita;
    int16_t pv_dopo;
};

// Il round peggiore, derivato: 3 eroi la cui Suprema colpisce tutti i NEMICI_MAX nemici, NEMICI_MAX
// nemici con due azioni, fino a 7 eventi per colpo (guardia, immunita', scudo, barriera, danno,
// sconfitta, Fervore), un evento di comando per azione, ustione e sconfitta a fine round per tutti.
inline constexpr int EVENTI_PER_COLPO = 7;
inline constexpr int AZIONI_MAX = EROI + NEMICI_MAX * 2;
inline constexpr int EVENTI_ROUND_MAX =
        EROI * NEMICI_MAX * EVENTI_PER_COLPO + NEMICI_MAX * 2 * EVENTI_PER_COLPO + AZIONI_MAX * 3 + (EROI + NEMICI_MAX) * 3 +
        1 + EROI + NEMICI_MAX * 2 + 2;      // l'ondata col Fervore che torna a meta', le tre Supreme insieme, chi si infuria, chi si rialza

enum class Esito : uint8_t
{
    IN_CORSO,
    VITTORIA,
    SCONFITTA,
    PARITA,
};

// Le fasi della macchina a stati: ogni chiamata ad avanza() ne fa una.
enum class Fase : uint8_t
{
    SCELTA_COMANDI,
    CODA,
    ESECUZIONE,
    FINE_ROUND,
    ESITO,
    FINITA,
};

enum class TipoComando : uint8_t
{
    USA_ABILITA,
    CARICA,
    SUPREMA,
    OGGETTO,          // un consumabile (Comando::oggetto) su un alleato
};

// I campi vanno dal piu' grande al piu' piccolo (docs/regole_sviluppo_gba.md, punto 7): 12 byte invece di 16.
// Il costruttore tiene l'ordine naturale delle chiamate, { tipo, abilita, bersaglio, boost }.
struct Comando
{
    int bersaglio = -1;         // -1: il bersaglio predefinito
    int boost = 0;
    TipoComando tipo = TipoComando::USA_ABILITA;
    AbilitaId abilita = AbilitaId::ATTACCO;
    OggettoId oggetto = OggettoId::CRESCIA;     // solo per OGGETTO

    constexpr Comando() = default;

    constexpr Comando(TipoComando t, AbilitaId a, int b, int bo) :
        bersaglio(b), boost(bo), tipo(t), abilita(a)
    {
    }
};

struct Unita
{
    int pv = 0;
    int pv_max = 0;
    int fervore = 0;
    int fervore_max = 0;
    int attacco = 0;
    int difesa = 0;
    int mistico = 0;
    int resistenza = 0;
    int velocita = 0;
    int barriera = 0;
    int scudo = 0;
    int scudo_max = 0;
    int rotto = 0;              // round di Shield Break rimasti
    int ustione_cariche = 0;
    int ustione_danno = 0;
    int ustione_turni = 0;
    int guardia = 0;            // round di Bastione (Giorgio) o di riparo (un nemico) rimasti
    int azioni = 1;
    int difesa_bonus = 0;       // percento in piu' (Scudo di Forgia)
    int script = 0;
    int ia_round = 0;           // i round in cui l'unita' ha agito, per le condizioni dell'IA
    uint32_t ia_battaglia = 0;  // un bit per regola: gia' usata in questa battaglia
    uint32_t ia_round_bit = 0;  // un bit per regola: gia' usata in questo round
    // i campi da un byte in fondo (docs/regole_sviluppo_gba.md, punto 7): 100 byte invece di 108
    Elemento debolezza = Elemento::NESSUNO;
    Elemento resiste = Elemento::NESSUNO;
    bool carica = false;
    bool nemico = false;
    bool immune_al_taglio = false;
    uint8_t tratti = 0;         // TRATTO_*, le regole speciali dei nemici
    bool a_digiuno = false;     // non mangia: nessun consumabile da lui ne' su di lui (Ubaldo nel DIGIUNO)

    [[nodiscard]] constexpr bool vivo() const
    {
        return pv > 0;
    }

    // Dietro lo scudo (Corrado al passo): il fuoco ferisce ma non accende.
    [[nodiscard]] constexpr bool al_riparo() const
    {
        return nemico && guardia > 0;
    }

    [[nodiscard]] constexpr int difesa_effettiva() const
    {
        int d = (difesa * (100 + difesa_bonus)) / 100;
        return rotto > 0 ? d / 2 : d;
    }

    [[nodiscard]] constexpr int resistenza_effettiva() const
    {
        return rotto > 0 ? resistenza / 2 : resistenza;
    }
};

struct Azione
{
    bool nemico = false;
    int slot = 0;
    Comando comando;
    int velocita = 0;
};

// Lo xorshift32 del mirror: stesso seme, stessa sequenza.
class Caso
{

public:
    constexpr explicit Caso(uint32_t seme) :
        _stato(seme * 2654435761u + 0x9E3779B9u)
    {
        if(! _stato)
        {
            _stato = 1;
        }
    }

    constexpr uint32_t prossimo()
    {
        _stato ^= _stato << 13;
        _stato ^= _stato >> 17;
        _stato ^= _stato << 5;
        return _stato;
    }

    constexpr int intero(int n)
    {
        return int(prossimo() % uint32_t(n));
    }

private:
    uint32_t _stato;
};

[[nodiscard]] constexpr int moltiplicatore(const Unita& bersaglio, Elemento elemento)
{
    if(elemento == Elemento::NESSUNO)
    {
        return ELEMENTO_NEUTRO;
    }

    if(bersaglio.debolezza == elemento)
    {
        return ELEMENTO_DEBOLE;
    }

    return bersaglio.resiste == elemento ? ELEMENTO_RESISTE : ELEMENTO_NEUTRO;
}

// Formule della Sezione 13C del GDD, in interi a 32 bit.
[[nodiscard]] constexpr int calcola_danno(const Unita& attore, const Unita& bersaglio, const Abilita& abilita, int boost)
{
    int danno;

    if(abilita.elemento == Elemento::FISICO)
    {
        int difesa = (bersaglio.difesa_effettiva() * (100 - abilita.perforazione)) / 100;
        danno = ((attore.attacco * 2) - difesa) / 2;
        danno = (danno * abilita.potenza) / 100;
    }
    else
    {
        danno = abilita.danno_mistico + ((attore.mistico - bersaglio.resistenza_effettiva()) / 2);
    }

    danno = (danno * moltiplicatore(bersaglio, abilita.elemento)) / 100;
    danno = (danno * BOOST_DANNO[boost]) / 100;
    return danno < 1 ? 1 : danno;
}

[[nodiscard]] constexpr int calcola_muro(const Unita& lanciatore, int boost)
{
    int base = ((lanciatore.mistico * 18) / 10) + 12;
    return (base * BOOST_SOSTEGNO[boost]) / 100;
}

// La firma di una battaglia: quello che il mirror deve ritrovare identico.
struct Firma
{
    uint32_t hash = 2166136261u;    // FNV-1a su tutti gli eventi, nell'ordine
    int eventi = 0;
    int round = 0;
    uint32_t tipi = 0;              // un bit per EventKind emesso
    Esito esito = Esito::IN_CORSO;
    bool traboccato = false;        // un round ha superato EVENTI_ROUND_MAX
};

class Battaglia
{

public:
    constexpr Battaglia(int incontro, uint32_t seme, bool pilota_debole = false) :
        _caso(seme)
    {
        ricomincia(incontro, seme, pilota_debole);
    }

    constexpr Battaglia(const Incontro& incontro, uint32_t seme, bool pilota_debole = false) :
        _caso(seme)
    {
        ricomincia(incontro, seme, pilota_debole);
    }

    // Una battaglia nuova sul posto: la ROM tiene una sola Battaglia in EWRAM e la riusa.
    // Il pilota debole sceglie male apposta (solo l'Attacco): serve a mostrare che si puo' perdere.
    // 'eroi': le statistiche dei tre Santi al loro livello (include/progressione.h); senza, quelle
    // di base del livello 1, le stesse del mirror Python.
    // 'presenti': un bit per Santo nel gruppo (la storia: Giorgio dall'ultimatum, Antonio dal Teatro);
    // chi non c'e' parte a 0 PV e non agisce mai.
    // 'scudi_in_meno': i nemici partono con tanti scudi in meno, mai sotto 0 (Corrado con Q-SM01 o
    // RUFINO_ASCOLTATO, storia::scudi_in_meno()); il mirror Python ha la stessa manopola.
    // 'a_digiuno': un bit per Santo che non mangia (Ubaldo nel DIGIUNO, storia::a_digiuno()): non usa
    // consumabili e nessuno li usa su di lui. Il pilota non usa oggetti: le firme non cambiano.
    // 'ferite': i PV in meno con cui parte ogni Santo (i miasmi della gola, GameState::ferite), mai sotto 1:
    // le ferite non uccidono. Senza (nullptr), tutti a PV pieni come nel mirror.
    // 'ceri': i Ceri risvegliati (storia::ceri_accesi()): il Fervore iniziale di ogni Santo sale di
    // FERVORE_CERI punti percentuali del massimo, mai oltre; il mirror Python ha la stessa manopola.
    constexpr void ricomincia(int incontro, uint32_t seme, bool pilota_debole = false,
                              const Statistiche* eroi = nullptr, uint8_t presenti = TUTTI_PRESENTI,
                              int scudi_in_meno = 0, uint8_t a_digiuno = 0, const uint8_t* ferite = nullptr,
                              bool ceri = false)
    {
        ricomincia(INCONTRO[incontro], seme, pilota_debole, eroi, presenti, scudi_in_meno, a_digiuno, ferite, ceri);
    }

    constexpr void ricomincia(const Incontro& incontro, uint32_t seme, bool pilota_debole = false,
                              const Statistiche* eroi = nullptr, uint8_t presenti = TUTTI_PRESENTI,
                              int scudi_in_meno = 0, uint8_t a_digiuno = 0, const uint8_t* ferite = nullptr,
                              bool ceri = false)
    {
        _caso = Caso(seme);
        _pilota_debole = pilota_debole;
        _n_azioni = 0;
        _n_eventi_round = 0;
        _fase = Fase::SCELTA_COMANDI;
        _firma = Firma();

        for(int e = 0; e < EROI; ++e)
        {
            _eroi[e] = da_statistiche(eroi ? eroi[e] : STATISTICHE_EROI[e], false);
            int percento = FERVORE_INIZIALE[e] + (ceri ? FERVORE_CERI : 0);
            _eroi[e].fervore = (_eroi[e].fervore_max * (percento > 100 ? 100 : percento)) / 100;
            _eroi[e].a_digiuno = (a_digiuno >> e) & 1;

            if(ferite)
            {
                _eroi[e].pv = _eroi[e].pv - ferite[e] < 1 ? 1 : _eroi[e].pv - ferite[e];
            }

            if(! ((presenti >> e) & 1))
            {
                _eroi[e].pv = 0;
                _eroi[e].fervore = 0;
            }
        }

        _presenti = presenti;
        _cenere = 0;
        _incontro = &incontro;
        _scudi_in_meno = scudi_in_meno;
        schiera(0);
    }

    // Quante Crescia sotto la cenere ha il gruppo (GameState::oggetti): ognuna rialza un caduto, da sola (rialza()). Va
    // chiamata dopo ricomincia(), che le azzera; il mirror Python ha la stessa manopola.
    constexpr void porta_cenere(int quante)
    {
        _cenere = int8_t(quante);
    }

    // I comandi degli eroi per il round che sta per cominciare, scelti da fuori (la scena, il
    // giocatore): sostituiscono quelli del pilota. Va chiamata dopo la fase SCELTA_COMANDI.
    constexpr void imposta_comando(int eroe, const Comando& comando)
    {
        _comandi[eroe] = comando;
    }

    // Una fase della macchina a stati. Ritorna false a battaglia finita.
    constexpr bool avanza()
    {
        switch(_fase)
        {

        case Fase::SCELTA_COMANDI:
            ++_firma.round;
            ++_round_ondata;
            _n_eventi_round = 0;
            _supreme_round = 0;
            pilota();
            _fase = Fase::CODA;
            return true;

        case Fase::CODA:
            prepara_coda();
            _fase = Fase::ESECUZIONE;
            return true;

        case Fase::ESECUZIONE:
            for(int i = 0; i < _n_azioni; ++i)
            {
                if(tutti_morti(true) || tutti_morti(false))
                {
                    break;
                }

                esegui(_azioni[i]);
            }

            _fase = Fase::FINE_ROUND;
            return true;

        case Fase::FINE_ROUND:
            for(int n = 0; n < _n_nemici; ++n)
            {
                fine_round(_nemici[n], true, n);
            }

            for(int e = 0; e < EROI; ++e)
            {
                fine_round(_eroi[e], false, e);
            }

            rialza();
            chi_resta_solo();

            // caduti tutti i nemici, arrivano gli altri: i Santi restano come sono, coi PV e il Fervore che hanno
            if(_ondata < _incontro->altre_ondate && tutti_morti(true) && ! tutti_morti(false))
            {
                schiera(_ondata + 1);
                emetti(EventKind::NUOVA_ONDATA, true, 0, true, 0, _ondata, _n_nemici);
                fervore_dell_ondata();
            }

            _fase = Fase::ESITO;
            return true;

        case Fase::ESITO:
            // con altre ondate da battere, chi cade insieme all'ultimo nemico ha perso
            if(tutti_morti(true) && _ondata == _incontro->altre_ondate)
            {
                _firma.esito = Esito::VITTORIA;
            }
            else if(tutti_morti(false))
            {
                _firma.esito = Esito::SCONFITTA;
            }
            else if(_round_ondata >= ROUND_MAX)
            {
                _firma.esito = Esito::PARITA;
            }

            _fase = _firma.esito == Esito::IN_CORSO ? Fase::SCELTA_COMANDI : Fase::FINITA;
            return _fase != Fase::FINITA;

        default:
            return false;
        }
    }

    constexpr Firma gioca()
    {
        while(avanza())
        {
        }

        return _firma;
    }

    [[nodiscard]] constexpr const Firma& firma() const
    {
        return _firma;
    }

    [[nodiscard]] constexpr Fase fase() const
    {
        return _fase;
    }

    // Gli eventi del round in corso, per la vista.
    [[nodiscard]] constexpr int eventi_round() const
    {
        return _n_eventi_round;
    }

    [[nodiscard]] constexpr const Evento& evento(int i) const
    {
        return _eventi[i];
    }

    [[nodiscard]] constexpr const Unita& eroe(int i) const
    {
        return _eroi[i];
    }

    [[nodiscard]] constexpr const Unita& nemico(int i) const
    {
        return _nemici[i];
    }

    [[nodiscard]] constexpr int nemici() const
    {
        return _n_nemici;
    }

    // L'ondata in campo, 0 la prima.
    [[nodiscard]] constexpr int ondata() const
    {
        return _ondata;
    }

private:
    Caso _caso;
    Unita _eroi[EROI];
    Unita _nemici[NEMICI_MAX];
    int _n_nemici = 0;
    int _ondata = 0;
    int _round_ondata = 0;
    int _scudi_in_meno = 0;
    int _supreme_round = 0;             // le Supreme dei Santi in questo round (EventKind::INSIEME)
    Comando _comandi[EROI];
    Azione _azioni[AZIONI_MAX];
    int _n_azioni = 0;
    int _n_eventi_round = 0;
    Firma _firma;
    Evento _eventi[EVENTI_ROUND_MAX] = {};
    Fase _fase = Fase::SCELTA_COMANDI;
    bool _pilota_debole = false;
    uint8_t _presenti = TUTTI_PRESENTI;
    int8_t _cenere = 0;                 // le Crescia sotto la cenere rimaste (porta_cenere())
    // l'unico puntatore, per ultimo: tools/giocatore.cpp legge la Battaglia del GBA da un PC, dove un puntatore e' lungo
    // il doppio, e cosi' tutti gli altri campi stanno allo stesso posto
    const Incontro* _incontro = nullptr;

    static constexpr Unita da_statistiche(const Statistiche& s, bool nemico)
    {
        Unita u;
        u.pv = u.pv_max = s.pv;
        u.fervore_max = s.fervore;
        u.attacco = s.attacco;
        u.difesa = s.difesa;
        u.mistico = s.mistico;
        u.resistenza = s.resistenza;
        u.velocita = s.velocita;
        u.scudo = u.scudo_max = s.scudo;
        u.debolezza = s.debolezza;
        u.resiste = s.resiste;
        u.nemico = nemico;
        return u;
    }

    // I nemici dell'ondata 'k' prendono il posto di quelli di prima.
    constexpr void schiera(int k)
    {
        const Ondata& o = ondata_dell_incontro(*_incontro, k);
        _ondata = k;
        _round_ondata = 0;
        _n_nemici = o.nemici;

        for(int n = 0; n < NEMICI_MAX; ++n)
        {
            _nemici[n] = Unita();
        }

        for(int n = 0; n < _n_nemici; ++n)
        {
            const Nemico& dati = NEMICI[int(o.schieramento[n])];
            _nemici[n] = da_statistiche(dati.statistiche, true);
            _nemici[n].azioni = dati.azioni_per_turno;
            _nemici[n].immune_al_taglio = dati.immune_al_taglio;
            _nemici[n].script = dati.script;
            _nemici[n].tratti = uint8_t(dati.tratti);
            int scudo = dati.statistiche.scudo - _scudi_in_meno;
            _nemici[n].scudo = _nemici[n].scudo_max = scudo > 0 ? scudo : 0;
        }
    }

    // L'ondata che rimette il Fervore a una parte del massimo (Ondata::fervore_percento) e fa cadere le cariche.
    constexpr void fervore_dell_ondata()
    {
        int percento = ondata_dell_incontro(*_incontro, _ondata).fervore_percento;

        if(percento < 0)
        {
            return;
        }

        for(int e = 0; e < EROI; ++e)
        {
            Unita& u = _eroi[e];

            if(! u.vivo())
            {
                continue;
            }

            int prima = u.fervore;
            u.carica = false;
            u.fervore = (u.fervore_max * percento) / 100;

            if(u.fervore != prima)
            {
                bool sale = u.fervore > prima;
                emetti(sale ? EventKind::FERVOR_GAIN : EventKind::FERVOR_SPEND, false, e, false, e,
                       sale ? u.fervore - prima : prima - u.fervore, u.fervore);
            }
        }
    }

    // La Crescia sotto la cenere: a fine round, se la battaglia va avanti, il primo dei Santi caduti che puo' mangiarla si
    // rialza con un quarto dei PV e il Fervore che aveva, anche se erano caduti tutti. Una per round.
    constexpr void rialza()
    {
        if(_cenere <= 0 || (tutti_morti(true) && _ondata == _incontro->altre_ondate))
        {
            return;
        }

        for(int e = 0; e < EROI; ++e)
        {
            Unita& u = _eroi[e];

            if(! u.vivo() && ((_presenti >> e) & 1) && ! u.a_digiuno)
            {
                --_cenere;
                u.pv = u.pv_max / CENERE_PV;
                u.barriera = 0;
                u.guardia = 0;
                u.carica = false;
                u.ustione_cariche = 0;
                u.ustione_turni = 0;
                emetti(EventKind::RIALZATO, false, e, false, e, u.pv, u.pv);
                return;
            }
        }
    }

    // Chi ha TRATTO_INFURIA ed e' rimasto l'unico in piedi dei suoi: una volta per ondata.
    constexpr void chi_resta_solo()
    {
        int solo = -1;

        for(int n = 0; n < _n_nemici; ++n)
        {
            if(_nemici[n].vivo())
            {
                if(solo >= 0)
                {
                    return;
                }

                solo = n;
            }
        }

        if(solo >= 0 && (_nemici[solo].tratti & TRATTO_INFURIA))
        {
            Unita& u = _nemici[solo];
            u.tratti = uint8_t(u.tratti & ~TRATTO_INFURIA);
            ++u.azioni;
            u.difesa_bonus = INFURIATO_DIFESA;
            emetti(EventKind::INFURIATO, true, solo, true, solo, INFURIATO_DIFESA, u.pv);
        }
    }

    // I tre Santi hanno scatenato la Suprema nello stesso round: chi ha TRATTO_INSIEME perde una parte dei PV massimi.
    constexpr void insieme(int eroe)
    {
        for(int n = 0; n < _n_nemici; ++n)
        {
            Unita& u = _nemici[n];

            if(u.vivo() && (u.tratti & TRATTO_INSIEME))
            {
                int danno = (u.pv_max * INSIEME_PERCENTO) / 100;
                u.pv = u.pv > danno ? u.pv - danno : 0;
                emetti(EventKind::INSIEME, false, eroe, true, n, danno, u.pv);

                if(! u.vivo())
                {
                    emetti(EventKind::DEFEAT, false, eroe, true, n, 0, 0);
                }
            }
        }
    }

    constexpr Unita& unita(bool nemico, int slot)
    {
        return nemico ? _nemici[slot] : _eroi[slot];
    }

    [[nodiscard]] constexpr int quanti(bool nemico) const
    {
        return nemico ? _n_nemici : EROI;
    }

    [[nodiscard]] constexpr bool tutti_morti(bool nemici) const
    {
        for(int i = 0; i < quanti(nemici); ++i)
        {
            if((nemici ? _nemici[i] : _eroi[i]).vivo())
            {
                return false;
            }
        }

        return true;
    }

    [[nodiscard]] constexpr int primo_vivo(bool nemici) const
    {
        for(int i = 0; i < quanti(nemici); ++i)
        {
            if((nemici ? _nemici[i] : _eroi[i]).vivo())
            {
                return i;
            }
        }

        return -1;
    }

    // L'alleato piu' ferito: la percentuale di PV piu' bassa; a parita', lo slot piu' basso. Con
    // 'chi_mangia', solo fra chi non e' a digiuno (il bersaglio di un consumabile).
    [[nodiscard]] constexpr int piu_ferito(bool chi_mangia = false) const
    {
        int scelto = -1;

        for(int e = 0; e < EROI; ++e)
        {
            if(_eroi[e].vivo() && ! (chi_mangia && _eroi[e].a_digiuno) && (scelto < 0 ||
               _eroi[e].pv * 100 / _eroi[e].pv_max < _eroi[scelto].pv * 100 / _eroi[scelto].pv_max))
            {
                scelto = e;
            }
        }

        return scelto;
    }

    constexpr void emetti(EventKind kind, bool attore_nemico, int attore, bool bersaglio_nemico, int bersaglio,
                          int quantita, int pv_dopo)
    {
        Evento e{ kind, uint8_t(attore), uint8_t(bersaglio), attore_nemico, bersaglio_nemico, int16_t(quantita),
                  int16_t(pv_dopo) };
        const uint8_t byte[9] = { uint8_t(e.kind), e.attore, e.bersaglio, uint8_t(e.attore_nemico),
                                  uint8_t(e.bersaglio_nemico), uint8_t(uint16_t(e.quantita) & 0xFF),
                                  uint8_t(uint16_t(e.quantita) >> 8), uint8_t(uint16_t(e.pv_dopo) & 0xFF),
                                  uint8_t(uint16_t(e.pv_dopo) >> 8) };

        for(uint8_t b : byte)
        {
            _firma.hash = (_firma.hash ^ b) * 16777619u;
        }

        ++_firma.eventi;
        _firma.tipi |= 1u << int(kind);

        if(_n_eventi_round < EVENTI_ROUND_MAX)
        {
            _eventi[_n_eventi_round++] = e;
        }
        else
        {
            _firma.traboccato = true;
        }
    }

    // Il pilota automatico: i comandi degli eroi senza tastiera, deterministici, uguali nel mirror.
    constexpr void pilota()
    {
        for(int e = 0; e < EROI; ++e)
        {
            Unita& eroe = _eroi[e];
            Comando c;

            if(! eroe.vivo())
            {
                _comandi[e] = c;
                continue;
            }

            if(_pilota_debole)
            {
                _comandi[e] = { TipoComando::USA_ABILITA, AbilitaId::ATTACCO, primo_vivo(true), 0 };
                continue;
            }

            AbilitaId firma = ABILITA_FIRMA[e];
            int costo_suprema = ABILITA[int(firma)].costo + BOOST_COSTO[BOOST_SUPREMA];

            int ferito = piu_ferito();
            // Il Muro sull'alleato piu' ferito che non ne ha gia' uno: sotto il 40% dei PV, e comunque al secondo round, quando
            // il primo giro di colpi ha gia' deciso chi e' il piu' ferito.
            bool serve_il_muro = e == UBALDO && ferito >= 0 && _eroi[ferito].barriera == 0 &&
                    (_eroi[ferito].pv * 100 / _eroi[ferito].pv_max < 40 || _firma.round == 2) &&
                    eroe.fervore >= ABILITA[int(AbilitaId::MURO_DELLA_FEDE)].costo;

            if(eroe.carica)
            {
                c = { TipoComando::SUPREMA, firma, primo_vivo(true), BOOST_SUPREMA };
            }
            else if(serve_il_muro)
            {
                c = { TipoComando::USA_ABILITA, AbilitaId::MURO_DELLA_FEDE, -1, 0 };
            }
            else if(_firma.round >= 2 && eroe.fervore >= costo_suprema)
            {
                c = { TipoComando::CARICA, firma, -1, 0 };
            }
            else if(e == UBALDO)
            {
                int debole = -1;

                for(int n = 0; n < _n_nemici && debole < 0; ++n)
                {
                    if(_nemici[n].vivo() && _nemici[n].debolezza == Elemento::FEDE)
                    {
                        debole = n;
                    }
                }

                if(debole >= 0 && eroe.fervore >= 20)
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::GIUDIZIO_DELLA_VERGA, debole, 0 };
                }
                else
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::ATTACCO, primo_vivo(true), 0 };
                }
            }
            else if(e == GIORGIO)
            {
                if(_firma.round % 2 == 1 && eroe.fervore >= 15)
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::BASTIONE_AZZURRO, -1, 0 };
                }
                else if(eroe.fervore >= 20)
                {
                    int scelto = -1;

                    for(int n = 0; n < _n_nemici; ++n)
                    {
                        if(_nemici[n].vivo() && (scelto < 0 || _nemici[n].pv < _nemici[scelto].pv))
                        {
                            scelto = n;
                        }
                    }

                    c = { TipoComando::USA_ABILITA, AbilitaId::FENDENTE_DEL_DRAGO, scelto, 0 };
                }
                else
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::ATTACCO, primo_vivo(true), 0 };
                }
            }
            else
            {
                int bersaglio = -1;

                for(int n = 0; n < _n_nemici && bersaglio < 0; ++n)
                {
                    if(_nemici[n].vivo() && _nemici[n].debolezza == Elemento::FIAMMA)
                    {
                        bersaglio = n;
                    }
                }

                bersaglio = bersaglio < 0 ? primo_vivo(true) : bersaglio;

                // Al primo round Antonio saggia il nemico con un colpo di taglio, poi lo incendia.
                if(_firma.round == 1)
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::ATTACCO, primo_vivo(true), 0 };
                }
                else if(eroe.fervore >= 15 + BOOST_COSTO[2])
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::FUOCO_DI_SANTANTONIO, bersaglio, 2 };
                }
                else if(eroe.fervore >= 15)
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::FUOCO_DI_SANTANTONIO, bersaglio, 0 };
                }
                else
                {
                    c = { TipoComando::USA_ABILITA, AbilitaId::ATTACCO, primo_vivo(true), 0 };
                }
            }

            _comandi[e] = c;
        }
    }

    // Il bersaglio di una regola dell'IA fra gli eroi vivi; -1 se non ce n'e'.
    [[nodiscard]] constexpr int mira(Mira m, int param) const
    {
        if(m == Mira::EROE && param >= 0 && param < EROI && _eroi[param].vivo())
        {
            return param;
        }

        int scelto = -1;

        for(int e = 0; e < EROI; ++e)
        {
            // chi ha gia' caricato la Suprema non si lascia spaventare: se no resterebbe carico senza poterla pagare
            if(! _eroi[e].vivo() || (m == Mira::PIU_FERVORE && _eroi[e].carica))
            {
                continue;
            }

            if(scelto < 0 || (m == Mira::PIU_FERVORE ? _eroi[e].fervore > _eroi[scelto].fervore :
                              m == Mira::MENO_PV ? _eroi[e].pv < _eroi[scelto].pv
                                                 : _eroi[e].difesa_effettiva() < _eroi[scelto].difesa_effettiva()))
            {
                scelto = e;
            }
        }

        return scelto;
    }

    // La coda del round: eroi e nemici, ordinata per velocita' (piu' priorita') decrescente, stabile.
    constexpr void prepara_coda()
    {
        _n_azioni = 0;

        for(int e = 0; e < EROI; ++e)
        {
            if(_eroi[e].vivo())
            {
                const Comando& c = _comandi[e];
                int priorita = c.tipo == TipoComando::CARICA ? 0 :
                               (c.tipo == TipoComando::OGGETTO ? OGGETTI[int(c.oggetto)].priorita : ABILITA[int(c.abilita)].priorita);
                _azioni[_n_azioni++] = { false, e, c, _eroi[e].velocita + priorita };
            }
        }

        bool senza_bersagli = false;

        for(int n = 0; n < _n_nemici && ! senza_bersagli; ++n)
        {
            Unita& nemico = _nemici[n];

            if(! nemico.vivo())
            {
                continue;
            }

            // In BREAK le sue azioni si annullano tutte: restano in coda per lasciare l'evento.
            if(nemico.rotto > 0)
            {
                for(int k = 0; k < nemico.azioni; ++k)
                {
                    Comando c{ TipoComando::USA_ABILITA, AbilitaId::COLPO_NEMICO, -1, 0 };
                    _azioni[_n_azioni++] = { true, n, c, nemico.velocita };
                }

                continue;
            }

            ++nemico.ia_round;

            for(int k = 0; k < nemico.azioni && ! senza_bersagli; ++k)
            {
                const Script& script = SCRIPT[nemico.script];

                for(int r = 0; r < script.quante; ++r)
                {
                    const Regola& regola = REGOLE[script.prima + r];
                    bool regge = regola.condizione == Condizione::SEMPRE ||
                            (regola.condizione == Condizione::ROUND_UGUALE && nemico.ia_round == regola.param) ||
                            (regola.condizione == Condizione::ROUND_PARI && nemico.ia_round % 2 == 0) ||
                            (regola.condizione == Condizione::ROUND_DISPARI && nemico.ia_round % 2 == 1);

                    if(! regge)
                    {
                        continue;
                    }

                    uint32_t bit = 1u << r;
                    uint32_t& maschera = regola.limite == Limite::UNA_PER_BATTAGLIA ? nemico.ia_battaglia : nemico.ia_round_bit;

                    if(regola.limite != Limite::RIPETIBILE)
                    {
                        if(maschera & bit)
                        {
                            continue;
                        }

                        maschera |= bit;
                    }

                    int bersaglio = regola.mira == Mira::SE_STESSO ? n : mira(regola.mira, regola.param_mira);

                    if(bersaglio < 0)
                    {
                        senza_bersagli = true;
                        break;
                    }

                    Comando c{ TipoComando::USA_ABILITA, regola.abilita, bersaglio, 0 };
                    _azioni[_n_azioni++] = { true, n, c, nemico.velocita + ABILITA[int(regola.abilita)].priorita };
                    break;
                }
            }
        }

        for(int i = 1; i < _n_azioni; ++i)
        {
            Azione chiave = _azioni[i];
            int j = i - 1;

            while(j >= 0 && _azioni[j].velocita < chiave.velocita)
            {
                _azioni[j + 1] = _azioni[j];
                --j;
            }

            _azioni[j + 1] = chiave;
        }
    }

    constexpr void esegui(const Azione& azione)
    {
        Unita& attore = unita(azione.nemico, azione.slot);

        if(! attore.vivo())
        {
            return;
        }

        if(attore.rotto > 0)
        {
            emetti(EventKind::BREAK_SKIP, azione.nemico, azione.slot, azione.nemico, azione.slot, attore.rotto, attore.pv);
            return;
        }

        Comando c = azione.comando;

        // La Suprema senza carica non parte: l'eroe carica, e la scarica al turno dopo.
        if(c.tipo == TipoComando::CARICA || (c.tipo == TipoComando::SUPREMA && ! attore.carica))
        {
            attore.carica = true;
            emetti(EventKind::CHARGE, azione.nemico, azione.slot, azione.nemico, azione.slot, 0, attore.pv);
            return;
        }

        if(c.tipo == TipoComando::OGGETTO)
        {
            usa_oggetto(azione, c);
            return;
        }

        const Abilita& abilita = ABILITA[int(c.abilita)];

        if(attore.fervore < abilita.costo + BOOST_COSTO[c.boost])
        {
            return;
        }

        int spesa = abilita.costo + BOOST_COSTO[c.boost];
        attore.fervore -= spesa;

        if(spesa > 0)
        {
            emetti(EventKind::FERVOR_SPEND, azione.nemico, azione.slot, azione.nemico, azione.slot, spesa, attore.fervore);
        }

        if(c.tipo == TipoComando::SUPREMA)
        {
            attore.carica = false;
        }

        if(abilita.effetto == Effetto::MURO_DELLA_FEDE)
        {
            int bersaglio = c.bersaglio >= 0 && _eroi[c.bersaglio].vivo() ? c.bersaglio : piu_ferito();

            if(bersaglio < 0)
            {
                return;
            }

            int punti = calcola_muro(attore, c.boost);
            _eroi[bersaglio].barriera += punti;
            attore.fervore = attore.fervore + FERVORE_UBALDO_SOSTEGNO > attore.fervore_max ?
                    attore.fervore_max : attore.fervore + FERVORE_UBALDO_SOSTEGNO;
            emetti(EventKind::BARRIER_UP, false, azione.slot, false, bersaglio, punti, _eroi[bersaglio].pv);
            emetti(EventKind::FERVOR_GAIN, false, azione.slot, false, azione.slot, FERVORE_UBALDO_SOSTEGNO, attore.fervore);
            return;
        }

        if(abilita.effetto == Effetto::DIFESA_SU)
        {
            attore.difesa_bonus = DIFESA_SU_PERCENTO;
            emetti(EventKind::DEF_UP, azione.nemico, azione.slot, azione.nemico, azione.slot, DIFESA_SU_PERCENTO, attore.pv);
            return;
        }

        // al riparo fino alla fine del round: la guardia di un nemico vuol dire solo questo
        if(abilita.effetto == Effetto::RIPARO)
        {
            attore.guardia = 1;
            emetti(EventKind::GUARD_UP, azione.nemico, azione.slot, azione.nemico, azione.slot, 1, attore.pv);
            return;
        }

        if(abilita.effetto == Effetto::BASTIONE)
        {
            attore.guardia = DURATA_GUARDIA + c.boost;
            emetti(EventKind::GUARD_UP, false, azione.slot, false, azione.slot, attore.guardia, attore.pv);
            return;
        }

        bool lato_nemico = ! azione.nemico;

        // solo di un nemico: il Bastione non ferma la paura, e senza Fervore da togliere il colpo va a vuoto
        if(abilita.effetto == Effetto::TOGLIE_FERVORE)
        {
            Unita& eroe = _eroi[c.bersaglio];

            if(eroe.vivo() && ! eroe.carica)
            {
                int tolto = eroe.fervore < FERVORE_TOLTO ? eroe.fervore : FERVORE_TOLTO;
                eroe.fervore -= tolto;
                emetti(EventKind::FERVOR_LOSS, true, azione.slot, false, c.bersaglio, tolto, eroe.fervore);
            }

            return;
        }

        if(c.boost == BOOST_SUPREMA)
        {
            for(int i = 0; i < quanti(lato_nemico); ++i)
            {
                if(unita(lato_nemico, i).vivo())
                {
                    colpo(azione, abilita, c.boost, i);
                }
            }

            if(lato_nemico && ++_supreme_round == EROI)
            {
                insieme(azione.slot);
            }

            return;
        }

        int bersaglio = c.bersaglio;

        if(bersaglio < 0 || ! unita(lato_nemico, bersaglio).vivo())
        {
            bersaglio = primo_vivo(lato_nemico);

            if(bersaglio < 0)
            {
                return;
            }
        }

        for(int k = 0; k < BOOST_COLPI[c.boost]; ++k)
        {
            if(! unita(lato_nemico, bersaglio).vivo())
            {
                break;
            }

            colpo(azione, abilita, c.boost, bersaglio);
        }
    }

    // Un consumabile: su un alleato vivo che non e' a digiuno (il bersaglio, o il piu' ferito); se non
    // c'e' nessuno da curare o da purificare, o chi lo usa e' a digiuno, l'oggetto non si consuma
    // (nessun evento).
    constexpr void usa_oggetto(const Azione& azione, const Comando& c)
    {
        const Oggetto& o = OGGETTI[int(c.oggetto)];
        bool puo_mangiare = c.bersaglio >= 0 && c.bersaglio < EROI && _eroi[c.bersaglio].vivo() &&
                            ! _eroi[c.bersaglio].a_digiuno;
        int bersaglio = puo_mangiare ? c.bersaglio : piu_ferito(true);

        if(! o.usabile || bersaglio < 0 || _eroi[azione.slot].a_digiuno)
        {
            return;
        }

        Unita& u = _eroi[bersaglio];

        if(o.cura_pv > 0)
        {
            int cura = u.pv + o.cura_pv > u.pv_max ? u.pv_max - u.pv : o.cura_pv;
            u.pv += cura;
            emetti(EventKind::CURA, false, azione.slot, false, bersaglio, cura, u.pv);
        }

        if(o.purifica)
        {
            u.ustione_cariche = 0;
            u.ustione_danno = 0;
            u.ustione_turni = 0;
            emetti(EventKind::PURIFICA, false, azione.slot, false, bersaglio, 0, u.pv);
        }
    }

    constexpr void colpo(const Azione& azione, const Abilita& abilita, int boost, int slot)
    {
        Unita& attore = unita(azione.nemico, azione.slot);
        bool lato_nemico = ! azione.nemico;

        // Il Bastione: Giorgio prende i colpi diretti a Ubaldo e Antonio.
        if(! lato_nemico && slot != GIORGIO && _eroi[GIORGIO].vivo() && _eroi[GIORGIO].guardia > 0)
        {
            emetti(EventKind::GUARD_REDIRECT, azione.nemico, azione.slot, false, slot, GIORGIO, _eroi[GIORGIO].pv);
            slot = GIORGIO;
        }

        Unita& bersaglio = unita(lato_nemico, slot);

        if(! bersaglio.vivo())
        {
            return;
        }

        if(bersaglio.immune_al_taglio && abilita.elemento == Elemento::FISICO && bersaglio.ustione_cariche == 0 &&
           boost != BOOST_SUPREMA)
        {
            emetti(EventKind::IMMUNE, azione.nemico, azione.slot, lato_nemico, slot, 0, bersaglio.pv);
            return;
        }

        if((bersaglio.tratti & TRATTO_SOLO_FUOCO) && abilita.elemento != Elemento::FIAMMA)
        {
            emetti(EventKind::IMMUNE, azione.nemico, azione.slot, lato_nemico, slot, 0, bersaglio.pv);
            return;
        }

        // Shield Break prima del danno: la difesa dimezzata vale gia' per il colpo che rompe.
        if(abilita.elemento == bersaglio.debolezza && bersaglio.scudo > 0)
        {
            bersaglio.scudo -= BOOST_SCUDO_PER_COLPO[boost];

            if(bersaglio.scudo <= 0)
            {
                bersaglio.scudo = 0;
                bersaglio.rotto = DURATA_BREAK;
                emetti(EventKind::SHIELD_BREAK, azione.nemico, azione.slot, lato_nemico, slot,
                       BOOST_SCUDO_PER_COLPO[boost], bersaglio.pv);
            }
        }

        int danno = calcola_danno(attore, bersaglio, abilita, boost);
        danno = (danno * (VARIANZA_MINIMA + _caso.intero(VARIANZA_PASSI))) / 100;
        danno = danno < 1 ? 1 : danno;

        if(bersaglio.barriera > 0)
        {
            int assorbito = danno < bersaglio.barriera ? danno : bersaglio.barriera;
            bersaglio.barriera -= assorbito;
            danno -= assorbito;
            emetti(EventKind::BARRIER_ABSORB, azione.nemico, azione.slot, lato_nemico, slot, assorbito, bersaglio.pv);
        }

        bool era_vivo = bersaglio.vivo();
        bersaglio.pv = bersaglio.pv > danno ? bersaglio.pv - danno : 0;
        emetti(EventKind::HIT, azione.nemico, azione.slot, lato_nemico, slot, danno, bersaglio.pv);

        if(era_vivo && ! bersaglio.vivo())
        {
            emetti(EventKind::DEFEAT, azione.nemico, azione.slot, lato_nemico, slot, 0, 0);
        }

        if(! lato_nemico && slot == GIORGIO && abilita.elemento == Elemento::FISICO && bersaglio.vivo())
        {
            bersaglio.fervore = bersaglio.fervore + FERVORE_GIORGIO_COLPITO > bersaglio.fervore_max ?
                    bersaglio.fervore_max : bersaglio.fervore + FERVORE_GIORGIO_COLPITO;
            emetti(EventKind::FERVOR_GAIN, azione.nemico, azione.slot, false, slot, FERVORE_GIORGIO_COLPITO, bersaglio.fervore);
        }

        if(abilita.effetto == Effetto::USTIONE && bersaglio.vivo() && ! bersaglio.al_riparo())
        {
            if(bersaglio.ustione_cariche < USTIONE_CARICHE_MAX)
            {
                ++bersaglio.ustione_cariche;
            }

            int per_carica = (attore.mistico * USTIONE_PERCENTO_MISTICO) / 100;
            bersaglio.ustione_danno = per_carica < 1 ? 1 : per_carica;
            bersaglio.ustione_turni = DURATA_USTIONE;
        }
    }

    constexpr void fine_round(Unita& u, bool nemico, int slot)
    {
        if(u.ustione_cariche > 0 && u.vivo())
        {
            int danno = u.ustione_danno * u.ustione_cariche;
            u.pv = u.pv > danno ? u.pv - danno : 0;
            emetti(EventKind::BURN_TICK, nemico, slot, nemico, slot, danno, u.pv);

            if(! u.vivo())
            {
                emetti(EventKind::DEFEAT, nemico, slot, nemico, slot, 0, 0);
            }

            if(nemico && _eroi[ANTONIO].vivo())
            {
                Unita& antonio = _eroi[ANTONIO];
                antonio.fervore = antonio.fervore + FERVORE_ANTONIO_USTIONE > antonio.fervore_max ?
                        antonio.fervore_max : antonio.fervore + FERVORE_ANTONIO_USTIONE;
                emetti(EventKind::FERVOR_GAIN, nemico, slot, false, ANTONIO, FERVORE_ANTONIO_USTIONE, antonio.fervore);
            }

            if(--u.ustione_turni <= 0)
            {
                u.ustione_cariche = 0;
                u.ustione_turni = 0;
            }
        }

        // il Fervore sale da solo, a chi e' in piedi
        if(! nemico && u.vivo() && u.fervore < u.fervore_max)
        {
            int manca = u.fervore_max - u.fervore;
            int guadagno = manca < FERVORE_A_TURNO ? manca : FERVORE_A_TURNO;
            u.fervore += guadagno;
            emetti(EventKind::FERVOR_GAIN, false, slot, false, slot, guadagno, u.fervore);
        }

        if(u.guardia > 0)
        {
            --u.guardia;
        }

        u.ia_round_bit = 0;

        if(u.rotto > 0 && --u.rotto == 0)
        {
            u.scudo = u.scudo_max;
        }
    }
};

[[nodiscard]] constexpr Firma gioca(int incontro, uint32_t seme, bool pilota_debole = false, int scudi_in_meno = 0,
                                   bool ceri = false, int cenere = 0)
{
    Battaglia b(incontro, seme, pilota_debole);

    if(scudi_in_meno || ceri)
    {
        b.ricomincia(incontro, seme, pilota_debole, nullptr, TUTTI_PRESENTI, scudi_in_meno, 0, nullptr, ceri);
    }

    b.porta_cenere(cenere);
    return b.gioca();
}

}

#endif
