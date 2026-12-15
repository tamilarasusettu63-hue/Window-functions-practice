import sqlite3, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
df = pd.read_csv("daily_sales.csv"); db = sqlite3.connect(":memory:"); df.to_sql("daily_sales", db, index=False)
q = [x.strip() for x in open("queries.sql").read().split(";") if "SELECT" in x]
run, mov = pd.read_sql(q[0], db, parse_dates=["sale_date"]), pd.read_sql(q[1], db, parse_dates=["sale_date"])
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for s, c in zip(["Chennai", "Coimbatore", "Madurai"], ["#064e3b", "#059669", "#9ca3af"]):
    r = run[run.store == s]; ax[0].plot(r.sale_date, r.running_total / 1e5, label=s, color=c, linewidth=2.5)
ax[0].set_title("Running total of sales (Rs lakh)  |  SUM() OVER"); ax[0].legend(frameon=False)
m = mov[mov.store == "Chennai"]; ax[1].plot(m.sale_date, m.sales, color="#d1d5db", label="Daily"); ax[1].plot(m.sale_date, m.moving_avg_7d, color="#064e3b", linewidth=2.5, label="7-day moving average")
ax[1].set_title("Chennai: daily sales vs 7-day average  |  AVG() OVER ROWS"); ax[1].legend(frameon=False)
for a in ax: a.spines[["top", "right"]].set_visible(False); a.tick_params(axis="x", rotation=30)
plt.tight_layout(); plt.savefig("window-charts.png", dpi=120)
