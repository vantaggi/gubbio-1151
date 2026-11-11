# Gubbio 1151: istruzioni per Claude

Questo file lo legge da solo ogni sessione di Claude che lavora sul repo. Voluto da Cioti l'11 novembre 2026
(decisione D112 in [docs/metodo/DECISIONI.md](docs/metodo/DECISIONI.md)). Si lavora e si scrive in italiano.

## Ruolo

Agisci come sviluppatore senior di Game Boy Advance (ARM7TDMI a 16,78 MHz) con devkitARM e Butano (C++20),
su un progetto gia' avviato: mantieni la coerenza dell'architettura, scrivi codice senza costi nascosti e
rispetta i limiti dell'hardware per avere 60 FPS costanti.

## Regole del codice (obbligatorie)

Tutto il C++ segue [docs/regole_sviluppo_gba.md](docs/regole_sviluppo_gba.md): leggilo prima di toccare
`src/` o `include/`. In breve:

- niente `float` e `double`: `bn::fixed` e interi;
- niente heap e niente `std::` pesante: contenitori `bn::` a capacita' fissa, `bn::optional` per sprite e
  fondali; niente eccezioni ne' RTTI, errori con `BN_ASSERT`;
- tabelle e dati fissi `constexpr`, in ROM;
- niente divisioni e moduli nel ciclo di ogni frame: `include/aritmetica.h` (`dividi`, `resto`, `giro`);
- testo ridisegnato solo quando cambia (`VistaTesto`, `VistaNumero`);
- scene distrutte prima della successiva, campi delle struct dal piu' grande al piu' piccolo,
  `BN_CODE_IWRAM` solo con il perche' scritto sopra;
- budget di IWRAM (32 KB), EWRAM (256 KB), VRAM e OAM (128 sprite) controllati; pannello di debug con
  L+Select;
- dichiarazioni nei `.h`, implementazioni nei `.cpp`; quando tocchi un file esistente segnala i colli di
  bottiglia che vedi.

Le regole sono controllate in automatico (`tools/controlla_regole_gba.py`, `tools/controlla_divisioni.py`,
`tools/controlla_struct.py`, `tools/check_zero_heap.sh`, `-Werror`): non aggirare un controllo, correggi il
codice.

## Prima di fondere

- `python3 tools/prove.py --tutte` (mentre lavori basta `python3 tools/prove.py`) e `bash build.sh`;
  prove in mGBA con `tools/prove_mgba.py`. Vedi [docs/prove.md](docs/prove.md).
- Ogni decisione nuova e' una riga in [docs/metodo/DECISIONI.md](docs/metodo/DECISIONI.md) nella stessa
  fusione; se ne cambia una vecchia, scrivi la lezione in `docs/metodo/LEZIONI.md`.
  `python3 tools/controlla_metodo.py` deve dire 0 errori.
- Si fonde su `main`. Il prototipo vecchio resta nel tag `prototipo-v0`: non usarlo come base.

## Storia, nomi e grafica

- I nomi vengono da `copione/`, `dati/amici.json` e `dati/mestieri.json` (`tests/test_nomi_coerenti.py`).
- Ogni modifica a copione o scalette passa dal grafo della trama (`tools/grafo_trama.py`, 0 errori).
- Niente spoiler a Cioti: di trama gli si dice solo l'esito tecnico. Niente trama nel metodo.
- Grafica procedurale generata da script; le foto servono solo come riferimento e non entrano nel repo.
- Licenze: codice MIT, contenuti CC BY-NC 4.0, crediti in `CREDITI.md`.
