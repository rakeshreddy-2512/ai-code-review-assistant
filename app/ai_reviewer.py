from __future__ import annotations

import os
from openai import OpenAI

from app.models import CodeIssue
from app.static_analysis import StaticIssue


SYSTEM_PROMPT = """You are a senior software engineer performing code review.
Return concise JSON with keys: summary, bugs, optimizations, ai_explanation.
Each issue object keys: severity,file,line,title,details,recommendation.
Focus on correctness, reliability, security, and performance.
"""


def _issue_to_dict(issue: StaticIssue, filename: str) -> dict:
    return {
        "severity": issue.severity,
        "file": filename,
        "line": issue.line,
        "title": issue.title,
        "details": issue.details,
        "recommendation": issue.recommendation,
    }


def build_ai_review(
    *,
    filename: str,
    code: str,
    static_issues: list[StaticIssue],
    model: str,
    max_tokens: int,
) -> dict:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    static_context = [_issue_to_dict(item, filename) for item in static_issues]

    response = client.responses.create(
        model=model,
        max_output_tokens=max_tokens,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": (
                            "Review this code and return JSON only.\n"
                            f"File: {filename}\n"
                            f"Static findings: {static_context}\n"
                            f"Code:\n{code}"
                        ),
                    }
                ],
            },
        ],
        text={"format": {"type": "json_object"}},
    )

    return response.output_parsed
