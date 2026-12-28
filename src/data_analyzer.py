import pandas as pd


def analyze_data_quality(df: pd.DataFrame) -> dict:

    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = int(
        df.isna().sum().sum()
    )

    duplicate_rows = int(
        df.duplicated().sum()
    )

    total_cells = total_rows * total_columns

    missing_percentage = (
        round(missing_values / total_cells * 100, 2)
        if total_cells > 0
        else 0.0
    )

    column_analysis = []

    for column in df.columns:

        column_missing = int(
            df[column].isna().sum()
        )

        column_missing_percentage = (
            round(column_missing / total_rows * 100, 2)
            if total_rows > 0
            else 0.0
        )

        column_analysis.append({
            "Column": column,
            "Data Type": str(df[column].dtype),
            "Missing Values": column_missing,
            "Missing %": column_missing_percentage,
            "Unique Values": int(df[column].nunique())
        })

    warnings = []

    if missing_values > 0:

        warnings.append(
            f"Found {missing_values} missing values."
        )

    if duplicate_rows > 0:

        warnings.append(
            f"Found {duplicate_rows} duplicate rows."
        )

    if total_rows == 0:

        warnings.append(
            "Dataset contains no rows."
        )

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_values": missing_values,
        "missing_percentage": missing_percentage,
        "duplicate_rows": duplicate_rows,
        "column_analysis": pd.DataFrame(column_analysis),
        "warnings": warnings
    }