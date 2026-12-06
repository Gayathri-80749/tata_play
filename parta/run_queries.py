import sqlite3
import pandas as pd

conn = sqlite3.connect("data/tataplay.db")

# Q1
q1_sql = """
SELECT
    p.plan_name,
    SUM(r.amount_inr) AS total_revenue,
    AVG(r.amount_inr) AS avg_recharge,
    COUNT(DISTINCT r.subscriber_id) AS distinct_subscribers
FROM recharges r
INNER JOIN subscribers s ON r.subscriber_id = s.subscriber_id
INNER JOIN plans p ON s.plan_id = p.plan_id
WHERE r.status = 'success'
GROUP BY p.plan_name
ORDER BY total_revenue DESC
"""
q1 = pd.read_sql(q1_sql, conn)
print(q1)
print("---- Q1 done ----")

# Q1 confirm with pandas groupby - oka row
subs = pd.read_sql("SELECT * FROM subscribers", conn)
rech = pd.read_sql("SELECT * FROM recharges WHERE status='success'", conn)
plans = pd.read_sql("SELECT * FROM plans", conn)
m = rech.merge(subs, on="subscriber_id").merge(plans, on="plan_id")
prem = m[m['plan_name']=='Premium']
print("Pandas Premium check:", prem['amount_inr'].sum(), round(prem['amount_inr'].mean(),2), prem['subscriber_id'].nunique())
# Reference: 1471199 / 860.35 / 339 ravali

# Q2
q2_sql = """
SELECT s.subscriber_id, s.city, s.plan_id, s.tenure_months
FROM subscribers s
LEFT JOIN recharges r ON s.subscriber_id = r.subscriber_id AND r.status = 'success'
WHERE r.recharge_id IS NULL
"""
q2 = pd.read_sql(q2_sql, conn)
print("Q2 count:", len(q2)) # 76 ravali
print("Tenure 0:", (q2['tenure_months']==0).sum()) # 68 ravali

# Q3
q3_sql = """
WITH totals AS (
    SELECT s.subscriber_id, s.city, SUM(r.amount_inr) AS total
    FROM subscribers s
    INNER JOIN recharges r ON s.subscriber_id = r.subscriber_id
    WHERE r.status = 'success'
    GROUP BY s.subscriber_id, s.city
)
SELECT
    subscriber_id, city, total,
    RANK() OVER (PARTITION BY city ORDER BY total DESC) AS rnk,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY total DESC) AS dense_rnk,
    ROW_NUMBER() OVER (PARTITION BY city ORDER BY total DESC, subscriber_id) AS row_num
FROM totals
ORDER BY city, rnk
"""
q3 = pd.read_sql(q3_sql, conn)
print("Q3 RANK=1 per city:")
print(q3[q3['rnk']==1].groupby('city').size())
print("Kolkata first 4:")
print(q3[q3['city']=='Kolkata'].head(4))

# Q4
q4_sql = """
SELECT
    recharge_id, recharge_date, amount_inr,
    SUM(amount_inr) OVER (ORDER BY recharge_date, recharge_id) AS running_total
FROM recharges
WHERE subscriber_id = 'TP00010' AND status = 'success'
ORDER BY recharge_date, recharge_id
"""
q4 = pd.read_sql(q4_sql, conn)
print(q4) # 5 rows, last running_total 2490

conn.close()