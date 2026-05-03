from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass
class StaticIssue:
    kind: str
    severity: str
    line: int | None
    title: str
    details: str
    recommendation: str


def _analyze_python_ast(source: str) -> list[StaticIssue]:
    issues: list[StaticIssue] = []
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        issues.append(
            StaticIssue(
                kind="bug",
                severity="high",
                line=exc.lineno,
                title="Python syntax error",
                details=str(exc),
                recommendation="Fix syntax to allow parsing and runtime execution.",
            )
        )
        return issues

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "eval":
                issues.append(
                    StaticIssue(
                        kind="bug",
                        severity="high",
                        line=getattr(node, "lineno", None),
                        title="Use of eval()",
                        details="eval() can execute arbitrary code and is a security risk.",
                        recommendation="Replace eval() with safer parsing or explicit mapping logic.",
                    )
                )
            if node.func.id == "print":
                issues.append(
                    StaticIssue(
                        kind="optimization",
                        severity="low",
                        line=getattr(node, "lineno", None),
                        title="Debug print statement",
                        details="print() in production paths can add noise and I/O overhead.",
                        recommendation="Use a structured logger with proper levels.",
                    )
                )

        if isinstance(node, ast.FunctionDef):
            if len(node.body) > 40:
                issues.append(
                    StaticIssue(
                        kind="optimization",
                        severity="medium",
                        line=node.lineno,
                        title=f"Large function '{node.name}'",
                        details="Function has high statement count and may be hard to maintain.",
                        recommendation="Split into smaller functions with single responsibilities.",
                    )
                )

        if isinstance(node, ast.Try) and len(node.handlers) == 1:
            handler = node.handlers[0]
            if handler.type is None:
                issues.append(
                    StaticIssue(
                        kind="bug",
                        severity="medium",
                        line=handler.lineno,
                        title="Broad bare except",
                        details="Bare except hides unexpected errors and complicates debugging.",
                        recommendation="Catch specific exception types.",
                    )
                )

    return issues


def run_static_analysis(filename: str, source: str) -> tuple[list[StaticIssue], list[str]]:
    notes: list[str] = []
    issues: list[StaticIssue] = []

    if filename.endswith(".py"):
        notes.append("Python AST checks executed.")
        issues.extend(_analyze_python_ast(source))
    else:
        notes.append("No language-specific parser available; only generic checks executed.")

    if "TODO" in source:
        issues.append(
            StaticIssue(
                kind="optimization",
                severity="low",
                line=None,
                title="Pending TODO markers",
                details="TODO comments may indicate unfinished logic.",
                recommendation="Track TODOs in an issue tracker and resolve before release.",
            )
        )

    if len(source.splitlines()) > 700:
        issues.append(
            StaticIssue(
                kind="optimization",
                severity="medium",
                line=None,
                title="Very large file",
                details="Large files are harder to review and test.",
                recommendation="Modularize the file into smaller units.",
            )
        )

    return issues, notes
