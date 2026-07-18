import json
from pathlib import Path
import tempfile
import unittest

from guarded_harness.agent import Agent
from guarded_harness.llm import MockLLM


class FeedbackLoopTests(unittest.TestCase):
    def test_failed_tests_are_observed_before_correction(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            calls: list[list[dict[str, str]]] = []
            llm = MockLLM(
                [
                    json.dumps({"action": "write_file", "arguments": {"path": "answer.txt", "content": "wrong"}}),
                    json.dumps({"action": "run_tests", "arguments": {"command": "test \"$(cat answer.txt)\" = fixed"}}),
                    json.dumps({"action": "write_file", "arguments": {"path": "answer.txt", "content": "fixed"}}),
                    json.dumps({"action": "run_tests", "arguments": {"command": "test \"$(cat answer.txt)\" = fixed"}}),
                    json.dumps({"action": "finish", "arguments": {"message": "fixed after feedback"}}),
                ],
                calls=calls,
            )

            run = Agent(llm, Path(directory), max_steps=8).run("make answer fixed")

        self.assertEqual(run.status, "succeeded")
        self.assertEqual(run.final_answer, "fixed after feedback")
        self.assertEqual([step.feedback.category for step in run.steps].count("tests_failed"), 1)
        self.assertEqual([step.feedback.category for step in run.steps].count("tests_passed"), 1)
        self.assertTrue(any("tests_failed" in message["content"] for message in calls[2]))


if __name__ == "__main__":
    unittest.main()
