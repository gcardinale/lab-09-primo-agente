"""
Lab 08 — Il tuo primo agente (Corso «AI in azienda», Capitolo 8).

Un agente minimale e *trasparente*: il ciclo ragiona–agisci–osserva è scritto
a mano, senza framework che lo nascondano. Usa un modello locale via Ollama
(impostazione predefinita) per restare privato e gratuito; è adattabile a un
endpoint cloud cambiando `chiama_modello`.

Dipendenze: nessuna (solo libreria standard di Python).
"""
import json
import os
import sys
import urllib.request


def carica_env(percorso=".env"):
    """Carica le variabili da un file .env, se presente (zero dipendenze)."""
    if os.path.exists(percorso):
        with open(percorso, encoding="utf-8") as f:
            for riga in f:
                riga = riga.strip()
                if riga and not riga.startswith("#") and "=" in riga:
                    chiave, valore = riga.split("=", 1)
                    os.environ.setdefault(chiave.strip(), valore.strip())


carica_env()

from tools import descrizioni_strumenti, esegui_strumento  # noqa: E402

MODEL = os.environ.get("MODEL", "llama3.1")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/chat")
MAX_PASSI = int(os.environ.get("MAX_PASSI", "6"))
APPROVA_AZIONI = os.environ.get("APPROVA_AZIONI", "false").lower() == "true"

SYSTEM_PROMPT = f"""Sei un assistente di ricerca che ragiona passo per passo.
Per rispondere puoi usare degli strumenti.

Strumenti disponibili:
{descrizioni_strumenti()}

Regole di formato (importanti):
- Se ti serve uno strumento, rispondi SOLO con un JSON su una riga:
  {{"strumento": "nome_strumento", "argomenti": {{...}}}}
- Quando hai la risposta finale, rispondi SOLO con un JSON:
  {{"risposta": "il testo della risposta"}}
- Non inventare: per i calcoli usa la calcolatrice, per i fatti usa la ricerca.
  Se non sai e nessuno strumento aiuta, scrivilo nella risposta.
"""


def chiama_modello(messaggi):
    """Invia i messaggi al modello (Ollama) e restituisce il testo della risposta."""
    payload = {"model": MODEL, "messages": messaggi, "stream": False}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        corpo = json.loads(resp.read().decode("utf-8"))
    return corpo["message"]["content"]


def estrai_json(testo):
    """Estrae il primo oggetto JSON contenuto nel testo della risposta."""
    inizio, fine = testo.find("{"), testo.rfind("}")
    if inizio == -1 or fine == -1:
        return None
    try:
        return json.loads(testo[inizio : fine + 1])
    except json.JSONDecodeError:
        return None


def esegui(obiettivo):
    """Esegue il ciclo ragiona–agisci–osserva fino alla risposta o al limite di passi."""
    messaggi = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": obiettivo},
    ]
    for passo in range(1, MAX_PASSI + 1):
        risposta = chiama_modello(messaggi)
        azione = estrai_json(risposta)

        if azione is None:
            # Il modello non ha seguito il formato: trattiamo il testo come risposta.
            print(f"\n[risposta] {risposta}")
            return
        if "risposta" in azione:
            print(f"\n[risposta finale] {azione['risposta']}")
            return

        nome = azione.get("strumento")
        argomenti = azione.get("argomenti", {})
        print(f"[passo {passo}] ragiona → strumento '{nome}' con {argomenti}")

        if APPROVA_AZIONI and input(f"   eseguo '{nome}'? [s/N] ").strip().lower() != "s":
            osservazione = "Azione annullata dall'utente."
        else:
            osservazione = esegui_strumento(nome, argomenti)
        print(f"[passo {passo}] osserva → {osservazione}")

        messaggi.append({"role": "assistant", "content": risposta})
        messaggi.append(
            {"role": "user", "content": f"Risultato dello strumento: {osservazione}"}
        )

    print("\n[stop] Raggiunto il numero massimo di passi senza una risposta finale.")


if __name__ == "__main__":
    obiettivo = " ".join(sys.argv[1:]) or input("Cosa vuoi chiedere all'agente? ")
    esegui(obiettivo)
