"""Tests for validate.py. Run with:  pytest"""

import pandas as pd

from validate import validate


def make_df(rows):
    return pd.DataFrame(rows, columns=["claim_id", "country", "line_of_business", "loss_date", "loss_amount_eur"])


GOOD = ["C1", "Germany", "Motor", "2024-05-01", 1000.0]


def test_good_row_is_kept():
    clean, issues = validate(make_df([GOOD]))
    assert len(clean) == 1
    assert issues.empty


def test_duplicate_is_rejected():
    clean, issues = validate(make_df([GOOD, GOOD]))
    assert len(clean) == 1
    assert issues["problem"].tolist() == ["duplicate claim_id"]


def test_bad_date_is_rejected():
    bad = ["C2", "France", "Motor", "31/13/2024", 500.0]
    clean, issues = validate(make_df([GOOD, bad]))
    assert clean["claim_id"].tolist() == ["C1"]
    assert issues["problem"].tolist() == ["invalid date"]


def test_missing_and_negative_amounts_are_rejected():
    missing = ["C2", "France", "Motor", "2024-01-01", None]
    negative = ["C3", "France", "Motor", "2024-01-01", -5.0]
    clean, issues = validate(make_df([GOOD, missing, negative]))
    assert clean["claim_id"].tolist() == ["C1"]
    assert set(issues["problem"]) == {"missing amount", "amount not positive"}


def test_unknown_country_is_rejected():
    bad = ["C2", "Atlantis", "Marine", "2024-01-01", 500.0]
    clean, issues = validate(make_df([GOOD, bad]))
    assert issues["problem"].tolist() == ["unknown country"]
