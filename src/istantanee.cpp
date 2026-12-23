#include "bn_core.h"
#include "bn_log.h"

#include "esplorazione.h"
#include "schermate.h"

namespace gubbio
{

namespace
{
    constexpr int FRAME_PER_ASSESTARSI = 60;   // dissolvenza d'entrata finita, etichetta in vista
    constexpr int FRAME_PER_LO_SCATTO = 60;    // tempo per tools/istantanee.py di premere lo scatto

    void aspetta(Esplorazione& esplorazione, int frame)
    {
        for(int i = 0; i < frame; ++i)
        {
            esplorazione.aggiorna();
            bn::core::update();
        }
    }
}

void istantanee(Esplorazione& esplorazione)
{
    for(int a = 0; a < mondo::AREE_CONTEGGIO; ++a)
    {
        esplorazione.entra(mondo::AreaId(a), 0);
        aspetta(esplorazione, FRAME_PER_ASSESTARSI);
        BN_LOG("Istantanea ", a);
        aspetta(esplorazione, FRAME_PER_LO_SCATTO);

        // e da ogni altro arrivo: quello che vede chi entra da quella parte (tools/banco.sh 2, "Arrivo area spawn")
        for(int i = 1; i < mondo::SPAWN_PER_AREA; ++i)
        {
            const mondo::Area& area = mondo::area(mondo::AreaId(a));

            // gli arrivi che non ci sono ripetono il primo
            if(area.spawn[i].x != area.spawn[0].x || area.spawn[i].y != area.spawn[0].y)
            {
                esplorazione.entra(mondo::AreaId(a), i);
                aspetta(esplorazione, FRAME_PER_ASSESTARSI);
                BN_LOG("Arrivo ", a, " ", i);
            }
        }
    }

    BN_LOG("Istantanee finite");
}

}
