import os
import json

from dotenv import load_dotenv
from google import genai

from src.schemas import AnalysisPlan

load_dotenv()


def interpret_question(question, df):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from your .env file."
        )

    client = genai.Client(api_key=api_key)

    dataset_info = {
        "columns": df.columns.tolist(),
        "data_types": df.dtypes.astype(str).to_dict(),
        "total_rows": len(df)
    }

    prompt = f"""
    You are an intelligent data analysis assistant.

    Interpret the user's question about the dataset.

    Dataset information:
    {json.dumps(dataset_info)}

    User question:
    {question}

    Instructions:
    1. Identify the analytical intent.
    2. Select only existing dataset columns.
    3. Choose the appropriate operation.
    4. Identify grouping columns if needed.
    5. Recommend an appropriate chart.
    6. Do not calculate numerical results.
    7. If the question cannot be understood, use intent 'unknown'.

    Return the result according to the provided schema.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": AnalysisPlan,
            "temperature": 0
        }
    )

    result = AnalysisPlan.model_validate_json(
        response.text
    )

    return result