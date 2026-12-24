#ifndef GUBBIO_CREDITI_H
#define GUBBIO_CREDITI_H

namespace gubbio
{

// La firma all'accensione, prima del titolo: chi ha fatto il gioco, su nero. Dura due secondi, un tasto la salta.
void firma();

// I crediti in fondo alla cronaca, su nero: una pagina alla volta, A (o Start) passa alla prossima. Chi li chiama ha
// gia' tolto la mappa. Con automatica=true le pagine scorrono subito (GUBBIO_AVVIO=8).
void crediti(bool automatica);

}

#endif
