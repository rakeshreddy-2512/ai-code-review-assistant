from __future__ import annotations

import json
import os

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from app.ai_reviewer import build_ai_review
from app.models import CodeIssue, ReviewResponse
from app.static_analysis import run_static_analysis


app = FastAPI(
    title="AI Code Review Assistant",
    description="Uploads code, runs static analysis, then asks OpenAI for review insights.",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/review", response_model=ReviewResponse)
async def review_code(
    file: UploadFile = File(...),
    model: str = Form("gpt-4.1-mini"),
    max_tokens: int = Form(1200),
) -> ReviewResponse:
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY is not configured.")

    raw = await file.read()
    try:
        source = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Only UTF-8 text files are supported.") from exc

    static_issues, static_notes = run_static_analysis(file.filename, source)

    ai_payload = build_ai_review(
        filename=file.filename,
        code=source,
        static_issues=static_issues,
        model=model,
        max_tokens=max_tokens,
    )

    bugs = [
        CodeIssue(**item)
        for item in (ai_payload.get("bugs", []) + [
            {
                "severity": issue.severity,
                "file": file.filename,
                "line": issue.line,
                "title": issue.title,
                "details": issue.details,
                "recommendation": issue.recommendation,
            }
            for issue in static_issues
            if issue.kind == "bug"
        ])
    ]
    opts = [
        CodeIssue(**item)
        for item in (ai_payload.get("optimizations", []) + [
            {
                "severity": issue.severity,
                "file": file.filename,
                "line": issue.line,
                "title": issue.title,
                "details": issue.details,
                "recommendation": issue.recommendation,
            }
            for issue in static_issues
            if issue.kind == "optimization"
        ])
    ]

    return ReviewResponse(
        summary=ai_payload.get("summary", "Code review completed."),
        bugs=bugs,
        optimizations=opts,
        static_analysis_notes=static_notes,
        ai_explanation=ai_payload.get("ai_explanation", json.dumps(ai_payload)),
    )
