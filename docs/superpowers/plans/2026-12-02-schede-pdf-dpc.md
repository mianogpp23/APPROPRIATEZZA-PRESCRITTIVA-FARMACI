# Schede PDF DPC — piano di implementazione

> **Per l’agente AI:** eseguire i task in ordine con TDD e usare `executing-plans`; la verifica finale deve includere test, browser e sito online.

**Obiettivo:** aggiungere al portale DPC le schede “Insuline non DPC” (tabella e regole di pagina 64) e “Ricetta medica” (pagine 68 e 70), riportandone tabelle e testo in HTML e rendendole raggiungibili da lista e sfere.

**Architettura:** due pagine statiche indipendenti contengono il contenuto estratto dal DPC; nessun PDF è incorporato o linkato. Le due vasi di navigazione restano le uniche modifiche di integrazione; il JSON non è coinvolto.

**Tecnologia:** HTML5 statico, CSS esistente, JavaScript browser esistente, Python/Playwright per il test di regressione, GitHub Pages.

**Specifica:** `docs/superpowers/specs/2026-12-02-schede-pdf-dpc-design.md`

## Vincoli globali

- Non modificare `docs/dpc-controllo-appropriatezza.pdf` né i dati normativi.
- Non incorporare il PDF e non linkarlo: il contenuto va riportato in pagina.
- Mantenere `consent.js`, `theme.css`, `theme.js` e il piè di pagina delle pagine esistenti.
- Ogni tabella deve avere `caption` e intestazioni con `scope`, dentro un contenitore scrollabile.
- Nessuna dipendenza nuova.
- Il push è autorizzato esplicitamente per `mianogpp23/APPROPRIATEZZA-PRESCRITTIVA-FARMACI`.

## Review focus

- La tabella delle insuline deve riportare i valori corretti (1,273 e 1,325), non arrotondati o inventati.
- La scheda Ricetta medica deve contenere sia la parte medica (p. 68) sia quella veterinaria (p. 70).
- Le nuove voci devono funzionare sia dal menu a elenco sia dalla vista a sfere.
- Il consenso del portale non deve reindirizzare le nuove pagine.
- Nessun overflow orizzontale della pagina su telefono.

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
3. la prima scheda non contiene alcun `iframe` verso il PDF e contiene due tabelle con i dati di pagina 64 (AIC, costi DDD 1,273 e 1,325, ATC A10AB04/A10AB05, diciture «a maggior costo» e «continuità terapeutica»);
4. la seconda scheda non contiene `iframe` PDF e riporta i contenuti di pagina 68 (DPR 371/98, ripetibile, non ripetibile, NORLEVO, isotretinoina/acitretina, limitativa, CAVERJECT) e di pagina 70 (REV, 27 settembre 2022, vetinfo.it, sostituzione, conservazione, emergenze);
5. la vista a sfere contiene link con href e label corretti.

- [ ] **Passo 2: eseguire il test e verificare il fallimento**

Comando: `python3 scripts/validazione/test_schede_pdf.py`

Atteso: FAIL perché le nuove pagine contengono ancora il PDF incorporato e mancano i dati estratti.

- [ ] **Passo 3: implementare le due pagine e le voci**

- `insuline_non_dpc.html`: `h1`, fonte testuale, due tabelle (A10AB04 e A10AB05) trascritte dal rendering a 300 dpi, legenda maggior costo, regole di verifica.
- `ricetta_medica.html`: `h1`, sezione pagina 68 con sottosezioni e tabella NORLEVO, sezione pagina 70 con le sottosezioni della REV.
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
- tabelle e testo leggibili, senza PDF incorporato;
- nessun overflow orizzontale della pagina;
- console priva di errori.

- [ ] **Passo 3: push autorizzato e attesa deploy**

Verificare prima del push che `origin` sia `mianogpp23/APPROPRIATEZZA-PRESCRITTIVA-FARMACI`, poi eseguire `git push origin main`.

- [ ] **Passo 4: verifica online**

Controllare:
- nuova scheda su `index_list.html`;
- disponibilità di `insuline_non_dpc.html` e `ricetta_medica.html`;
- presenza delle tabelle e dei dati attesi nelle pagine pubblicate;
- link e assenza di errori 404.

- [ ] **Passo 5: commit finale della documentazione di stato**

Aggiornare `LOG.md` con implementazione e verifiche, quindi eseguire il commit di documentazione.
