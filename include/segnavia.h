#ifndef GUBBIO_SEGNAVIA_H
#define GUBBIO_SEGNAVIA_H

#include "bn_optional.h"
#include "bn_sprite_ptr.h"

#include "aiuti.h"

namespace bn
{
    class camera_ptr;
    class sprite_palette_ptr;

    template<typename Type>
    class ivector;
}

// Il segnavia (Cioti, 23 dic 2026): la freccia d'oro accanto a Ubaldo che dice da che parte va la storia. Sempre
// accesa era invadente (Cioti, 24 dic): si vede per 3 secondi quando si entra in un'area o cambia l'obiettivo, quando
// ci si ferma (chi non sa dove andare si ferma) e con Select; poi sparisce. Non indica in linea
// d'aria: segue la strada a piedi, svolta per svolta, fino al varco verso l'area dell'obiettivo; nell'area
// dell'obiettivo, fino al posto dove la storia riparte. Non scrive niente, quindi non anticipa niente.
namespace gubbio
{

namespace segnavia
{
    struct Meta
    {
        enum Tipo : uint8_t
        {
            NIENTE,         // nessun obiettivo, o la scena parte da sola
            VARCO,          // i varchi verso l'area 'dove'
            CELLA,          // le celle di tipo 'dove' (l'innesco di una scena)
            PUNTO,          // la cella (tx, ty): un nemico sulla mappa, una persona
        };

        int16_t dove = 0;
        int16_t tx = 0;
        int16_t ty = 0;
        Tipo tipo = NIENTE;

        [[nodiscard]] constexpr bool operator==(const Meta&) const = default;
    };

    // Dove porta la storia dall'area 'area'.
    [[nodiscard]] constexpr Meta meta(const GameState& p, int area)
    {
        using namespace storia;

        Meta m;
        int obiettivo = area_dell_obiettivo(p);

        if(obiettivo < 0)
        {
            return m;
        }

        if(obiettivo != area)
        {
            m.dove = int16_t(aiuti::prossima_area(area, obiettivo));
            m.tipo = m.dove >= 0 ? Meta::VARCO : Meta::NIENTE;
            return m;
        }

        int k = prossima_scena(p, area);

        if(k >= 0)
        {
            for(const progressione::ScontroSullaMappa& s : progressione::SCONTRI_SULLA_MAPPA)
            {
                if(s.incontro == SCENA[k].battaglia && int(s.area) == area)
                {
                    return { 0, int16_t(s.tx), int16_t(s.ty), Meta::PUNTO };
                }
            }

            int c = cella_dell_innesco(k);
            return c >= 0 ? Meta{ int16_t(c), 0, 0, Meta::CELLA } : m;
        }

        // chi rifa' una domanda rimasta in sospeso
        int fase = int(fase_npc(p));

        for(int i = 0; i < NPC; ++i)
        {
            const Npc& n = NPC_AMBIENTE[i];

            if(i == NPC_ILARIO)
            {
                continue;       // l'inchiesta di A2-07: la freccia non dice quale canonico e'
            }

            bool borgo = n.del_borgo && accesa(p, Bandiera::BORGO_DENTRO) && fase_npc(p) != Fase::ULTIMATUM;

            if((borgo ? int(mondo::AreaId::SANT_ANDREA) : int(n.area)) != area)
            {
                continue;
            }

            for(int j = n.prima_frase[fase]; j < n.prima_frase[fase] + n.frasi[fase]; ++j)
            {
                const Battuta& b = FRASE_NPC[j];

                if(b.tipo == TipoBattuta::SCELTA && b.accende[0] < 64 && ! accesa(p, int(b.accende[0])) && vale(p, b.guardia, -1))
                {
                    return { 0, int16_t(borgo ? n.tx_borgo : n.tx), int16_t(borgo ? n.ty_borgo : n.ty), Meta::PUNTO };
                }
            }
        }

        return m;
    }

    // Il disegno, 16x16: la punta larga e il gambo corto, oro con la meta' bassa spenta e il contorno di piombo.
    [[nodiscard]] constexpr bool pieno(bool diagonale, int x, int y)
    {
        if(diagonale)       // in basso a destra
        {
            bool punta = x <= 13 && y <= 13 && x + y >= 18;
            bool gambo = x - y <= 2 && y - x <= 2 && x >= 3 && y >= 3 && x + y <= 18;
            return punta || gambo;
        }

        int dal_centro = y < 8 ? 7 - y : y - 8;     // a destra
        return (x >= 1 && x <= 7 && dal_centro <= 1) || (x >= 8 && x + dal_centro <= 14 && dal_centro <= 6);
    }

    [[nodiscard]] constexpr int pixel(bool diagonale, int x, int y, int contorno, int oro, int spento)
    {
        if(pieno(diagonale, x, y))
        {
            return (diagonale ? y > x : y >= 8) ? spento : oro;
        }

        for(int dy = -1; dy <= 1; ++dy)
        {
            for(int dx = -1; dx <= 1; ++dx)
            {
                if(pieno(diagonale, x + dx, y + dy))
                {
                    return contorno;
                }
            }
        }

        return 0;
    }
}

class Segnavia
{
public:
    // Un frame. compagni: i piedi di chi segue Ubaldo, da non coprire. e: il giocatore; mezza_x, mezza_y: mezza mappa in pixel (la camera ha lo zero in mezzo alla mappa).
    void aggiorna(const mondo::Esploratore& e, const bn::camera_ptr& camera, int mezza_x, int mezza_y,
                  const bn::sprite_palette_ptr& palette, const bn::ivector<aiuti::Punto>& compagni);

    // Toglie la freccia (dialogo, battaglia, pausa, cambio d'area); al prossimo aggiorna() la meta si ricontrolla.
    void spegni();

    // La fa vedere per qualche secondo (Select).
    void mostra();

    // Il verso della strada, se la freccia lo sa gia' (la targa di Select dice lo stesso).
    [[nodiscard]] bool acceso() const
    {
        return _acceso;
    }

    [[nodiscard]] aiuti::Verso verso() const
    {
        return _verso;
    }

private:
    bn::optional<bn::sprite_ptr> _freccia;
    segnavia::Meta _meta;
    int _area = -1;
    int _cerca = 0;                 // fin dove la griglia e' stata letta per trovare la meta
    int _testa = 0;                 // la coda della ricerca: indici che girano
    int _fine = 0;
    int _prossimo_controllo = 0;    // i frame prima di richiedere la meta alla storia
    int _dondola = 0;
    int _mostra = 0;                // i frame per cui si vede ancora
    int _obiettivo = -1;
    int _fermo = 0;                 // i frame da cui Ubaldo e' fermo
    int _ex = 0;
    int _ey = 0;
    int _attesa_verso = 0;          // i frame prima del prossimo sguardo avanti
    aiuti::Verso _verso = aiuti::Verso::GIU;
    int8_t _vista = 0;              // fin dove la strada va dritta nel verso indicato, in celle
    int8_t _disegno = -1;           // il verso disegnato, -1 nessuno
    bool _acceso = false;
    int16_t _fx = 0;                // il centro della freccia: dai piedi di Ubaldo o, se _alla_meta, sulla mappa
    int16_t _fy = 0;
    aiuti::Verso _indica = aiuti::Verso::GIU;       // il verso disegnato: alla meta quello del varco
    bool _alla_meta = false;        // il varco si vede: la freccia sta li' sopra
    bool _da_pulire = false;        // la meta e' cambiata: g_strada va azzerata

    void _ricomincia(const mondo::Area& a);
    void _allarga(const mondo::Area& a);
    [[nodiscard]] bool _guarda_avanti(const mondo::Esploratore& e, const mondo::Area& a);
    void _scegli_posto(const mondo::Esploratore& e, const bn::ivector<aiuti::Punto>& compagni);
};

}

#endif
