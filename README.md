# AI Code Review Assistant

A production-oriented **AI Code Review Assistant** built with **Python**, **FastAPI**, **OpenAI APIs**, and lightweight **static code analysis**.

It accepts uploaded code files, scans them for likely issues, asks an OpenAI model for deeper review, and returns:

- Bug risks and correctness problems
- Optimization suggestions
- Static-analysis findings
- Human-readable explanation of the review

---

## Features

- **File upload review API** (`/review`)
- **Static analysis layer** (AST-driven Python checks + generic heuristics)
- **AI review layer** using OpenAI Responses API
- **Structured output** with severity, location, and recommendations
- **Health check endpoint** (`/health`)

---

## Tech Stack

- Python 3.11+
- FastAPI
- OpenAI Python SDK
- Pydantic v2

---

## Project Structure

```text
.
├── app
│   ├── ai_reviewer.py       # OpenAI integration
│   ├── main.py              # FastAPI app and endpoints
│   ├── models.py            # Request/response models
│   └── static_analysis.py   # Static analysis checks
├── requirements.txt
└── README.md
```

---

## Setup

### 1) Clone and install

```bash
git clone <your-repo-url>
cd ai-code-review-assistant
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Configure environment

```bash
export OPENAI_API_KEY="your_api_key_here"
```

### 3) Run the API

```bash
uvicorn app.main:app --reload
```

Server starts at: `http://127.0.0.1:8000`

---

## API Usage

### Health check

```bash
curl http://127.0.0.1:8000/health
```

### Review a file

```bash
curl -X POST "http://127.0.0.1:8000/review" \
  -F "file=@example.py" \
  -F "model=gpt-4.1-mini" \
  -F "max_tokens=1200"
```

### Example Response (shape)

```json
{
  "summary": "The code has one critical bug and two optimization opportunities.",
  "bugs": [
    {
      "severity": "high",
      "file": "example.py",
      "line": 22,
      "title": "Use of eval()",
      "details": "eval() may execute attacker-controlled input.",
      "recommendation": "Replace with a strict parser."
    }
  ],
  "optimizations": [],
  "static_analysis_notes": ["Python AST checks executed."],
  "ai_explanation": "I prioritized correctness and security based on code flow..."
}
```

---

## Static Analysis Rules Included

Current built-in checks include:

- Python syntax errors
- `eval()` usage detection
- Bare `except:` detection
- Debug `print()` usage
- Oversized function heuristic
- TODO marker tracking
- Very large file heuristic

You can extend `app/static_analysis.py` with additional language checks and rule packs.

---

## Security Notes

- Never expose your `OPENAI_API_KEY` in frontend/client code.
- Treat uploaded files as untrusted input.
- Add rate limiting, auth, and malware scanning for production.

---

## Roadmap

- Multi-file and ZIP repository uploads
- PR-style diffs and inline comments
- Language-aware analyzers (JS/TS, Go, Java)
- Persistent review history + dashboard

---

## License

This project is licensed under the terms in `LICENSE`.
