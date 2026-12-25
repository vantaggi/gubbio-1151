# Bilanciamento della v1 (F8)

3 nov 2026. Strumento: `tools/bilanciamento.py` (gioca il mirror Python della battaglia, identico al C++, ai livelli veri della storia). Obiettivi controllati da `tests/test_bilanciamento.py`.

## Piloti
- **forte**: il pilota del mirror, quasi ottimo.
- **medio**: un giocatore plausibile, sceglie a caso fra le mosse sensate (abilità di firma, Muro della Fede quando qualcuno è sotto metà, qualche carica). È il riferimento per la difficoltà.
- **debole**: solo l'Attacco, sempre.
Nessun pilota usa gli oggetti: chi gioca con Crescia e Biscotti sta meglio dei numeri qui sotto.

## Cosa è cambiato
Prima di F8 a Corrado si arrivava al **livello 3** (55 + 36 + 60 = 151 punti) e il pilota medio lo batteva il 44% delle volte. L'esperienza dei nemici è salita (`include/progressione.h`, ESPERIENZA_NEMICO = 35, 45, 200, 27, 60), le statistiche no:

| Scontro | Esperienza | Livello all'arrivo | Livello all'arrivo con le 3 quest |
| :-- | --: | --: | --: |
| Pattuglia Perugina | 115 | 1 | 3 |
| Imboscata agli Stradoni | 81 | 3 | 4 |
| Spettri del Dubbio | 120 | 4 | 5 |
| Corrado | 200 | 5 | 6 |

Ogni quest dà **55 punti** a ogni Santo (`progressione::ESPERIENZA_QUEST`, data da `storia::consegna_quest()`; `tools/bilanciamento.py` legge il numero dal C++). Lo scudo in meno passa da `scudi_in_meno` del mirror, la stessa manopola del C++.

## F10: i nemici che mancavano (4 nov 2026)
Tre incontri nuovi, coi nemici nuovi in `include/battaglia_dati.h` (il Guerriero della Roccia: 520 PV, Difesa 62, resiste al fisico, debole alla Fiamma; l'infiltrato: 300 PV, rapido, colpisce chi ha meno PV come le spie):

| Scontro | Nemici | Esperienza | Quando |
| :-- | :-- | --: | :-- |
| Guerrieri della Roccia (B-03) | 2 Guerrieri della Roccia | 40 | obbligatorio, fra gli Spettri e Corrado, a metà della scena B-03 |
| Guardia della fornace (Q-SM01) | 1 Guerriero della Roccia | 20 | facoltativo, tre volte (una per blocco di ferro), dall'ultimatum |
| L'infiltrato delle Logge (Q-SP01) | l'infiltrato e 2 spie umbre | 84 | facoltativo, dal digiuno, con i tre indizi |

L'esperienza dei nemici nuovi (`ESPERIENZA_NEMICO` = 35, 45, 200, 27, 60, **20, 30**) è bassa di proposito, perché i livelli all'arrivo da Corrado non cambino:
- **senza quest**: 115 + 81 + 120 + 40 = **356** punti, livello **5** (il 6 è a 470);
- **con le tre quest e tutte le facoltative**: 356 + 165 + 3 × 20 + 84 = **665** punti, livello **6** (il 7 è a 680: restano 15 punti di margine, e un'altra guardia da 20 basterebbe a passare al 7; lo provano `livello_con_un_altra_guardia()` in `src/autotest_quest.cpp` e `test_negativa_facoltative_troppo_generose`).

`tools/bilanciamento.py` conta le facoltative tutte all'inizio nello scenario con le quest (il caso peggiore per i livelli) e misura le facoltative al livello più basso con cui si possono affrontare: la fornace al livello 1, l'infiltrato al 3 (il digiuno comincia dopo la Pattuglia). Il mirror gioca sempre in tre: al livello 1 una guardia della fornace affrontata prima di salvare Antonio si combatte in due, senza il fuoco che rompe lo scudo (più lunga, da provare a mano).

## F10: i Ceri risvegliati (4 nov 2026)
Da A1-08 (`CERI_RISVEGLIATI`, accesa a fine scena) ogni Santo entra in battaglia con **15 punti percentuali** di Fervore in più del suo massimo, mai oltre il massimo: Ubaldo 80 → 95%, Giorgio 45 → 60%, Antonio 20 → 35% (`battaglia::FERVORE_CERI`, `storia::ceri_accesi()`; nel mirror la manopola `ceri`, come `scudi_in_meno`). È il «Fervore che parte più alto» di `docs/bandiere_da_fare.md`: non tocca il massimo né il guadagno durante lo scontro.

Nell'ordine della storia la bandiera viene **prima dei Guerrieri di B-03 e di Corrado** (A1-08 → A1-09 → B-01...B-04), quindi le loro righe qui sotto sono misurate coi Ceri (`DOPO_I_CERI` di `tools/bilanciamento.py`). Gli Spettri si combattono dentro A1-08, prima che la bandiera si accenda: senza. Le facoltative (guardie, infiltrato) restano misurate senza, al livello più basso, cioè prima del rito.

Effetto su Corrado (pilota medio, 200 semi): al livello 5 dal **59%** al **61%**; al livello 6 con le quest e lo scudo in meno dal 74% al **75%**, ancora dentro gli obiettivi. Con 10 punti invece di 15 il pilota forte coi Guerrieri passava a 8 round (fuori dai 3-6): con 15 restano 4. Anche a Fervore pieno Corrado al livello 5 non supera il 66%, e al livello 3 coi Ceri resta sotto il 55% (`test_negativa_corrado_troppo_presto`).

Le firme: 200 battaglie in più in `ATTESE_CERI` (Corrado e i Guerrieri, 50 semi × 2 piloti), confrontate col C++ da `src/autotest_battaglia.cpp`; le 700 di prima non cambiano.

## MNEG: il Venditore delle Logge (4 nov 2026)
La bottega (`include/negozio.h`) vende solo Crescia (30 Denari) e Biscotti (20), a scorte limitate: 3 + 3 fino al rientro (2 Crescia col borgo dentro le mura), altre 2 Crescia nella notte. I Denari li danno i nemici sulla mappa (Corrado no) e non toccano l'esperienza, quindi i livelli d'arrivo a Corrado non cambiano. Il caso peggiore per il bilanciamento è arrivarci con la bisaccia piena, 5 Crescia e 5 Biscotti (`BISACCIA_PIENA` di `tools/bilanciamento.py`): il mirror ora sa usare un consumabile (`T_OGGETTO`, come `Battaglia::usa_oggetto`) e il pilota medio mangia una Crescia per chi scende sotto un terzo dei PV (70% delle volte) e un Biscotto per chi brucia forte. Le firme del mirror non cambiano: il pilota forte e il debole non mangiano.

Effetto su Corrado (pilota medio, coi Ceri, 200 semi): al livello 5 dal 61% al **59%**; al livello 6 con le quest e lo scudo in meno dal 75% al **74%**. Una Crescia costa il turno di chi la usa e i suoi 100 PV contano poco contro i colpi di Corrado: anche con 99 Crescia da 9999 PV il medio non supera il 68%. Lo prova `test_corrado_con_la_bisaccia_piena`, e `test_il_medio_mangia_davvero` che la prova non sia vuota.

## Il Fervore della versione definitiva (25 dic 2026, D151)
Prima la barra era diversa per ognuno (180, 120, 210 al livello 1), cresceva col livello e i costi no; Ubaldo partiva all'80% e la mossa finale la pagava sempre, Giorgio e Antonio quasi mai (contro Corrado, pilota medio: 100, 7 e 4 partite su 100). E quella di Giorgio, contro Corrado che non brucia, faceva danno zero.

Ora:
- barra di **150** per tutti e tre, che **non cresce** col livello; si parte a **metà**, coi Ceri al 65%;
- **+15 a ogni round** a chi è in piedi (`FERVORE_A_TURNO`), oltre ai guadagni di prima (Giorgio colpito 15, Antonio dall'ustione 10, Ubaldo dal Muro 20);
- il Muro della Fede costa **15** (prima 25) e continua a rendere 20;
- la mossa finale fa il **450%** (prima 350) e Corrado non respinge più quella di Giorgio, anche se non brucia: l'Attacco e il Fendente sì, come prima;
- Corrado: PV **1680** (prima 1520), Attacco **101** (prima 95), gli stessi 4 scudi;
- due aiuti nel pannello della battaglia, una volta per partita: che cos'è la barra gialla, e quando il Fervore basta per la Suprema (`battaglia::aiuto_da_dare()`, `GameState::aiuti_visti`).

Piloti nuovi di `tools/bilanciamento.py`: **curioso** (come il medio, ma carica la mossa finale appena può), **accorto** e **accorto_senza** (un gioco ordinato, con e senza la mossa finale). Contro Corrado, coi Ceri, 200 semi:

| | livello 5 | livello 6, quest e scudo in meno | obiettivo |
| :-- | --: | --: | :-- |
| medio | 62%, 7 round | 68%, 7 | 55-75% |
| curioso | 67%, 5 | 70%, 5 | 55-80% |
| accorto | 100%, 5 | 100%, 4 | non più lungo di senza |
| accorto senza mossa finale | 100%, 6 | 100%, 6 | |
| mossa finale pagabile almeno una volta (Ubaldo, Giorgio, Antonio; medio) | 91, 93, 100% | 88, 90, 100% | almeno 80% |

Gli obiettivi li controlla `tests/test_bilanciamento.py`. Le firme della battaglia sono cambiate tutte: mirror, `include/battaglia_attese.h` e il log del GBA si sono rigenerati insieme. Le misure delle sezioni sopra sono quelle della versione 1.

## Il primo scontro a ondate (25 dic 2026, atto II)
Il primo capo dell'atto II arriva dopo una prima ondata di due balestrieri (`INCONTRO_VALERIO`); prima di lui ci sono due vedette, che si possono schivare (`INCONTRO_CAGLI`, 90 punti l'una). Vale 150 punti, e nessuna difesa speciale: colpisce due volte per round e una volta ogni due la pece lascia l'ustione, che i Biscotti tolgono.

| Come ci si arriva | livello | forte | medio | curioso | solo Attacco | mossa finale pagabile |
| :-- | --: | :-- | :-- | :-- | :-- | :-- |
| senza quest, vedette schivate | 6 | 100%, 9 round | 69%, 12 | 83%, 10 | 0% | 90, 88, 100% |
| senza quest, vedette battute | 7 | 100%, 8 | 78%, 12 | 96%, 10 | 0% | 88, 85, 99% |
| tutto fatto | 8 | 100%, 7 | 93%, 11 | 98%, 8 | 0% | 94, 80, 100% |

E' piu' lungo di Corrado (le ondate) ma un po' piu' facile per chi usa le mosse finali. Le firme: 200 battaglie in piu' (900 in tutto), le 700 di prima non cambiano. Obiettivi in `tests/test_bilanciamento.py`, classe `AttoSecondo`.

## La Crescia sotto la cenere (25 dic 2026)

Il premio di Q-SP01 rialza da solo, a fine round e una volta, un Santo caduto (`Battaglia::rialza`, `CENERE_PV`): torna con un quarto dei PV. Pilota medio contro Corrado coi Ceri, 200 semi:

| | senza | con la Cenere |
| :-- | :-- | :-- |
| livello 5 | 62% | 87% |
| livello 5, scudo in meno | 69% | 93% |
| livello 6 | 64% | 92% |
| livello 6, scudo in meno | 68% | 96% |

Con metà dei PV si arrivava al 98%. Il solo Attacco resta allo 0%. L'obiettivo 55-75% vale per chi non ha il premio: chi ha fatto l'incarico più lungo se l'è guadagnato, e se un Santo cade prima la Cenere è già spesa quando arriva Corrado. Le firme: 100 battaglie in più (`ATTESE_CENERE`), le altre non cambiano.

## Il secondo scontro con Corrado (25 dic 2026, atto II)
Due ondate (`INCONTRO_PASSO`), o la seconda sola (`INCONTRO_PASSO_CORRADO`) per una scelta fatta nell'atto I. La mossa nuova è lo **Scudo Alto**: un round sì e uno no il nemico si ripara per primo e, finché è al riparo, il fuoco non lo accende; i danni passano lo stesso. Così l'ustione, che nell'atto I si teneva accesa sempre, va messa nel round giusto. Il nome della mossa e la nota compaiono nel pannello prima che agisca.

| Scontro | livello | forte | medio | curioso | solo Attacco |
| :-- | --: | :-- | :-- | :-- | :-- |
| due ondate | 7 | 100%, 10 round | 80%, 13 | 79%, 11 | 0% |
| due ondate | 8 | 100%, 10 | 90%, 13 | 92%, 11 | 0% |
| seconda sola | 7 | 100%, 5 | 88%, 9 | 91%, 6 | 0% |
| seconda sola | 8 | 100%, 4 | 90%, 9 | 90%, 6 | 0% |

Chi perde sceglie «Riprova lo scontro», come nel duello dell'atto I. Le firme sono 1100 (200 in più); le prime 900 non cambiano. Lo scudo in meno di Corrado (il consiglio di Rufino o la quest del ferro) vale solo nell'atto I: la corazza qui è rifatta.

## L'atto III (25 dic 2026)
Tre regole nuove, una per scontro, dette a parole nel pannello mentre succedono:

- **si infuria**: in una coppia, chi resta solo attacca una volta in più per round ma ha la difesa dimezzata. Conviene ferirli tutti e due e abbatterli vicini;
- **stoffa**: un nemico che solo la Fiamma tocca, e che toglie 15 di Fervore a chi ne ha di più (non a chi ha già caricato la mossa finale). La scheda della mossa dice «non serve» prima di sceglierla;
- **insieme**: contro l'ultimo capo le tre mosse finali nello stesso round tolgono anche il 30% dei PV massimi. Alla seconda ondata il Fervore dei tre riparte da almeno metà.

La torre e la porta hanno due misure (una scelta o una quest fatta tolgono un'ondata) e la porta può anche non combattersi. Le sentinelle del campo si schivano. Punti: soldati scelti 30 e 35, i due della coppia 120, la stoffa 60, l'ultimo capo 200.

| Percorso | livelli | torre | coppia | porta | ultimo capo (medio, curioso, insieme) | livello alla fine |
| :-- | :-- | --: | --: | --: | :-- | --: |
| corto (misure brevi) | 8-9 | 93% | 85% | 100% | 68%, 93%, 100% | 9 |
| lungo | 8-9 | 83% | 85% | 78% | 68%, 93%, 100% | 10 |
| tutto fatto, sentinelle battute | 9-11 | 95% | 98% | 96% | 98%, 100%, 100% | 11 |

Le percentuali senza nome sono del pilota medio; il forte vince sempre, chi usa solo Attacco mai. Chi perde sceglie «Riprova lo scontro». Le firme sono 2000 (800 in più per l'atto III, 100 per la pattuglia di notte, qui sotto). Obiettivi in `tests/test_bilanciamento.py`, classe `AttoTerzo`.

**La pattuglia di notte** (A2-03b, facoltativa): cinque nemici dell'atto I in due ondate, ai livelli 5-7. Il pilota medio e chi usa solo Attacco vincono sempre (8 e 25 round): è una deviazione, il prezzo si paga in Crescia e in tempo, non in sconfitte. Dà 195 punti e non cambia i livelli d'arrivo.

## Risultati (200 semi)

| Scontro | forte | medio | debole |
| :-- | :-- | :-- | :-- |
| Pattuglia (liv 1) | 100%, 3 round | 100%, 6 | 98%, 23 |
| Imboscata (liv 3) | 100%, 3 | 100%, 3 | 100%, 6 |
| Spettri (liv 4) | 100%, 4 | 100%, 3 | 100%, 12 |
| Guerrieri della Roccia (liv 5, coi Ceri) | 100%, 3 | 100%, 5 | 100%, 24 |
| Corrado (liv 5, coi Ceri) | 100%, 4 | **62%**, 7 | 0% |
| Corrado (liv 6, coi Ceri, con quest e scudo in meno) | 100%, 4 | **68%**, 7 | 0% |
| Guardia della fornace (liv 1) | 100%, 3 | 100%, 3 | 100%, 18 |
| L'infiltrato (liv 3) | 100%, 3 | 100%, 4 | 100%, 8 |

Obiettivi: scontri normali vinti oltre il 90% in 3-6 round (forte e medio); Corrado 55-75% per il pilota medio al livello atteso; nessun livello in cui Corrado si batte con il solo Attacco. Tutti rispettati. Con la bisaccia piena il medio batte Corrado il 59% delle volte al livello 5; senza i Ceri il 58%.

## Da rifare dopo
- Le quest ora sono giocabili (SV2c): ricontrollare con le quest fatte una alla volta e non tutte all'inizio. Con F10 le battaglie facoltative sono quattro (tre guardie delle fornaci, l'infiltrato con le sue spie: 144 punti) e B-03 ne aggiunge una obbligatoria (40): con tutto si arriva a Corrado con 665 punti, ancora al livello 6; lo prova `livello_con_l_infiltrato()` in `src/autotest_quest.cpp`.
- La regola "Ubaldo non usa il cibo da DIGIUNO a B-05" (ora nel codice, `storia::a_digiuno()`) tocca solo gli oggetti, che i piloti non usano: nessun effetto qui.
- Prova a mano di Cioti: se Corrado risulta troppo duro o troppo facile, si tocca solo la sua scheda in `battaglia_dati.h` e si rigenera.
