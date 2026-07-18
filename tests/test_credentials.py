import unittest

from guarded_harness.credentials import CredentialManager, MemoryCredentialBackend, env_name


class CredentialTests(unittest.TestCase):
    def test_memory_credential_backend_status_set_clear(self) -> None:
        backend = MemoryCredentialBackend()
        manager = CredentialManager(backend)

        self.assertEqual(manager.status("openai-compatible"), "missing")
        message = manager.set_secret("openai-compatible", "sk-test")

        self.assertNotIn("sk-test", message)
        self.assertEqual(manager.status("openai-compatible"), "configured")
        self.assertEqual(manager.get_secret("openai-compatible"), "sk-test")

        clear = manager.clear_secret("openai-compatible")
        self.assertNotIn("sk-test", clear)
        self.assertEqual(manager.status("openai-compatible"), "missing")

    def test_env_name_normalizes_provider(self) -> None:
        self.assertEqual(env_name("openai-compatible"), "GCH_OPENAI_COMPATIBLE_API_KEY")


if __name__ == "__main__":
    unittest.main()
