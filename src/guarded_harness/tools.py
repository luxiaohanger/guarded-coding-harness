from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .models import Action, ActionName, ToolResult


class WorkspaceTools:
    def __init__(self, workspace: Path, timeout_seconds: int = 20) -> None:
        self.workspace = workspace.resolve()
        self.timeout_seconds = timeout_seconds
        self.workspace.mkdir(parents=True, exist_ok=True)

    def execute(self, action: Action) -> ToolResult:
        try:
            if action.name == ActionName.READ_FILE:
                return self.read_file(str(action.arguments["path"]))
            if action.name == ActionName.WRITE_FILE:
                return self.write_file(str(action.arguments["path"]), str(action.arguments.get("content", "")))
            if action.name == ActionName.LIST_FILES:
                return self.list_files(str(action.arguments.get("path", ".")))
            if action.name == ActionName.RUN_COMMAND:
                return self.run_command(str(action.arguments["command"]))
            if action.name == ActionName.RUN_TESTS:
                return self.run_command(str(action.arguments.get("command", "python -m pytest")))
            if action.name == ActionName.FINISH:
                return ToolResult(True, str(action.arguments.get("message", "")))
        except KeyError as exc:
            return ToolResult(False, error=f"missing argument: {exc}")
        except Exception as exc:
            return ToolResult(False, error=str(exc))

        return ToolResult(False, error=f"unsupported tool: {action.name}")

    def read_file(self, path: str) -> ToolResult:
        target = self._resolve(path)
        return ToolResult(True, output=target.read_text(encoding="utf-8"))

    def write_file(self, path: str, content: str) -> ToolResult:
        target = self._resolve(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolResult(True, output=f"wrote {target.relative_to(self.workspace)}")

    def list_files(self, path: str = ".") -> ToolResult:
        target = self._resolve(path)
        if not target.exists():
            return ToolResult(False, error=f"path does not exist: {path}")
        if target.is_file():
            return ToolResult(True, output=str(target.relative_to(self.workspace)))
        names = sorted(str(child.relative_to(self.workspace)) for child in target.iterdir())
        return ToolResult(True, output="\n".join(names))

    def run_command(self, command: str) -> ToolResult:
        completed = subprocess.run(
            command,
            cwd=self.workspace,
            shell=True,
            text=True,
            capture_output=True,
            timeout=self.timeout_seconds,
            env=self._safe_env(),
        )
        output = (completed.stdout + completed.stderr).strip()
        return ToolResult(
            completed.returncode == 0,
            output=output,
            error="" if completed.returncode == 0 else output,
            metadata={"returncode": completed.returncode},
        )

    def _resolve(self, path: str) -> Path:
        target = (self.workspace / path).resolve()
        if target != self.workspace and self.workspace not in target.parents:
            raise ValueError(f"path escapes workspace: {path}")
        return target

    def _safe_env(self) -> dict[str, str]:
        allowed_prefixes = ("PATH", "HOME", "TMPDIR", "PYTHON", "VIRTUAL_ENV")
        return {key: value for key, value in os.environ.items() if key.startswith(allowed_prefixes)}

