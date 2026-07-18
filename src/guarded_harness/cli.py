from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .credentials import default_manager, prompt_for_secret
from .demo import run_blocked_demo, run_feedback_demo


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gch")
    subparsers = parser.add_subparsers(dest="command", required=True)

    auth = subparsers.add_parser("auth")
    auth_sub = auth.add_subparsers(dest="auth_command", required=True)
    for name in ("set", "status", "clear"):
        item = auth_sub.add_parser(name)
        item.add_argument("--provider", default="openai-compatible")

    demo = subparsers.add_parser("demo")
    demo.add_argument("--workspace", default="examples/demo_workspace")

    args = parser.parse_args(argv)

    if args.command == "auth":
        manager = default_manager()
        if args.auth_command == "set":
            print(manager.set_secret(args.provider, prompt_for_secret()))
        elif args.auth_command == "status":
            print(manager.status(args.provider))
        elif args.auth_command == "clear":
            print(manager.clear_secret(args.provider))
        return 0

    if args.command == "demo":
        workspace = Path(args.workspace)
        workspace.mkdir(parents=True, exist_ok=True)
        blocked = run_blocked_demo(workspace)
        feedback = run_feedback_demo(workspace)
        print(json.dumps({"blocked": asdict(blocked), "feedback": asdict(feedback)}, indent=2, default=str))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())

