# PLAN: Guarded Coding Harness

## Task 1: Repository And Documentation Scaffold

Goal: create project structure, SPEC, PLAN, README, CI, Dockerfile, and Makefile.

Files: `SPEC.md`, `PLAN.md`, `README.md`, `Dockerfile`, `Makefile`, `.gitlab-ci.yml`, `pyproject.toml`.

Verification: files exist and explain credentials, distribution, tests, and architecture.

Status: Complete.

## Task 2: Domain Models And LLM Abstraction

Goal: define structured actions, guard decisions, tool results, steps, and injectable LLM interface.

Files: `src/guarded_harness/models.py`, `src/guarded_harness/llm.py`, `tests/test_agent_loop.py`.

Failing test first: mock LLM action sequence should drive the loop without network.

Verification: `python3 -m unittest tests.test_agent_loop`.

Status: Complete.

## Task 3: Guardrail Policy

Goal: implement deterministic dangerous-action detection.

Files: `src/guarded_harness/guardrails.py`, `tests/test_guardrails.py`.

Failing test first: `rm -rf /`, `git reset --hard`, deployment commands, and workspace escape writes require approval.

Verification: `python3 -m unittest tests.test_guardrails`.

Status: Complete.

## Task 4: Tool Dispatcher

Goal: implement safe file and command tools under workspace boundary.

Files: `src/guarded_harness/tools.py`, `tests/test_tools.py`.

Failing test first: outside-workspace paths fail; normal write/read succeeds.

Verification: `python3 -m unittest tests.test_tools`.

Status: Complete.

## Task 5: Feedback Loop

Goal: classify test and command results and feed observations into the next LLM call.

Files: `src/guarded_harness/feedback.py`, `tests/test_feedback_loop.py`.

Failing test first: first test run fails, second mock action changes after feedback, final status succeeds.

Verification: `python3 -m unittest tests.test_feedback_loop`.

Status: Complete.

## Task 6: Memory Store

Goal: persist and retrieve JSONL memory records.

Files: `src/guarded_harness/memory.py`, `tests/test_memory.py`.

Failing test first: records are appended and retrieved by keyword.

Verification: `python3 -m unittest tests.test_memory`.

Status: Complete.

## Task 7: Credentials CLI

Goal: implement status, set, clear, and environment fallback without printing secrets.

Files: `src/guarded_harness/credentials.py`, `src/guarded_harness/cli.py`, `tests/test_credentials.py`.

Failing test first: injected in-memory backend supports status/set/clear and masks secrets.

Verification: `python3 -m unittest tests.test_credentials`.

Status: Complete.

## Task 8: WebUI And Demo

Goal: add minimal browser UI and deterministic demo route.

Files: `src/guarded_harness/web.py`, `examples/demo_workspace/`, `tests/test_web.py`.

Failing test first: demo HTML route returns task form and run output.

Verification: `python3 -m unittest tests.test_web`; `make demo`; `make web`.

Status: Complete.

## Dependencies And Parallelism

Task 1 precedes all. Tasks 2, 3, and 4 are mostly independent after models exist. Task 5 depends on Tasks 2 and 4. Task 6 can run in parallel with Tasks 3 and 4. Task 7 can run independently. Task 8 depends on the agent loop.
