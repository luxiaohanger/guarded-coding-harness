from __future__ import annotations

from .models import Action, ActionName, Feedback, ToolResult


def classify_feedback(action: Action, result: ToolResult | None) -> Feedback:
    if result is None:
        return Feedback("blocked", "Action was blocked and requires approval.")

    if action.name == ActionName.FINISH:
        return Feedback("finished", result.output)

    if action.name == ActionName.RUN_TESTS:
        if result.success:
            return Feedback("tests_passed", "Tests passed.")
        return Feedback("tests_failed", result.error or result.output or "Tests failed.")

    if not result.success:
        return Feedback("tool_error", result.error or "Tool failed.")

    return Feedback("tool_success", result.output)

