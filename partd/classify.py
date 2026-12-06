import pathlib
import pandas as pd
from llm_client import call_llm as run_prompt

# --- PATH FIX: partd nunchi run chesina, tata play nunchi run chesina pani chesthundhi ---
BASE = pathlib.Path(__file__).resolve().parent.parent  # tata play folder
DATA_DIR = BASE / "data" / "raw"
OUT_DIR = BASE / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

tickets = pd.read_csv(DATA_DIR / "tickets.csv")
examples = pd.read_csv(DATA_DIR / "few_shot_examples.csv")

print(f"Loaded {len(tickets)} tickets, {len(examples)} examples")
print(tickets.head())

# --- 1. Weak / Rule-based ---
def weak_label(text: str) -> str:
    t = str(text).lower()
    if "refund" in t or "charged" in t or "payment" in t or "money" in t:
        return "billing"
    if "crash" in t or "error" in t or "not working" in t or "bug" in t:
        return "technical"
    if "login" in t or "password" in t or "account" in t:
        return "account"
    return "general"

tickets["weak_label"] = tickets["text"].apply(weak_label)

# --- 2. Zero-shot ---
def zero_shot(text: str) -> str:
    prompt = f"""Classify this support ticket into one of: billing, technical, account, general.
Return only the label.

Ticket: {text}
Label:"""
    try:
        out = run_prompt(prompt).strip().lower()
        for label in ["billing", "technical", "account", "general"]:
            if label in out:
                return label
        return out
    except Exception as e:
        print("zero_shot error:", e)
        return "general"

# --- 3. Few-shot ---
few_shot_text = "\n".join([f"Ticket: {r['text']}\nLabel: {r['label']}" for _, r in examples.iterrows()])

def few_shot(text: str) -> str:
    prompt = f"""Classify support tickets into billing, technical, account, general.
Here are examples:
{few_shot_text}

Now classify:
Ticket: {text}
Label:"""
    try:
        out = run_prompt(prompt).strip().lower()
        for label in ["billing", "technical", "account", "general"]:
            if label in out:
                return label
        return out
    except Exception as e:
        print("few_shot error:", e)
        return "general"

# --- Run on first 5 only for testing (full run ki [:5] teesey) ---
sample = tickets.head(5).copy()
print("Running zero_shot...")
sample["zero_shot"] = sample["text"].apply(zero_shot)
print("Running few_shot...")
sample["few_shot"] = sample["text"].apply(few_shot)

out_path = OUT_DIR / "ticket_classification.csv"
sample.to_csv(out_path, index=False)
print(f"Saved to {out_path}")
print(sample[["text", "weak_label", "zero_shot", "few_shot"]])
