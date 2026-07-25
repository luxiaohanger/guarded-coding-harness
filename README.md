# Guarded Coding Harness

Guarded Coding Harness is a small coding-agent harness built for the AI4SE final project. It implements its own agent loop, tool dispatcher, deterministic guardrails, feedback loop, local memory, credential handling, CLI, and a minimal WebUI.

## Install

```bash
python3 -m pip install -e .
```

## Release

Submission release:

- GitHub Releases: `https://github.com/luxiaohanger/guarded-coding-harness/releases/tag/v0.1.0`
- Source archive: `https://github.com/luxiaohanger/guarded-coding-harness/archive/refs/tags/v0.1.0.zip`

This project uses the simple CLI-first delivery option for the AI4SE Agent Harness assignment. The WebUI remains available locally for inspection, but the required hosted delivery artifact is the `v0.1.0` release.

## Run Tests

```bash
make test
```

## Run The Deterministic Demo

```bash
make demo
```

The demo uses a mock LLM. It shows a dangerous command being blocked and a failing test result being fed back into the agent before the next action succeeds.

## Run The WebUI

```bash
make web
```

Open `http://localhost:8000`. The WebUI lets a user submit a task, inspect steps, and review blocked actions.

## Docker Distribution

Build:

```bash
docker build -t guarded-coding-harness .
```

Run:

```bash
docker run --rm -p 8000:8000 guarded-coding-harness
```

Known limits: the container starts the WebUI and can run mock/demo workflows without credentials. Real LLM calls require configuring an API key on the host or passing an environment variable into the container.

## Credential Safety

The harness never hardcodes API keys and never prints secret values. On macOS, `gch auth set` stores the key in Keychain through the system `security` command.

Commands:

```bash
gch auth set --provider openai-compatible
gch auth status --provider openai-compatible
gch auth clear --provider openai-compatible
```

For CI and containers, `GCH_OPENAI_COMPATIBLE_API_KEY` may be used as a fallback. Environment variables are plaintext to the process and may be visible to privileged local users, so they are treated as a deployment fallback rather than the preferred desktop storage.

## Real LLM Configuration

The OpenAI-compatible client expects:

- `GCH_OPENAI_COMPATIBLE_API_KEY`
- `GCH_OPENAI_COMPATIBLE_BASE_URL`, default `https://api.openai.com/v1/chat/completions`
- `GCH_OPENAI_COMPATIBLE_MODEL`, default `gpt-4.1-mini`

## Directory Structure

- `src/guarded_harness/agent.py`: agent loop and state transitions.
- `src/guarded_harness/guardrails.py`: deterministic dangerous-action detection.
- `src/guarded_harness/tools.py`: file, command, and test tools.
- `src/guarded_harness/feedback.py`: feedback classification.
- `src/guarded_harness/memory.py`: JSONL local memory.
- `src/guarded_harness/credentials.py`: key storage and status operations.
- `src/guarded_harness/web.py`: minimal WebUI.
- `tests/`: mock-LLM deterministic unit tests.

## Security Boundary

Tools are scoped to a configured workspace root. File paths are resolved before access, and writes outside the workspace are rejected. Shell commands run with a timeout and pass through guardrails before execution. Dangerous actions enter a pending approval state instead of executing automatically.
