"""Checks that clean the raw loss data.

Each check finds bad rows, records WHY they are bad, and removes them
from the clean data. Nothing is thrown away silently: every rejected row
ends up in the issues table.
"""

import pandas as pd

VALID_COUNTRIES = {
    "Germany", "France", "Italy", "Spain", "Brazil", "Australia", "Turkey",
}


def validate(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (clean_rows, issues).

    `issues` has the columns: claim_id, problem.
    """
    df = raw.copy()
    issues = []

    def reject(mask: pd.Series, problem: str) -> None:
        """Remember the rows selected by `mask` and drop them from df."""
        nonlocal df
        for claim_id in df.loc[mask, "claim_id"]:
            issues.append({"claim_id": claim_id, "problem": problem})
        df = df.loc[~mask]

    # 1. duplicates: keep the first copy of each claim
    reject(df.duplicated(subset="claim_id", keep="first"), "duplicate claim_id")

    # 2. dates must be real dates
    df["loss_date"] = pd.to_datetime(df["loss_date"], errors="coerce")
    reject(df["loss_date"].isna(), "invalid date")

    # 3. amounts must exist and be positive
    reject(df["loss_amount_eur"].isna(), "missing amount")
    reject(df["loss_amount_eur"] <= 0, "amount not positive")

    # 4. country must be one we know
    reject(~df["country"].isin(VALID_COUNTRIES), "unknown country")

    clean = df.reset_index(drop=True)
    issues_df = pd.DataFrame(issues, columns=["claim_id", "problem"])
    return clean, issues_df
