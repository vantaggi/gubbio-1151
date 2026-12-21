#ifndef GUBBIO_REGIA_LOGICA_H
#define GUBBIO_REGIA_LOGICA_H

#include "game_state.h"
#include "regia.h"

// Il lettore delle cutscene senza Butano: a che inquadratura si e', quale battuta del narratore si
// legge, quanto scorre ogni piano, quanto e' scura la dissolvenza. Start salta tutto, A avanza il
// testo; gli stacchi fra inquadrature sono netti, la dissolvenza c'e' solo all'inizio e alla fine.
// Gli effetti di un'inquadratura (tools/genera_regia.py): "colpo" con piu' piani fa comparire l'ultimo
// insieme al lampo (prima si vede com'era, poi il danno); "cade" fa cadere il penultimo fino al colpo;
// "entra" fa scivolare in quadro l'ultimo piano; "lampo" apre col lampo senza scossa; "segue" continua lo
// scorrimento dell'inquadratura prima, che intanto ha portato i suoi colori verso quelli della nuova.
// src/autotest_regia.cpp lo prova a tempo di compilazione; src/regia.cpp lo mette a schermo.
namespace gubbio::regia
{

inline constexpr int FRAME_DISSOLVENZA = 30;
inline constexpr int FRAME_COLPO = 30;          // quando cade il colpo in un'inquadratura "colpo"
inline constexpr int FRAME_LAMPO = 12;          // quanto dura il lampo bianco
inline constexpr int FRAME_SCOSSA = 20;         // quanto trema il quadro
inline constexpr int FRAME_PASSO = 15;          // ogni quanto i fanti cambiano posa
inline constexpr int FRAME_ENTRA = 32;          // quanto ci mette l'ultimo piano a entrare in quadro
inline constexpr int CORSA_ENTRA = 160;         // da quanti pixel a destra arriva
inline constexpr int FRAME_SERA = 128;          // quanto dura il passaggio dei colori prima di un "segue"
inline constexpr int PASSI_SERA = 64;

// Quanti piani ha un'inquadratura.
[[nodiscard]] constexpr int quanti_piani(const Inquadratura& q)
{
    int n = 0;

    while(n < PIANI_PER_INQUADRATURA && q.piani[n] >= 0)
    {
        ++n;
    }

    return n;
}

class Lettore
{

public:
    constexpr void inizia(int cutscene)
    {
        _c = &CUTSCENE_DATI[cutscene];
        _inquadratura = 0;
        _frame = 0;
        _frame_totale = 0;
        _avanzate = 0;
        _finita = false;
        _stacco = true;

        for(int& base : _base)
        {
            base = 0;
        }
    }

    // Un frame. Ritorna false a cutscene finita.
    constexpr bool passo(bool a, bool start)
    {
        if(_finita)
        {
            return false;
        }

        _stacco = false;

        if(start)
        {
            _finita = true;
            return false;
        }

        const Inquadratura& q = inquadratura();
        int frame_visto = _frame;

        // A: la battuta dopo; dopo l'ultima dell'inquadratura, l'inquadratura dopo
        if(a && q.battute > 0)
        {
            if(battuta_nell_inquadratura() + 1 < q.battute)
            {
                ++_avanzate;
            }
            else
            {
                _frame = q.frame;
            }
        }

        ++_frame;
        ++_frame_totale;

        if(_frame >= q.frame)
        {
            // "segue": i piani ripartono da dove si vedevano (anche se A ha accorciato l'inquadratura)
            bool segue = _inquadratura + 1 < _c->inquadrature && INQUADRATURA[_c->prima_inquadratura + _inquadratura + 1].segue;
            int piani = quanti_piani(q);
            _frame = frame_visto;

            for(int k = 0; k < PIANI_PER_INQUADRATURA; ++k)
            {
                _base[k] = segue ? scorrimento(k, piani) : 0;
            }

            ++_inquadratura;
            _frame = 0;
            _avanzate = 0;
            _stacco = true;

            if(_inquadratura >= _c->inquadrature)
            {
                _finita = true;
                return false;
            }
        }

        return true;
    }

    [[nodiscard]] constexpr const Inquadratura& inquadratura() const
    {
        return INQUADRATURA[_c->prima_inquadratura + _inquadratura];
    }

    [[nodiscard]] constexpr int indice_inquadratura() const
    {
        return _inquadratura;
    }

    // La battuta dell'inquadratura che si legge: il tempo dell'inquadratura si divide fra le sue
    // battute, A porta avanti prima.
    [[nodiscard]] constexpr int battuta_nell_inquadratura() const
    {
        const Inquadratura& q = inquadratura();

        if(q.battute == 0)
        {
            return -1;
        }

        int per_tempo = _frame * q.battute / q.frame;
        int b = per_tempo + _avanzate;
        return b >= q.battute ? q.battute - 1 : b;
    }

    // L'indice in BATTUTA della battuta a schermo, -1 se nessuna.
    [[nodiscard]] constexpr int battuta() const
    {
        int b = battuta_nell_inquadratura();
        return b < 0 ? -1 : inquadratura().prima_battuta + b;
    }

    // Di quanti pixel e' scorso il piano 'k' (0 il piu' lontano) dei 'piani' dell'inquadratura: il
    // primo piano alla velocita' data, gli altri a 3/4, 1/2 e 1/4.
    [[nodiscard]] constexpr int scorrimento(int k, int piani) const
    {
        int quarti = k + 1 + (PIANI_PER_INQUADRATURA - piani);
        return _base[k] + _frame * inquadratura().velocita * quarti / (4 * FRAME_PER_SECONDO);
    }

    // Quanto e' buio (0 niente, FRAME_DISSOLVENZA tutto): solo nei primi frame della prima
    // inquadratura e negli ultimi dell'ultima.
    [[nodiscard]] constexpr int buio() const
    {
        const Inquadratura& q = inquadratura();
        int b = 0;

        if(_inquadratura == 0 && _frame < FRAME_DISSOLVENZA)
        {
            b = FRAME_DISSOLVENZA - _frame;
        }

        if(_inquadratura == _c->inquadrature - 1 && q.frame - _frame < FRAME_DISSOLVENZA)
        {
            int fine = FRAME_DISSOLVENZA - (q.frame - _frame);
            b = fine > b ? fine : b;
        }

        return b;
    }

    // Il lampo del colpo (0 niente, FRAME_LAMPO tutto bianco): parte pieno e si spegne.
    [[nodiscard]] constexpr int lampo() const
    {
        const Inquadratura& q = inquadratura();
        int f = q.lampo ? _frame : _frame - FRAME_COLPO;
        return (q.colpo || q.lampo) && f >= 0 && f < FRAME_LAMPO ? FRAME_LAMPO - f : 0;
    }

    // Se il piano 'k' dei 'piani' si vede: in un "colpo" con piu' piani l'ultimo aspetta il colpo; in un
    // "cade" il penultimo a quel punto e' arrivato a terra e sparisce.
    [[nodiscard]] constexpr bool visibile(int k, int piani) const
    {
        const Inquadratura& q = inquadratura();

        if(! q.colpo || piani < 2)
        {
            return true;
        }

        bool dopo = _frame >= FRAME_COLPO;
        return k == piani - 1 ? dopo : ! (q.cade && k == piani - 2 && dopo);
    }

    // Di quanti pixel a destra del suo posto sta ancora l'ultimo piano che entra: veloce, poi frena.
    [[nodiscard]] constexpr int entrata(int k, int piani) const
    {
        if(! inquadratura().entra || k != piani - 1 || _frame >= FRAME_ENTRA)
        {
            return 0;
        }

        int manca = FRAME_ENTRA - _frame;
        return manca * manca * CORSA_ENTRA / (FRAME_ENTRA * FRAME_ENTRA);
    }

    // Di quanti pixel e' caduto il penultimo piano di un "cade" (accelera).
    [[nodiscard]] constexpr int caduta(int k, int piani) const
    {
        return inquadratura().cade && k == piani - 2 ? _frame * _frame / 16 : 0;
    }

    // A che punto (0..PASSI_SERA) sono i colori verso quelli dell'inquadratura che segue.
    [[nodiscard]] constexpr int sera() const
    {
        const Inquadratura& q = inquadratura();
        int f = _frame - (q.frame - FRAME_SERA);
        return q.sera < 0 || f <= 0 ? 0 : f * PASSI_SERA / FRAME_SERA;
    }

    // La scossa del colpo: di quanti pixel si spostano i piani, a destra e a sinistra, sempre meno.
    [[nodiscard]] constexpr int scossa() const
    {
        int f = _frame - FRAME_COLPO;

        if(! inquadratura().colpo || f < 0 || f >= FRAME_SCOSSA)
        {
            return 0;
        }

        int ampiezza = 3 - f * 3 / FRAME_SCOSSA;
        return (f / 2) % 2 ? -ampiezza : ampiezza;
    }

    // La posa dei fanti (0 o 1) nei piani che hanno il passo.
    [[nodiscard]] constexpr int posa() const
    {
        return (_frame_totale / FRAME_PASSO) % 2;
    }

    [[nodiscard]] constexpr bool finita() const
    {
        return _finita;
    }

    [[nodiscard]] constexpr bool stacco() const
    {
        return _stacco;
    }

    [[nodiscard]] constexpr int frame_totale() const
    {
        return _frame_totale;
    }

private:
    const Cutscene* _c = &CUTSCENE_DATI[0];
    int _base[PIANI_PER_INQUADRATURA] = {};
    int _inquadratura = 0;
    int _frame = 0;
    int _frame_totale = 0;
    int _avanzate = 0;
    bool _finita = false;
    bool _stacco = true;
};

// Le cutscene viste: un bit per cutscene in GameState. Una cutscene gia' vista non riparte da sola.
[[nodiscard]] constexpr bool vista(const GameState& p, int cutscene)
{
    return (p.cutscene_viste[cutscene / 8] >> (cutscene % 8)) & 1;
}

constexpr void segna_vista(GameState& p, int cutscene)
{
    p.cutscene_viste[cutscene / 8] = uint8_t(p.cutscene_viste[cutscene / 8] | (1 << (cutscene % 8)));
}

static_assert(CUTSCENE <= 16, "le cutscene viste stanno in due byte di GameState");

}

#endif
