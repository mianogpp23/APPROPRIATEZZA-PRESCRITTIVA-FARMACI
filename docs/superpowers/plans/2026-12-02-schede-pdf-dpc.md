# Schede PDF DPC — piano di implementazione

> **Per l’agente AI:** eseguire i task in ordine con TDD e usare `executing-plans`; la verifica finale deve includere test, browser e sito online.

**Obiettivo:** aggiungere al portale DPC le schede “Insuline non DPC” (pagina 64) e “Ricetta medica” (pagine 68 e 70), rendendole raggiungibili da lista e sfere.

**Architettura:** due pagine statiche indipendenti incorporano il PDF DPC tramite `iframe` same-origin con frammenti `#page=N`. Le due vasi di navigazione restano le uniche modifiche di integrazione; il JSON non è coinvolto.

**Tecnologia:** HTML5 statico, CSS esistente, JavaScript browser esistente, Python/Playwright per il test di regressione, GitHub Pages.

**Specifica:** `docs/superpowers/specs/2026-12-02-schede-pdf-dpc-design.md`

## Vincoli globali

- Non modificare `docs/dpc-controllo-appropriatezza.pdf` né i dati normativi.
- Mantenere `consent.js`, `theme.css`, `theme.js` e il piè di pagina delle pagine esistenti.
- Ogni `iframe` deve avere un titolo accessibile e un link testuale alla pagina PDF.
- Nessuna dipendenza nuova.
- Il push è autorizzato esplicitamente per `mianogpp23/APPROPRIATEZZA-PRESCRITTIVA-FARMACI`.

## Review focus

- La pagina 64 deve effettivamente aprire la pagina fisica 64, non la prima pagina.
- La scheda Ricetta medica deve contenere entrambe le pagine 68 e 70, non una sola.
- Le nuove voci devono funzionare sia dal menu a elenco sia dalla vista a sfere.
- Il consenso del portale non deve reindirizzare le nuove pagine.
- L’iframe deve avere un nome accessibile e il layout non deve superare la larghezza su telefono.

---

### Task 1: Schede e navigazione

**File:**
- Creare: `scripts/validazione/test_schede_pdf.py`
- Creare: `insuline_non_dpc.html`
- Creare: `ricetta_medica.html`
- Modificare: `index_list.html`
- Modificare: `home.html`
- Modificare: `README.md`

- [ ] **Passo 1: scrivere il test browser RED**

Il test deve avviare `serve.sh` su una porta libera, impostare `dpc-consenso=1`, quindi verificare nel browser:
1. la voce “Insuline non DPC” apre `insuline_non_dpc.html`;
2. la voce “Ricetta medica” apre `ricetta_medica.html`;
3. la prima scheda contiene un PDF iframe `#page=64` con titolo non vuoto;
4. la seconda scheda contiene PDF iframe `#page=68` e `#page=70`, entrambe con titolo non vuoto;
5. la vista a sfere contiene link con href e label corretti.

- [ ] **Passo 2: eseguire il test e verificare il fallimento**

Comando: `python3 scripts/validazione/test_schede_pdf.py`

Atteso: FAIL perché le nuove pagine e le nuove voci non esistono.

- [ ] **Passo 3: implementare le due pagine e le voci**

- `insuline_non_dpc.html`: `h1`, fonte, iframe `#page=64`, link diretto.
- `ricetta_medica.html`: `h1`, due sezioni, iframe `#page=68` e `#page=70`, link diretti.
- `index_list.html`: due `<a class="item" data-href="…">`.
- `home.html`: due oggetti `{label, href}`.
- `README.md`: due righe nella tabella delle pagine.

- [ ] **Passo 4: eseguire il test e verificare il GREEN**

Comando: `python3 scripts/validazione/test_schede_pdf.py`

Atteso: tutti i controlli superati e nessun errore console.

- [ ] **Passo 5: eseguire la suite e i controlli del repository**

Comandi:
- `python3 scripts/validazione/test_schede_pdf.py`
- `pytest -q scripts/validazione/test_verifica_link.py`
- `python3 scripts/validazione/verifica_link.py`
- `git diff --check`

Atteso: test verdi, link senza problemi, diff senza errori. La raccolta `pytest -q` completo resta bloccata dal test storico obsoleto `test_index.py`, già documentato in `LOG.md`.

- [ ] **Passo 6: commit**

Messaggio: `feat: aggiunge schede PDF per insuline e ricette`

---

### Task 2: Verifica visiva e pubblicazione

**File:**
- Verificare: `insuline_non_dpc.html`, `ricetta_medica.html`, `index_list.html`, `home.html`

- [ ] **Passo 1: controllo Impeccable**

Comando: `/home/k10/.pi/agent/skills/impeccable/scripts/impeccable detect --json insuline_non_dpc.html ricetta_medica.html index_list.html home.html`

Atteso: nessun problema introdotto dalla modifica.

- [ ] **Passo 2: verifica browser locale desktop e telefono**

Avviare il server locale e controllare 1440×900 e 390×844:
- nuovo menu e nuove sfere visibili;
- iframe e link alla fonte visibili;
- nessun overflow orizzontale;
- console priva di errori.

- [ ] **Passo 3: push autorizzato e attesa deploy**

Verificare prima del push che `origin` sia `mianogpp23/APPROPRIATEZZA-PRESCRITTIVA-FARMACI`, poi eseguire `git push origin main`.

- [ ] **Passo 4: verifica online**

Controllare:
- nuova scheda su `index_list.html`;
- disponibilità di `insuline_non_dpc.html` e `ricetta_medica.html`;
- caricamento del PDF con il fragmento richiesto;
- link e assenza di errori 404.

- [ ] **Passo 5: commit finale della documentazione di stato**

Aggiornare `LOG.md` con implementazione e verifiche, quindi eseguire il commit di documentazione.
