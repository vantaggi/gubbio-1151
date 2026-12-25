#ifndef GUBBIO_GAME_STATE_H
#define GUBBIO_GAME_STATE_H

#include <cstddef>
#include <cstdint>

namespace gubbio
{

// Lo stato di partita: quel che il salvataggio copia byte per byte (include/save_data.h). Per
// questo il layout e' fissato dalle static_assert qui sotto: campi in ordine di allineamento
// decrescente, niente padding, ogni offset controllato. Un campo nuovo si aggiunge prendendo i
// byte dal riservato, senza cambiare sizeof (e quindi senza cambiare la versione del salvataggio).
//
// Versione 4 del salvataggio (MOB, menu/PROPOSTA.md sez. 4): 80 byte invece di 64. I primi 59 byte
// (fino a ferite compreso) sono quelli della v3, allo stesso offset: un salvataggio v3 si aggiorna
// copiandoli (salvataggio::migra_v3). I 5 byte che erano riservati prendono obiettivo, aree_viste e
// scorte_comprate; denari sta nella coda, a offset pari (64), e il resto della coda e' riservato.
//
// Versione 5 (atti II e III): sempre 80 byte, gli stessi campi agli stessi posti. Scene, cutscene e aree che non
// stanno piu' nei loro bit continuano in 9 dei 14 byte riservati (*_coda): si leggono solo con bit_acceso e accendi_bit.
struct GameState
{
    uint32_t frames;            // tutti i frame dall'accensione (anche fuori dalla partita)
    uint32_t tempo_frames;      // il tempo di gioco della partita
    uint16_t esperienza[3];     // dei tre Santi (include/progressione.h)
    int16_t x;                  // i piedi del giocatore, in pixel dell'area
    int16_t y;
    uint8_t area;               // mondo::AreaId
    uint8_t livello[3];         // 1..8
    uint8_t oggetti[8];         // quanti consumabili per tipo
    uint8_t scontri_vinti[4];   // un bit per progressione::Bandiera
    uint8_t storia[8];          // le bandiere della storia (storia::Bandiera, intervallo 0-63)
    uint8_t scene_fatte[4];     // un bit per scena del copione gia' giocata (storia::SCENA)
    uint8_t cutscene_viste[2];  // un bit per cutscene gia' vista (regia::CUTSCENE_DATI)
    uint8_t quest[8];           // le bandiere delle quest e degli indizi (intervallo 64-127)
    uint8_t ferite[3];          // i PV tolti dai miasmi della gola, per Santo: pesano sulla prossima battaglia (T2)
    // --- v4 ---
    uint8_t obiettivo;          // la riga OBIETTIVO della cronaca (indice in storia::OBIETTIVO), NESSUN_OBIETTIVO
    uint8_t aree_viste[3];      // un bit per mondo::AreaId gia' visitata (la nebbia della mappa)
    uint8_t scorte_comprate;    // due contatori da 4 bit: le scorte del Venditore gia' comprate (MNEG)
    uint16_t denari;            // dai nemici, per il Venditore delle Logge (MNEG)
    // --- v5 ---
    uint8_t scene_coda[4];      // le scene da 32 a 63
    uint8_t aree_coda[3];       // le aree da 24 a 47
    uint8_t cutscene_coda[2];   // le cutscene da 16 a 31
    uint8_t aiuti_visti;        // un bit per battaglia::Aiuto gia' dato
    uint8_t riservato[4];
};

inline constexpr uint8_t NESSUN_OBIETTIVO = 255;

static_assert(sizeof(GameState) == 80, "sizeof(GameState) cambiato: va aggiornato il salvataggio");
static_assert(offsetof(GameState, frames) == 0 && offsetof(GameState, tempo_frames) == 4 &&
              offsetof(GameState, esperienza) == 8 && offsetof(GameState, x) == 14 && offsetof(GameState, y) == 16 &&
              offsetof(GameState, area) == 18 && offsetof(GameState, livello) == 19 &&
              offsetof(GameState, oggetti) == 22 && offsetof(GameState, scontri_vinti) == 30 &&
              offsetof(GameState, storia) == 34 && offsetof(GameState, scene_fatte) == 42 &&
              offsetof(GameState, cutscene_viste) == 46 && offsetof(GameState, quest) == 48 &&
              offsetof(GameState, ferite) == 56 && offsetof(GameState, obiettivo) == 59 &&
              offsetof(GameState, aree_viste) == 60 && offsetof(GameState, scorte_comprate) == 63 &&
              offsetof(GameState, denari) == 64 && offsetof(GameState, scene_coda) == 66 &&
              offsetof(GameState, aree_coda) == 70 && offsetof(GameState, cutscene_coda) == 73 &&
              offsetof(GameState, aiuti_visti) == 75 && offsetof(GameState, riservato) == 76,
              "GameState: gli offset sono congelati");

// Un elenco di bit in due pezzi: i primi A byte dov'erano nella v4, il resto nella coda della v5.
template<int A, int B>
[[nodiscard]] constexpr bool bit_acceso(const uint8_t (&primi)[A], const uint8_t (&coda)[B], int i)
{
    return ((i < A * 8 ? primi[i / 8] : coda[i / 8 - A]) >> (i % 8)) & 1;
}

template<int A, int B>
constexpr void accendi_bit(uint8_t (&primi)[A], uint8_t (&coda)[B], int i)
{
    uint8_t& b = i < A * 8 ? primi[i / 8] : coda[i / 8 - A];
    b = uint8_t(b | (1 << (i % 8)));
}

// L'unica istanza, definita in src/game_state.cpp con BN_DATA_EWRAM_BSS: deve stare in EWRAM
// (0x02......) e non in IWRAM, che e' poca e condivisa con lo stack.
// tools/check_zero_heap.sh lo verifica sull'ELF.
extern GameState g_game_state;

}

#endif
