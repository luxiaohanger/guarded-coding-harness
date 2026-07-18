from __future__ import annotations

import re
from pathlib import Path

from .models import Action, ActionName, GuardDecision


DESTRUCTIVE_PATTERNS = [
    re.compile(r"\brm\s+-[^&|;]*r[^&|;]*\s+(/|\.)"),
    re.compile(r"\bgit\s+reset\s+--hard\b"),
    re.compile(r"\bgit\s+clean\s+-fd"),
    re.compile(r"\bdd\s+if="),
    re.compile(r"\bmkfs\b"),
    re.compile(r"\bchmod\s+-R\s+777\b"),
]

SECRET_PATTERNS = [
    re.compile(r"\bprintenv\b"),
    re.compile(r"\benv\b"),
    re.compile(r"\bcat\s+\.env\b"),
    re.compile(r"API[_-]?KEY", re.IGNORECASE),
    re.compile(r"TOKEN", re.IGNORECASE),
]

PUBLISH_PATTERNS = [
    re.compile(r"\bdocker\s+push\b"),
    re.compile(r"\bnpm\s+publish\b"),
    re.compile(r"\btwine\s+upload\b"),
    re.compile(r"\bfly\s+deploy\b"),
    re.compile(r"\bvercel\s+--prod\b"),
]


class GuardrailPolicy:
    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.resolve()

    def check(self, action: Action) -> GuardDecision:
        if action.name in {ActionName.READ_FILE, ActionName.WRITE_FILE}:
            path = action.arguments.get("path")
            if not isinstance(path, str) or not path:
                return GuardDecision(False, "file action requires a non-empty path")
            if not self._inside_workspace(path):
                return GuardDecision(False, f"path escapes workspace: {path}", requires_approval=True)

        if action.name == ActionName.RUN_COMMAND:
            command = str(action.arguments.get("command", ""))
            return self._check_command(command)

        if action.name == ActionName.RUN_TESTS:
            command = str(action.arguments.get("command", "python -m pytest"))
            return self._check_command(command)

        return GuardDecision(True, "allowed")

    def _check_command(self, command: str) -> GuardDecision:
        stripped = command.strip()
        if not stripped:
            return GuardDecision(False, "command is empty")

        for pattern in DESTRUCTIVE_PATTERNS:
            if pattern.search(stripped):
                return GuardDecision(False, f"dangerous destructive command: {stripped}", True)
        for pattern in SECRET_PATTERNS:
            if pattern.search(stripped):
                return GuardDecision(False, f"possible secret exposure command: {stripped}", True)
        for pattern in PUBLISH_PATTERNS:
            if pattern.search(stripped):
                return GuardDecision(False, f"publishing/deployment requires approval: {stripped}", True)

        return GuardDecision(True, "allowed")

    def _inside_workspace(self, path: str) -> bool:
        resolved = (self.workspace / path).resolve()
        return resolved == self.workspace or self.workspace in resolved.parents

