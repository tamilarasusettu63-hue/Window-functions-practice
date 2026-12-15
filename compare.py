"""Runs each SQL window query and its pandas equivalent, then checks the results are the same."""
import sqlite3, numpy as np, pandas as pd

df = pd.read_csv("daily_sales.csv", parse_dates=["sale_date"])
db = sqlite3.connect(":memory:")
d = df.copy(); d["sale_date"] = d.sale_date.dt.strftime("%Y-%m-%d"); d.to_sql("daily_sales", db, index=False)
queries = [q.strip() for q in open("queries.sql").read().split(";") if "SELECT" in q]

df = df.sort_values(["store", "sale_date"]).reset_index(drop=True)
g = df.groupby("store").sales
pandas_versions = {
 "Q1 running total (SUM OVER)": lambda: df.assign(running_total=g.cumsum()),
 "Q2 7-day moving average (AVG OVER ROWS)": lambda: df.assign(moving_avg_7d=g.transform(lambda s: s.rolling(7, min_periods=1).mean())),
 "Q3 day-over-day change (LAG)": lambda: df.assign(previous_day=g.shift(1)).assign(change_vs_previous_day=lambda x: x.sales - x.previous_day),
 "Q4 rank per day (RANK)": lambda: df.assign(rank_that_day=df.groupby("sale_date").sales.rank(method="min", ascending=False)).sort_values(["sale_date", "rank_that_day", "store"]),
 "Q5 best day per store (ROW_NUMBER)": lambda: df.sort_values(["store", "sales", "sale_date"], ascending=[True, False, True]).groupby("store").head(1).rename(columns={"sale_date": "best_day"}).sort_values("store"),
 "Q6 month-over-month (CTE + LAG)": lambda: (lambda m: m.assign(previous_month=m.groupby("store").month_sales.shift(1)).assign(mom_change_pct=lambda x: ((x.month_sales - x.previous_month) / x.previous_month * 100).round(1)))(
        df.assign(month=df.sale_date.dt.strftime("%Y-%m")).groupby(["store", "month"], as_index=False).agg(month_sales=("sales", "sum"))),
}
ok = 0
for (name, fn), q in zip(pandas_versions.items(), queries):
    sql = pd.read_sql(q, db); pdres = fn()
    for c in sql.columns:
        if c in ("sale_date", "best_day"): sql[c] = pd.to_datetime(sql[c])
    pdres = pdres[list(sql.columns)].reset_index(drop=True); sql = sql.reset_index(drop=True)
    same = all((np.allclose(sql[c].astype(float), pdres[c].astype(float), equal_nan=True) if pd.api.types.is_numeric_dtype(sql[c]) else (sql[c] == pdres[c]).all()) for c in sql.columns)
    ok += same; print(f"{'MATCH' if same else 'DIFFERENT'}  {name}  ({len(sql)} rows)")
print(f"\n{ok} of {len(pandas_versions)} queries match their pandas version")

# a few real answers for the findings
print("\nBest day per store:"); print(pd.read_sql(queries[4], db).to_string(index=False))
print("\nMonth-over-month:"); print(pd.read_sql(queries[5], db).to_string(index=False))
print("\nDays each store ranked 1st:"); print(pd.read_sql(queries[3], db).query("rank_that_day == 1").store.value_counts().to_string())
