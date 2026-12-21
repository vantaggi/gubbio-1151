#include "vista_testo.h"

#include "bn_bg_palette_item.h"
#include "bn_bg_palette_ptr.h"
#include "bn_color.h"
#include "bn_regular_bg_map_cell_info.h"
#include "bn_regular_bg_map_ptr.h"
#include "bn_regular_bg_tiles_ptr.h"
#include "bn_size.h"
#include "bn_sprite_palette_item.h"
#include "bn_sprite_shape_size.h"
#include "bn_tile.h"

#include "formatta.h"
#include "stile/cornice.h"

namespace gubbio
{

namespace
{
    constexpr int LARGHEZZA_SCHERMO = 240;
    constexpr int ALTEZZA_SCHERMO = 160;

    struct ColoriCornice
    {
        bn::color colori[16];
    };

    constexpr ColoriCornice colori_cornice()
    {
        ColoriCornice c;

        for(int i = 0; i < 16; ++i)
        {
            c.colori[i] = bn::color(GUBBIO_VOCE(stile::CORNICE_PALETTE, i));
        }

        return c;
    }

    constexpr ColoriCornice COLORI_CORNICE = colori_cornice();

    // Sprite 32x16: la riga di testo (10 px) sta nella meta' alta.
    bn::sprite_ptr crea_sprite(int x, int y, const bn::sprite_tiles_ptr& tiles,
                               const bn::sprite_palette_ptr& palette)
    {
        bn::sprite_ptr s = bn::sprite_ptr::create(x + 16 - LARGHEZZA_SCHERMO / 2, y + 8 - ALTEZZA_SCHERMO / 2,
                                                  bn::sprite_shape_size(bn::sprite_shape::WIDE, bn::sprite_size::BIG),
                                                  tiles, palette);
        s.set_bg_priority(PRIORITA_RIQUADRI);     // sopra i riquadri e la scena
        return s;
    }

    void pulisci_tiles(bn::sprite_tiles_ptr& tiles)
    {
        for(bn::tile& t : *tiles.vram())
        {
            for(uint32_t& parola : t.data)
            {
                parola = 0;
            }
        }
    }

    void accendi_pixel(bn::sprite_tiles_ptr& tiles, int x_nello_sprite, int y, int inchiostro)
    {
        int parola = testo::parola_pixel(x_nello_sprite, y);
        bn::span<bn::tile> vram = *tiles.vram();
        vram[parola / 8].data[parola % 8] |= uint32_t(inchiostro) << testo::spostamento_pixel(x_nello_sprite);
    }

    constexpr int larghezza_numero_max()
    {
        int cifra_max = 0;

        for(char32_t c = U'0'; c <= U'9'; ++c)
        {
            int l = stile::trova_glifo(c)->larghezza;
            cifra_max = l > cifra_max ? l : cifra_max;
        }

        return stile::trova_glifo(U'-')->larghezza + stile::FONT_SPAZIATURA +
               5 * (cifra_max + stile::FONT_SPAZIATURA) - stile::FONT_SPAZIATURA;
    }

    static_assert(larghezza_numero_max() <= testi::LARGHEZZA_SPRITE, "\"-32768\" deve stare in uno sprite");
}

// Gli sprite si creano in mostra(), solo quelli che il testo tocca (MPA): un menu ha decine di scritte e gli
// sprite sono 128 in tutto. Prima ogni VistaTesto teneva sempre tutti gli sprite del suo contesto (21 per un
// dialogo anche per una riga corta).
VistaTesto::VistaTesto(testo::Contesto contesto, int x, int y, int inchiostro,
                       const bn::sprite_palette_ptr& palette) :
    _contesto(contesto),
    _sprite_per_riga(testo::sprite_per_riga(contesto)),
    _inchiostro(inchiostro),
    _x(x),
    _y(y),
    _palette(palette)
{
    BN_ASSERT(testo::righe_contesto(contesto) * _sprite_per_riga <= SPRITE_MAX, "VistaTesto: contesto troppo grande");
}

void VistaTesto::_pulisci()
{
    _sprite.clear();
    _tiles.clear();
}

void VistaTesto::mostra(testo::TestoId id)
{
    const testo::Testo& t = testo::dati(id);
    BN_ASSERT(t.contesto == _contesto, "VistaTesto: testo ", int(id), " di un altro contesto");

    _pulisci();
    _testo = &t;
    _rivelati = 0;
    _riga = 0;
    _nella_riga = 0;

    for(int r = 0; r < t.righe; ++r)
    {
        int ir = testo::indice_riga(t, r);
        int quanti = testo::sprite_accesi(ir, testo::riga(ir).glifi);
        BN_ASSERT(quanti <= _sprite_per_riga, "VistaTesto: riga oltre il contesto");
        _primo[r] = _sprite.size();

        for(int k = 0; k < quanti; ++k)
        {
            _tiles.push_back(bn::sprite_tiles_ptr::allocate(8, bn::bpp_mode::BPP_4));
            pulisci_tiles(_tiles.back());
            _sprite.push_back(crea_sprite(_x + k * testi::LARGHEZZA_SPRITE, _y + r * stile::FONT_INTERLINEA,
                                          _tiles.back(), _palette));
            _sprite.back().set_visible(false);
        }
    }
}

void VistaTesto::avanza()
{
    if(! _testo || completo())
    {
        return;
    }

    int ir = testo::indice_riga(*_testo, _riga);

    while(_nella_riga == testo::riga(ir).glifi)
    {
        ++_riga;
        _nella_riga = 0;
        ir = testo::indice_riga(*_testo, _riga);
    }

    int ig = testo::riga(ir).primo_glifo + _nella_riga;
    ++_nella_riga;
    ++_rivelati;

    int primo_sprite = _primo[_riga];
    int accesi = testo::sprite_accesi(ir, _nella_riga);
    BN_ASSERT(accesi <= _sprite_per_riga, "VistaTesto: punto di taglio oltre la riga");

    for(int k = 0; k < accesi; ++k)
    {
        _sprite[primo_sprite + k].set_visible(true);
    }

    testo::per_ogni_pixel(testo::glifo(testo::glifo_font(ig)), testo::x_glifo(ig), [&](int px, int py) {
        int k = px / testi::LARGHEZZA_SPRITE;
        BN_ASSERT(k < accesi, "VistaTesto: pixel in uno sprite spento, glifo ", ig);
        accendi_pixel(_tiles[primo_sprite + k], px % testi::LARGHEZZA_SPRITE, py, _inchiostro);
    });
}

void VistaTesto::sposta(int x, int y)
{
    int dx = x - _x;
    int dy = y - _y;
    _x = x;
    _y = y;

    for(bn::sprite_ptr& s : _sprite)
    {
        s.set_position(s.x() + dx, s.y() + dy);
        // tutto fuori, in alto: lo si spegne, se no le coordinate dell'OAM lo farebbero rientrare dal basso
        int alto = s.y().right_shift_integer() - 8 + ALTEZZA_SCHERMO / 2;
        s.set_visible(completo() && alto + 16 > 0 && alto < ALTEZZA_SCHERMO);
    }
}

void VistaTesto::rivela_tutto()
{
    while(_testo && ! completo())
    {
        avanza();
    }
}

void VistaTesto::contorna(int inchiostro)
{
    constexpr int A = 16;
    constexpr int SPRITE = 4;       // 256 byte di stack
    BN_ASSERT(completo() && _tiles.size() <= SPRITE, "VistaTesto: si contorna un testo corto gia' rivelato: ", _tiles.size());

    // per ogni sprite una maschera di 32 bit a riga (il bit 0 e' il pixel a sinistra)
    uint32_t acceso[SPRITE][A] = {};

    for(int k = 0; k < _tiles.size(); ++k)
    {
        bn::span<bn::tile> vram = *_tiles[k].vram();

        for(int y = 0; y < A; ++y)
        {
            for(int x = 0; x < testi::LARGHEZZA_SPRITE; ++x)
            {
                int parola = testo::parola_pixel(x, y);
                acceso[k][y] |= uint32_t(((vram[parola / 8].data[parola % 8] >> testo::spostamento_pixel(x)) & 15) != 0) << x;
            }
        }
    }

    for(int k = 0; k < _tiles.size(); ++k)
    {
        // gli sprite vicini nella stessa riga di testo
        bool sinistra = k > 0 && _sprite[k - 1].y() == _sprite[k].y();
        bool destra = k + 1 < _tiles.size() && _sprite[k + 1].y() == _sprite[k].y();
        uint32_t largo[A];

        for(int y = 0; y < A; ++y)
        {
            uint32_t m = acceso[k][y];
            largo[y] = m | m << 1 | m >> 1 | (sinistra ? acceso[k - 1][y] >> 31 : 0) | (destra ? acceso[k + 1][y] << 31 : 0);
        }

        for(int y = 0; y < A; ++y)
        {
            uint32_t bordo = (largo[y] | (y > 0 ? largo[y - 1] : 0) | (y + 1 < A ? largo[y + 1] : 0)) & ~acceso[k][y];

            for(int x = 0; bordo; ++x, bordo >>= 1)
            {
                if(bordo & 1)
                {
                    accendi_pixel(_tiles[k], x, y, inchiostro);
                }
            }
        }
    }
}

void VistaTesto::nascondi()
{
    _pulisci();
    _testo = nullptr;
    _rivelati = 0;
}

bool VistaTesto::completo() const
{
    return _testo && _rivelati == _testo->glifi;
}

int VistaTesto::rivelati() const
{
    return _rivelati;
}

VistaNumero::VistaNumero(int x, int y, int inchiostro, const bn::sprite_palette_ptr& palette, int contorno) :
    _tiles(bn::sprite_tiles_ptr::allocate(8, bn::bpp_mode::BPP_4)),
    _sprite(crea_sprite(x, y, _tiles, palette)),
    _inchiostro(inchiostro),
    _contorno(contorno)
{
}

void VistaNumero::mostra(int valore)
{
    char cifre[FORMATTA_CARATTERI_MAX + 1] = {};
    int n = formatta_intero(valore, cifre);
    _scrivi(cifre, n);
}

void VistaNumero::mostra_tempo(int secondi)
{
    char caratteri[TEMPO_CARATTERI_MAX + 1] = {};
    int n = formatta_tempo(secondi, caratteri);
    _scrivi(caratteri, n);
}

void VistaNumero::mostra_livelli(int a, int b, int c)
{
    char caratteri[LIVELLI_CARATTERI + 1] = {};
    int n = formatta_livelli(a, b, c, caratteri);
    _scrivi(caratteri, n);
}

void VistaNumero::mostra_volte(int n)
{
    char numero[FORMATTA_CARATTERI_MAX + 1] = {};
    char caratteri[FORMATTA_CARATTERI_MAX + 2] = { 'x' };
    int m = formatta_intero(n, numero);

    for(int k = 0; k < m; ++k)
    {
        caratteri[k + 1] = numero[k];
    }

    _scrivi(caratteri, m + 1);
}

void VistaNumero::mostra_su(int n)
{
    char caratteri[FORMATTA_CARATTERI_MAX + 2] = {};
    char numero[FORMATTA_CARATTERI_MAX + 1] = {};
    int m = formatta_intero(n, numero);

    for(int k = 0; k < m; ++k)
    {
        caratteri[k] = numero[k];
    }

    caratteri[m] = '/';
    _scrivi(caratteri, m + 1);
}

void VistaNumero::mostra_con_lettera(char lettera, int n)
{
    char caratteri[FORMATTA_CARATTERI_MAX + 2] = { lettera };
    char numero[FORMATTA_CARATTERI_MAX + 1] = {};
    int m = formatta_intero(n, numero);

    for(int k = 0; k < m; ++k)
    {
        caratteri[k + 1] = numero[k];
    }

    _scrivi(caratteri, m + 1);
}

void VistaNumero::mostra_frazione(int a, int b)
{
    char caratteri[2 * FORMATTA_CARATTERI_MAX + 2] = {};
    char numero[FORMATTA_CARATTERI_MAX + 1] = {};
    int n = 0;

    for(int k = 0, m = formatta_intero(a, numero); k < m; ++k)
    {
        caratteri[n++] = numero[k];
    }

    caratteri[n++] = '/';

    for(int k = 0, m = formatta_intero(b, numero); k < m; ++k)
    {
        caratteri[n++] = numero[k];
    }

    _scrivi(caratteri, n);
}

void VistaNumero::_scrivi(const char* caratteri, int n)
{
    BN_ASSERT(n >= 0 && n <= SCRITTO_MAX, "VistaNumero: scritta troppo lunga ", n);

    // la stessa scritta di prima: i tile sono gia' giusti
    if(n == _n_scritto)
    {
        bool uguale = true;

        for(int i = 0; i < n && uguale; ++i)
        {
            uguale = _scritto[i] == caratteri[i];
        }

        if(uguale)
        {
            return;
        }
    }

    _n_scritto = n;

    for(int i = 0; i < n; ++i)
    {
        _scritto[i] = caratteri[i];
    }

    constexpr int L = testi::LARGHEZZA_SPRITE;
    constexpr int A = 16;
    int x = _contorno >= 0 ? 1 : 0;     // col contorno, un pixel di margine a sinistra
    bool acceso[A][L] = {};

    pulisci_tiles(_tiles);

    for(int i = 0; i < n; ++i)
    {
        const stile::Glifo* g = stile::trova_glifo(char32_t(caratteri[i]));
        BN_ASSERT(g, "VistaNumero: carattere senza glifo ", int(caratteri[i]));

        testo::per_ogni_pixel(*g, x, [&](int px, int py) {
            if(px >= 0 && px < L && py >= 0 && py < A)
            {
                acceso[py][px] = true;
                accendi_pixel(_tiles, px, py, _inchiostro);
            }
        });

        x += g->larghezza + stile::FONT_SPAZIATURA;
    }

    _larghezza = n > 0 ? x - stile::FONT_SPAZIATURA : 0;

    if(_contorno < 0)
    {
        return;
    }

    // il contorno: ogni pixel spento con un vicino acceso (anche in diagonale)
    for(int py = 0; py < A; ++py)
    {
        for(int px = 0; px < L; ++px)
        {
            if(acceso[py][px])
            {
                continue;
            }

            bool vicino = false;

            for(int dy = -1; dy <= 1 && ! vicino; ++dy)
            {
                for(int dx = -1; dx <= 1 && ! vicino; ++dx)
                {
                    int vx = px + dx;
                    int vy = py + dy;
                    vicino = vx >= 0 && vx < L && vy >= 0 && vy < A && acceso[vy][vx];
                }
            }

            if(vicino)
            {
                accendi_pixel(_tiles, px, py, _contorno);
            }
        }
    }
}

void VistaNumero::colloca(int x, int y)
{
    _sprite.set_position(x + 16 - LARGHEZZA_SCHERMO / 2, y + 8 - ALTEZZA_SCHERMO / 2);
    _sprite.set_visible(true);
}

void VistaNumero::nascondi()
{
    _sprite.set_visible(false);
}

void VistaNumero::porta_sopra(int z)
{
    _sprite.set_bg_priority(0);
    _sprite.set_z_order(z);
}

bn::sprite_palette_ptr crea_palette_testo()
{
    return bn::sprite_palette_ptr::create(
        bn::sprite_palette_item(bn::span<const bn::color>(COLORI_CORNICE.colori), bn::bpp_mode::BPP_4));
}

namespace
{
    constexpr int TILE_VUOTO = stile::TILE_CORNICE;      // l'ultimo tile del fondo dei riquadri: trasparente

    bn::regular_bg_tiles_ptr tiles_riquadri()
    {
        bn::regular_bg_tiles_ptr tiles = bn::regular_bg_tiles_ptr::allocate(TILE_VUOTO + 1, bn::bpp_mode::BPP_4);
        bn::span<bn::tile> vram_tiles = *tiles.vram();

        for(int t = 0; t <= TILE_VUOTO; ++t)
        {
            for(int r = 0; r < 8; ++r)
            {
                vram_tiles[t].data[r] = t < TILE_VUOTO ? GUBBIO_VOCE(stile::CORNICE_TILE, t * 8 + r) : 0;
            }
        }

        return tiles;
    }

}

int larghezza_testo(testo::TestoId id)
{
    const testo::Testo& t = testo::dati(id);
    return testo::riga(testo::indice_riga(t, 0)).larghezza;
}

Riquadri::Riquadri() :
    _mappa(bn::regular_bg_map_ptr::allocate(
        bn::size(32, 32), tiles_riquadri(),
        bn::bg_palette_ptr::create(bn::bg_palette_item(bn::span<const bn::color>(COLORI_CORNICE.colori),
                                                       bn::bpp_mode::BPP_4)))),
    // Una mappa 256x256 centrata sullo schermo ha l'angolo in (-8, -48): si sposta in (0, 0).
    _bg(bn::regular_bg_ptr::create(256 / 2 - LARGHEZZA_SCHERMO / 2, 256 / 2 - ALTEZZA_SCHERMO / 2, _mappa))
{
    _bg.set_priority(PRIORITA_RIQUADRI);
    svuota();
}

void Riquadri::_cella(int tx, int ty, TileRiquadro t)
{
    if(tx < 0 || tx >= 32 || ty < 0 || ty >= 32)
    {
        return;
    }

    // La radice del vecchio bug della cornice: le celle scritte a mano in VRAM vogliono l'indice ASSOLUTO del
    // tile, cioe' quello nel blocco piu' tiles_offset(). Il blocco dei riquadri sta all'inizio della VRAM solo se
    // e' il primo fondo creato (la schermata di prova, la storia); in battaglia viene dopo il fondale, e senza
    // l'offset la cornice prendeva i tile del fondale.
    bn::regular_bg_map_cell_info info;
    info.set_tile_index(t.tile + _mappa.tiles_offset());
    info.set_horizontal_flip(t.hflip);
    info.set_vertical_flip(t.vflip);
    info.set_palette_id(_mappa.palette().id());
    (*_mappa.vram())[ty * 32 + tx] = info.cell();
}

void Riquadri::svuota()
{
    for(int ty = 0; ty < 32; ++ty)
    {
        for(int tx = 0; tx < 32; ++tx)
        {
            _cella(tx, ty, { TILE_VUOTO, false, false });
        }
    }
}

void Riquadri::buca(int x, int y, int colonne, int righe)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: la buca va sulla griglia dei tile");

    for(int cy = 0; cy < righe; ++cy)
    {
        for(int cx = 0; cx < colonne; ++cx)
        {
            _cella(x / 8 + cx, y / 8 + cy, { TILE_VUOTO, false, false });
        }
    }
}

void Riquadri::cornice(int x, int y, int colonne, int righe)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: la cornice va sulla griglia dei tile");
    BN_ASSERT(colonne >= 3 && righe >= 3, "Riquadri: una cornice 9-slice vuole almeno 3x3 tile");

    for(int cy = 0; cy < righe; ++cy)
    {
        for(int cx = 0; cx < colonne; ++cx)
        {
            _cella(x / 8 + cx, y / 8 + cy, tile_cornice(cx, cy, colonne, righe));
        }
    }
}

void Riquadri::cartiglio(int x, int y, int colonne)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: il cartiglio va sulla griglia dei tile");

    for(int cy = 0; cy < 2; ++cy)
    {
        for(int cx = 0; cx < colonne; ++cx)
        {
            _cella(x / 8 + cx, y / 8 + cy, tile_cartiglio(cx, cy, colonne));
        }
    }
}

bn::regular_bg_ptr crea_riquadro_dialogo()
{
    Riquadri r;
    r.cornice(stile::DIALOGO_X, stile::DIALOGO_Y, stile::DIALOGO_COLONNE, stile::DIALOGO_RIGHE);
    return r.bg();
}

}
