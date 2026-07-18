from pathlib import Path
import tempfile
import unittest

from guarded_harness.models import Action, ActionName
from guarded_harness.tools import WorkspaceTools


class WorkspaceToolsTests(unittest.TestCase):
    def test_write_then_read_inside_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            tools = WorkspaceTools(workspace)

            written = tools.execute(Action(ActionName.WRITE_FILE, {"path": "notes/todo.txt", "content": "hello"}))
            read = tools.execute(Action(ActionName.READ_FILE, {"path": "notes/todo.txt"}))

        self.assertTrue(written.success)
        self.assertTrue(read.success)
        self.assertEqual(read.output, "hello")

    def test_rejects_path_escape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tools = WorkspaceTools(Path(directory))

            result = tools.execute(Action(ActionName.READ_FILE, {"path": "../secret.txt"}))

        self.assertFalse(result.success)
        self.assertIn("escapes workspace", result.error)

    def test_run_command_returns_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            tools = WorkspaceTools(Path(directory))

            result = tools.execute(Action(ActionName.RUN_COMMAND, {"command": "printf ok"}))

        self.assertTrue(result.success)
        self.assertEqual(result.output, "ok")
        self.assertEqual(result.metadata["returncode"], 0)


if __name__ == "__main__":
    unittest.main()
