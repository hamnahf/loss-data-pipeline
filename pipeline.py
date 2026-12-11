"""Run the whole pipeline: load -> validate -> store in SQLite -> query -> chart.

Run:  python pipeline.py
"""

import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw charts into files, no window needed
import matplotlib.pyplot as plt
import pandas as pd

from validate import validate

RAW_FILE = Path("data/raw_losses.csv")
DB_FILE = Path("data/losses.db")
CHART_DIR = Path("charts")
QUERY_FILE = Path("queries.sql")


def load_queries(path: Path = QUERY_FILE) -> dict[str, str]:
    """Read queries.sql and return {name: sql}."""
    text = path.read_text()
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.MULTILINE)
    # parts = [header, name1, sql1, name2, sql2, ...]
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def store(clean: pd.DataFrame, issues: pd.DataFrame, db_file: Path = DB_FILE) -> None:
    """Write the clean rows and the rejected rows into SQLite."""
    clean = clean.copy()
    clean["loss_date"] = clean["loss_date"].dt.strftime("%Y-%m-%d")
    with sqlite3.connect(db_file) as conn:
        clean.to_sql("losses", conn, if_exists="replace", index=False)
        issues.to_sql("data_issues", conn, if_exists="replace", index=False)


def run_query(name: str, db_file: Path = DB_FILE) -> pd.DataFrame:
    sql = load_queries()[name]
    with sqlite3.connect(db_file) as conn:
        return pd.read_sql_query(sql, conn)


def make_charts(db_file: Path = DB_FILE) -> None:
    CHART_DIR.mkdir(exist_ok=True)

    by_country = run_query("total_by_country", db_file)
    by_country["total_loss_million"] = by_country["total_loss_eur"] / 1_000_000
    ax = by_country.plot.bar(x="country", y="total_loss_million", legend=False, color="#2b6cb0")
    ax.set_title("Total loss by country")
    ax.set_ylabel("EUR million")
    ax.set_xlabel("")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "loss_by_country.png", dpi=150)
    plt.close()

    per_year = run_query("losses_per_year", db_file)
    per_year["total_loss_million"] = per_year["total_loss_eur"] / 1_000_000
    ax = per_year.plot(x="year", y="total_loss_million", marker="o", legend=False, color="#2b6cb0")
    ax.set_title("Total loss per year")
    ax.set_ylim(bottom=0)
    ax.set_ylabel("EUR million")
    ax.set_xlabel("")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "loss_per_year.png", dpi=150)
    plt.close()


def main() -> None:
    raw = pd.read_csv(RAW_FILE)
    clean, issues = validate(raw)
    store(clean, issues)
    make_charts()

    print(f"Raw rows:      {len(raw)}")
    print(f"Clean rows:    {len(clean)}")
    print(f"Rejected rows: {len(issues)}\n")
    print("Why rows were rejected:")
    print(run_query("issues_summary").to_string(index=False))
    print("\nTotal loss by country:")
    print(run_query("total_by_country").to_string(index=False))
    print(f"\nCharts saved in {CHART_DIR}/, database saved as {DB_FILE}")


if __name__ == "__main__":
    main()
