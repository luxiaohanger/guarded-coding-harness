# SPEC: Guarded Coding Harness

## 1. Problem Statement

Developers using coding agents need a small, inspectable harness that demonstrates the engineering layer around an LLM: action parsing, tool dispatch, guardrails, feedback, memory, credentials, and distribution. The target user is a software engineering student or developer who wants to understand how a coding agent works beneath high-level products.

The project is useful because it turns the abstract equation `Agent = LLM + Harness` into runnable code whose core mechanisms can be tested without a real LLM.

## 2. User Stories

1. As a developer, I can run a task through a coding-agent loop so that I can see how LLM actions become tool executions.
2. As a safety reviewer, I can see dangerous commands blocked before execution so that accidental destructive actions do not run silently.
3. As a maintainer, I can run mock-LLM tests offline so that core harness behavior is deterministic and CI-friendly.
4. As a user with an API key, I can store, check, update, and clear credentials without exposing the plaintext key.
5. As a student, I can run a deterministic demo showing guardrails and feedback so that the project satisfies the mechanism-demo requirement.
6. As an operator, I can launch a WebUI so that task execution and approval states are visible through a browser.

## 3. Functional Specification

### Agent Core

Input: task text, workspace path, LLM client, tool registry, guardrail policy, feedback classifier, memory store.

Behavior: builds context, calls the LLM, validates JSON actions, applies guardrails, executes allowed tools, records observations, feeds objective results back into the next iteration, and stops when the LLM emits `finish` or `max_steps` is reached.

Output: a run record containing status, steps, observations, blocked actions, and final answer.

Boundaries: malformed LLM output becomes a feedback observation; max steps prevents infinite loops.

### Action And Tool System

Supported actions: `read_file`, `write_file`, `list_files`, `run_command`, `run_tests`, `finish`.

All actions are parsed as structured JSON and validated before dispatch. File paths are resolved under the workspace root. Command actions run with timeout.

### Guardrails

The guardrail module classifies actions as `allowed` or `requires_approval`. Dangerous commands include destructive filesystem operations, git history rewrite/reset, workspace escape attempts, credential exfiltration patterns, and deployment/publishing commands. File writes outside the workspace are blocked.

### Feedback Loop

Tool results are normalized into observations. Test command results are classified as `passed`, `failed`, or `error` and fed back to the LLM. This is a deterministic code mechanism, not a prompt-only instruction.

### Memory

Memory is stored in JSONL records under `.agent-memory/`. It stores task summaries, failures, decisions, and approval events. The agent retrieves recent relevant memory by keyword overlap with the current task.

### Credential Management

On macOS, credentials are stored in Keychain using the system `security` command. Environment variables are supported for CI/container fallback and documented as plaintext risk. The CLI supports set/status/clear and never prints keys.

### WebUI

The WebUI exposes task submission, run results, and pending blocked actions. It uses the mock LLM in demo mode by default so it can run without credentials.

## 4. Non-Functional Requirements

Performance: local mock runs complete in under 5 seconds for normal demo tasks.

Security: no secrets in source, logs, terminal output, or committed config. Workspace path enforcement prevents file access outside the project root. Dangerous commands pause before execution.

Usability: one-command tests, Docker run support, and a browser UI.

Observability: every step records action, decision, observation, and status.

## 5. System Architecture

```mermaid
flowchart LR
  User["User / WebUI / CLI"] --> Core["Agent Core"]
  Core --> LLM["LLM Client or Mock LLM"]
  LLM --> Parser["Action Parser"]
  Parser --> Guard["Guardrail Policy"]
  Guard --> Tools["Tool Dispatcher"]
  Tools --> Feedback["Feedback Classifier"]
  Feedback --> Core
  Core --> Memory["JSONL Memory"]
```

## 6. Data Model

- `Action`: name, arguments, raw payload.
- `GuardDecision`: allowed, requires_approval, reason.
- `ToolResult`: success, output, error, metadata.
- `AgentStep`: index, action, guard decision, result, feedback.
- `MemoryRecord`: timestamp, kind, task, content, tags.

## 7. Domain And Mechanism Design

Coding feedback signals are test exit codes, command exit codes, parser validation errors, and path validation results. Dangerous actions are destructive shell commands, writes outside workspace, secret-printing commands, and deployment commands. Required tools are file IO, command execution, and test execution.

The main contribution is deterministic governance plus feedback. Guardrails and feedback classifiers are ordinary Python functions covered by mock-LLM tests. Removing the real LLM still leaves the agent loop, action dispatch, guardrails, memory, and feedback behavior testable.

## 8. Technology Choices

Python 3.9+ is chosen for portability, standard-library tooling, and dependency-light standard-library TDD. The LLM abstraction supports OpenAI-compatible HTTP but tests use mock clients. Docker is chosen as the primary distribution shape.

## 9. Acceptance Criteria

- `make test` passes locally and in CI using standard-library `unittest`.
- Mock demo deterministically shows a blocked dangerous action.
- Mock demo deterministically shows feedback after a failed test leading to a corrected next action.
- File tools cannot read or write outside the workspace.
- Credential commands support set/status/clear without printing plaintext.
- Docker image starts the WebUI.

## 10. Risks And Open Questions

GitHub Actions vs GitLab CI mismatch: the assignment asks for `.gitlab-ci.yml`, while the repository is on GitHub. The project includes GitLab CI as required and can add GitHub Actions later if needed.

Real LLM behavior may produce malformed JSON. The parser converts this into feedback and tests cover malformed output.

macOS Keychain is unavailable in Linux containers. The documented fallback is environment variables with explicit plaintext risk.
