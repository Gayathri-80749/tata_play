# segments.py - Tata Play tickets ni category wise ga vidagottadam
import os
import pandas as pd

# 1. outputs folder lekapothe create cheyyi
os.makedirs("outputs", exist_ok=True)

# 2. test_scores.csv chaduvu - lekapothe khali data tho continue
csv_path = "outputs/test_scores.csv"

if not os.path.exists(csv_path):
    print("test_scores.csv ledu!")
    print("Mundhu idi run cheyyi: python create_scores.py")
    # khali dataframe tho continue - error raadu
    df = pd.DataFrame(columns=["ticket", "category", "answer"])
else:
    df = pd.read_csv(csv_path)

print(f"\nTotal tickets: {len(df)}")
print("="*50)

# 3. Data lekapothe ikkade aapu
if len(df) == 0:
    print("Data ledu - malli create_scores.py run cheyyi")
else:
    # 4. Category column lekapothe fix cheyyi
    if "category" not in df.columns:
        df["category"] = "general"

    # 5. Category wise count - Segmentation
    print("\n--- Category wise Segments ---")
    counts = df["category"].value_counts()
    print(counts)
    print("="*50)

    # 6. Okko segment ki tickets chupinchu
    for cat in counts.index:
        print(f"\n### SEGMENT: {cat.upper()} - {counts[cat]} tickets ###")
        subset = df[df["category"] == cat]
        for _, row in subset.iterrows():
            print(f"- {row['ticket']}")

    # 7. Segments ni kotha file lo save cheyyi
    summary_path = "outputs/segments_summary.csv"
    counts_df = counts.reset_index()
    counts_df.columns = ["category", "count"]
    counts_df.to_csv(summary_path, index=False)

    print("\n" + "="*50)
    print(f"Success! Segments save ayyayi: {summary_path}")

    # 8. Simple insight
    print("\n--- Insight ---")
    top_cat = counts.index[0]
    print(f"Ekkuva complaints vachina segment: {top_cat} ({counts.iloc[0]} tickets)")
    if "billing" in counts.index:
        print("Billing team ki priority ivvali")
    if "technical" in counts.index:
        print("Technical team ki priority ivvali")
