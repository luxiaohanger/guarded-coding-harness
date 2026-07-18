from pathlib import Path
import tempfile
import unittest

from guarded_harness.memory import JsonlMemoryStore


class MemoryStoreTests(unittest.TestCase):
    def test_memory_appends_and_searches_by_keyword(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = JsonlMemoryStore(Path(directory))

            store.append("failure", "fix tests", "unittest failed because answer was wrong", ["tests"])
            store.append("summary", "write docs", "updated readme", ["docs"])

            results = store.search("unittest answer")

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].kind, "failure")


if __name__ == "__main__":
    unittest.main()
