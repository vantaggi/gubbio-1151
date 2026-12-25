# Atto II: La guerra nell'ombra (prima parte)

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
- OBIETTIVO: Torna in città prima dell'alba. (area: SAN_MARTINO)
