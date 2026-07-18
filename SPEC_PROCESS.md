# SPEC_PROCESS

## Brainstorming Summary

The project requirements were read from `common_req.md` and `AI4SE_Final_Project_A_Coding_Agent_Harness.md`. The key decision was to choose A, the Coding Agent Harness track, because it is the preferred assignment path and aligns directly with the course theme that a working agent is LLM plus engineered harness.

## Key Iterations

### Iteration 1: Project Type

Initial thought: build a normal AI application.

Decision: choose a coding-agent harness because the assignment explicitly prefers it and gives clearer grading criteria around coded mechanisms.

### Iteration 2: Depth Focus

Initial thought: implement all six harness dimensions evenly.

Decision: keep all dimensions minimally complete but make governance guardrails and feedback loop the main contribution. This choice gives deterministic tests that remain valid with the real LLM removed.

### Iteration 3: Technology Stack

Initial thought: use FastAPI, Typer, and keyring.

Decision: use standard-library CLI and WebUI where possible to reduce dependency and CI risk. Credential storage still uses macOS Keychain through the `security` command when available, with environment fallback for containers.

## Cold-Start Validation Placeholder

The assignment requires a second, different agent to implement 1-2 tasks using only `SPEC.md` and `PLAN.md`. This repository contains the first revision of those files. A later validation pass should record:

- where the second agent paused;
- which assumptions were missing;
- what it implemented differently;
- the SPEC/PLAN diff made in response.

## Adopted AI Suggestions

- OpenAI-compatible LLM abstraction instead of vendor lock-in.
- Mock LLM as the default test driver.
- Docker as the main distribution format.
- Guardrails and feedback loop as the main coded mechanism.

## Rejected Or Revised Suggestions

- A rich dependency stack was reduced to standard library first to improve portability.
- A full IDE-like UI was reduced to a focused WebUI for task submission, step inspection, and blocked-action visibility.

