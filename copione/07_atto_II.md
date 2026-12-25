# Atto II: La guerra nell'ombra

Scaletta: `storia/ATTO_II_SCALETTA.md` nella cartella del progetto. Formato nel [README](README.md). Il gioco recita queste scene solo se la ROM è compilata per arrivarci (`-DGUBBIO_ATTO_II`, `storia::SCENE_APERTE`): nella versione 1 la cronaca finisce con E-02.

| Scena | Area | Cosa succede | Bandiera alla fine |
| :-- | :-- | :-- | :-- |
| A2-01 | Piazza Grande | Il riassunto; il consiglio e i conti del grano | `ATTO_II_INIZIATO` |
| A2-02 | San Martino | Il fosso nero | `FOSSO_NERO` |
| A2-02b | Spezieria di San Pietro | Gabrione riconosce pece e zolfo | |
| A2-03 | San Martino | Ciaccio chiede una sortita, Giorgio risponde | |
| A2-04 | Bottaccione, la striscia nera | L'argilla; Meo o il segno sulla roccia | |
| A2-04b | Grotte degli eremiti | La reggia di Antonio | |
| A2-05 | Grotta della pece | Valerio di Cagli | `VALERIO_SCONFITTO` |
| A2-06 | Bottaccione, la striscia nera | Rinaldo aspetta sulla strada | `RINALDO_INCONTRATO` |
| A2-07 | Duomo | Il registro raschiato; poi si parla coi tre canonici | (`ILARIO_ACCUSATO`, dal canonico giusto) |
| A2-07b | Duomo | Ilario | `ILARIO_SCOPERTO` |
| A2-08 | Sala dei Consoli | Il segreto di Antonio e il giudizio (D6) | `SEGRETO_ANTONIO`, `ILARIO_AI_CONSOLI` o `ILARIO_AL_VESCOVO` |
| A2-09 | San Martino | Il carro di Rufino | |
| A2-10 | Il passo della Scheggia | I mangani, Corrado | `CORRADO_PRESO` |
| A2-10b | San Martino | Dieci archi | |
| A2-11 | Sala dei Consoli | La lettera di Guido (D5) | `LETTERA_SVELATA` o `LETTERA_TACIUTA` |
| A2-12 | Piazza Grande | Il primo sasso | |
| A2-13 | schermo intero | Il secondo vetro | `ATTO_II_COMPLETATO` |

---

## A2-01 · Le chiavi restano

| | |
| :-- | :-- |
| Luogo | Piazza Grande, sotto il portone dei Consoli |
| Condizione | `CRONACA_V1_FINITA` |
| Imposta | `ATTO_II_INIZIATO`, fase NPC = ASSEDIO |

Regia: chi riprende dopo mesi può farsi raccontare com'è andata: il riassunto si legge dalle scelte fatte.

- SISTEMA: La cronaca riprende dalla terza alba. Vuoi ricordare che cosa è successo?
- SCELTA: Racconta / Andiamo avanti

Se «Racconta»:

- NARRATORE: Monaldo di Perugia voleva le chiavi di Gubbio in tre albe. Gubbio ha risposto col Campanone.

Se «Racconta» e `BORGO_DENTRO`:

- NARRATORE: Ubaldo ha aperto la porta al borgo: settanta bocche in più, e nessuno rimasto fuori.

Se «Racconta» e non `BORGO_DENTRO`:

- NARRATORE: Il borgo è rimasto fuori da Porta Romana, con la sua milizia e le sue case bruciate.

Se «Racconta» e `ESULE_PRIGIONIERO`:

- NARRATORE: Un ragazzo esule, preso nella gola, aspetta in città il giudizio dei consoli.

Se «Racconta» e non `ESULE_PRIGIONIERO`:

- NARRATORE: Un ragazzo esule è tornato dai Valmarcola con le parole del vescovo.

Se «Racconta» e `GIUSTIZIA_OFFERTA`:

- NARRATORE: Agli esuli Ubaldo ha offerto giustizia, davanti a tutti. L'araldo non l'ha voluta.

Se «Racconta» e non `GIUSTIZIA_OFFERTA`:

- NARRATORE: Ubaldo ha tenuto le chiavi. E l'araldo ha parlato di una lettera del console Guido.

Se «Racconta»:

- NARRATORE: Corrado è caduto nel Camignano, vivo. Il disegno del condotto gliel'ha dato qualcuno di dentro.

Poi, per tutti:

- AREA: Gubbio, Piazza Grande. Il primo giorno d'assedio.
- GUIDO (preoccupato): Si sono fatti sotto, monsignore. Le loro tende sono a un tiro d'arco dalle mura.
- CIACCIO: A un tiro del mio, sì. Ma ne cade uno e ne arrivano tre.
- GUIDO (preoccupato): E il grano l'ho contato due volte. Ne resta per cinque giorni.

Se `BORGO_DENTRO`:

- LAURETTA: Cinque, se il pane lo taglio io. A fette intere sono quattro.

Altrimenti:

- ANDREUCCIO: Noi del borgo teniamo la chiesa. Da lì li vediamo muoversi prima di voi.

Poi, per tutti:

- UBALDO (calmo): Si divide quello che c'è. Prima i bambini, poi chi sta sulle mura, poi noi.
- ANTONIO (calmo): Io vengo dopo di noi, immagino.
- GIORGIO (calmo): Tu hai le castagne nel mantello, eremita. Le sento quando cammini.
- ANTONIO (deciso): È legna. Legna molto piccola.
- CECCO: La spia della sacrestia adesso è nelle celle, monsignore. Non parla. Però mangia.
- UBALDO (calmo): Dalle la stessa fetta degli altri, Cecco.
- CECCO: La stessa? È una spia!
- UBALDO (calmo): È una spia che ha fame.

Se `GIUSTIZIA_OFFERTA`:

- CIACCIO: Giustizia ai Valmarcola, pane alla spia. E la mia vigna, monsignore?
- UBALDO (calmo): Anche la tua vigna, Ciaccio. La giustizia non finisce dando la prima fetta.

Altrimenti:

- CIACCIO: Console, l'araldo ha detto che voi scrivevate altro. Che cosa scrivevate?
- GUIDO (preoccupato): Una lettera, per guadagnare tempo. Ne risponderò, ma a mura salve.
- UBALDO (calmo): Ne risponderà, Ciaccio. Hai la mia parola.

Poi, per tutti:

- NELLO: Monsignore! Monsignore! A San Martino il fosso è diventato nero!
- ANTONIO (preoccupato): Nero? L'ultima volta era verde.
- UBALDO (deciso): Guido, resta con i conti. Voi due venite con me.
- OBIETTIVO: Scendi a San Martino e guarda l'acqua del Camignano. (area: SAN_MARTINO)

---

## A2-02 · Il fosso nero

| | |
| :-- | :-- |
| Luogo | San Martino, sul Camignano |
| Condizione | `ATTO_II_INIZIATO` |
| Imposta | `FOSSO_NERO` |

Regia: il Camignano è nero e lucido. La gente sta a due passi dalla sponda, con la mano sulla bocca.

- LAVANDAIA: Ci ho messo un lenzuolo bianco, monsignore. Guardate come l'ho tirato su.
- GIORGIO (preoccupato): Puzza di uova marce. Padre, che roba è?
- ANTONIO (preoccupato): Zolfo. E sotto c'è altro, grasso, che resta sulle dita.
- GIORDANO: Il condotto regge: vasca e fontane sono pulite. È il fosso che è perso.
- LAVANDAIA: Provate a dirglielo. Da stamattina nessuno beve più, nemmeno alle fontane.
- UBALDO (preoccupato): Allora non ci vogliono assetati. Ci vogliono impauriti.
- UBALDO (calmo): Giordano, un bicchiere della tua vasca.
- GIORDANO: Adesso? Davanti a tutti?
- UBALDO (calmo): Soprattutto davanti a tutti.

Regia: Ubaldo beve. Nessuno fiata.

- GIORGIO (preoccupato): Com'è, padre?
- UBALDO (calmo): Fredda.
- ANTONIO (calmo): Se era cattiva, ci risparmiavamo una predica.
- LAVANDAIA: Beve il vescovo... Su, passatemi quel secchio, che ho sete anch'io.
- UBALDO (deciso): E ora una brocca di quella nera. La portiamo a chi conosce gli odori.
- OBIETTIVO: Porta l'acqua nera a Gabrione, nella spezieria di San Pietro. (area: SPEZIERIA_INTERNO)

---

## A2-02b · Il naso di Gabrione

| | |
| :-- | :-- |
| Luogo | la Spezieria di San Pietro, l'interno |
| Condizione | `FOSSO_NERO` |

Regia: Gabrione stura la brocca, annusa, la allontana. Dalla stanza accanto si sente tossire.

- GABRIONE: Pece. E zolfo, tanto. Questo non è più veratro: è roba da assedio.

Se `Q_SA01_CONSEGNATA`:

- AGNESE: Con le vostre radici ho calmato la tosse a sei uomini. Ma il fumo gliela riporta.

Altrimenti:

- AGNESE: Ho sei uomini che tossiscono, e l'odore arriva fin sulle mura. Così non guariscono.

Poi, per tutti:

- VALENZA: Qui tossiscono i bambini, monsignore. Stanotte ne ho contati cinque.
- GIORGIO (deciso): Chi fa una cosa così?
- GABRIONE: Uno bravo, purtroppo. Zolfo pulito, pece cotta al punto giusto. È mano di speziale.
- GABRIONE: Valerio di Cagli. Ho imparato il mestiere sui suoi ricettari.
- UBALDO (preoccupato): E da dove la versa?
- GABRIONE: La pece fredda si ferma. Per arrivare fin qui, la cuociono su per la gola.
- ANTONIO (calmo): Sopra il Condotto ci sono delle grotte, grandi. Ci ho abitato.
- GIORGIO (calmo): Hai abitato in una grotta?
- ANTONIO (deciso): In una bella grotta.
- UBALDO (deciso): Allora ci fai strada. Stanotte: di giorno ci vedrebbero salire.
- OBIETTIVO: Preparati, poi va' a San Martino: si esce da Porta Metauro. (area: SAN_MARTINO)

---

## A2-03 · Ciaccio sulle mura

| | |
| :-- | :-- |
| Luogo | San Martino, sulle mura, la sera del primo giorno |
| Condizione | dopo A2-02b |

Regia: il sole è basso. Dalle mura si vede la piana, e un fumo lungo dove c'era una vigna.

- CIACCIO: Cavaliere, vieni a vedere. Laggiù, dove fuma.
- GIORGIO (preoccupato): È la tua vigna.
- CIACCIO: Quello che ne resta. Ho dieci archi pronti. Stanotte usciamo e li ricacciamo indietro.
- CIACCIO: Mi serve uno che li guidi. Mi servi tu.

Regia: Ubaldo si ferma due passi indietro.

- ANTONIO (calmo): Non dici niente, vescovo?
- UBALDO (calmo): Non l'ha chiesto a me.
- GIORGIO (preoccupato): Tre giorni fa volevo venti cavalieri, e ci andavo di corsa.
- GIORGIO (deciso): Ciaccio, la tua vigna la riprendiamo insieme. Non stanotte, e non in dieci.
- CIACCIO: Allora resto qui a guardarla bruciare. Buona notte, cavaliere.
- GIORGIO (preoccupato): Ho fatto male, padre?
- UBALDO (calmo): Hai fatto la cosa difficile. Appena fatta, sembra sempre quella sbagliata.
- ANTONIO (calmo): Dieci madri stanotte dormono. Domani lo capirà anche lui.

Se `ESULE_PRIGIONIERO`:

- CECCO: Monsignore, il ragazzo che avete preso conosce la gola. Dice che vi porta lui.
- CECCO: Ve lo affido sulla vostra parola. La mia balestra, però, resta carica.

Altrimenti:

- NELLO: Porta Metauro è socchiusa, monsignore. Al ritorno bussate piano, che ho il cuore debole.

Se `BORGO_FUORI`:

- NELLO: Andreuccio vi cerca, monsignore. È a Sant'Agostino, fuori Porta Romana. Stanotte, se potete.
- SISTEMA: Da Andreuccio si va se si vuole, ma solo prima di arrivare in fondo alle grotte.

Poi, per tutti:

- SISTEMA: È scesa la notte. Prima di uscire puoi ancora comprare e salvare.
- OBIETTIVO: Esci da Porta Metauro e risali la gola del Bottaccione. (area: GOLA_STRISCIA)

---

## A2-04 · L'argilla nera

| | |
| :-- | :-- |
| Luogo | Gola del Bottaccione, la striscia nera, di notte |
| Condizione | dopo A2-03 |

- GIORGIO (calmo): Di notte la striscia nera si vede meglio.
- ANTONIO (calmo): È tutto il resto che si vede peggio, ragazzo.

Se `ESULE_PRIGIONIERO`:

- RAGAZZO: Di qua. Dove l'argilla è nera si passa sotto la roccia. Ci giocavo da bambino.
- GIORGIO (calmo): E come ti chiami, tu che giocavi qui?
- MEO: Meo. Non me l'aveva ancora chiesto nessuno.
- UBALDO (preoccupato): Dovevo farlo io, la prima notte. Fa' strada, Meo.

Altrimenti:

- GIORGIO (deciso): Fermi. Qui qualcuno ha inciso la roccia, e il taglio è fresco.
- UBALDO (calmo): Una torre. È il segno dei Valmarcola: il ragazzo è arrivato, e qualcuno risponde.
- GIORGIO (preoccupato): E che cosa risponde?
- UBALDO (calmo): Che sa che passiamo di qui. E che ci lascia passare.

Poi, per tutti:

- ANTONIO (preoccupato): Ecco, l'argilla. Guarda i miei sandali: neri fino alla caviglia.
- GIORGIO (calmo): Prima di che colore erano?
- ANTONIO (calmo): Uguali. Ma quello era sporco mio.
- UBALDO (calmo): Chi passa di qui se la porta addosso per giorni. Non viene via nemmeno con la cenere.

Se `ESULE_PRIGIONIERO`:

- SISTEMA: Meo vi guida sotto la roccia, fino al Condotto.

Poi, per tutti:

- OBIETTIVO: Raggiungi le grotte degli eremiti, sopra il Condotto. (area: GROTTE_EREMITI)

Regia: con `ESULE_PRIGIONIERO` la strada si accorcia: una dissolvenza porta il gruppo al Condotto (`TRASPORTI` in `tools/genera_storia.py`). Senza, si risale la gola a piedi.

---

## A2-04b · La reggia di Antonio

| | |
| :-- | :-- |
| Luogo | le Grotte degli eremiti, sopra il Condotto |
| Condizione | dopo A2-04 |

- ANTONIO (calmo): Eccola. Sala, cucina e cappella: tutto in una stanza, e tutto al caldo.
- GIORGIO (calmo): È un buco, Antonio.
- ANTONIO (deciso): È una reggia. Pulisciti i piedi.

Regia: Giorgio si china, entra per metà e si ferma. Un rumore di ferro contro la pietra.

- GIORGIO (preoccupato): Padre... non passo. L'armatura si è incastrata.
- ANTONIO (calmo): Le regge vere tengono fuori i cavalieri.
- UBALDO (calmo): Giorgio, butta fuori il fiato. Antonio, butta dentro Giorgio.

Regia: dal fondo della grotta, una lanterna e un vecchio.

- EREMITA: Antonio? Sei tu, o è un altro che brontola uguale?
- ANTONIO (calmo): Sono io, vecchio. Vedo che sei ancora vivo.
- EREMITA: Arrivò qui d'inverno, monsignore, vent'anni fa. Con le mani bruciate.
- EREMITA: Per tre mesi parlò solo col fuoco. Noi gli lasciavamo il pane sulla soglia.
- GIORGIO (preoccupato): Le mani bruciate? Antonio...
- ANTONIO (deciso): Un'altra volta, ragazzo. Non la sentite, questa puzza?
- EREMITA: Viene dalla grotta grande, là in fondo. Da due notti ci bollono qualcosa.
- EREMITA: Prima però sedetevi. Il pane è duro, ma l'aria qui è ancora buona.
- SISTEMA: Qui le ferite dei miasmi guariscono. È un buon posto per salvare.
- OBIETTIVO: Entra nella grotta grande, dove bolle la pece. (area: GROTTA_PECE)

---

## A2-05 · I conti dello speziale

| | |
| :-- | :-- |
| Luogo | la Grotta della pece, in fondo alle grotte |
| Condizione | dopo A2-04b |
| Imposta | `VALERIO_SCONFITTO` |
| Battaglia | `VALERIO`, due ondate, non si fugge |

Regia: calderoni, botti, una canaletta di legno che scende verso il fosso. Un uomo magro, in grembiule, mescola senza voltarsi.

- VALERIO: Non correte, per favore. Il pavimento scivola, e la pece scotta.
- GIORGIO (deciso): Valerio di Cagli! Spegni quei fuochi!
- VALERIO: Fra poco. La pece costa cara e la vostra acqua costa poco. Faccio i conti, vescovo.
- UBALDO (deciso): Nei conti hai messo anche i bambini che tossiscono?
- VALERIO: Ho messo i morti che non ci saranno. Chi ha paura di bere apre le porte, e nessuno le sfonda.
- ANTONIO (calmo): Chi brucia le cose da lontano ha sempre una buona ragione.
- VALERIO: Balestre, per cortesia. E mirate basso: il sangue mi disturba.
- SISTEMA: Possono arrivare altri nemici: PV e Fervore restano quelli che hai. La pece brucia: i Biscotti la spengono.

### Dopo la vittoria

Regia: Antonio rovescia l'ultima torcia sulle botti vuote. Valerio si guarda la mano.

- VALERIO: È sangue. È mio?
- UBALDO (calmo): È un graffio. Siediti. Giorgio, un panno.
- GIORGIO (preoccupato): A lui, padre?
- UBALDO (calmo): A chi sanguina.
- ANTONIO (calmo): Le botti le ho finite io. Per una volta ho bruciato la cosa giusta.
- UBALDO (calmo): Vieni fuori, Valerio. Di qui si vede San Pietro. Le vedi quelle luci basse?
- UBALDO (calmo): È l'ospizio di Valenza. Stanotte ci tossiscono cinque bambini.
- VALERIO: ...Cinque. Questi, nei conti, non c'erano.
- VALERIO: Aceto, miele e malva, tre volte al giorno. Tiepido. Scrivetelo: tiepido.
- GIORGIO (deciso): E a Monaldo che cosa dirai?
- VALERIO: Che la pece è finita. Cagli torna a casa. I pascoli li chiederemo a voce, un altro anno.
- ANTONIO (calmo): Lo lasci andare così, vescovo?
- UBALDO (calmo): Undici città, Antonio. Se vanno via una per volta, a me sta bene.
- SISTEMA: La pece è bruciata: il fosso tornerà chiaro.
- OBIETTIVO: Scendi per la gola e torna in città prima di giorno. (area: GOLA_STRISCIA)

---

## A2-06 · L'uomo sul sasso

| | |
| :-- | :-- |
| Luogo | Gola del Bottaccione, la striscia nera, alle prime luci |
| Condizione | `VALERIO_SCONFITTO` |
| Imposta | `RINALDO_INCONTRATO` |

Regia: un uomo solo, seduto su un sasso in mezzo alla strada. Il mantello è buono, ma vecchio di dieci anni. Non ha armi.

- GIORGIO (deciso): Fermo là! Chi sei?
- RINALDO: Uno che aspetta. La spada l'ho lasciata dietro quel sasso, cavaliere. Va' pure a contarla.
- ANTONIO (preoccupato): Vescovo... guarda la torre che ha sul mantello.
- UBALDO (preoccupato): Rinaldo di Valmarcola. Sei invecchiato.
- RINALDO: Undici anni fuori di casa contano doppio, vescovo.

Se `GIUSTIZIA_OFFERTA`:

- RINALDO: Hai offerto giustizia ai miei, davanti a Perugia. Ti ho creduto per metà.
- UBALDO (calmo): E l'altra metà?
- RINALDO: L'altra metà sono venuto a guardarla in faccia.

Se `ESULE_LIBERATO` e non `GIUSTIZIA_OFFERTA`:

- RINALDO: Il ragazzo mi ha portato le tue parole. Volevi parlarmi. Eccomi.

Se `ESULE_PRIGIONIERO` e non `GIUSTIZIA_OFFERTA`:

- RINALDO: Avete preso un ragazzo dei miei. Lo rivoglio, e ho con che pagarlo.

Se `ESULE_PRIGIONIERO`:

- MEO: Messer Rinaldo! Mi hanno chiesto come mi chiamo.
- RINALDO: Era ora che a Gubbio qualcuno lo chiedesse.

Poi, per tutti:

- RINALDO: Il disegno del condotto è uscito dalle nostre mura. Dico «nostre», sì: non ho ancora smesso.
- GIORGIO (deciso): Chi te l'ha dato?
- RINALDO: Mio fratello.
- GIORGIO (preoccupato): Un Valmarcola, in città? Ma vi cacciarono tutti!
- RINALDO: Tutti tranne uno. Porta la tonsura, e quando entrò in capitolo cambiò nome.
- UBALDO (preoccupato): Un canonico. Uno dei miei.
- RINALDO: Voleva farci tornare senza battaglia. Corrado e Monaldo vogliono la porta, e dietro la porta il sacco.
- RINALDO: Io una città dopo il sacco l'ho vista. Non era più di nessuno, nemmeno di chi l'aveva presa.
- ANTONIO (calmo): E il nome di tuo fratello?
- RINALDO: Quello cercatelo voi. È già tanto che ve lo mandi a cercare io.
- RINALDO: Non chiedo perdono per me. Chiedo che mio fratello non lo appendano i consoli.

Se `GIUSTIZIA_OFFERTA`:

- RINALDO: E questa è per la metà che ti credo: stanotte Corrado porta i mangani su per il passo.
- GIORGIO (preoccupato): Corrado? L'abbiamo visto cadere nel fosso!
- RINALDO: L'ha visto anche lui. Non gli è piaciuto.

Se `ESULE_PRIGIONIERO`:

- UBALDO (calmo): Meo, va' con lui. Non è uno scambio: è casa tua, per adesso.
- MEO: La gola la conosco, monsignore. Se vi serve una guida, fischiate.

Poi, per tutti:

- GIORGIO (deciso): Padre, è il capo degli esuli, ed è senza spada. Prendiamolo!
- ANTONIO (deciso): È senza spada, ragazzo. È proprio per questo che non si prende.
- UBALDO (deciso): È venuto a mani vuote, e a mani vuote torna. Va', Rinaldo.
- UBALDO (calmo): Come finirà non te lo prometto. Ti prometto che prima qualcuno lo ascolterà.
- RINALDO: A me, undici anni fa, non lo promise nessuno.

Regia: Rinaldo sale fra le rocce senza voltarsi. Comincia a fare giorno.

- UBALDO (preoccupato): Il registro dei canonici lo tiene Milia. Si comincia da lì.
- OBIETTIVO: Cerca Milia davanti al Duomo: tiene il registro dei canonici. (area: DUOMO_DUCALE)

---

## A2-07 · Il registro raschiato

| | |
| :-- | :-- |
| Luogo | Duomo, davanti alla casa dei canonici, il secondo giorno |
| Condizione | `RINALDO_INCONTRATO` |

Regia: Milia apre un libro grande sullo scrittoio e gira le pagine con due dita.

- MILIA: Il registro del capitolo? Eccolo. È la pagina più brutta che ho, monsignore.
- MILIA: Qui il cognome è raschiato col coltello, e qui pure. Due canonici hanno cambiato nome.
- UBALDO (calmo): Era permesso. Qualcuno ricomincia anche così.
- GIORGIO (preoccupato): Due? E come si capisce qual è il nostro?
- ANTONIO (calmo): Dai piedi, ragazzo. Chi scende nella gola torna con l'argilla nera. Guarda i miei.
- MILIA: Gabrione l'altra notte ne ha ritratto uno di passaggio. I sandali li ha fatti neri.

Se `PANE_DATO`:

- POPOLANA: L'ho visto anch'io, monsignore, dalla finestra. Lucerna coperta e passo svelto: vecchio non era.

Se `Q_SP01_CONSEGNATA`:

- CECCO: L'infiltrato delle Logge ha parlato, in cella. Il suo contatto portava la tonsura e sapeva di cera.

Poi, per tutti:

- GIORGIO (calmo): Quello laggiù ha la faccia da traditore.
- ANTONIO (calmo): Quello è un candelabro, ragazzo.
- UBALDO (deciso): Niente grida e niente accuse in piazza. Si chiede piano, a uno per volta.
- SISTEMA: Un nome cambiato e l'argilla nera sui sandali. Parla con i tre canonici, poi decidi.
- OBIETTIVO: Parla con i tre canonici davanti al Duomo e scopri chi è stato. (area: DUOMO_DUCALE)

Regia: i tre canonici sono in `03_npc_ambiente.md` (Duomo e Palazzo Ducale). Chi sbaglia non perde niente. Con quello giusto si accende `ILARIO_ACCUSATO` e parte la scena dopo.

---

## A2-07b · Il disegno torna a casa

| | |
| :-- | :-- |
| Luogo | Duomo, sul varco del monte |
| Condizione | `ILARIO_ACCUSATO` |
| Imposta | `ILARIO_SCOPERTO` |

Regia: il canonico accende la terza candela, poi soffia sullo stoppino. Non scappa.

- ILARIO: Ilario è il nome che mi sono scelto. Prima ero Ugolino di Valmarcola.
- GIORGIO (deciso): Avete dato il disegno a Corrado!
- ILARIO: A mio fratello. Volevo che entrassero senza sangue. L'ho dato a chi il sangue lo voleva.
- ANTONIO (calmo): Per questo laggiù ci aspettavano. La strada della gola la sapevi tu.
- ILARIO: Il disegno lo tenevo io. Vi ho acceso tre candele, quella mattina. E ho pregato di sbagliarmi.
- UBALDO (preoccupato): Undici anni nel mio capitolo. Perché non me l'hai mai detto?
- ILARIO: Perché c'eravate voi, monsignore, quando buttarono giù le torri di mio padre. Le avete benedette.

Regia: Ubaldo non risponde subito.

- UBALDO (preoccupato): Ho benedetto la pace. Le pietre non le ho guardate.
- ILARIO: Io il disegno l'ho guardato bene. E l'ho dato lo stesso.
- GIORGIO (preoccupato): Perché non scappa, padre?
- ILARIO: E dove vado? Sono già a casa.
- UBALDO (deciso): Stanotte, nella Sala dei Consoli. Prima parlerai tu. Poi si deciderà.
- ANTONIO (preoccupato): Vescovo. Stanotte devo dire una cosa anch'io.
- UBALDO (calmo): Dimmela adesso.
- ANTONIO (deciso): No. Davanti a tutti. Se no, non la dico più.
- SISTEMA: È scesa la seconda notte d'assedio.
- OBIETTIVO: Raggiungi la Sala dei Consoli, in Piazza Grande. (area: SALA_CONSOLI)

---

## A2-08 · Sette case

| | |
| :-- | :-- |
| Luogo | la Sala dei Consoli, la seconda notte |
| Condizione | `ILARIO_SCOPERTO` |
| Imposta | `SEGRETO_ANTONIO`, e la bandiera di D6 |

Regia: i consoli da una parte, i canonici dall'altra. In mezzo, Ilario, senza corde. Qui niente siparietto.

- GUIDO (preoccupato): Ci siamo tutti, monsignore. Consoli di qua, canonici di là. E in mezzo lui.
- ANTONIO (calmo): Prima di lui, io. Faccio presto.
- ANTONIO (preoccupato): Vent'anni fa ci fu il morbo. Una notte qualcuno bruciò le case dei malati, per fermarlo.
- ANTONIO (preoccupato): Fui io. Sette case. La prima era la mia.

Se `BORGO_DENTRO`:

- RAGNETTO: Io stavo nella terza. Ci tirò fuori lui, uno per uno, poi accese. Me lo ricordo bene.

Altrimenti:

- FRATE: Io c'ero. Li tirò fuori tutti, uno per uno, e poi accese. Nessuno di noi l'ha mai scritto.

Poi, per tutti:

- GIORGIO (preoccupato): Per questo la città ti ha chiuso fuori.
- ANTONIO (calmo): Nessuno mi ha chiesto perché. E io, per superbia, non l'ho detto.
- UBALDO (preoccupato): Dovevamo chiedertelo noi.
- ANTONIO (calmo): Chiedetelo a lui. Per me basta così.
- UBALDO (calmo): Ilario. Perché?
- ILARIO: Per rivedere mio fratello dentro le mura. Non c'è altro. Lo so che non basta.
- GUIDO (deciso): Ha dato al nemico la strada dell'acqua. La legge è dei consoli, e vale anche per lui.
- GIORGIO (calmo): La legge è una per tutti, padre. Me l'avete insegnato voi.
- ANTONIO (calmo): Anche quella che chiuse la porta a me era una legge.
- UBALDO (preoccupato): Un canonico lo giudica il vescovo. A meno che il vescovo non ci rinunci.
- SCELTA: Davanti ai consoli / Davanti al vescovo

Se «Davanti ai consoli» (`ILARIO_AI_CONSOLI`):

- UBALDO (deciso): Ci rinuncio. Risponderà ai consoli, come chiunque. E io starò seduto accanto a lui.
- GUIDO (calmo): Nessuno lo appende, monsignore. Resta nelle celle finché dura l'assedio.
- ILARIO: È giusto. Dite a mio fratello che l'ho detto io, che è giusto.
- GIORGIO (preoccupato): Antonio? Dove vai?
- ANTONIO (deciso): A prendere aria. Qui dentro è finita.

Se «Davanti al vescovo» (`ILARIO_AL_VESCOVO`):

- UBALDO (deciso): Lo giudico io. Una volta un capomastro mi buttò nella calce. Oggi mangia alla mia tavola.
- UBALDO (deciso): Ilario spazzerà il Duomo. E ogni alba dirà i nomi di chi è sulle mura. Tutti, a voce alta.
- GUIDO (preoccupato): E io che cosa dico alla piazza?
- UBALDO (calmo): Che ha deciso il vescovo. Se sbaglio, sbaglio io.
- ANTONIO (calmo): Tutti i nomi, ogni alba. È una penitenza lunga. È anche una bella preghiera.

Poi, per tutti:

- RUFINO: Monsignore, scusate! Su per il passo salgono ruote pesanti, tante. Le riconosco: sono di Nocera.

Se `GIUSTIZIA_OFFERTA`:

- UBALDO (deciso): I mangani. Rinaldo ha detto la verità, e siamo in tempo per aspettarli.

Altrimenti:

- GIORGIO (deciso): Ruote così portano una cosa sola: mangani. Se arrivano sopra la città, è finita.

Poi, per tutti:

- RUFINO: Ho il carro da corsa a San Martino, già attaccato. Per la strada alta fate prima di loro.
- SISTEMA: Prima di salire sul carro puoi ancora comprare e salvare: dal passo si torna solo alla fine.
- OBIETTIVO: Raggiungi il carro di Rufino a San Martino. (area: SAN_MARTINO)

---

## A2-09 · Il carro di Rufino

| | |
| :-- | :-- |
| Luogo | San Martino, davanti a Porta Metauro, di notte |
| Condizione | `SEGRETO_ANTONIO` |

- RUFINO: Salite dietro. E tenetevi forte.
- ANTONIO (preoccupato): Tenetevi a che cosa?
- RUFINO: L'uno all'altro. Di solito funziona.
- GIORGIO (calmo): È il carro della corsa? Quello che l'anno scorso ha perso una ruota?
- RUFINO: L'ha persa dopo il traguardo, cavaliere. Non conta.
- CIACCIO: Cavaliere. Io resto qui sopra, coi miei dieci archi. Se tornate di corsa, vi copro.
- GIORGIO (calmo): Allora non ce l'hai più con me.
- CIACCIO: Ce l'ho, ce l'ho. Ma ci vedo benissimo lo stesso.
- UBALDO (deciso): Andiamo, Rufino. Piano nelle curve.
- RUFINO: Piano? Monsignore, io piano non sono capace.

Regia: una dissolvenza porta il gruppo al passo (`TRASPORTI` in `tools/genera_storia.py`).

---

## A2-10 · I mangani

| | |
| :-- | :-- |
| Luogo | Il passo della Scheggia, sopra la gola, di notte |
| Condizione | dopo A2-09 |
| Imposta | `CORRADO_PRESO` |
| Battaglia | `CORRADO_AL_PASSO`: due ondate; con `GIUSTIZIA_OFFERTA` i tre arrivano prima e resta la seconda sola. Non si fugge |

Regia: la strada fra due pareti di roccia. Fiaccole, muli, carri con un lungo braccio di legno.

- GIORGIO (calmo): Tre carri. Su ognuno c'è un braccio lungo come un campanile.
- ANTONIO (calmo): Dodici muli.
- GIORGIO (preoccupato): Io conto le macchine, e tu conti i muli?
- ANTONIO (calmo): I mangani, senza muli, sono legna. E di legna me ne intendo.
- UBALDO (calmo): E gli uomini che li tirano?
- ANTONIO (calmo): I carri sono di Nocera. I carrettieri no: sono di nessuno, come noi.
- CORRADO: Ancora tu, vescovo. Il tuo fosso è freddo: me lo ricordo tutte le notti.
- GIORGIO (deciso): Corrado! La corazza è nuova.
- CORRADO: È rifatta. Adesso so dove cedeva, e so come coprirla dal fuoco dell'eremita.
- SISTEMA: Corrado si ripara un round sì e uno no: quando è al riparo, il fuoco non lo accende.

### Dopo la vittoria

Regia: Corrado non cade. Si siede sul timone di un carro e si toglie l'elmo.

- CORRADO: Basta. Sono stanco di cadere, vescovo.
- CORRADO: Il ferro si rifà. La vergogna no: quella resta battuta a freddo.
- UBALDO (calmo): Allora siediti, e per stanotte non battere più niente.
- ANTONIO (deciso): Voi, dei muli! Staccateli e andate a casa. Fra poco qui fa caldo.
- CARRETTIERE: A casa? Nocera ci deve ancora tre mesi di paga!
- ANTONIO (calmo): I mangani non pagano. Però scaldano. Via, tutti, uno per uno!
- GIORGIO (calmo): Prima fuori tutti, e poi il fuoco. Come vent'anni fa.
- ANTONIO (calmo): Come vent'anni fa. Stavolta, però, qualcuno guarda.

Regia: i tre carri bruciano. Dalla valle rispondono dei corni.

- GIORGIO (deciso): Corni! Ci hanno visti. Corrado viene con noi: svelti, sul carro!
- OBIETTIVO: Rientra da Porta Metauro, a San Martino. (area: SAN_MARTINO)

---

## A2-10b · Dieci archi

| | |
| :-- | :-- |
| Luogo | San Martino, dentro Porta Metauro, prima di giorno |
| Condizione | `CORRADO_PRESO` |

Regia: il carro entra di traverso sotto l'arco. Dalle mura partono le frecce.

- CIACCIO: Archi! Adesso! Sopra le teste dei nostri, mi raccomando!
- NELLO: Dentro, dentro! Chiudo, chiudo!
- RUFINO: Visto? Quattro ruote alla partenza, quattro all'arrivo.
- ANTONIO (preoccupato): Io ho contato anche i sassi.
- GIORGIO (calmo): Dieci archi, Ciaccio.
- CIACCIO: Dieci. Se l'altra sera uscivano con me, stanotte qui sopra non c'era nessuno.
- CIACCIO: La vigna, però, la riprendiamo insieme. L'hai detto tu.
- GIORGIO (deciso): L'ho detto io.
- CECCO: Corrado di Spoleto, nella cella accanto alla spia. Mi tocca rifare i conti del pane.
- CORRADO: Monaldo ha fretta, vescovo. Qualcuno arriva dal Nord, e lui vuole farsi trovare padrone.
- UBALDO (preoccupato): Chi arriva?
- CORRADO: Uno con la corona. Adesso lasciatemi dormire.

Regia: fa giorno. È il terzo.

- RENZO: Monsignore, scusate l'ora. È per la lettera del console. È meglio se la sentite da lui.
- OBIETTIVO: Vai nella Sala dei Consoli: Guido deve parlarti. (area: SALA_CONSOLI)

---

## A2-11 · La lettera di Guido

| | |
| :-- | :-- |
| Luogo | la Sala dei Consoli, la mattina del terzo giorno |
| Condizione | dopo A2-10b |
| Imposta | la bandiera di D5 |

Regia: Guido è solo al tavolo grande. Ha le mani ferme sui conti, ma non li guarda.

Se `GIUSTIZIA_OFFERTA`:

- RENZO: Il sigillo dei consoli l'avevo visto io, su una lettera in uscita. Non era per il papa.
- GUIDO (preoccupato): Era per Monaldo. L'ho scritta prima che arrivasse l'araldo.

Altrimenti:

- GUIDO (preoccupato): Che ho scritto a Monaldo lo sa tutta la piazza. Che cosa, lo sappiamo in due.

Poi, per tutti:

- RICCIARDO: L'ho messa in latino io, monsignore. Io traduco, non giudico. Però ricordo ogni parola.
- GUIDO (preoccupato): Offrivo grano e pedaggi, per tre anni. Le chiavi no. Non mi hanno nemmeno risposto.
- GIORGIO (deciso): Trattavate di nascosto!
- GUIDO (deciso): Trattavo perché nessuno morisse, cavaliere. Di nascosto, perché mi vergognavo.
- ANTONIO (calmo): È la settimana delle confessioni. A chi tocca, domani?
- UBALDO (calmo): Spero non a me: ci vorrebbe tutto il giorno.
- GUIDO (preoccupato): Ditemi voi che cosa ne faccio, monsignore.
- SCELTA: Dillo a tutti / Resti fra noi

Se «Dillo a tutti» (`LETTERA_SVELATA`):

- UBALDO (deciso): Leggila in piazza, Guido. Tutta, anche dove hai avuto paura.
- GUIDO (preoccupato): Ci perderò la faccia.
- UBALDO (calmo): Sotto ne hai un'altra, e mi piace di più.
- RICCIARDO: Allora la rimetto in volgare. In volgare le paure sembrano più piccole.

Se «Resti fra noi» (`LETTERA_TACIUTA`):

- UBALDO (calmo): I giorni peggiori devono ancora venire, e tu mi servi intero. Resta fra noi.
- GUIDO (calmo): Vi ringrazio, monsignore. Non ve ne farò pentire.
- GIORGIO (preoccupato): E se Ciaccio lo scopre?
- UBALDO (preoccupato): Allora risponderò io, anche di questo.

Poi, per tutti:

Regia: un colpo sordo. Trema il tavolo, cade polvere dalle travi.

- GIORGIO (preoccupato): Tuona?
- ANTONIO (preoccupato): Col sole?
- OBIETTIVO: Esci in Piazza Grande e guarda che cosa è successo. (area: PIAZZA_GRANDE)

---

## A2-12 · Il primo sasso

| | |
| :-- | :-- |
| Luogo | Piazza Grande, il terzo giorno |
| Condizione | dopo A2-11 |

Regia: nella piana, un mangano solo. Il sasso sale piano, sembra fermo, poi non lo è più.

- NELLO: Un sasso, monsignore! Grosso come un vitello! Sulle mura di San Pietro!
- FEBO: Nessun ferito! Giambono dice che il muro ha fatto «toc», e che è un buon segno.
- ANTONIO (preoccupato): Un mangano dalla piana. Noi guardavamo i monti, e questo è passato dalla porta.
- GIORGIO (preoccupato): Ne abbiamo bruciati tre.
- UBALDO (calmo): E sarebbero quattro.

Se `LETTERA_SVELATA`:

- GUIDO (deciso): La mia lettera la conoscete. Ora sapete anche del grano: mezza fetta, da domani.
- CIACCIO: La conosciamo, console. Il pane lo prendo. Agli ordini, invece, ci penso.

Se `LETTERA_TACIUTA`:

- GUIDO (deciso): Gente di Gubbio! Il grano cala: mezza fetta a testa, da domani. La mia per ultima.

Se `BORGO_DENTRO`:

- LAURETTA: Da stasera, console, non da domani. Con settanta bocche in più, il conto è questo.

Se `BORGO_ACCOLTO`:

- LAURETTA: Da stasera, console, non da domani. Siamo settanta in più: il conto lo tengo io.

Se `BORGO_FUORI` e non `BORGO_ACCOLTO`:

- GUIDO (deciso): Fazio, apri Porta Romana! Quelli del borgo vengono dentro, tutti e subito.
- ANDREUCCIO: Io entro per ultimo, console. È il mio mestiere.

Poi, per tutti:

- UBALDO (calmo): Ascoltate. Oggi è caduto un sasso, e siamo tutti in piedi. È già una risposta.
- UBALDO (deciso): Stanotte mando due uomini sui monti, a contare i loro fuochi da dietro.
- GIORGIO (preoccupato): Due soli, padre?
- UBALDO (calmo): Due che tornano. Per stringere qualcuno bisogna sapere quanto è largo.
- ANTONIO (calmo): Chi è chiuso fuori torna sempre. A volte con un esercito, a volte con una candela.

---

## A2-13 · Il secondo vetro

| | |
| :-- | :-- |
| Luogo | a schermo intero, subito dopo A2-12: la vetrata della Basilica, come in E-02 |
| Condizione | dopo A2-12 |
| Imposta | `ATTO_II_COMPLETATO` |

Regia: due vetri hanno preso colore. Nel secondo, un fuoco fra le rocce e, sotto, un uomo con l'abito da canonico in ginocchio. Con `ILARIO_AL_VESCOVO` ha una mano sulla spalla; con `ILARIO_AI_CONSOLI` è solo.

- NARRATORE: Tre notti d'assedio. Il fosso tornò chiaro, e sui monti restò l'odore del legno bruciato.
- NARRATORE: Un altro vetro ha preso il suo colore. Chi tradisce per amore è ancora uno dei nostri?
- NARRATORE: Fine del secondo atto. La cronaca continua.
