# Le prestazioni: trovare e togliere gli impuntamenti

Il gioco deve stare a 60 FPS: ogni `bn::core::update()` che arriva tardi e' un frame mostrato due volte. Qui c'e'
come si misura, cosa si e' trovato il 21 dicembre 2026 e le regole che restano.

## Come si misura

`python3 tools/frame_persi.py MODO "copione"` compila la ROM con `-DGUBBIO_FRAME`, la fa girare nel banco e dice
quanti frame si perdono e **di chi e' la colpa**: per ogni schermo saltato il banco prende dallo stack la catena
delle funzioni che stavano lavorando.

    python3 tools/frame_persi.py 13 "caso 2 40000"               # il giocatore scimmia, seme 2
    python3 tools/frame_persi.py 10 "finche Istantanee 200000"   # tutte le cutscene

Righe del log: `FRAME persi N area A` (N schermi saltati), `FRAME pieno P area A` (P% di CPU, oltre l'85).
Non mescolare con `-DGUBBIO_PRESTAZIONI`: le sue righe PREST costano da sole qualche frame.

## Prima e dopo

Impuntamenti / schermi saltati a schermo acceso, stessi copioni e stessi semi:

| percorso | modo | prima | dopo |
|---|---|---|---|
| la storia intera, dialoghi e cutscene | 8 | 444 / 1529 | 0 / 0 |
| tutte le cutscene | 10 | 25 / 37 | 0 / 0 |
| il prologo | 9 | 89 / 283 | 1 / 0 |
| i 7 incontri di battaglia | 5 | 156 / 348 | 7 / 0 (a schermo nero) |
| la folla in 10 aree | 12 | 0 / 0 | 0 / 0 |
| partita vera, scimmia, 11 minuti | 0 | 199 / 944 | 68 / 176 |
| salti d'area e battaglie, scimmia, 11 minuti | 13 | 420 / 1162 | 45 / 85 |
| titolo, slot e menu, scimmia, 11 minuti | 15 | 182 / 1011 | 99 / 212 |

Nella partita intera sulla ROM vera (`tools/partita_intera.py`, righe PERSI) i frame persi camminando scendono da 35 a
2 seguendo la storia e da 182 a 15 visitando tutto; quelli rimasti cadono tutti subito dopo un cambio d'area, a schermo
nero.

Quello che resta e' quasi tutto l'apertura della pausa e il cambio di pagina: da 1 a 3 frame su un'immagine ferma,
una volta sola. La camminata automatica (modo 1) ne perde 45, tutti nel codice della prova (il Navigatore), che nel
gioco non c'e'.

L'audio non salta quando si perde un frame: Butano fa andare avanti il mixer nel V-Blank anche allora.

## Cosa costava

- **I testi, un pixel alla volta.** Ora un glifo si scrive a parole di 8 pixel (`testo::NIBBLE`), con l'unica routine
  in IWRAM del gioco (`scrivi_glifo`, `include/glifo_veloce.h`); i numeri col contorno usano maschere di riga.
- **Testi uguali riscritti.** `VistaTesto::scrivi(id)` non ridisegna se il testo e il colore sono gia' quelli.
- **Riquadri, barre e celle della mappa** riempiti a parole invece che a pixel o a celle.
- **Due lavori pesanti nello stesso frame**: il fondale e il testo del narratore ai tagli delle cutscene, la lista e la
  scheda delle mosse, il riquadro e il testo del promemoria di Select e dei cartelli ai varchi. Ora stanno in frame diversi.
- **La griglia intera letta al volo** per trovare i varchi (promemoria): si usano i centri gia' calcolati.

## Le regole

- Un pannello con del testo, creato mentre si cammina, si costruisce un pezzo per frame quando e' ancora fuori
  schermo (`Esplorazione::_scrivi_promemoria`, `_scrivi_cartello`).
- Per un testo che puo' restare uguale si usa `VistaTesto::scrivi`, non `mostra` piu' `rivela_tutto`.
- Le prove con `impuntamenti` in `tests/mgba/prove.json` (storia, cutscene, battaglie, prologo, `frame_folla`,
  `frame_varchi`) falliscono se torna uno scatto. Il numero si puo' solo abbassare.
