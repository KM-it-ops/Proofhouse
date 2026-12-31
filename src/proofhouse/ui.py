"""`proofhouse ui`: the same make as the chat tools, on a local page.

People who use no AI app still get the interview, the say-back, and the confirm
step. The page talks only to this machine. A request from another site is
refused. Nothing is made until the person has seen the say-back and said it is
right.
"""
from __future__ import annotations

import argparse
import json
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from . import demo_make, live
from .mcp_server import ToolError, Tools

PAGE = Path(__file__).with_name("ui.html")
MAX_BODY = 1_000_000


class Ui:
    """One local page, one token, and the same tools the chat uses."""

    def __init__(self, tools: Tools, token: str, demo: bool = False) -> None:
        self.tools = tools
        self.token = token
        self.demo = demo

    def page(self) -> bytes:
        html = PAGE.read_text(encoding="utf-8")
        boot = json.dumps({"token": self.token, "demo": self.demo,
                           "request": demo_make.recording()["request"] if self.demo else "",
                           "kind": demo_make.recording()["kind"] if self.demo else "prompt",
                           "madeFor": demo_make.recording()["for"] if self.demo else ""})
        return html.replace("/*BOOT*/null", boot).encode("utf-8")


def _say_back_from_brief(prompt: str) -> str:
    """The demo page has no model, so the say-back repeats what this interview already recorded."""
    start = prompt.find("REQUEST:")
    if start < 0:
        return "- I read what you asked for."
    lines: list[str] = []
    request_next = False
    for line in prompt[start:].splitlines():
        text = line.strip()
        if text.startswith("HOW ") or text.startswith("WHAT IS KNOWN") or text.startswith("THE TOOLS"):
            break
        if text == "REQUEST:":
            request_next = True
            continue
        if not text or text.endswith(":"):
            continue
        if request_next:
            lines.append(f"- What it is: {text}")
            request_next = False
            continue
        if text.startswith("MADE FOR:"):
            lines.append("- Made for: " + text.split(":", 1)[1].strip())
            continue
        if text.startswith("- ") and text.endswith("?") and ": " not in text:
            lines.append(f"- Left to Proofhouse: {text[2:]}")
            continue
        cleaned = text.replace("?: ", ": ")
        lines.append(cleaned if cleaned.startswith("- ") else f"- {cleaned}")
    return "\n".join(lines) or "- I read what you asked for."


class PageReplay:
    """Recorded writing and judging, with a fresh recording for each make and a say-back that follows the answers."""

    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data
        self.recorded = demo_make.Recorded(data)

    def __call__(self, request: live.Request) -> live.Response:
        text = " ".join(str(m.get("content", "")) for m in json.loads(request.body_bytes)["messages"])
        if text.startswith("You are an expert prompt engineer. You generate"):
            self.recorded = demo_make.Recorded(self.data)
        if text.startswith("You are about to write a"):
            content = _say_back_from_brief(text)
            return live.Response(200, {"choices": [{"message": {"content": content}}],
                                       "usage": {"prompt_tokens": 0, "completion_tokens": 0}})
        return self.recorded(request)


def _loopback(host: str) -> bool:
    name = host.split("%", 1)[0].strip("[]").lower()
    return name in {"127.0.0.1", "localhost", "::1"}


def handler_for(ui: Ui) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        server_version = "ProofhouseUI"

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _deny(self, code: int, text: str) -> None:
            body = json.dumps({"error": text}).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _local(self) -> bool:
            host = self.headers.get("Host", "")
            hostname = host.rsplit(":", 1)[0] if host.count(":") == 1 else host
            if host.startswith("["):
                hostname = host[1:host.find("]")] if "]" in host else host
            if not _loopback(hostname):
                self._deny(403, "This page only answers on this machine.")
                return False
            origin = self.headers.get("Origin")
            if origin:
                parts = urlsplit(origin)
                if parts.scheme != "http" or not _loopback(parts.hostname or ""):
                    self._deny(403, "This page refuses requests from another site.")
                    return False
            return True

        def _token_ok(self) -> bool:
            sent = self.headers.get("X-Proofhouse-Token", "")
            if secrets.compare_digest(sent, ui.token):
                return True
            self._deny(401, "This page needs its own token. Reload the page Proofhouse opened.")
            return False

        def do_GET(self) -> None:  # noqa: N802
            if not self._local():
                return
            path = urlsplit(self.path)
            if path.path == "/favicon.ico":
                self.send_response(204)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                return
            if path.path in ("/", "/index.html"):
                body = ui.page()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
                return
            if path.path == "/api/list":
                if not self._token_ok():
                    return
                self._json(200, ui.tools.make_list({}))
                return
            if path.path == "/api/status":
                if not self._token_ok():
                    return
                make = (parse_qs(path.query).get("make") or [""])[0]
                self._call("make_status", {"make": make})
                return
            self._deny(404, "No such page.")

        def do_POST(self) -> None:  # noqa: N802
            if not self._local() or not self._token_ok():
                return
            if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                self._deny(415, "Send JSON.")
                return
            length = int(self.headers.get("Content-Length") or "0")
            if length > MAX_BODY:
                self._deny(413, "That request is too large.")
                return
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw.decode("utf-8") or "{}")
            except ValueError:
                self._deny(400, "That request was not JSON.")
                return
            if not isinstance(payload, dict):
                self._deny(400, "That request was not a JSON object.")
                return
            route = urlsplit(self.path).path
            names = {"/api/start": "make_start", "/api/answer": "make_answer", "/api/confirm": "make_confirm"}
            if route not in names:
                self._deny(404, "No such page.")
                return
            self._call(names[route], payload)

        def _call(self, name: str, args: dict[str, Any]) -> None:
            try:
                result = getattr(ui.tools, name)(args)
            except ToolError as exc:
                self._json(400, {"error": str(exc), "stage": "error"})
                return
            self._json(200, result)

        def _json(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    return Handler


def serve(tools: Tools, host: str = "127.0.0.1", port: int = 8765, demo: bool = False,
          open_browser: bool = True) -> ThreadingHTTPServer:
    if not _loopback(host):
        raise ToolError("proofhouse ui listens only on this machine (127.0.0.1).")
    ui = Ui(tools, secrets.token_urlsafe(24), demo=demo)
    server = ThreadingHTTPServer((host, port), handler_for(ui))
    server.ui = ui  # type: ignore[attr-defined]
    if open_browser:
        threading.Timer(0.2, lambda: webbrowser.open(f"http://{host}:{server.server_address[1]}/")).start()
    return server


def _cmd_ui(args: argparse.Namespace) -> int:
    base = Path(args.dir).resolve() if args.dir else Path.cwd()
    base.mkdir(parents=True, exist_ok=True)
    if args.demo:
        tools = Tools(base=base, transport=PageReplay(demo_make.recording()), wait=60.0)
    else:
        tools = Tools(base=base, agent=args.agent)
    try:
        server = serve(tools, host=args.host, port=args.port, demo=args.demo, open_browser=not args.no_browser)
    except ToolError as exc:
        print(f"ui: {exc}")
        return 2
    except OSError as exc:
        print(f"ui: could not start the page: {exc}")
        return 2
    where = f"http://{args.host}:{server.server_address[1]}/"
    print(f"Proofhouse is at {where}")
    if args.demo:
        print("This page is a replay. Recorded replies stand in for the model, so it needs no key and spends nothing.")
    print("Leave this window open. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


def add_ui_command(subparsers: argparse._SubParsersAction) -> None:
    p = subparsers.add_parser(
        "ui",
        help="Open a local page that runs the same make as the chat tools: questions, say-back, then the result.")
    p.add_argument("--port", type=int, default=8765, help="Port on this machine (default 8765).")
    p.add_argument("--host", default="127.0.0.1", help="Listen address. Only this machine is allowed.")
    p.add_argument("--dir", default=None, help="Folder for the makes (default: the current folder).")
    p.add_argument("--agent", default=None, help="Logged-in agent that writes when no provider is named.")
    p.add_argument("--demo", action="store_true",
                   help="No key and no model. The say-back follows the answers; recorded replies write and judge.")
    p.add_argument("--no-browser", action="store_true", help="Do not open a browser.")
    p.set_defaults(func=_cmd_ui)
