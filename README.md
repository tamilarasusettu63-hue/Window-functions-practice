# Window functions practice

## What I did
Wrote 6 SQL window-function queries on daily sales of 3 stores (SQLite): running total, 7-day moving average, day-over-day change with LAG, daily store ranking with RANK, best day per store with ROW_NUMBER, and month-over-month change with a CTE and LAG. I wrote the same calculations in pandas (cumsum, rolling, shift, rank, resample) and checked with a script that the results match (6 of 6).

## Files
- `daily_sales.csv` the data (sample)
- `queries.sql` the 6 SQL queries
- `compare.py` runs SQL and pandas versions and checks they match, `compare-output.txt` its output
- `charts.py` and `window-charts.png` the charts
- `cheat-sheet.md` SQL and pandas side by side
- `findings.md` what I found
- `screenshots/` my screenshots

## How to run
`pip install -r requirements.txt` then `python compare.py` and `python charts.py`. The SQL runs in SQLite 3.25 or newer (Python 3.8+ includes it).

## Choices I made
(explain in your own words: why PARTITION BY store, why ROWS BETWEEN for the moving average, why I compared SQL with pandas, why min_periods=1)

## One thing I would do differently
(write one thing in your own words)
