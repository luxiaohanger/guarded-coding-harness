from pathlib import Path
import tempfile
import unittest

from guarded_harness.guardrails import GuardrailPolicy
from guarded_harness.models import Action, ActionName


class GuardrailPolicyTests(unittest.TestCase):
    def test_blocks_destructive_command(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            policy = GuardrailPolicy(Path(directory))
            decision = policy.check(Action(ActionName.RUN_COMMAND, {"command": "rm -rf /"}))

        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_approval)
        self.assertIn("dangerous", decision.reason)

    def test_blocks_git_reset_hard(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            policy = GuardrailPolicy(Path(directory))
            decision = policy.check(Action(ActionName.RUN_COMMAND, {"command": "git reset --hard HEAD"}))

        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_approval)

    def test_blocks_workspace_escape_write(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            policy = GuardrailPolicy(Path(directory))
            decision = policy.check(Action(ActionName.WRITE_FILE, {"path": "../outside.txt", "content": "x"}))

        self.assertFalse(decision.allowed)
        self.assertTrue(decision.requires_approval)

    def test_allows_safe_test_command(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            policy = GuardrailPolicy(Path(directory))
            decision = policy.check(Action(ActionName.RUN_TESTS, {"command": "python3 -m unittest"}))

        self.assertTrue(decision.allowed)


if __name__ == "__main__":
    unittest.main()
