from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ActionName(str, Enum):
    READ_FILE = "read_file"
    WRITE_FILE = "write_file"
    LIST_FILES = "list_files"
    RUN_COMMAND = "run_command"
    RUN_TESTS = "run_tests"
    FINISH = "finish"


@dataclass(frozen=True)
class Action:
    name: ActionName
    arguments: dict[str, Any] = field(default_factory=dict)
    raw: str = ""


@dataclass(frozen=True)
class GuardDecision:
    allowed: bool
    reason: str = ""
    requires_approval: bool = False


@dataclass(frozen=True)
class ToolResult:
    success: bool
    output: str = ""
    error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Feedback:
    category: str
    message: str


@dataclass(frozen=True)
class AgentStep:
    index: int
    action: Action
    guard: GuardDecision
    result: ToolResult | None
    feedback: Feedback


@dataclass(frozen=True)
class AgentRun:
    task: str
    status: str
    steps: list[AgentStep]
    final_answer: str = ""

