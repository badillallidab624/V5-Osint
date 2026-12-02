"""Explicit LM Studio reachability and model-availability check."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

from config.settings import settings


def check_lm_studio() -> str:
    """Return READY when the configured model responds to a minimal request."""
    model_name = settings.model_name.strip()
    if not model_name:
        raise RuntimeError("V5_MODEL_NAME must identify a loaded LM Studio model")

    payload = {
        "model": model_name,
        "temperature": 0,
        "messages": [{"role": "user", "content": "Reply only with READY"}],
    }
    request = urllib.request.Request(
        f"{settings.lm_studio_endpoint.rstrip('/')}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(
        request,
        timeout=settings.lm_studio_timeout_seconds,
    ) as response:
        try:
            result = json.loads(response.read().decode("utf-8"))
            answer = result["choices"][0]["message"]["content"]
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("LM Studio returned an invalid chat completion response") from exc

    if not isinstance(answer, str) or answer.strip() != "READY":
        raise RuntimeError("Configured LM Studio model did not return READY")
    return answer.strip()


def main() -> int:
    try:
        check_lm_studio()
    except (RuntimeError, urllib.error.URLError, TimeoutError) as exc:
        print(f"LM Studio preflight failed: {exc}", file=sys.stderr)
        return 1

    print("LM Studio preflight: READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
