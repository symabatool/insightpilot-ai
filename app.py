import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from src.schemas import AnalysisPlan
from src.data_analyzer import analyze_data_quality
from src.ai_agent import interpret_question
from src.calculation_engine import calculate_result
from src.verification_engine import verify_result
from src.chart_generator import generate_chart


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="InsightPilot AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def display_chart(fig):
    """Display a Plotly chart safely."""

    if fig is None:
        st.info("No chart is available for this analysis.")
        return

    st.plotly_chart(
        fig,
        use_container_width=True
    )


def calculate_missing_percentage(df):
    """Calculate percentage of missing dataset cells."""

    total_cells = df.shape[0] * df.shape[1]

    if total_cells == 0:
        return 0.0

    missing_cells = df.isna().sum().sum()

    return round(
        missing_cells / total_cells * 100,
        2
    )


def display_calculation_result(result, interpretation):
    """Display scalar or grouped calculation results."""

    if isinstance(result, pd.Series):

        result_df = result.rename("Result").reset_index()

        st.dataframe(
            result_df,
            use_container_width=True
        )

    elif isinstance(result, pd.DataFrame):

        st.dataframe(
            result,
            use_container_width=True
        )

    elif isinstance(result, (int, float)):

        st.metric(
            "Calculated Value",
            f"{result:,.2f}"
        )

    else:

        st.write(result)


# ==================================================
# CUSTOM DESIGN
# ==================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 800;
        color: #2563EB;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 18px;
        color: #64748B;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        padding: 15px;
        border-radius: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🤖 InsightPilot AI")

    st.caption("AI-Powered Data Analyst Agent")

    st.divider()

    st.markdown(
        """
        ### Features

        - 📂 Dataset Upload
        - 🔍 Data Quality Analysis
        - 📊 Interactive Visualizations
        - 🤖 Gemini AI Analysis
        - 🛡️ Result Verification
        - 🎯 AI Evaluation Dashboard
        """
    )

    st.divider()

    st.info(
        "Upload a dataset to explore its quality, "
        "visualizations, and AI-powered insights."
    )


# ==================================================
# APPLICATION HEADER
# ==================================================

st.markdown(
    '<div class="main-title">📊 InsightPilot AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload Your Data. Ask Questions. Discover Insights.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# DATASET UPLOAD
# ==================================================

st.header("📁 Upload Your Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx"],
    key="dataset_uploader"
)


if uploaded_file is not None:

    # ==============================================
    # LOAD DATASET
    # ==============================================

    try:

        if uploaded_file.name.lower().endswith(".csv"):

            df = pd.read_csv(uploaded_file)

        else:

            df = pd.read_excel(uploaded_file)

        if df.empty:

            st.warning(
                "The uploaded dataset contains no data rows."
            )

        else:

            st.success(
                "Dataset uploaded successfully!"
            )

    except Exception as e:

        st.error(f"Unable to load dataset: {e}")
        st.stop()

    # ==============================================
    # DATA QUALITY ANALYSIS
    # ==============================================

    try:

        analysis = analyze_data_quality(df)

    except Exception as e:

        st.error(
            f"Data quality analysis failed: {e}"
        )

        st.stop()

    total_rows = analysis["total_rows"]
    total_columns = analysis["total_columns"]
    missing_values = analysis["missing_values"]
    duplicate_rows = analysis["duplicate_rows"]

    column_analysis = analysis["column_analysis"]

    missing_percentage = calculate_missing_percentage(df)

    # ==============================================
    # DATASET OVERVIEW
    # ==============================================

    st.header("📊 Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Rows", total_rows)

    col2.metric("Total Columns", total_columns)

    col3.metric("Missing Values", missing_values)

    col4.metric("Duplicate Rows", duplicate_rows)

    st.divider()

    # ==============================================
    # DATASET PREVIEW
    # ==============================================

    st.header("📋 Dataset Preview")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )

    with st.expander("View Column Information"):

        column_info = pd.DataFrame({
            "Column": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isna().sum().values,
            "Unique Values": df.nunique().values
        })

        st.dataframe(
            column_info,
            use_container_width=True
        )

    st.divider()

    # ==============================================
    # DATA QUALITY REPORT
    # ==============================================

    st.header("🔍 Data Quality Analysis")

    st.metric(
        "Missing Data Percentage",
        f"{missing_percentage:.2f}%"
    )

    st.subheader("Column Quality Report")

    st.dataframe(
        column_analysis,
        use_container_width=True
    )

    # ==============================================
    # MISSING VALUES CHART
    # ==============================================

    st.subheader("📈 Missing Values by Column")

    if (
        not column_analysis.empty
        and "Missing Values" in column_analysis.columns
        and "Column" in column_analysis.columns
    ):

        fig = px.bar(
            column_analysis,
            x="Column",
            y="Missing Values",
            color="Missing Values",
            color_continuous_scale="Reds",
            title="Missing Values by Column"
        )

        fig.update_layout(
            template="plotly_white"
        )

        display_chart(fig)

    else:

        st.info("No column information available.")

    # ==============================================
    # QUALITY WARNINGS
    # ==============================================

    st.header("⚠️ Automated Quality Warnings")

    warnings = list(analysis.get("warnings") or [])

    if missing_values > 0:

        warnings.append(
            f"Dataset contains {missing_values} missing values."
        )

    if duplicate_rows > 0:

        warnings.append(
            f"Dataset contains {duplicate_rows} duplicate rows."
        )

    if total_rows == 0:

        warnings.append(
            "Dataset contains no rows."
        )

    if warnings:

        for warning in dict.fromkeys(warnings):
            st.warning(warning)

    else:

        st.success(
            "No major data quality issues detected!"
        )

    st.divider()

    # ==============================================
    # INTERACTIVE VISUALIZATION DASHBOARD
    # ==============================================

    st.header("📊 Interactive Visualization Dashboard")

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns.tolist()

    all_columns = df.columns.tolist()

    chart_type = st.selectbox(
        "Choose Chart Type",
        [
            "Bar Chart",
            "Line Chart",
            "Pie Chart",
            "Histogram",
            "Scatter Plot",
            "Box Plot",
            "Correlation Heatmap"
        ]
    )

    if df.empty:

        st.warning(
            "Upload a dataset containing rows to generate charts."
        )

    else:

        try:

            # ======================================
            # BAR CHART
            # ======================================

            if chart_type == "Bar Chart":

                if categorical_columns and numeric_columns:

                    x = st.selectbox(
                        "Category Column",
                        categorical_columns
                    )

                    y = st.selectbox(
                        "Numeric Column",
                        numeric_columns
                    )

                    aggregation = st.selectbox(
                        "Aggregation",
                        ["Sum", "Average", "Count"]
                    )

                    chart_data = df[[x, y]].copy()

                    chart_data[x] = (
                        chart_data[x]
                        .astype("string")
                        .fillna("Missing")
                    )

                    if aggregation == "Sum":

                        grouped = (
                            chart_data.groupby(x)[y]
                            .sum()
                            .reset_index()
                        )

                    elif aggregation == "Average":

                        grouped = (
                            chart_data.groupby(x)[y]
                            .mean()
                            .reset_index()
                        )

                    else:

                        grouped = (
                            chart_data.groupby(x)[y]
                            .count()
                            .reset_index()
                        )

                    grouped = grouped.sort_values(
                        y,
                        ascending=False
                    ).head(20)

                    fig = px.bar(
                        grouped,
                        x=x,
                        y=y,
                        color=x,
                        title=f"{aggregation} of {y} by {x}"
                    )

                    fig.update_layout(
                        template="plotly_white",
                        showlegend=False
                    )

                    display_chart(fig)

                else:

                    st.warning(
                        "Bar charts require categorical "
                        "and numeric columns."
                    )

            # ======================================
            # LINE CHART
            # ======================================

            elif chart_type == "Line Chart":

                if numeric_columns:

                    x = st.selectbox(
                        "X-Axis",
                        all_columns
                    )

                    y = st.selectbox(
                        "Y-Axis",
                        numeric_columns
                    )

                    selected_columns = list(dict.fromkeys([x, y]))

                    chart_data = (
                        df[selected_columns]
                        .dropna()
                        .sort_values(x)
                    )

                    if chart_data.empty:

                        st.warning(
                            "No valid data available for this chart."
                        )

                    else:

                        fig = px.line(
                            chart_data,
                            x=x,
                            y=y,
                            markers=True,
                            title=f"{y} Across {x}"
                        )

                        fig.update_layout(
                            template="plotly_white"
                        )

                        display_chart(fig)

                else:

                    st.warning(
                        "Line charts require a numeric column."
                    )

            # ======================================
            # PIE CHART
            # ======================================

            elif chart_type == "Pie Chart":

                if categorical_columns:

                    column = st.selectbox(
                        "Category Column",
                        categorical_columns
                    )

                    counts = (
                        df[column]
                        .astype("string")
                        .fillna("Missing")
                        .value_counts()
                        .head(10)
                        .reset_index()
                    )

                    counts.columns = [
                        "Category",
                        "Count"
                    ]

                    fig = px.pie(
                        counts,
                        names="Category",
                        values="Count",
                        hole=0.4,
                        title=f"Distribution of {column}"
                    )

                    display_chart(fig)

                else:

                    st.warning(
                        "Pie charts require a categorical column."
                    )

            # ======================================
            # HISTOGRAM
            # ======================================

            elif chart_type == "Histogram":

                if numeric_columns:

                    column = st.selectbox(
                        "Numeric Column",
                        numeric_columns
                    )

                    bins = st.slider(
                        "Number of Bins",
                        5,
                        100,
                        20
                    )

                    fig = px.histogram(
                        df,
                        x=column,
                        nbins=bins,
                        title=f"Distribution of {column}"
                    )

                    display_chart(fig)

                else:

                    st.warning(
                        "Histograms require numeric data."
                    )

            # ======================================
            # SCATTER PLOT
            # ======================================

            elif chart_type == "Scatter Plot":

                if len(numeric_columns) >= 2:

                    x = st.selectbox(
                        "X-Axis",
                        numeric_columns
                    )

                    y = st.selectbox(
                        "Y-Axis",
                        numeric_columns,
                        index=1
                    )

                    fig = px.scatter(
                        df,
                        x=x,
                        y=y,
                        opacity=0.7,
                        title=f"{x} vs {y}"
                    )

                    display_chart(fig)

                else:

                    st.warning(
                        "Scatter plots require two numeric columns."
                    )

            # ======================================
            # BOX PLOT
            # ======================================

            elif chart_type == "Box Plot":

                if numeric_columns:

                    y = st.selectbox(
                        "Numeric Column",
                        numeric_columns
                    )

                    group_options = (
                        ["None"] + categorical_columns
                    )

                    group = st.selectbox(
                        "Group By",
                        group_options
                    )

                    if group == "None":

                        fig = px.box(
                            df,
                            y=y,
                            title=f"Box Plot of {y}"
                        )

                    else:

                        fig = px.box(
                            df,
                            x=group,
                            y=y,
                            title=f"{y} by {group}"
                        )

                    display_chart(fig)

                else:

                    st.warning(
                        "Box plots require numeric data."
                    )

            # ======================================
            # CORRELATION HEATMAP
            # ======================================

            elif chart_type == "Correlation Heatmap":

                if len(numeric_columns) >= 2:

                    correlation = (
                        df[numeric_columns]
                        .corr()
                    )

                    if correlation.notna().any().any():

                        fig = px.imshow(
                            correlation,
                            text_auto=True,
                            color_continuous_scale="RdBu",
                            zmin=-1,
                            zmax=1,
                            title="Correlation Heatmap"
                        )

                        display_chart(fig)

                    else:

                        st.warning(
                            "Not enough valid numeric data "
                            "to calculate correlations."
                        )

                else:

                    st.warning(
                        "At least two numeric columns are required."
                    )

        except Exception as chart_error:

            st.error(
                f"Unable to generate chart: {chart_error}"
            )

    st.divider()

    # ==============================================
    # GEMINI AI QUESTION INTERFACE
    # ==============================================

    st.header("🤖 Ask InsightPilot AI")

    question = st.text_input(
        "Ask a question about your dataset",
        placeholder="What is the average salary?"
    )

    analyze_button = st.button(
        "🚀 Analyze with AI",
        type="primary"
    )

    if analyze_button:

        if not question.strip():

            st.warning(
                "Please enter a question."
            )

        elif df.empty:

            st.warning(
                "The dataset must contain data rows."
            )

        else:

            try:

                with st.spinner(
                    "Gemini is interpreting your question..."
                ):

                    interpretation = interpret_question(
                        question,
                        df
                    )

                st.success(
                    "Question interpreted successfully!"
                )

                # ======================================
                # AI INTERPRETATION
                # ======================================

                st.subheader("🧠 AI Interpretation")

                st.info(
                    interpretation.explanation
                )

                st.subheader("📋 Structured Analysis Plan")

                st.json(
                    interpretation.model_dump()
                )

                # ======================================
                # ANALYSIS DETAILS
                # ======================================

                st.subheader("🔎 Analysis Details")

                col1, col2 = st.columns(2)

                with col1:

                    st.write(
                        "**Intent:**",
                        interpretation.intent
                    )

                    st.write(
                        "**Operation:**",
                        interpretation.operation
                    )

                    st.write(
                        "**Target Column:**",
                        interpretation.target_column
                    )

                with col2:

                    st.write(
                        "**Group By:**",
                        interpretation.group_by
                    )

                    st.write(
                        "**Recommended Chart:**",
                        interpretation.chart_type
                    )

                st.divider()

                # ======================================
                # CALCULATION AND VERIFICATION
                # ======================================

                st.header("🛡️ AI Insight Verification Panel")

                if interpretation.operation == "none":

                    st.info(
                        "No supported numerical calculation "
                        "was identified."
                    )

                else:

                    result = calculate_result(
                        df,
                        interpretation
                    )

                    verified = verify_result(
                        df,
                        interpretation,
                        result
                    )

                    st.subheader("🧮 Python Calculation")

                    st.write(
                        "**Operation:**",
                        interpretation.operation
                    )

                    st.write(
                        "**Target Column:**",
                        interpretation.target_column
                    )

                    st.subheader("📊 Calculated Result")

                    display_calculation_result(
                        result,
                        interpretation
                    )

                    # ==================================
                    # VERIFICATION STATUS
                    # ==================================

                    st.subheader("✅ Verification Status")

                    if verified:

                        st.success(
                            "Verified! The calculation "
                            "passed the verification check."
                        )

                    else:

                        st.error(
                            "Verification failed."
                        )

                    # ==================================
                    # AI-GENERATED VISUALIZATION
                    # ==================================

                    st.subheader(
                        "📈 AI-Generated Visualization"
                    )

                    if verified:

                        fig = generate_chart(
                            result,
                            interpretation
                        )

                        display_chart(fig)

                    else:

                        st.warning(
                            "Chart generation skipped "
                            "because verification failed."
                        )

            except Exception as ai_error:

                st.error(
                    f"AI analysis failed: {ai_error}"
                )

                st.info(
                    "Check your Gemini API configuration, "
                    "dataset columns, and analysis modules."
                )

else:

    st.info(
        "👆 Upload a CSV or Excel dataset to get started."
    )


# ==================================================
# GEMINI EVALUATION DASHBOARD
# ==================================================

st.divider()

st.header("🎯 Gemini AI Evaluation Dashboard")

RESULTS_PATH = (
    Path(__file__).resolve().parent
    / "evaluation"
    / "evaluation_results.csv"
)

if RESULTS_PATH.exists():

    try:

        evaluation_df = pd.read_csv(RESULTS_PATH)

        required_columns = {
            "question",
            "correct"
        }

        if not required_columns.issubset(
            evaluation_df.columns
        ):

            st.error(
                "Evaluation results are missing "
                "required columns."
            )

        elif evaluation_df.empty:

            st.warning(
                "Evaluation results are empty."
            )

        else:

            correct_values = (
                evaluation_df["correct"]
                .astype(str)
                .str.strip()
                .str.lower()
            )

            valid_values = correct_values.isin(
                ["true", "false"]
            )

            if not valid_values.all():

                st.error(
                    "Invalid values found in "
                    "the correctness column."
                )

            else:

                evaluation_df["correct"] = (
                    correct_values == "true"
                )

                total_questions = len(evaluation_df)

                correct_predictions = int(
                    evaluation_df["correct"].sum()
                )

                incorrect_predictions = (
                    total_questions - correct_predictions
                )

                accuracy = (
                    correct_predictions
                    / total_questions
                    * 100
                )

                # ======================================
                # EVALUATION METRICS
                # ======================================

                st.subheader("📊 Evaluation Overview")

                col1, col2, col3, col4 = st.columns(4)

                col1.metric(
                    "Total Questions",
                    total_questions
                )

                col2.metric(
                    "Correct Predictions",
                    correct_predictions
                )

                col3.metric(
                    "Incorrect Predictions",
                    incorrect_predictions
                )

                col4.metric(
                    "AI Accuracy",
                    f"{accuracy:.2f}%"
                )

                # ======================================
                # EVALUATION CHART
                # ======================================

                st.subheader(
                    "📈 Correct vs Incorrect Predictions"
                )

                chart_df = pd.DataFrame({
                    "Status": [
                        "Correct",
                        "Incorrect"
                    ],
                    "Count": [
                        correct_predictions,
                        incorrect_predictions
                    ]
                })

                fig = px.bar(
                    chart_df,
                    x="Status",
                    y="Count",
                    color="Status",
                    title="Gemini AI Evaluation Results",
                    color_discrete_map={
                        "Correct": "#2563EB",
                        "Incorrect": "#7C3AED"
                    },
                    text="Count"
                )

                fig.update_traces(
                    textposition="outside",
                    marker_line_width=0
                )

                fig.update_layout(
                    template="plotly_white",
                    showlegend=False,
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(
                        family="Arial",
                        color="#0F172A"
                    ),
                    title_font_size=18
                )

                display_chart(fig)

                # ======================================
                # QUESTION-LEVEL RESULTS
                # ======================================

                st.subheader(
                    "📋 Question-Level Evaluation Results"
                )

                evaluation_df["Status"] = (
                    evaluation_df["correct"]
                    .map({
                        True: "✅ Correct",
                        False: "❌ Incorrect"
                    })
                )

                st.dataframe(
                    evaluation_df,
                    use_container_width=True
                )

                # ======================================
                # FILTER EVALUATION RESULTS
                # ======================================

                st.subheader(
                    "🔍 Filter Evaluation Results"
                )

                filter_option = st.selectbox(
                    "Select Result Type",
                    [
                        "All Questions",
                        "Correct Predictions",
                        "Incorrect Predictions"
                    ]
                )

                if filter_option == "Correct Predictions":

                    filtered_df = evaluation_df[
                        evaluation_df["correct"]
                    ]

                elif filter_option == "Incorrect Predictions":

                    filtered_df = evaluation_df[
                        ~evaluation_df["correct"]
                    ]

                else:

                    filtered_df = evaluation_df

                st.dataframe(
                    filtered_df,
                    use_container_width=True
                )

                # ======================================
                # DOWNLOAD RESULTS
                # ======================================

                st.download_button(
                    "📥 Download Evaluation Results",
                    data=evaluation_df.to_csv(index=False),
                    file_name="insightpilot_evaluation_results.csv",
                    mime="text/csv"
                )

    except Exception as e:

        st.error(
            f"Unable to load evaluation results: {e}"
        )

else:

    st.warning(
        "Evaluation results have not been generated yet."
    )

    st.code(
        "python -m evaluation.evaluate_ai",
        language="powershell"
    )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "InsightPilot AI | CodeGirls AI Engineering Capstone"
)
