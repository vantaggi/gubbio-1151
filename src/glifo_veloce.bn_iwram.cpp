#include "glifo_veloce.h"

#include "stile/font.h"
#include "testi.h"

namespace gubbio
{

// IWRAM: vedi glifo_veloce.h.
void scrivi_glifo(const uint8_t* righe, const uint32_t* nibble, uint32_t inchiostro, int spostamento,
                  uint32_t* sinistra, uint32_t* destra)
{
    // dalla riga 8 si passa alla seconda fila di tile dello sprite: 8 parole per tile
    constexpr int SALTO = (testi::LARGHEZZA_SPRITE / 8 - 1) * 8;

    for(int y = 0; y < stile::FONT_ALTEZZA; ++y)
    {
        if(uint32_t riga = righe[y])
        {
            uint32_t pixel = nibble[riga] * inchiostro;
            int parola = y < 8 ? y : y + SALTO;
            sinistra[parola] |= pixel << spostamento;

            if(destra)
            {
                destra[parola] |= pixel >> (32 - spostamento);
            }
        }
    }
}

}
