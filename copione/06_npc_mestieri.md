# I mestieri della città: battute di contorno

Copione v2, 4 novembre 2026 (pezzo VIVA). Richiesta di Cioti: «molti altri npc anche che hanno una sola battuta e non sono utili, per i lavori mancanti in città». Stesso formato di [03_npc_ambiente.md](03_npc_ambiente.md): vince la prima riga che vale, dall'alto; una riga `(se BANDIERA)` sta sopra quella della stessa fase senza condizione; un trattino mancante vuol dire che in quella fase l'NPC non c'è.

Sono gente di passaggio nella storia: nessuno accende bandiere, nessuno dà oggetti, nessuno anticipa la trama. Ognuno dice com'è la sua giornata mentre la città si prepara all'assedio (ULTIMATUM), tace e digiuna (DIGIUNO), aspetta l'alba (NOTTE), tira il fiato dopo il finale (MATTINO).

**Scelta dei mestieri.** Mestieri attestati in un comune dell'Italia centrale del XII secolo e legati a quello che serve a una città assediata: frecce, corde, pece, pane che dura, acqua, lana per le sentinelle, il registro dei difensori. Le arti della lana e dei tintori sul Camignano sono una tradizione eugubina vera (più tarda come corporazioni, qui solo come mestieri). Nessun mestiere ripete quelli già presenti fra gli NPC d'ambiente e gli amici.

**Figura e posto** di ognuno in `dati/mestieri.json` (figure di `tools/figure_popolo.py`).

---

## Piazza Grande

**Il Banditore del Comune**

- FESTA: BANDITORE: Udite, udite! Non c'è niente da udire! Va tutto bene! Ho sempre sognato di gridarlo!
- FAME: BANDITORE: Mezza fetta! Mezza! Non lo grido più, monsignore: lo dico a uno per volta, in un orecchio.
- ASSEDIO: BANDITORE: Una fetta a testa! Una! Lo grido piano, monsignore, così sembra meno poco.
- MATTINO: BANDITORE: Stavolta l'annuncio l'ha fatto il Campanone. E dicono che io ho la voce forte!
- NOTTE: BANDITORE: Stanotte non ho niente da annunciare. È la prima volta in vent'anni.
- DIGIUNO: BANDITORE: Il vescovo ha chiesto silenzio, così gli annunci li faccio sottovoce. Un banditore che bisbiglia!
- ULTIMATUM: BANDITORE: Udite! Per ordine dei consoli, chi ha un'arma la porti in piazza entro il vespro!

**Il Misuratore del grano**

- FESTA: MISURATORE: Oggi la misura la faccio colma, e se trabocca, trabocca. Il righello l'ho lasciato a casa.
- FAME: MISURATORE: Livello col righello anche il fondo del sacco. Un chicco in più a uno, è un chicco in meno a un altro.
- ASSEDIO: MISURATORE: Mezzo staio a famiglia. Lo livello col righello, che nessuno dica che ho la mano pesante.
- MATTINO: MISURATORE: Il digiuno è finito: uno staio di grano a famiglia, monsignore. E senza spingere.
- NOTTE: MISURATORE: Ho dormito sopra i sacchi del grano del Comune. Qualcuno doveva fargli la guardia.
- DIGIUNO: MISURATORE: Col digiuno il grano dura di più. Per una volta i miei conti tornano.
- ULTIMATUM: MISURATORE: Uno staio di grano a famiglia, non di più. Deve durare per tutto l'assedio.

---

## via dei Consoli

**Il Fabbro**

- FESTA: FABBRO: Un martello di Spoleto, monsignore! Pesa come un vitello. Ci farò tre vomeri e un campanaccio.
- FAME: FABBRO: Ho battuto anche il gancio della pentola, per le punte. Tanto alla pentola non serviva.
- ASSEDIO: FABBRO: Ogni chiodo che trovo diventa una punta di freccia. La porta di casa mia sta su per abitudine.
- MATTINO: FABBRO: Ho dormito un'ora accanto alla forgia. Adesso la riaccendo: il ferro non aspetta.
- NOTTE: FABBRO: Ho battuto l'ultima punta di freccia a mezzanotte. Non mi sento più le braccia.
- DIGIUNO: FABBRO: Tengo basso il fuoco della forgia. Il carbone va risparmiato.
- ULTIMATUM: FABBRO: Punte di freccia, cento al giorno. Il martello non si ferma nemmeno a pranzo.

**La Vasaia**

- FESTA: VASAIA: Mi chiedono tutti piatti grandi. Grandissimi! Il tornio non si ferma, e io nemmeno.
- FAME: VASAIA: Faccio ciotole più piccole. Così, monsignore, mezza razione sembra un piatto pieno.
- ASSEDIO: VASAIA: Vogliono tutti una brocca, per tenere da parte l'acqua buona. Lavoro anche di notte.
- MATTINO: VASAIA: Il Campanone mi ha fatto cadere due brocche. Per una volta non mi dispiace.
- NOTTE: VASAIA: Ho cotto brocche tutta la notte. Domani serviranno a portare acqua sulle mura.
- DIGIUNO: VASAIA: Ho rotto tre vasi stamattina. A stomaco vuoto mi tremano le mani.
- ULTIMATUM: VASAIA: Faccio pignatte per la pece, monsignore. Dalle mura la si versa bollente su chi sale.

---

## Largo del Bargello

**L'Acquaiolo**

- FESTA: ACQUAIOLO: Oggi nessuno mi chiede acqua. Porto vino, e le scale sono diventate cortissime.
- FAME: ACQUAIOLO: L'acqua almeno c'è. La porto fin quassù piano: con la pancia vuota le scale sono di più.
- ASSEDIO: ACQUAIOLO: Porto l'acqua della vasca fin quassù. Prima la annusano, poi mi ringraziano.
- MATTINO: ACQUAIOLO: L'acqua corre e la gente fa la fila coi secchi. Oggi fischietto anch'io.
- NOTTE: ACQUAIOLO: Sentite come scorre forte la fontana? Stanotte l'acqua è tornata.
- DIGIUNO: ACQUAIOLO: La fontana dà meno acqua del solito. Ci metto il doppio a riempire il secchio.
- ULTIMATUM: ACQUAIOLO: Riempio tutte le botti della città. In un assedio l'acqua vale più del vino.

**Il Funaio**

- FESTA: FUNAIO: Tutte le mie corde sono diventate altalene. Vengono a prenderle i bambini, e non pagano.
- FAME: FUNAIO: Intreccio corde per tirare su le pietre delle mura. La canapa, vi avviso, non si mangia: ho provato.
- ASSEDIO: FUNAIO: La corda nuova va tutta ai secchi dei pozzi. Alcuni non si usavano più da anni.
- MATTINO: FUNAIO: Il drappo del palazzo era legato con una corda mia. Ha retto, avete visto?
- NOTTE: FUNAIO: Tutte le mie corde sono sulle mura. Mi è rimasto solo un po' di spago.
- DIGIUNO: FUNAIO: La canapa è finita. Le donne mi hanno portato i loro capelli, e intreccio quelli.
- ULTIMATUM: FUNAIO: Faccio corde per le scale e per i secchi delle mura. Me ne chiedono a non finire.

---

## San Martino

**Il Tintore** (sul Camignano)

- FESTA: TINTORE: Rosso, blu, giallo, verde: hanno voluto tutto. Ho le mani di quattro quartieri.
- FAME: TINTORE: Tingo di rosso le stoffe vecchie. Se devo avere fame, almeno voglio vedere qualcosa di allegro.
- ASSEDIO: TINTORE: Un nero così non mi è mai venuto. E non lo voglio, nemmeno gratis.
- MATTINO: TINTORE: Quel drappo rosso l'ho tinto io. Guardatemi le braccia: sono dello stesso colore.
- NOTTE: TINTORE: Stanotte il fosso è tornato chiaro. Domani ricomincio a tingere.
- DIGIUNO: TINTORE: L'acqua del fosso è torbida e i colori non prendono. Ho smesso di tingere.
- ULTIMATUM: TINTORE: Cento pezze rosse per gli stendardi. Ho le braccia rosse fino al gomito.

**Il Conciatore**

- FESTA: CONCIATORE: Oggi la concia puzza come prima dell'assedio. Mi hanno fatto i complimenti!
- FAME: CONCIATORE: Vengono a chiedermi se il cuoio si può bollire. Si può, monsignore. Poi però ve lo mangiate voi.
- ASSEDIO: CONCIATORE: Trent'anni che il fosso puzza e danno la colpa a me. Stavolta, almeno, no.
- MATTINO: CONCIATORE: Gli scudi sono sulle mura e io torno alle mie pelli. La puzza la sento di nuovo, purtroppo.
- NOTTE: CONCIATORE: Ho finito l'ultimo scudo. All'alba lo porto io stesso sulle mura.
- DIGIUNO: CONCIATORE: Col digiuno non sento più nemmeno la puzza delle pelli. Qualcosa di buono ce l'ha.
- ULTIMATUM: CONCIATORE: Pelli per gli scudi, monsignore. Puzzano, ma fermano le frecce.

**Il Mugnaio**

- FESTA: MUGNAIO: Grano! Grano vero! Sentite che rumore fa la macina: è la musica più bella che conosco.
- FAME: MUGNAIO: La ruota gira a vuoto. La tengo in moto lo stesso: se si ferma, qualcuno si spaventa.
- ASSEDIO (se VALERIO_SCONFITTO): MUGNAIO: La ruota gira di nuovo leggera. Adesso mi manca solo il grano, monsignore.
- ASSEDIO: MUGNAIO: Con la pece nel fosso la ruota si impasta. La pulisco a mano, una pala alla volta.
- MATTINO: MUGNAIO: Le macine girano di nuovo. Fanno un gran rumore, e non mi è mai piaciuto tanto.
- NOTTE: MUGNAIO: Ho sentito l'acqua tornare nel canale del mulino. Domani le macine ripartono.
- DIGIUNO: MUGNAIO: Le macine sono ferme. Il vescovo ha chiesto silenzio, e il mulino fa troppo rumore.
- ULTIMATUM: MUGNAIO: Macino tutto il grano prima che chiudano le porte. Giorno e notte.

---

## Piazza Quaranta Martiri

**Il Lanaiolo** (sotto la loggia)

- FESTA: LANAIOLO: Ho dato trenta coperte a quelli che sono tornati. La lana fine, stavolta: hanno già punto abbastanza.
- FAME: LANAIOLO: Chi sta sulle mura ha freddo anche a mezzogiorno. È la fame, monsignore. Ma una coperta aiuta.
- ASSEDIO: LANAIOLO: Ai ragazzi di guardia do la lana più grezza. Punge: così non si addormentano.
- MATTINO: LANAIOLO: Il ragazzo di guardia mi ha riportato la coperta. Dentro ci aveva messo una mela.
- NOTTE: LANAIOLO: Ho dato l'ultima coperta a un ragazzo di guardia. Stanotte il freddo lo sento io.
- DIGIUNO: LANAIOLO: Ho steso la lana ad asciugare e nessuno la tocca. Col digiuno anche i ladri stanno a casa.
- ULTIMATUM: LANAIOLO: Faccio coperte di lana per le sentinelle. Sulle mura, di notte, fa un freddo che morde.

**Il Pastore**

- FESTA: PASTORE: Ho riportato le pecore al fosso. Hanno bevuto tutte. Loro lo sanno sempre prima di noi.
- FAME: PASTORE: Conosco i sentieri dietro la piana, monsignore. Le pecore ci passano di notte, in fila, senza lanterna.
- ASSEDIO: PASTORE: Le pecore al fosso non bevono più. Se ne sono accorte prima di noi.
- MATTINO: PASTORE: Col Campanone le pecore sono scappate per tutto il giardino. Le sto ancora contando.
- NOTTE: PASTORE: Ho contato le pecore tre volte. Ci sono tutte. Ora posso pregare anch'io.
- DIGIUNO: PASTORE: Le pecore mangiano l'erba dei giardini. Il digiuno vale per i cristiani, non per loro.
- ULTIMATUM: PASTORE: Ho portato il gregge dentro le mura. Le mie pecore non avevano mai visto una piazza.

**Il Macellaio**

- FESTA: MACELLAIO: Finalmente si rilavora! Non chiedetemi com'era, stare fermo. Tagliavo l'aria, monsignore.
- FAME: MACELLAIO: Mi portano i coltelli e mi chiedono di affilarli sottili. Per tagliare una fetta in otto, dicono.
- ASSEDIO: MACELLAIO: Carne non ce n'è. Affilo i coltelli degli altri, almeno tengo la mano.
- MATTINO: MACELLAIO: Il digiuno è finito e la bottega riapre. Il coltello si era quasi arrugginito.
- DIGIUNO: MACELLAIO: Bottega chiusa per il digiuno. È la prima volta che il mio coltello riposa.
- ULTIMATUM: MACELLAIO: Sale, sale e ancora sale. La carne salata si conserva per tutto l'assedio.

---

## San Pietro

**La Fornaia**

- FESTA: FORNAIA: Pane bianco, col sale, grande! Il primo l'ho bruciato perché piangevo. Il secondo è venuto bene.
- FAME: FORNAIA: Impasto con la crusca e un po' di pazienza. La pazienza è l'ingrediente che è rimasto.
- ASSEDIO: FORNAIA: Stessa farina, metà sale, pane più piccolo. Ma caldo: su quello non si risparmia.
- MATTINO: FORNAIA: Pane caldo, monsignore! Dopo tre giorni di digiuno me lo strappano dalle mani.
- NOTTE: FORNAIA: Ho riacceso il forno prima dell'alba. Chi torna troverà il pane caldo.
- DIGIUNO: FORNAIA: Il forno è spento. Tengo la brace sotto la cenere, così lo riaccendo in fretta.
- ULTIMATUM: FORNAIA: Faccio pane biscotto: duro come la pietra, ma si conserva un mese. Volete assaggiare?

---

## via XX Settembre

**Il Calzolaio**

- FESTA: CALZOLAIO: In piazza si balla da stamattina. Suole consumate ovunque! È il miglior giorno del mestiere.
- FAME: CALZOLAIO: Stanotte hanno lasciato le scarpe in fila davanti alle porte. Tutte. Non ho mai visto una cosa così.
- ASSEDIO: CALZOLAIO: Chi sta sulle mura cammina avanti e indietro tutta la notte. Le suole le rifaccio gratis.
- MATTINO: CALZOLAIO: Stamattina ho battuto forte col martelletto. Nessuno si è lamentato, anzi.
- NOTTE (se BORGO_DENTRO): CALZOLAIO: Ho cucito scarpe piccole tutta la notte. I bambini del borgo sono entrati scalzi.
- NOTTE: CALZOLAIO: Ho risuolato scarpe tutta la notte. Sulle mura si consumano in fretta.
- DIGIUNO: CALZOLAIO: Batto piano col martelletto, per non disturbare. La città vuole silenzio.
- ULTIMATUM: CALZOLAIO: Faccio suole doppie per chi sta sulle mura. Le pietre di Gubbio consumano tutto.

---

## Sant'Agostino

**L'Ortolana**

- FESTA: ORTOLANA: Ho già seminato, monsignore. Quello in fondo alla fila si chiama come voi. È il più storto.
- FAME: ORTOLANA: I cavoli sono finiti. L'ultimo l'ho salutato per nome, poi l'ho diviso in dodici.
- ASSEDIO: ORTOLANA: Di cavoli ne ho ancora dodici. Li conto tutte le mattine, e loro lo sanno.
- MATTINO: ORTOLANA: L'orto può aspettare. Oggi al convento si cucinano i miei cavoli, per tutti.
- NOTTE: ORTOLANA: Domani torno al mio orto, fuori dalle mura. Se c'è ancora un orto.
- DIGIUNO: ORTOLANA: Il digiuno non mi pesa. I miei cavoli li ho portati tutti al convento.
- ULTIMATUM: ORTOLANA: Raccolgo tutto, anche quello ancora verde. Meglio acerbo che in bocca ai perugini.

**Il Carbonaio**

- FESTA: CARBONAIO: Mille fuochi in una notte, e nemmeno una casa bruciata. Di mestieri come il mio ce n'è uno solo.
- FAME: CARBONAIO: Ho portato su le ultime fascine. Antonio le ha guardate una per una. Una me l'ha ridata: umida.
- ASSEDIO: CARBONAIO: Conosco l'odore della pece. Ci vuole un fuoco grande, e un posto dove nasconderlo.
- MATTINO: CARBONAIO: Il pane me l'hanno dato lo stesso, con le mani nere. Adesso è nero anche il pane.
- DIGIUNO: CARBONAIO: Sono nero di carbone da capo a piedi. Per fortuna col digiuno non devo toccare il pane.
- ULTIMATUM: CARBONAIO: Porto carbone per le forge e per scaldare la pece. Tutta la città brucia la legna del mio bosco.

---

## Sant'Andrea

**Il Carpentiere**

- FESTA: CARPENTIERE: Con la torre di Foligno ci faccio venti tavoli. Legno secco, bellissimo: dovrei ringraziarli.
- FAME: CARPENTIERE: Le travi di scorta sono finite tutte sulle mura. Dormo per terra: il letto era di rovere buono.
- ASSEDIO: CARPENTIERE: Preparo travi per puntellare le case. Spero che restino qui in mucchio.
- MATTINO: CARPENTIERE: La palizzata è sempre in piedi. Il mio nome l'ha già trovato un bambino.
- NOTTE: CARPENTIERE: La palizzata è finita. Ci ho inciso il mio nome in basso, dove non si vede.
- DIGIUNO: CARPENTIERE: Pianto i chiodi piano, per rispetto del silenzio. Ma la palizzata deve crescere lo stesso.
- ULTIMATUM: CARPENTIERE: Costruisco palizzate dietro le porte. Il legno fresco scricchiola, ma regge.

**Il Frecciaio**

- FESTA: FRECCIAIO: Le frecce avanzate le do ai bambini, senza punta. Ne ho avanzate tante. Non ci speravo.
- FAME: FRECCIAIO: Le penne sono finite, e anche le oche. Non fatemi dire in che ordine, monsignore.
- ASSEDIO: FRECCIAIO: Adesso le frecce partono davvero. Ne faccio cento al giorno, le oche non mi sopportano più.
- MATTINO: FRECCIAIO: Diecimila frecce, e stamattina non ne è servita nemmeno una. Meglio così.
- NOTTE: FRECCIAIO: Diecimila frecce pronte per le mura. Le ho contate una per una.
- DIGIUNO: FRECCIAIO: Le oche del quartiere mi guardano storto. Sanno che sono stato io a spennarle.
- ULTIMATUM: FRECCIAIO: Faccio frecce. Per le penne ho dovuto spennare tutte le oche del quartiere.

---

## Duomo e Palazzo Ducale

**Il Campanaro**

- FESTA: CAMPANARO: Ho suonato fino a non sentire più niente. Come dite? Più forte, monsignore! Sono felice!
- FAME: CAMPANARO: Con la mezza fetta tiro la corda in due tempi. Il Campanone ha pazienza, mi aspetta.
- ASSEDIO: CAMPANARO: Ci sento di nuovo, un poco. Dal campanile si sente tossire tutta la città.
- MATTINO: CAMPANARO: Ho suonato a lungo, più forte che potevo. Non sento niente, monsignore, ma sono contento.
- NOTTE: CAMPANARO: All'alba suonerò a festa o a martello. Speriamo a festa, monsignore.
- DIGIUNO: CAMPANARO: Le campane tacciono per il digiuno. Non avevo mai sentito la città così silenziosa.
- ULTIMATUM: CAMPANARO: Se attaccano, suono a martello: tre colpi, poi tre, poi tre. Ricordatevelo.

**Il Viandante**

- FESTA: VIANDANTE: La strada è aperta, potrei ripartire. Domani, magari. O dopo la corsa di domenica.
- FAME: VIANDANTE: Sulle mura mi hanno chiesto di dove sono. Ho detto: di qui. Mi è venuto da solo.
- ASSEDIO: VIANDANTE: Dovevo fermarmi una notte. Ormai ho un posto a tavola e un turno sulle mura.
- MATTINO: VIANDANTE: Volevo partire all'alba e sono rimasto in piazza a guardare. Non me ne pento.
- NOTTE: VIANDANTE: Quando riapriranno le porte riprenderò la strada. Ma racconterò a tutti di questa città.
- DIGIUNO: VIANDANTE: Digiuno anch'io. Per chi è in viaggio, saltare i pasti è normale.
- ULTIMATUM: VIANDANTE: Andavo a Roma in pellegrinaggio e mi hanno chiuso dentro Gubbio. Il Signore ha i suoi piani.

---

## Sala dei Consoli

**Il Notaio del Comune**

- FESTA: NOTAIO: Ho chiuso il registro dell'assedio. Sotto ho tirato due righe, dritte. Le più dritte della mia vita.
- FAME: NOTAIO: Nella colonna di quello che entra ho scritto «speranza». Non si somma, ma riempie la riga.
- ASSEDIO: NOTAIO: Scrivo il grano che entra e quello che esce. La colonna di quello che entra è bianca.
- MATTINO: NOTAIO: La pagina bianca adesso è piena. In fondo ho scritto: le chiavi sono rimaste qui.
- NOTTE: NOTAIO: Ho lasciato una pagina bianca nel registro. Domani ci scriverò com'è andata.
- DIGIUNO: NOTAIO: Ho scritto il voto del digiuno nel registro del Comune. Così nessuno potrà dimenticarlo.
- ULTIMATUM: NOTAIO: Scrivo i nomi di chi va a difendere le mura. Ho già riempito tre fogli.

**La Guardia della sala**

- FESTA: GUARDIA: I consoli sono tutti fuori a mangiare, monsignore. La sala, oggi, è di chi entra.
- FAME: GUARDIA: I consoli non discutono più. Stanno seduti e si guardano. Era meglio quando gridavano.
- ASSEDIO: GUARDIA: I consoli discutono fino a tardi. Io da qui sento tutto, e non dico niente.
- MATTINO: GUARDIA: I consoli sono tornati, stanchi ma dritti. La sala era come l'avevano lasciata.
- NOTTE: GUARDIA: I consoli sono sulle mura. Io resto qui a fare la guardia alla sala.
- DIGIUNO: GUARDIA: Niente pane neanche per le guardie. Ma resto in piedi lo stesso.
- ULTIMATUM: GUARDIA: Qui si entra con rispetto, monsignore. Per voi la porta è sempre aperta.

---

## Taverna del corso

**L'Avventore**

- FESTA: AVVENTORE: Alla salute! Di chi? Di tutti! Comincio dal vescovo, e poi vado in ordine di tavolo.
- FAME: AVVENTORE: Il vino scalda anche a stomaco vuoto. Anzi, di più: mi sento già a primavera.
- ASSEDIO: AVVENTORE: Il vino è sicuro, monsignore: è dell'anno scorso. Lo bevo solo per prudenza.
- MATTINO: AVVENTORE: Il bicchiere per farmi coraggio adesso lo bevo per festeggiare. Uno solo, lo giuro.
- NOTTE: AVVENTORE: Non bevo, sto qui per la compagnia. Al buio da solo non ci so stare.
- DIGIUNO: AVVENTORE: La taverna è chiusa per il digiuno, ma la panca è libera. Mi siedo e guardo il camino spento.
- ULTIMATUM: AVVENTORE: Un bicchiere per farmi coraggio, monsignore. Uno solo, lo giuro.

---

## Spezieria e ospizio

**Il Ricoverato dell'ospizio**

- FESTA: RICOVERATO: Stasera cantiamo in piazza, tutto l'ospizio. Io faccio sempre la voce bassa, ma forte.
- FAME: RICOVERATO: Mi hanno dato la fetta intera. Ho chiesto se avevo sbagliato fila. Dicono di no.
- ASSEDIO: RICOVERATO: Qui dentro tossiscono in tanti, ma la sera cantano lo stesso. Io faccio la voce bassa.
- MATTINO: RICOVERATO: Dalla finestra ho visto passare un cavallo al galoppo. Una volta correvo anch'io così.
- NOTTE: RICOVERATO: Valenza mi ha rimboccato la coperta. Alla mia età, pensate un po'.
- DIGIUNO: RICOVERATO: Digiuno anch'io, monsignore. Alla mia età si mangia poco comunque.
- ULTIMATUM: RICOVERATO: Dalla finestra vedo le tende dei nemici nella valle. Sono tante, ma le stelle sono di più.

---

## Bottega del carradore

**Il Garzone del carradore**

- FESTA: GARZONE: Mastro Rufino mi fa provare il carro, domenica. Da fermo, dice. Ma le redini me le dà!
- FAME: GARZONE: I cavalli mi guardano. Gli ho spiegato che la paglia è finita. Secondo me non ci credono.
- ASSEDIO: GARZONE: Mastro Rufino mi insegna a sentire se una botte è piena. Basta ascoltare le ruote.
- MATTINO: GARZONE: Stamattina le ruote cantavano davvero. O forse era il Campanone, non lo so.
- NOTTE: GARZONE: Mastro Rufino dorme accanto al carro. Dice che così nessuno glielo ruba.
- DIGIUNO: GARZONE: Ungo le ruote a stomaco vuoto. Il grasso lo guardo e basta.
- ULTIMATUM: GARZONE: Il mastro dice che le ruote fatte bene cantano. Io le sento solo cigolare.
