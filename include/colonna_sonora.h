// GENERATO da tools/genera_colonna_sonora.py da musica/colonna_sonora.txt e audio/: non modificare a mano.
#ifndef GUBBIO_COLONNA_SONORA_H
#define GUBBIO_COLONNA_SONORA_H

#include <cstdint>

namespace gubbio::colonna
{

// I brani di audio/*.xm e gli effetti di audio/*.wav, in ordine di nome (bn::music_items, bn::sound_items).
enum class Brano : uint8_t
{
    BANDIERE,
    BASILICA,
    BATTAGLIA,
    BOTTACCIONE,
    CANZONE_DI_FLAVIANO,
    CITTA,
    CORRADO,
    FAZIO,
    NOTTE,
    PASTORALE,
    PRESENTAZIONE,
    PROLOGO,
    SCONFITTA,
    STRADONI,
    TAVERNA,
    TERZA_ALBA,
    TITOLO,
    UNDICI_BANDIERE,
    VITTORIA,
};

inline constexpr int BRANI = 19;
inline constexpr int NESSUNO = -1;   // nessun brano, nessun effetto

// Torna da capo? I jingle (anello: no nella partitura) suonano una volta.
inline constexpr bool IN_ANELLO[BRANI] = {
    true,   // bandiere
    true,   // basilica
    true,   // battaglia
    true,   // bottaccione
    true,   // canzone_di_flaviano
    true,   // citta
    true,   // corrado
    false,   // fazio
    true,   // notte
    false,   // pastorale
    false,   // presentazione
    true,   // prologo
    false,   // sconfitta
    true,   // stradoni
    true,   // taverna
    true,   // terza_alba
    true,   // titolo
    true,   // undici_bandiere
    false,   // vittoria
};

enum class Effetto : uint8_t
{
    ANNULLA,
    CAMPANONE,
    COLPO,
    CONFERMA,
    CURA,
    CURSORE,
    FEDE,
    FUOCO,
    LIVELLO,
    SALVA,
    SCUDO,
    SVANISCE,
    TESTO,
};

inline constexpr int EFFETTI = 13;

// Le fasi della musica: quelle degli NPC (storia::Fase) piu' l'alba dell'epilogo e l'assedio.
enum class Fase : uint8_t
{
    GIORNO,
    DIGIUNO,
    NOTTE,
    ALBA,
    ASSEDIO,
};

inline constexpr int FASI = 5;
inline constexpr int AREE = 31;

// Il brano di ogni area (mondo::AreaId) in ogni fase.
inline constexpr Brano BRANO_AREA[AREE][FASI] = {
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::BANDIERE, Brano::CITTA },   // PIAZZA_GRANDE
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // VIA_XX_SETTEMBRE
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // DUOMO_DUCALE
    { Brano::STRADONI, Brano::STRADONI, Brano::STRADONI, Brano::STRADONI, Brano::STRADONI },   // MONTE_INGINO
    { Brano::STRADONI, Brano::STRADONI, Brano::STRADONI, Brano::STRADONI, Brano::STRADONI },   // BASILICA
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // BOTTACCIONE
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // SAN_MARTINO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // LARGO_BARGELLO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // VIA_DEI_CONSOLI
    { Brano::BASILICA, Brano::BASILICA, Brano::BASILICA, Brano::BASILICA, Brano::BASILICA },   // BASILICA_INTERNO
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // CONDOTTO
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // GOLA_ARCO
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // GOLA_MIASMI
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // GOLA_STRISCIA
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // PIAZZA_QUARANTA_MARTIRI
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // SAN_PIETRO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // SANT_AGOSTINO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // SANT_ANDREA
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // TEATRO_ROMANO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // TAVERNA_INTERNO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // SPEZIERIA_INTERNO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // BOTTEGA_CONTI_INTERNO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // CARRADORE_INTERNO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // CASA_MEDICO_INTERNO
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::BANDIERE, Brano::CITTA },   // SALA_CONSOLI
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // GROTTE_EREMITI
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // GROTTA_PECE
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // PASSO_SCHEGGIA
    { Brano::CITTA, Brano::CITTA, Brano::NOTTE, Brano::CANZONE_DI_FLAVIANO, Brano::CITTA },   // MURA_ROMANA
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // CAMPO_NEBBIA
    { Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE, Brano::BOTTACCIONE },   // CAMPO_GRIFO
};

enum class Modo : uint8_t
{
    FONDO,      // al posto del brano dell'area, finche' si resta
    SEGNALE,    // una volta entrando, poi torna il brano dell'area
};

// Un luogo dentro un'area: le celle da (x0, y0) a (x1, y1) comprese, intorno al portone di un edificio.
struct Luogo
{
    uint8_t area;       // mondo::AreaId
    uint8_t x0;
    uint8_t y0;
    uint8_t x1;
    uint8_t y1;
    Brano brano;
    Modo modo;
    int8_t npc;         // l'amico (storia::NPC_AMBIENTE) che deve essere in bottega, o -1
};

inline constexpr int LUOGHI = 2;
inline constexpr Luogo LUOGO[2] = {
    { 19, 0, 0, 29, 19, Brano::TAVERNA, Modo::FONDO, -1 },   // taverna
    { 21, 0, 0, 29, 19, Brano::FAZIO, Modo::SEGNALE, 38 },   // fazio
};

inline constexpr int LUOGO_TAVERNA = 0;
inline constexpr int LUOGO_FAZIO = 1;

inline constexpr int CUTSCENE = 27;
// Per cutscene (regia::CUTSCENE_DATI): il codice (ricontrollato), il brano (Brano, o NESSUNO: resta
// quello che suonava) e l'effetto del primo quadro (Effetto, o NESSUNO).
inline constexpr const char* CODICE_CUTSCENE[CUTSCENE] = { "C0", "C1", "C2", "C2P", "C3A", "C3C", "C3G", "C3U", "C4", "C5", "C6", "C7B", "C7S", "C9", "C3V", "C10", "C3R", "C11", "C12", "C12S", "C3B", "C13", "C14", "C15", "C15S", "C15G", "C15GS" };
inline constexpr int8_t BRANO_CUTSCENE[CUTSCENE] = {
    NESSUNO,   // C0
    int8_t(Brano::PROLOGO),   // C1
    int8_t(Brano::UNDICI_BANDIERE),   // C2
    int8_t(Brano::PASTORALE),   // C2P
    int8_t(Brano::PRESENTAZIONE),   // C3A
    int8_t(Brano::PRESENTAZIONE),   // C3C
    int8_t(Brano::PRESENTAZIONE),   // C3G
    int8_t(Brano::PRESENTAZIONE),   // C3U
    int8_t(Brano::TERZA_ALBA),   // C4
    int8_t(Brano::BASILICA),   // C5
    int8_t(Brano::BOTTACCIONE),   // C6
    int8_t(Brano::BOTTACCIONE),   // C7B
    int8_t(Brano::STRADONI),   // C7S
    NESSUNO,   // C9
    int8_t(Brano::PRESENTAZIONE),   // C3V
    int8_t(Brano::UNDICI_BANDIERE),   // C10
    int8_t(Brano::PRESENTAZIONE),   // C3R
    int8_t(Brano::UNDICI_BANDIERE),   // C11
    int8_t(Brano::TERZA_ALBA),   // C12
    int8_t(Brano::TERZA_ALBA),   // C12S
    int8_t(Brano::PRESENTAZIONE),   // C3B
    int8_t(Brano::BASILICA),   // C13
    int8_t(Brano::CORRADO),   // C14
    int8_t(Brano::TERZA_ALBA),   // C15
    int8_t(Brano::TERZA_ALBA),   // C15S
    int8_t(Brano::TERZA_ALBA),   // C15G
    int8_t(Brano::TERZA_ALBA),   // C15GS
};
inline constexpr int8_t EFFETTO_CUTSCENE[CUTSCENE] = {
    NESSUNO,   // C0
    NESSUNO,   // C1
    NESSUNO,   // C2
    NESSUNO,   // C2P
    NESSUNO,   // C3A
    NESSUNO,   // C3C
    NESSUNO,   // C3G
    NESSUNO,   // C3U
    int8_t(Effetto::CAMPANONE),   // C4
    NESSUNO,   // C5
    NESSUNO,   // C6
    NESSUNO,   // C7B
    NESSUNO,   // C7S
    NESSUNO,   // C9
    NESSUNO,   // C3V
    NESSUNO,   // C10
    NESSUNO,   // C3R
    NESSUNO,   // C11
    NESSUNO,   // C12
    NESSUNO,   // C12S
    NESSUNO,   // C3B
    NESSUNO,   // C13
    NESSUNO,   // C14
    int8_t(Effetto::CAMPANONE),   // C15
    int8_t(Effetto::CAMPANONE),   // C15S
    int8_t(Effetto::CAMPANONE),   // C15G
    int8_t(Effetto::CAMPANONE),   // C15GS
};

inline constexpr Brano BRANO_TITOLO = Brano::TITOLO;
inline constexpr Brano BRANO_VITTORIA = Brano::VITTORIA;
inline constexpr Brano BRANO_SCONFITTA = Brano::SCONFITTA;

inline constexpr int INCONTRI = 20;
// Il brano di ogni incontro (battaglia::INCONTRO): la battaglia, o il duello.
inline constexpr Brano BRANO_INCONTRO[INCONTRI] = { Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::CORRADO, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::CORRADO, Brano::CORRADO, Brano::CORRADO, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::CORRADO, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::BATTAGLIA, Brano::CORRADO, Brano::BATTAGLIA };

inline constexpr int EVENTI = 21;
// L'effetto di ogni evento della battaglia (battaglia::EventKind), o NESSUNO.
inline constexpr int8_t EFFETTO_EVENTO[EVENTI] = {
    int8_t(Effetto::COLPO),   // HIT
    int8_t(Effetto::SCUDO),   // SHIELD_BREAK
    int8_t(Effetto::FEDE),   // BARRIER_ABSORB
    int8_t(Effetto::SCUDO),   // GUARD_REDIRECT
    NESSUNO,   // FERVOR_GAIN
    int8_t(Effetto::FUOCO),   // BURN_TICK
    int8_t(Effetto::SVANISCE),   // DEFEAT
    int8_t(Effetto::FEDE),   // BARRIER_UP
    int8_t(Effetto::SCUDO),   // GUARD_UP
    int8_t(Effetto::FEDE),   // CHARGE
    NESSUNO,   // BREAK_SKIP
    int8_t(Effetto::SCUDO),   // IMMUNE
    NESSUNO,   // FERVOR_SPEND
    int8_t(Effetto::SCUDO),   // DEF_UP
    int8_t(Effetto::CURA),   // CURA
    int8_t(Effetto::CURA),   // PURIFICA
    int8_t(Effetto::SCUDO),   // NUOVA_ONDATA
    int8_t(Effetto::SVANISCE),   // FERVOR_LOSS
    int8_t(Effetto::SCUDO),   // INFURIATO
    int8_t(Effetto::COLPO),   // INSIEME
    int8_t(Effetto::CURA),   // RIALZATO
};

// Il colpo di questo eroe non e' 'colpo': e' il suo fuoco.
inline constexpr int EROE_DEL_FUOCO = 2;
inline constexpr Effetto EFFETTO_DEL_FUOCO = Effetto::FUOCO;

// Gli effetti dell'interfaccia, per uso (audio::suona).
enum class Suono : uint8_t
{
    CURSORE,
    CONFERMA,
    ANNULLA,
    TESTO,
    SALVA,
    LIVELLO,
    RACCOLTA,
};

inline constexpr int SUONI = 7;
inline constexpr Effetto EFFETTO_SUONO[SUONI] = {
    Effetto::CURSORE,   // CURSORE
    Effetto::CONFERMA,   // CONFERMA
    Effetto::ANNULLA,   // ANNULLA
    Effetto::TESTO,   // TESTO
    Effetto::SALVA,   // SALVA
    Effetto::LIVELLO,   // LIVELLO
    Effetto::CURA,   // RACCOLTA
};

}

// Gli item di Butano, nello stesso ordine: solo nella build della ROM, dove mmutil genera gli header.
#if __has_include("bn_music_items.h") && __has_include("bn_sound_items.h")
    #include "bn_music_items.h"
    #include "bn_sound_items.h"

namespace gubbio::colonna
{

inline constexpr bn::music_item MUSICA[BRANI] = {
    bn::music_items::bandiere,
    bn::music_items::basilica,
    bn::music_items::battaglia,
    bn::music_items::bottaccione,
    bn::music_items::canzone_di_flaviano,
    bn::music_items::citta,
    bn::music_items::corrado,
    bn::music_items::fazio,
    bn::music_items::notte,
    bn::music_items::pastorale,
    bn::music_items::presentazione,
    bn::music_items::prologo,
    bn::music_items::sconfitta,
    bn::music_items::stradoni,
    bn::music_items::taverna,
    bn::music_items::terza_alba,
    bn::music_items::titolo,
    bn::music_items::undici_bandiere,
    bn::music_items::vittoria,
};

inline constexpr bn::sound_item SUONO[EFFETTI] = {
    bn::sound_items::annulla,
    bn::sound_items::campanone,
    bn::sound_items::colpo,
    bn::sound_items::conferma,
    bn::sound_items::cura,
    bn::sound_items::cursore,
    bn::sound_items::fede,
    bn::sound_items::fuoco,
    bn::sound_items::livello,
    bn::sound_items::salva,
    bn::sound_items::scudo,
    bn::sound_items::svanisce,
    bn::sound_items::testo,
};

}

#endif

#endif
