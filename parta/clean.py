import pandas as pd
import os

os.makedirs("data/clean", exist_ok=True)

subs = pd.read_csv("data/raw/subscribers.csv", dtype=str, keep_default_na=False)
rech = pd.read_csv("data/raw/recharges.csv", dtype=str, keep_default_na=False)

# --- Task 2: Audit ---
print("SUBSCRIBERS:", subs.shape)
print(subs.replace("", pd.NA).isna().sum())
print("Duplicates:", subs.duplicated().sum())
print("Distinct subscriber_id:", subs['subscriber_id'].nunique())

print("RECHARGES:", rech.shape)
print("Duplicates:", rech.duplicated().sum())
print("Distinct recharge_id:", rech['recharge_id'].nunique())

# --- Task 3: Clean subscribers ---
subs = subs.drop_duplicates().copy() # 2400 remain

# city standardise
city_map = {
    "bangalore": "Bengaluru", "bengaluru": "Bengaluru",
    "bombay": "Mumbai", "mumbai": "Mumbai",
    "madras": "Chennai", "chennai": "Chennai",
    "calcutta": "Kolkata", "kolkata": "Kolkata",
    "new delhi": "Delhi", "delhi": "Delhi",
    "hyd": "Hyderabad", "hyderabad": "Hyderabad",
    "pune": "Pune"
}
subs['city'] = subs['city'].str.strip().str.lower().map(city_map)

# auto_renew
auto_map = {"y": "Yes", "yes": "Yes", "n": "No", "no": "No"}
subs['auto_renew'] = subs['auto_renew'].str.strip().str.lower().map(auto_map).fillna(subs['auto_renew'])

# age: outside 10-100 -> missing
subs['age'] = pd.to_numeric(subs['age'], errors='coerce')
subs.loc[(subs['age'] < 10) | (subs['age'] > 100), 'age'] = pd.NA
subs['age'] = subs['age'].replace("", pd.NA)

# payment_mode blank -> NaN
subs['payment_mode'] = subs['payment_mode'].replace("", pd.NA)
subs['next_cycle_recharge_inr'] = subs['next_cycle_recharge_inr'].replace("", pd.NA)

print(subs['city'].value_counts())
print(subs['auto_renew'].value_counts())
print("missing age:", subs['age'].isna().sum()) # 104 ravali
print("missing payment:", subs['payment_mode'].isna().sum()) # 114 ravali
print("churned:", subs['churned'].astype(int).sum())

# --- Task 4: Clean recharges ---
rech = rech.drop_duplicates().copy()
# remove orphans
valid_ids = set(subs['subscriber_id'])
rech = rech[rech['subscriber_id'].isin(valid_ids)].copy() # 12985 remain

rech['status'] = rech['status'].str.strip().str.lower()

# amount: INR 498 lanti vi rebuild cheyyi
monthly_map = dict(zip(subs['subscriber_id'], subs['monthly_recharge_inr']))
def fix_amount(row):
    val = str(row['amount_inr']).replace("INR", "").strip()
    try:
        return float(val)
    except:
        return float(monthly_map[row['subscriber_id']])

# count rebuilt
rech['amount_clean'] = rech.apply(fix_amount, axis=1)
rebuilt = (rech['amount_inr'].str.contains("INR", na=False)).sum()
print("rebuilt amounts:", rebuilt) # 364 ravali

rech['amount_inr'] = rech['amount_clean']
rech['recharge_date'] = pd.to_datetime(rech['recharge_date'])

print(rech['status'].value_counts()) # success 11442, failed 1422, pending 121
print("total success amount:", rech[rech['status']=='success']['amount_inr'].sum()) # 6457573

# Save clean
subs.to_csv("data/clean/subscribers.csv", index=False)
rech[['recharge_id','subscriber_id','recharge_date','amount_inr','status','channel']].to_csv("data/clean/recharges.csv", index=False)

# plans copy unchanged
pd.read_csv("data/raw/plans.csv").to_csv("data/clean/plans.csv", index=False)
print("clean done")
