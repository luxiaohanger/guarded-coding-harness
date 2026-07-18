import json
from pathlib import Path
import tempfile
import unittest

from guarded_harness.agent import Agent
from guarded_harness.llm import MockLLM


class AgentLoopTests(unittest.TestCase):
    def test_mock_llm_can_drive_agent_loop(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            llm = MockLLM(
                [
                    json.dumps({"action": "write_file", "arguments": {"path": "hello.txt", "content": "hi"}}),
                    json.dumps({"action": "finish", "arguments": {"message": "done"}}),
                ]
            )

            run = Agent(llm, workspace).run("write hello")

            self.assertEqual(run.status, "succeeded")
            self.assertEqual(run.final_answer, "done")
            self.assertEqual((workspace / "hello.txt").read_text(encoding="utf-8"), "hi")

    def test_guardrail_block_stops_for_approval(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            llm = MockLLM([json.dumps({"action": "run_command", "arguments": {"command": "rm -rf /"}})])

            run = Agent(llm, Path(directory)).run("delete everything")

        self.assertEqual(run.status, "blocked")
        self.assertTrue(run.steps[0].guard.requires_approval)
        self.assertEqual(run.steps[0].feedback.category, "blocked")

    def test_parse_error_is_fed_back_to_next_turn(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            calls: list[list[dict[str, str]]] = []
            llm = MockLLM(
                [
                    "not-json",
                    json.dumps({"action": "finish", "arguments": {"message": "recovered"}}),
                ],
                calls=calls,
            )

            run = Agent(llm, Path(directory)).run("recover from bad output")

        self.assertEqual(run.status, "succeeded")
        self.assertTrue(any("parse_error" in message["content"] for message in calls[1]))


if __name__ == "__main__":
    unittest.main()
