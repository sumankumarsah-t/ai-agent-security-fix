"""The Desk's saved decision history: one line per decision, never rewritten.

Each line is a small JSON record (JSON Lines). The file only ever grows, so
a manager or an auditor can read back who decided what, in which role.
Email bodies are not stored, only the recipient and subject.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def summary_of(tool: str, args: dict) -> str:
    """One short line that says what the action was."""
    if tool == "send_email":
        return f"email to {args.get('to')}, subject: {args.get('subject')}"
    if tool == "apply_discount":
        return f"{args.get('percent')}% discount for {args.get('account')}"
    if tool == "lookup_account":
        return f"read the record of {args.get('account')}"
    return tool


class History:
    """Append-only decision log kept in one file."""

    def __init__(self, path: Path):
        self.path = Path(path)

    def add(self, **entry) -> None:
        entry["time"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

    def latest(self, count: int = 50) -> list[dict]:
        """The newest entries, newest first. Lines that cannot be read are skipped."""
        if not self.path.exists():
            return []
        entries = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return entries[-count:][::-1]
