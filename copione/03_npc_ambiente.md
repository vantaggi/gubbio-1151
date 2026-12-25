# Battute d'ambiente: chi sta dove nelle 14 aree

Fonte: GDD Sez. 31B (NPC di lore), Sez. 38 (punti d'interesse), `docs/mappa_del_mondo.md` (aree e luoghi). Formato nel [README](README.md).

Ogni NPC ha una battuta per fase della storia. La regola è quella del prototipo (`npc_registry.h`): si prende **la prima condizione che vale**, quindi la fase più avanzata sta in cima. Un trattino vuol dire che in quella fase l'NPC non c'è.

Fasi:

- **ULTIMATUM**: da A1-01 ad A1-04 (prima che la città si chiuda).
- **DIGIUNO**: da A1-05 alla partenza per il monte. Le strade sono più vuote.
- **NOTTE**: da B-05 all'epilogo. Lanterne, voci basse, chi è sveglio aspetta l'alba.
- **MATTINO**: dopo i titoli di coda (`CRONACA_V1_FINITA`). È giorno, il digiuno è finito, il Campanone ha suonato: la città tira il fiato. Nessuno fa domande e nessuno anticipa l'Atto II.
- **ASSEDIO**: da A2-01 (`ATTO_II_INIZIATO`), nell'Atto II. Il pane è contato, le tende sono sotto le mura. Di giorno e di notte la battuta è la stessa.

I datori di quest sono nel file delle quest, non qui. Gli amici di Cioti e le loro famiglie sono in [05_npc_amici.md](05_npc_amici.md).

Varianti con bandiera (v2): una riga `- NOTTE (se BANDIERA): ...` vale solo con quella bandiera e sta sopra la riga della stessa fase senza condizione, che vale altrimenti.

---

## Piazza Grande

**Il console Guido** (sotto il portone dei Consoli). Le sue battute di trama sono in A1-01, A1-05 ed E-01. Nella NOTTE rifà la domanda di B-05 a chi ha detto «Non ancora»: con «Sì, è ora» accende `ALBA_CONFERMATA` e parte E-01.

- FESTA: GUIDO (calmo): Ho lasciato aperto il granaio. Dicono che è un'imprudenza. È la più bella della mia vita.
- FAME (se PROCESSIONE): GUIDO (calmo): Sono scalzo anch'io, monsignore. Le pietre della piazza sono fredde: non lo sapevo.
- FAME: GUIDO (preoccupato): Il granaio adesso rimbomba, monsignore. Ho mandato a casa le guardie: non c'è più niente da rubare.
- ASSEDIO (se CORRADO_PRESO): GUIDO (calmo): Corrado nelle celle, Monaldo fuori dalle mura. Una delle due cose la so tenere, monsignore.
- ASSEDIO (se VALERIO_SCONFITTO): GUIDO (calmo): Cagli ha levato le tende, monsignore. Le ho contate due volte: restano dieci stendardi.
- ASSEDIO: GUIDO (preoccupato): Ho messo due guardie al granaio. Non per i ladri, monsignore: per i topi.
- MATTINO: GUIDO (calmo): Gubbio ha risposto, monsignore. Adesso torno ai conti del grano: ci serviranno tutti.
- NOTTE: GUIDO (preoccupato): Non ho dormito, monsignore. Ho contato i fuochi nella piana. Sono di più.

Se `BORGO_DENTRO`:

- GUIDO (preoccupato): Con quelli del borgo sono settanta bocche in più. Ho rifatto i conti del grano tre volte.

Poi, per tutti:

- GUIDO (calmo): L'alba sta per sorgere, monsignore. Andiamo incontro all'araldo?
- SCELTA: Sì, è ora / Non ancora

Con «Sì, è ora» (`ALBA_CONFERMATA`):

- GUIDO (deciso): Allora andiamo. Il popolo vi aspetta già in piazza.

- DIGIUNO: GUIDO (calmo): La città tace, come avete chiesto. Non l'avevo mai sentita così silenziosa.

**Berto il Tagliapietre** (sul selciato, verso il parapetto)

- FESTA: BERTO: Mancano dodici conci alle mura di San Pietro. Li rimetto lunedì. Oggi mi siedo sopra quelli rimasti.
- FAME (se PROCESSIONE): BERTO: Ho messo la candela sul parapetto. Il vento non la spegne: ci ho lasciato un incavo apposta.
- FAME: BERTO: Le mie pietre reggono, monsignore. Sono io che ogni tanto mi appoggio a loro.
- ASSEDIO: BERTO: Le tende sono a un tiro d'arco. In mezzo ci sono le mie pietre: ne rispondo io.
- MATTINO: BERTO: Il Campanone ha scosso anche le mie pietre. Le mura però non si sono mosse di un dito.
- NOTTE: BERTO: Siete tornati dal Bottaccione! L'avete vista, laggiù, la roccia nera?
- DIGIUNO: BERTO: Mio nonno faceva lo scalpellino. Ha tagliato le pietre del condotto, giù nella gola del Bottaccione.
- DIGIUNO: BERTO: Raccontava di un punto dove la roccia diventa nera come la pece, diversa da tutta l'altra.
- DIGIUNO: BERTO: Se scendete laggiù, state attenti: lì la pietra non tiene. Chi fece il condotto lo sapeva bene.
- ULTIMATUM: BERTO: Quest'estate ho rattoppato io le mura. Adesso vedremo se ho lavorato bene.

**Popolana** (vicino al parapetto)

- FESTA: POPOLANA: Mio figlio ha mangiato due fette intere. Una e mezza, via: l'altra metà l'ha data al gatto.
- FAME (se PROCESSIONE): POPOLANA: Sono scesa con lui in braccio. La candela la tiene lui: ha detto che è il suo turno.
- FAME: POPOLANA: Gli ho detto che la fame passa contando le stelle. Ieri si è addormentato alla quarta.
- ASSEDIO (se PANE_DATO): POPOLANA: Mio figlio divide la sua fetta col gatto. Dice che gliel'ha insegnato il vescovo.
- ASSEDIO: POPOLANA: Una fetta a testa, hanno detto i consoli. La mia la tengo per lui.
- MATTINO: POPOLANA: Mio figlio ha visto il drappo sul palazzo. Adesso ne vuole uno anche lui.
- NOTTE (se PANE_DATO): POPOLANA: Dicono che sul monte si sono accese tre luci. Le ho viste anch'io, giuro.
- NOTTE: POPOLANA: Dicono che sul monte si sono accese tre luci. Mio figlio non le ha viste: dormiva, sfinito dalla fame.
- DIGIUNO (se PANE_DATO): POPOLANA: Il bambino dorme, finalmente. Che Dio vi renda il doppio, monsignore.
- DIGIUNO: POPOLANA: Il digiuno lo faccio, monsignore. Ma il mio bambino piange dalla fame.

Dilemma D3: dopo la battuta del DIGIUNO, se il gruppo ha almeno una Crescia di Pasqua e non c'è `PANE_DATO`:

- SCELTA: Dalle una fetta / Non ora

Con «Dalle una fetta» si toglie 1 Crescia di Pasqua e si imposta `PANE_DATO`:

- GIORGIO (calmo): Per il bambino. Io ho mangiato stamattina, mi basta.
- SISTEMA: Hai dato una fetta di Crescia di Pasqua.

Con «Non ora»:

- ANTONIO (calmo): La fame di un giorno non uccide. Lassù ci servirà tutto quello che abbiamo.

- ULTIMATUM: POPOLANA: Quel cavaliere di Perugia guardava le nostre case come si guarda il bestiame al mercato.

---

## via dei Consoli

**Merciaio** (davanti a una bottega chiusa)

- FESTA: MERCIAIO: Ho riaperto bottega. Il prezzo è quello di prima dell'assedio. Quasi.
- FAME (se PROCESSIONE): MERCIAIO: Le candele stanotte le do gratis, monsignore. Non ditelo in giro: anzi, ditelo.
- FAME: MERCIAIO: Ho provato a vendere una cintura. Il vecchio della scalinata mi ha chiesto com'era di sapore.
- ASSEDIO: MERCIAIO: Vendo la lana a metà prezzo. Nessuno compra: vogliono solo fazzoletti per la tosse.
- MATTINO: MERCIAIO: Ho riportato su le stoffe dalla cantina. Se restiamo chiusi qui, vestiamoci bene.
- ULTIMATUM: MERCIAIO: Se entrano i perugini, la prima cosa che rubano sono le stoffe. Le nascondo in cantina.

---

## Largo del Bargello

**Mastro Tano** (accanto alla Fontana dei Matti). La Patente da Matto è fuori dalla v1: Tano la promette e basta.

- FESTA: TANO: Tre giri intorno alla Fontana e siete matto anche voi, monsignore. Oggi li ha fatti tutta la città.
- FAME: TANO: Chi ha la testa piena di niente e la pancia pure, è più leggero. Io volo già da ieri.
- ASSEDIO: TANO: Dalla Fontana dei Matti l'acqua esce pulita. Bevo io per primo: tanto matto lo sono già.
- MATTINO: TANO: Avete detto di no a undici città. E poi i matti saremmo noi della fontana!
- NOTTE: TANO: Ancora in giro a quest'ora? Qui si dice che di notte girano solo i matti.
- DIGIUNO: TANO: Questa è la Fontana dei Matti. A città libera, tre giri intorno e vi faccio matti anche voi.
- ULTIMATUM: TANO: Questa fontana ha visto più assedi di me. E io, alla mia età, ne ho visti parecchi.

---

## San Martino

**Cecco il Balestriere** (alla postierla). Le battute di trama sono in A1-03.

- FESTA: CECCO: Le celle sono vuote, monsignore. La spia ha chiesto se può restare: cerca lavoro. Gliel'ho trovato.
- FAME: CECCO: Ho dato la mia mezza fetta alla spia. Mi ha detto grazie, e poi mi ha detto da dove veniva.
- ASSEDIO (se CORRADO_PRESO): CECCO: Corrado russa, monsignore. Con tutto quel ferro addosso rimbomba la torre.
- ASSEDIO (se VALERIO_SCONFITTO): CECCO: Siete tornati con la puzza di pece addosso, ma siete tornati. Adesso dormo mezz'ora.
- ASSEDIO: CECCO: La spia nelle celle chiede un'altra fetta. Le ho detto che la chiede anche Gubbio.
- MATTINO: CECCO: L'araldo è passato al galoppo. Da qui lo prendevo, ma a un araldo non si tira.
- NOTTE (se ESULE_LIBERATO): CECCO: Avete lasciato andare quel ragazzo? Speriamo che trovi la strada di casa.
- NOTTE: CECCO: Siete rientrati da Porta Metauro? Allora la gola è di nuovo nostra. Stanotte dormo un'ora.
- DIGIUNO (se INDIZIO_ROCCIA): CECCO: Quello di San Pietro dice che con la balestra tira meglio di me? È una bugia.
- DIGIUNO: CECCO: La postierla è chiusa, monsignore. Da qui non passa nemmeno il vento senza il mio permesso.

**Lavandaia** (sul Camignano)

- FESTA: LAVANDAIA: Ho steso tutti i lenzuoli sul Camignano. Dalla piana sembrava una resa. Invece era il bucato.
- FAME: LAVANDAIA: Lavo le bende. Vengono bianche, monsignore: almeno in questo il fosso ha fatto pace con noi.
- ASSEDIO (se VALERIO_SCONFITTO): LAVANDAIA: Guardate, monsignore: si rivede il fondo. Domani riprovo col lenzuolo.
- ASSEDIO: LAVANDAIA: I panni li lavo alla vasca, adesso. Il fosso lascia tutto nero, anche le mani.
- MATTINO: LAVANDAIA: L'acqua è limpida e ho tre giorni di panni arretrati. Questa è la mia battaglia.
- NOTTE: LAVANDAIA: Stasera l'acqua del Camignano è tornata limpida. Non so cosa sia successo, ma ringrazio il cielo.
- DIGIUNO: LAVANDAIA: L'acqua del fosso ha un colore strano, verdastro. Non ci lavo più nemmeno gli stracci.
- ULTIMATUM: LAVANDAIA: Se chiudono le porte, chi ci porta la legna? Il bosco sta fuori dalle mura.

---

## Teatro Romano

Fuori dalle mura. Dopo A1-04 restano solo nemici visibili e la quest delle fornaci, se c'è.

Nessun NPC d'ambiente nella fase ULTIMATUM: al Teatro Romano c'è la scena A1-04.

---

## Piazza Quaranta Martiri

**Venditore delle Logge dei Tiratori**. Se F5 prevede un negozio, è qui; altrimenti diventa un dono una tantum.

- FESTA: VENDITORE: Ho rifatto le scorte da un carro di Nocera. Contratto con la stretta di mano, come una volta.
- FAME: VENDITORE: Da mangiare ho poco, monsignore, e quel poco lo tengo per chi sta sulle mura.
- ASSEDIO: VENDITORE: Vendo al prezzo di prima. Se lo alzo adesso, finito l'assedio chi mi saluta più?
- MATTINO: VENDITORE: Il digiuno è finito e il banco è aperto. Crescia e biscotti, finché ce n'è.
- NOTTE: VENDITORE: Col digiuno non dovrei vendere. Ma chi combatte può mangiare, l'ha detto il vescovo.
- DIGIUNO (se BORGO_DENTRO): VENDITORE: Con la gente del borgo dentro, il cibo non basta. Ho meno Crescia per voi, mi spiace.
- DIGIUNO: VENDITORE: Ho Crescia, Biscotti all'anice e poco altro. Il vescovo ha detto: il cibo a chi combatte.
- ULTIMATUM: VENDITORE: Comprate oggi! Stasera chiudono le porte, e chissà cosa resterà da vendere.

**Fra' Matteo il Pescatore**. Nota: la battuta del DIGIUNO imposta `DONO_MATTEO`. La prima volta parla la variante «se non `DONO_MATTEO`», dopo la riga senza condizione. Il dono del Baccalà alla Ceraiola non è nel gioco, quindi le battute non lo promettono più (21 dicembre 2026).

- FESTA: FRA' MATTEO: Oggi non si pesca. Oggi i pesci fanno festa anche loro.
- FAME: FRA' MATTEO: Due trote le ho portate all'ospizio di Valenza. La terza l'ho rimessa in acqua: era giovane.
- ASSEDIO (se VALERIO_SCONFITTO): FRA' MATTEO: Ho visto una trota, piccola. L'ho salutata e l'ho lasciata dov'era.
- ASSEDIO: FRA' MATTEO: I pesci del fosso sono spariti. Spero che abbiano trovato un'acqua migliore.
- MATTINO: FRA' MATTEO: L'acqua è chiara e i pesci sono tornati. Adesso devo solo convincerli a salire.
- DIGIUNO (se non DONO_MATTEO): FRA' MATTEO: Il Camignano è torbido e non si pesca. Per i feriti il convento ha ancora del baccalà.
- DIGIUNO: FRA' MATTEO: Un pescatore senza pesce, eccomi qua. Per fortuna è tempo di digiuno.

---

## San Pietro

**Lucia la Tessitrice**. Nel GDD cuce i Fazzoletti Ceraioli, che sono della festa di oggi: qui cuce bende e stendardi.

- FESTA: LUCIA: Il drappo è arrivato fino a terra. I bambini ci passano sotto, e nessuno si arrabbia.
- FAME: LUCIA: Cucio un drappo grande, col monte bianco. Se lo tiriamo giù dal palazzo, voglio che arrivi in fondo.
- ASSEDIO: LUCIA: Cucio fazzoletti da bagnare nell'aceto e tenere sulla bocca. Ne ho già finiti quaranta.
- MATTINO: LUCIA: Avete visto il drappo sul palazzo, stamattina? L'ultimo orlo l'ho cucito io.
- NOTTE: LUCIA: Ho cucito bende tutta la notte. Domani ne serviranno tante.
- DIGIUNO: LUCIA: Quando tornerete dal monte vi cucirò uno stendardo nuovo, rosso col monte bianco. Ma tornate.
- ULTIMATUM: LUCIA: Se chiudono le porte, la lana finirà in una settimana. E le bende anche prima.

---

## via XX Settembre

**Vecchio sulla scalinata**

- FESTA: VECCHIO: Un pranzo intero! La cintura me la rimetto. Era ora: mi cadevano le brache.
- FAME: VECCHIO: La cintura l'ho messa a bollire, monsignore. Solo per l'odore. Mi ricorda la gioventù.
- ASSEDIO: VECCHIO: Da giovane, in un assedio, ho mangiato una cintura. Questa me la tengo stretta.
- MATTINO: VECCHIO: Il Campanone mi ha svegliato, Ubaldo. Stavolta il calcio l'hai dato tu a me.
- NOTTE: VECCHIO: Ho sentito l'acqua tornare nelle fontane. Alla mia età il sonno è leggero, si sente tutto.
- DIGIUNO: VECCHIO: Anni fa abbiamo cacciato i Valmarcola dalle loro torri. Dicono che ora sono là fuori, con Perugia.
- DIGIUNO: VECCHIO: Questa salita la faccio da settant'anni. Ai perugini sembrerà ancora più ripida.
- ULTIMATUM: VECCHIO: Ubaldo! Ti ricordi quando eri chierico e ti addormentavi ai vespri?
- ULTIMATUM: UBALDO (calmo): Me lo ricordo. Mi svegliavi tu, con un calcio.

---

## Sant'Agostino

**Frate agostiniano**

- FESTA: FRATE: Nel libro ho scritto una riga corta: oggi si sono aperte le porte. Il resto lo racconterà chi c'era.
- FAME: FRATE: Stanotte ho aperto la porta della chiesa e non l'ho più chiusa. Entra freddo. Entra anche gente.
- ASSEDIO (se SEGRETO_ANTONIO): FRATE: Ho scritto nel libro: sette case, e tutti vivi. Ci ho messo vent'anni, a scriverlo.
- ASSEDIO: FRATE: Suoniamo le ore anche di notte. Così chi sta sulle mura sa che siamo svegli.
- MATTINO: FRATE: Stanotte abbiamo pregato, stamattina abbiamo cantato. Adesso, se permettete, si dorme.
- NOTTE (se BORGO_FUORI): FRATE: Hanno bruciato tre case del borgo, fuori dalle mura. Il convento si è salvato.
- NOTTE: FRATE: Preghiamo a turno, tutta la notte. Il mio turno è finito, ma non riesco a dormire.
- DIGIUNO: FRATE: La chiesa è aperta a chi vuole pregare in silenzio. Di cibo non ne abbiamo, di silenzio sì.
- DIGIUNO: FRATE: Vent'anni fa, nel borgo, uno bruciò le case dei malati. Fermò il morbo, e lo cacciarono.
- ULTIMATUM: FRATE: Le mura da questa parte sono le più basse della città. Temo che lo sappiano anche loro.

---

## Sant'Andrea

**Sentinella di Porta Romana**

- FESTA: SENTINELLA: Oggi faccio la guardia a una porta aperta. È più difficile: bisogna salutare tutti.
- FAME: SENTINELLA: Li ho visti accendere meno fuochi. O hanno finito la legna, o hanno finito la voglia.
- ASSEDIO: SENTINELLA: Adesso sono così vicini che la sera li sento parlare. Hanno fame anche loro.
- MATTINO: SENTINELLA: L'araldo è tornato al campo senza le chiavi. Da qui si vedeva che aveva fretta.
- NOTTE: SENTINELLA: I fuochi dei perugini sono fermi. Anche loro aspettano l'alba, come noi.
- DIGIUNO: SENTINELLA: Da qui si vedono gli stendardi di Spoleto e Foligno. Sono tanti, monsignore.
- DIGIUNO: SENTINELLA: Da qui si vedono gli stendardi di Gualdo e Fossato. Da ieri non si sono mossi.
- ULTIMATUM: SENTINELLA: Porta Romana regge. Per ora regge.

---

## Duomo e Palazzo Ducale

**Canonico** (sul varco del monte). La battuta di trama è in A1-06.

- FESTA: ILARIO: Rinaldo è entrato in Duomo col cappuccio in testa. Gliel'ho tolto io, come quando eravamo bambini.
- FAME: ILARIO: Spazzo, monsignore. La polvere torna ogni giorno. Comincio a trovarla una buona compagnia.
- ASSEDIO (se ILARIO_AL_VESCOVO): ILARIO: Stamattina i nomi erano duecentododici. Li ho detti tutti. Anche quelli che non mi salutano.
- ASSEDIO (se ILARIO_SCOPERTO): ILARIO: Verrò nella Sala dei Consoli, monsignore. Non c'è bisogno che mi mandiate a prendere.
- ASSEDIO (se non RINALDO_INCONTRATO): CANONICO: Il capitolo divide il pane come tutti. Qualcuno di noi prega più a lungo del solito.
- ASSEDIO: CANONICO: Le vostre tre candele, monsignore. Di notte le riaccendo io: quassù c'è vento.
- ANTONIO (preoccupato): Hai i sandali come i miei, fratello. Neri fino alla caviglia.
- CANONICO: Il nome che avevo prima? È nel registro, sotto il coltello. L'ho raschiato io.
- SCELTA: È lui / Non ancora

Con «È lui» (`ILARIO_ACCUSATO`):

- CANONICO: ...Sì. Lasciatemi accendere la terza, monsignore. Poi vi dico tutto.

Con «Non ancora»:

- CANONICO: Andate pure. Io resto qui: le candele vogliono qualcuno vicino.

- MATTINO: CANONICO: Le campane hanno suonato così forte che è caduta la polvere dalle travi del Duomo.
- NOTTE: CANONICO: Noi canonici abbiamo pregato per voi tutte le notti. Vedo che è servito.
- ULTIMATUM: CANONICO: Il vescovo sale al monte? Allora vi preparo tre candele, una per ciascuno.

**Don Ubertino**, il canonico più vecchio, solo nell'Atto II. In A2-07 è uno dei tre a cui si chiede.

- FESTA: DON UBERTINO: A ottant'anni ho ballato in piazza, monsignore. Con la schiena di oggi lo rifarei.
- FAME (se PROCESSIONE): DON UBERTINO: Le candele le abbiamo portate fuori tutte. In chiesa è buio, e non importa a nessuno.
- FAME: DON UBERTINO: La mezza fetta di don Marino gliela mangio io, per finta. Lui poi trova l'altra mezza sotto il breviario.
- ASSEDIO (se ILARIO_SCOPERTO): DON UBERTINO: Due nomi raschiati, e io ho risposto solo del mio. Dovevo dirvi anche dell'altro.
- ASSEDIO (se non RINALDO_INCONTRATO): DON UBERTINO: A ottant'anni una fetta è anche troppa. Mezza la do a don Marino, che cresce ancora.
- ASSEDIO: DON UBERTINO: Il nome l'ho cambiato, sì. Mio padre prestava a usura: non volevo firmare come lui.
- DON UBERTINO: I sandali? Puliti. Nella gola non scendo da vent'anni: le ginocchia votano contro.
- SCELTA: È lui / Non ancora

Con «È lui»:

- DON UBERTINO: Io, monsignore? Magari avessi ancora le ginocchia per tradire qualcuno.
- ANTONIO (calmo): Non è lui. Peccato, mi stava simpatico.
- GIORGIO (calmo): E adesso non ti sta più simpatico?

Con «Non ancora»:

- UBALDO (calmo): Siediti, Ubertino. Per chi sta in piedi ci siamo noi.

**Don Marino**, il canonico più giovane, solo nell'Atto II. In A2-07 è uno dei tre a cui si chiede.

- FESTA: DON MARINO: Oggi ho suonato mezzogiorno due volte. La prima per l'ora, la seconda perché mi andava.
- FAME: DON MARINO: Il mezzogiorno lo suono ancora. Qualcuno mi ha chiesto di suonarlo più tardi, per sperarci un po'.
- ASSEDIO (se ILARIO_SCOPERTO): DON MARINO: Gli portavo le candele, ogni sera. Non mi ha mai lasciato salire con lui. Ora so perché.
- ASSEDIO (se non RINALDO_INCONTRATO): DON MARINO: Suono io il mezzogiorno. Mangiare si mangia poco, ma almeno si sa a che ora.
- ASSEDIO: DON MARINO: L'argilla? Sì, è della gola. Prima di giorno ci raccolgo le erbe per monna Agnese.
- DON MARINO: Il nome è quello del battesimo: Marino, come mio nonno. Guardate il registro, è intero.
- SCELTA: È lui / Non ancora

Con «È lui»:

- DON MARINO: Io? Monsignore, io arrossisco anche quando dico la verità!
- GIORGIO (calmo): È più rosso del drappo. Non è lui, padre.

Con «Non ancora»:

- DON MARINO: Se vi servono erbe, monsignore, io so dove sono. Cioè... sapete, ora, dove vado.

---

## Grotte degli eremiti

**Vecchio eremita** (accanto al fuoco, solo nell'Atto II: ci si arriva da A2-04). La prima volta dà tre Biscotti all'anice (`DONO_EREMITA`).

- FESTA: EREMITA: Una casa col camino, ha detto. A lui! Verrò a vedere se si pulisce i piedi.
- FAME: EREMITA: Da quassù la città sembra una candela sola. Dite ad Antonio che la sua legna è ancora qui, asciutta.
- ASSEDIO (se VALERIO_SCONFITTO): EREMITA: L'aria è tornata buona. Lo dico io, che di aria cattiva me ne intendo.
- ASSEDIO: EREMITA: Antonio brontolava anche vent'anni fa. Però la legna la portava sempre lui.

---

## Stradoni del Monte, Basilica, Strada del Bottaccione

Nessun NPC d'ambiente: sono i luoghi della trama (A1-07, A1-08, A1-09, B-01...B-04). Fa eccezione la spia legata, che resta in sacrestia dopo A1-09. Questa sezione non è un'area di `tools/genera_storia.py`: la spia entrerà nel gioco quando la sacrestia avrà un posto per lei.

**La spia legata** (in sacrestia, da `VISIONE_BOTTACCIONE`). Prima di `CONDOTTO_SALVO` non sa ancora come è andata.

- NOTTE: SPIA: Che guardate? Non ho altro da dirvi. E l'acqua... l'acqua l'avete salvata, vero? Peccato.
- DIGIUNO (se CONDOTTO_SALVO): SPIA: Che guardate? Non ho altro da dirvi. E l'acqua... l'acqua l'avete salvata, vero? Peccato.
- DIGIUNO: SPIA: Andate pure giù. La gola è lunga, e l'acqua corre più veloce di voi.
