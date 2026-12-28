import pandas as pd
import plotly.express as px

from src.schemas import AnalysisPlan


def generate_chart(
    result,
    plan: AnalysisPlan
):

    chart_type = plan.chart_type

    if chart_type == "none":
        return None

    if isinstance(result, pd.Series):

        chart_df = result.rename("Result").reset_index()

        category_column = chart_df.columns[0]

        if chart_df.empty:
            return None

        if chart_type == "bar":

            fig = px.bar(
                chart_df,
                x=category_column,
                y="Result",
                color=category_column,
                title=f"{plan.operation.title()} by {category_column}",
                text_auto=True
            )

            fig.update_layout(
                showlegend=False,
                template="plotly_white"
            )

            return fig

        if chart_type == "line":

            fig = px.line(
                chart_df,
                x=category_column,
                y="Result",
                markers=True,
                title="AI-Generated Trend Analysis"
            )

            fig.update_layout(
                template="plotly_white"
            )

            return fig

        if chart_type == "pie":

            # Pie charts require nonnegative values.
            if (
                not pd.api.types.is_numeric_dtype(chart_df["Result"])
                or chart_df["Result"].isna().any()
                or (chart_df["Result"] < 0).any()
                or chart_df["Result"].sum() <= 0
            ):
                return None

            fig = px.pie(
                chart_df,
                names=category_column,
                values="Result",
                hole=0.4,
                title="AI-Generated Category Distribution"
            )

            fig.update_layout(
                template="plotly_white"
            )

            return fig

        if chart_type == "histogram":

            fig = px.histogram(
                chart_df,
                x="Result",
                title="AI-Generated Result Distribution"
            )

            fig.update_layout(
                template="plotly_white"
            )

            return fig

    return None