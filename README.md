# Loss Data Pipeline

A small data pipeline in **Python and SQL**: it takes messy loss records, checks them, stores the good rows in a database, and shows the results in charts and a web app.

> All data is **synthetic** (made up by `generate_data.py`). No real company data is used.

## What it does

1. **Generate** 500 fake loss records from 7 countries, with deliberate mistakes (missing amounts, duplicates, impossible dates, unknown countries).
2. **Validate** the records (`validate.py`). Every rejected row is kept in an issues table with the reason.
3. **Store** the clean rows in a SQLite database.
4. **Query** the database with SQL (`queries.sql`): totals by country, by line of business, per year, and the ten largest losses.
5. **Show** the results as charts (`charts/`) and in an interactive Streamlit app (`app.py`).

## How to run it

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python generate_data.py      # makes data/raw_losses.csv
python pipeline.py           # validates, stores, queries, draws charts
streamlit run app.py         # opens the dashboard in your browser
pytest                       # runs the tests
```

## Example result

Of 507 raw rows, 472 are valid and 35 are rejected:

| Problem | Rows rejected |
|---|---|
| missing amount | 11 |
| duplicate claim_id | 7 |
| amount not positive | 7 |
| unknown country | 5 |
| invalid date | 5 |

![Total loss by country](charts/loss_by_country.png)

## Files

| File | Purpose |
|---|---|
| `generate_data.py` | creates the fake raw data |
| `validate.py` | data quality checks |
| `queries.sql` | the SQL queries |
| `pipeline.py` | runs everything, makes the charts |
| `app.py` | Streamlit dashboard |
| `test_validate.py` | tests for the validation rules |

## What I learned

- How to check data quality before analysing it, and why rejected rows should be recorded, not silently deleted.
- Writing SQL with `GROUP BY`, aggregates and sorting, and running it from Python.
- Building a simple interactive dashboard with Streamlit.
- Writing tests with pytest.

## Possible next steps

- Connect the same SQLite database to Power BI or Tableau.
- Add more checks, for example losses that are far larger than usual.
- Read data from several files, one per country.
