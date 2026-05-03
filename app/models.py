from pydantic import BaseModel, Field


class ReviewOptions(BaseModel):
    language_hint: str | None = Field(default=None, description="Optional language hint")
    max_tokens: int = Field(default=1200, ge=200, le=4000)
    model: str = Field(default="gpt-4.1-mini")


class CodeIssue(BaseModel):
    severity: str
    file: str
    line: int | None = None
    title: str
    details: str
    recommendation: str


class ReviewResponse(BaseModel):
    summary: str
    bugs: list[CodeIssue]
    optimizations: list[CodeIssue]
    static_analysis_notes: list[str]
    ai_explanation: str
