# Le tre quest della v1, e i due incarichi degli atti nuovi

Scelte da Cioti il 1 novembre 2026: **Q-SM01** (Ferro), **Q-SA01** (Erbe), **Q-SP01** (Rosa). Fuori: Q-SG01 (San Giuliano non è tra le 14 aree) e Q-CIV01 (porta alla Patente da Matto). Fonte: GDD Sez. 31A e 31B. Formato nel [README](README.md).

Regole comuni:

- **Niente equipaggiamento nella v1**: le ricompense della Sez. 31A (corazza, balsamo, spilla) diventano consumabili della Sez. 8E più una conseguenza di trama. Il Quartiere guadagna reputazione come in `quest_data.h`, anche se il suo effetto (Atto III) è fuori dalla v1.
- **Nessuna quest si perde.** Ognuna si può prendere e consegnare fino all'epilogo (la conferma in Piazza Grande alla fine di B-05). Gli oggetti da raccogliere ci sono anche se la quest non è stata presa, e i luoghi dove si raccolgono restano raggiungibili fino alla fine: anche la Strada del Bottaccione dopo B-05 (vedi Q-SA01).
- Stato e contatori sono bandiere dell'intervallo quest (64-127) di `GameState::quest`, senza campi nuovi (il salvataggio resta v3): una bandiera per la quest presa (`Q_SM01_PRESA`, `Q_SA01_PRESA`, `Q_SP01_PRESA`), una per ogni oggetto raccolto (`FERRO_1`...`FERRO_3`, `ELLEBORO_1`...`ELLEBORO_4`, `ROSA_RIPRESA`); il contatore è quante di quelle bandiere sono accese.
- Ogni datore ha quattro momenti: la proposta (la quest non è presa), l'attesa (presa, obiettivo non finito), la consegna (obiettivo finito: chiama `storia::consegna_quest()`, una volta sola) e il dopo, per fase. Se l'obiettivo è già finito quando si prende la quest, la consegna segue subito la proposta.

| Quest | Datore e luogo | Si prende | Obiettivo | Ricompensa |
| :-- | :-- | :-- | :-- | :-- |
| Q-SM01 Il ferro del Monte Calvo | Mastro Raniero, San Martino | da `ULTIMATUM_RICEVUTO` | 3 blocchi di ferro dalle fornaci occupate da Spoleto al Teatro Romano | 3 Crescia di Pasqua; Raniero spiega come si apre il ferro di Spoleto |
| Q-SA01 Le erbe del Bottaccione | Monna Agnese, Sant'Andrea | da `CITTA_IN_DIGIUNO` | 4 radici di elleboro nella Strada del Bottaccione | 3 Biscotti all'anice; i feriti di Porta Romana si salvano |
| Q-SP01 La rosa d'argento | Fra' Bernardo, San Pietro | da `CITTA_IN_DIGIUNO` | Trovare l'infiltrato con tre indizi e riprendere il reliquiario | 1 Crescia sotto la cenere; la benedizione dei miliziani |

---

## Q-SM01 · Il ferro del Monte Calvo

**Mastro Raniero** sta davanti alla sua bottega spenta, nei vicoli alti di San Martino.

### Proposta (stato NON INIZIATA)

- RANIERO: Fornaci spente, ragazzo. Spoleto ha bloccato al passo il ferro del Monte Calvo.
- RANIERO: E il ferro già colato l'hanno ammucchiato nelle fornaci basse del Teatro Romano.
- RANIERO: Riportami tre blocchi, e ti dico come si fa a bucare una corazza di Spoleto.
- GIORGIO (deciso): Tre blocchi. Fatto.
- RANIERO: Pesano, cavaliere. Non è come dire «fatto».
- OBIETTIVO: Recupera 3 blocchi di ferro alle fornaci del Teatro Romano.

### Attesa (presa, meno di 3 blocchi)

- RANIERO: Tre blocchi, ragazzo. Nelle fornaci basse del Teatro Romano, sotto le arcate.

### Teatro Romano: le fornaci

Regia: tre fornaci basse sotto le arcate, ognuna guardata da un Guerriero della Roccia visibile sulla mappa. Battuto il guerriero, il blocco si raccoglie toccando la fornace. Il contatore sale di 1. Ogni guerriero si batte una volta sola (battaglia: un Guerriero della Roccia); perso lo scontro, il gruppo torna all'ingresso del Teatro e il guerriero resta. I guerrieri ci sono anche se la quest non è presa, come i blocchi. Le tre righe di SISTEMA valgono una per blocco, nell'ordine, a incarico preso.

- SISTEMA: Hai preso un blocco di ferro. Ancora 2.
- SISTEMA: Hai preso un blocco di ferro. Ancora 1.
- SISTEMA: Hai preso l'ultimo blocco di ferro. Riportalo a Raniero.

Se la quest non è attiva:

- SISTEMA: Hai preso un blocco di ferro. Può servire a Mastro Raniero, a San Martino.

Al primo blocco, una volta sola, se Antonio è nel gruppo (`ANTONIO_NEL_GRUPPO`):

- ANTONIO (calmo): Ferro buono. Peccato per chi l'ha rubato: sapeva rubare, non fondere.

### La postierla dopo la chiusura

Dopo `CITTA_IN_DIGIUNO` la postierla di San Martino è chiusa. Se Q-SM01 è attiva e non ancora pronta, Cecco la apre per questa sola ragione (nella v1 nessun varco si chiude, quindi la battuta non serve ancora e il gioco non la recita):

- CECCO: Il ferro di Raniero? Va bene, apro. Ma se tornate con mezza Spoleto alle spalle, chiudo lo stesso.

### Consegna (contatore 3)

- RANIERO: Tre blocchi. E li hai portati tu, non i muli. Ti ho giudicato male, ragazzo.
- RANIERO: Ascolta. Il ferro di Spoleto è battuto a freddo, a strati. Contro la lama regge come un muro.
- RANIERO: Ma col fuoco gli strati si aprono come un libro bagnato. Ricordalo, coi grossi.

Se `ANTONIO_NEL_GRUPPO`:

- ANTONIO (calmo): Col fuoco. Sento che questa la ricorderò io.

Poi, per tutti:

- RANIERO: E per la strada, prendete queste.
- RANIERO: Mia moglie le ha fatte prima dell'assedio. Chissà quando ne rifà.
- SISTEMA: Ricevi 3 fette di Crescia di Pasqua.
- SISTEMA: San Martino ti è grato.

Regia: la fornace di Raniero si riaccende. Da qui la sua battuta cambia.

### Dopo

- FESTA: RANIERO: Il martello di Corrado l'ho appeso in bottega. Non per usarlo: per ricordarmi com'è finita.
- FAME: RANIERO: Ho fuso anche l'insegna della bottega. Tanto chi cerca un fabbro segue il rumore.
- ASSEDIO: RANIERO: Col vostro ferro ho cerchiato quaranta scudi. Li vedete, sulle mura? Quelli che brillano.
- MATTINO: RANIERO: Il martello adesso lo batto di giorno. Col Campanone non mi sentiva nessuno lo stesso.
- NOTTE: RANIERO: Ho riacceso la fornace. Lavoro di notte, per non rompere il digiuno con il rumore di giorno.
- DIGIUNO: RANIERO: Le fornaci tornano a fumare. È il fumo più bello che si veda in città.
- ULTIMATUM: RANIERO: La fornace è accesa. Spoleto si tenga pure il suo passo.

> Nota v2. Con Q-SM01 consegnata (o con `RUFINO_ASCOLTATO`), in B-04 Corrado entra con uno scudo in meno: il ferro di Raniero torna alle fornaci della città e non alle sue corazze.

> Nota. La consegna anticipa la meccanica di Corrado (immune al taglio finché non è ustionato, Sez. 26A) e la battuta di Antonio in B-04 («Le lame no. Il fuoco sì»). Se la quest non è fatta, B-04 regge lo stesso.

---

## Q-SA01 · Le erbe del Bottaccione

**Monna Agnese** sta nell'orto a ridosso dell'abbazia di Sant'Andrea. Accanto a lei, su una stuoia, c'è un miliziano ferito.

### Proposta

- AGNESE: Cagli versa veleno nel fosso. I feriti di Porta Romana hanno le labbra viola.
- AGNESE: Le bende non bastano. Mi serve l'elleboro, quello che cresce solo sulle rocce umide del Bottaccione.
- AGNESE: Gabrione dice che è veratro. Lui lo riconosce, io lo curo.
- AGNESE: Quattro radici. Senza, non vedranno la terza alba.
- UBALDO (preoccupato): Il Bottaccione è dietro il monte, Agnese. Dentro le loro linee.
- AGNESE: Lo so, monsignore. Per questo lo chiedo a voi e non a mio figlio.
- FERITO: ...acqua...
- OBIETTIVO: Raccogli 4 radici di elleboro nel Bottaccione.

### Attesa (presa, meno di 4 radici)

- AGNESE: Quattro radici di elleboro, monsignore. Sulle rocce umide del Bottaccione.

### Strada del Bottaccione: le radici

Regia: quattro ciuffi di elleboro sulle rocce bagnate, ben visibili (fiore verde chiaro sulla pietra cupa). Uno è dentro una zona di miasmi, uno vicino agli archi di B-03. Si raccolgono anche se la quest non è stata presa: in quel caso il messaggio è diverso.

- SISTEMA: Hai raccolto una radice di elleboro.

Alla prima radice, una volta sola:

- ANTONIO (calmo): Elleboro. Cura e veleno nella stessa radice: dipende da chi lo usa.

Se la quest non è attiva, alla prima radice:

- UBALDO (calmo): Prendiamolo. In città qualcuno saprà che farne.

**La gola resta aperta (regola «nessuna quest si perde»).** Dopo B-05 non c'è più un'altra discesa dalla Basilica, ma la Strada del Bottaccione resta percorribile: si rientra da Porta Metauro, risalendo la gola, in qualunque momento fino alla conferma di E-01. Chi l'ha attraversata senza le radici, o con meno di quattro, può tornare a prenderle di notte. Le radici non raccolte restano al loro posto; la quest si può prendere da Agnese anche in fase NOTTE, e Agnese accetta la consegna fino alla fine (la conferma in Piazza Grande che avvia E-01). Il varco di Porta Metauro verso la gola è un lavoro della mappa, non del copione.

### Consegna (contatore 4)

Si consegna in qualunque momento fino alla conferma di E-01; di solito in fase NOTTE, dopo il rientro da Porta Metauro.

- AGNESE: Quattro radici! E sono ancora umide. Siete scesi davvero laggiù.
- AGNESE: Non me lo dite, cosa c'era. Me lo racconterete quando sarà finita.
- AGNESE: Prendete questi biscotti all'anice. Spengono le bruciature, e tolgono la paura dallo stomaco.
- SISTEMA: Ricevi 3 Biscotti all'anice.
- SISTEMA: Sant'Andrea ti è grato.

Se `CONDOTTO_SALVO` (la consegna avviene dopo il Condotto), una battuta in più:

- AGNESE: E l'acqua stanotte è tornata chiara. Questo, monsignore, non l'ha fatto l'elleboro.

### Dopo

- FESTA: AGNESE: Tolgo dalla lista il veratro, la pece e la tosse. Metto le indigestioni: ne ho già sei.
- FAME: AGNESE: Per la fame le erbe non bastano. Però la malva calda riempie, e fa compagnia.
- ASSEDIO: AGNESE: Le vostre radici le faccio bastare. Una presa nell'acqua calda, e la tosse cala.
- MATTINO: FERITO: Stamattina mi sono alzato da solo. Volevo vedere il drappo coi miei occhi.
- MATTINO: AGNESE: Si sono alzati tutti e sei, come vi avevo detto. Uno voleva già tornare sulle mura.
- NOTTE: FERITO: Agnese dice che ho sputato veleno verde. Io dico che ho sputato Cagli.
- NOTTE: AGNESE: Dormono. Tutti e sei. Domani si alzano, se Dio vuole e se l'alba è nostra.
- DIGIUNO: AGNESE: Le radici bollono già. Stanotte i feriti dormiranno, se Dio vuole.

---

## Q-SP01 · La rosa d'argento

**Fra' Bernardo** sta nel chiostro dell'abbazia di San Pietro. Il reliquiario non è in una cripta (non c'è un'area per le cripte nella v1): l'infiltrato è scappato con la Rosa e si nasconde in città, alle Logge dei Tiratori di Piazza Quaranta Martiri. Il giocatore lo trova raccogliendo tre indizi.

### Proposta

- FRA' BERNARDO: Hanno profanato l'altare, vescovo Ubaldo! Ci hanno rubato la Rosa d'Argento.
- FRA' BERNARDO: Con quella benediciamo le guardie della notte. Senza, tremano davanti al Grifo.
- UBALDO (calmo): Chi è entrato, Bernardo?
- FRA' BERNARDO: Un pellegrino, diceva. Parlava come noi, ma pregava male. Ha preso la Rosa ed è sparito.
- UBALDO (deciso): Se è ancora in città, lo troveremo. Le porte sono chiuse anche per lui.
- OBIETTIVO: Trova chi ha rubato la Rosa d'Argento. Chiedi in giro.

### Attesa (presa, la Rosa non ancora ripresa)

- FRA' BERNARDO: La Rosa, vescovo Ubaldo. Chiedete in giro: qualcuno avrà visto quel pellegrino.

### Gli indizi

Tre NPC già presenti hanno una battuta in più finché la quest è attiva. L'ordine è libero. Ogni indizio imposta la sua bandiera, scritta sotto il nome dell'NPC. Nella v2 il mendicante della v1 è sostituito da Giordano il fontaniere (vedi [05_npc_amici.md](05_npc_amici.md)).

**Lucia la Tessitrice** (San Pietro). Imposta `INDIZIO_LUCIA`.

- LUCIA: Un pellegrino? Ne ho visto uno uscire dal chiostro di corsa, con un sacco stretto al petto.
- LUCIA: È sceso verso la piazza del mercato. I pellegrini veri non corrono mai.

**Venditore delle Logge** (Piazza Quaranta Martiri). Imposta `INDIZIO_VENDITORE`.

- VENDITORE: Ieri uno straniero ha pagato il pane con monete di Perugia. Mi ha detto di tacere.
- VENDITORE: Io sto zitto. Con voi, però, no.

**Giordano il fontaniere** (Piazza Quaranta Martiri, alla vasca vicino alle Logge). Imposta `INDIZIO_FONTANIERE`. Regola (README): con la quest attiva Giordano dice prima la sua battuta del DIGIUNO, che accende `INDIZIO_ACQUA`, e poi queste due.

- GIORDANO: Sotto le Logge dorme uno che non beve mai alla mia vasca. Strano, con questa sete.
- GIORDANO: Di notte si alza e guarda verso il monte, come se aspettasse qualcuno.

Con i tre indizi, sotto le Logge compare l'infiltrato:

- SISTEMA: Sotto le Logge dei Tiratori c'è qualcuno che non dorme.

### L'infiltrato

Regia: un uomo avvolto in un mantello da pellegrino, la mano sotto il mantello. Battaglia: l'infiltrato e due spie umbre. Non si fugge. Vinta, si accende `ROSA_RIPRESA`. Persa, l'infiltrato resta sotto le Logge.

- INFILTRATO: Il vescovo in persona. Dovevo immaginarlo: in questa città ficcate il naso dappertutto.
- GIORGIO (deciso): Ridacci la Rosa.
- INFILTRATO: Questa città mi ha cacciato una volta. Monaldo la Rosa la rivuole indietro.

Dopo la vittoria:

- INFILTRATO: Tenetevela, la vostra Rosa. Alla terza alba non ci sarà più nessuno da benedire.
- UBALDO (calmo): Alla terza alba vedremo. Intanto ci sarà qualcuno a pregare per te.
- UBALDO (preoccupato): Parli come noi.
- INFILTRATO: Ero dei Valmarcola. Lo sono ancora.
- SISTEMA: Hai ripreso la Rosa d'Argento. Riportala a Fra' Bernardo.

### Consegna

- FRA' BERNARDO: La Rosa! Integra, grazie al cielo. E grazie a voi, che col cielo avete buoni rapporti.
- FRA' BERNARDO: Stanotte i miliziani avranno la loro benedizione. E voi la mia, che vale meno ma è di cuore.
- FRA' BERNARDO: Sapete che la Rosa ce la donò Perugia? Altri tempi. Altri vescovi.
- FRA' BERNARDO: Prendete questa crescia sotto la cenere. Chi la mangia, si rialza anche quando è caduto.
- SISTEMA: Ricevi una Crescia sotto la cenere.
- SISTEMA: San Pietro ti è grato.

### Dopo

- FESTA: FRA' BERNARDO: La Rosa d'Argento oggi l'ho portata in piazza. È di Perugia, e l'hanno applaudita lo stesso.
- FAME: FRA' BERNARDO: Mi hanno chiesto se la Rosa si può vendere per il pane. Si potrebbe. Ma non c'è pane da comprare.
- ASSEDIO: FRA' BERNARDO: La Rosa è al suo posto. Di notte ci metto davanti uno sgabello, e sullo sgabello io.
- MATTINO: FRA' BERNARDO: La Rosa è al suo posto. Stamattina, con le campane, tremava anche lei.
- NOTTE: FRA' BERNARDO: Ho benedetto le guardie una per una. Nessuna ha tremato.
- DIGIUNO: FRA' BERNARDO: La Rosa è tornata sull'altare. Il pellegrino, spero, in una cella.

> Nota. «Benedizione Porta Vittoria» della Sez. 31A è un effetto dell'Atto III: nella v1 resta solo come battuta. L'infiltrato ha un nemico suo e combatte con due «spie umbre» degli Stradoni (vedi le battaglie nel README).

---

# Gli incarichi degli atti nuovi

Due incarichi facoltativi, dalle voci «Facoltative» della scaletta dell'Atto III. Le regole sono quelle di sopra, con due differenze: gli oggetti ci sono solo a incarico preso (prima nessuno sa dove cercare), e si prendono e si consegnano fino a `GUBBIO_SALVA`. Chi li ha fatti sente una battuta in più in A3-12b.

| Quest | Datore e luogo | Si prende | Obiettivo | Ricompensa |
| :-- | :-- | :-- | :-- | :-- |
| Q-SA02 Le castagne di Antonio | Monna Bice, Sant'Andrea | da `ATTO_II_INIZIATO` | 3 sacchi di castagne sul Monte Ingino | 3 Crescia di Pasqua; il forno dell'ospizio lavora |
| Q-SM02 La canzone intera | Bindo, San Martino | da `ATTO_III_INIZIATO` | 3 strofe da chi le ricorda ancora | 3 Biscotti all'anice; la canzone del 1140 si canta intera |

---

## Q-SA02 · Le castagne di Antonio

**Monna Bice** tiene il forno dell'ospizio, ai piedi di Sant'Andrea.

### Proposta

- BICE: Il forno dell'ospizio è caldo, monsignore. È il pane che manca.
- BICE: Un forno caldo e vuoto fa più freddo di uno spento.
- GIORGIO (preoccupato): La farina è contata, monna Bice. Pugno per pugno.
- BICE: Non chiedo farina. Chiedo qualunque cosa si possa macinare.
- ANTONIO (preoccupato): ...Qualunque cosa?
- UBALDO (calmo): Antonio. Hai la faccia di quando ti chiedono la legna.
- ANTONIO (preoccupato): Tre sacchi di castagne secche. Sul monte. Erano per l'inverno. Per un inverno brutto.
- GIORGIO (calmo): Eremita, guardati intorno.
- ANTONIO (calmo): ...Sì. È questo.
- OBIETTIVO: Trova i 3 sacchi di castagne di Antonio sul Monte Ingino.

### Attesa (presa, meno di 3 sacchi)

- BICE: Io tengo caldo il forno, monsignore. Tre sacchi, sul monte.
- ANTONIO (calmo): Lungo i tornanti, sul ciglio della strada. All'asciutto. Non sono uno sprovveduto.

### Monte Ingino: i sacchi

Regia: tre sacchi di tela sul ciglio, lungo gli stradoni: uno in basso, uno a metà, uno verso la cima.

- SISTEMA: Hai trovato un sacco di castagne. Ancora 2.
- SISTEMA: Hai trovato un sacco di castagne. Ancora 1.
- SISTEMA: Hai trovato l'ultimo sacco di castagne. Portalo a Monna Bice.

Al primo sacco, una volta sola:

- GIORGIO (calmo): Pesa più di me. Quanto doveva durare, questo inverno?
- ANTONIO (calmo): Dipendeva dagli ospiti. Non ne aspettavo.

### Consegna (contatore 3)

- BICE: Tre sacchi! E asciutti! Chi le ha seccate sapeva il fatto suo.
- ANTONIO (calmo): Fumo di quercia, quaranta giorni. Non si parla, si gira.
- BICE: Pane di castagne, allora. Dolce, scuro, e riempie. La prima infornata va all'ospizio.
- GIORGIO (calmo): Eremita, hai appena regalato l'inverno.
- ANTONIO (preoccupato): L'ho prestato. A mille persone.
- BICE: E voi prendete queste, monsignore. Le tenevo da Pasqua, per un giorno giusto.
- SISTEMA: Ricevi 3 fette di Crescia di Pasqua.
- SISTEMA: L'ospizio ti è grato.

### Dopo

- FESTA: BICE: Oggi tutti vogliono il pane bianco. Uno solo mi ha chiesto quello di castagne. Indovinate chi.
- FAME: BICE: Una fetta scura a testa, all'ospizio. Un vecchio l'ha annusata e ha detto: casa.
- ASSEDIO: BICE: Qualche castagna la lascio intera nel forno, così scoppietta. I bambini vengono ad ascoltarla.

---

## Q-SM02 · La canzone intera

**Bindo**, il ragazzo che impara la viella da Flaviano, sta vicino al Ponte di San Martino.

### Proposta

- BINDO: Flaviano mi ha insegnato tutte le canzoni, monsignore. Tutte meno una.
- BINDO: Quella del 1140, dei Valmarcola. Dice che è a metà, e che a metà sta bene.
- UBALDO (preoccupato): E le altre strofe, chi le sa?
- BINDO: Le sanno in tre. Un vecchio, uno che lavora la pietra, una che tesse. A me dicono: sei piccolo.
- GIORGIO (calmo): Tutto questo per una canzone?
- ANTONIO (calmo): Le canzoni che nessuno finisce sono le più lunghe.
- UBALDO (calmo): A me non possono dire che sono piccolo.
- OBIETTIVO: Trova chi ricorda le 3 strofe della canzone del 1140.

### Attesa (presa, meno di 3 strofe)

- BINDO: Un vecchio, uno che lavora la pietra, una che tesse. Io intanto tengo il tempo.

### Gli indizi

Le tre strofe le dicono tre NPC già presenti, dopo la loro battuta, finché l'incarico è attivo. L'ordine è libero.

**Vecchio sulla scalinata** (via XX Settembre). Imposta `STROFA_VECCHIO`.

- VECCHIO: La canzone? «Sette carri scesero piano, e la città guardava lontano.» Non la dicevo da allora.
- VECCHIO: Guardavo lontano anch'io, monsignore. Ero in prima fila.

**Berto il Tagliapietre** (Piazza Grande). Imposta `STROFA_BERTO`.

- BERTO: «La torre cadde in un solo mattino, la pietra buona fece un giardino.»
- BERTO: La smontai io. Le pietre le contai tutte, monsignore. Non me l'aveva chiesto nessuno.

**Lucia la Tessitrice** (San Pietro). Imposta `STROFA_LUCIA`.

- LUCIA: «Una bambina contò le finestre: la sua era l'ultima, verso le ginestre.»
- LUCIA: Questa strofa l'ho messa io. La bambina portava uno scialle mio, e non l'aveva ancora pagato.

Con le tre strofe:

- SISTEMA: Hai le tre strofe. Portale a Bindo, a San Martino.

### Consegna (contatore 3)

- BINDO: Aspettate, aspettate. I carri, la torre, le finestre... Adesso gira! Maestro! Maestro Flaviano! È intera!
- FLAVIANO: Lo so che è intera, Bindo. L'avevo tagliata io.
- FLAVIANO: Alla fine c'è una porta che si chiude, monsignore. E chi la benedice.
- UBALDO (preoccupato): La benedissi io, Flaviano. Undici anni fa.
- FLAVIANO: Per questo a voi non l'ho mai cantata.
- UBALDO (calmo): Cantala. Piano, se vuoi. Ma tutta.
- BINDO: Questi li manda mia madre: per chi porta le strofe, ha detto.
- SISTEMA: Ricevi 3 Biscotti all'anice.
- SISTEMA: San Martino ti è grato.

### Dopo

- FESTA: BINDO: L'ho cantata in piazza! Ho sbagliato una parola, e un signore alto me l'ha corretta. Aveva gli occhi lucidi.
- FAME: BINDO: La canto piano, la sera, sotto le mura. Da fuori qualcuno la fischia insieme a me. La sa tutta.
