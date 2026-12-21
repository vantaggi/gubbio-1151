#ifndef GUBBIO_GLIFO_VELOCE_H
#define GUBBIO_GLIFO_VELOCE_H

#include "bn_common.h"

// L'unica routine del gioco in IWRAM: scrive un glifo nei tile di uno sprite 32x16 a 4bpp, una riga di pixel alla
// volta (docs/prestazioni.md).
namespace gubbio
{

// 'righe': le FONT_ALTEZZA righe del glifo, un byte l'una (bit 7 a sinistra). 'nibble': testo::NIBBLE. 'spostamento':
// 4 * (x % 8). 'sinistra' e 'destra': la prima parola del tile dove il glifo comincia e di quello accanto; destra
// puo' essere nullptr se il glifo non ci arriva.
// IWRAM: un menu ha oltre 150 glifi; dalla ROM in Thumb disegnarli costava da solo piu' di un frame intero.
BN_CODE_IWRAM void scrivi_glifo(const uint8_t* righe, const uint32_t* nibble, uint32_t inchiostro, int spostamento,
                                uint32_t* sinistra, uint32_t* destra);

}

#endif
