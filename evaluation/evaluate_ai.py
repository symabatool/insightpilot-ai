import pandas as pd

from src.ai_agent import interpret_question


def evaluate_ai():

    dataset = pd.read_csv(
        "evaluation/golden_dataset.csv"
    )

    questions = pd.read_csv(
        "evaluation/golden_questions.csv"
    )

    results = []

    for _, row in questions.iterrows():

        question = row["question"]

        try:

            prediction = interpret_question(
                question,
                dataset
            )

            expected_column = row["target_column"]
            expected_operation = row["operation"]

            expected_group = (
                None
                if pd.isna(row["group_by"])
                else row["group_by"]
            )

            column_correct = (
                prediction.target_column == expected_column
            )

            operation_correct = (
                prediction.operation == expected_operation
            )

            group_correct = (
                prediction.group_by == expected_group
            )

            all_correct = (
                column_correct
                and operation_correct
                and group_correct
            )

            results.append({
                "question": question,
                "expected_column": expected_column,
                "predicted_column": prediction.target_column,
                "expected_operation": expected_operation,
                "predicted_operation": prediction.operation,
                "expected_group": expected_group,
                "predicted_group": prediction.group_by,
                "correct": all_correct
            })

        except Exception as e:

            results.append({
                "question": question,
                "expected_column": row["target_column"],
                "predicted_column": None,
                "expected_operation": row["operation"],
                "predicted_operation": None,
                "expected_group": row["group_by"],
                "predicted_group": None,
                "correct": False,
                "error": str(e)
            })

    results_df = pd.DataFrame(results)

    results_df.to_csv(
        "evaluation/evaluation_results.csv",
        index=False
    )

    accuracy = results_df["correct"].mean() * 100

    print("\nAI Evaluation Results")
    print("---------------------")

    print(f"Total Questions: {len(results_df)}")
    print(f"Accuracy: {accuracy:.2f}%")

    print("\nResults saved to:")
    print("evaluation/evaluation_results.csv")


if __name__ == "__main__":
    evaluate_ai()