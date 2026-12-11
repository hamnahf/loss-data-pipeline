"""Create a made-up (synthetic) loss dataset with a few deliberate mistakes.

Real company data is private, so this script makes fake data that looks like
what an insurance data team might receive from different countries.
The mistakes (missing values, duplicates, wrong countries ...) give the
validation step something to find.

Run:  python generate_data.py
"""

import random
from pathlib import Path

import pandas as pd

random.seed(42)  # same data every time, so results are reproducible

COUNTRIES = ["Germany", "France", "Italy", "Spain", "Brazil", "Australia", "Turkey"]
LINES = ["Property", "Motor", "Liability", "Marine", "Engineering"]
N_ROWS = 500


def make_rows() -> list[dict]:
    rows = []
    for i in range(1, N_ROWS + 1):
        rows.append(
            {
                "claim_id": f"C{i:04d}",
                "country": random.choice(COUNTRIES),
                "line_of_business": random.choice(LINES),
                "loss_date": f"{random.randint(2022, 2025)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
                # losses are mostly small with a few very large ones
                "loss_amount_eur": round(random.lognormvariate(12, 1.1), 2),
            }
        )
    return rows


def add_mistakes(rows: list[dict]) -> list[dict]:
    """Break a few rows on purpose, like messy real-world data."""
    for row in random.sample(rows, 12):
        row["loss_amount_eur"] = None  # missing amount
    for row in random.sample(rows, 8):
        row["loss_amount_eur"] = -abs(row["loss_amount_eur"] or 1000)  # negative amount
    for row in random.sample(rows, 6):
        row["country"] = "Atlantis"  # unknown country
    for row in random.sample(rows, 5):
        row["loss_date"] = "31/13/2024"  # impossible date
    rows.extend(random.sample(rows, 7))  # duplicated claims
    return rows


if __name__ == "__main__":
    out = Path("data")
    out.mkdir(exist_ok=True)
    df = pd.DataFrame(add_mistakes(make_rows()))
    df.to_csv(out / "raw_losses.csv", index=False)
    print(f"Wrote {len(df)} rows to {out / 'raw_losses.csv'}")
