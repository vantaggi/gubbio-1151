# Gli amici di Cioti: battute d'ambiente

Copione v2, 3 novembre 2026. Fonte: `storia/NPC_AMICI.md` (Bibbia della storia v2). Stesso formato di [03_npc_ambiente.md](03_npc_ambiente.md): vince la prima riga che vale, dall'alto; una riga `(se BANDIERA)` sta sopra quella della stessa fase senza condizione.

**Nomi.** Nel gioco i nomi sono forme d'epoca dei soprannomi, riconoscibili solo a chi sa (tabella in `storia/NPC_AMICI.md`). **Genere e figura** li ho decisi io (Cioti, 3 nov 2026: «decidili tu»): gli amici sono uomini, le compagne donne, Nicoluccio un bambino. Sono modificabili: si cambia solo la figura o il nome. Due nomi cambiati da Cioti (3 nov 2026): il medico è **Vanni** (da Giovanni) e il custode delle carte è **Renzo** (da Lorenzo).

**Sant'Agostino.** Con `BORGO_DENTRO` gli NPC del borgo, nelle fasi DIGIUNO, NOTTE e MATTINO, stanno accampati in Sant'Andrea dietro Porta Romana; con `BORGO_FUORI` (anche se il giocatore non è passato da A1-05b) restano nel borgo. Andreuccio resta sempre fuori, sulla soglia.

**Interni** (4 nov 2026, pezzo INTC). Chi lavora in un edificio esplorabile sta dentro: le ultime cinque sezioni hanno il nome dell'interno (`tools/pittore_interni.py`). La bottega dei conti è quella del borgo, fuori Porta Romana: vale la regola qui sopra.

Regola di rispetto (approvata da Cioti): nessuno di loro è traditore, vigliacco o zimbello, nessuno muore in scena; Nicoluccio non è mai in pericolo.

---

## San Martino

**Ciaccio**, possidente e arciere. Luogo: sulle mura sopra la postierla. Figura: soldato con l'arco lungo. Con «Giustizia agli esuli» (D4) la sua battuta amara è in piazza, dentro E-01 (`02_bottaccione_epilogo.md`), e la riprende nel MATTINO.

- FESTA: CIACCIO: Ho piantato la prima vite nuova. Il buco l'ha scavato un Valmarcola. Bene, devo dire.
- FAME: CIACCIO: Della vigna si vedono i pali. Una vite però ha buttato una foglia. Una. L'ho contata stamattina.
- ASSEDIO (se CORRADO_PRESO): CIACCIO: Nove frecce, stanotte. La decima l'ho tenuta: è per il giorno della vigna.
- ASSEDIO: CIACCIO: Da quassù vedo la mia vigna, cavaliere. Ogni giorno ne vedo un po' meno.
- MATTINO (se GIUSTIZIA_OFFERTA): CIACCIO: Un giudizio per i Valmarcola non mi va giù. Ma l'arco resta dalla vostra parte.
- MATTINO: CIACCIO: Le chiavi non le abbiamo date. Per la vigna si vedrà: adesso dormo, con l'arco vicino.
- NOTTE: CIACCIO: Ho tirato tutta la notte. Domani si esce, vero, cavaliere?
- DIGIUNO: CIACCIO: Mio nonno quelle terre le ha prese con la spada. Ora le perdo pregando.
- ULTIMATUM: CIACCIO: Vedi quel fumo? È la mia vigna. Dammi dieci archi e ci vado.

**Giuliana**, maestra di canto, moglie di Ciaccio. Luogo: sulla soglia della chiesa di San Martino. Figura: popolana col salterio.

- FESTA: GIULIANA: Oggi i bambini hanno cantato a gola piena. Ho stonato io, dall'emozione. Non ditelo a Ciaccio.
- FAME: GIULIANA: Quando la pancia brontola cantiamo più forte. Copre tutto, monsignore, anche la paura.
- ASSEDIO: GIULIANA: I bambini cantano sottovoce, per non tossire. Non è così che gliel'ho insegnato.
- MATTINO: GIULIANA: I bambini adesso cantano forte. Nessuno ha il coraggio di dirgli di smettere.
- NOTTE: GIULIANA: Flaviano ha la canzone nuova. Io le ho trovato le note. Domani la sentirete.
- DIGIUNO: GIULIANA: I bambini cantano piano, come ha chiesto il vescovo. Piano, ma cantano.
- ULTIMATUM: GIULIANA: Ciaccio vuole uscire con dieci archi. Io gli ho nascosto le frecce.

**Flaviano**, cantore con la viella. Luogo: sul Ponte di San Martino. Figura: mercante con la viella.

- FESTA: FLAVIANO: La canzone adesso ha una strofa in più, monsignore. È quella dove tornano.
- FAME: FLAVIANO: Due corde della viella le ho date agli arcieri. Con le due che restano faccio ancora tutto il ritornello.
- ASSEDIO: FLAVIANO: Dal ponte il fosso sembra inchiostro. Ci scriverei una canzone, se non puzzasse.
- MATTINO: FLAVIANO: Il primo canto è finito. L'ultimo verso l'ha suonato il Campanone.
- NOTTE: FLAVIANO: Tre luci sul monte. Ecco la canzone nuova. Manca solo l'alba.
- DIGIUNO: FLAVIANO: C'è una canzone di undici anni fa, sui Valmarcola. Non la canto più.
- ULTIMATUM: FLAVIANO: Undici stendardi e un monte solo: la rima è facile, il finale no.

**Masio il Romano**, gabelliere romano bloccato in città. Luogo: casotto del pedaggio a Porta Metauro, con Nello. Figura: mercante con la fascia gialla e rossa.

- FESTA: MASIO: Ho fatto li conti: er pedaggio oggi non lo prendo a nessuno. Domani però sì, eh.
- FAME: MASIO: Sto dimagrendo che la fascia me gira due volte. A Roma pagherebbero, per una linea così.
- ASSEDIO: MASIO: Undici città qua fuori, e nessuna che paga er pedaggio. A Roma li mettevano in riga.
- MATTINO: MASIO: Er Campanone s'è sentito fino a qua. A Roma 'na campana così ce la sognamo.
- NOTTE: MASIO: Gualdo e Nocera vogliono solo er pedaggio. Gli fate lo sconto e tornano a casa.
- DIGIUNO: MASIO: Da fuori, Gubbio è quella che s'allarga. Da dentro, ve lo giuro, è più carina.
- ULTIMATUM: MASIO: A Roma 'sto grifo lo famo arrosto. Co' le patate no, che non ci stanno.

---

## Via dei Consoli

**Montano**, cavadenti e ritrattista, eugubino che lavora a Bergamo. Tornato per affari del mestiere (pinze e ferri dai fabbri eugubini), è rimasto chiuso dentro dall'assedio. Luogo: un banco all'aperto sotto le case di via dei Consoli (nessun edificio nuovo). Figura: mercante con le pinze alla cintura e una tavoletta dipinta. Galante con tutte, ma sempre con garbo: nessuna battuta lo mette in ridicolo.

- FESTA: MONTANO: Mangiano tutti torrone, monsignore. Domani avrò la fila fuori dal banco. Che bella giornata!
- FAME: MONTANO: Ho tolto un dente a un soldato, e mi ha chiesto indietro il dente. Ha fame davvero, monsignore.
- ASSEDIO: MONTANO: Con una fetta di pane al giorno i denti quasi non servono. Mi rovinate, monsignore.
- MATTINO: MONTANO: Stamattina in piazza gridavano tutti a bocca aperta. Quanti denti da cavare, monsignore!
- NOTTE: MONTANO: Stanotte ho ritratto le ragazze di guardia. Tutte più belle del Grifo, s'intende.
- DIGIUNO: MONTANO: A Bergamo cavo denti da dieci anni. Qui li cavo gratis, finché dura l'assedio.
- ULTIMATUM: MONTANO: Torno da Bergamo per comprare pinze nuove e trovo undici eserciti. Gubbio sa accogliere.

---

## Piazza Quaranta Martiri

**Giordano**, fontaniere. Luogo: vasca del fontaniere. Figura: anziano con secchio e corda, senza barba bianca. Nota: la battuta del DIGIUNO imposta `INDIZIO_ACQUA`; è anche il terzo indizio di Q-SP01.

- FESTA: GIORDANO: Il fosso è limpido, la vasca è piena. Ho bevuto un bicchiere di vino, e mi è sembrato strano.
- FAME: GIORDANO: Dietro il campo c'è una sorgente, sulla costa. Da lì si vede tutto e nessuno vi vede: d'estate ci dormo.
- ASSEDIO: GIORDANO: La vasca è pulita, la assaggio io ogni ora. Nel fosso non ci metto neanche il bastone.
- MATTINO: GIORDANO: La vasca è piena fino all'orlo. Vengono tutti a bere, e io conto i secchi.
- NOTTE: GIORDANO: L'acqua è tornata su, due spanne giuste. Non so chi è stato, ma gli offro da bere.
- DIGIUNO: GIORDANO: Stanotte la vasca è calata di due spanne. Da qualche parte il condotto perde.
- ULTIMATUM: GIORDANO: Quest'acqua viene dal Bottaccione, tre miglia di pietra. Dolce come il latte.

---

## San Pietro

**Febo**, costruttore di congegni e tamburino. Luogo: ai piedi del campanile di San Pietro. Figura: soldato col tamburo.

- FESTA: FEBO: Ho sfondato il tamburo, monsignore. Al quarto rintocco del Campanone. Ne è valsa la pena.
- FAME (se PORTA_TENUTA): FEBO: Tolgo la pelle dal tamburo, la sera. Se resta lì, qualcuno prima o poi se la mangia.
- FAME: FEBO: Un colpo vuol dire tutto bene, due vuol dire sasso. Adesso li so fare tutti e due.
- ASSEDIO: FEBO: Di notte batto piano sul tamburo. Un colpo: tutto bene. Due non li ho ancora dati.
- MATTINO: FEBO: Il Campanone ha chiamato e San Pietro ha risposto. Avevo dato la mia parola.
- NOTTE: FEBO: All'alba, se il Campanone chiama, San Pietro risponde. Parola.
- DIGIUNO: FEBO: Campane mute per tre giorni. Le dita mi tremano da sole.
- ULTIMATUM: FEBO: Senti i tamburi? Tre colpi e una pausa: sono di Foligno.

**Giambono**, cavatore e balestriere. Luogo: sulle mura di San Pietro. Figura: soldato con la balestra. Nota: la battuta del DIGIUNO imposta `INDIZIO_ROCCIA`.

- FESTA: GIAMBONO: Ho ricontato le pietre del monte, monsignore: ci sono tutte. Oggi porto Aurelia a vedere il panorama.
- FAME (se PORTA_TENUTA): GIAMBONO: Dalla mia cava parte un sentiero che gira dietro la piana. Ci passa un uomo alla volta, ma ci passa.
- FAME: GIAMBONO: Ha fatto «toc». Se faceva «crac» era un altro discorso. È calcare buono, monsignore.
- ASSEDIO (se VALERIO_SCONFITTO): GIAMBONO: Il fumo giallo non c'è più, e la grotta è ancora in piedi. È roccia buona, l'ho sempre detto.
- ASSEDIO: GIAMBONO: Dalle grotte sopra la gola esce un fumo giallo. La roccia non fuma: lassù c'è qualcuno.
- MATTINO: GIAMBONO: Cecco dice che l'araldo lo prendeva da lontano. Io lo prendevo da più lontano.
- NOTTE: GIAMBONO: Il frate dice che con la balestra non si tira ai cristiani. Ai perugini, però, sì.
- DIGIUNO: GIAMBONO: La pietra nera della gola si sbriciola come pane secco. Lì scava chiunque.
- ULTIMATUM: GIAMBONO: Cecco della postierla dice che tira meglio lui. Cecco dice tante cose.

**Ricciardo**, interprete dell'abate. Luogo: chiostro dell'abbazia di San Pietro. Figura: mercante con tavoletta di cera e stilo. Nota: una qualunque sua battuta imposta `RICCIARDO_ASCOLTATO`.

- FESTA: RICCIARDO: Ho tradotto la pace, monsignore. È venuta corta. Le cose belle, in latino, sono sempre corte.
- FAME: RICCIARDO: Stanotte nel campo parlavano in undici dialetti. Dicevano tutti la stessa cosa: voglio andare a casa.
- ASSEDIO (se CORRADO_PRESO): RICCIARDO: Nel campo adesso parlano piano. Quando i soldati parlano piano, i conti non tornano.
- ASSEDIO: RICCIARDO: Di notte ascolto il campo. Sento Perugia, sento Spoleto. E due che parlano come voi.
- MATTINO: RICCIARDO: L'araldo ha detto una parola sola, andando via. Quella, monsignore, non ve la traduco.
- NOTTE: RICCIARDO: La Rosa d'Argento ce la donò Perugia, in un anno di pace. L'abate se lo ricorda.
- DIGIUNO: RICCIARDO: I soldati di Gualdo cantano che il soldo non arriva. In tre dialetti.
- ULTIMATUM: RICCIARDO: Ho tradotto molte lettere, oggi. Di chi, monsignore, non chiedetemelo.

**Aurelia**, maestra dei fanciulli, fidanzata di Giambono. Luogo: chiostro dell'abbazia. Figura: popolana con un libro.

- FESTA: AURELIA: Oggi niente scuola. Hanno scritto da soli «festa», sul muro dell'abbazia. Senza errori: non li cancello.
- FAME: AURELIA: Oggi abbiamo scritto «pane». Uno ha chiesto se poteva mangiare la lavagna.
- ASSEDIO: AURELIA: I bambini hanno scritto «sete». L'abbiamo cancellata, e abbiamo scritto «pozzo».
- MATTINO: AURELIA: Stamattina i bambini hanno scritto «campana». Con quel rumore era facile.
- NOTTE: AURELIA: Ho insegnato una parola nuova: «alba». La scrivono tutti, storta ma la scrivono.
- DIGIUNO: AURELIA: I bambini sono nel chiostro. Imparano le lettere, così non sentono i tamburi.
- ULTIMATUM: AURELIA: Giambono dice che tira meglio di Cecco della postierla. Io dico che parlano meglio di come tirano.

**Leonora**, tiene i turni di guardia, fidanzata di Febo. Luogo: torre della porta di San Pietro. Figura: popolana col rotolo dei turni.

- FESTA: LEONORA: Nel rotolo dei turni oggi c'è scritto: nessuno. L'ho riletto più volte, e mi piace sempre.
- FAME: LEONORA: Il turno di stanotte ha nove nomi e dodici posti. Tre posti li fa Febo, correndo.
- ASSEDIO: LEONORA: Due ore sulle mura e quattro di sonno. Nessuno dorme, ma il turno è scritto bene.
- MATTINO: LEONORA: Ho mandato a dormire chi ha vegliato. Poi toccherebbe a me, ma chi li conta?
- NOTTE: LEONORA: Tutti al loro posto, stanotte. Anche quelli che avevano la febbre. Contati.
- DIGIUNO: LEONORA: Un pellegrino si era messo nei turni di guardia. Mai visto alla torre. Strano.
- ULTIMATUM: LEONORA: Febo al tamburo, Giambono sulle mura, gli altri a turno. Il ruolo è fatto.

---

## Sant'Agostino (fuori Porta Romana)

**Renzo**, custode delle carte della pieve. Luogo: cella delle carte nella chiesa. Figura: frate senza tonsura, con un rotolo. Nota: la battuta del DIGIUNO imposta `INDIZIO_CARTA`.

- FESTA: RENZO: Ho rimesso a posto la pagina dei Valmarcola. Era raschiata: l'ho riscritta. Firmata, stavolta.
- FAME: RENZO: La fame ce l'ho sulle carte, monsignore: del 1140 manca una pagina, e la cercavo proprio stanotte.
- ASSEDIO: RENZO: Cerco chi ha preso il disegno del condotto. Manca la firma, e la firma si mette sempre.
- MATTINO: RENZO: Ho scritto l'ora in cui ha suonato il Campanone. Fra cent'anni qualcuno vorrà saperla.
- NOTTE: RENZO: Le carte le ho salvate tutte. Ne manca una sola: il disegno del condotto.
- DIGIUNO: RENZO: Manca il disegno del condotto. L'avevano chiesto i canonici del Duomo, e non è più tornato.
- DIGIUNO: RENZO: Ho visto il sigillo dei consoli su una lettera in uscita. Non era per il papa.
- ULTIMATUM: RENZO: Guardate: un gioco inciso nella pietra dai romani. Mille anni, e ancora si gioca.

**Valeriana**, guardia di ronda del borgo, fidanzata di Renzo. Luogo: strada verso Porta Romana. Figura: popolana con lanterna e bastone.

- FESTA: VALERIANA: Ho fatto la ronda con la lanterna scoperta. Che bella strada: non l'avevo mai vista tutta.
- FAME: VALERIANA: Stanotte ho trovato uno che rubava pane. L'ho accompagnato a casa. Il resto non lo scrivo.
- ASSEDIO (se ILARIO_SCOPERTO): VALERIANA: Di notte lo salutavo, e lui salutava me. La lanterna, adesso, la tengo scoperta.
- ASSEDIO (se RINALDO_INCONTRATO): VALERIANA: Il canonico di quella notte? Lucerna bassa e passo svelto. Un vecchio, per me, non era.
- ASSEDIO: VALERIANA: Faccio la ronda con la lanterna coperta. Così vedo prima io chi gira al buio.
- MATTINO: VALERIANA: Giro finito, lanterna spenta. Renzo scrive ancora: qualcuno gli dica che è giorno.
- NOTTE: VALERIANA: Stanotte ho visto un canonico andare verso il monte, da solo. A quest'ora, che ci fa?
- DIGIUNO: VALERIANA: Botteghe chiuse anche nel borgo. Renzo, quel rotolo lo leggi domani.
- ULTIMATUM: VALERIANA: Bando dei consoli: chi ha un carro lo porti a Porta Romana. Subito.

**Ragnetto**, lavorante della calcara. Luogo: la calcara (edificio nuovo). Figura: soldato senza elmo, braccia nude, trave in spalla.

- FESTA: RAGNETTO: La casa di Antonio l'ho intonacata io. Gli ho lasciato una pietra scoperta: così sembra una grotta.
- FAME: RAGNETTO: Una trave su una spalla sola, oggi, non la tengo. Allora la portiamo in due: si chiacchiera, almeno.
- ASSEDIO (se SEGRETO_ANTONIO): RAGNETTO: Stamattina hanno lasciato un ciocco di legna davanti alla porta di Antonio. Senza dire chi.
- ASSEDIO: RAGNETTO: Chi bolle la pece si brucia le mani anche lui. Lo so io, che lavoro con la calce.
- MATTINO: RAGNETTO: Questa trave la porto dove serve. Dopo una notte così, le braccia non le sento più.
- NOTTE (se BORGO_FUORI): RAGNETTO: Il fuoco ha preso la calcara. La calce no: quella non brucia, è già bruciata.
- NOTTE: RAGNETTO: Un muratore una volta vi buttò nella calce, e voi l'avete perdonato. Io non ci riuscirei.
- DIGIUNO: RAGNETTO: Mia nonna diceva che il fuoco nel borgo, vent'anni fa, ci salvò tutti. Non ne parlava volentieri.
- ULTIMATUM: RAGNETTO: Datemi un'ora e questa trave sta sulle mura. Due, se ci metto la calce.

**Andreuccio**, miliziano di Porta Romana. Luogo: fuori Porta Romana. Figura: soldato con lo scudo col monte bianco.

- FESTA: ANDREUCCIO: Porta Romana è aperta e io non so dove mettermi. Mi hanno dato una sedia. Sto in mezzo.
- FAME: ANDREUCCIO: Di notte dormo dentro, monsignore. Di giorno torno qui fuori: la porta va guardata da davanti.
- ASSEDIO (se BORGO_DENTRO): ANDREUCCIO: Dentro dormono uno sull'altro. Io resto qui fuori: c'è aria, e si vede bene.
- ASSEDIO (se BORGO_ACCOLTO): ANDREUCCIO: Sono entrato per ultimo e mi sono seduto. Erano giorni che non mi sedevo.
- ASSEDIO: ANDREUCCIO: Dieci case e una chiesa, tutte ancora in piedi. Le conto prima di dormire.
- MATTINO: ANDREUCCIO: Il Campanone ha suonato anche per noi del borgo. Da qui si sentiva benissimo.
- NOTTE (se BORGO_DENTRO): ANDREUCCIO: Dormono tutti dentro. Io resto fuori: la mia porta è questa.
- NOTTE (se BORGO_FUORI): ANDREUCCIO: Hanno bruciato tre case. Ne abbiamo salvate dieci. Ho contato.
- DIGIUNO: ANDREUCCIO: Porta Romana è mia finché c'è luce. Poi è di Dio, e un po' anche mia.
- ULTIMATUM: ANDREUCCIO: Le mura qui sono basse. Il borgo è ancora più basso, monsignore.

---

## Duomo e Palazzo Ducale

**Milia**, miniatrice del capitolo dei canonici, sorella di Ciotto e di Michelino (Milena, sorella di Cioti, studia storia dell'arte: aggiunta da Cioti il 4 nov 2026). Luogo: davanti alla casa dei canonici, dove c'è lo scrittoio. Figura: bassa, mora, capelli lunghi, la tavoletta e il pennello; porta le «pietre da leggere», due lenti di berillo che le ha molato il fratello (gli occhiali veri arriveranno un secolo dopo: qui sono un'invenzione di Michelino, scelta di gioco).

- FESTA: MILIA: Vi ho dipinti tutti e tre, monsignore. Antonio dice che la barba è troppo pulita. La sporco domani.
- FAME: MILIA: I colori sono finiti, restano il bianco e il nero. Ci si fa ancora parecchio, se la mano è buona.
- ASSEDIO (se ILARIO_SCOPERTO): MILIA: Nel registro non si raschia più. Se un nome cambia, scrivo quello nuovo accanto al vecchio.
- ASSEDIO: MILIA: Il nero lo compro sempre a caro prezzo. Oggi bastava intingere il pennello nel fosso.
- MATTINO: MILIA: Il drappo l'ho già disegnato. Per quel rosso finirò tutto il vermiglio.
- NOTTE: MILIA: Nell'angolo del foglio ho dipinto il monte con tre lumi. Piccoli, ma chi guarda li vede.
- DIGIUNO: MILIA: Queste lenti le ha molate Michelino da due berilli. Ci vedo fino al pelo del pennello.
- ULTIMATUM: MILIA: Disegno ogni chiesa, pietra per pietra. Se bruciano, qualcuno saprà com'erano.

---

## Sant'Andrea

**Michelino**, garzone di macchine, fratello di Ciotto e di Milia (Michele, fratello di Cioti, studia ingegneria informatica e robotica ed è appassionato di Zelda: aggiunto da Cioti il 4 nov 2026). Luogo: sulle mura di Sant'Andrea, accanto alla torre. Figura: berretto verde, un ingranaggio in mano. L'omaggio è discreto: il berretto verde e i tre triangoli d'oro.

- FESTA: MICHELINO: La catasta con la cordicella ha funzionato! Antonio mi ha dato la mano. Non me la lavo più.
- FAME: MICHELINO: Ho fatto un mulino piccolo per macinare le briciole. Funziona benissimo. Mancano le briciole.
- ASSEDIO: MICHELINO: Faccio una carrucola che cala un secchio senza rumore. Per ora fa «gnic», ma piano.
- MATTINO: MICHELINO: Il drappo è sceso giù in un fiato. Chi ha fatto quella carrucola lo voglio conoscere.
- NOTTE: MICHELINO: Un giorno farò un uomo di legno che cammina da solo. Stanotte mi basta che giri la ruota.
- DIGIUNO: MICHELINO: Sulla mia ruota ho inciso tre triangoli d'oro. Saggezza, forza e coraggio, diceva la nonna.
- ULTIMATUM: MICHELINO: Ogni dente di questa ruota l'ho disegnato io. Ciotto dice che conto male: lui conta i denari.

---

## Taverna del corso

**Padellino**, oste. Luogo: taverna del corso, verso Sant'Andrea (edificio nuovo). Figura: mercante col fiasco e il grembiule. Nota: le tre righe «se non INDIZIO_...» sono l'aiuto: dicono dove cercare l'indizio che manca.

- FESTA: PADELLINO: Oggi offre la casa! Finché ce n'è. E oggi, monsignore, ce n'è: entrate, entrate!
- FAME: PADELLINO: Il menu di oggi è brodo di pentola. La pentola è ottima, monsignore: ha dentro quindici anni.
- ASSEDIO (se VALERIO_SCONFITTO): PADELLINO: Il bicchiere offerto vale ancora. E adesso lo posso anche annacquare senza paura.
- ASSEDIO: PADELLINO: Cercate chi sporca il fosso? Sentite Rufino e Giambono: guardano sempre verso la gola.
- MATTINO: PADELLINO: Taverna aperta, monsignore! Il primo bicchiere lo offro io, come avevo promesso.
- NOTTE: PADELLINO: All'alba riapro. Il primo bicchiere lo offro io, a chi torna dalle mura.
- DIGIUNO (se non INDIZIO_CARTA): PADELLINO: Renzo cercava una carta e non la trovava. Renzo non perde mai niente.
- DIGIUNO (se non INDIZIO_ACQUA): PADELLINO: Giordano stamattina guardava la vasca come si guarda un malato.
- DIGIUNO (se non INDIZIO_ROCCIA): PADELLINO: Giambono dice che certe pietre non reggono. Chiedetegli quali.
- DIGIUNO: PADELLINO: Taverna chiusa, voci aperte. Dicono che al Bottaccione l'acqua ha cambiato colore.
- ULTIMATUM: PADELLINO: Monsignore! Il solito? Ah no, oggi niente vino. Allora il solito di domani.

---

## Spezieria e ospizio

**Gabrione**, speziale, ritrae tutto a carboncino. Luogo: spezieria e ospizio (edificio nuovo). Figura: figura nuova: una testa più alta, pelata, carboncino in mano.

- FESTA: GABRIONE: Fermi tutti! Una piazza intera che ride, non l'ho mai fatta. Mi servirà un foglio più grande.
- FAME: GABRIONE: Ho finito il carboncino. Adesso uso il fondo della padella: per quello che ci cuoce, è pulito.
- ASSEDIO (se CORRADO_PRESO): GABRIONE: Aceto, miele e malva, tiepido. La scrivo col nome di chi l'ha data: è giusto così.
- ASSEDIO (se ILARIO_SCOPERTO): GABRIONE: Il canonico del ritratto era lui. Gli ho rifatto i sandali: adesso sono solo sandali.
- ASSEDIO (se RINALDO_INCONTRATO): GABRIONE: Quel canonico? Ho finito il carboncino sui sandali. Neri così ne ho visti solo ai vostri.
- ASSEDIO: GABRIONE: Ho ritratto il fosso. Un foglio tutto nero: mai finito un disegno così in fretta.
- MATTINO: GABRIONE: Stamattina ho finito il carboncino. Avevano tutti una faccia da ritratto.
- NOTTE: GABRIONE: Ho ritratto chi passava stanotte. Uno aveva l'abito da canonico.
- DIGIUNO: GABRIONE: Quest'acqua sa di veratro, l'elleboro bianco. Agnese lo sa curare.
- ULTIMATUM: GABRIONE: Fermi un momento. Così. Vi ritraggo, che domani chissà.

**Valenza**, tiene l'ospizio dei poveri e dei matti, moglie di Gabrione. Luogo: spezieria e ospizio. Figura: popolana col grembiule e la ciotola.

- FESTA: VALENZA: Stanotte non ha tossito nessuno. Sono rimasta sveglia lo stesso, a sentire il silenzio.
- FAME: VALENZA: All'ospizio mangiano per primi, l'ha deciso Guido. Non glielo dite, ma l'ho abbracciato.
- ASSEDIO (se VALERIO_SCONFITTO): VALENZA: Stanotte hanno dormito tutti e cinque. Il più piccolo ha contato fino a venti.
- ASSEDIO: VALENZA: Di notte sento tossire i bambini, uno per uno. Ormai li riconosco anche al buio.
- MATTINO: VALENZA: Oggi c'è il pane per tutti. Qualcuno ha cantato, e non era nemmeno uno dei miei matti.
- NOTTE (se PANE_DATO): VALENZA: Una popolana mi ha portato mezza crescia per gli altri. Gliel'avete data voi?
- NOTTE: VALENZA: Gabrione ha ritratto anche me, stanotte. Dice che ho la faccia dell'alba.
- DIGIUNO: VALENZA: Il pane dei poveri basta per oggi. Domani lo dividiamo per due.
- ULTIMATUM: VALENZA: Tano dice che i matti veri stanno fuori le mura. Qui ci sono solo i miei.

---

## Bottega dei conti e dei congegni

**Ciotto**, maestro dei conti e giocatore di tavola. Luogo: bottega dei conti e dei congegni (edificio nuovo). Figura: mercante col tavoliere sotto il braccio.

- FESTA: CIOTTO: Partita finita, monsignore. Con poche pedine e giocando bene. E adesso, la rivincita chi la vuole?
- FAME: CIOTTO: Ho giocato la mia mezza fetta a tavola, e l'ho vinta. Poi l'ho data a chi aveva perso.
- ASSEDIO: CIOTTO: A filetto chi ha poche pedine gioca più attento. Noi ne abbiamo poche, monsignore.
- MATTINO: CIOTTO: La vostra mossa l'avete fatta, monsignore. Adesso tocca a loro. A filetto funziona così.
- NOTTE (se BORGO_DENTRO): CIOTTO: Ho salvato il tavoliere e le pedine. Tutte tranne una: l'ha mangiata un mulo.
- NOTTE (se BORGO_FUORI): CIOTTO: La bottega l'hanno rovesciata. Il tavoliere l'avevo sotto il mantello.
- DIGIUNO: CIOTTO: Niente pane, niente vino. Una partita a filetto, almeno?
- ULTIMATUM: CIOTTO: Undici contro uno? In tre mosse la vinco, se le pedine stanno ferme.

**Fazio**, maestro di congegni e d'opera (l'argano di Porta Romana è suo), e suona la chiarina, la tromba lunga dei cortei. Luogo: bottega dei conti e dei congegni. Figura: mercante con una grande chiave. Entrando nella sua bottega si sente il suo segnale di chiarina (brano `fazio` dell'audio).

- FESTA: FAZIO: Ho suonato la chiarina dall'alto di Porta Romana. L'argano si è mosso da solo: era d'accordo.
- FAME: FAZIO: L'argano lo ungo col grasso delle candele. Se la porta resta zitta, dormiamo meglio tutti.
- ASSEDIO: FAZIO: Ho messo un chiavistello in più all'argano. Per aprire Porta Romana ora servono due uomini.
- MATTINO: FAZIO: L'avete sentita la chiarina, in mezzo alle campane? Ero io, con tutto il fiato che ho.
- NOTTE (se BORGO_FUORI): FAZIO: Serrature e chiavi le ho salvate tutte. Domani rimetto in piedi la bottega.
- NOTTE: FAZIO: Ho unto i cardini e pulito la chiarina. All'alba, se serve, suono io il segnale.
- DIGIUNO: FAZIO: La porta si apre e si richiude in un fiato. L'argano l'ho fatto io.
- ULTIMATUM: FAZIO: Se tirate questa leva, la porta scende. Se non la tirate, no. Facile.

**Lauretta**, maestra dei numeri, moglie di Fazio. Luogo: bottega di famiglia. Figura: popolana con la tavoletta dei conti.

- FESTA: LAURETTA: I conti tornano. Non succedeva da sei giorni. Mi viene quasi da rifarli storti.
- FAME: LAURETTA: Ho diviso duecento fette per mille persone. Il resto della divisione, monsignore, siamo noi.
- ASSEDIO (se BORGO_DENTRO): LAURETTA: Settanta fette in più al giorno. Le taglio sottili, ma le taglio tutte uguali.
- ASSEDIO (se BORGO_ACCOLTO): LAURETTA: Siamo dentro tutti e settanta. Stanotte ho chiuso i conti e ho dormito, monsignore.
- ASSEDIO: LAURETTA: Il grano del borgo ormai lo conto a chicchi. Per Nicoluccio è un buon esercizio.
- MATTINO: LAURETTA: Ho rifatto i conti stamattina. Il grano è quello di ieri, la gente ha un'altra faccia.
- NOTTE (se BORGO_FUORI): LAURETTA: Stanotte eravamo nella pieve, con Renzo e le carte. Nicoluccio ha dormito tutta la notte.
- NOTTE: LAURETTA: Nicoluccio dorme sulle pedine di Ciotto. Prima le ha contate: ne manca una.
- DIGIUNO (se BORGO_DENTRO): LAURETTA: Sei giorni di grano, per tutti. Li ho contati tre volte: bastano, se nessuno ruba.
- DIGIUNO (se BORGO_FUORI): LAURETTA: Sette giorni di grano, dentro. Per noi del borgo, quello che c'è nella madia.
- DIGIUNO: LAURETTA: Ho rifatto il conto tre volte. Col borgo dentro, sei giorni di grano. Senza, sette.
- ULTIMATUM: LAURETTA: Nel borgo siamo settanta bocche. Se entriamo tutti, il grano dura un giorno in meno.

**Nicoluccio**, bambino, figlio di Lauretta e Fazio. Luogo: con Lauretta. Figura: figura nuova: bambino.

- FESTA: NICOLUCCIO: Ho contato i fuochi sui monti, ieri notte. Mille! Poi mi sono addormentato, ma erano di più.
- FAME: NICOLUCCIO: Ho contato le mie costole! Sono di più di quelle di papà. Lui dice che le sue sono nascoste.
- ASSEDIO: NICOLUCCIO: So contare fino a cento. Le tende sono di più, allora ricomincio da capo.
- MATTINO: NICOLUCCIO: Ho contato i colpi del Campanone. Poi sono finiti i numeri.
- NOTTE: NICOLUCCIO: Ho visto tre luci sul monte. Le ho contate: sono tre.
- DIGIUNO: NICOLUCCIO: Ciotto mi ha insegnato il filetto. Gli ho vinto tre volte. Quasi.
- ULTIMATUM: NICOLUCCIO: Mamma dice che undici è più di dieci. Io lo sapevo già.

---

## Bottega del carradore

**Mastro Rufino**, carradore: costruisce e prepara i carri da corsa e da traino. Luogo: bottega del carradore (edificio nuovo). Figura: mercante con una ruota cerchiata di ferro. Nota: la battuta del DIGIUNO imposta `RUFINO_ASCOLTATO`.

- FESTA: RUFINO: Domenica si corre, monsignore! Ho già cambiato la ruota. Antonio ha detto che fa il giudice, da terra.
- FAME: RUFINO: Il carro è pronto, manca solo dove andare. I cavalli hanno mangiato la mia sedia di paglia.
- ASSEDIO (se CORRADO_PRESO): RUFINO: Dal passo a Porta Metauro senza toccare il freno. Non ce l'ho mai messo, il freno.
- ASSEDIO (se VALERIO_SCONFITTO): RUFINO: I carri di Cagli sono ripassati, verso casa. Botti vuote: si sente dalle ruote.
- ASSEDIO: RUFINO: Di notte passano carri su per la gola, carichi di botti. Vanno piano: sono piene.
- MATTINO: RUFINO: L'araldo è scappato a cavallo. Con un carro dei miei sarebbe già a Perugia.
- NOTTE: RUFINO: Finito l'assedio, si rifà la corsa dei carri giù per la piana. Il mio è già unto.
- DIGIUNO: RUFINO: Dicono che Corrado di Spoleto ha il ferro stregato. Storie: col calore ogni ferro si apre.
- ULTIMATUM: RUFINO: Undici eserciti e nemmeno un carro decente. Il mio arriva a Perugia prima di loro.

---

## Casa del medico

**Vanni**, medico, studioso di assedi. Luogo: casa del medico (edificio nuovo). Figura: anziano con la borsa del medico, senza barba bianca.

- FESTA: VANNI: Aggiungo una riga ai miei libri: assedio finito senza saccheggio. Non trovo nessun altro esempio.
- FAME: VANNI: Nei miei libri è scritto: al quinto giorno cede la città, o cede chi la assedia. Non dice come si sa prima.
- ASSEDIO: VANNI: Nei miei libri è scritto: chi non riesce a entrare, sporca l'acqua. Speravo si sbagliassero.
- MATTINO: VANNI: Nei miei libri chi assedia conta sulla paura. Stamattina ha sbagliato i conti.
- NOTTE: VANNI: Undici eserciti mangiano la piana in due settimane. Monaldo ha fretta.
- DIGIUNO: VANNI: Nel 1140 cacciammo i Valmarcola. Chi è cacciato prima o poi torna.
- ULTIMATUM: VANNI: Cento assedi ho studiato. Novanta finiscono con la fame, gli altri peggio.
