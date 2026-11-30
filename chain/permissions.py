"""Inspect the GitHub credential used by gh without ever printing credential material."""
from __future__ import annotations

import json
import re
import subprocess

import config

APP_REQUIRED = {
    "contents": "write",
    "pull_requests": "write",
    "issues": "write",
    "checks": "read",
}
APP_IMPLICIT = {"metadata": "read"}
APP_OPTIONAL = {"commit_statuses": "read", "workflows": "write"}
OAUTH_REQUIRED = {"repo", "workflow"}
LEVEL = {"none": 0, "read": 1, "write": 2, "admin": 3}


def check_app_permissions(granted: dict) -> dict:
    missing, excessive = [], []
    for name, required in APP_REQUIRED.items():
        actual = str(granted.get(name, "none")).lower()
        if LEVEL.get(actual, 0) < LEVEL[required]:
            missing.append(f"{name}:{required}")
    for name, actual in sorted(granted.items()):
        actual = str(actual).lower()
        if name in APP_IMPLICIT and actual == APP_IMPLICIT[name]:
            continue
        required = APP_REQUIRED.get(name) or APP_OPTIONAL.get(name)
        if required is None or LEVEL.get(actual, 0) > LEVEL[required]:
            excessive.append(f"{name}:{actual}")
    return {"type": "GitHub App", "missing": missing, "excessive": excessive,
            "unverifiable": [], "ok": not missing and not excessive}


def check_oauth_scopes(scopes: list[str]) -> dict:
    granted = set(scopes)
    missing = sorted(OAUTH_REQUIRED - granted)
    excessive = sorted(granted - OAUTH_REQUIRED)
    return {"type": "classic token", "missing": missing, "excessive": excessive,
            "unverifiable": [], "ok": not missing and not excessive}


def _response_parts(output: str) -> tuple[dict, dict[str, str]]:
    """Split gh api --include output into response headers and JSON body."""
    match = re.search(r"\r?\n\r?\n", output)
    if not match:
        return {}, {}
    headers = {}
    for line in output[:match.start()].splitlines()[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()
    try:
        body = json.loads(output[match.end():])
    except (ValueError, TypeError):
        body = {}
    return headers, body if isinstance(body, dict) else {}


def run_doctor(slug: str, *, run=subprocess.run, printer=print) -> dict:
    """Check App installation grants or classic-token scopes using the configured gh executable.

    gh obtains credentials from its normal secret store or GH_TOKEN/GITHUB_TOKEN environment. Only
    response metadata is parsed; subprocess output and errors are never displayed or persisted.
    """
    api = config.gh_bin()
    result = None
    commands = [
        [api, "api", "--include", f"repos/{slug}/installation"],
        [api, "api", "--include", "user"],
    ]
    for index, argv in enumerate(commands):
        try:
            proc = run(argv, capture_output=True, text=True, check=False)
        except OSError:
            proc = None
        if proc is None or proc.returncode:
            continue
        headers, body = _response_parts(proc.stdout)
        grants = body.get("permissions")
        if index == 0 and isinstance(grants, dict):
            result = check_app_permissions(grants)
            break
        if index == 1 and "x-oauth-scopes" in headers:
            scopes = [part.strip() for part in headers["x-oauth-scopes"].split(",") if part.strip()]
            if scopes:
                result = check_oauth_scopes(scopes)
            else:
                result = {"type": "fine-grained token or App token", "missing": [], "excessive": [],
                          "unverifiable": ["GitHub does not expose this credential's granted permissions on the user endpoint"],
                          "ok": False}
            break
    if result is None:
        result = {"type": "unknown", "missing": [], "excessive": [],
                  "unverifiable": ["Could not inspect GitHub permissions; check the gh login and repository access"],
                  "ok": False}
    lines = [f"Git permissions for {slug} ({result['type']}):"]
    lines.extend(f"missing: {item}" for item in result["missing"])
    lines.extend(f"excessive: {item}" for item in result["excessive"])
    lines.extend(f"cannot verify: {item}" for item in result["unverifiable"])
    if result["ok"]:
        lines.append("permissions match the minimum required set")
    result["lines"] = lines
    for line in lines:
        printer(line)
    return result
