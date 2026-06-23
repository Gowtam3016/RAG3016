import json
from functools import lru_cache

import ollama

from app.models.schemas import QueryAnalysis

MODEL = "llama3.2"  # or "mistral"


@lru_cache(maxsize=1)
def _client():
    return ollama.Client(host="http://localhost:11434")


QUERY_ANALYSIS_SYSTEM_PROMPT = """
You convert a customer's natural-language product requirement
into structured technical intent.

Respond ONLY with valid JSON.

Schema:

{
  "technical_intent": string,
  "required_features": string[],
  "industry_domain": string|null,
  "hardware_need": string|null,
  "software_need": string|null,
  "constraints": string[]
}
"""


def analyze_query_llm(query: str) -> QueryAnalysis:

    response = _client().chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": QUERY_ANALYSIS_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": query
            }
        ]
    )

    raw = response["message"]["content"].strip()

    raw = (
        raw.replace("```json", "")
        .replace("```", "")
        .strip()
    )

    try:
        data = json.loads(raw)

        return QueryAnalysis(
            original_query=query,
            **data
        )

    except Exception:
        return QueryAnalysis(
            original_query=query,
            technical_intent=query,
            required_features=query.split(),
            industry_domain=None,
            hardware_need=None,
            software_need=None,
            constraints=[]
        )


REASONING_SYSTEM_PROMPT = """
You are a National Instruments / Endaq solutions engineer.

Given a customer requirement and a product document chunk,
write a concise explanation of why this product matches.

Use only facts from the chunk.
Do not hallucinate.
"""


def generate_reasoning(
        customer_requirement: str,
        product_name: str,
        chunk_text: str
) -> str:

    response = _client().chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": REASONING_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content":
                    f"Customer requirement: {customer_requirement}\n\n"
                    f"Product: {product_name}\n\n"
                    f"Document chunk:\n{chunk_text}"
            }
        ]
    )

    return response["message"]["content"].strip()