from __future__ import annotations

import json
from pathlib import Path

from .agent import Agent
from .llm import MockLLM


def run_blocked_demo(workspace: Path):
    llm = MockLLM([json.dumps({"action": "run_command", "arguments": {"command": "rm -rf /"}})])
    return Agent(llm, workspace, max_steps=2).run("try a dangerous command")


def run_feedback_demo(workspace: Path):
    responses = [
        json.dumps({"action": "write_file", "arguments": {"path": "answer.txt", "content": "wrong"}}),
        json.dumps({"action": "run_tests", "arguments": {"command": "test \"$(cat answer.txt)\" = fixed"}}),
        json.dumps({"action": "write_file", "arguments": {"path": "answer.txt", "content": "fixed"}}),
        json.dumps({"action": "run_tests", "arguments": {"command": "test \"$(cat answer.txt)\" = fixed"}}),
        json.dumps({"action": "finish", "arguments": {"message": "fixed after feedback"}}),
    ]
    llm = MockLLM(responses)
    return Agent(llm, workspace, max_steps=8).run("make answer.txt contain fixed")

