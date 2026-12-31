"""`proofhouse ui`: the local page drives the same make as the chat tools."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

from proofhouse import demo_make
from proofhouse.mcp_server import Tools
from proofhouse.ui import PageReplay, serve


def _server(tmp_path: Path):
    tools = Tools(base=tmp_path, transport=PageReplay(demo_make.recording()), wait=60.0)
    server = serve(tools, port=0, demo=True, open_browser=False)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def _call(server, path: str, body: dict | None = None, token: str | None = None, origin: str | None = None):
    url = f"http://127.0.0.1:{server.server_address[1]}{path}"
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="GET" if body is None else "POST")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("X-Proofhouse-Token", token)
    if origin:
        req.add_header("Origin", origin)
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            raw = res.read().decode("utf-8")
            return res.status, json.loads(raw) if raw.startswith("{") else raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        return exc.code, json.loads(raw) if raw.startswith("{") else raw


def test_the_page_walks_the_interview_and_refuses_a_confirm_before_the_say_back(tmp_path):
    server = _server(tmp_path)
    try:
        token = server.ui.token
        status, page = _call(server, "/")
        assert status == 200 and "Proofhouse" in page and token in page

        denied, _ = _call(server, "/api/start", {"request": "x"})
        assert denied == 401

        foreign, _ = _call(server, "/api/list", token=token, origin="https://example.com")
        assert foreign == 403

        data = demo_make.recording()
        status, started = _call(server, "/api/start", {
            "request": data["request"], "kind": data["kind"], "provider": "ollama",
            "model": demo_make.MODEL, "for": data["for"],
        }, token=token)
        assert status == 200 and started["stage"] == "questions"
        make = started["make"]

        early, refused = _call(server, "/api/confirm", {"make": make, "confirmed": True}, token=token)
        assert early == 400 and "say-back" in refused["error"]

        answers = {q["id"]: (q["options"][0] if q.get("options") else "whatever reads best")
                   for q in started["questions"]}
        status, said = _call(server, "/api/answer", {"make": make, "answers": answers}, token=token)
        assert status == 200 and said["stage"] == "say_back" and said["say_back"]
        assert "Developers" in said["say_back"]
        assert "your correction" not in said["say_back"]
        assert "YAML frontmatter" not in said["say_back"]
        assert "MADE FOR" not in said["say_back"]
        assert "?:" not in said["say_back"]
        assert not (Path(make) / "record.json").exists()

        status, done = _call(server, "/api/confirm", {"make": make, "confirmed": True}, token=token)
        assert status == 200 and done["stage"] == "done" and done["best_version"]
        assert (Path(make) / "record.json").is_file()
    finally:
        server.shutdown()
        server.server_close()


def test_a_second_demo_make_does_not_inherit_the_first_say_back(tmp_path):
    server = _server(tmp_path)
    try:
        token = server.ui.token
        data = demo_make.recording()
        body = {"request": data["request"], "kind": data["kind"], "provider": "ollama",
                "model": demo_make.MODEL, "for": data["for"]}
        say_backs = []
        for _ in range(2):
            status, started = _call(server, "/api/start", body, token=token)
            assert status == 200
            answers = {q["id"]: (q["options"][0] if q.get("options") else "whatever reads best")
                       for q in started["questions"]}
            status, said = _call(server, "/api/answer", {"make": started["make"], "answers": answers}, token=token)
            assert status == 200 and said["stage"] == "say_back"
            say_backs.append(said["say_back"])
        assert "your correction" not in say_backs[0]
        assert "your correction" not in say_backs[1]
        assert "Developers" in say_backs[1]
    finally:
        server.shutdown()
        server.server_close()


def test_ui_refuses_to_listen_off_this_machine(tmp_path):
    tools = Tools(base=tmp_path, transport=demo_make.Recorded(demo_make.recording()))
    try:
        serve(tools, host="0.0.0.0", port=0, open_browser=False)
    except Exception as exc:
        assert "this machine" in str(exc)
    else:
        raise AssertionError("ui listened off this machine")
