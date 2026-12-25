#ifndef GUBBIO_ATTORI_H
#define GUBBIO_ATTORI_H

#include "mondo_logica.h"
#include "tabella.h"

// Dove si mette chi parla in una scena (atti II e III): accanto a Ubaldo, su una cella libera a cui si arriva
// senza muri in mezzo, mai addosso a un altro. Si calcola una volta, quando la scena comincia.
namespace gubbio::attori
{

// Un punto in pixel dell'area, ai piedi.
struct Punto
{
    int x = 0;
    int y = 0;
};

inline constexpr int ATTORI_MAX = 6;
inline constexpr int PRESENTI_MAX = 96;
inline constexpr int LARGO = 15;           // due persone piu' vicine di cosi' in orizzontale...
inline constexpr int ALTO = 15;            // ...e in verticale si coprono
inline constexpr int LONTANO_X = 92;       // entro questa distanza un NPC del posto e' gia' a schermo: resta dov'e'
inline constexpr int LONTANO_Y = 40;

// I posti in celle, dal migliore: di fronte ai lati, poi piu' in la', poi una fila sotto (sopra c'e' spesso il
// riquadro del dialogo), infine a coppie in fila nei vicoli. I compagni stanno a 18 px da Ubaldo: il primo posto e' oltre loro.
inline constexpr int POSTI = 26;
inline constexpr int8_t POSTO[POSTI][2] = {
    { 5, 0 }, { -5, 0 }, { 7, 1 }, { -7, 1 }, { 4, 3 }, { -4, 3 }, { 6, 3 }, { -6, 3 }, { 4, -2 }, { -4, -2 },
    { 7, -1 }, { -7, -1 }, { 0, 3 }, { 2, -4 }, { -2, -4 }, { 9, 0 }, { -9, 0 }, { 0, -3 }, { -1, -5 }, { 1, -5 },
    { -1, -7 }, { 1, -7 }, { 1, 5 }, { -1, 5 }, { 0, 5 }, { 0, -5 } };

// Le figure della battaglia (larghe fino a 64 px) guardano a sinistra, e a sinistra di Ubaldo si
// girano. Un po' piu' giu' di lui: la testa resta fuori dal riquadro del dialogo.
inline constexpr int POSTI_GRANDI = 8;
inline constexpr int8_t POSTO_GRANDE[POSTI_GRANDI][2] = {
    { 6, 3 }, { -6, 3 }, { 6, 0 }, { -6, 0 }, { 5, 4 }, { -5, 4 }, { 8, 1 }, { 4, -2 } };

// Il riquadro del dialogo, in righe dello schermo: in alto copre chi ha la testa sopra SOTTO_IL_RIQUADRO, in basso
// chi ha i piedi sotto SOPRA_IL_RIQUADRO.
inline constexpr int TESTA = 24;
inline constexpr int SOTTO_IL_RIQUADRO = 68;
inline constexpr int SOPRA_IL_RIQUADRO = 106;

// Quanti di meno ne copre il riquadro in alto rispetto a quello in basso, per una persona coi piedi alla riga y.
[[nodiscard]] constexpr int meglio_in_alto(int y)
{
    return int(y > SOPRA_IL_RIQUADRO) - int(y - TESTA < SOTTO_IL_RIQUADRO);
}

[[nodiscard]] constexpr int assoluto(int v)
{
    return v < 0 ? -v : v;
}

// Da Ubaldo al posto si passa a piedi: mezza cella alla volta, senza muri.
[[nodiscard]] constexpr bool si_arriva(const mondo::Area& a, Punto da, Punto fino)
{
    constexpr int PASSI = 16;

    for(int k = 1; k <= PASSI; ++k)
    {
        if(! mondo::libero(a, da.x + (fino.x - da.x) * k / PASSI, da.y + (fino.y - da.y) * k / PASSI))
        {
            return false;
        }
    }

    return true;
}

// Il primo posto buono, o false. grande: una figura della battaglia (POSTO_GRANDE).
[[nodiscard]] constexpr bool trova_posto(const mondo::Area& a, Punto ubaldo, const Punto* presenti, int quanti, bool grande,
                                         Punto& trovato)
{
    for(int k = 0; k < (grande ? POSTI_GRANDI : POSTI); ++k)
    {
        const int8_t* posto = grande ? GUBBIO_VOCE(POSTO_GRANDE, k) : GUBBIO_VOCE(POSTO, k);
        Punto p{ ubaldo.x + posto[0] * mondo::TILE_PX, ubaldo.y + posto[1] * mondo::TILE_PX };
        bool buono = si_arriva(a, ubaldo, p);

        for(int j = 0; j < quanti && buono; ++j)
        {
            buono = assoluto(presenti[j].x - p.x) >= (grande ? LARGO + 8 : LARGO) || assoluto(presenti[j].y - p.y) >= ALTO;
        }

        if(buono)
        {
            trovato = p;
            return true;
        }
    }

    return false;
}

}

#endif
