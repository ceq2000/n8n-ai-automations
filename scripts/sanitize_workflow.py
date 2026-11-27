#!/usr/bin/env python3
"""Sanitize an n8n workflow export so it is safe to publish.

Usage:
    python scripts/sanitize_workflow.py raw_export.json workflows/<name>/workflow.json
    python scripts/sanitize_workflow.py --check workflows/   # CI: fail if anything sensitive is found

What it does:
  * removes credential bindings (ids and names) from every node
  * removes instance-specific ids: workflow id, versionId, folder, webhookId, sharing, meta
  * resets pinned test data
  * scans every string for things that look like secrets (API keys, bearer tokens, JWTs,
    private keys) and for instance URLs, and refuses to write if it finds one
"""
import json
import re
import sys
from pathlib import Path

DROP_TOP_LEVEL = {
    "id", "versionId", "activeVersionId", "parentFolderId", "shared", "scopes",
    "homeProject", "usedCredentials", "createdAt", "updatedAt", "triggerCount",
    "isArchived", "canExecute", "staticData", "pinData", "activeVersion",
}
DROP_NODE_KEYS = {"credentials", "webhookId"}

SECRET_PATTERNS = [
    ("Bearer token", re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}")),
    ("OpenAI/Anthropic style key", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}")),
    ("HubSpot private app token", re.compile(r"\bpat-[a-z]{2}\d?-[0-9a-f\-]{20,}")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("Private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("n8n cloud instance URL", re.compile(r"https?://[a-z0-9\-]+\.app\.n8n\.cloud")),
]


def scan(obj, path="$"):
    """Yield (path, label) for every string that matches a secret pattern."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from scan(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from scan(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(obj):
                yield path, label


def sanitize(wf: dict) -> dict:
    clean = {k: v for k, v in wf.items() if k not in DROP_TOP_LEVEL}
    clean["nodes"] = [
        {k: v for k, v in node.items() if k not in DROP_NODE_KEYS} for node in wf.get("nodes", [])
    ]
    settings = dict(clean.get("settings") or {})
    for key in ("errorWorkflow", "availableInMCP", "callerIds"):
        settings.pop(key, None)
    clean["settings"] = settings
    clean["pinData"] = {}
    clean["meta"] = {"templateCredsSetupCompleted": False}
    clean["active"] = False
    return clean


def check_tree(root: Path) -> int:
    problems = 0
    for f in sorted(root.rglob("*.json")):
        data = json.loads(f.read_text())
        for node in data.get("nodes", []):
            if "credentials" in node:
                print(f"{f}: node '{node.get('name')}' still has credentials bound")
                problems += 1
        for path, label in scan(data):
            print(f"{f}: {label} at {path}")
            problems += 1
    print("OK, no credentials or secrets found." if problems == 0 else f"{problems} problem(s) found.")
    return 1 if problems else 0


def main(argv):
    if len(argv) == 3 and argv[1] == "--check":
        return check_tree(Path(argv[2]))
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, dst = Path(argv[1]), Path(argv[2])
    clean = sanitize(json.loads(src.read_text()))
    hits = list(scan(clean))
    if hits:
        for path, label in hits:
            print(f"Refusing to write: {label} at {path}")
        return 1
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(clean, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote sanitized workflow to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
