from typing import Literal
from pydantic import BaseModel, Field


Operation = Literal[
    "sum",
    "mean",
    "count",
    "min",
    "max",
    "median",
    "none"
]

ChartType = Literal[
    "bar",
    "line",
    "pie",
    "histogram",
    "none"
]


class AnalysisPlan(BaseModel):

    intent: str = Field(
        description="What the user wants to analyze"
    )

    operation: Operation = Field(
        description="The mathematical operation to perform"
    )

    target_column: str | None = Field(
        default=None,
        description="Column to analyze"
    )

    group_by: str | None = Field(
        default=None,
        description="Optional grouping column"
    )

    chart_type: ChartType = Field(
        default="none",
        description="Recommended visualization"
    )

    explanation: str = Field(
        description="Brief explanation of the analysis plan"
    )