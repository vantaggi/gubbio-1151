#include "regia_scena.h"

#include "bn_bg_palette_item.h"
#include "bn_bg_palette_ptr.h"
#include "bn_bg_palettes.h"
#include "bn_blending.h"
#include "bn_color.h"
#include "bn_core.h"
#include "bn_fixed.h"
#include "bn_keypad.h"
#include "bn_log.h"
#include "bn_optional.h"
#include "bn_rect_window.h"
#include "bn_regular_bg_map_item.h"
#include "bn_regular_bg_map_ptr.h"
#include "bn_regular_bg_ptr.h"
#include "bn_regular_bg_tiles_item.h"
#include "bn_regular_bg_tiles_ptr.h"
#include "bn_size.h"
#include "bn_sprite_palettes.h"
#include "bn_window.h"

#include "audio.h"
#include "game_state.h"
#include "regia_logica.h"
#include "tabella.h"
#include "vista_testo.h"

namespace gubbio
{

namespace
{
    using namespace regia;

    constexpr int INCHIOSTRO_CHIARO = 2;
    constexpr int BANDA = 24;                       // le bande nere sopra e sotto: il quadro e' 240x112
    constexpr int TESTO_X = 8;
    constexpr int TESTO_Y = 160 - BANDA + 2;        // nella banda di sotto, due righe da 10 px
    // una mappa 64x32 (512x256) centrata sullo schermo ha l'angolo in (-136, -48): (136, 48 + 24)
    // la porta con l'angolo in alto a sinistra del quadro
    constexpr int MAPPA_X = 512 / 2 - 240 / 2;
    constexpr int MAPPA_Y = 256 / 2 - 160 / 2 + BANDA;

    // La palette di un piano: i suoi 16 colori della Guida (di notte, le rampe di notte).
    bn::bg_palette_ptr palette_del_piano(const Piano& p)
    {
        bn::color c[16];

        for(int i = 0; i < 16; ++i)
        {
            c[i] = bn::color(p.palette[i]);
        }

        return bn::bg_palette_ptr::create(bn::bg_palette_item(bn::span<const bn::color>(c), bn::bpp_mode::BPP_4));
    }

    bn::fixed trasparenza(int durata, int frame)
    {
        int inizio = durata / 3;
        bn::fixed a = frame <= inizio ? bn::fixed(1) : 1 - bn::fixed(frame - inizio) / (durata - inizio);
        return a < 0 ? bn::fixed(0) : a;
    }

    void attendi(int frame)
    {
        for(int f = 0; f < frame; ++f)
        {
            ++g_game_state.frames;
            bn::core::update();
        }
    }

    // I piani dell'inquadratura: fino a quattro BG, il piu' lontano dietro; fuori dal quadro (le
    // bande) la finestra non li mostra.
    class Piani
    {
    public:
        void carica(const Inquadratura& q)
        {
            // stacco netto: via i piani vecchi e subito i nuovi, nello stesso frame. In mezzo niente
            // bn::core::update(): lascerebbe il quadro nero per qualche frame a ogni stacco. Butano rende
            // da solo la VRAM dei vecchi se ai nuovi serve, e chi resta (stessi tile) non si ricarica.
            for(int k = 0; k < PIANI_PER_INQUADRATURA; ++k)
            {
                _bg[k].reset();
                _tiles[k].reset();
                _palette[k].reset();
            }

            _quanti = 0;
            _sera_fatta = 0;

            for(int k = 0; k < PIANI_PER_INQUADRATURA && q.piani[k] >= 0; ++k)
            {
                const Piano& p = GUBBIO_VOCE(PIANO, q.piani[k]);
                _tiles[k] = bn::regular_bg_tiles_ptr::create(
                    bn::regular_bg_tiles_item(bn::span<const bn::tile>(p.tile, p.tile_conteggio), bn::bpp_mode::BPP_4));
                _palette[k] = palette_del_piano(p);
                _notte[k] = p.notte;
                _passo[k] = p.passo;
                _colori[k] = p.palette;
                _bg[k] = bn::regular_bg_ptr::create(MAPPA_X, MAPPA_Y, bn::regular_bg_map_ptr::create(
                    bn::regular_bg_map_item(*p.mappa, bn::size(64, 32)), *_tiles[k], *_palette[k]));
                _bg[k]->set_priority(PIANI_PER_INQUADRATURA - 1 - k);
                // la dissolvenza: il primo piano si fa trasparente su quello dietro
                _bg[k]->set_blending_enabled(q.dissolvi && (k + 1 == PIANI_PER_INQUADRATURA || q.piani[k + 1] < 0));
                bn::window::outside().set_show_bg(*_bg[k], false);
                ++_quanti;
            }
        }

        void scorri(const Lettore& l, int frame)
        {
            for(int k = 0; k < _quanti; ++k)
            {
                _bg[k]->set_x(MAPPA_X - l.scorrimento(k, _quanti) + l.entrata(k, _quanti) + l.scossa());
                _bg[k]->set_y(MAPPA_Y + l.caduta(k, _quanti) + l.scossa() / 2);
                _bg[k]->set_visible(l.visibile(k, _quanti));

                // i fanti: le gambe della posa che non c'e' prendono il colore della terra
                if(_passo[k])
                {
                    _palette[k]->set_color(13, bn::color(_colori[k][l.posa() ? 14 : 13]));
                    _palette[k]->set_color(14, bn::color(_colori[k][l.posa() ? 13 : 14]));
                }

                // di notte i fuochi e le finestre tremano: il colore 15 alterna l'oro e l'alone. Non dove il 14
                // e' del passo: l'oro prenderebbe il colore del legno o delle gambe
                if(_notte[k] && ! _passo[k])
                {
                    int fase = (frame / 5) % 3;
                    _palette[k]->set_color(15, bn::color(_colori[k][fase == 1 ? 14 : 15]));
                }
            }
        }

        // I colori vanno a poco a poco verso quelli dell'inquadratura che segue (il giorno che si fa notte).
        void sera(const Lettore& l)
        {
            int passo = l.sera();

            if(passo == _sera_fatta)
            {
                return;
            }

            _sera_fatta = passo;

            for(int k = 0; k < _quanti; ++k)
            {
                bn::color c[16];

                for(int i = 0; i < 16; ++i)
                {
                    c[i] = misto(bn::color(_colori[k][i]), bn::color(GUBBIO_VOCE(SERA, l.inquadratura().sera)[k][i]), passo);
                }

                _palette[k]->set_colors(bn::bg_palette_item(bn::span<const bn::color>(c), bn::bpp_mode::BPP_4));
            }
        }

    private:
        [[nodiscard]] static bn::color misto(bn::color a, bn::color b, int passo)
        {
            auto canale = [passo](int x, int y) { return (x * (PASSI_SERA - passo) + y * passo) / PASSI_SERA; };
            return bn::color(canale(a.red(), b.red()), canale(a.green(), b.green()), canale(a.blue(), b.blue()));
        }

        bn::optional<bn::bg_palette_ptr> _palette[PIANI_PER_INQUADRATURA];
        bool _notte[PIANI_PER_INQUADRATURA] = {};
        bool _passo[PIANI_PER_INQUADRATURA] = {};
        const uint16_t* _colori[PIANI_PER_INQUADRATURA] = {};
        bn::optional<bn::regular_bg_tiles_ptr> _tiles[PIANI_PER_INQUADRATURA];
        bn::optional<bn::regular_bg_ptr> _bg[PIANI_PER_INQUADRATURA];
        int _quanti = 0;
        int _sera_fatta = 0;
    };
}

bool recita_cutscene(int cutscene, const bn::sprite_palette_ptr& palette_testo, bool istantanee, bool automatica)
{
    const Cutscene& c = GUBBIO_VOCE(CUTSCENE_DATI, cutscene);
    BN_LOG("Cutscene ", c.codice);
    bool saltata = false;
    // il brano della cutscene (include/colonna_sonora.h) e l'effetto del primo quadro (il Campanone in C4)
    audio::cutscene(cutscene);

    {
        bn::rect_window quadro = bn::rect_window::internal();
        quadro.set_boundaries(-80 + BANDA, -120, 80 - BANDA, 120);
        Piani piani;
        VistaTesto narratore(testo::Contesto::NARRATORE, TESTO_X, TESTO_Y, INCHIOSTRO_CHIARO, palette_testo);
        Lettore l;
        l.inizia(cutscene);
        int battuta = -2;
        int frame = 0;
        bool avanti = true;
        bool lampo_prima = false;

        while(avanti)
        {
            // Allo stacco i piani nuovi, la battuta il frame dopo: insieme costavano piu' di un frame, e un frame a
            // vuoto in mezzo faceva lampeggiare il nero.
            if(l.stacco())
            {
                piani.carica(l.inquadratura());
            }
            else if(l.battuta() != battuta)
            {
                battuta = l.battuta();

                if(battuta >= 0)
                {
                    narratore.scrivi(GUBBIO_VOCE(BATTUTA, battuta));
                }
                else
                {
                    narratore.nascondi();
                }
            }

            piani.scorri(l, l.frame_totale());
            piani.sera(l);
            // nell'inquadratura che dissolve il primo piano resta pieno per un terzo, poi sfuma
            if(l.inquadratura().dissolvi)
            {
                bn::blending::set_transparency_alpha(trasparenza(l.inquadratura().frame, frame));
            }
            bn::fixed buio = bn::fixed(l.buio()) / FRAME_DISSOLVENZA;

            // il colpo suona quando il lampo parte (il lampo di un'apertura e' muto)
            if(l.lampo() && ! lampo_prima && l.inquadratura().colpo)
            {
                audio::effetto(colonna::Effetto::COLPO);
            }

            lampo_prima = l.lampo() != 0;

            if(l.lampo())
            {
                // il lampo del colpo: il quadro bianco che si spegne
                bn::bg_palettes::set_fade(bn::color(31, 31, 31), bn::fixed(l.lampo()) / FRAME_LAMPO);
            }
            else
            {
                bn::bg_palettes::set_fade(bn::color(0, 0, 0), buio);
            }

            bn::sprite_palettes::set_fade(bn::color(0, 0, 0), buio);

            // le istantanee: a tre quarti di ogni inquadratura
            if(istantanee && l.inquadratura().frame * 3 / 4 == frame)
            {
                BN_LOG("Istantanea regia_", c.codice, "_", l.indice_inquadratura());
            }

            attendi(1);
            bool start = ! automatica && bn::keypad::start_pressed();
            saltata = saltata || start;
            int prima = l.indice_inquadratura();
            avanti = l.passo(! automatica && bn::keypad::a_pressed(), start);
            frame = l.indice_inquadratura() == prima ? frame + 1 : 0;
        }

        bn::bg_palettes::set_fade(bn::color(0, 0, 0), 0);
        bn::sprite_palettes::set_fade(bn::color(0, 0, 0), 0);
        bn::blending::set_transparency_alpha(1);
        quadro.set_boundaries(-80, -120, 80, 120);
        bn::window::outside().set_show_all();
    }

    audio::fine_cutscene(cutscene);
    attendi(1);
    segna_vista(g_game_state, cutscene);
    BN_LOG("Cutscene ", c.codice, saltata ? " saltata" : " finita");
    return ! saltata;
}

void prova_regia(const bn::sprite_palette_ptr& palette_testo)
{
    for(int c = 0; c < CUTSCENE; ++c)
    {
        recita_cutscene(c, palette_testo, true, true);
    }

    BN_LOG("Istantanee finite");

    while(true)
    {
        bn::core::update();
    }
}

}
