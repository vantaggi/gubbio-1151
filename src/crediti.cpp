#include "crediti.h"

#include "bn_color.h"
#include "bn_core.h"
#include "bn_fixed.h"
#include "bn_keypad.h"
#include "bn_log.h"
#include "bn_optional.h"
#include "bn_sprite_items_stemma_mad_town.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_sprite_palettes.h"
#include "bn_sprite_ptr.h"
#include "bn_vector.h"

#include "game_state.h"
#include "menu_pagine.h"
#include "storia_logica.h"
#include "tabella.h"
#include "vista_testo.h"

namespace gubbio
{

namespace
{
    using testo::TestoId;

    struct Riga
    {
        TestoId testo;
        int16_t y;
        int16_t inchiostro;
    };

    struct Schermata
    {
        int prima;
        int righe;
        bool stemma;    // il marchio dello studio in alto, col nome gia' scritto (graphics/stemma_mad_town.bmp)
    };

    // I nomi e le parole stanno in testi/crediti.testi: qui solo il posto. In oro le voci, in chiaro i nomi.
    constexpr Riga RIGHE[] = {
        // la firma all'accensione
        { TestoId::FIRMA_PRESENTA, 92, menu::CHIARO },
        { TestoId::FIRMA_AUTORE, 110, menu::CHIARO },
        // i crediti
        { TestoId::STORIA_FINE, 72, menu::CHIARO },
        { TestoId::CREDITI_GIOCO, 84, menu::ORO },
        { TestoId::CREDITI_AUTORE, 98, menu::CHIARO },
        { TestoId::CREDITI_PARTECIPANTI, 122, menu::ORO },
        { TestoId::CREDITI_PARTECIPANTI_CHI, 136, menu::CHIARO },
        { TestoId::CREDITI_IDEA, 44, menu::ORO },
        { TestoId::CREDITI_IDEA_CHI, 58, menu::CHIARO },
        { TestoId::CREDITI_LAVORO, 84, menu::ORO },
        { TestoId::CREDITI_LAVORO_CHI, 98, menu::CHIARO },
        { TestoId::CREDITI_STRUMENTI, 34, menu::ORO },
        { TestoId::CREDITI_BUTANO, 48, menu::CHIARO },
        { TestoId::CREDITI_DEVKIT, 62, menu::CHIARO },
        { TestoId::CREDITI_MISURE, 88, menu::ORO },
        { TestoId::CREDITI_MISURE_CHI, 102, menu::CHIARO },
        { TestoId::CREDITI_GRAZIE, 54, menu::ORO },
        { TestoId::CREDITI_GRAZIE_AMICI, 72, menu::CHIARO },
        { TestoId::CREDITI_GRAZIE_TE, 86, menu::CHIARO },
    };

    constexpr Schermata FIRMA = { 0, 2, true };
    constexpr Schermata PAGINE[] = { { 2, 1, false }, { 3, 4, true }, { 7, 4, false }, { 11, 5, false }, { 16, 3, false } };
    constexpr int RIGHE_MAX = 5;
    constexpr int STEMMA_Y = -36;           // dal centro dello schermo: 64x64, da y 12 a 76
    constexpr int FRAME_FIRMA = 90;
    constexpr int FRAME_PAGINA = 270;
    constexpr int PASSI = 16;               // la dissolvenza: un sedicesimo a frame

    consteval bool pagine_in_fila()
    {
        int attesa = FIRMA.righe;

        for(const Schermata& p : PAGINE)
        {
            if(p.prima != attesa || p.righe > RIGHE_MAX)
            {
                return false;
            }

            attesa += p.righe;
        }

        return attesa == int(sizeof(RIGHE) / sizeof(Riga));
    }

    static_assert(pagine_in_fila(), "una riga dei crediti non sta in nessuna pagina");

    void buio(int sedicesimi)
    {
        bn::sprite_palettes::set_fade(bn::color(0, 0, 0), bn::fixed::from_data(sedicesimi << 8));
    }

    static_assert(bn::fixed::from_data(PASSI << 8) == bn::fixed(1), "la dissolvenza non arriva al nero");

    void un_frame()
    {
        ++g_game_state.frames;
        bn::core::update();
    }

    // Mostra una schermata: entra dal nero, resta 'frame' o fino a un tasto, torna nel nero.
    void mostra(const Schermata& s, int frame, bool subito, const bn::sprite_palette_ptr& palette)
    {
        buio(subito ? 0 : PASSI);
        bn::vector<menu::Scritta, RIGHE_MAX> scritte;
        bn::optional<bn::sprite_ptr> stemma;

        if(s.stemma)
        {
            stemma = bn::sprite_items::stemma_mad_town.create_sprite(0, STEMMA_Y);
        }

        for(int i = 0; i < s.righe; ++i)
        {
            const Riga& r = GUBBIO_VOCE(RIGHE, s.prima + i);
            scritte.emplace_back(r.testo, (240 - larghezza_testo(r.testo)) / 2, r.y, r.inchiostro, palette);
        }

        if(! subito)
        {
            for(int p = PASSI - 1; p >= 0; --p)
            {
                buio(p);
                un_frame();
            }
        }

        for(int f = 0; f < frame; ++f)
        {
            un_frame();

            if(bn::keypad::a_pressed() || bn::keypad::start_pressed())
            {
                break;
            }
        }

        if(! subito)
        {
            for(int p = 1; p <= PASSI; ++p)
            {
                buio(p);
                un_frame();
            }
        }
    }

    void riaccendi()
    {
        un_frame();         // gli sprite dell'ultima pagina se ne vanno ancora al buio
        buio(0);
        un_frame();
    }
}

void firma()
{
    bn::sprite_palette_ptr palette = menu::crea_palette();
    mostra(FIRMA, FRAME_FIRMA, false, palette);
    riaccendi();
}

void crediti(bool automatica)
{
    bn::sprite_palette_ptr palette = menu::crea_palette();

    for(const Schermata& p : PAGINE)
    {
        mostra(p, automatica ? 3 : FRAME_PAGINA, automatica, palette);
    }

    riaccendi();
    BN_LOG("Crediti finiti");
}

}
