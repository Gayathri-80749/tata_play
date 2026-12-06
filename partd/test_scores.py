# create_scores.py - test_scores.csv ni outputs lo create chesthundhi
import os
import csv
from llm_client import run_prompt

os.makedirs("outputs", exist_ok=True)

# test cheyyalsina tickets
test_tickets = [
    "My DTH recharge done but channels not activated",
    "Money deducted but recharge failed",
    "My set top box shows no signal",
    "Channels are buffering, picture freezing",
    "I forgot my password, OTP not coming",
    "Unable to login to Tata Play app",
    "I want to add Star Sports in my pack",
    "My favourite channel removed without informing",
]

rows = []
for t in test_tickets:
    ans = run_prompt(f"User ticket: {t}")
    # Category line nunchi category teestham
    cat = "general"
    for line in ans.split("\n"):
        if "Category:" in line:
            cat = line.replace("Category:", "").strip()
            break
    rows.append({"ticket": t, "category": cat, "answer": ans.replace("\n", " ")})
    print(f"Done: {t} -> {cat}")

# CSV lo save cheyyi
with open("outputs/test_scores.csv", "w", newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=["ticket", "category", "answer"])
    w.writeheader()
    w.writerows(rows)

print("\nSuccess! outputs/test_scores.csv create ayyindhi")
print(f"Total rows: {len(rows)}")
