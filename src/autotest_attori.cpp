// Autotest a tempo di compilazione degli attori delle scene (include/attori.h), sulle aree vere.
#include "attori.h"
#include "storia.h"

namespace gubbio
{

namespace
{

using attori::Punto;

// Quanti attori trovano posto accanto a Ubaldo sullo spawn, coi compagni ai suoi lati (o davanti e dietro nei vicoli).
constexpr int quanti_entrano(mondo::AreaId id, int spawn, bool grande)
{
    const mondo::Area& a = mondo::area(id);
    Punto ubaldo{ mondo::piedi_x(a.spawn[spawn].x), mondo::piedi_y(a.spawn[spawn].y) };
    bool largo = mondo::libero(a, ubaldo.x + 18, ubaldo.y + 2) && mondo::libero(a, ubaldo.x - 18, ubaldo.y + 2);
    Punto presenti[3 + attori::ATTORI_MAX] = { ubaldo, largo ? Punto{ ubaldo.x + 18, ubaldo.y + 2 } : Punto{ ubaldo.x, ubaldo.y - 22 },
                                               largo ? Punto{ ubaldo.x - 18, ubaldo.y + 2 } : Punto{ ubaldo.x, ubaldo.y + 22 } };
    int n = 3;

    while(n < 3 + attori::ATTORI_MAX)
    {
        Punto p;

        if(! attori::trova_posto(a, ubaldo, presenti, n, grande, p))
        {
            break;
        }

        presenti[n++] = p;
    }

    return n - 3;
}

// Dove i trasporti lasciano il gruppo, chi parla ci sta tutto: anche nel vicolo di Porta Metauro.
constexpr bool i_trasporti_hanno_posto()
{
    for(const storia::Trasporto& t : storia::TRASPORTO)
    {
        if(quanti_entrano(mondo::AreaId(t.area), t.spawn, false) < attori::ATTORI_MAX)
        {
            return false;
        }
    }

    return true;
}

static_assert(i_trasporti_hanno_posto(), "un trasporto lascia il gruppo dove gli attori della scena non entrano");
static_assert(quanti_entrano(mondo::AreaId::CAMPO_GRIFO, 0, true) >= 2 && quanti_entrano(mondo::AreaId::MURA_ROMANA, 0, true) >= 2 &&
              quanti_entrano(mondo::AreaId::PASSO_SCHEGGIA, 0, true) >= 1, "un capo nemico non trova posto davanti a Ubaldo");

// L'atto I resta com'era: gli attori cominciano dopo l'epilogo.
static_assert(storia::PRIMA_SCENA_CON_ATTORI > 0 && storia::PRIMA_SCENA_CON_ATTORI < storia::SCENE);

constexpr bool ogni_attore_ha_una_figura()
{
    for(const storia::Attore& a : storia::ATTORE)
    {
        if(a.nemico < 0 && a.figura >= storia::FIGURE_NPC)
        {
            return false;
        }
    }

    return true;
}

static_assert(ogni_attore_ha_una_figura());

}

}
