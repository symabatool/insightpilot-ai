import pandas as pd
import pytest
from types import SimpleNamespace

from src.calculation_engine import calculate_result
from src.verification_engine import verify_result


@pytest.fixture
def df():
    return pd.DataFrame({
        "category": ["Books", "Tech", "Books", "Food", "Tech"],
        "revenue": [120, 300, 80, 50, 200],
        "units": [3, 2, 2, 5, 1]
    })


def make_plan(operation, column, group_by=None):
    return SimpleNamespace(
        operation=operation,
        target_column=column,
        group_by=group_by
    )


def test_total_revenue(df):
    result = calculate_result(df, make_plan("sum", "revenue"))
    assert result == 750


def test_average_revenue(df):
    result = calculate_result(df, make_plan("average", "revenue"))
    assert result == 150


def test_total_units(df):
    result = calculate_result(df, make_plan("sum", "units"))
    assert result == 13


def test_maximum_revenue(df):
    result = calculate_result(df, make_plan("max", "revenue"))
    assert result == 300


def test_minimum_revenue(df):
    result = calculate_result(df, make_plan("min", "revenue"))
    assert result == 50


def test_revenue_by_category(df):
    result = calculate_result(
        df,
        make_plan("sum", "revenue", "category")
    )

    assert result.to_dict() == {
        "Books": 200,
        "Food": 50,
        "Tech": 500
    }


def test_verification(df):
    plan = make_plan("sum", "revenue")
    result = calculate_result(df, plan)

    assert verify_result(df, plan, result) is True
