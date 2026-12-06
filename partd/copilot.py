import pathlib
import pandas as pd

try:
    from llm_client import run_prompt
except ImportError:
    try:
        from llm_client import call_llm as run_prompt
    except ImportError:
        from llm_client import get_response as run_prompt

from rag import retrieve, rag_answer

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data" / "raw"
OUT_DIR = BASE / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

def weak_label(text: str) -> str:
    t = str(text).lower()
    if any(w in t for w in ["refund", "charged", "payment", "money", "bill"]):
        return "billing"
    if any(w in t for w in ["crash", "error", "not working", "bug", "buffer"]):
        return "technical"
    if any(w in t for w in ["login", "password", "account"]):
        return "account"
    return "general"

def copilot_answer(query: str) -> str:
    label = weak_label(query)
    docs = retrieve(query, top_k=3)
    context = "\n".join([f"- {d['text']}" for d in docs])
    prompt = f"""You are Tata Play Support Copilot.
Ticket category: {label}
Similar past tickets:
{context}

User ticket: {query}

Give: 1) Category 2) Probable cause 3) Next step to fix. Keep it short."""
    try:
        return run_prompt(prompt)
    except Exception as e:
        return f"Category: {label}\nLLM error: {e}\nSimilar tickets:\n{context}"

if __name__ == "__main__":
    print("=== Tata Play Support Copilot ===")
    print("Type 'exit' to stop\n")
    while True:
        q = input("Ticket: ")
        if q.lower() in ["exit", "quit"]:
            break
        print("\n" + copilot_answer(q) + "\n")
