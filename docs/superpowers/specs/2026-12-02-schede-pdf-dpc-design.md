# Schede PDF DPC — Insuline non DPC e Ricetta medica

## Intento

Ampliare il portale DPC con due nuove schede che rendono consultabili, senza alterare la fonte, le pagine ufficiali del **Documento di Controllo dell’appropriatezza prescrittiva** dedicate alle insuline rapide e alle ricette mediche.

## Fatti verificati

- `docs/dpc-controllo-appropriatezza.pdf` contiene 71 pagine.
- La pagina 64 contiene la sezione **“INSULINE RAPIDE a far data dal 20/06/2022”** e la tabella dei farmaci a maggior/minor costo.
- La pagina 68 contiene **“La Ricetta Medica”** (ripetibile, non ripetibile e limitativa).
- La pagina 70 contiene **“La Ricetta Veterinaria”**.
- Il portale usa due vasi di navigazione: elenco in `index_list.html` e sfere in `home.html`.

## Obiettivi

1. Creare `insuline_non_dpc.html` con la pagina 64 del DPC incorporata.
2. Creare `ricetta_medica.html` con le pagine 68 e 70 del DPC incorporate.
3. Rendere entrambe le schede raggiungibili dal menu elenco e dalla vista a sfere.
4. Conservare tema, guardia del consenso, piè di pagina e link al documento ufficiale.
5. Verificare comportamento desktop/mobile e pubblicazione online.

## Non obiettivi

- Non trascrivere o reinterpretare il contenuto normativo.
- Non modificare il PDF originale.
- Non aggiungere dati al JSON o ai flussi di sincronizzazione.
- Non rivedere il design generale del portale.

## Vincoli

- Accessibilità: ogni PDF incorporato deve avere un `title` descrittivo; deve essere presente un link testuale alla pagina ufficiale.
- Responsive: il contenuto PDF deve adattarsi alla larghezza disponibile e restare utilizzabile su telefono.
- Coerenza: riusare `theme.css`, `theme.js`, `consent.js` e la struttura delle pagine esistenti.
- Fonte: il frammento `#page=N` apre la pagina fisica corretta nel visualizzatore PDF del browser.

## Approccio di implementazione

### `insuline_non_dpc.html`

- Un `main` semantico con un solo `h1`: “Insuline non DPC”.
- Breve testo introduttivo che identifica la fonte.
- Un `iframe` same-origin verso `docs/dpc-controllo-appropriatezza.pdf#page=64`, con titolo accessibile e caricamento lazy.
- Link visibile “Apri la pagina 64 del DPC” verso la stessa fonte.

### `ricetta_medica.html`

- Un `main` semantico con un solo `h1`: “Ricetta medica”.
- Due sezioni distinte:
  - “La Ricetta Medica” → pagina 68;
  - “La Ricetta Veterinaria” → pagina 70.
- Un `iframe` per ciascuna pagina, ciascuno con titolo accessibile e link diretto alla pagina PDF.

### Navigazione e documentazione

- `index_list.html`: due nuove voci nel menu laterale, subito dopo “Insuline in DPC”.
- `home.html`: due nuove sfere.
- `README.md`: nuove pagine nell’elenco.

## Verifica

- Test browser automatico: le due voci aprono le risposte schede; ogni scheda espone gli iframe con il fragmento corretto.
- Suite `pytest` e validatore dei link.
- Rendering locale Chromium a desktop e telefono, senza errori console.
- Controllo online dell’URL pubblicato e del PDF alla pagina richiesta.

## Decisioni

- **Decisione:** usare `iframe` anziché ritagliare la pagina come immagine.
- **Motivo:** mantiene la fonte ufficiale navigabile e fedele senza duplicare o trascrivere dati normativi.
- **Decisione:** inserire pagine 68 e 70 nella stessa scheda “Ricetta medica”.
- **Motivo:** l’utente ha richiesto che la pagina 70 fosse aggiunta “allo stesso modo”; la pagina 70 è il proseguimento tematico della ricetta veterinaria.
- **Approvazione:** l’utente ha confermato l’implementazione e il push sul repository DPC il 2 dicembre 2026.
