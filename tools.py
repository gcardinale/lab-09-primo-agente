"""
Strumenti dell'agente del Capitolo 8.

Due strumenti volutamente semplici e *innocui*:
- `calcolatrice`: valuta un'espressione aritmetica in modo SICURO (niente eval()).
- `cerca_documenti`: cerca per parole chiave nei file Markdown della cartella docs/.
"""
import ast
import operator
from pathlib import Path

# --- Strumento 1: calcolatrice (valutazione aritmetica sicura) ---

_OPERATORI = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _valuta(nodo):
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.BinOp) and type(nodo.op) in _OPERATORI:
        return _OPERATORI[type(nodo.op)](_valuta(nodo.left), _valuta(nodo.right))
    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in _OPERATORI:
        return _OPERATORI[type(nodo.op)](_valuta(nodo.operand))
    raise ValueError("espressione non consentita")


def calcolatrice(espressione: str) -> str:
    """Valuta un'espressione aritmetica, es. '12*(3+4)/2'."""
    try:
        albero = ast.parse(espressione, mode="eval")
        return str(_valuta(albero.body))
    except Exception as e:
        return f"Errore nel calcolo: {e}"


# --- Strumento 2: ricerca nei documenti (per parole chiave) ---

CARTELLA_DOCS = Path(__file__).parent / "docs"


def cerca_documenti(query: str) -> str:
    """Cerca le righe dei file in docs/ che contengono le parole della query."""
    parole = [p.lower() for p in query.split() if len(p) > 2]
    risultati = []
    if CARTELLA_DOCS.exists():
        for file in sorted(CARTELLA_DOCS.glob("*.md")):
            for n, riga in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
                if any(p in riga.lower() for p in parole):
                    risultati.append(f"{file.name}:{n}: {riga.strip()}")
    if not risultati:
        return "Nessun risultato nei documenti."
    return "\n".join(risultati[:5])


# --- Registro degli strumenti ---

TOOLS = {
    "calcolatrice": {
        "funzione": calcolatrice,
        "descrizione": 'Esegue un calcolo aritmetico. Argomenti: {"espressione": "12*(3+4)"}',
    },
    "cerca_documenti": {
        "funzione": cerca_documenti,
        "descrizione": 'Cerca nei documenti locali. Argomenti: {"query": "orario di apertura"}',
    },
}


def descrizioni_strumenti() -> str:
    return "\n".join(f"- {nome}: {info['descrizione']}" for nome, info in TOOLS.items())


def esegui_strumento(nome: str, argomenti: dict) -> str:
    if nome not in TOOLS:
        return f"Strumento sconosciuto: {nome}"
    try:
        return TOOLS[nome]["funzione"](**argomenti)
    except TypeError as e:
        return f"Argomenti non validi per '{nome}': {e}"
