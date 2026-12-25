# Atto III: Le porte

Scaletta: `storia/ATTO_III_SCALETTA.md` nella cartella del progetto. Formato nel [README](README.md). Come l'Atto II, il gioco recita queste scene solo se la ROM è compilata per arrivarci (`storia::SCENE_APERTE`).

| Scena | Area | Cosa succede | Bandiera alla fine |
| :-- | :-- | :-- | :-- |
| A3-01 | Piazza Grande | Il grano finisce; Guido decide da solo | `ATTO_III_INIZIATO` |
| A3-01b | Sant'Andrea | La scala delle mura | |
| A3-02 | Le mura di Porta Romana | La torre di legno | `TORRE_BRUCIATA` |
| A3-04 | Le mura di Porta Romana | I Gemelli | `GEMELLI_VINTI` |
| A3-06 | Teatro Romano | La Flaminia (D7) | `PEDAGGIO_DIVISO` o `GRANO_PROMESSO` |
| A3-05 | San Martino, di notte | Porta Metauro, Rinaldo | `PORTA_TENUTA` |
| A3-07 | Piazza Grande, la sera | La piazza chiede, Ubaldo non sa | `PROCESSIONE` |
| A3-07b | Duomo, di notte | Tre candele | |
| A3-08 | Monte Ingino, di notte | I fuochi sui monti | `FUOCHI_ACCESI` |
| A3-08b | Teatro Romano, di notte | Senza rumore | |
| A3-09 | Il campo nella nebbia | Si entra senza rumore | `CAMPO_ENTRATI` |
| A3-10 | Il campo di Monaldo | Il Grifo di Sangue | `MONALDO_VINTO` |
| A3-11 | Il campo di Monaldo | Le porte (D8) | `PORTE_APERTE` o `GIUDIZIO_PROMESSO` |
| A3-12 | San Martino | Si rientra | |
| A3-12b | Piazza Grande | Il pane e il Campanone | `GUBBIO_SALVA` |
| E-03 | schermo intero | L'ultima vetrata | `CRONACA_FINITA` |

---

## A3-01 · Metà di metà

| | |
| :-- | :-- |
| Luogo | Piazza Grande, sotto il portone dei Consoli |
| Condizione | `ATTO_II_COMPLETATO` |
| Imposta | `ATTO_III_INIZIATO`, fase NPC = FAME |

Regia: la fila per il pane gira intorno alla piazza. Nessuno spinge: sono troppo stanchi.

- AREA: Gubbio, Piazza Grande. Il quarto giorno d'assedio.
- GUIDO (preoccupato): Due giorni, monsignore. Poi nei sacchi restano i sacchi.
- ANTONIO (calmo): Mezza fetta. Domani mezza di mezza. Alla fine ci danno la fame del pane.

Se `BORGO_DENTRO`:

- LAURETTA: Quelli del borgo hanno portato la farina loro, console. L'ho contata due volte: è nel mucchio.

Altrimenti:

- LAURETTA: Quelli del borgo sono entrati con la farina sulle spalle, console. È già nel mucchio.

Poi, per tutti:

- GUIDO (preoccupato): Ho deciso una cosa, e l'ho decisa da solo. La fetta intera va ai vecchi e ai bambini.
- GUIDO (preoccupato): Ai soldati, metà.
- UBALDO (preoccupato): Ai soldati? Guido, sono loro che tengono le mura.
- GUIDO (deciso): Lo so. Ma un soldato con la fame resta in piedi due giorni. Mio padre no.
- GIORGIO (preoccupato): Padre... stavolta ha ragione lui.
- UBALDO (calmo): Stavolta sì. E io stavo per dirgli di no.

Se `LETTERA_SVELATA`:

- CIACCIO: Metà ai soldati. E la vostra fetta, console, dov'è?
- GUIDO (calmo): Eccola. Falla passare: comincia tu.
- CIACCIO: ...Tenetela. Volevo solo vedere se me la davate.

Altrimenti:

- CIACCIO: Metà ai soldati. E sia. Però qualcuno, prima o poi, mi dirà com'è cominciata.
- GUIDO (preoccupato): Prima o poi, Ciaccio.

Poi, per tutti:

- FEBO: Monsignore! Da Porta Romana si vede una torre. E cammina!
- ANTONIO (preoccupato): Le torri stanno ferme. È la cosa migliore che hanno.
- FEBO: Questa no! È di legno, ha le ruote, ed è più alta delle mura!
- UBALDO (deciso): Allora la guardiamo dall'alto. Febo, avvisa le mura: arriviamo.
- SISTEMA: Dalle mura si scende solo quando è finita. Se vuoi, prima puoi ancora comprare e salvare.
- OBIETTIVO: Raggiungi Porta Romana, in fondo a Sant'Andrea. (area: SANT_ANDREA)

---

## A3-01b · La scala delle mura

| | |
| :-- | :-- |
| Luogo | Sant'Andrea, sotto Porta Romana |
| Condizione | dopo A3-01 |

- LEONORA: Due ore sulle mura e quattro di sonno, monsignore. Vi metto nel turno di adesso.
- ANTONIO (preoccupato): Quanti gradini sono?
- LEONORA: Settantadue.
- ANTONIO (calmo): Ne ho fatti di più per andare a prendere la legna.
- GIORGIO (calmo): Quelli, però, avevano la montagna intorno.
- ANTONIO (preoccupato): Che cosa vuoi dire, ragazzo?
- GIORGIO (calmo): Niente. Sali davanti tu, così non guardi giù.

Regia: una dissolvenza porta il gruppo sul cammino di ronda (`TRASPORTI` in `tools/genera_storia.py`).

---

## A3-02 · La torre di legno

| | |
| :-- | :-- |
| Luogo | le mura di Porta Romana, sul cammino di ronda |
| Condizione | dopo A3-01b |
| Imposta | `TORRE_BRUCIATA` |
| Battaglia | `TORRE`: tre ondate; due con `Q_SM01_CONSEGNATA`. Non si fugge |

Regia: il cammino di ronda è largo due passi. Oltre i merli, la piana e una torre di legno che avanza piano, tirata da sotto.

- GIORGIO (deciso): Guarda che mura, Antonio! Da qui si vede tutto!
- ANTONIO (preoccupato): Appunto.
- GIORGIO (calmo): Hai dormito su un monte per vent'anni, e soffri d'altezza?
- ANTONIO (deciso): Il monte sta sotto. Qui, sotto, non c'è niente.
- UBALDO (preoccupato): C'è vento, piuttosto. Giorgio, tienimi la mitra.
- GIAMBONO: Porte ne ho cavate, monsignore. Ma una torre che viene a bussare non l'avevo mai vista.

Se `Q_SM01_CONSEGNATA`:

- RUFINO: La porta l'abbiamo rinforzata col ferro di Raniero. Ci metteranno il doppio: ne salgono meno.

Se `GIUSTIZIA_OFFERTA`:

- NELLO: Ciaccio tiene Porta Metauro coi suoi, monsignore. Dice che di giustizia ne parlate dopo.

Altrimenti:

- CIACCIO: E da questa parte ci sono i miei archi, monsignore. Voi tenete la testa bassa.

Poi, per tutti:

- ANTONIO (preoccupato): Vescovo. Quella torre è di legno secco. Da qui la prendo con una torcia sola.
- UBALDO (calmo): E allora?
- ANTONIO (preoccupato): Allora dentro ci sono trenta uomini. Aspetto che scendano.
- GIORGIO (preoccupato): Ma scendono addosso a noi!
- ANTONIO (deciso): Sì. Mi dispiace, ragazzo.
- UBALDO (calmo): Non dispiacerti. È la cosa giusta, ed è anche quella scomoda.
- SISTEMA: Arrivano a ondate: PV e Fervore restano quelli che hai. Cura i tuoi prima dell'ultimo nemico.

### Dopo la vittoria

Regia: la torre è vuota. Antonio guarda dentro, conta con le dita, poi lancia la torcia.

- ANTONIO (deciso): C'è rimasto qualcuno? Ultima voce! No? Bene.
- FEBO: Brucia! Brucia tutta! Posso suonare?
- UBALDO (calmo): Suona, Febo. Ma piano: qualcuno, laggiù, ci è salito per fame.
- GIAMBONO: Tamburi. Ma non sono i nostri. Vengono dritti alla porta.

---

## A3-04 · I Gemelli

| | |
| :-- | :-- |
| Luogo | le mura di Porta Romana |
| Condizione | `TORRE_BRUCIATA` |
| Imposta | `GEMELLI_VINTI` |
| Battaglia | `GEMELLI`, non si fugge |

Regia: due cavalieri con la stessa faccia. Uno ha l'ariete, l'altro l'arco. Discutono.

- BERARDO: Sono Berardo, signore di Foligno, e apro questa porta entro mezzogiorno!
- BERARDINO: E io Berardino, signore di Todi. Lui dice sempre mezzogiorno. Poi fa sera.
- GIORGIO (preoccupato): Sono due? O ci vedo doppio per la fame?
- BERARDO: Gemelli! Ma io sono nato prima!
- BERARDINO: Di un Pater Noster. Ce lo racconta da quarant'anni.
- ANTONIO (calmo): Mi ricordano qualcuno.
- GIORGIO (calmo): Chi?
- ANTONIO (calmo): Te e me. Ma loro sono più puliti.
- BERARDINO: Vescovo, abbiamo scommesso su chi entra prima. In palio c'è il cavallo di papà.
- UBALDO (deciso): Allora il cavallo stasera resta nella stalla.
- SISTEMA: Quando un gemello resta solo si infuria: colpisce più forte, ma si copre di meno.

### Dopo la vittoria

Regia: Berardo zoppica. Berardino gli passa un braccio sotto la spalla senza guardarlo.

- BERARDO: Ho perso io. Tu sei caduto dopo.
- BERARDINO: Di un Pater Noster. Vieni, appoggiati.
- BERARDO: E il cavallo di papà?
- BERARDINO: È morto da vent'anni, Berardo. Andiamo a casa.

Se `GIUSTIZIA_OFFERTA`:

- FEBO: Scappano! Batto la carica, cavaliere? Se usciamo adesso li prendiamo tutti e due!

Altrimenti:

- CIACCIO: Scappano! Cavaliere, i cancelli! Se usciamo adesso li prendiamo tutti e due!

Poi, per tutti:

Regia: Giorgio ha già la mano sull'argano. Guarda i due che si allontanano. Toglie la mano.

- GIORGIO (deciso): No. La porta resta chiusa. Il mio posto è questo.
- UBALDO (calmo): Non ti ho detto niente.
- GIORGIO (calmo): Lo so, padre. Vi ho sentito lo stesso.
- NELLO: Monsignore! C'è un carrettiere alla porta. Dice che lo conoscete: gli avete staccato i muli.
- CARRETTIERE: Nocera vi aspetta al Teatro, prima di notte. Senza armi. E io non ho ancora visto la paga.
- OBIETTIVO: Raggiungi il Teatro Romano: Nocera vuole parlare. (area: TEATRO_ROMANO)

---

## A3-06 · La Flaminia

| | |
| :-- | :-- |
| Luogo | Teatro Romano, la sera del quarto giorno |
| Condizione | `GEMELLI_VINTI` |
| Imposta | la bandiera di D7 |

Regia: sulle gradinate, da una parte i tre con Masio e Ricciardo; dall'altra un uomo ben vestito e il carrettiere.

- MASIO: Eccoli, so arrivati. Nocera, Gualdo e Fossato: tre padroni, e un cavallo solo in tre.
- AMBASCIATORE: Parlo per la via Flaminia, vescovo. I nostri uomini non prendono il soldo da tre mesi.
- RICCIARDO: Questo lo dice in latino, monsignore. In volgare l'ha detto molto peggio.
- AMBASCIATORE: A noi delle vostre torri non importa. Ci importa il pedaggio della strada.
- CECCO: Corrado, dalla cella, manda a dire: undici padroni, un solo conto. Lo paga chi resta.
- GIORGIO (preoccupato): E Monaldo? Che cosa aspetta, là fuori?
- MASIO: Monaldo c'ha fretta. A Roma dicono ch'er re scenne. A Roma, però, dicono un sacco de cose.
- AMBASCIATORE: Ha fretta perché è tempo di mietere, e gli uomini guardano verso casa. Il re è una scusa.
- UBALDO (calmo): Allora parliamo del pedaggio.
- AMBASCIATORE: Tutto a noi, per dieci anni.
- MASIO: Tutto? Bello mio, a Roma con «tutto» ce se saluta e basta.
- ANTONIO (calmo): Io offro due castagne.
- AMBASCIATORE: ...Due castagne?
- ANTONIO (calmo): Una e mezza. L'altra era buona, ci ho ripensato.
- MASIO: Facesse conto che questo è er più ragionevole. Metà, e per cinque anni.
- GIORGIO (preoccupato): Ma Antonio sa contare il denaro?
- UBALDO (calmo): No. È per questo che funziona.
- AMBASCIATORE: Metà della strada. Oppure il grano: quello che Perugia tiene nei suoi carri, giù al campo.
- GUIDO (calmo): Metà della strada ci costa cara, monsignore. Ma dura.
- CIACCIO: La strada è nostra! Promettete il grano: è di Perugia, e a noi non costa niente.
- ANTONIO (calmo): Non costa niente finché non bisogna andare a prenderlo.
- SCELTA: Metà della strada / Il grano di Perugia

Se «Metà della strada» (`PEDAGGIO_DIVISO`):

- UBALDO (deciso): Metà della strada, per cinque anni. Chi passa pagherà una volta sola, e a tutti e due.
- AMBASCIATORE: È più di quanto speravo, vescovo. Quando vi servirà un passaggio, chiedete ai miei carri.
- CIACCIO: Cinque anni. Io la strada la pagavo già coi piedi.

Se «Il grano di Perugia» (`GRANO_PROMESSO`):

- UBALDO (deciso): Metà del grano che troveremo nei carri di Perugia. La strada resta com'è.
- AMBASCIATORE: Vendete la pelle dell'orso, vescovo. Va bene: l'orso piace poco anche a noi.
- GIORGIO (calmo): Lo andiamo a prendere, padre. Questa è una promessa che so fare.

Poi, per tutti:

- AMBASCIATORE: Stanotte leviamo le tende. Tre stendardi in meno. Con Cagli, quattro.
- CARRETTIERE: E la mia paga?
- ANTONIO (calmo): Tieni. Una castagna e mezza.
- NELLO: Monsignore, è notte, e a Porta Metauro qualcuno bussa. Ma bussa dalla parte sbagliata!
- OBIETTIVO: Corri a San Martino: succede qualcosa a Porta Metauro. (area: SAN_MARTINO)

---

## A3-05 · Porta Metauro

| | |
| :-- | :-- |
| Luogo | San Martino, dentro Porta Metauro, la quarta notte |
| Condizione | dopo A3-06 |
| Imposta | `PORTA_TENUTA` |
| Battaglia | nessuna con `GIUSTIZIA_OFFERTA` e `ILARIO_AL_VESCOVO`; `PORTA_PIENA` senza `GIUSTIZIA_OFFERTA` e con `ILARIO_AI_CONSOLI`; `PORTA_BREVE` negli altri due casi. Non si fugge |

Regia: la porta di notte. Una fiaccola sola. Il catenaccio si muove.

Se `GIUSTIZIA_OFFERTA` e `ILARIO_AL_VESCOVO`:

- RINALDO: Vescovo! Sono Rinaldo. Fra poco Perugia viene a questa porta, e conta di trovarla aperta.
- GIORGIO (preoccupato): Aperta da chi?
- RINALDO: Da me. L'avevo promesso a Monaldo undici anni fa. Vi sto chiedendo di aiutarmi a non farlo.
- UBALDO (deciso): Giorgio, la spalla. Antonio, il catenaccio. Rinaldo, tu tira da fuori!

Regia: spingono da dentro e tirano da fuori. La porta si chiude un attimo prima dei passi.

Se `GIUSTIZIA_OFFERTA` e `ILARIO_AL_VESCOVO`:

- RINALDO: È chiusa. Sono dalla parte sbagliata, ma è chiusa.

Se `GIUSTIZIA_OFFERTA` e `ILARIO_AI_CONSOLI`:

- NELLO: Monsignore, Perugia è sotto la porta! Qualcuno sapeva, e non ci ha avvertiti!
- GIORGIO (preoccupato): Rinaldo?
- ANTONIO (calmo): Gli abbiamo messo il fratello in cella. Non ha aperto: per lui è già un regalo.
- UBALDO (deciso): E noi non apriamo a loro. Alla porta!

Se `ILARIO_AL_VESCOVO` e non `GIUSTIZIA_OFFERTA`:

- NELLO: È aperta! Monsignore, la porta è aperta, e dentro c'è uno col mantello!
- RINALDO: Cercavo mio fratello. Mi hanno detto che spazza il Duomo. Che ogni alba dice i vostri nomi.
- RINALDO: Non è in cella. Credevo... Chiudete! Chiudete, ho Perugia alle spalle!

Se `ILARIO_AI_CONSOLI` e non `GIUSTIZIA_OFFERTA`:

- NELLO: È aperta! Monsignore, sono dentro! E davanti a tutti c'è Rinaldo!
- RINALDO: Dov'è mio fratello? In quale cella l'avete messo?
- GIORGIO (deciso): Guardati alle spalle, Rinaldo! Quelli non cercano nessun fratello!
- RINALDO: ...Mi avevano promesso il tempo di trovarlo. Del sacco non mi aveva parlato nessuno.
- UBALDO (deciso): Le promesse dopo. Adesso aiutaci a richiudere!

### Dopo la vittoria

Se `GIUSTIZIA_OFFERTA`:

- NELLO: Chiusa! Tre catenacci e la mia schiena! Fuori c'è ancora uno, sotto l'arco. Non se ne va.

Altrimenti:

- NELLO: Chiusa! Tre catenacci e la mia schiena! Rinaldo è saltato fuori un attimo prima.

Poi, per tutti:

- RINALDO: Vescovo. Da qui sotto si sente bene. È vivo?
- UBALDO (calmo): È vivo. E il giudizio si farà con te davanti, non alle tue spalle.
- RINALDO: Allora aspetto. A stare fuori da questa porta sono pratico.
- ANTONIO (calmo): Vent'anni io, undici lui. Dovremmo mettere una panca.

Regia: fa giorno. È il quinto. La luce trova la piazza con le bancarelle vuote.

- GUIDO (preoccupato): L'ultimo sacco è aperto, monsignore. Stasera la città vorrà sapere che cosa si fa.
- UBALDO (preoccupato): Anch'io, Guido.
- SISTEMA: È il quinto giorno. Puoi girare la città: chi conosce i monti ha qualcosa da dirti.
- OBIETTIVO: Quando sei pronto, raggiungi Guido in Piazza Grande. (area: PIAZZA_GRANDE)

---

## A3-07 · Non lo so

| | |
| :-- | :-- |
| Luogo | Piazza Grande, la sera del quinto giorno |
| Condizione | `PORTA_TENUTA` |
| Imposta | `PROCESSIONE` |

Regia: tutta la città è in piazza. Il sole è basso e nessuno parla per primo.

Se `LETTERA_TACIUTA`:

- CIACCIO: Parlo io. Console, sul registro c'è il vostro sigillo, e la data. Avevate offerto grano e strade.
- CIACCIO: E voi, monsignore, lo sapevate.
- UBALDO (preoccupato): Lo sapevo. Gli ho detto io di tacere.
- GUIDO (deciso): No. Ho taciuto io. Date qua, la leggo adesso, tutta. Anche dove ho avuto paura.

Regia: Guido legge. Ci mette poco. Alla fine nessuno grida.

Se `LETTERA_TACIUTA`:

- CIACCIO: Era tutto qui? Paura l'avevo anch'io, console. Bastava dirlo.

Se `LETTERA_SVELATA`:

- MERCIAIO: Se il console avesse trattato meglio, adesso avremmo il pane!
- CIACCIO: Zitto, tu. Il console la sua paura l'ha letta in piazza. Tu la tua ce la fai pagare a peso.

Poi, per tutti:

- BERTO: Monsignore, diteci voi. Che cosa succede domani?

Regia: Ubaldo apre la bocca, e la richiude.

- UBALDO (preoccupato): Non lo so.
- UBALDO (preoccupato): Dal primo giorno vi do risposte. Questa non ce l'ho.
- GIORGIO (preoccupato): Padre...
- UBALDO (calmo): Ho ancora una candela, e i piedi. Salgo al Duomo, scalzo, a chiedere.
- UBALDO (calmo): Non vi ordino niente. Chi vuole, viene.
- ANTONIO (calmo): Scalzo. Finalmente qualcuno che si veste come me.
- GIORGIO (preoccupato): Ma io, l'armatura... Va bene. Solo gli stivali.
- SISTEMA: È scesa la quinta notte. Lungo la strada del Duomo si accendono le candele.
- OBIETTIVO: Sali scalzo al Duomo, insieme alla città. (area: DUOMO_DUCALE)

---

## A3-07b · Tre candele

| | |
| :-- | :-- |
| Luogo | Duomo, di notte |
| Condizione | `PROCESSIONE` |

Regia: davanti al Duomo la gente si ferma. Le candele sono tante, e non fa quasi più buio.

- GIORGIO (preoccupato): Padre, voltatevi. Sono venuti tutti.

Se `PANE_DATO`:

- POPOLANA: Monsignore. La prima notte mi deste il vostro pane. Questa è metà del mio.
- UBALDO (preoccupato): Non posso prenderlo.
- POPOLANA: L'ho detto anch'io, quella volta. Poi l'ho preso.

Altrimenti:

- POPOLANA: Monsignore, avete i piedi che sanguinano. Tenete, è uno straccio, ma è pulito.

Se `ILARIO_AL_VESCOVO`:

- ILARIO: Tre candele, monsignore. Come quella mattina. Stavolta prego di aver ragione.

Se `ILARIO_AI_CONSOLI`:

- DON MARINO: Tre candele, monsignore. Me le ha date Ilario, dalla cella. Dice che stavolta sono pulite.

Poi, per tutti:

- UBALDO (calmo): Le città si difendono così, credo. Uno alla volta, e poi tutti insieme.
- CECCO: Monsignore, sono tornati i due uomini dai monti! Il campo l'abbiamo misurato: è largo, ma è sottile.
- CECCO: Dietro non guarda nessuno. Se lassù ci fossero mille dei nostri, li stringeremmo in un pugno.
- GIORGIO (preoccupato): Mille! Non arriviamo a trecento.
- ANTONIO (calmo): Di notte, da lontano, un uomo che cos'è?
- GIORGIO (preoccupato): Che cos'è?
- ANTONIO (deciso): Un fuoco, ragazzo. È soltanto un fuoco.
- UBALDO (deciso): Antonio. Quanti ne sai accendere?
- ANTONIO (calmo): Vent'anni fa mi hanno cacciato per sette. Stasera chiedetemene di più.
- OBIETTIVO: Sali sul Monte Ingino con le candele. (area: MONTE_INGINO)

---

## A3-08 · I fuochi sui monti

| | |
| :-- | :-- |
| Luogo | Monte Ingino, sugli Stradoni, di notte |
| Condizione | dopo A3-07b |
| Imposta | `FUOCHI_ACCESI` |

Regia: una fila di gente con le fascine sulle spalle. Antonio passa in rassegna le cataste come un capitano.

- ANTONIO (deciso): In fila! Chi ha messo questa legna verde?
- CIACCIO: Io. È legna.
- ANTONIO (deciso): È insalata. Rifare.
- GIORGIO (calmo): Non l'ho mai visto così contento.
- UBALDO (calmo): Non dirglielo, o smette.
- MICHELINO: Maestro, ho fatto una catasta che si accende da sola dopo un po'. C'è una cordicella, e poi...
- ANTONIO (preoccupato): ...Tu, vieni qui davanti. Voi altri guardate come ha fatto lui.
- ANTONIO (deciso): Un fuoco per uomo. Acceso quello, ne fate un altro cento passi più in là. Dieci per uomo.
- CIACCIO: San Martino prende la cresta lunga. Coi miei la conosciamo a memoria.
- GUIDO (calmo): Antonio. Vent'anni fa la città ti tolse il fuoco di mano. Stanotte te lo ridà.
- ANTONIO (preoccupato): ...State indietro, che poi mi bruciate la barba.
- UBALDO (deciso): Accendi, fratello.

Regia: parte la cinematica C13, la cresta che si illumina vista dal campo.

### Dopo la cinematica

- GIORGIO (calmo): Sembra che il cielo sia sceso a sedersi.
- ANTONIO (calmo): Dieci per uomo. Li ho contati: qualcuno ne ha fatti undici.
- CECCO: Monsignore, dal campo gridano. E dalla piana sale la nebbia. Fra un'ora non si vedrà un cavallo.
- UBALDO (deciso): Allora è l'ora. Se Monaldo vede che è solo, forse ascolta.
- GIORGIO (deciso): Scendiamo in tre?
- ANTONIO (calmo): Siamo sempre scesi in tre.
- CECCO: In quindici, cavaliere. Dietro ci siamo noi, e facciamo poco rumore.
- SISTEMA: Dal campo si torna solo alla fine. Prima puoi ancora comprare, salvare e chiudere gli incarichi.
- OBIETTIVO: Prima dell'alba, scendi al Teatro Romano: il campo comincia lì. (area: TEATRO_ROMANO)

---

## A3-08b · Senza rumore

| | |
| :-- | :-- |
| Luogo | Teatro Romano, prima dell'alba |
| Condizione | `FUOCHI_ACCESI` |

Regia: la nebbia arriva fino alle gradinate. Quindici uomini aspettano seduti, in silenzio.

- CECCO: Ci siamo tutti, monsignore. Ho fatto togliere gli speroni, le catene e i campanelli.
- GIORGIO (preoccupato): E la mia armatura?
- ANTONIO (calmo): Ci ho pensato io. Girati.

Regia: Antonio infila manciate di paglia fra una piastra e l'altra. Giorgio non si muove.

- GIORGIO (preoccupato): Sembro uno spaventapasseri.
- ANTONIO (calmo): Uno spaventapasseri zitto. È la prima volta che ti sento camminare e non mi sveglio.
- UBALDO (calmo): Se vi perdete, fermatevi e aspettate. Ripasso io. Andiamo.

Regia: una dissolvenza porta il gruppo nel campo (`TRASPORTI` in `tools/genera_storia.py`).

---

## A3-09 · Nella nebbia

| | |
| :-- | :-- |
| Luogo | il campo nella nebbia, nella piana, prima dell'alba |
| Condizione | dopo A3-08b |
| Imposta | `CAMPO_ENTRATI` |

Regia: nebbia bassa. Tende come schiene di buoi. Dal fossato si alza un uomo, con le mani in vista.

- RINALDO: Piano. La prima fila di tende è vuota: Nocera è partita.
- GIORGIO (preoccupato): Rinaldo. Sei senza spada?
- RINALDO: L'ho lasciata sotto la vostra porta. Mi sembrava il posto giusto.

Se `PEDAGGIO_DIVISO`:

- CARRETTIERE: Di qua, fra i carri. Gli ho tolto le stanghe: si passa. Un pedaggio è un pedaggio.

Se `GRANO_PROMESSO`:

- RINALDO: I carri del grano sono di traverso, e la guardia è sveglia. Di lì bisogna passare per forza.

Poi, per tutti:

- ANTONIO (calmo): Non si vede niente.
- GIORGIO (calmo): Nemmeno loro.
- ANTONIO (calmo): Loro, però, sanno dov'è la colazione.
- UBALDO (calmo): Rinaldo, dov'è Monaldo?
- RINALDO: In fondo, dove c'è il fuoco rosso. Non dorme da quando avete acceso i monti.
- SISTEMA: Le sentinelle non si muovono: gira al largo, o affrontale. Le tende di Monaldo sono in fondo.
- OBIETTIVO: Attraversa il campo nella nebbia, fino al fuoco rosso. (area: CAMPO_GRIFO)

---

## A3-10 · Il Grifo di Sangue

| | |
| :-- | :-- |
| Luogo | le tende di Monaldo, in fondo al campo |
| Condizione | `CAMPO_ENTRATI` |
| Imposta | `MONALDO_VINTO` |
| Battaglia | `GRIFO`, due ondate: lo stendardo, poi l'uomo. Non si fugge |

Regia: nella nebbia rossa si apre un'ombra enorme, con le ali. Un verso che sembra vento.

- GIORGIO (preoccupato): Padre... Il Grifo. È vero.
- ANTONIO (preoccupato): È alto come una chiesa.
- MONALDO: Vescovo! Undici città mi hanno giurato fedeltà davanti a queste ali!
- UBALDO (calmo): Ne conto cinque, Monaldo. E guardano tutte verso casa.
- MONALDO: Guardalo! E dimmi che non hai paura!
- UBALDO (calmo): Ne ho tanta. Vengo avanti lo stesso.
- ANTONIO (calmo): Vescovo. Le ali fanno rumore di stoffa.
- SISTEMA: Il Grifo non sente il ferro, e toglie Fervore. Antonio, però, conosce il fuoco.

### Dopo la vittoria

Regia: Monaldo è in ginocchio, senza elmo. Ha i capelli grigi, e l'aria di uno che non dorme da giorni.

- MONALDO: Avanti. Finisci. È così che si fa.
- SCELTA: Attacco / Segno di croce

Se «Attacco»:

- GIORGIO (deciso): No.
- ANTONIO (deciso): No.
- UBALDO (calmo): Avete ragione. Neanch'io.

Poi, per tutti:

Regia: Ubaldo alza la mano. Monaldo chiude gli occhi. La mano fa il segno di croce, e basta.

- MONALDO: ...Che cosa hai fatto?
- UBALDO (calmo): Quello che faccio tutte le mattine. Alzati, che è umido.
- MONALDO: Sono venuto con undici città.
- UBALDO (calmo): E torni a casa vivo. Non succede a tutti quelli che ne portano undici.

---

## A3-11 · Le porte

| | |
| :-- | :-- |
| Luogo | le tende di Monaldo, all'alba |
| Condizione | `MONALDO_VINTO` |
| Imposta | la bandiera di D8 |

Regia: la nebbia si alza. Intorno alla piana, sui monti, c'è gente dappertutto.

- GIORGIO (deciso): Guardate i monti! Sono pieni di gente!
- MONALDO: Quanti siete?
- ANTONIO (calmo): Pochi. Ma ci siamo svegliati presto.
- MONALDO: ...Suonate la ritirata. Si torna a mietere.

Regia: Monaldo slaccia la corazza e la lascia per terra. Se ne va a piedi, coi suoi. Nessuno lo tocca.

- GIORGIO (calmo): Tre giorni prima dell'assedio gli sarei corso dietro.
- UBALDO (calmo): E adesso?
- GIORGIO (calmo): Adesso ho fame.

Regia: sul campo vuoto restano Rinaldo e una trentina di persone. Vecchi, donne, due bambini. Nessuna arma.

- RINALDO: Questi sono i Valmarcola, vescovo. Quelli che restano.
- RINALDO: Non chiedo le torri. Chiedo da che parte della porta dormiamo stanotte.
- ANTONIO (calmo): Io, vent'anni fa, l'avrei voluto sapere subito.
- CECCO: Il console manda a dire: prima un giudizio, così nessuno potrà mai richiudergliela in faccia.
- GIORGIO (preoccupato): È una porta, padre. Ma è anche una legge. Decidete voi.
- SCELTA: Entrate con noi / Prima il giudizio

Se «Entrate con noi» (`PORTE_APERTE`):

- UBALDO (deciso): Entrate con noi, adesso. Il giudizio lo faremo a tavola, seduti tutti.
- RINALDO: Qualcuno non ci saluterà.
- UBALDO (calmo): No. Per un po' no. Ma vi vedrà ogni mattina, e ci si abitua.

Se «Prima il giudizio» (`GIUDIZIO_PROMESSO`):

- UBALDO (deciso): Tu entri oggi, e domani parli davanti ai consoli. Dopodomani entrano tutti, e per sempre.
- RINALDO: Un'altra notte fuori.
- UBALDO (calmo): Una. Col nostro pane e le nostre coperte. E la porta stanotte non si chiude.

Poi, per tutti:

- ANTONIO (calmo): Andiamo. Se arrivo tardi, qualcuno mi mangia la mezza fetta.
- OBIETTIVO: Torna a casa, da Porta Metauro. (area: SAN_MARTINO)

---

## A3-12 · Si aprono le porte

| | |
| :-- | :-- |
| Luogo | San Martino, dentro Porta Metauro, il sesto giorno |
| Condizione | dopo A3-11 |

Regia: Porta Metauro è spalancata, tutti e due i battenti. È la prima volta in tutta la cronaca.

- NELLO: Aperta, monsignore! Tutta! Mi sono dimenticato come si chiude, e per oggi va bene così!

Se `PORTE_APERTE`:

- CIACCIO: Entrano tutti? Anche quelli che... Va bene. Ma la vigna me la aiutano a ripiantare.
- RINALDO: Dimmi dove, e a che ora.
- CIACCIO: ...All'alba. Porta la zappa.

Se `GIUDIZIO_PROMESSO`:

- CIACCIO: Uno solo, e domani parla. Così mi sta bene, monsignore. E stanotte il pane glielo porto io.
- RINALDO: Perché tu?
- CIACCIO: Perché voglio vedere che faccia hai quando mangi.

Se `ESULE_PRIGIONIERO` e `PORTE_APERTE`:

- MEO: Cecco! Cecco! Mi ridai la cella? Voglio farla vedere a mia madre!

Se `ESULE_PRIGIONIERO` e `GIUDIZIO_PROMESSO`:

- MEO: Cecco! Cecco! La cella tienimela così! Dopodomani entro e la mostro a mia madre!

Se `ESULE_LIBERATO` e `PORTE_APERTE`:

- MEO: Monsignore! Sono io, quello della gola! Ho portato mia madre a vedere la città.

Se `ESULE_LIBERATO` e `GIUDIZIO_PROMESSO`:

- MEO: Monsignore! Sono io, quello della gola! Dopodomani mia madre rivede la città. Non dorme più.

Se `ILARIO_AL_VESCOVO`:

- ILARIO: Rinaldo. Ho detto il tuo nome tutte le mattine. L'ultimo, sempre, così durava di più.
- RINALDO: Hai la voce di nostro padre, Ugolino.

Se `ILARIO_AI_CONSOLI`:

- CECCO: Ecco vostro fratello, messere. La cella l'ha lasciata pulita: è il primo che lo fa.
- RINALDO: Ugolino.
- ILARIO: Sei entrato dalla porta. Lo sognavo da undici anni, e me l'ero immaginato più difficile.

Poi, per tutti:

- CORRADO: Allora io vado. Spoleto è lunga, a piedi.
- CORRADO: Il martello nuovo lo lascio al vostro fabbro. L'altro tappa il condotto: lasciatelo lì, tiene bene.
- UBALDO (calmo): Torna a trovarci, Corrado. Dalla porta.
- OBIETTIVO: Sali in Piazza Grande: vi aspettano tutti. (area: PIAZZA_GRANDE)

---

## A3-12b · Il Campanone

| | |
| :-- | :-- |
| Luogo | Piazza Grande, il sesto giorno |
| Condizione | dopo A3-12 |
| Imposta | `GUBBIO_SALVA`, fase NPC = FESTA |

Regia: la piazza è piena. Odore di pane, da tutti i forni insieme.

Se `GRANO_PROMESSO`:

- GUIDO (calmo): Metà grano a Nocera, come promesso. L'altra metà è pane per tutti. Fetta intera!

Se `PEDAGGIO_DIVISO`:

- GUIDO (calmo): Nocera ha mandato sei carri di farina, monsignore. Dice che è l'anticipo del pedaggio.

Poi, per tutti:

- LAURETTA: Fetta intera, e ne avanza. Ho rifatto il conto tre volte, per il gusto di rifarlo.

Se `Q_SA02_CONSEGNATA`:

- BICE: Oggi pane bianco, monsignore. Ma una pagnotta di castagne l'ho fatta lo stesso. Per l'eremita.
- ANTONIO (calmo): Una fetta. Per sentire com'è venuto l'inverno.

Se `Q_SM02_CONSEGNATA`:

- FLAVIANO: Stasera la canzone del 1140 è intera. Per undici anni l'ho cantata a metà.
- FLAVIANO: E nessuno chiedeva il resto.
- RINALDO: Io sì.

Se `PANE_DATO`:

- POPOLANA: Monsignore, tocca a voi. La prima fetta, stavolta, la mangiate.

Se `LETTERA_SVELATA`:

- CIACCIO: Console, la vostra lettera l'ho appesa in casa. Accanto all'arco. Mi ricorda che si può dire.

Se `LETTERA_TACIUTA`:

- GUIDO (calmo): D'ora in poi scrivo in piazza, monsignore. Con Ricciardo che legge a voce alta.

Poi, per tutti:

- FAZIO: La casa l'abbiamo finita stanotte, Antonio. Nel borgo, vicino alla porta. Ha anche il camino.
- ANTONIO (preoccupato): Una casa? Con le pareti?
- GIORGIO (calmo): Di solito le hanno.
- ANTONIO (deciso): È troppo asciutta. È troppo calda. E la porta non cigola nemmeno.
- UBALDO (calmo): Vuoi che te la rovino un po'?
- ANTONIO (preoccupato): ...No. Lasciala così. Ci metto la legna.
- GIORGIO (calmo): Una castagna, eremita?
- ANTONIO (calmo): Una. Le altre sono per gli ospiti.
- UBALDO (deciso): Guido. Adesso.
- GUIDO (deciso): Suonate! Che lo sentano fino a Perugia, e anche più in là!

Regia: il Campanone suona a distesa. Il drappo rosso scende dal Palazzo. Da San Pietro rispondono i tamburi di Febo.

---

## E-03 · L'ultima vetrata

| | |
| :-- | :-- |
| Luogo | a schermo intero, subito dopo A3-12b: la vetrata della Basilica, come in E-02 |
| Condizione | `GUBBIO_SALVA` |
| Imposta | `CRONACA_FINITA`, salvataggio di completamento |

Regia: tutti i vetri hanno preso colore. Quello del borgo, quello degli esuli, quello del canonico e quello della porta cambiano secondo le scelte.

- NARRATORE: Così Gubbio aprì le porte, dopo sei giorni, a chi era rimasto fuori.

Se `PORTE_APERTE`:

- NARRATORE: Entrarono tutti insieme, quel giorno stesso. Qualcuno si voltò di là, poi si voltò di nuovo.

Se `GIUDIZIO_PROMESSO`:

- NARRATORE: Entrarono due giorni dopo, con una carta firmata. Quella porta nessuno la richiuse più.

Poi, per tutti:

- NARRATORE: Quattro anni dopo passò un imperatore. Guardò la città, parlò col suo vescovo, e tirò dritto.
- NARRATORE: Tutti i vetri hanno il loro colore. Gubbio è salva. Anno Domini 1151.

Regia: titoli di coda completi, poi il salvataggio e la città in festa, libera.
