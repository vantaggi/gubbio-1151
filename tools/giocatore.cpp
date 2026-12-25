// Il giocatore automatico: gioca la ROM VERA (quella che si da' ai giocatori, GUBBIO_AVVIO 0) coi soli tasti,
// da «Nuova partita» ai titoli di coda. Dello stato del gioco legge la memoria (GameState, Battaglia, i piedi di
// Ubaldo), ma non la scrive mai. Le regole le prende dagli stessi header del gioco (include/): dove porta un
// varco, quale scena e' pronta, le voci del menu di battaglia.
//
//   giocatore ROM.gba FILE.sav g_game_state g_scena chiave=valore...
//     voce=0|1|N     le scelte: sempre la prima, sempre la seconda, o a caso col seme N (N > 1)
//     pilota=forte|medio|debole    come combatte (docs/bilanciamento.md)
//     quest=0|1|2|3  1: fa anche incarichi, forzieri, guardie e infiltrato; 2: gli incarichi li prende e li finisce, ma non
//                    li consegna mai; 3: prima raccoglie, e li prende il piu' tardi possibile (quelli dell'atto I di notte,
//                    quello dell'atto II nel III)
//     borgo=0|1      passa dalla scelta facoltativa di A1-05b (Sant'Andrea)
//     gente=0|1      parla con tutti, in ogni fase
//     salva=0|1      dopo ogni scena salva dalla pausa, spegne la console, riaccende, Continua e confronta
//     seme=N         i tempi d'attesa e il pilota medio
//     foto=CARTELLA  una schermata a ogni scena
//     massimo=N      frame al massimo
//
// Per sapere dove andare segue l'obiettivo della cronaca con la freccia di Select (aiuti::prossima_area), come
// farebbe chi non conosce la storia. Se l'obiettivo non basta lo scrive («GUIDA: ...») e va dove la storia e' pronta.
// Lo lancia tools/partita_intera.py.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <set>
#include <string>
#include <vector>

#define private public      // il comando scelto si confronta con quello eseguito (Battaglia::_comandi)
#include "battaglia.h"
#undef private
#include "scheda_mosse.h"
#include "segnavia.h"
#include "menu_pagine.h"
#include "negozio.h"
#include "save_data.h"

extern "C" {
#include <mgba/flags.h>
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba-util/vfs.h>
#include <fcntl.h>
}

using namespace gubbio;
using namespace gubbio::storia;

namespace
{

enum { A = 1, B = 2, SELECT = 4, START = 8, DESTRA = 16, SINISTRA = 32, SU = 64, GIU = 128 };

mCore* core = nullptr;
color_t* schermo = nullptr;
unsigned largo, alto;
long frame_n = 0;
long massimo = 3000000;
bool crollato = false;
bool titoli = false;
bool slot_usato[2] = {};
int invito = 0;                 // l'invito a salvare dopo i titoli (e alla fine dell'assaggio): 0 no, 1 da servire, 2 servito
int inviti_serviti = 0;
bool duello_perso = false;
int ultima_scelta = -1;
int scelte_di_fila = 0;              // dall'ultima scena finita
std::string rom, sav, cartella_foto;
uint32_t ind_stato, ind_scena, ind_piedi = 0;
int conta_guida = 0, conta_errori = 0;
int battaglie_vinte[battaglia::INCONTRI] = {}, battaglie_perse[battaglia::INCONTRI] = {};
uint32_t rng = 1;

uint32_t caso(uint32_t n)
{
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;
    return rng % n;
}

void errore(const char* f, ...)
{
    va_list a;
    va_start(a, f);
    printf("[%ld] ERRORE ", frame_n);
    vprintf(f, a);
    printf("\n");
    va_end(a);
    ++conta_errori;
}

void logga(mLogger*, int cat, mLogLevel lv, const char* f, va_list a)
{
    bool debug = ! strcmp(mLogCategoryName(cat), "GBA Debug");

    if(! debug && ! (lv & (mLOG_ERROR | mLOG_FATAL | mLOG_GAME_ERROR)))
    {
        return;
    }

    char r[4096];
    vsnprintf(r, sizeof r, f, a);
    printf("[%ld] %s%s\n", frame_n, debug ? "" : "MGBA ", r);

    if(! debug || strstr(r, "ASSERT"))
    {
        crollato = crollato || strstr(r, "ASSERT");
        ++conta_errori;
    }

    titoli = titoli || strstr(r, "Titoli di coda");

    if(strstr(r, "Invito a salvare") || strstr(r, "Fine dell'atto II"))
    {
        invito = 1;
    }
    else if(const char* s = strstr(r, "SALVA: slot "); s && invito == 1)
    {
        invito = 2;
        ++inviti_serviti;
        slot_usato[s[12] - '0'] = true;
    }

    // con GUBBIO_ATTO_II la storia riprende appena si esce dalla pagina Salva: da qui B non serve piu'
    if(ATTO_II && invito == 2 && ! strncmp(r, "Scena ", 6))
    {
        invito = 0;
    }

    if(strstr(r, "Duello perso: il menu"))
    {
        duello_perso = true;
    }
    else if(strstr(r, "Duello perso: voce"))
    {
        duello_perso = false;
    }

    const char* s = strstr(r, "Scelta ");

    if(s)
    {
        ultima_scelta = atoi(s + 7);
        ++scelte_di_fila;
    }
}

mLogger logger = {};

long foto_ogni = 0, foto_da = 0;

void foto(const std::string& nome)
{
    if(cartella_foto.empty())
    {
        return;
    }

    FILE* f = fopen((cartella_foto + "/" + nome + ".ppm").c_str(), "wb");
    fprintf(f, "P6\n%u %u\n255\n", largo, alto);

    for(unsigned i = 0; i < largo * alto; ++i)
    {
        uint32_t c = schermo[i];
        unsigned char rgb[3] = { (unsigned char) c, (unsigned char) (c >> 8), (unsigned char) (c >> 16) };
        fwrite(rgb, 1, 3, f);
    }

    fclose(f);
}

void accendi_la_console()
{
    core = mCoreFind(rom.c_str());
    core->init(core);
    mCoreInitConfig(core, nullptr);
    core->desiredVideoDimensions(core, &largo, &alto);
    schermo = schermo ? schermo : (color_t*) malloc(largo * alto * BYTES_PER_PIXEL);
    core->setVideoBuffer(core, schermo, largo);

    if(! mCoreLoadFile(core, rom.c_str()) || ! core->loadSave(core, VFileOpen(sav.c_str(), O_CREAT | O_RDWR)))
    {
        printf("ROM o salvataggio non caricati\n");
        exit(2);
    }

    core->reset(core);
}

void spegni_la_console()
{
    core->unloadROM(core);
    mCoreConfigDeinit(&core->config);
    core->deinit(core);
}

template<class T> void leggi(uint32_t indirizzo, T& dove)
{
    // EWRAM (0x02...) o IWRAM (0x03...), direttamente dalla memoria dell'emulatore
    size_t quanti = 0;
    const uint8_t* m = (const uint8_t*) core->getMemoryBlock(core, indirizzo >> 24, &quanti);
    memcpy(&dove, m + (indirizzo & 0xFFFFFF), sizeof(T));
}

GameState stato()
{
    GameState s;
    leggi(ind_stato, s);
    return s;
}

// La Battaglia si legge dalla memoria del GBA byte per byte: il suo puntatore, che qui e' lungo il doppio e non vale
// niente, deve restare l'ultimo campo.
static_assert(offsetof(battaglia::Battaglia, _incontro) > offsetof(battaglia::Battaglia, _pilota_debole) &&
              offsetof(battaglia::Battaglia, _incontro) - offsetof(battaglia::Battaglia, _pilota_debole) <= 8,
              "un campo dopo il puntatore della Battaglia: il giocatore automatico leggerebbe dati sbagliati");

const battaglia::Battaglia& scena()
{
    static battaglia::Battaglia b(0, 1);
    leggi(ind_scena, b);
    return b;
}

battaglia::Fase fase_battaglia()
{
    battaglia::Fase f;
    leggi(ind_scena + offsetof(battaglia::Battaglia, _fase), f);
    return f;
}

uint32_t tempo_prima = 0;
int persi = 0;          // frame persi camminando
int fermo = 0;          // frame di fila senza che l'esplorazione giri (tempo_frames sale solo li')

void un_frame(int tasti)
{
    core->setKeys(core, tasti);
    core->runFrame(core);
    ++frame_n;

    if(foto_ogni && frame_n >= foto_da && frame_n % foto_ogni == 0)
    {
        foto("f_" + std::to_string(frame_n));
    }

    uint32_t t = 0;
    leggi(ind_stato + offsetof(GameState, tempo_frames), t);
    int fermo_prima = fermo;
    fermo = t == tempo_prima ? fermo + 1 : 0;

    // uno o due frame fermi fra due frame di cammino: persi (gli scatti che si vedono giocando)
    if(fermo == 0 && (fermo_prima == 1 || fermo_prima == 2) && ind_piedi)
    {
        mondo::Esploratore e;
        leggi(ind_piedi, e);
        persi += fermo_prima;
        printf("[%ld] PERSI %d area %d a %d,%d\n", frame_n, fermo_prima, int(e.area), e.x, e.y);
    }

    tempo_prima = t;

    if(crollato || frame_n > massimo)
    {
        printf("[%ld] FINE %s\n", frame_n, crollato ? "crash" : "tempo scaduto");
        foto("fine");
        exit(1);
    }
}

void tocca(int tasto, int dopo = 8)
{
    un_frame(tasto);
    un_frame(tasto);

    for(int i = 0; i < dopo; ++i)
    {
        un_frame(0);
    }
}

// Un frame perso ogni tanto (il gioco non ce l'ha fatta in un vblank) non e' un dialogo: si aspettano tre frame.
bool si_cammina() { return fermo < 3; }

// I piedi di Ubaldo: l'Esploratore dentro l'Esplorazione, che sta sullo stack di main (IWRAM), sempre allo stesso
// posto per una ROM. Si cerca la prima volta dallo spawn 0 della Piazza Grande.
mondo::Esploratore piedi()
{
    mondo::Esploratore e;
    leggi(ind_piedi, e);
    return e;
}

void cerca_i_piedi(int area, int x, int y)
{
    mondo::Esploratore atteso;
    atteso.area = mondo::AreaId(area);
    atteso.x = x;
    atteso.y = y;

    for(uint32_t i = 0x03000000; i < 0x03008000 - sizeof(mondo::Esploratore); i += 4)
    {
        mondo::Esploratore e;
        leggi(i, e);

        if(e.area == atteso.area && e.x == atteso.x && e.y == atteso.y && e.varco_sotto == -1 && e.ultimo_varco == -1)
        {
            ind_piedi = i;
            printf("[%ld] piedi a %08x\n", frame_n, i);
            return;
        }
    }

    errore("piedi di Ubaldo non trovati");
    exit(2);
}

// --- La battaglia -------------------------------------------------------------------------------------------

std::string pilota = "medio";

battaglia::Comando decidi(const battaglia::Battaglia& b, int e, const battaglia::Voci& voci)
{
    using namespace battaglia;
    const Unita& u = b.eroe(e);

    if(pilota == "forte")
    {
        return b._comandi[e];       // la scelta che il pilota del gioco ha gia' scritto (SCELTA_COMANDI)
    }

    std::vector<int> vivi;

    for(int n = 0; n < NEMICI_MAX; ++n)
    {
        if(b.nemico(n).vivo())
        {
            vivi.push_back(n);
        }
    }

    int t = vivi[caso(uint32_t(vivi.size()))];

    if(u.carica)
    {
        return voci.voce[0].comando;
    }

    if(pilota == "debole")
    {
        return Comando(TipoComando::USA_ABILITA, AbilitaId::ATTACCO, t, 0);
    }

    // il medio di tools/bilanciamento.py: a caso fra le mosse sensate; mangia se qualcuno e' sotto un terzo
    int f = bersaglio_predefinito(b, Puntamento::ALLEATO);
    int pv = b.eroe(f).pv * 100 / b.eroe(f).pv_max;

    for(int k = 0; k < voci.quante; ++k)
    {
        const Comando& c = voci.voce[k].comando;

        if(voci.voce[k].possibile && c.tipo == TipoComando::OGGETTO && c.oggetto == OggettoId::CRESCIA && pv < 33 && caso(10) < 7)
        {
            return c;
        }
    }

    if(e == UBALDO && u.fervore >= ABILITA[int(AbilitaId::MURO_DELLA_FEDE)].costo && pv < 50 && caso(10) < 6)
    {
        return Comando(TipoComando::USA_ABILITA, AbilitaId::MURO_DELLA_FEDE, f, 0);
    }

    AbilitaId firma = ABILITA_FIRMA[e];
    std::vector<Comando> scelte = { Comando(TipoComando::USA_ABILITA, AbilitaId::ATTACCO, t, 0) };

    if(u.fervore >= ABILITA[int(firma)].costo)
    {
        scelte.insert(scelte.end(), 2, Comando(TipoComando::USA_ABILITA, firma, t, 0));
    }

    if(e == GIORGIO && u.fervore >= ABILITA[int(AbilitaId::BASTIONE_AZZURRO)].costo && caso(4) == 0)
    {
        scelte.push_back(Comando(TipoComando::USA_ABILITA, AbilitaId::BASTIONE_AZZURRO, -1, 0));
    }

    if(u.fervore >= ABILITA[int(firma)].costo + BOOST_COSTO[BOOST_SUPREMA] && caso(10) < 3)
    {
        scelte.push_back(Comando(TipoComando::CARICA, firma, -1, 0));
    }

    return scelte[caso(uint32_t(scelte.size()))];
}

bool in_battaglia()
{
    return fermo > 3 && fase_battaglia() == battaglia::Fase::CODA;
}

// Il round: per ogni Santo vivo la voce nel menu, poi il bersaglio, con su, giu' e A.
void un_round()
{
    using namespace battaglia;

    for(int i = 0; i < 40; ++i)     // il pannello si apre
    {
        un_frame(0);
    }

    // gli aiuti sul Fervore, la prima volta: A, e il pannello si apre
    for(int i = 0; i < int(Aiuto::NESSUNO) && aiuto_da_dare(scena(), stato().aiuti_visti) != Aiuto::NESSUNO; ++i)
    {
        foto("aiuto_" + std::to_string(int(aiuto_da_dare(scena(), stato().aiuti_visti))));
        tocca(A);

        for(int k = 0; k < 40; ++k)
        {
            un_frame(0);
        }
    }

    Battaglia b = scena();
    int round = b.firma().round;
    GameState p = stato();
    int promessi[OGGETTI_IN_BATTAGLIA] = {};
    Comando voluti[EROI];

    for(int e = 0; e < EROI; ++e)
    {
        if(! b.eroe(e).vivo())
        {
            continue;
        }

        int scorte[OGGETTI_IN_BATTAGLIA];

        for(int k = 0; k < OGGETTI_IN_BATTAGLIA; ++k)
        {
            scorte[k] = p.oggetti[int(OGGETTI_USABILI[k])] - promessi[k];
        }

        Voci voci = voci_del_menu(b, e, scorte);
        Comando c = decidi(b, e, voci);
        int voce = -1;

        for(int k = 0; k < voci.quante && voce < 0; ++k)
        {
            const Comando& v = voci.voce[k].comando;
            bool uguale = v.tipo == c.tipo && (c.tipo == TipoComando::OGGETTO ? v.oggetto == c.oggetto : v.abilita == c.abilita);
            voce = uguale && voci.voce[k].possibile ? k : -1;
        }

        if(voce < 0)
        {
            voce = 0;               // il doppio colpo del pilota forte non e' nel menu: si usa la mossa normale
            c = voci.voce[0].comando;
        }

        c = voci.voce[voce].comando.tipo == TipoComando::USA_ABILITA ?
            Comando(TipoComando::USA_ABILITA, c.abilita, c.bersaglio, 0) : voci.voce[voce].comando;

        for(int k = 0; k < voce; ++k)
        {
            tocca(GIU);
        }

        tocca(A);
        Puntamento m = mira_del_comando(c);

        if(m != Puntamento::NESSUNO)
        {
            int da = bersaglio_predefinito(b, m);
            int verso = c.bersaglio >= 0 && sceglibile(b, m, c.bersaglio) ? c.bersaglio : da;

            for(int k = 0; k < NEMICI_MAX && da != verso; ++k)
            {
                da = prossimo_bersaglio(b, m, da, 1);
                tocca(GIU);
            }

            c.bersaglio = verso;
            tocca(A);
        }

        if(c.tipo == TipoComando::OGGETTO)
        {
            ++promessi[c.oggetto == OggettoId::CRESCIA ? 0 : 1];
        }

        voluti[e] = c;
    }

    // il round si gioca: fino alla prossima scelta o alla fine
    for(int i = 0; i < 600 && scena().fase() == battaglia::Fase::CODA && scena().firma().round == round; ++i)
    {
        un_frame(0);
    }

    Battaglia d = scena();

    if(d.fase() == battaglia::Fase::CODA && d.firma().round == round)
    {
        errore("il menu di battaglia non si e' chiuso (round %d)", round);
        foto("menu_battaglia_bloccato");
        tocca(B);
        return;
    }

    for(int e = 0; e < EROI && d.firma().round == round; ++e)
    {
        if(b.eroe(e).vivo() && (d._comandi[e].tipo != voluti[e].tipo || d._comandi[e].abilita != voluti[e].abilita))
        {
            errore("comando diverso da quello scelto: Santo %d round %d", e, round);
        }
    }
}

// --- Le scene, i dialoghi, i menu ---------------------------------------------------------------------------

int voce_voluta = 0;
bool borgo_dimenticato = false;     // borgo=2: la porta resta chiusa nell'Atto I (A1-05b), per le scene facoltative dopo

bool a_porta_romana_nel_digiuno()
{
    GameState p = stato();
    return piedi().area == mondo::AreaId::SANT_ANDREA && ! accesa(p, Bandiera::BORGO_DENTRO) && ! accesa(p, Bandiera::BORGO_FUORI) &&
           accesa(p, Bandiera::CITTA_IN_DIGIUNO);
}

// Un giro di quello che non e' esplorazione: la battaglia, o A per andare avanti; prima di A, giu' se si vuole la
// seconda voce di una scelta (nei dialoghi giu' non fa niente). Dopo il duello perso si riprova sempre (prima voce).
void avanti_col_dialogo()
{
    if(in_battaglia())
    {
        un_round();
        return;
    }

    // il round si anima: niente tasti, se no il primo A cadrebbe nel menu dei comandi appena si apre
    if(fase_battaglia() == battaglia::Fase::ESITO)
    {
        un_frame(0);
        return;
    }

    if(invito == 1 || invito == 2)
    {
        foto("invito_" + std::to_string(frame_n));
    }

    // salvata la partita dopo i titoli di coda, dalla pagina Salva si esce con B
    if(invito == 2)
    {
        tocca(B, 10);
        return;
    }

    int voce = voce_voluta > 1 ? int(caso(2)) : voce_voluta;

    if(borgo_dimenticato && a_porta_romana_nel_digiuno())
    {
        voce = 1;
    }

    // chi dice sempre di no a una domanda che il gioco ripete, prima o poi dice di si'
    if(voce && ! duello_perso && scelte_di_fila < 6)
    {
        tocca(GIU, 4);
    }

    if(! si_cammina() && ! in_battaglia())
    {
        tocca(A, 10);
    }
}

void fino_a_camminare()
{
    int giri = 0;

    while(true)
    {
        // qualche frame per essere sicuri che il controllo sia tornato davvero
        int fermi = 0;

        for(int i = 0; i < 6; ++i)
        {
            un_frame(0);
            fermi += ! si_cammina();
        }

        if(! fermi)
        {
            return;
        }

        avanti_col_dialogo();

        if(++giri > 60000)
        {
            errore("bloccato: il gioco non torna mai alla mappa");
            foto("bloccato");
            exit(1);
        }
    }
}

// --- I salvataggi -------------------------------------------------------------------------------------------

int slot_voluto = 0;
int prove_salvataggio = 0;

// Le parti di GameState che devono tornare identiche (non i contatori di frame).
bool uguali(GameState a, GameState b, bool anche_il_posto)
{
    a.frames = b.frames = 0;
    a.tempo_frames = b.tempo_frames = 0;

    if(! anche_il_posto)
    {
        a.x = b.x;
        a.y = b.y;
        a.area = b.area;
    }

    return ! memcmp(&a, &b, sizeof a);
}

// La partita che «Continua» deve riprendere da un .sav di una ROM di prima: quella con piu' tempo, aggiornata.
GameState partita_del_file()
{
    using namespace salvataggio;
    SaveData banche[SLOT][BANCHE] = {};
    FILE* f = fopen(sav.c_str(), "rb");

    if(! f || fread(banche, sizeof banche, 1, f) != 1)
    {
        printf("salvataggio vecchio non letto\n");
        exit(2);
    }

    fclose(f);
    GameState migliore = {};

    for(int s = 0; s < SLOT; ++s)
    {
        slot_usato[s] = stato_slot(banche[s][0], banche[s][1]) != StatoSlot::VUOTO;
        int b = banca_da_caricare(banche[s][0], banche[s][1]);

        if(b >= 0)
        {
            GameState p = estrai(banche[s][b]);
            dopo_il_caricamento(p);
            migliore = p.tempo_frames > migliore.tempo_frames ? p : migliore;
        }
    }

    return migliore;
}

void salva_spegni_continua(const char* quando)
{
    fino_a_camminare();
    slot_voluto = 1 - slot_voluto;
    mondo::Esploratore dove = piedi();
    GameState prima = stato();
    tocca(START, 20);

    if(si_cammina())
    {
        errore("la pausa non si apre");
        return;
    }

    for(int k = 0; k < menu::PAGINA_SALVA; ++k)
    {
        tocca(GIU);
    }

    tocca(A, 20);

    if(slot_voluto)
    {
        tocca(GIU);
    }

    tocca(A);

    if(slot_usato[slot_voluto])
    {
        tocca(A);       // sovrascrivere
    }

    slot_usato[slot_voluto] = true;

    for(int i = 0; i < 150; ++i)
    {
        un_frame(0);
    }

    foto(std::string("salva_") + quando);
    // si spegne qui, dentro il menu, come chi chiude l'app
    spegni_la_console();
    accendi_la_console();

    for(int i = 0; i < 240; ++i)
    {
        un_frame(0);
    }

    foto(std::string("titolo_") + quando);
    tocca(A, 90);        // «Continua» sullo slot con piu' tempo: l'ultimo
    foto(std::string("dove_eravamo_") + quando);
    GameState dopo = stato();
    prima.area = uint8_t(dove.area);
    prima.x = int16_t(dove.x);
    prima.y = int16_t(dove.y);
    ++prove_salvataggio;

    // Al caricamento il gioco ricava l'obiettivo dalle scene fatte (dopo_il_caricamento): il numero puo' cambiare (con
    // «Non ancora» in B-05, vedi autotest_menu), ma la meta che vede chi gioca no.
    if(area_dell_obiettivo(prima) != area_dell_obiettivo(dopo))
    {
        errore("salvataggio %s: la meta passa da %d a %d", quando, area_dell_obiettivo(prima), area_dell_obiettivo(dopo));
    }

    prima.obiettivo = ricava_obiettivo(prima);

    if(! uguali(prima, dopo, true))
    {
        errore("salvataggio %s: lo stato dopo Continua e' diverso", quando);
    }

    tocca(A, 30);
    fino_a_camminare();
    mondo::Esploratore qui = piedi();

    if(qui.area != dove.area || qui.x != dove.x || qui.y != dove.y)
    {
        errore("salvataggio %s: si riprende in un altro posto (%d %d,%d invece di %d %d,%d)", quando, int(qui.area), qui.x,
               qui.y, int(dove.area), dove.x, dove.y);
    }

    printf("[%ld] SALVATAGGIO %s slot %d ripreso\n", frame_n, quando, slot_voluto + 1);
}

// --- La strada ----------------------------------------------------------------------------------------------

struct Meta
{
    int varco = -1;                             // un varco dell'area, o
    std::vector<std::pair<int, int>> celle;     // una di queste celle (o abbastanza vicino, se ci sta una persona)
    bool parla = false;                         // arrivati, A
    std::string nome;
};

// Le distanze in celle dalla meta: si cammina scendendo. Gli altri varchi non si attraversano.
// muro: celle da non attraversare (per sapere se una strada le evita).
std::vector<int> campo(const mondo::Area& a, const Meta& m, unsigned chiusi, const std::vector<std::pair<int, int>>& muro = {})
{
    int w = a.larghezza, h = a.altezza;
    std::vector<int> d(size_t(w * h), -1);
    std::vector<char> vietata(size_t(w * h), 0);

    for(auto& c : muro)
    {
        vietata[size_t(c.first + c.second * w)] = 1;
    }

    std::vector<int> coda;

    for(int i = 0; i < w * h; ++i)
    {
        bool e = m.varco >= 0 && a.griglia[i] == mondo::PRIMO_VARCO + m.varco && ! ((chiusi >> m.varco) & 1);

        for(auto& c : m.celle)
        {
            e = e || i == c.first + c.second * w;
        }

        if(e)
        {
            d[size_t(i)] = 0;
            coda.push_back(i);
        }
    }

    for(size_t t = 0; t < coda.size(); ++t)
    {
        int i = coda[t], x = i % w, y = i / w;
        constexpr int P[4][2] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 } };

        for(auto& p : P)
        {
            int nx = x + p[0], ny = y + p[1];
            int c = mondo::cella(a, nx, ny);

            if(! mondo::solida(c) && ! mondo::varco(c) && d[size_t(nx + ny * w)] < 0 && ! vietata[size_t(nx + ny * w)])
            {
                d[size_t(nx + ny * w)] = d[size_t(i)] + 1;
                coda.push_back(nx + ny * w);
            }
        }
    }

    return d;
}

bool raggiungibile(const Meta& m, const GameState& p)
{
    mondo::Esploratore e = piedi();
    const mondo::Area& a = mondo::area(e.area);
    return campo(a, m, varchi_chiusi(p, int(e.area)))[size_t(mondo::cella_x(e) + mondo::cella_y(e) * a.larghezza)] >= 0;
}

// Cammina coi tasti fino alla meta. True se ci e' arrivato (o l'area e' cambiata, o e' partito qualcosa).
bool cammina(const Meta& m)
{
    mondo::Esploratore e = piedi();
    mondo::AreaId area = e.area;
    const mondo::Area& a = mondo::area(area);
    std::vector<int> d = campo(a, m, varchi_chiusi(stato(), int(area)));
    int senza_muoversi = 0;
    int mx = 0, my = 0;

    for(long f = 0; f < 20000; ++f)
    {
        e = piedi();

        if(e.area != area || ! si_cammina())
        {
            return true;
        }

        // con le foto accese, la strada vista da chi cammina (una ogni due secondi)
        if(f % 120 == 60)
        {
            foto("strada_" + std::to_string(frame_n) + "_area" + std::to_string(int(area)));
        }

        int cx = mondo::cella_x(e), cy = mondo::cella_y(e);
        int qui = d[size_t(cx + cy * a.larghezza)];

        if(qui < 0)
        {
            return false;
        }

        if(qui == 0 && m.varco < 0)
        {
            return true;
        }

        constexpr int P[4][3] = { { 1, 0, DESTRA }, { -1, 0, SINISTRA }, { 0, 1, GIU }, { 0, -1, SU } };
        int tasto = 0;
        bool tocco = false;

        for(auto& p : P)
        {
            int nx = cx + p[0], ny = cy + p[1];

            if(nx < 0 || ny < 0 || nx >= a.larghezza || ny >= a.altezza || d[size_t(nx + ny * a.larghezza)] != qui - 1)
            {
                continue;
            }

            // prima al centro del corridoio, poi avanti
            int fuori = p[0] ? e.y - mondo::piedi_y(cy) : e.x - mondo::piedi_x(cx);

            if(p[0] ? (fuori < -2 || fuori > 1) : (fuori < -1 || fuori > 0))
            {
                tasto = p[0] ? (fuori < 0 ? GIU : SU) : (fuori < 0 ? DESTRA : SINISTRA);
                tocco = true;
            }
            else
            {
                tasto = p[2];
            }

            break;
        }

        un_frame(tasto);

        if(tocco)
        {
            un_frame(0);
            un_frame(0);
        }

        senza_muoversi = e.x == mx && e.y == my ? senza_muoversi + 1 : 0;
        mx = e.x;
        my = e.y;

        if(senza_muoversi > 150)
        {
            errore("incastrato in area %d a %d,%d verso %s", int(area), e.x, e.y, m.nome.c_str());
            foto("incastrato");
            return false;
        }
    }

    errore("non arriva: %s", m.nome.c_str());
    return false;
}

std::vector<std::pair<int, int>> intorno(int area, int tx, int ty, int raggio_px)
{
    std::vector<std::pair<int, int>> v;
    const mondo::Area& a = mondo::area(mondo::AreaId(area));

    for(int y = ty - 2; y <= ty + 2; ++y)
    {
        for(int x = tx - 2; x <= tx + 2; ++x)
        {
            int dx = abs(x - tx) * 8, dy = abs(y - ty) * 8;
            int c = mondo::cella(a, x, y);

            // 4 px di margine: ci si ferma appena dentro la cella
            if(dx + 5 < raggio_px && dy + 5 < raggio_px && ! mondo::solida(c) && ! mondo::varco(c))
            {
                v.push_back({ x, y });
            }
        }
    }

    return v;
}

struct Persona { int area, tx, ty; };

Persona persona(const GameState& p, int i)
{
    const Npc& n = NPC_AMBIENTE[i];

    if(npc_assente(p, i))
    {
        return { -1, 0, 0 };
    }

    if(n.del_borgo && borgo_dentro(p))
    {
        return { int(mondo::AreaId::SANT_ANDREA), n.tx_borgo, n.ty_borgo };
    }

    return { n.area, n.tx, n.ty };
}

// --- La partita ---------------------------------------------------------------------------------------------

int con_quest = 0;
bool con_il_borgo = false, con_la_gente = false, con_salva = false, con_vecchia = false;
std::set<std::pair<int, int>> parlato;      // (persona, fase)
std::set<std::pair<int, int>> visitata;     // (area, fase)
std::set<std::string> rinunce;
int conversazioni = 0;

// Se con quest=N si parla adesso col datore di q: 2 non consegna mai (e quindi non prende un incarico gia' finito: la consegna
// seguirebbe subito), 3 aspetta l'ultimo momento.
bool vuole_il_datore(const GameState& p, int q)
{
    Momento d = momento_del_datore(p, q);

    if(d == Momento::CONSEGNA)
    {
        return con_quest != 2;
    }

    bool tardi = q < QUEST_ATTO_I ? fase_npc(p) == Fase::NOTTE : accesa(p, Bandiera::ATTO_III_INIZIATO);
    return d == Momento::PROPOSTA && (con_quest != 3 || tardi) && (con_quest != 2 || ! obiettivo_fatto(p, q));
}

int quante_quest(bool consegnate)
{
    GameState p = stato();
    int n = 0;

    for(int q = 0; q < QUEST; ++q)
    {
        n += consegnate ? accesa(p, int(QUEST_V1[q].consegnata)) : presa(p, q);
    }

    return n;
}

// Le cose facoltative nell'area dove si e'.
bool meta_facoltativa(const GameState& p, int area, Meta& m)
{
    auto prova = [&](const std::string& nome, std::vector<std::pair<int, int>> celle, bool parla) {
        Meta t;
        t.celle = celle;
        t.parla = parla;
        t.nome = nome;

        if(rinunce.count(nome))
        {
            return false;
        }

        if(celle.empty() || ! raggiungibile(t, p))
        {
            errore("non raggiungibile: %s in area %d", nome.c_str(), area);
            rinunce.insert(nome);
            return false;
        }

        m = t;
        return true;
    };

    if(con_quest)
    {
        for(int k = 0; k < GUARDIE_FORNACE; ++k)
        {
            const GuardiaFornace& g = GUARDIA_FORNACE[k];

            if(g.area == area && guardia_presente(p, k) && accesa(p, Bandiera::ANTONIO_NEL_GRUPPO) &&
               prova("guardia " + std::to_string(k), intorno(area, g.tx, g.ty, progressione::DISTANZA_CONTATTO), false))
            {
                return true;
            }
        }

        for(int k = 0; k < VEDETTE; ++k)
        {
            const Vedetta& v = VEDETTA[k];

            if(v.area == area && vedetta_presente(p, k) &&
               prova("vedetta " + std::to_string(k), intorno(area, v.tx, v.ty, progressione::DISTANZA_CONTATTO), false))
            {
                return true;
            }
        }

        for(int k = 0; k < RACCOLTE; ++k)
        {
            const Raccolta& r = RACCOLTA[k];

            if(r.area == area && raccolta_libera(p, k) &&
               prova("raccolta " + std::to_string(k), intorno(area, r.tx, r.ty, DISTANZA_RACCOLTA), false))
            {
                return true;
            }
        }

        for(int k = 0; k < FORZIERI; ++k)
        {
            const Forziere& f = FORZIERE[k];

            if(f.area == area && forziere_chiuso(p, k) &&
               prova("forziere " + std::to_string(k), intorno(area, f.tx, f.ty, DISTANZA_RACCOLTA), false))
            {
                return true;
            }
        }

        for(int q = 0; q < QUEST; ++q)
        {
            Momento d = momento_del_datore(p, q);

            if(QUEST_GIOCO[q].area == area && vuole_il_datore(p, q) &&
               prova("datore " + std::to_string(q) + (d == Momento::CONSEGNA ? " consegna" : ""),
                     intorno(area, QUEST_GIOCO[q].tx, QUEST_GIOCO[q].ty, 14), true))
            {
                return true;
            }
        }

        if(INFILTRATO.area == area && infiltrato_presente(p) &&
           prova("infiltrato", intorno(area, INFILTRATO.tx, INFILTRATO.ty, 14), true))
        {
            return true;
        }
    }

    for(int i = 0; i < NPC; ++i)
    {
        Persona n = persona(p, i);
        int fase = int(fase_npc(p));
        int indizio = indizio_dell_npc(p, i);
        bool utile = con_quest && indizio >= 0 && ! accesa(p, int(INDIZIO[indizio].bandiera));

        if(n.area == area && NPC_AMBIENTE[i].frasi[fase] > 0 && (utile || (con_la_gente && ! parlato.count({ i, fase }))) &&
           prova((utile ? "indizio " : "persona ") + std::to_string(i) + " fase " + std::to_string(fase),
                 intorno(area, n.tx, n.ty, 14), true))
        {
            parlato.insert({ i, fase });
            return true;
        }
    }

    return false;
}

bool facoltativa(int k) { return SCENA[k].imposta == 0 && SCENA[k].area >= 0; }

// La strada piu' corta da qui all'area a non passa da un varco chiuso dalla storia (la bottega sbarrata, le grotte).
bool strada_aperta(const GameState& p, int qui, int a)
{
    for(int x = qui; x != a;)
    {
        int y = aiuti::prossima_area(x, a);

        if(y < 0 || ((varchi_chiusi(p, x) >> mondo::varco_verso(mondo::AreaId(x), mondo::AreaId(y))) & 1))
        {
            return false;
        }

        x = y;
    }

    return true;
}

// Un'altra area dove c'e' qualcosa di facoltativo da fare, -1 se nessuna. Non si sale al monte prima di aver
// deciso del borgo, e nella gola ci si va solo con la storia: sono strade senza ritorno.
int area_facoltativa(const GameState& p, int qui)
{
    auto buona = [&](int a) {
        bool gola = mondo::area(mondo::AreaId(a)).cupa || a == int(mondo::AreaId::CONDOTTO);
        bool monte = a == int(mondo::AreaId::MONTE_INGINO) || a == int(mondo::AreaId::BASILICA) ||
                     a == int(mondo::AreaId::BASILICA_INTERNO) || a == int(mondo::AreaId::BOTTACCIONE);
        bool notte = fase_npc(p) == Fase::NOTTE;
        monte = monte && ! accesa(p, Bandiera::ATTO_II_INIZIATO);      // dopo, sul monte si va e si torna
        return a != qui && (notte || (! gola && ! monte)) && strada_aperta(p, qui, a);
    };

    std::vector<int> mete;

    // le scene che non accendono niente alla fine sono facoltative: la storia va avanti anche senza. Prima quelle che lo
    // sono davvero (in coda a tutte): la storia, andando avanti, le chiude
    for(int i = 0; i < SCENE; ++i)
    {
        int k = (PRIMA_FACOLTATIVA + i) % SCENE;

        if(con_il_borgo && facoltativa(k) && SCENA[k].area >= 0 && pronta(p, k, SCENA[k].area))
        {
            return SCENA[k].area == qui ? -1 : SCENA[k].area;
        }
    }

    if(con_quest)
    {
        for(int q = 0; q < QUEST; ++q)
        {
            if(vuole_il_datore(p, q))
            {
                mete.push_back(QUEST_GIOCO[q].area);
            }
        }

        for(int k = 0; k < RACCOLTE; ++k)
        {
            if(raccolta_presente(p, k) && (presa(p, RACCOLTA[k].quest) || con_quest == 3) && quest_consegnabile(p, RACCOLTA[k].quest) &&
               accesa(p, Bandiera::ANTONIO_NEL_GRUPPO))
            {
                mete.push_back(RACCOLTA[k].area);
            }
        }

        for(int k = 0; k < INDIZI; ++k)
        {
            if(indizi_attivi(p, INDIZIO[k].quest) && ! accesa(p, int(INDIZIO[k].bandiera)) &&
               NPC_AMBIENTE[INDIZIO[k].npc].frasi[int(fase_npc(p))] > 0)
            {
                mete.push_back(persona(p, INDIZIO[k].npc).area);
            }
        }

        if(infiltrato_presente(p))
        {
            mete.push_back(INFILTRATO.area);
        }
    }

    if(con_la_gente)
    {
        for(int a = 0; a < mondo::AREE_CONTEGGIO; ++a)
        {
            if(! visitata.count({ a, int(fase_npc(p)) }))
            {
                mete.push_back(a);
            }
        }
    }

    int scelta = -1;

    for(int a : mete)
    {
        if(buona(a) && prossima_scena(p, a) < 0 &&
           (scelta < 0 || aiuti::passi_fino_a(qui, a) < aiuti::passi_fino_a(qui, scelta)))
        {
            scelta = a;
        }
    }

    return scelta;
}

// Il passo obbligato nell'area dell'obiettivo: il nemico che si vede, la cella dell'innesco, Guido per l'alba.
bool meta_della_scena(const GameState& p, int area, Meta& m)
{
    int k = prossima_scena(p, area);

    if(k >= 0)
    {
        int b = SCENA[k].battaglia;

        if(b >= 0 && progressione::scontro_dell_incontro(b) >= 0)
        {
            for(const progressione::ScontroSullaMappa& s : progressione::SCONTRI_SULLA_MAPPA)
            {
                if(s.incontro == b)
                {
                    m.celle = intorno(area, s.tx, s.ty, progressione::DISTANZA_CONTATTO);
                }
            }

            m.nome = std::string("nemico di ") + SCENA[k].codice;
            return true;
        }

        int c = cella_dell_innesco(k);

        if(c >= 0)
        {
            const mondo::Area& a = mondo::area(mondo::AreaId(area));

            for(int i = 0; i < a.larghezza * a.altezza; ++i)
            {
                if(a.griglia[i] == c)
                {
                    m.celle.push_back({ i % a.larghezza, i / a.larghezza });
                }
            }

            m.nome = std::string("innesco di ") + SCENA[k].codice;
            return true;
        }

        m.nome = std::string("scena ") + SCENA[k].codice;
        return false;       // parte da sola
    }

    // un NPC che rifa' una domanda (la conferma dell'alba)
    int fase = int(fase_npc(p));

    for(int i = 0; i < NPC; ++i)
    {
        const Npc& n = NPC_AMBIENTE[i];

        for(int j = n.prima_frase[fase]; n.frasi[fase] > 0 && j < n.prima_frase[fase] + n.frasi[fase]; ++j)
        {
            const Battuta& b = FRASE_NPC[j];

            if(persona(p, i).area == area && b.tipo == TipoBattuta::SCELTA && b.accende[0] < 64 && ! accesa(p, int(b.accende[0])) &&
               vale(p, b.guardia, -1))
            {
                m.celle = intorno(area, persona(p, i).tx, persona(p, i).ty, 14);
                m.parla = true;
                m.nome = "domanda di NPC " + std::to_string(i);
                return true;
            }
        }
    }

    return false;
}

// Chi segue la freccia trova da solo la scena pronta qui: parte da sola, o non c'e' modo di raggiungere il varco
// verso l'obiettivo senza passarci sopra (la nebbia che chiude la gola, la strada d'ingresso).
bool sulla_strada_della_freccia(const GameState& p, int area, int obiettivo)
{
    Meta scena;

    if(! meta_della_scena(p, area, scena))
    {
        return true;
    }

    int prossima = aiuti::prossima_area(area, obiettivo);

    if(prossima < 0)
    {
        return false;
    }

    Meta varco;
    varco.varco = mondo::varco_verso(mondo::AreaId(area), mondo::AreaId(prossima));
    mondo::Esploratore e = piedi();
    const mondo::Area& a = mondo::area(e.area);
    return campo(a, varco, 0u, scena.celle)[size_t(mondo::cella_x(e) + mondo::cella_y(e) * a.larghezza)] < 0;
}

void racconta(const char* titolo)
{
    GameState p = stato();
    printf("[%ld] %s: area %d livelli %d %d %d exp %d %d %d crescia %d biscotti %d denari %d tempo %u s\n", frame_n, titolo,
           int(piedi().area), p.livello[0], p.livello[1], p.livello[2], p.esperienza[0], p.esperienza[1], p.esperienza[2],
           p.oggetti[0], p.oggetti[3], p.denari, unsigned(frame_n / 60));
}

void gioca()
{
    GameState p = stato();
    GameState prima = p;
    int gia_detto = -1;
    int fermate = 0;

    while(! accesa(p, FINE_DEL_GIOCO))
    {
        fino_a_camminare();
        p = stato();

        bool nuove = false;

        for(int k = 0; k < SCENE; ++k)
        {
            nuove = nuove || fatta(p, k) != fatta(prima, k);
        }

        if(nuove)
        {
            for(int k = 0; k < SCENE; ++k)
            {
                if(fatta(p, k) != fatta(prima, k))
                {
                    printf("[%ld] FATTA %s\n", frame_n, SCENA[k].codice);
                    racconta("STATO");
                    foto(std::string("dopo_") + SCENA[k].codice);

                    if(con_salva && ! accesa(p, FINE_DEL_GIOCO))
                    {
                        salva_spegni_continua(SCENA[k].codice);
                    }
                }
            }

            prima = p;
            fermate = 0;
            scelte_di_fila = 0;
            continue;
        }

        if(++fermate > 3000)
        {
            errore("la storia non va piu' avanti");
            foto("fermo");
            return;
        }

        int area = int(piedi().area);
        visitata.insert({ area, int(fase_npc(p)) });
        Meta m;

        if(meta_facoltativa(p, area, m))
        {
            if(cammina(m) && m.parla && si_cammina())
            {
                ++conversazioni;
                tocca(A, 12);

                if(si_cammina())
                {
                    errore("nessuno risponde: %s in area %d", m.nome.c_str(), area);
                    rinunce.insert(m.nome);
                }

                // la bottega: si esce con B
                for(int k = 0; k < 400 && ! si_cammina() && m.nome.find(" " + std::to_string(negozio::NPC_VENDITORE) + " fase") != std::string::npos; ++k)
                {
                    tocca(k % 2 ? B : A, 10);
                }
            }
            else if(! m.parla)
            {
                fino_a_camminare();
            }

            continue;
        }

        int altra = area_facoltativa(p, area);
        int obiettivo = area_dell_obiettivo(p);
        int verso = altra >= 0 ? altra : obiettivo;

        if(altra < 0 && (obiettivo < 0 || area == obiettivo || prossima_scena(p, area) >= 0))
        {
            if(prossima_scena(p, area) >= 0 && obiettivo >= 0 && obiettivo != area &&
               gia_detto != area + 100 * p.obiettivo && ! sulla_strada_della_freccia(p, area, obiettivo))
            {
                gia_detto = area + 100 * p.obiettivo;
                ++conta_guida;
                printf("[%ld] GUIDA: in area %d c'e' da giocare %s ma la freccia porta in area %d\n", frame_n, area,
                       SCENA[prossima_scena(p, area)].codice, obiettivo);
            }

            if(meta_della_scena(p, area, m))
            {
                // il segnavia (la freccia d'oro) deve portare allo stesso posto
                segnavia::Meta s = segnavia::meta(p, area);

                // davanti ai tre canonici (A2-07) tace apposta: chi e' stato lo scopre chi gioca
                if(s.tipo == segnavia::Meta::NIENTE && m.nome != "domanda di NPC " + std::to_string(NPC_ILARIO))
                {
                    errore("il segnavia tace in area %d: %s", area, m.nome.c_str());
                }

                if(! raggiungibile(m, p))
                {
                    errore("non raggiungibile: %s", m.nome.c_str());
                    foto("non_raggiungibile");
                    return;
                }

                if(cammina(m) && m.parla && si_cammina())
                {
                    tocca(A, 12);
                }

                for(int i = 0; i < 10; ++i)
                {
                    un_frame(0);
                }

                continue;
            }

            if(prossima_scena(p, area) >= 0)
            {
                un_frame(0);
                continue;
            }

            // l'obiettivo detto a schermo e' gia' raggiunto e non succede niente: la guida non basta
            verso = -1;

            for(int k = 0; k < SCENE && verso < 0; ++k)
            {
                verso = SCENA[k].area >= 0 && ! facoltativa(k) && pronta(p, k, SCENA[k].area) ? SCENA[k].area : -1;
            }

            if(gia_detto != area + 100 * p.obiettivo)
            {
                gia_detto = area + 100 * p.obiettivo;
                ++conta_guida;
                printf("[%ld] GUIDA: in area %d con l'obiettivo %d non succede niente; la storia e' pronta in area %d\n",
                       frame_n, area, int(p.obiettivo), verso);
            }

            if(verso < 0)
            {
                errore("nessuna scena pronta");
                return;
            }
        }

        int prossima = aiuti::prossima_area(area, verso);
        segnavia::Meta s = segnavia::meta(p, area);

        if(altra < 0 && (s.tipo != segnavia::Meta::VARCO || s.dove != prossima))
        {
            errore("il segnavia in area %d indica %d,%d e non l'area %d", area, int(s.tipo), int(s.dove), prossima);
        }

        m = Meta();
        m.varco = mondo::varco_verso(mondo::AreaId(area), mondo::AreaId(prossima));
        m.nome = "varco verso " + std::to_string(prossima);

        if(prossima < 0 || ! raggiungibile(m, p))
        {
            errore("da area %d non si va verso %d (prossima %d)", area, verso, prossima);
            foto("strada_chiusa");
            return;
        }

        cammina(m);
        fino_a_camminare();
        mondo::Esploratore ora = piedi();
        printf("[%ld] VIA area %d -> %d (verso %d) a %d,%d\n", frame_n, area, int(ora.area), verso, ora.x, ora.y);
    }
}

}

int main(int argc, char** argv)
{
    setvbuf(stdout, nullptr, _IOLBF, 0);
    rom = argv[1];
    sav = argv[2];
    ind_stato = uint32_t(strtoul(argv[3], nullptr, 16));
    ind_scena = uint32_t(strtoul(argv[4], nullptr, 16));

    for(int i = 5; i < argc; ++i)
    {
        std::string s = argv[i];
        std::string k = s.substr(0, s.find('=')), v = s.substr(s.find('=') + 1);

        if(k == "voce") voce_voluta = atoi(v.c_str());
        else if(k == "pilota") pilota = v;
        else if(k == "quest") con_quest = atoi(v.c_str());
        else if(k == "borgo") { con_il_borgo = v != "0"; borgo_dimenticato = v == "2"; }
        else if(k == "gente") con_la_gente = v == "1";
        else if(k == "vecchia") con_vecchia = v == "1";
        else if(k == "salva") con_salva = v == "1";
        else if(k == "seme") rng = uint32_t(atoi(v.c_str())) * 2654435761u + 1;
        else if(k == "foto") cartella_foto = v;
        else if(k == "ogni") foto_ogni = atol(v.c_str());      // con foto=: una ogni tanti frame, da "da"
        else if(k == "da") foto_da = atol(v.c_str());
        else if(k == "massimo") massimo = atol(v.c_str());
    }

    // la partita vecchia va letta dal file prima che la ROM ci scriva
    GameState vecchia = {};

    if(con_vecchia)
    {
        vecchia = partita_del_file();
    }

    logger.log = logga;
    mLogSetDefaultLogger(&logger);
    accendi_la_console();

    for(uint32_t i = 0; i < 200 + rng % 97; ++i)
    {
        un_frame(0);
    }

    foto("titolo");

    if(con_vecchia)
    {
        tocca(A, 90);        // «Continua» sullo slot con piu' tempo
        foto("dove_eravamo");

        if(! uguali(vecchia, stato(), true))
        {
            errore("la partita vecchia non si carica uguale");
        }

        tocca(A, 30);
        fermo = 0;
        cerca_i_piedi(vecchia.area, vecchia.x, vecchia.y);
        fino_a_camminare();
        racconta("RIPRESA");
        salva_spegni_continua("vecchia_slot_2");
        salva_spegni_continua("vecchia_slot_1");
        gioca();
        racconta("FINALE");
        printf("[%ld] ESITO finita %d titoli %d errori %d guida %d persi %d salvataggi %d conversazioni %d prese %d consegnate %d\n", frame_n,
               int(accesa(stato(), FINE_DEL_GIOCO)), int(titoli), conta_errori, conta_guida, persi, prove_salvataggio, conversazioni,
               quante_quest(false), quante_quest(true));
        return conta_errori ? 1 : 0;
    }

    tocca(A, 60);
    ind_piedi = 0;

    // il prologo, fino alla prima volta sulla mappa
    while(fermo)
    {
        avanti_col_dialogo();
    }

    mondo::Esploratore inizio;
    mondo::colloca(inizio, mondo::AreaId::PIAZZA_GRANDE, 0);
    cerca_i_piedi(int(inizio.area), inizio.x, inizio.y);
    gioca();
    GameState p = stato();
    racconta("FINALE");
    printf("[%ld] ESITO finita %d titoli %d errori %d guida %d persi %d salvataggi %d conversazioni %d prese %d consegnate %d\n", frame_n,
           int(accesa(p, FINE_DEL_GIOCO)), int(titoli), conta_errori, conta_guida, persi, prove_salvataggio, conversazioni,
               quante_quest(false), quante_quest(true));

    // dopo il finale: si torna alla mappa, si salva, si spegne, si continua e si gira ancora
    if(accesa(p, FINE_DEL_GIOCO))
    {
        fino_a_camminare();

        // la versione 1 invita una volta (i titoli), l'Atto II due (anche alla sua fine), il gioco intero tre
        if(invito != 2 || inviti_serviti != (ATTO_III ? 3 : ATTO_II ? 2 : 1))
        {
            errore("dopo i titoli di coda il gioco non ha fatto salvare (inviti serviti: %d)", inviti_serviti);
        }

        invito = 3;
        foto("dopo_il_finale");
        salva_spegni_continua("dopo_il_finale");

        for(int giro = 0; giro < 12; ++giro)
        {
            fino_a_camminare();
            int area = int(piedi().area);
            p = stato();
            Meta m;
            const mondo::Area& a = mondo::area(mondo::AreaId(area));
            int v = int(caso(a.varchi));

            if(a.varco[v].destinazione < 0 || ((varchi_chiusi(p, area) >> v) & 1))
            {
                continue;
            }

            m.varco = v;
            m.nome = "passeggiata dopo il finale";
            cammina(m);
        }

        racconta("DOPO");
    }

    printf("[%ld] CHIUSA errori %d\n", frame_n, conta_errori);
    return conta_errori ? 1 : 0;
}
