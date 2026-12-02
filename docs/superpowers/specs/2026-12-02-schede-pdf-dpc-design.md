# Schede PDF DPC — Insuline non DPC e Ricetta medica

## Intento

Ampliare il portale DPC con due nuove schede che rendono consultabili, senza alterare la fonte, le pagine ufficiali del **Documento di Controllo dell’appropriatezza prescrittiva** dedicate alle insuline rapide e alle ricette mediche.

## Fatti verificati

- `docs/dpc-controllo-appropriatezza.pdf` contiene 71 pagine.
- La pagina 64 contiene la sezione **“INSULINE RAPIDE a far data dal 20/06/2022”** e la tabella dei farmaci a maggior/minor costo.
- La pagina 68 contiene **“La Ricetta Medica”** (ripetibile, non ripetibile, isotretinoina/acitretina, limitativa).
- La pagina 70 contiene **“La Ricetta Veterinaria”**.
- Il portale usa due vasi di navigazione: elenco in `index_list.html` e sfere in `home.html`.
- Il testo delle pagine 68 e 70 è estraibile con `pdftotext -layout`.
- La tabella delle insuline rapide a pagina 64 è un'**immagine raster** incorporata: non è estraibile come testo e va trascritta dall'originale (verificata a 300 dpi).

## Obiettivi

1. Creare `insuline_non_dpc.html` con la tabella delle insuline rapide e le regole di dispensazione della pagina 64, in HTML.
2. Creare `ricetta_medica.html` con il testo delle pagine 68 e 70 riorganizzato in sezioni leggibili, in HTML.
3. Rendere entrambe le schede raggiungibili dal menu elenco e dalla vista a sfere.
4. Conservare tema, guardia del consenso e piè di pagina.
5. Verificare comportamento desktop/mobile e pubblicazione online.

## Non obiettivi

- Non incorporare o linkare il PDF: il contenuto deve stare nella pagina.
- Non modificare il PDF originale.
- Non aggiungere dati al JSON o ai flussi di sincronizzazione.
- Non rivedere il design generale del portale.

## Vincoli

- Fedeltà: il contenuto normativo va riportato senza reinterpretazioni; la citazione della fonte resta testuale (pagina del DPC).
- Accessibilità: ogni tabella ha `caption`, intestazioni `th` con `scope` ed è contenuta in un contenitore scrollabile.
- Responsive: nessun overflow orizzontale della pagina; le tabelle larghe scorrono nel proprio contenitore.
- Coerenza: riusare `theme.css`, `theme.js`, `consent.js` e la struttura delle pagine esistenti.

## Approccio di implementazione

### `insuline_non_dpc.html`

- Un `main` semantico con un solo `h1`: “Insuline non DPC”.
- Riga di fonte testuale (DPC, pagina 64).
- Due tabelle (`table.data-table`) per ATC A10AB04 e A10AB05, con colonne Molecola, Specialità, AIC, Prezzo, Costo fiala, Prezzo unitario, DDD, Costo DDD; le righe a maggior costo/DDD sono evidenziate e legenda esplicita.
- Sezione “Cosa deve verificare il farmacista”: pazienti naive (`prescrizione di terapia a maggior costo`), pazienti già in trattamento (`continuità terapeutica`), esclusione dei farmaci a minor costo/DDD e divieto di sostituzione automatica originator/biosimilare.

### `ricetta_medica.html`

- Un `main` semantico con un solo `h1`: “Ricetta medica”.
- Sezione “La Ricetta Medica” (pagina 68): compilazione, spedibilità (DPR 371/98), ripetibile, non ripetibile con tabella NORLEVO, isotretinoina e acitretina, limitativa con elenco dei farmaci e avviso CAVERJECT.
- Sezione “La Ricetta Veterinaria” (pagina 70): REV, credenziali, stampa, spedizione, sostituzione, conservazione, emergenze.

### Navigazione e documentazione

- `index_list.html`: due nuove voci nel menu laterale, subito dopo “Insuline in DPC”.
- `home.html`: due nuove sfere.
- `README.md`: nuove pagine nell’elenco.

## Verifica

- Test browser automatico: nessun iframe PDF, presenza dei dati chiave delle pagine 64, 68 e 70, navigazione da menu e sfere.
- Validatore dei link e controlli del repository.
- Rendering locale Chromium a desktop e telefono, senza errori console e senza overflow.
- Controllo online dell’URL pubblicato.

## Decisioni

- **Decisione:** riportare tabelle e testo direttamente in HTML, senza `iframe` né link al PDF.
- **Motivo:** l’utente ha chiesto esplicitamente di estrarre il contenuto e riportarlo nelle pagine, non di aprire il documento.
- **Decisione:** trascrivere a mano la tabella delle insuline rapide.
- **Motivo:** a pagina 64 è un’immagine raster, non testo; i valori sono stati verificati sul rendering a 300 dpi.
- **Decisione:** inserire pagine 68 e 70 nella stessa scheda “Ricetta medica”.
- **Motivo:** la pagina 70 è il proseguimento tematico della ricetta veterinaria, richiesta dall’utente.
- **Approvazione:** l’utente ha confermato l’implementazione e il push sul repository DPC il 2 dicembre 2026, e ha poi chiesto la sostituzione dell’incorporamento PDF con il contenuto estratto.
