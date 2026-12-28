import math
import numbers
import pandas as pd

from src.schemas import AnalysisPlan


def verify_result(
    df: pd.DataFrame,
    plan: AnalysisPlan,
    result
) -> bool:

    from src.calculation_engine import calculate_result

    try:

        expected = calculate_result(
            df,
            plan
        )

        if isinstance(expected, pd.Series):

            if not isinstance(result, pd.Series):
                return False

            pd.testing.assert_series_equal(
                expected.sort_index(),
                result.sort_index(),
                check_names=False,
                check_dtype=False,
                rtol=1e-6,
                atol=1e-9
            )

            return True

        if (
            isinstance(expected, numbers.Number)
            and isinstance(result, numbers.Number)
        ):

            return math.isclose(
                float(expected),
                float(result),
                rel_tol=1e-6,
                abs_tol=1e-9
            )

        return expected == result

    except Exception:

        return False