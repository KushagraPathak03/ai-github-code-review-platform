import ast
from hashlib import sha256
from typing import Literal

from pydantic import BaseModel

Severity = Literal["critical", "high", "medium", "low", "info"]


class Finding(BaseModel):
    fingerprint: str
    path: str
    start_line: int
    end_line: int
    category: Literal["correctness", "maintainability"]
    severity: Severity
    confidence: float = 1.0
    source: Literal["python-ast"] = "python-ast"
    rule_id: str
    description: str
    evidence: str
    remediation: str


def analyze_python(path: str, source: str) -> list[Finding]:
    def finding(
        line: int, end: int, rule: str, description: str, evidence: str, remediation: str,
        column: int = 0,
    ) -> Finding:
        return Finding(
            fingerprint=sha256(f"{path}:{line}:{column}:{end}:{rule}".encode()).hexdigest(),
            path=path,
            start_line=line,
            end_line=end,
            category="correctness" if rule == "PY001" else "maintainability",
            severity="medium" if rule == "PY001" else "low",
            rule_id=rule,
            description=description,
            evidence=evidence,
            remediation=remediation,
        )

    try:
        # Parse submitted source without importing or executing it.
        tree = ast.parse(source)
    except (SyntaxError, RecursionError) as error:
        line = max(getattr(error, "lineno", None) or 1, 1)
        return [
            finding(
                line, line, "PY001", "Python source could not be parsed.",
                "The parser rejected the input.",
                "Check the syntax and simplify deeply nested expressions.",
            )
        ]

    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                finding(
                    node.lineno, node.lineno, "PY002", "Bare exception handler.",
                    "The handler does not specify exception types.",
                    "Catch the specific exceptions the handler can recover from.",
                )
            )
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for default in [*node.args.defaults, *node.args.kw_defaults]:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    findings.append(
                        finding(
                            default.lineno, default.end_lineno or default.lineno,
                            "PY003", "Mutable function default.",
                            "A mutable literal is shared across calls.",
                            "Use None as the default and create the value inside the function.",
                            default.col_offset,
                        )
                    )
    return sorted(findings, key=lambda item: (item.start_line, item.rule_id, item.fingerprint))[
        :100
    ]
