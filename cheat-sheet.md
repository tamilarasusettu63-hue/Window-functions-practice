# Window functions cheat sheet (SQL and pandas)

A window function calculates over a group of related rows (the "window") but **keeps every row**. GROUP BY collapses rows.

Pattern: `FUNCTION() OVER (PARTITION BY group ORDER BY order ROWS ...)`
- `PARTITION BY` = restart for each group (like pandas `groupby`)
- `ORDER BY` = the order inside the group
- `ROWS BETWEEN ...` = how many rows are in the window

| I want | SQL | pandas |
|---|---|---|
| Running total | `SUM(x) OVER (PARTITION BY g ORDER BY d)` | `groupby("g").x.cumsum()` |
| Moving average | `AVG(x) OVER (... ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` | `rolling(7, min_periods=1).mean()` |
| Previous row | `LAG(x) OVER (PARTITION BY g ORDER BY d)` | `groupby("g").x.shift(1)` |
| Next row | `LEAD(x) OVER (...)` | `groupby("g").x.shift(-1)` |
| Rank with ties | `RANK() OVER (PARTITION BY g ORDER BY x DESC)` | `groupby("g").x.rank(method="min", ascending=False)` |
| Unique row number | `ROW_NUMBER() OVER (PARTITION BY g ORDER BY x DESC)` | `sort_values(...).groupby("g").head(1)` |
| Monthly totals | `strftime('%Y-%m', d)` and `GROUP BY` | `resample("ME").sum()` or `groupby(dt.strftime(...))` |

Watch out: the first 6 rows of a 7-day moving average only have a part of the window. SQL averages what is there; pandas gives NaN unless `min_periods=1`.
