# Lab 09 — Il tuo primo agente

Laboratorio del **Capitolo 9** del corso *AI in azienda*. Costruiamo un **agente AI minimale ma completo**: un assistente di ricerca che, per rispondere, può usare due strumenti — una **calcolatrice** (per i conti, che gli LLM sbagliano volentieri) e una **ricerca** nei tuoi documenti.

Il ciclo *ragiona → agisci → osserva* è scritto **a mano e in chiaro**: niente framework che nasconde il meccanismo. Una volta capito questo, passare a una libreria di orchestrazione sarà banale — e saprai cosa fa davvero sotto.

## Cosa imparerai a vedere

- il **ciclo dell'agente** in azione, passo per passo (lo stampa a schermo);
- il **function calling** «fatto a mano»: il modello chiede uno strumento, il codice lo esegue;
- due **guardrail**: un tetto massimo di passi e una variante «con approvazione umana».

## Prerequisiti

- **Python 3.9+** (usa solo la libreria standard: nessuna dipendenza esterna).
- **[Ollama](https://ollama.com)** installato e un modello scaricato, ad esempio:
  ```bash
  ollama pull llama3.1
  ```
  > Funziona meglio con un modello che segue bene le istruzioni di formato. Sul MacBook di riferimento (96 GB) puoi usare anche modelli più grandi; su macchine modeste parti da un 7B–8B.

## Configurazione

```bash
cp .env.example .env      # poi, se vuoi, modifica i valori
```

`.env` controlla modello, endpoint, numero massimo di passi e modalità di approvazione.

## Come si usa

Un calcolo (userà la calcolatrice):
```bash
python agent.py "quanto fa 12*(3+4) diviso 2?"
```

Una domanda sui documenti (userà la ricerca in `docs/`):
```bash
python agent.py "qual è l'orario di apertura degli uffici?"
```

Osserva la **traccia**: vedrai *quando* l'agente decide di usare uno strumento e *cosa* osserva. È più istruttiva della risposta stessa.

### Variante «con approvazione umana»

Nel `.env` imposta:
```
APPROVA_AZIONI=true
```
Ora, prima di ogni azione, l'agente ti chiede conferma. È il **gradino di autonomia** consigliato per le azioni che contano (Cap. 6).

## Struttura

```
lab-09-primo-agente/
├── agent.py            # il ciclo ragiona-agisci-osserva
├── tools.py            # i due strumenti (calcolatrice, ricerca)
├── docs/               # documenti di esempio per la ricerca
│   └── esempio-procedura.md
├── .env.example        # configurazione di esempio
└── requirements.txt
```

## Esercizi

1. **Aggiungi un terzo strumento** (per esempio: la data di oggi) registrandolo in `tools.py`.
2. **Aggiungi un guardrail**: impedisci uno strumento se un argomento supera una soglia.
3. Collega l'agente a un **modello diverso** e confronta quanto rispetta il formato.

## ⚠️ Nota di sicurezza

Questo agente, di proposito, ha solo strumenti **innocui**. Nella vita reale non dare a un agente strumenti pericolosi (eseguire comandi di sistema, cancellare file, pagare) senza guardrail forti e approvazione umana. Vedi i Capitoli 7, 18 e 19 del libro.

---

*Parte del corso «AI in azienda». Per il walkthrough video e i contatti, vedi il sito del corso.*
