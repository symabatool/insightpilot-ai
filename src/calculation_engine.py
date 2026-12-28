import pandas as pd

from src.schemas import AnalysisPlan


def calculate_result(
    df: pd.DataFrame,
    plan: AnalysisPlan
):

    operation = plan.operation
    target = plan.target_column
    group_by = plan.group_by

    supported_operations = {
        "sum",
        "mean",
        "count",
        "min",
        "max",
        "median"
    }

    if operation not in supported_operations:

        raise ValueError(
            f"Unsupported operation: {operation}"
        )

    if target is None:

        if operation == "count" and group_by is None:
            return int(len(df))

        raise ValueError(
            "A target column is required."
        )

    if target not in df.columns:

        raise ValueError(
            f"Column '{target}' does not exist."
        )

    if group_by is not None and group_by not in df.columns:

        raise ValueError(
            f"Grouping column '{group_by}' does not exist."
        )

    numeric_operations = {
        "sum",
        "mean",
        "median"
    }

    if operation in numeric_operations:

        if not pd.api.types.is_numeric_dtype(df[target]):

            raise ValueError(
                f"Column '{target}' must be numeric "
                f"for operation '{operation}'."
            )

    if group_by is not None:

        grouped = df.groupby(
            group_by,
            dropna=False
        )[target]

        if operation == "sum":
            return grouped.sum()

        if operation == "mean":
            return grouped.mean()

        if operation == "count":
            return grouped.count()

        if operation == "min":
            return grouped.min()

        if operation == "max":
            return grouped.max()

        if operation == "median":
            return grouped.median()

    series = df[target]

    if operation == "sum":
        return series.sum()

    if operation == "mean":
        return series.mean()

    if operation == "count":
        return int(series.count())

    if operation == "min":
        return series.min()

    if operation == "max":
        return series.max()

    if operation == "median":
        return series.median()