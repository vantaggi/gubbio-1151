#include "vista_testo.h"

#include "bn_bg_palette_item.h"
#include "bn_bg_palette_ptr.h"
#include "bn_color.h"
#include "bn_memory.h"
#include "bn_regular_bg_map_cell_info.h"
#include "bn_regular_bg_map_item.h"
#include "bn_regular_bg_map_ptr.h"
#include "bn_regular_bg_tiles_ptr.h"
#include "bn_size.h"
#include "bn_sprite_builder.h"
#include "bn_sprite_palette_item.h"
#include "bn_sprite_shape_size.h"
#include "bn_tile.h"

#include "formatta.h"
#include "glifo_veloce.h"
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
                               const bn::sprite_palette_ptr& palette, bool visibile)
    {
        // il costruttore di sprite: la priorita' prima di creare, cosi' Butano ordina lo sprite una volta sola
        bn::sprite_builder b(bn::sprite_shape_size(bn::sprite_shape::WIDE, bn::sprite_size::BIG), tiles, palette);
        b.set_position(x + 16 - LARGHEZZA_SCHERMO / 2, y + 8 - ALTEZZA_SCHERMO / 2);
        b.set_bg_priority(PRIORITA_RIQUADRI);     // sopra i riquadri e la scena
        b.set_visible(visibile);
        return b.release_build();
    }

    void pulisci_tiles(bn::sprite_tiles_ptr& tiles)
    {
        bn::span<bn::tile> vram = *tiles.vram();
        bn::memory::clear(vram.size(), vram[0]);
    }

    uint32_t* parole(bn::sprite_tiles_ptr& tiles)
    {
        return (*tiles.vram())[0].data;
    }

    // Un glifo della riga: 'vram' sono le prime parole degli sprite accesi (nullptr gli altri).
    void disegna_glifo(int ig, int inchiostro, uint32_t* const (&vram)[testi::SPRITE_PER_RIGA])
    {
        constexpr int TILE_PER_SPRITE = testi::LARGHEZZA_SPRITE / 8;
        const stile::Glifo& g = testo::glifo(testo::glifo_font(ig));
        int x = testo::x_glifo(ig);
        int tile = x / 8;
        uint32_t* due[2] = {};

        for(int k = 0; k < (x % 8 + g.larghezza > 8 ? 2 : 1); ++k, ++tile)
        {
            int sprite = tile / TILE_PER_SPRITE;
            uint32_t* p = sprite < testi::SPRITE_PER_RIGA ? vram[sprite] : nullptr;

            if(! p)
            {
                // solo uno spazio puo' cadere in uno sprite spento: non ha pixel
                BN_ASSERT(g.codice == U' ', "VistaTesto: pixel in uno sprite spento, glifo ", ig);
                return;
            }

            due[k] = p + (tile % TILE_PER_SPRITE) * 8;
        }

        scrivi_glifo(g.righe, testo::NIBBLE.parola, uint32_t(inchiostro), testo::spostamento_pixel(x), due[0], due[1]);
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
    _inchiostro_mostrato = _inchiostro;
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
                                          _tiles.back(), _palette, false));
        }
    }
}

void VistaTesto::scrivi(testo::TestoId id)
{
    if(_testo == &testo::dati(id) && completo() && _inchiostro == _inchiostro_mostrato)
    {
        return;
    }

    mostra(id);
    rivela_tutto();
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

    // il glifo tocca al piu' due sprite
    uint32_t* vram[testi::SPRITE_PER_RIGA] = {};

    for(int k = testo::x_glifo(ig) / testi::LARGHEZZA_SPRITE, fine = k + 2; k < fine && k < accesi; ++k)
    {
        vram[k] = parole(_tiles[primo_sprite + k]);
    }

    disegna_glifo(ig, _inchiostro, vram);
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
    if(! _testo || completo())
    {
        return;
    }

    for(int r = _riga; r < _testo->righe; ++r)
    {
        int ir = testo::indice_riga(*_testo, r);
        const testo::Riga& riga = testo::riga(ir);
        int accesi = testo::sprite_accesi(ir, riga.glifi);
        BN_ASSERT(accesi <= _sprite_per_riga, "VistaTesto: punto di taglio oltre la riga");

        uint32_t* vram[testi::SPRITE_PER_RIGA] = {};

        for(int k = 0; k < accesi; ++k)
        {
            vram[k] = parole(_tiles[_primo[r] + k]);
        }

        for(int g = r == _riga ? _nella_riga : 0; g < riga.glifi; ++g)
        {
            disegna_glifo(riga.primo_glifo + g, _inchiostro, vram);
        }

        for(int k = 0; k < accesi; ++k)
        {
            _sprite[_primo[r] + k].set_visible(true);
        }

        _nella_riga = riga.glifi;
        _riga = r;
    }

    _rivelati = _testo->glifi;
}

void VistaTesto::contorna(int inchiostro)
{
    constexpr int A = 16;
    constexpr int C = testi::LARGHEZZA_SPRITE / 8;
    constexpr int SPRITE = 4;       // 256 byte di stack
    BN_ASSERT(completo() && _tiles.size() <= SPRITE, "VistaTesto: si contorna un testo corto gia' rivelato: ", _tiles.size());

    // ogni riga di pixel di uno sprite e' una parola, come in VistaNumero (bit 31 = il pixel piu' a sinistra)
    uint32_t acceso[SPRITE][A] = {};

    for(int k = 0; k < _tiles.size(); ++k)
    {
        const bn::tile* tile = _tiles[k].vram()->data();

        for(int y = 0; y < A; ++y)
        {
            uint32_t riga = 0;

            for(int c = 0; c < C; ++c)
            {
                uint32_t parola = tile[(y / 8) * C + c].data[y % 8];

                for(int x = 0; x < 8; ++x, parola >>= 4)
                {
                    riga = riga << 1 | uint32_t((parola & 15) != 0);
                }
            }

            acceso[k][y] = riga;
        }
    }

    for(int k = 0; k < _tiles.size(); ++k)
    {
        // il contorno passa nello sprite accanto della stessa riga di testo
        bool sinistra = k > 0 && _sprite[k - 1].y() == _sprite[k].y();
        bool destra = k + 1 < _tiles.size() && _sprite[k + 1].y() == _sprite[k].y();
        uint32_t largo[A];

        for(int y = 0; y < A; ++y)
        {
            uint32_t m = acceso[k][y];
            largo[y] = m | m << 1 | m >> 1 | (sinistra ? acceso[k - 1][y] << 31 : 0) | (destra ? acceso[k + 1][y] >> 31 : 0);
        }

        bn::tile* tile = _tiles[k].vram()->data();

        for(int y = 0; y < A; ++y)
        {
            uint32_t bordo = (largo[y] | (y > 0 ? largo[y - 1] : 0) | (y + 1 < A ? largo[y + 1] : 0)) & ~acceso[k][y];

            for(int c = 0; c < C; ++c)
            {
                tile[(y / 8) * C + c].data[y % 8] |= testo::NIBBLE.parola[(bordo >> (24 - 8 * c)) & 0xFF] * uint32_t(inchiostro);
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
    _sprite(crea_sprite(x, y, _tiles, palette, true)),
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

    // ogni riga di pixel e' una parola (bit 31 = il pixel piu' a sinistra): cio' che esce dallo sprite cade da solo
    constexpr int L = testi::LARGHEZZA_SPRITE;
    constexpr int A = 16;
    static_assert(L == 32 && stile::FONT_ALTEZZA < A);
    int x = _contorno >= 0 ? 1 : 0;     // col contorno, un pixel di margine a sinistra
    uint32_t acceso[A] = {};

    for(int i = 0; i < n; ++i)
    {
        const stile::Glifo* g = stile::trova_glifo(char32_t(caratteri[i]));
        BN_ASSERT(g, "VistaNumero: carattere senza glifo ", int(caratteri[i]));

        for(int py = 0; py < stile::FONT_ALTEZZA && x < L; ++py)
        {
            acceso[py] |= (uint32_t(g->righe[py]) << 24) >> x;
        }

        x += g->larghezza + stile::FONT_SPAZIATURA;
    }

    _larghezza = n > 0 ? x - stile::FONT_SPAZIATURA : 0;
    bn::tile* tile = _tiles.vram()->data();
    uint32_t sopra = 0;     // la riga di prima

    for(int py = 0; py < A; ++py)
    {
        uint32_t riga = acceso[py];
        uint32_t bordo = 0;

        if(_contorno >= 0)
        {
            // il contorno: ogni pixel spento con un vicino acceso (anche in diagonale)
            uint32_t sotto = py + 1 < A ? acceso[py + 1] : 0;
            uint32_t intorno = sopra | riga | sotto;
            bordo = (intorno | (intorno << 1) | (intorno >> 1)) & ~riga;
            sopra = riga;
        }

        for(int c = 0; c < L / 8; ++c)
        {
            int byte = 24 - 8 * c;
            tile[(py / 8) * (L / 8) + c].data[py % 8] =
                testo::NIBBLE.parola[(riga >> byte) & 0xFF] * uint32_t(_inchiostro) |
                testo::NIBBLE.parola[(bordo >> byte) & 0xFF] * uint32_t(bordo ? _contorno : 0);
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

    constexpr int CELLE = 32 * 32;

    // Le celle dei riquadri a schermo (2 KB per banco): in EWRAM, Butano le copia al vblank.
    BN_DATA_EWRAM_BSS alignas(int) bn::regular_bg_map_cell s_celle[Riquadri::SCHERMI][CELLE];
    bool s_occupato[Riquadri::SCHERMI] = {};

    int prendi_schermo()
    {
        for(int k = 0; k < Riquadri::SCHERMI; ++k)
        {
            if(! s_occupato[k])
            {
                s_occupato[k] = true;
                return k;
            }
        }

        BN_ERROR("Riquadri: piu' di ", Riquadri::SCHERMI, " insieme");
        return 0;
    }

    bn::regular_bg_map_ptr mappa_riquadri(int schermo)
    {
        return bn::regular_bg_map_ptr::create(
            bn::regular_bg_map_item(s_celle[schermo][0], bn::size(32, 32)), tiles_riquadri(),
            bn::bg_palette_ptr::create(bn::bg_palette_item(bn::span<const bn::color>(COLORI_CORNICE.colori),
                                                           bn::bpp_mode::BPP_4)));
    }
}

int larghezza_testo(testo::TestoId id)
{
    const testo::Testo& t = testo::dati(id);
    return testo::riga(testo::indice_riga(t, 0)).larghezza;
}

Riquadri::Riquadri() :
    _schermo(prendi_schermo()),
    _mappa(mappa_riquadri(_schermo)),
    // Una mappa 256x256 centrata sullo schermo ha l'angolo in (-8, -48): si sposta in (0, 0).
    _bg(bn::regular_bg_ptr::create(256 / 2 - LARGHEZZA_SCHERMO / 2, 256 / 2 - ALTEZZA_SCHERMO / 2, _mappa))
{
    _bg.set_priority(PRIORITA_RIQUADRI);
    svuota();
}

Riquadri::~Riquadri()
{
    s_occupato[_schermo] = false;
}

// Scrive un rettangolo di celle (in tile, tagliato ai 32x32 della mappa): tile(cx, cy) dice che tile va nella cella.
template<typename Tile>
void Riquadri::_riempi(int tx, int ty, int colonne, int righe, Tile tile)
{
    // gli indici sono quelli dei tile dei riquadri: offset in VRAM e palette li aggiunge Butano copiando le celle
    bn::regular_bg_map_cell* celle = s_celle[_schermo];

    for(int cy = 0; cy < righe; ++cy)
    {
        int y = ty + cy;

        if(y < 0 || y >= 32)
        {
            continue;
        }

        for(int cx = 0; cx < colonne; ++cx)
        {
            int x = tx + cx;

            if(x >= 0 && x < 32)
            {
                TileRiquadro t = tile(cx, cy);
                bn::regular_bg_map_cell_info info;
                info.set_tile_index(t.tile);
                info.set_horizontal_flip(t.hflip);
                info.set_vertical_flip(t.vflip);
                celle[y * 32 + x] = info.cell();
            }
        }
    }

    _mappa.reload_cells_ref();
}

void Riquadri::svuota()
{
    bn::regular_bg_map_cell_info info;
    info.set_tile_index(TILE_VUOTO);
    unsigned cella = info.cell();
    bn::memory::set_words(cella | (cella << 16), CELLE / 2, s_celle[_schermo]);
    _mappa.reload_cells_ref();
}

void Riquadri::buca(int x, int y, int colonne, int righe)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: la buca va sulla griglia dei tile");
    _riempi(x / 8, y / 8, colonne, righe, [](int, int) { return TileRiquadro{ TILE_VUOTO, false, false }; });
}

void Riquadri::cornice(int x, int y, int colonne, int righe)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: la cornice va sulla griglia dei tile");
    BN_ASSERT(colonne >= 3 && righe >= 3, "Riquadri: una cornice 9-slice vuole almeno 3x3 tile");
    _riempi(x / 8, y / 8, colonne, righe,
            [colonne, righe](int cx, int cy) { return tile_cornice(cx, cy, colonne, righe); });
}

void Riquadri::cartiglio(int x, int y, int colonne)
{
    BN_ASSERT(x % 8 == 0 && y % 8 == 0, "Riquadri: il cartiglio va sulla griglia dei tile");
    _riempi(x / 8, y / 8, colonne, 2, [colonne](int cx, int cy) { return tile_cartiglio(cx, cy, colonne); });
}

bn::regular_bg_ptr crea_riquadro_dialogo()
{
    Riquadri r;
    r.cornice(stile::DIALOGO_X, stile::DIALOGO_Y, stile::DIALOGO_COLONNE, stile::DIALOGO_RIGHE);
    return r.bg();
}

}
