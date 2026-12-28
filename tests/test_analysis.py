import pandas as pd

from src.schemas import AnalysisPlan
from src.data_analyzer import analyze_data_quality
from src.calculation_engine import calculate_result
from src.verification_engine import verify_result


def test_data_quality():

    df = pd.DataFrame({
        "Category": ["A", "A", "B"],
        "Revenue": [100, 100, None]
    })

    result = analyze_data_quality(df)

    assert result["total_rows"] == 3
    assert result["total_columns"] == 2
    assert result["missing_values"] == 1
    assert result["duplicate_rows"] == 1


def test_sum_calculation():

    df = pd.DataFrame({
        "Revenue": [100, 200, 300]
    })

    plan = AnalysisPlan(
        intent="Calculate total revenue",
        operation="sum",
        target_column="Revenue",
        group_by=None,
        chart_type="none",
        explanation="Sum the revenue column."
    )

    result = calculate_result(df, plan)

    assert result == 600

    assert verify_result(
        df,
        plan,
        result
    )


def test_grouped_calculation():

    df = pd.DataFrame({
        "Category": ["A", "B", "A"],
        "Revenue": [100, 200, 300]
    })

    plan = AnalysisPlan(
        intent="Revenue by category",
        operation="sum",
        target_column="Revenue",
        group_by="Category",
        chart_type="bar",
        explanation="Group revenue by category."
    )

    result = calculate_result(df, plan)

    assert result["A"] == 400
    assert result["B"] == 200