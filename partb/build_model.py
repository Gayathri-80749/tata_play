import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

subs = pd.read_csv("data/clean/subscribers.csv")
rech = pd.read_csv("data/clean/recharges.csv", parse_dates=["recharge_date"])
cutoff = pd.Timestamp("2026-03-31"); start_6m = pd.Timestamp("2025-10-01")
rech = rech[rech['recharge_date'] <= cutoff]
rech_6m = rech[rech['recharge_date'] >= start_6m]
feat = rech_6m.groupby('subscriber_id').apply(lambda d: pd.Series({'n_success_6m': (d['status']=='success').sum(), 'n_failed_6m': (d['status']=='failed').sum()}), include_groups=False).reset_index()
last_success = rech[rech['status']=='success'].groupby('subscriber_id')['recharge_date'].max().reset_index()
last_success['recency_days'] = (cutoff - last_success['recharge_date']).dt.days
last_success = last_success[['subscriber_id','recency_days']]
df = subs.merge(feat, on='subscriber_id', how='left').merge(last_success, on='subscriber_id', how='left')
df['n_success_6m'] = df['n_success_6m'].fillna(0).astype(int); df['n_failed_6m'] = df['n_failed_6m'].fillna(0).astype(int)
print("recency missing:", df['recency_days'].isna().sum()) # 76

numeric = ['tenure_months','age','add_on_count','monthly_recharge_inr','hours_watched_per_week','hd_hours_per_week','sports_hours_per_week','channels_watched','support_calls_90d','n_success_6m','n_failed_6m','recency_days']
categorical = ['city','plan_id','payment_mode','auto_renew']
X = df[numeric + categorical]; y = df['churned'].astype(int)
X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, stratify=y_temp, random_state=42)
print(len(X_train), len(X_val), len(X_test)) # 1440 / 480 / 480
print(y_train.sum(), y_val.sum(), y_test.sum()) # 308 / 103 / 103

def make_pipe(extra_num=[], extra_cat=[]):
    pre = ColumnTransformer([('num', SimpleImputer(strategy='median'), numeric+extra_num), ('cat', Pipeline([('imp', SimpleImputer(strategy='most_frequent')), ('oh', OneHotEncoder(handle_unknown='ignore'))]), categorical+extra_cat)])
    return Pipeline([('pre', pre), ('rf', RandomForestClassifier(n_estimators=100, random_state=42))])

# WITHOUT leakage
p1 = make_pipe(); p1.fit(X_train, y_train); pr = p1.predict(X_val)
print("WITHOUT:", round(accuracy_score(y_val, pr),3), round(f1_score(y_val, pr),3)) # ~0.82 / 0.51
# WITH leakage - blanks ni fillna(0) cheyyakudadhu
Xtr = X_train.copy(); Xva = X_val.copy()
Xtr['closure_request_logged'] = df.loc[X_train.index, 'closure_request_logged']; Xva['closure_request_logged'] = df.loc[X_val.index, 'closure_request_logged']
Xtr['next_cycle_recharge_inr'] = df.loc[X_train.index, 'next_cycle_recharge_inr']; Xva['next_cycle_recharge_inr'] = df.loc[X_val.index, 'next_cycle_recharge_inr']
p2 = make_pipe(extra_num=['next_cycle_recharge_inr'], extra_cat=['closure_request_logged']); p2.fit(Xtr, y_train); pr2 = p2.predict(Xva)
print("WITH:", round(accuracy_score(y_val, pr2),3), round(f1_score(y_val, pr2),3)) # 0.983 / 0.961

X_train.to_csv("data/clean/X_train.csv", index=False); X_val.to_csv("data/clean/X_val.csv", index=False); X_test.to_csv("data/clean/X_test.csv", index=False)
y_train.to_csv("data/clean/y_train.csv", index=False); y_val.to_csv("data/clean/y_val.csv", index=False); y_test.to_csv("data/clean/y_test.csv", index=False)
