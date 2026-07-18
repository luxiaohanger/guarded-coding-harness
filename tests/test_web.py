import unittest

from guarded_harness.web import PAGE


class WebTests(unittest.TestCase):
    def test_page_contains_form(self) -> None:
        rendered = PAGE.replace("__RESULT__", "")

        self.assertIn("<form", rendered)
        self.assertIn("Guarded Coding Harness", rendered)
        self.assertIn("textarea", rendered)


if __name__ == "__main__":
    unittest.main()
