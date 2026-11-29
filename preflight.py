"""LM Studio and repository preflight checks."""

from __future__ import annotations

import json
import py_compile
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterable

from config.settings import settings


def check_python_syntax(paths: Iterable[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        if not path.is_file():
            continue
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            errors.append(str(exc))
    return errors


def lm_studio_status() -> dict[str, str]:
    url = f"{settings.lm_studio_endpoint.rstrip('/')}/v1/models"
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=settings.lm_studio_timeout_seconds) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return {"status": "MODEL_UNAVAILABLE"}

    models = payload.get("data", [])
    if not settings.model_name:
        return {"status": "READY"} if models else {"status": "MODEL_UNAVAILABLE"}

    available = {model.get("id") for model in models}
    return {
        "status": "READY"
        if settings.model_name in available
        else "MODEL_UNAVAILABLE"
    }


def run_preflight() -> dict[str, object]:
    project_root = Path(__file__).resolve().parent
    syntax_errors = check_python_syntax(project_root.rglob("*.py"))
    return {
        "status": "READY" if not syntax_errors else "MODEL_UNAVAILABLE",
        "syntax_errors": syntax_errors,
        "model": lm_studio_status(),
    }
