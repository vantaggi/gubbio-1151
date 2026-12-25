# Registro delle decisioni

Tutte le scelte che hanno indirizzato Gubbio 1151, in ordine di ambito e poi di data. È la memoria che
serve al prossimo gioco: che cosa si è deciso, chi l'ha deciso, se vale per qualunque gioco della serie
(**G**) o solo per Gubbio (**S**), e se è ancora valida.

- **Chi**: «Cioti» = deciso da lui; «Claude» = deciso da Claude su delega (Cioti giudica giocando);
  «Claude, ok Cioti» = proposto da Claude e approvato.
- **Stato**: `valida`, `in corso`, `da rivedere`, oppure `superata da Dnnn`. Una decisione superata è un
  rifacimento: ha sempre una lezione in [LEZIONI.md](LEZIONI.md) che la cita (lo controlla
  `tests/test_metodo.py`).
- Le decisioni **di trama** non stanno qui, per non rovinare la storia a chi gioca: qui c'è solo il
  *metodo* con cui la storia si fa. Il contenuto sta nel copione e nei documenti della storia.
- Si aggiunge una riga a ogni decisione nuova, nella stessa fusione che la applica. Il modello è in
  [modelli/DECISIONE.md](modelli/DECISIONE.md).

## 1. Fondamenta del progetto

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D001 | 2026-11-01 | Progetto | Ripartire da zero: il prototipo resta solo come riferimento (tag `prototipo-v0`); si portano avanti idee, test e strumenti, non gli asset | Cioti | G | valida |
| D002 | 2026-11-01 | Rilascio | Rilascio = ROM gratuita su itch.io; niente vendita né cartuccia | Cioti | G | valida |
| D003 | 2026-11-04 | Rilascio | Progetto amatoriale: prima prova offline con gli amici, si pubblica (e si scrive a Comune e Basilica) solo se piace a loro | Cioti | G | valida |
| D004 | 2026-11-01 | Asset | Grafica procedurale generata da script; foto solo come riferimento (misure, ritmo, colori medi), nessun pixel fotografico nel gioco o nel repo; ogni fonte tracciata con autore e licenza | Cioti | G | valida |
| D005 | 2026-11-01 | Repo | Stesso repo, ramo orfano `ripartenza` per la nuova storia; `main` sostituito solo dopo che Cioti vede la ROM | Cioti | G | superata da D006 |
| D006 | 2026-11-06 | Repo | `main` = il gioco nuovo (ex `ripartenza`); il prototipo resta nel tag `prototipo-v0` e nel ramo `main-vecchio`. Per i giochi futuri si sviluppa su `main` dal primo giorno | Cioti | G | valida |
| D007 | 2026-11-01 | Licenze | Codice MIT; grafica, testi, storia e musica CC BY-NC 4.0; fonti solo CC0, pubblico dominio o CC BY; registro dei crediti versionato con test | Cioti | G | valida |
| D008 | 2026-11-01 | Ambito | v1 = «Atto I e Bottaccione», 2-3 ore, 14 aree, livelli 1-8; fuori dalla v1 combo, equipaggiamento, assedio a ondate, mappa regionale, post-game | Cioti | S | valida |
| D009 | 2026-11-01 | Lingua | Si lavora e si scrive in italiano (gioco, documenti, commit) | Cioti | G | valida |
| D010 | 2026-11-01 | Ruoli | Cioti non è sceneggiatore né game designer: trama e design li decide Claude dopo ricerca online con fonti; Cioti prova il gioco e giudica se è divertente | Cioti | G | valida |
| D011 | 2026-11-01 | Mondo | La città vera è una guida, non un vincolo: sono ammesse scelte di stile non fedeli quando servono al gioco | Cioti | G | valida |
| D012 | 2026-11-01 | Mondo | Ci sono tutti gli edifici, anche quelli posteriori al 1151 (anacronismi accettati) | Cioti | S | valida |

## 2. Toolchain, build e prove

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D020 | 2026-11-01 | Toolchain | Butano 21.9.0 come submodule; devkitARM nell'immagine Docker bloccata per digest in `toolchain.lock`; `build.sh` si ferma se le versioni non coincidono | Claude, ok Cioti | G | valida |
| D021 | 2026-11-01 | Toolchain | La ROM ufficiale è quella della CI (stesso SHA run dopo run); la build sul PC Windows serve solo per provare | Claude, ok Cioti | G | valida |
| D022 | 2026-11-01 | Toolchain | Il cloud legge e pianifica, compilare e provare si fa solo sul PC di Cioti con Remote Control | Claude | G | superata da D023 |
| D023 | 2026-11-04 | Toolchain | La ROM si compila anche in cloud (Docker con `mirror.gcr.io/devkitpro/devkitarm`, stesso digest) e si provano scene e battaglie con libmgba senza schermo (`tools/banco.sh`); il PC serve solo alla prova di Cioti | Claude | G | valida |
| D024 | 2026-11-02 | Prove | Sul PC di Cioti mai tasti simulati verso le finestre: le prove automatiche usano flag di compilazione (`GUBBIO_AVVIO`) | Claude | G | valida |
| D025 | 2026-11-01 | Prove | Ogni test ha la sua prova negativa (si rimette il difetto e il test deve fallire); mai `skip`: `tools/check_no_skip.py` | Cioti | G | valida |
| D026 | 2026-11-01 | Prove | Regola 0: log e anteprime non sostituiscono il giocare; le prove leggono le tabelle in modo esaustivo invece di campionare | Cioti | G | valida |
| D027 | 2026-11-04 | Prove | Giro corto `tools/prove.py` (solo i test toccati, in parallelo) e `--tutte` prima di fondere (55 s invece di 7 min); prove in mGBA con `tools/prove_mgba.py` | Cioti | G | valida |
| D028 | 2026-11-05 | Codice | `-Werror` (zero avvisi), gate EWRAM 16 KB, grafo dei moduli generato e controllato (`docs/architettura/`) | Claude | G | valida |
| D029 | 2026-11-05 | Codice | Regole di sviluppo GBA (`docs/regole_sviluppo_gba.md`): niente float, niente `std::` e heap, tabelle `constexpr`, niente divisioni nel ciclo di ogni frame; controlli automatici in test, build e CI; pannello di debug L+Select | Cioti | G | valida |
| D030 | 2026-11-05 | Codice | Budget hardware dichiarati e misurati: 128 strati di ordinamento degli sprite, palette degli sprite liberate prima di battaglie e cutscene, picchi nelle prove mGBA | Claude | G | valida |
| D031 | 2026-11-05 | Prove | Nella cartella `rom/` resta solo la ROM dell'ultima fusione; le vecchie si cancellano | Cioti | G | valida |
| D032 | 2026-11-06 | Prove | Caccia ai crash soprattutto con prove automatiche in cloud: ogni assert finisce nel log con la foto della schermata, `-DGUBBIO_LIMITI` misura ogni risorsa a tetto fisso e la prova fallisce sopra il 90%, il giocatore scimmia (tasti a caso con seme) gioca gioco vero, titolo con slot e salti per tutti i varchi con battaglie; una prova della rete con un assert voluto (`docs/caccia_ai_crash.md`); a Cioti una sessione breve e mirata | Claude, ok Cioti | G | valida |
| D117 | 2026-12-21 | Prestazioni | Gli impuntamenti si contano in automatico: le prove con `impuntamenti` (`-DGUBBIO_FRAME`) falliscono se torna un frame perso nella storia, nelle cutscene, nelle battaglie, nel prologo, nella folla o ai varchi; colpevoli con `tools/frame_persi.py`, regole in `docs/prestazioni.md`. In IWRAM solo la routine che disegna le lettere | Claude | G | valida |

## 3. Stile grafico

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D040 | 2026-11-01 | Stile | Lo stile si blocca PRIMA di produrre qualunque asset: fase FS con 12 scelte, una alla volta, ciascuna preceduta da ricerca con fonti e mostrata con tavole 240x160 generate | Cioti | G | valida |
| D041 | 2026-11-01 | Stile | Direzione artistica: naturalistico luminoso di giorno, cupo per la notte e il Bottaccione (cambio di palette); carattere «vetrata» solo in interfaccia e titolo | Cioti | S | valida |
| D042 | 2026-11-01 | Stile | Vista ibrida alla Pokémon: tetto visto dall'alto + facciata bassa sotto | Cioti | G | valida |
| D043 | 2026-11-01 | Stile | Palette propria di circa 42 colori in 9 rampe con spostamento di tinta, generata da parametri; la notte è la stessa palette trasformata | Cioti | G+S | valida |
| D044 | 2026-11-01 | Stile | Luce fissa dall'alto a sinistra, ombre in basso a destra, niente «pillow shading» | Cioti | G | valida |
| D045 | 2026-11-01 | Stile | Contorni alla LPC: quasi nero su figure e oggetti, tono scuro del materiale su edifici e alberi | Cioti | G | valida |
| D046 | 2026-11-01 | Stile | Personaggio 16x24 in sprite 16x32 (circa 2,5 teste); «regola del piano terra» per le altezze degli edifici | Cioti | G | valida |
| D047 | 2026-11-01 | Stile | Font proprio proporzionale 5x7 in file dati, con test dei glifi contro tutti i testi | Cioti | G | valida |
| D048 | 2026-11-01 | Stile | Interfaccia a vetrata (piombi, tessere, cornici 9-slice), dialogo in basso di 3 righe col cartiglio del nome | Cioti | S | valida |
| D049 | 2026-11-01 | Stile | Ritratti 32x32 a strati da parametri, 3 espressioni, solo per i personaggi della storia | Cioti | G | valida |
| D050 | 2026-11-01 | Stile | Animazione: camminata a 6 fotogrammi, attacco a 5 pose, sinistra = specchio hardware della destra | Cioti | G | valida |
| D051 | 2026-11-01 | Stile | Titolo in capitali lombarde oro col sottotitolo nel cartiglio | Cioti | S | valida |
| D052 | 2026-11-01 | Stile | La Guida di stile diventa dati (`stile/dati/*.json` → `include/stile/*.h` constexpr) con test di conformità; nessuno aggiunge colori | Claude | G | valida |
| D053 | 2026-11-01 | Stile | La Guida dice quali colori, luce e misure usare, ma non come si dipinge pezzo per pezzo: ogni thread dipinge col suo metodo | Claude | G | superata da D054 |
| D054 | 2026-11-04 | Stile | Standard grafico con regole siglate (C, L, P, M, F, A, I, O, W), quelle misurabili con test; un custode visivo approva ogni grafica nuova prima della fusione | Cioti | G | valida |
| D055 | 2026-11-04 | Stile | Ogni ambito grafico passa da un loop di almeno 10 giri di controllo e miglioramento, con tavole prima/dopo (sagome, edifici, interni, cutscene, menù, titolo, mappa) | Cioti | G | valida |
| D056 | 2026-11-04 | Stile | Porte leggibili: il nero aperto è riservato alle porte vere; ogni ingresso ha luce, soglia e insegna | Claude | G | valida |
| D057 | 2026-11-05 | Stile | Fedeltà col metodo dei professionisti: comprimere le distanze e non i segni, 3 segni per edificio, prima la silhouette, direzioni vere fra i luoghi | Cioti | G | valida |
| D058 | 2026-11-04 | Stile | Sagome e animazioni di battaglia rifatte con un generatore a parti; protagonisti presenti nelle cutscene | Cioti | G | valida |
| D059 | 2026-11-05 | Stile | Una figura, una forma: il controluce di una presentazione si ricava dalla figura a colori che segue, e ogni oggetto in primo piano si controlla perché non somigli a un simbolo d'interfaccia (bersagli, frecce, cursori) | Claude | G | valida |
| D131 | 2026-12-23 | Stile | I personaggi in città si riconoscono da fermi, di spalle e senza leggere il nome: teste disegnate a mano per ogni vista, pelle negli stessi toni dei protagonisti, il blu del guado nella palette unica della folla, un costume proprio per ogni amico, un solo oggetto in mano leggibile e intero nelle 16 colonne | Claude | G | valida |
| D132 | 2026-12-23 | Stile | Di notte le figure sulla mappa prendono la rampa di notte con un terzo di quella di giorno (`colore_figura_notte` in `stile/stile.py`): con la sola rampa di notte bianchi e visi diventavano blu e gli animali bruni sparivano nel selciato; fondali e cutscene restano come prima | Claude | G | valida |
| D133 | 2026-12-23 | Stile | Gli oggetti dei mestieri si disegnano a mano pixel per pixel (`_disegno` in `tools/figure_popolo.py`), mai del color sabbia del selciato nelle parti sottili e senza coprire il viso di profilo; ogni giro di correzioni si prova alla cieca con un revisore nuovo. Chi non ha un attrezzo che dica il mestiere resta senza: basta che sia chiaro e diverso dagli altri | Claude | G | valida |

## 4. Mondo e mappa

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D060 | 2026-11-01 | Mondo | Orientamento ruotato: in alto l'ovest, così le facciate principali (che guardano a est) si vedono di fronte | Cioti | S | superata da D061 |
| D061 | 2026-11-04 | Mondo | Nord in alto per città e mappa del menù, così si capisce il giro della città; tutte le facciate si disegnano verso il basso, il lato vero resta nei dati | Cioti | G | valida |
| D062 | 2026-11-01 | Mondo | Il contratto del mondo del prototipo (14 aree ad anello) vale così com'è | Cioti | S | superata da D063 |
| D063 | 2026-11-02 | Mondo | Il grafo delle aree si ricava dalla rete stradale vera (OpenStreetMap), con misure in pianta da OSM, 1 cella = 1,5 m e quote esagerate di 1,6 volte | Cioti | G | valida |
| D064 | 2026-11-02 | Mondo | Punto fermo della città approvata nel tag `citta-v1`; le correzioni arrivano come dati e passano dai generatori e dai test, mai griglie a mano | Cioti | G | valida |
| D065 | 2026-11-02 | Mondo | Aree grandi fino a 128 tile con le big map di Butano; nessuna piazza compressa | Claude | G | valida |
| D066 | 2026-11-04 | Mondo | Edifici esplorabili: 6 interni nella v1, le chiese di città restano chiuse | Claude, ok Cioti | S | valida |
| D067 | 2026-11-01 | Simboli | Simboli: si usano stemmi e colori storici; esclusi Ceri e divise moderne dei ceraioli (eccezione: i ceri dentro la Basilica); stemma del 1151 senza aggiunte successive | Cioti | S | valida |

## 5. Storia, testi e nomi (solo il metodo)

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D070 | 2026-11-01 | Storia | Copione scritto direttamente in scene, dalla scaletta del GDD, e messo subito nel motore | Claude | G | superata da D071 |
| D071 | 2026-11-03 | Storia | Prima un prompt strutturato (tema, fronti, archi, segreti, dilemmi, prove di qualità), poi una Bibbia della storia approvata da Cioti, solo dopo il copione | Cioti | G | valida |
| D072 | 2026-11-03 | Storia | Ogni copione, scaletta o cutscene passa da un grafo che cerca buchi e vicoli ciechi (`tools/grafo_trama.py`, 0 errori per fondere) | Cioti | G | valida |
| D073 | 2026-11-01 | Testi | Il copione in Markdown è l'unica sorgente dei testi: `genera_storia.py` → `genera_testi.py` → include, con a capo misurato in pixel | Claude | G | valida |
| D074 | 2026-11-03 | Persone | Amici di Cioti come NPC con nomi di gioco riconoscibili solo a chi sa; regola di rispetto (nessuno traditore, vigliacco o zimbello, nessuno muore in scena) | Cioti | G | valida |
| D075 | 2026-11-04 | Nomi | Luoghi con «San/Sant'»; i protagonisti santi senza «San» durante la storia; controllo automatico | Cioti | S | valida |
| D076 | 2026-11-04 | Nomi | Una sola fonte dei nomi (copione e `dati/` del repo); ogni copia fuori dal repo si rigenera; test dei nomi coerenti anche su docs e dati | Claude | G | valida |
| D077 | 2026-11-04 | Persone | Niente spoiler di trama a Cioti: a lui solo l'esito tecnico; la trama la validano i thread col grafo | Cioti | G | valida |
| D078 | 2026-11-04 | NPC | Molti NPC di contorno, anche con una sola battuta, per i mestieri della città | Cioti | G | valida |
| D079 | 2026-11-04 | NPC | NPC di contorno senza nome a schermo e con battute evocative | Claude | G | superata da D080 |
| D080 | 2026-11-05 | NPC | Ogni NPC ha il nome nel cartiglio; battute concrete (cosa fa, vede, teme), niente aforismi né riferimenti che il giocatore non può conoscere | Cioti | G | valida |
| D081 | 2026-11-04 | Testi | Revisione dei testi con test di redazione (tipografia, anacronismi lessicali, nomi all'italiana, convenzioni sugli oggetti) | Cioti | G | valida |
| D082 | 2026-11-04 | Scene | Disposizione fissa del trio in ogni scena: Ubaldo al centro, Giorgio a destra, Antonio a sinistra | Cioti | S | valida |
| D083 | 2026-11-05 | Tono | Il siparietto comico fra i tre protagonisti è un punto di forza da mantenere | Cioti | S | valida |
| D113 | 2026-12-21 | Storia | Le battute scritte dopo una battaglia si dicono solo a battaglia vinta, e il giocatore resta dov'è avvenuto lo scontro; una scena che combatte dopo l'ultima battuta non compila | Claude | G | valida |
| D114 | 2026-12-21 | Storia | Ogni promessa di una battuta (un oggetto, un'abilità, un comando, un nome mai spiegato) si controlla contro il gioco leggendo i testi nell'ordine di chi gioca per la prima volta | Claude | G | valida |

## 6. Cutscene, musica, sistemi di gioco

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D090 | 2026-11-02 | Cutscene | Cutscene cinematografiche a dati (copioni di regia): bande nere = si guarda, senza bande = si gioca; carrellata lenta; Start salta; al massimo 90 s | Cioti | G | valida |
| D091 | 2026-11-03 | Musica | Musica e effetti generati da script (`musica/*.brano` → XM e WAV), strumenti sintetizzati d'epoca, brani della tradizione cittadina; niente brani d'autore non verificato | Claude, ok Cioti | G+S | valida |
| D092 | 2026-11-02 | Battaglia | Battaglia come macchina a stati a eventi con un gemello in Python (mirror) che deve dare gli stessi risultati; bilanciamento col pilota automatico | Claude | G | valida |
| D093 | 2026-11-05 | Battaglia | Nessun altro nemico visibile nella v1, livelli tarati senza grind | Claude | S | valida |
| D094 | 2026-11-02 | Battaglia | Schermata di scelta delle mosse ridotta a un elenco di nomi | Claude | G | superata da D095 |
| D095 | 2026-11-05 | Battaglia | Schermata delle mosse con scheda (effetto, danno, costo) e anteprima sul bersaglio, sul modello dei giochi del genere | Claude | G | valida |
| D096 | 2026-11-04 | Menù | Pausa a 6 voci (Diario, Mappa, Bisaccia, Compagni, Salva, Opzioni), mappa con segnalini, promemoria dell'obiettivo, negozio, «libro» della città com'è oggi | Claude, ok Cioti | G | valida |
| D097 | 2026-11-01 | Salvataggio | Due slot con CRC e versione del formato; una versione vecchia si rifiuta pulita | Claude | G | valida |
| D118 | 2026-12-21 | Cutscene | Stacchi senza fotogrammi neri; i colpi mostrano prima com'era e poi il danno, le figure entrano in quadro, le inquadrature dello stesso luogo sono una carrellata sola coi colori che passano dal giorno alla notte (effetti dei copioni di regia) | Claude | G | valida |
| D119 | 2026-12-21 | Battaglia | L'animazione dice la verità sulle regole: l'attacco fisico di chi usa il fuoco è una bastonata, le fiamme si vedono solo nella mossa di fuoco; chi attacca resta intero nello schermo con l'ombra sotto i piedi | Claude | G | valida |
| D120 | 2026-12-21 | Mondo | Chi esce da un edificio si ritrova davanti alla sua porta, a 6-10 caselle: il generatore rifiuta un arrivo più lontano (Palazzo dei Consoli e basilica erano a 17 e 23) | Claude | G | valida |
| D121 | 2026-12-23 | Cutscene | I protagonisti in grande si disegnano per la scena (`tools/figure_grandi.py`), coi tratti dei ritratti del dialogo e gli emblemi della battaglia: mai lo sprite di battaglia ingrandito, mai un braccio o un'asta davanti al viso; anche una sagoma in controluce viene dalla figura vera | Claude | G | valida |
| D122 | 2026-12-23 | Cutscene | Il tremolio della notte (colore 15 alternato col 14) non si applica ai piani col passo, dove il 14 è delle gambe o del legno; chi usa il 15 di notte mette nel 14 un tono vicino | Claude | G | valida |
| D123 | 2026-12-23 | Battaglia | Barre, suoni e scritte cambiano nell'istante dell'impatto; la parata e lo scudo rotto stanno dentro il colpo che li provoca; il danno si scrive di lato al bersaglio, nella sua fila; chi è più vicino a chi guarda passa davanti | Claude | G | valida |
| D124 | 2026-12-23 | Battaglia | Ogni figura ha 9 pose, tutte chiuse nel riquadro, con la luce da sinistra anche per chi è specchiato; ogni arma ha il suo effetto (stoccata, fendente, mazzata, raggio, dardo, palla di fuoco) che scoppia dove arriva il ferro. Corsa 14 vblank e ritorno 12, con partenza e frenata morbide | Claude | G | valida |
| D125 | 2026-12-23 | Menu | I riquadri si compongono in memoria e arrivano a schermo al vblank insieme agli sprite, e la pausa ne usa uno solo per tutte le pagine: niente lampi cambiando pagina o chi parla. Al massimo due insieme | Claude | G | valida |
| D126 | 2026-12-23 | Menu | Gli aiuti dei tasti e le voci non scelte sono in grigio leggibile (almeno 4,5:1); si mostrano solo i tasti che in quel momento funzionano; una battuta finita lo dice con la freccia ▼ | Claude | G | valida |
| D127 | 2026-12-23 | Grafica | I quattro ritratti hanno viso a tre toni, naso e vesti ombreggiate, e le tre espressioni si distinguono a grandezza naturale; identità, misure e strati restano quelli di D049 | Claude | G | valida |
| D128 | 2026-12-23 | Battaglia | La parte vuota delle barre è legno scuro (3:1 contro il rosso dei PV) e il fondale ha il bordo capovolto sopra e sotto, perché la scossa non scopra una riga vuota | Claude | G | valida |
| D130 | 2026-12-23 | Mondo | Una freccia d'oro accanto al protagonista indica sempre, camminando, da che parte va la storia (segnavia, `include/segnavia.h`): segue la strada a piedi svolta per svolta, fino al varco o al posto dove la storia riparte, senza scrivere niente. Select resta per rileggere l'obiettivo | Cioti | G | superata da D135 |
| D134 | 2026-12-23 | Mappa | Ogni superficie dice se ci si cammina: sotto le porte della città continua il suolo della strada, facciate più chiare della strada, gradini di traverso a chi passa, prati chiusi con la siepe su tutti i lati, sentieri di ghiaia nei prati aperti, portoni finti coi battenti chiusi e ingressi veri con la luce; le uscite dall'area in ombra dietro un cordolo chiaro, due fiaccole a ogni porta della città, i festoni agli imbocchi dei vicoli, l'oro solo dove si entra, le aiuole coltivate a file. Si controlla con un quiz alla cieca su chi non conosce la mappa | Claude | G | valida |
| D135 | 2026-12-24 | Mondo | La freccia della storia (segnavia, `include/segnavia.h`) si vede solo quando serve: 3 secondi entrando in un'area o a un obiettivo nuovo, quando ci si ferma per poco più di un secondo, e con Select; poi sparisce. Segue la strada a piedi svolta per svolta e non scrive niente | Cioti | G | valida |

## 7. Modo di lavorare

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D100 | 2026-11-01 | Processo | Claude può fondere da solo: finché non c'è una fase stabile i rami sono di sviluppo | Cioti | G | valida |
| D101 | 2026-11-02 | Processo | Niente attesa della CI a ogni fusione: si fonde dopo le prove locali, la CI si guarda ogni 3-4 fusioni | Cioti | G | valida |
| D102 | 2026-11-01 | Processo | Ogni scelta di Cioti si prepara con un'opzione consigliata e il perché, una alla volta | Cioti | G | valida |
| D103 | 2026-11-03 | Processo | Le scelte ragionevoli o in linea con le decisioni già prese le prende Claude da solo; si chiede solo per scelte nuove o di gusto | Cioti | G | valida |
| D104 | 2026-11-03 | Processo | Gli spunti di Cioti sono suggerimenti: se il lavoro fatto è buono si tiene | Cioti | G | valida |
| D105 | 2026-11-03 | Processo | Il coordinatore tiene allineati i thread: ogni decisione o prodotto rilevante va girato ai thread interessati | Cioti | G | valida |
| D106 | 2026-11-03 | Piano | Piano come grafo dei pezzi con dipendenze e risorse esclusive (`produzione.yaml` + `piano.py`) per sapere cosa si può fare in parallelo | Cioti | G | valida |
| D107 | 2026-11-04 | Processo | I thread lavorano insieme: custode visivo (standard grafico) e custode di trama e nomi (grafo a 0 errori) approvano prima di ogni fusione | Cioti | G | valida |
| D108 | 2026-11-06 | Metodo | Metodo di lavoro per la serie (`docs/metodo/`): registro delle decisioni, lezioni imparate e percorso da zero, aggiornati a ogni decisione o rifacimento e controllati da un test | Cioti | G | valida |
| D112 | 2026-11-11 | Processo | `CLAUDE.md` nella radice del repo: ogni sessione di Claude parte leggendo il ruolo, le regole GBA, le prove prima di fondere e le regole del progetto, con rimando ai documenti completi | Cioti | G | valida |
| D115 | 2026-12-21 | Codice | I comandi di sviluppo (pannello L+Select, L/R/Select tenuti all'accensione) solo nelle ROM di prova e con `-DGUBBIO_SVILUPPO`: nella ROM per chi gioca non ci sono. Precisa D029, che resta valida | Claude | G | valida |
| D116 | 2026-12-21 | Prove | Prima di dare una ROM a qualcuno la si finisce davvero: `tools/partita_intera.py` gioca la ROM vera coi soli tasti, con scelte diverse, spegnendo e riprendendo a ogni scena, e per orientarsi usa solo gli aiuti del gioco | Claude | G | valida |
| D153 | 2026-12-25 | Prove | Le partite automatiche girano anche sulla ROM col secondo atto (`tools/partita_intera.py --atto2`), da nuova partita e dai salvataggi veri della versione 1: una zona o una scena nuova si dà per buona solo se ci arrivano tutte | Claude | G | valida |

## 8. Rilascio

| ID | Data | Ambito | Decisione | Chi | Tipo | Stato |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| D110 | 2026-11-04 | Rilascio | Materiale pronto ma rilascio in pausa: checklist con persone vere, beni culturali (artt. 107-108), dichiarazione IA, «No payments», crediti | Cioti | G | valida |
| D111 | 2026-11-01 | Rilascio | Prima del rilascio verificare la norma sui beni culturali per l'uso non commerciale delle immagini dei monumenti | Claude | G | da rivedere |
| D136 | 2026-12-24 | Rilascio | Firma all'accensione (marchio Mad Town Games, «presenta», un gioco di Cioti) e crediti a pagine in fondo alla cronaca (`src/crediti.cpp`, nomi in `testi/crediti.testi`, marchio in `graphics/stemma_mad_town.bmp`: usa i suoi colori e non le rampe della Guida) | Cioti | G | valida |
| D137 | 2026-12-24 | Rilascio | Gli amici scaricano il gioco da una pagina (`pagina/`) col link e i passi per telefono e computer: mandato nel gruppo, il file `.gba` non si apre da solo. Niente trama nella pagina | Cioti | S | valida |
| D138 | 2026-12-24 | Rilascio | Finiti i titoli di coda gli abitanti passano a una quarta fase, MATTINO: città di giorno, una battuta a testa e nessuna domanda che si ripete. La fase si ricava dalle bandiere, quindi vale anche per i salvataggi già finiti | Claude | S | valida |
| D139 | 2026-12-24 | Rilascio | Numero di versione sul titolo del gioco e sulla pagina, uguali per prova: dopo l'invio agli amici cambia a ogni ROM nuova, con stesso link, stesso nome di file e salvataggi compatibili (la prima ROM mandata, senza numero, è la 1.0) | Claude | G | valida |
| D140 | 2026-12-24 | Rilascio | Finito l'atto, tornati in città, il gioco invita a salvare e apre la pagina Salva: lo slot lo sceglie il giocatore, mai un salvataggio automatico che potrebbe coprire un'altra partita | Claude | S | valida |
| D152 | 2026-12-25 | Rilascio | Il secondo atto cresce su `main` ma si gioca solo compilando con `-DGUBBIO_ATTO_II`: senza il flag la storia finisce dove finisce la versione 1. Le ROM di prova hanno un nome diverso da quello della pagina e vanno solo a Cioti | Claude | G | superata da D174 |
| D154 | 2026-12-25 | Rilascio | Le correzioni della versione 1 partono dal commit della ROM pubblicata (1.3 = `caa931e`), si provano e si pubblicano da lì e poi si riportano su `main`: su `main` ci sono già salvataggio e battaglia della versione definitiva | Claude | G | valida |
| D141 | 2026-12-24 | Fondazioni | Le cutscene hanno un ordine scritto (`ORDINE` in `tools/genera_regia.py`), non quello dei nomi dei file: il salvataggio le ricorda per indice, quindi le nuove vanno solo in coda | Claude | G | valida |
| D142 | 2026-12-24 | Fondazioni | Indice dei glifi a 32 bit in `include/testi.h`: con un atto solo erano già 55056 su 65535. Righe e testi restano a 16 bit, con errore del generatore se non bastano | Claude | G | valida |
| D143 | 2026-12-24 | Salvataggio | Una partita che la ROM non sa leggere si protegge: conferma prima di sovrascrivere ogni slot non vuoto, avviso nel titolo, contatore che continua e scrittura sulla banca più vecchia. Un formato nuovo lascia magic, contatore, versione e CRC dove sono | Claude | G | valida |
| D144 | 2026-12-24 | Fondazioni | Se un incontro sta sulla mappa lo dice la tabella (`scontro_dell_incontro`), non il numero dell'incontro: i nuovi arrivano in coda in mezzo a quelli senza nemico sulla mappa | Claude | G | valida |
| D145 | 2026-12-24 | Fondazioni | La notte è un elenco di intervalli da una tappa della storia a un'altra (`storia::NOTTE`), separata dalla fase degli abitanti, che possono arrivare a 8 | Claude | G | valida |
| D146 | 2026-12-24 | Storia | Nel copione «Se `A` e non `B`:» fino a tre bandiere, e menu dentro un blocco con la guardia del blocco; un menu saltato azzera la voce scelta; una guardia che il lettore non capisce è un errore, prima valeva la prima bandiera sola | Claude | G+S | valida |
| D147 | 2026-12-24 | Fondazioni | La fine del gioco (`storia::FINE_DEL_GIOCO`: niente più obiettivi né freccia) è separata dalla fine dell'Atto I (titoli, mattino in città): oggi sono la stessa bandiera, con l'atto dopo si sposta solo la prima | Claude | S | valida |
| D148 | 2026-12-24 | Salvataggio | Formato 5: stessi 80 byte, con 64 scene, 48 aree e 32 cutscene; le partite della versione 1 si aggiornano. Il primo salvataggio riscrive tutte e due le banche dello slot, così una ROM vecchia non offre la partita vecchia come ultima, e ne tiene una copia a parte nella SRAM | Claude | G | valida |
| D149 | 2026-12-25 | Battaglia | Scontri a ondate: caduti tutti i nemici ne entrano altri, i Santi tengono PV e Fervore, il limite di 40 round vale per ondata, esperienza e denari sommano tutte le ondate. Le firme degli scontri di prima non cambiano; uno scontro finto a tre ondate, fuori dal gioco, le prova | Claude | G | valida |
| D150 | 2026-12-25 | Bilanciamento | I livelli arrivano a 12 (soglie 1290, 1710, 2220, 2830; crescita fino al 216%), provvisori finché non ci sono gli scontri che li danno; nell'Atto I si arriva al 7 come prima | Claude | G | valida |
| D151 | 2026-12-25 | Bilanciamento | Fervore rifatto per la versione definitiva: barra di 150 uguale per tutti e fissa a ogni livello, si parte a metà, +15 a ogni round, Muro della Fede a 15, mossa finale al 450% e mai respinta; Corrado ritarato. Due aiuti in battaglia spiegano la barra e la mossa finale, una volta per partita | Cioti (rivedere il Fervore qui e non nella versione 1), Claude (i numeri) | G+S | valida |
| D155 | 2026-12-25 | Salvataggio | Le ROM di assaggio (`-DGUBBIO_INIZIO_ATTO_II`) mettono nello slot 1, se la SRAM è vuota, una partita con l'Atto I finito: l'emulatore cerca il salvataggio col nome della ROM, e quello della versione 1 ha un altro nome | Claude | G | valida |
| D156 | 2026-12-25 | Fondazioni | L'incontro e la cinematica di una scena si scelgono dalle bandiere (`incontro_della_scena_ora`, `regia_della_scena`): una scena sola con due versioni, invece di due scene quasi uguali che il salvataggio dovrebbe ricordare separate | Claude | G | valida |
| D157 | 2026-12-25 | Mappa | La freccia della storia tace mentre la partita aspetta una risposta che deve trovare chi gioca: un segnavia lì darebbe la soluzione. Il pilota automatico lo sa e non lo segna come errore, solo in quel caso | Claude | G | valida |
| D158 | 2026-12-25 | Interni | Le varianti di una stanza (prima e dopo un fatto) hanno le stesse celle piene: dove un oggetto sparisce resta qualcosa al suo posto. Così la griglia dei passi è una e nessuno si trova dentro un ostacolo | Claude | G | valida |
| D159 | 2026-12-25 | Bilanciamento | Un capo che torna ha difese nuove (Scudo Alto) e il suo script: non un indebolimento portato dal primo scontro, che col secondo atto lontano dal primo nessuno ricorderebbe | Claude | G | valida |
| D160 | 2026-12-25 | Fondazioni | Il gioco intero sta dietro un flag suo (`-DGUBBIO_ATTO_III`), che comprende quello del secondo atto: la versione degli amici non cambia di un byte nel comportamento finché non si decide di pubblicare. I titoli di coda stanno alla fine dell'ultimo atto compilato | Claude | G | superata da D174 |
| D161 | 2026-12-25 | Mappa | Nei luoghi dove si arriva solo con la storia il varco c'è da una parte sola (`solo_ritorno` in mondo/grafo.json) e resta chiuso finché il fatto non è compiuto: chi gioca non può restare fuori da un posto dove non saprebbe tornare. I controlli lo ammettono solo per gli archi segnati | Claude | G | valida |
| D162 | 2026-12-25 | Bilanciamento | Ogni scontro grande dell'ultimo atto porta una regola sola e nuova, detta a parole nel pannello quando succede; l'ultimo premia quello che si è imparato (le tre mosse finali insieme) invece di alzare solo i numeri | Claude | G | valida |
| D163 | 2026-12-25 | Cutscene | Il finale ha quattro versioni della stessa cinematica, scelte dalle bandiere di due scelte: non sedici. Le altre scelte si vedono nelle battute dei cittadini, dove costano una riga e non un fondale | Claude | G | valida |
| D164 | 2026-12-25 | Grafica | Le nuove sagome di soldati scelti riusano fante e balestriere: i disegni nuovi vanno a chi ha un nome | Claude | G | valida |
| D165 | 2026-12-25 | Quest | Con il secondo atto spariscono dalla mappa gli oggetti delle quest scadute e chi li custodiva: raccogliere una cosa che non si può più consegnare è una promessa non mantenuta. I nomi e i premi già presi restano | Claude | G | valida |
| D166 | 2026-12-25 | Salvataggi | Ogni ROM data a qualcuno, anche solo un assaggio, lascia nel repo tre salvataggi veri (tests/dati/salvataggi_assaggio) e la partita automatica che li continua fino in fondo. I `.sav` delle prove hanno un'eccezione nel .gitignore: due volte erano rimasti fuori | Claude | G | valida |
| D167 | 2026-12-25 | Prove | Il grafo della trama dimentica le bandiere che nessuno leggerà più e fa le consegne nell'ultimo momento utile: stesso esito, un quinto degli stati. Senza, tre atti chiedevano 9 GB di memoria | Claude | G | valida |
| D168 | 2026-12-25 | Grafica | Lo sfondo di una battaglia nuova dice dove e quando si combatte: due fondali in più (sulle mura, nella grotta) e tre luci (giorno, notte, incendio) che sono solo palette. Gli scontri del primo atto restano com'erano, perché già approvati | Claude | G | valida |
| D169 | 2026-12-25 | Regia | Dal secondo atto chi parla in una scena si vede sulla mappa accanto a Ubaldo: chi abita lì vicino resta al suo posto, gli altri entrano. Il posto lo sceglie una tabella di celle provate in ordine sul terreno vero, senza coordinate scritte a mano scena per scena. Dove una scena raduna molte persone il gruppo arriva in un punto largo abbastanza, e un controllo in compilazione lo pretende | Claude | G | valida |
| D170 | 2026-12-25 | Quest | Due incarichi facoltativi anche negli atti nuovi, in coda ai tre di prima (gli indici dei salvataggi non si muovono). Gli oggetti da cercare compaiono solo a incarico preso, chi li ha fatti sente una battuta in più nel finale, e nel diario gli incarichi ancora aperti stanno in cima a un elenco che scorre | Claude | G | valida |
| D171 | 2026-12-25 | Quest | Un incarico ha tre finali e il gioco li dice tutti: consegnato, ancora da fare, passato il suo tempo. Quello scaduto resta nel diario come ricordo ma non manda più da nessuno e non si conta fra gli aperti; i suoi oggetti e le sue guardie spariscono con lui. Il segnalino della mappa va al primo pezzo che manca, e il premio che non entra nella bisaccia si paga in denari | Claude | G | valida |
| D172 | 2026-12-25 | Battaglia | Un premio deve servire a qualcosa il giorno in cui si riceve. L'oggetto che rialza un caduto funziona da solo, a fine round, una volta: niente voce nuova nel menu. Torna in piedi con un quarto dei punti vita, perché con metà il duello del primo atto non si perdeva quasi più | Claude | G | valida |
| D173 | 2026-12-25 | Storia | Le missioni che la storia non aspetta sono scene in coda a tutte, in un file del copione loro: il salvataggio non si muove e il giro di prova sa quali può non vedere. Una missione facoltativa dà una seconda possibilità su una scelta vecchia, ha un tempo oltre il quale non si fa più, e chi la salta non perde niente di necessario | Cioti (la missione), Claude (come) | G | valida |
| D174 | 2026-12-25 | Rilascio | La versione 2.0 è il gioco intero e va sulla pagina appena passa le prove. I flag che tenevano nascosti gli atti nuovi non ci sono più: `main` compila la ROM che gioca chi la scarica, e le correzioni ripartono da lì. Resta un flag solo, per la ROM di prova con le partite già pronte (`-DGUBBIO_INIZIO_ATTO_II`) | Cioti | G | valida |
| D175 | 2026-12-25 | Rilascio | Nei crediti, sotto la firma, «Hanno partecipato» con i nickname scelti da chi ha lavorato al gioco: Cioti è Cioti94. Entra con la prossima versione, senza un'uscita apposta | Cioti | G+S | valida |
