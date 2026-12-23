#ifndef GUBBIO_ANIMAZIONE_BATTAGLIA_H
#define GUBBIO_ANIMAZIONE_BATTAGLIA_H

#include "vista_battaglia.h"

// Le animazioni della battaglia (pezzo SAG), senza Butano: per ogni gesto della vista
// (include/vista_battaglia.h) e ogni fotogramma, che posa ha chi agisce e chi subisce, dove stanno,
// chi lampeggia, quanto trema lo schermo, che effetto si vede e dove sta il numero del danno.
//
// Il ritmo viene dalle battaglie del GBA che funzionano (Fire Emblem, Golden Sun): un passo verso il
// nemico, l'anticipazione tenuta (10 vblank), il colpo veloce (3), il fermo sull'impatto (8: tutto si
// ferma, il bersaglio diventa bianco, lo schermo trema), il bersaglio che arretra e torna, il numero
// che salta e ricade, il ritorno al proprio posto. Le pose sono quelle di tools/sagome_battaglia.py.
// src/autotest_animazione.cpp lo prova a tempo di compilazione.
namespace gubbio::battaglia::animazione
{

// Nell'ordine di POSE in tools/sagome_battaglia.py: e' l'indice della posa nello sprite.
enum class Posa : uint8_t
{
    RIPOSO,
    RESPIRO,
    ANTICIPA,
    COLPO,
    COLPITO,
    POTERE,
    CADUTO,
    PASSO,      // la corsa: il passo lungo, un piede a terra
    SLANCIO,    // la corsa: le gambe si incrociano, il corpo sale
    LIBERA,     // nessuna posa imposta: la figura respira da sola (respiro())
};

inline constexpr int POSE_DISEGNATE = int(Posa::LIBERA);

// Lo scarto: nel colpo la figura e' disegnata piu' indietro nel suo sprite (e nella carica piu' avanti) per far
// posto all'arma intera; la scena sposta lo sprite di altrettanto verso il nemico, cosi' i piedi restano dove
// sono. Pixel per una figura di 32, il doppio e qualcosa (SCARTO_GRANDE) per Corrado. Gli stessi numeri di
// 'scarto' in POSE_BASE (tools/sagome_battaglia.py), confrontati in tests/test_scena_battaglia.py.
[[nodiscard]] constexpr int scarto(Posa p)
{
    switch(p)
    {

    case Posa::ANTICIPA:
        return -3;

    case Posa::COLPO:
        return 4;

    case Posa::COLPITO:
        return -2;

    default:
        return 0;
    }
}

// La corsa: passo e slancio, 4 vblank l'uno.
[[nodiscard]] constexpr Posa corsa(int f)
{
    return (f / 4) % 2 ? Posa::SLANCIO : Posa::PASSO;
}

// Gli effetti, nell'ordine di EFFETTI in tools/sagome_battaglia.py; ognuno ha FOTOGRAMMI_EFFETTO pose.
enum class Effetto : uint8_t
{
    NESSUNO,
    SCIA,           // il fendente: un arco d'acciaio (Giorgio, i soldati)
    SCINTILLA,      // l'impatto: una stella che si apre
    RAGGIO,         // il Giudizio della Verga: una colonna di luce dall'alto (Ubaldo)
    FIAMMA,         // il fuoco di Antonio e l'ustione
    AURA,           // il Fervore che si raccoglie: anelli d'oro che salgono
    SCUDO,          // il Muro della Fede, il Bastione: un alone azzurro
    SCHEGGE,        // lo scudo che si rompe
    POLVERE,        // la polvere del passo
    DARDO,          // il verrettone della balestra in volo
    RAGGIO_ALTO,    // il pezzo di sopra della colonna di luce
    PALLA,          // il fuoco di Antonio in volo
    AFFONDO,        // la stoccata: un lampo dritto con la punta (spada tesa, lancia, pugnale)
    URTO,           // la mazzata: la stella grande e l'anello (Corrado)
    CONTEGGIO,
};

inline constexpr int FOTOGRAMMI_EFFETTO = 4;

// Il colore che un lampo sostituisce a tutta la figura (una palette intera, il contorno resta).
enum class Lampo : uint8_t
{
    NESSUNO,
    BIANCO,     // colpito
    FUOCO,      // ustionato
    LUCE,       // curato, protetto, il Fervore che sale
};

// I campi vanno dal piu' grande al piu' piccolo (docs/regole_sviluppo_gba.md, punto 7): 40 byte invece di 56.
struct Quadro
{
    int avanti_attore = 0;          // quanto della corsa ha fatto, in AVANZATA-esimi (0 al suo posto, AVANZATA arrivato)
    int oltre_attore = 0;           // pixel in piu' (l'affondo) o in meno (la carica, il rimbalzo) del punto d'arrivo
    int fotogramma_attore = 0;
    int indietro_bersaglio = 0;     // pixel di rinculo, lontano da chi colpisce
    int fotogramma_bersaglio = 0;
    int scossa = 0;                 // pixel di tremito verticale dello schermo
    int volo = -1;                  // il proiettile in volo: 0..VOLO-1 (la scena lo porta da chi tira al bersaglio)
    int su_numero = 0;              // pixel sopra la posizione di riposo del numero
    Posa posa_attore = Posa::LIBERA;
    Lampo lampo_attore = Lampo::NESSUNO;
    Effetto effetto_attore = Effetto::NESSUNO;
    Posa posa_bersaglio = Posa::LIBERA;
    Lampo lampo_bersaglio = Lampo::NESSUNO;
    Effetto effetto_bersaglio = Effetto::NESSUNO;
    bool bersaglio_visibile = true;
    bool numero = false;
};

// Come si colpisce: l'effetto proprio di chi colpisce, e se il colpo e' forte (un'abilita' col
// Fervore, la Suprema, Corrado): il fermo piu' lungo, il lampo doppio, lo schermo che trema di piu'.
struct Stile
{
    Effetto colpo = Effetto::SCINTILLA;
    bool forte = false;
    bool parato = false;            // la barriera o il Bastione: all'impatto l'alone dello scudo
    bool assorbito = false;         // parato del tutto: chi subisce non barcolla e non lampeggia
    bool rompe = false;             // il colpo ha rotto lo scudo: le schegge dopo il fermo, dentro lo stesso colpo
    bool vola = false;              // chi colpisce (o cade) non tocca terra: niente polvere sotto i piedi
    bool resta_a_terra = false;     // CADUTA: un eroe resta in ginocchio, un nemico svanisce
    Effetto proiettile = Effetto::NESSUNO;  // chi tira da lontano: il verrettone, il fuoco che vola (VOLO)
};

// --- i tempi, in vblank (1/60 s) ---------------------------------------------------------------
inline constexpr int CORSA = 14;            // il passo verso il nemico (parte piano e frena, si vedono le gambe)
inline constexpr int ANTICIPA = 10;         // la posa caricata, tenuta
inline constexpr int SCATTO = 3;            // il colpo
inline constexpr int VOLO = 10;             // il colpo da lontano: il proiettile attraversa il campo
inline constexpr int FERMO = 8;             // il fermo sull'impatto
inline constexpr int FERMO_FORTE = 12;
inline constexpr int RINCULO = 14;          // il bersaglio arretra e torna
inline constexpr int RITORNO = 12;          // chi ha colpito torna al suo posto
inline constexpr int AVANZATA = 256;        // la corsa intera, in parti (una potenza di due: la scena scala senza dividere)
inline constexpr int PASSO = 20;            // pixel del passo di chi colpisce da lontano
inline constexpr int CARICA = 3;            // pixel indietro mentre carica il colpo
inline constexpr int AFFONDO = 4;           // pixel in piu' nel colpo
inline constexpr int RINCULO_PIXEL = 3;

// Il numero del danno: sale, ricade, rimbalza una volta, poi resta fermo.
inline constexpr int SALTO_NUMERO[] = { 0, 4, 7, 9, 10, 10, 9, 7, 4, 0, 2, 3, 3, 2, 0 };
inline constexpr int SALTO_FOTOGRAMMI = int(sizeof(SALTO_NUMERO) / sizeof(SALTO_NUMERO[0]));

[[nodiscard]] constexpr int salto(int f)
{
    return f < 0 ? 0 : (f < SALTO_FOTOGRAMMI ? SALTO_NUMERO[f] : 0);
}

[[nodiscard]] constexpr int fermo(const Stile& s)
{
    return s.forte ? FERMO_FORTE : FERMO;
}

// Gli istanti del colpo: quando arriva il colpo, quando scatta l'impatto, quando si torna.
[[nodiscard]] constexpr int inizio_scatto()
{
    return CORSA + ANTICIPA;
}

[[nodiscard]] constexpr int scatto(const Stile& s = {})
{
    return s.proiettile == Effetto::NESSUNO ? SCATTO : VOLO;
}

[[nodiscard]] constexpr int impatto(const Stile& s = {})
{
    return CORSA + ANTICIPA + scatto(s);
}

// Quando lo scudo va in pezzi: finito il fermo, mentre chi ha colpito e' ancora li' davanti.
[[nodiscard]] constexpr int rottura(const Stile& s)
{
    return impatto(s) + fermo(s);
}

[[nodiscard]] constexpr int inizio_ritorno(const Stile& s)
{
    return impatto(s) + fermo(s) + RINCULO;
}

[[nodiscard]] constexpr int durata_colpo(const Stile& s)
{
    return inizio_ritorno(s) + RITORNO;
}

[[nodiscard]] constexpr int durata(Gesto g, const Stile& s = {})
{
    switch(g)
    {

    case Gesto::COLPO:
    case Gesto::IMMUNE:
        return durata_colpo(s);

    case Gesto::USTIONE:
    case Gesto::CURA:
        return 36;

    case Gesto::POTERE:
        return 32;

    case Gesto::PARATA:
        return 20;

    case Gesto::SCUDO_ROTTO:
        return 28;

    case Gesto::CADUTA:
        return s.forte ? 84 : 40;

    default:
        return 6;
    }
}

// La curva della corsa: parte piano, corre, frena (3t^2 - 2t^3). Una tabella per durata, gia' fatta in ROM.
template<int N>
struct Curva
{
    int16_t parti[N + 1] = {};

    consteval Curva()
    {
        for(int f = 0; f <= N; ++f)
        {
            parti[f] = int16_t(AVANZATA * (3 * f * f * N - 2 * f * f * f) / (N * N * N));
        }
    }
};

inline constexpr Curva<CORSA> CURVA_CORSA;
inline constexpr Curva<RITORNO> CURVA_RITORNO;

// Quando il gesto "succede": le barre, il suono, il numero cambiano adesso, non quando chi colpisce parte.
[[nodiscard]] constexpr int momento(Gesto g, const Stile& s)
{
    return g == Gesto::COLPO || g == Gesto::IMMUNE ? impatto(s) : (g == Gesto::USTIONE ? 6 : (g == Gesto::CURA ? 12 : 0));
}

// Il tremito: alterna su e giu', e si spegne in 'n' fotogrammi.
[[nodiscard]] constexpr int tremito(int ampiezza, int f, int n)
{
    if(f < 0 || f >= n)
    {
        return 0;
    }

    int a = (ampiezza * (n - f) + n - 1) / n;
    return f % 2 ? -a : a;
}

[[nodiscard]] constexpr Quadro quadro_colpo(int f, const Stile& s, bool immune)
{
    Quadro q;
    int t_scatto = inizio_scatto();
    int t_impatto = impatto(s);
    int t_ritorno = inizio_ritorno(s);
    int fe = fermo(s);

    // chi colpisce: il passo, l'anticipazione, il colpo, il ritorno
    if(f < CORSA)
    {
        q.posa_attore = corsa(f);
        q.avanti_attore = CURVA_CORSA.parti[f + 1];
        bool polvere = f < 2 * FOTOGRAMMI_EFFETTO && ! s.vola;
        q.effetto_attore = polvere ? Effetto::POLVERE : Effetto::NESSUNO;
        q.fotogramma_attore = polvere ? f / 2 : 0;
    }
    else if(f < t_scatto)
    {
        // il Fuoco si chiama a braccia levate, con la fiamma in mano; il resto si carica con l'arma
        q.posa_attore = s.proiettile == Effetto::PALLA ? Posa::POTERE : Posa::ANTICIPA;
        q.avanti_attore = AVANZATA;
        q.oltre_attore = f - CORSA < CARICA ? CORSA - f - 1 : -CARICA;
    }
    else if(f < t_ritorno)
    {
        int dopo = f - t_impatto;
        q.posa_attore = f < t_impatto + fe + 4 ? Posa::COLPO : Posa::RIPOSO;
        q.avanti_attore = AVANZATA;
        q.oltre_attore = AFFONDO;

        if(immune && dopo >= 0)
        {
            // il ferro rimbalza: chi colpisce viene ricacciato indietro
            q.oltre_attore = AFFONDO - (dopo < 8 ? dopo + 2 : 10);
            q.posa_attore = dopo < 10 ? Posa::COLPITO : Posa::RIPOSO;
        }
        else if(dopo >= fe)
        {
            q.oltre_attore = AFFONDO - (dopo - fe < AFFONDO ? dopo - fe : AFFONDO);
        }
    }
    else
    {
        int da = f - t_ritorno + 1;
        q.posa_attore = f < durata_colpo(s) - 1 ? corsa(f - t_ritorno) : Posa::RIPOSO;
        q.avanti_attore = AVANZATA - CURVA_RITORNO.parti[da];
        q.oltre_attore = immune && da < 10 - AFFONDO ? da - (10 - AFFONDO) : 0;
    }

    // il proiettile in volo: chi tira resta nella posa del colpo
    bool tira = s.proiettile != Effetto::NESSUNO;

    if(tira && f >= t_scatto && f < t_impatto)
    {
        q.effetto_attore = s.proiettile;
        q.fotogramma_attore = ((f - t_scatto) / 2) % FOTOGRAMMI_EFFETTO;
        q.volo = f - t_scatto;
    }

    // l'effetto del colpo: parte con lo scatto (con l'arrivo del proiettile), due vblank per fotogramma
    int fx = f - (tira ? t_impatto : t_scatto);

    int lento = s.colpo == Effetto::RAGGIO && ! immune ? 2 : 1;     // la colonna di luce si tiene: 4 vblank
    int d = f - t_impatto;
    int in_pezzi = s.rompe && ! immune ? f - rottura(s) : -1;

    if(in_pezzi >= 0 && in_pezzi < 4 * FOTOGRAMMI_EFFETTO)
    {
        q.effetto_bersaglio = Effetto::SCHEGGE;
        q.fotogramma_bersaglio = in_pezzi >> 2;
    }
    else if(s.parato && d >= 0 && d < 4 * FOTOGRAMMI_EFFETTO)
    {
        q.effetto_bersaglio = Effetto::SCUDO;
        q.fotogramma_bersaglio = d >> 2;
    }
    else if(s.forte && s.colpo == Effetto::AFFONDO && ! immune && d >= 2 && d < 2 + 2 * FOTOGRAMMI_EFFETTO)
    {
        // la stoccata col Fervore: dopo la riga di luce, lo scoppio
        q.effetto_bersaglio = Effetto::URTO;
        q.fotogramma_bersaglio = (d - 2) >> 1;
    }
    else if(fx >= 0 && fx < (2 * FOTOGRAMMI_EFFETTO) << (lento - 1))
    {
        q.effetto_bersaglio = immune ? Effetto::SCINTILLA : s.colpo;
        q.fotogramma_bersaglio = fx >> lento;
    }

    if(d < 0)
    {
        return q;
    }

    if(immune)
    {
        q.scossa = tremito(1, d, 6);
        return q;
    }

    q.numero = true;
    q.su_numero = salto(d);

    if(in_pezzi >= 0 && in_pezzi < 4 * FOTOGRAMMI_EFFETTO)
    {
        q.posa_bersaglio = Posa::COLPITO;
        q.lampo_bersaglio = in_pezzi < 3 ? Lampo::BIANCO : Lampo::NESSUNO;
        q.indietro_bersaglio = in_pezzi < 12 ? 2 : 0;
        q.scossa = tremito(2, in_pezzi, 10);
        return q;
    }

    if(s.assorbito)
    {
        q.scossa = tremito(1, d, 6);
        return q;
    }

    // chi subisce: bianco nell'impatto (due volte se forte), arretra e torna, il numero salta
    q.posa_bersaglio = d < fe + RINCULO - 4 ? Posa::COLPITO : Posa::LIBERA;
    q.lampo_bersaglio = d < 3 || (s.forte && d >= 5 && d < 7) ? Lampo::BIANCO : Lampo::NESSUNO;
    q.indietro_bersaglio = d < fe ? RINCULO_PIXEL : (d < fe + RINCULO ? RINCULO_PIXEL - RINCULO_PIXEL * (d - fe) / RINCULO : 0);
    q.scossa = tremito(s.forte ? 3 : 1, d, fe);
    return q;
}

// Il quadro 'f' del gesto 'g' (0 <= f < durata(g, s)).
[[nodiscard]] constexpr Quadro quadro(Gesto g, int f, const Stile& s = {})
{
    Quadro q;

    switch(g)
    {

    case Gesto::COLPO:
        return quadro_colpo(f, s, false);

    case Gesto::IMMUNE:
        return quadro_colpo(f, s, true);

    case Gesto::USTIONE:
        q.effetto_bersaglio = f < 24 ? Effetto::FIAMMA : Effetto::NESSUNO;
        q.fotogramma_bersaglio = (f / 3) % FOTOGRAMMI_EFFETTO;
        q.lampo_bersaglio = f < 16 && (f / 4) % 2 == 0 ? Lampo::FUOCO : Lampo::NESSUNO;
        q.posa_bersaglio = f >= 4 && f < 22 ? Posa::COLPITO : Posa::LIBERA;
        q.numero = f >= 6;
        q.su_numero = salto(f - 6);
        break;

    case Gesto::CURA:
        q.posa_attore = f < 22 ? Posa::POTERE : Posa::LIBERA;
        q.effetto_bersaglio = f >= 6 && f < 6 + 4 * FOTOGRAMMI_EFFETTO ? Effetto::AURA : Effetto::NESSUNO;
        q.fotogramma_bersaglio = (f - 6) / 4;
        q.lampo_bersaglio = f >= 10 && f < 14 ? Lampo::LUCE : Lampo::NESSUNO;
        q.numero = f >= 12;
        q.su_numero = salto(f - 12);
        break;

    case Gesto::POTERE:
        q.posa_attore = f < 26 ? Posa::POTERE : Posa::LIBERA;
        q.effetto_attore = f < 6 * FOTOGRAMMI_EFFETTO ? Effetto::AURA : Effetto::NESSUNO;
        q.fotogramma_attore = (f / 6) % FOTOGRAMMI_EFFETTO;
        q.lampo_attore = f >= 8 && f < 11 ? Lampo::LUCE : Lampo::NESSUNO;
        // il Muro e il Bastione su un altro: l'alone compare anche su di lui
        q.effetto_bersaglio = f >= 12 && f < 12 + 4 * FOTOGRAMMI_EFFETTO ? Effetto::SCUDO : Effetto::NESSUNO;
        q.fotogramma_bersaglio = (f - 12) / 4;
        break;

    case Gesto::PARATA:
        q.effetto_bersaglio = f < 4 * FOTOGRAMMI_EFFETTO ? Effetto::SCUDO : Effetto::NESSUNO;
        q.fotogramma_bersaglio = f / 4;
        q.lampo_bersaglio = f < 3 ? Lampo::LUCE : Lampo::NESSUNO;
        q.scossa = tremito(1, f, 6);
        break;

    case Gesto::SCUDO_ROTTO:
        q.posa_bersaglio = f < 20 ? Posa::COLPITO : Posa::LIBERA;
        q.effetto_bersaglio = f < 4 * FOTOGRAMMI_EFFETTO ? Effetto::SCHEGGE : Effetto::NESSUNO;
        q.fotogramma_bersaglio = f / 4;
        q.lampo_bersaglio = f < 4 ? Lampo::BIANCO : Lampo::NESSUNO;
        q.scossa = tremito(2, f, 10);
        q.indietro_bersaglio = f < 10 ? 2 : 0;
        break;

    case Gesto::CADUTA:
    {
        // il colosso (forte) resta in ginocchio, la terra trema, lampeggia due volte e poi svanisce
        int attesa = s.forte ? 44 : 0;
        int k = f - attesa;
        q.posa_bersaglio = Posa::CADUTO;
        q.bersaglio_visibile = s.resta_a_terra || k < 16 || (k < 36 && (k >> (s.forte ? 2 : 1)) % 2 == 0);
        int polvere = s.forte && f >= 16 ? f - 16 : f - 4;
        q.effetto_bersaglio = ! s.vola && polvere >= 0 && polvere < 3 * FOTOGRAMMI_EFFETTO ? Effetto::POLVERE : Effetto::NESSUNO;
        q.fotogramma_bersaglio = polvere / 3;
        q.scossa = s.forte ? tremito(3, f, 16) : tremito(1, f, 6);
        q.lampo_bersaglio = s.forte && ((f >= 30 && f < 34) || (f >= 40 && f < 44)) ? Lampo::BIANCO : Lampo::NESSUNO;
        break;
    }

    default:
        break;
    }

    if(q.fotogramma_attore < 0 || q.fotogramma_attore >= FOTOGRAMMI_EFFETTO)
    {
        q.fotogramma_attore = 0;
    }

    if(q.fotogramma_bersaglio < 0 || q.fotogramma_bersaglio >= FOTOGRAMMI_EFFETTO)
    {
        q.fotogramma_bersaglio = 0;
    }

    return q;
}

// Il respiro di chi aspetta: riposo e respiro, 30 vblank l'uno (Guida, scelta 11), sfasati per
// figura cosi' non respirano tutti insieme.
[[nodiscard]] constexpr Posa respiro(int tick, int slot)
{
    return ((tick + slot * 17) / 30) % 2 ? Posa::RESPIRO : Posa::RIPOSO;
}

}

#endif
