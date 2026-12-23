#include "segnavia.h"

#include "bn_assert.h"
#include "bn_camera_ptr.h"
#include "bn_common.h"
#include "bn_log.h"
#include "bn_memory.h"
#include "bn_sprite_palette_ptr.h"
#include "bn_sprite_shape_size.h"
#include "bn_sprite_tiles_ptr.h"
#include "bn_sprites.h"
#include "bn_tile.h"
#include "bn_vector.h"

#include "aritmetica.h"
#include "game_state.h"
#include "pannello.h"

namespace gubbio
{

namespace
{
    // La strada di ogni cella verso la meta: mezzo byte per cella (0 non ancora raggiunta, 1-4 il passo da fare, 5 la
    // meta). Si riempie a onda dalla meta in poi, poche celle per frame.
    constexpr int CELLE_MAX = 107 * 128;
    constexpr int CODA = 256;               // l'onda piu' larga e' di 116 celle (tests/test_mappa_leggibile.py)
    constexpr int ONDA_PER_FRAME = 56;
    constexpr int LETTE_PER_FRAME = 384;
    constexpr int CONTROLLO_OGNI = 24;
    constexpr int RESPIRO = 14;             // i frame dopo un cambio d'area o un dialogo: li' il gioco ha gia' da fare
    constexpr int ARRIVO = 5;
    constexpr int PASSI_AVANTI = 12;        // quanto guarda avanti: una svolta si annuncia, non si taglia
    constexpr int PASSI_STANZA = 40;        // in una stanza la strada si segue fino alla porta
    constexpr int PASSI_VICINO = 2;         // a due celle dalla meta la freccia ha finito
    constexpr int SGUARDO_OGNI = 8;         // i frame fra due sguardi avanti (e fra due cambi di verso)

    constexpr int SI_VEDE = 180;            // all'entrata, a un obiettivo nuovo e con Select
    constexpr int DA_FERMO = 75;            // quanto si sta fermi prima che torni
    constexpr int DOPO_IL_PASSO = 45;       // e quanto resta quando si riparte

    BN_DATA_EWRAM_BSS uint32_t g_strada[CELLE_MAX / 8 + 1];
    BN_DATA_EWRAM_BSS uint16_t g_coda[CODA];

    int strada(int i)
    {
        return int(g_strada[i >> 3] >> ((i & 7) * 4)) & 15;
    }

    void segna(int i, int passo)
    {
        g_strada[i >> 3] |= uint32_t(passo) << ((i & 7) * 4);
    }

    constexpr int BORDO_X = 120 - 9;
    constexpr int BORDO_Y = 80 - 9;

    struct Tile16
    {
        bn::tile tile[4];
    };

    // forma: 0 a destra, 1 in basso, 2 in basso a destra; gli altri versi si specchiano
    constexpr Tile16 disegna(int forma)
    {
        Tile16 t = {};

        for(int y = 0; y < 16; ++y)
        {
            for(int x = 0; x < 16; ++x)
            {
                int c = segnavia::pixel(forma == 2, forma == 1 ? y : x, forma == 1 ? x : y, pannello::PIOMBO, pannello::ORO,
                                        pannello::ORO_SPENTO);
                t.tile[(y / 8) * 2 + x / 8].data[y % 8] |= uint32_t(c) << ((x % 8) * 4);
            }
        }

        return t;
    }

    // Da una cella all'altra in linea d'aria senza toccare un muro? Una lettura per passo del lato lungo.
    bool in_vista(const mondo::Area& a, int x0, int y0, int dx, int dy)
    {
        int ax = dx < 0 ? -dx : dx;
        int ay = dy < 0 ? -dy : dy;
        int lungo = ax > ay ? ax : ay;
        int ex = lungo >> 1;
        int ey = ex;

        for(int n = 0; n < lungo; ++n)
        {
            ex += ax;
            ey += ay;

            if(ex >= lungo)
            {
                ex -= lungo;
                x0 += dx < 0 ? -1 : 1;
            }

            if(ey >= lungo)
            {
                ey -= lungo;
                y0 += dy < 0 ? -1 : 1;
            }

            if(mondo::solida(mondo::cella(a, x0, y0)))
            {
                return false;
            }
        }

        return true;
    }

    constexpr Tile16 FORMA[3] = { disegna(0), disegna(1), disegna(2) };

    struct Posa
    {
        int8_t forma;
        bool specchio_x;
        bool specchio_y;
        int8_t x;           // il centro della freccia dai piedi di Ubaldo
        int8_t y;
        int8_t dx;          // da che parte dondola
        int8_t dy;
    };

    constexpr int SOPRA_LA_TESTA = -43;

    // nell'ordine di aiuti::Verso
    constexpr Posa POSA[8] = {
        { 0, false, false, 24, -9, 1, 0 },
        { 2, false, false, 20, 6, 1, 1 },
        { 1, false, false, 0, 13, 0, 1 },
        { 2, true, false, -20, 6, -1, 1 },
        { 0, true, false, -24, -9, -1, 0 },
        { 2, true, true, -20, -32, -1, -1 },
        { 1, false, true, 0, -43, 0, -1 },
        { 2, false, true, 20, -32, 1, -1 },
    };
}

void Segnavia::spegni()
{
    _freccia.reset();
    _disegno = -1;
    _acceso = false;
    _prossimo_controllo = RESPIRO;
    _fermo = 0;
}

void Segnavia::mostra()
{
    _mostra = SI_VEDE;
}

void Segnavia::_ricomincia(const mondo::Area& a)
{
    BN_ASSERT(a.larghezza * a.altezza <= CELLE_MAX, "Segnavia: area troppo grande ", a.larghezza, "x", a.altezza);
    bn::memory::clear(CELLE_MAX / 8 + 1, *g_strada);
    _cerca = 0;
    _testa = 0;
    _fine = 0;
    _acceso = false;

    if(_meta.tipo == segnavia::Meta::PUNTO)
    {
        int i = _meta.tx + _meta.ty * a.larghezza;
        segna(i, ARRIVO);
        g_coda[_fine++] = uint16_t(i);
        _cerca = a.larghezza * a.altezza;
    }
}

// Un pezzo di lavoro: prima si cercano le celle della meta, poi l'onda si allarga finche' non ha visto tutto.
void Segnavia::_allarga(const mondo::Area& a)
{
    const uint8_t* g = a.griglia;
    int w = a.larghezza;
    int celle = w * a.altezza;

    if(_cerca < celle)
    {
        int fine = celle - _cerca < LETTE_PER_FRAME ? celle : _cerca + LETTE_PER_FRAME;

        for(int i = _cerca; i < fine; ++i)
        {
            int c = g[i];
            bool e_la_meta = _meta.tipo == segnavia::Meta::CELLA ? c == _meta.dove :
                             mondo::varco(c) && mondo::varco_di(a, c - mondo::PRIMO_VARCO).destinazione == _meta.dove;

            if(e_la_meta)
            {
                segna(i, ARRIVO);
                g_coda[_fine & (CODA - 1)] = uint16_t(i);
                ++_fine;
            }
        }

        _cerca = fine;
        return;
    }

    for(int n = 0; n < ONDA_PER_FRAME && _testa != _fine; ++n)
    {
        int i = g_coda[_testa & (CODA - 1)];
        ++_testa;

        // la griglia ha il bordo solido o di varchi: dall'interno non si esce; i varchi in riga 0 si guardano prima
        const int vicino[4] = { i - 1, i + 1, i - w, i + w };

        for(int k = 0; k < 4; ++k)
        {
            int j = vicino[k];

            if(j < 0 || j >= celle)
            {
                continue;
            }

            int c = g[j];

            if(! mondo::solida(c) && ! mondo::varco(c) && strada(j) == 0)
            {
                segna(j, (k ^ 1) + 1);      // da li' si torna verso i
                g_coda[_fine & (CODA - 1)] = uint16_t(j);
                ++_fine;
            }
        }

        BN_ASSERT(_fine - _testa <= CODA, "Segnavia: coda piena ", _fine - _testa);
    }
}

// La strada da qui per al piu' PASSI_AVANTI passi, fin dove si vede dritto: dietro un angolo la freccia indica prima
// l'angolo, non il muro. False se l'onda non e' ancora arrivata o se si e' gia' alla meta. Se la meta e' un varco che
// si vede (in una stanza, che sta tutta sullo schermo, sempre) la freccia va sul varco.
bool Segnavia::_guarda_avanti(const mondo::Esploratore& e, const mondo::Area& a)
{
    int w = a.larghezza;
    int i = mondo::cella_x(e) + mondo::cella_y(e) * w;
    int x = 0;
    int y = 0;
    int vista_x = 0;
    int vista_y = 0;
    int passi = 0;
    int ultimo = 0;
    bool dritto = true;
    bool stanza = w <= 32 && a.altezza <= 22;
    int limite = stanza ? PASSI_STANZA : PASSI_AVANTI;
    int s = strada(i);
    _alla_meta = false;

    if(s == 0)
    {
        return false;
    }

    for(; passi < limite && s != ARRIVO; ++passi)
    {
        ultimo = s;
        x += s == 1 ? -1 : (s == 2 ? 1 : 0);
        y += s == 3 ? -1 : (s == 4 ? 1 : 0);
        i += s == 1 ? -1 : (s == 2 ? 1 : (s == 3 ? -w : w));
        s = strada(i);

        if(dritto && passi < PASSI_AVANTI)
        {
            dritto = in_vista(a, mondo::cella_x(e), mondo::cella_y(e), x, y);

            if(dritto)
            {
                vista_x = x;
                vista_y = y;
            }
            else if(! stanza)
            {
                break;
            }
        }
    }

    if(s == ARRIVO && passi < PASSI_VICINO)
    {
        return false;
    }

    _verso = aiuti::verso_di(vista_x, vista_y);
    _vista = int8_t(bn::max(vista_x < 0 ? -vista_x : vista_x, vista_y < 0 ? -vista_y : vista_y));

    // sul varco solo se sta sullo schermo e la freccia non finisce addosso a Ubaldo
    bool a_schermo = x > -14 && x < 14 && y > -9 && y < 9;
    bool addosso = x > -3 && x < 3 && y > -7 && y < 3;

    if(s == ARRIVO && _meta.tipo == segnavia::Meta::VARCO && (dritto || stanza) && a_schermo && ! addosso)
    {
        _alla_meta = true;
        _indica = ultimo == 1 ? aiuti::Verso::SINISTRA : (ultimo == 2 ? aiuti::Verso::DESTRA :
                  (ultimo == 3 ? aiuti::Verso::SU : aiuti::Verso::GIU));
        _fx = int16_t((mondo::cella_x(e) + x) * 8 + 4);
        _fy = int16_t((mondo::cella_y(e) + y) * 8 + 4);
    }

    return true;
}

// Accanto a Ubaldo, dalla parte della strada; se li' c'e' un compagno un passo piu' in la', finche' la strada va
// dritta, e solo se non c'e' posto sopra la testa (sulle facciate sembrerebbe indicare una porta).
void Segnavia::_scegli_posto(const mondo::Esploratore& e, const bn::ivector<aiuti::Punto>& compagni)
{
    const Posa& p = POSA[int(_verso)];
    _indica = _verso;

    for(int k = 0; k < 4; ++k)
    {
        int x = p.x + p.dx * k * 14;
        int y = p.y + p.dy * k * 14;
        bool libero = true;

        for(const aiuti::Punto& c : compagni)
        {
            int dx = c.x - e.x - x;
            int dy = c.y - 14 - e.y - y;
            libero = libero && ! (dx > -14 && dx < 14 && dy > -20 && dy < 20);
        }

        if(libero)
        {
            _fx = int16_t(x);
            _fy = int16_t(y);
            return;
        }

        if(24 + k * 14 + 14 > _vista * 8)       // la prossima starebbe oltre la strada che si vede
        {
            break;
        }
    }

    _fx = 0;
    _fy = SOPRA_LA_TESTA;
}

void Segnavia::aggiorna(const mondo::Esploratore& e, const bn::camera_ptr& camera, int mezza_x, int mezza_y,
                        const bn::sprite_palette_ptr& palette, const bn::ivector<aiuti::Punto>& compagni)
{
    const mondo::Area& a = mondo::area(e.area);

    if(int(e.area) != _area)
    {
        _area = int(e.area);
        _meta = segnavia::Meta();
        _prossimo_controllo = RESPIRO;
    }

    // la meta in un frame, la griglia da pulire nel seguente, poi l'onda: mai tutto insieme
    if(_da_pulire)
    {
        _da_pulire = false;
        _ricomincia(a);
        return;
    }

    if(--_prossimo_controllo <= 0)
    {
        _prossimo_controllo = CONTROLLO_OGNI;
        segnavia::Meta m = segnavia::meta(g_game_state, _area);

        if(int(g_game_state.obiettivo) != _obiettivo)       // un obiettivo nuovo, anche se la strada e' la stessa
        {
            _obiettivo = int(g_game_state.obiettivo);
            _mostra = SI_VEDE;
        }

        if(! (m == _meta))
        {
            _meta = m;
            _mostra = SI_VEDE;
            _da_pulire = m.tipo != segnavia::Meta::NIENTE;
            _acceso = false;
            BN_LOG("Segnavia: area ", _area, " meta ", int(m.tipo), " ", int(m.dove), " ", int(m.tx), " ", int(m.ty));
        }
    }

    if(_da_pulire)
    {
        // l'onda e' quella della meta di prima: si aspetta
    }
    else if(_meta.tipo != segnavia::Meta::NIENTE)
    {
        _allarga(a);

        if(--_attesa_verso <= 0)
        {
            _attesa_verso = SGUARDO_OGNI;
            _acceso = _guarda_avanti(e, a);

            if(_acceso && ! _alla_meta)
            {
                _scegli_posto(e, compagni);
            }
        }
    }
    else
    {
        _acceso = false;
    }

    if(e.x != _ex || e.y != _ey)
    {
        _ex = e.x;
        _ey = e.y;
        _fermo = 0;
    }
    else if(_fermo < DA_FERMO)
    {
        ++_fermo;
    }
    else
    {
        _mostra = bn::max(_mostra, DOPO_IL_PASSO);
    }

    // il conto parte quando la strada si sa: nel primo secondo di un'area l'onda sta ancora arrivando
    bool si_vede = _acceso && _mostra > 0;

    if(si_vede)
    {
        --_mostra;
    }

    if(! si_vede)
    {
        if(_freccia)
        {
            _freccia->set_visible(false);
        }

        return;
    }

    const Posa& p = POSA[int(_indica)];

    if(! _freccia)
    {
        _freccia = bn::sprite_ptr::create(0, 0, bn::sprite_shape_size(16, 16),
                                          bn::sprite_tiles_ptr::allocate(4, bn::bpp_mode::BPP_4), palette);
        _freccia->set_camera(camera);
        _freccia->set_z_order(bn::sprites::min_z_order() + 1);      // davanti alla gente, dietro il fumetto e i riquadri
        _disegno = -1;
    }

    if(_disegno != int(_indica))
    {
        _disegno = int8_t(_indica);
        bn::sprite_tiles_ptr tiles = _freccia->tiles();
        bn::span<bn::tile> vram = *tiles.vram();

        for(int t = 0; t < 4; ++t)
        {
            vram[t] = FORMA[p.forma].tile[t];
        }

        _freccia->set_horizontal_flip(p.specchio_x);
        _freccia->set_vertical_flip(p.specchio_y);
    }

    // il dondolio: 0, 1, 2, 1 pixel verso la strada, 8 vblank l'uno
    _dondola = avanti(_dondola, 32);
    int passo = _dondola >> 3;
    int k = passo == 3 ? 1 : passo;
    // sempre intera sullo schermo, anche quando la camera sta ancora raggiungendo Ubaldo
    int cx = camera.x().right_shift_integer();
    int cy = camera.y().right_shift_integer();
    int x = (_alla_meta ? 0 : e.x) + _fx + p.dx * k - mezza_x;
    int y = (_alla_meta ? 0 : e.y) + _fy + p.dy * k - mezza_y;
    int alto = cy - BORDO_Y - y;
    int basso = y - cy - BORDO_Y;

    // contro il bordo dello schermo finirebbe addosso a Ubaldo: allora gli sta di fianco, dove c'e' la strada
    if(! _alla_meta && (alto > 6 || basso > 6) && _fx > -12 && _fx < 12)
    {
        bool sinistra = e.x - mezza_x > cx;
        int di_la = mondo::cella_x(e) + (sinistra ? -2 : 2);
        bool muro = di_la < 0 || di_la >= a.larghezza || mondo::solida(mondo::cella(a, di_la, mondo::cella_y(e)));
        x += sinistra != muro ? -18 : 18;
    }

    _freccia->set_position(bn::max(cx - BORDO_X, bn::min(cx + BORDO_X, x)), bn::max(cy - BORDO_Y, bn::min(cy + BORDO_Y, y)));
    _freccia->set_visible(true);
}

}
