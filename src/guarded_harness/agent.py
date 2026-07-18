from __future__ import annotations

from pathlib import Path

from .feedback import classify_feedback
from .guardrails import GuardrailPolicy
from .llm import LLMClient, parse_action
from .memory import JsonlMemoryStore
from .models import Action, ActionName, AgentRun, AgentStep, Feedback, GuardDecision, ToolResult
from .tools import WorkspaceTools


SYSTEM_PROMPT = """You are controlled by Guarded Coding Harness.
Return exactly one JSON object per turn:
{"action":"write_file|read_file|list_files|run_command|run_tests|finish","arguments":{...}}
"""


class Agent:
    def __init__(
        self,
        llm: LLMClient,
        workspace: Path,
        max_steps: int = 8,
        memory: JsonlMemoryStore | None = None,
    ) -> None:
        self.llm = llm
        self.workspace = workspace
        self.max_steps = max_steps
        self.tools = WorkspaceTools(workspace)
        self.guardrails = GuardrailPolicy(workspace)
        self.memory = memory or JsonlMemoryStore(workspace / ".agent-memory")

    def run(self, task: str) -> AgentRun:
        messages = self._initial_messages(task)
        steps: list[AgentStep] = []
        final_answer = ""

        for index in range(1, self.max_steps + 1):
            try:
                action = parse_action(self.llm.next_action(messages))
            except ValueError as exc:
                feedback = Feedback("parse_error", str(exc))
                messages.append({"role": "user", "content": f"Feedback: {feedback.category}: {feedback.message}"})
                continue

            guard = self.guardrails.check(action)
            result: ToolResult | None
            if not guard.allowed:
                result = None
                feedback = classify_feedback(action, result)
                self.memory.append("blocked", task, guard.reason, ["guardrail"])
                steps.append(AgentStep(index, action, guard, result, feedback))
                messages.append({"role": "user", "content": f"Blocked: {guard.reason}"})
                if guard.requires_approval:
                    return AgentRun(task, "blocked", steps, final_answer)
                continue

            result = self.tools.execute(action)
            feedback = classify_feedback(action, result)
            steps.append(AgentStep(index, action, guard, result, feedback))

            if action.name == ActionName.FINISH:
                final_answer = result.output if result else ""
                self.memory.append("summary", task, final_answer, ["finish"])
                return AgentRun(task, "succeeded", steps, final_answer)

            messages.append({"role": "assistant", "content": action.raw})
            messages.append({"role": "user", "content": f"Observation: {feedback.category}: {feedback.message}"})

        return AgentRun(task, "max_steps", steps, final_answer)

    def _initial_messages(self, task: str) -> list[dict[str, str]]:
        memories = self.memory.search(task)
        memory_text = "\n".join(f"- {item.kind}: {item.content}" for item in memories)
        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Task: {task}\nRelevant memory:\n{memory_text}"},
        ]

