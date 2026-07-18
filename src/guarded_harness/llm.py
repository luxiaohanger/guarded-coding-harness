from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from .models import Action, ActionName


class LLMClient(Protocol):
    def next_action(self, messages: list[dict[str, str]]) -> str:
        """Return a JSON action string."""


def parse_action(payload: str) -> Action:
    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise ValueError(f"LLM output was not valid JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("LLM output must be a JSON object")
    if "action" not in data:
        raise ValueError("LLM output must contain an action field")

    try:
        name = ActionName(data["action"])
    except ValueError as exc:
        raise ValueError(f"Unsupported action: {data.get('action')}") from exc

    arguments = data.get("arguments", {})
    if not isinstance(arguments, dict):
        raise ValueError("arguments must be a JSON object")

    return Action(name=name, arguments=arguments, raw=payload)


@dataclass
class MockLLM:
    responses: list[str]
    calls: list[list[dict[str, str]]] | None = None

    def next_action(self, messages: list[dict[str, str]]) -> str:
        if self.calls is not None:
            self.calls.append([dict(message) for message in messages])
        if not self.responses:
            return json.dumps({"action": "finish", "arguments": {"message": "No more mock responses."}})
        return self.responses.pop(0)


class OpenAICompatibleLLM:
    def __init__(self, api_key: str, base_url: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key
        self.base_url = base_url or os.getenv(
            "GCH_OPENAI_COMPATIBLE_BASE_URL",
            "https://api.openai.com/v1/chat/completions",
        )
        self.model = model or os.getenv("GCH_OPENAI_COMPATIBLE_MODEL", "gpt-4.1-mini")

    def next_action(self, messages: list[dict[str, str]]) -> str:
        body = json.dumps({"model": self.model, "messages": messages, "temperature": 0}).encode("utf-8")
        request = urllib.request.Request(
            self.base_url,
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]

