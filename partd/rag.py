import pathlib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --- llm_client lo function peru emaina work avvali ---
try:
    from llm_client import run_prompt
except ImportError:
    try:
        from llm_client import call_llm as run_prompt
    except ImportError:
        from llm_client import get_response as run_prompt

BASE = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data" / "raw"

tickets = pd.read_csv(DATA_DIR / "tickets.csv")
print(f"Loaded {len(tickets)} tickets for RAG")

# tickets.csv lo text column peru
TEXT_COL = "text" if "text" in tickets.columns else tickets.columns[1]
LABEL_COL = "label" if "label" in tickets.columns else None

vectorizer = TfidfVectorizer(stop_words="english")
tfidf_matrix = vectorizer.fit_transform(tickets[TEXT_COL].astype(str))

def retrieve(query: str, top_k: int = 3):
    q_vec = vectorizer.transform([query])
    scores = cosine_similarity(q_vec, tfidf_matrix)[0]
    idx = scores.argsort()[-top_k:][::-1]
    results = []
    for i in idx:
        row = tickets.iloc[i]
        results.append({
            "text": str(row[TEXT_COL]),
            "label": str(row[LABEL_COL]) if LABEL_COL else "unknown",
            "score": float(scores[i])
        })
    return results

def rag_answer(query: str) -> str:
    docs = retrieve(query, top_k=3)
    context = "\n\n".join([f"- [{d['label']}] {d['text']}" for d in docs])
    prompt = f"""You are a Tata Play support assistant.
Answer using ONLY the past tickets below. If answer is not in them, say 'I don't know from past tickets'.

Past tickets:
{context}

User question: {query}
Answer:"""
    try:
        return run_prompt(prompt)
    except Exception as e:
        return f"LLM error: {e}\n\nRetrieved tickets:\n{context}"

if __name__ == "__main__":
    q = input("Ask about a ticket: ")
    print("\n--- Retrieved ---")
    for d in retrieve(q):
        print(f"{d['score']:.2f} | {d['label']} | {d['text'][:120]}")
    print("\n--- Answer ---")
    print(rag_answer(q))
