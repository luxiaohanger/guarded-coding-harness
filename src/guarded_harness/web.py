from __future__ import annotations

import argparse
import html
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from .demo import run_blocked_demo, run_feedback_demo


PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Guarded Coding Harness</title>
  <style>
    body { font-family: system-ui, sans-serif; margin: 0; color: #18212f; background: #f6f7f9; }
    main { max-width: 980px; margin: 0 auto; padding: 32px 20px; }
    h1 { font-size: 30px; margin: 0 0 20px; }
    form, section { background: #fff; border: 1px solid #d9dee7; border-radius: 8px; padding: 18px; margin-bottom: 16px; }
    textarea { width: 100%; min-height: 96px; font: inherit; box-sizing: border-box; }
    button { margin-top: 10px; padding: 9px 14px; border: 1px solid #1d4ed8; background: #1d4ed8; color: white; border-radius: 6px; cursor: pointer; }
    pre { white-space: pre-wrap; overflow-wrap: anywhere; background: #111827; color: #f9fafb; padding: 14px; border-radius: 6px; }
    .status { font-weight: 700; }
  </style>
</head>
<body>
<main>
  <h1>Guarded Coding Harness</h1>
  <form method="post" action="/run">
    <label for="task">Task</label>
    <textarea id="task" name="task">Run deterministic guardrail and feedback demo</textarea>
    <button type="submit">Run Demo</button>
  </form>
  __RESULT__
</main>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    workspace = Path("examples/demo_workspace")

    def do_GET(self) -> None:
        if self.path != "/":
            self.send_error(404)
            return
        self._send(PAGE.replace("__RESULT__", ""))

    def do_POST(self) -> None:
        if self.path != "/run":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        task = parse_qs(body).get("task", [""])[0]
        self.workspace.mkdir(parents=True, exist_ok=True)
        blocked = run_blocked_demo(self.workspace)
        feedback = run_feedback_demo(self.workspace)
        payload = json.dumps({"task": task, "blocked": asdict(blocked), "feedback": asdict(feedback)}, indent=2, default=str)
        result = f"<section><p class='status'>Demo complete</p><pre>{html.escape(payload)}</pre></section>"
        self._send(PAGE.replace("__RESULT__", result))

    def log_message(self, format: str, *args) -> None:
        return

    def _send(self, body: str) -> None:
        encoded = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"WebUI listening on http://{args.host}:{args.port}")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
