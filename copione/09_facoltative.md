# Le scene facoltative

Le scene che la storia non aspetta: si può arrivare in fondo senza vederle. Stanno in un file loro, l'ultimo, perché il salvataggio ricorda le scene per posto: aggiunte in mezzo sposterebbero tutte le altre. Il codice dice dopo quale scena si aprono.

---

## A2-03b · Le dieci case

| | |
| :-- | :-- |
| Luogo | Sant'Agostino, nel borgo fuori Porta Romana, la prima notte |
| Condizione | `BORGO_FUORI` e non `VALERIO_SCONFITTO` (dopo A2-03) |
| Imposta | `BORGO_ACCOLTO`, solo con «Apri Porta Romana» |
| Battaglia | una pattuglia di Perugia, due ondate |

Regia: le dieci case rimaste in piedi, senza un lume. Andreuccio è seduto davanti alla chiesa; dietro la porta socchiusa, Lauretta e Nicoluccio.

- ANDREUCCIO: Siete venuto davvero, monsignore. Parliamo piano: i bambini dormono già vestiti.
- ANDREUCCIO: Di giorno la milizia basta. Di notte no. Non lo chiedo per me, lo chiedo per loro.
- UBALDO (preoccupato): Quella porta la tenni chiusa io, Andreuccio.
- ANDREUCCIO: Lo so, monsignore. Per questo lo chiedo a voi.
- NICOLUCCIO: Mamma, ci sono delle lanterne nella vigna. Cinque. Le ho contate due volte.
- GIORGIO (deciso): Cinque anche per me. Vengono dalla strada di Perugia, e non cantano.
- ANTONIO (calmo): Cercano il grano. Troveranno tre persone di cattivo umore.
- GIORGIO (deciso): Andreuccio, tutti dietro di noi! Stanotte il borgo non si tocca.

### Dopo la vittoria

Regia: le lanterne rotolano nel fosso. Dalle case, una alla volta, si aprono le finestre.

- GIORGIO (calmo): Scappano verso la piana. Torneranno, padre, e saranno di più.
- LAURETTA: Il conto lo sapete già, monsignore. Con noi dentro, il grano dura un giorno in meno.
- ANTONIO (calmo): Una porta chiusa si può riaprire. Basta che uno dica di avere sbagliato.
- SISTEMA: Se apri al borgo, il venditore delle Logge avrà meno da vendere.
- SCELTA: Apri Porta Romana / Non stanotte

Se «Apri Porta Romana» (`BORGO_ACCOLTO`):

- UBALDO (deciso): Fazio, apri Porta Romana. Ho sbagliato io, e si rimedia stanotte.
- FAZIO: L'argano l'ho unto ieri, monsignore. Non si sa mai.
- ANDREUCCIO: Prima Lauretta e il bambino. Poi gli altri. Io per ultimo, che conosco la strada.
- NICOLUCCIO: Settanta! Siamo entrati tutti. Ho contato anche il mulo, quindi settantuno.
- ANTONIO (calmo): Avevo promesso di ricordartelo per sette giorni, vescovo. Mi hai tolto il lavoro.
- SISTEMA: Il borgo è dentro le mura, accampato in Sant'Andrea.

Se «Non stanotte»:

- UBALDO (preoccupato): Non stanotte. Il grano è di tutti, e i giorni sono ancora tanti.
- LAURETTA: Allora teniamo spente le luci. Al buio sembriamo di meno.
- ANDREUCCIO: La guardia la faccio io, monsignore. Voi andate: la gola non aspetta.

Regia: la bandiera cambia da qui in poi le battute di Andreuccio e di Lauretta (vedi `05_npc_amici.md`), la bottega delle Logge e chi parla al primo sasso (A2-12).
