from __future__ import annotations

import getpass
import os
import platform
import subprocess
from dataclasses import dataclass
from typing import Protocol


class CredentialBackend(Protocol):
    def set(self, provider: str, secret: str) -> None: ...
    def get(self, provider: str) -> str | None: ...
    def clear(self, provider: str) -> None: ...


class MacOSKeychainBackend:
    service = "guarded-coding-harness"

    def set(self, provider: str, secret: str) -> None:
        subprocess.run(
            [
                "security",
                "add-generic-password",
                "-U",
                "-s",
                self.service,
                "-a",
                provider,
                "-w",
                secret,
            ],
            check=True,
            capture_output=True,
            text=True,
        )

    def get(self, provider: str) -> str | None:
        completed = subprocess.run(
            ["security", "find-generic-password", "-s", self.service, "-a", provider, "-w"],
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            return None
        return completed.stdout.strip()

    def clear(self, provider: str) -> None:
        subprocess.run(
            ["security", "delete-generic-password", "-s", self.service, "-a", provider],
            capture_output=True,
            text=True,
        )


class EnvBackend:
    def set(self, provider: str, secret: str) -> None:
        raise RuntimeError("environment variables are read-only from this CLI; set them outside the process")

    def get(self, provider: str) -> str | None:
        return os.getenv(env_name(provider))

    def clear(self, provider: str) -> None:
        raise RuntimeError("environment variables cannot be cleared for the parent process")


class MemoryCredentialBackend:
    def __init__(self) -> None:
        self.values: dict[str, str] = {}

    def set(self, provider: str, secret: str) -> None:
        self.values[provider] = secret

    def get(self, provider: str) -> str | None:
        return self.values.get(provider)

    def clear(self, provider: str) -> None:
        self.values.pop(provider, None)


@dataclass
class CredentialManager:
    primary: CredentialBackend
    fallback: CredentialBackend | None = None

    def set_secret(self, provider: str, secret: str) -> str:
        self.primary.set(provider, secret)
        return f"stored secret for {provider}"

    def get_secret(self, provider: str) -> str | None:
        return self.primary.get(provider) or (self.fallback.get(provider) if self.fallback else None)

    def status(self, provider: str) -> str:
        return "configured" if self.get_secret(provider) else "missing"

    def clear_secret(self, provider: str) -> str:
        self.primary.clear(provider)
        return f"cleared secret for {provider}"


def env_name(provider: str) -> str:
    normalized = provider.upper().replace("-", "_")
    return f"GCH_{normalized}_API_KEY"


def default_manager() -> CredentialManager:
    if platform.system() == "Darwin":
        return CredentialManager(MacOSKeychainBackend(), EnvBackend())
    return CredentialManager(EnvBackend())


def prompt_for_secret() -> str:
    return getpass.getpass("API key: ")

