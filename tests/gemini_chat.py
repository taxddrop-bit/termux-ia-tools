"""Run with python -B tests/gemini_chat.py /path/to/native/gemini-api."""
import http.server
import json
import os
from pathlib import Path
import runpy
import shlex
import sys
import tempfile
import threading
import time
from types import SimpleNamespace

binary = Path(sys.argv[1]).resolve()
folder = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parents[1] / "gemini"
sys.path.insert(0, str(folder))
requests = []
replies = []


class Endpoint(http.server.BaseHTTPRequestHandler):
    def respond(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.respond(200, {"thinking": True, "inputTokenLimit": 1048576, "outputTokenLimit": 8192})

    def do_POST(self):
        requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        self.respond(*replies.pop(0))

    def log_message(self, *args):
        pass


def wait(predicate):
    end = time.monotonic() + 8
    while not predicate():
        chat.poll()
        if time.monotonic() > end:
            raise RuntimeError(chat.messages[-3:])
        time.sleep(0.02)


def type_line(text):
    chat.insert(text)
    chat.submit()


def close():
    chat.stop_server()
    if chat.metadata:
        chat.metadata.cancel()
    chat.store.db.close()


with tempfile.TemporaryDirectory() as home, http.server.HTTPServer(("127.0.0.1", 0), Endpoint) as api:
    os.chdir(home)
    os.environ.update(HOME=home, GEMINI_NO_KEYRING="true", GEMINI_API_KEY="test")
    os.environ.pop("GEMINI_ACCESS_TOKEN", None)
    threading.Thread(target=api.serve_forever, daemon=True).start()
    launcher = Path(home) / "cli"
    launcher.write_text(f"#!{os.environ['PREFIX']}/bin/bash\nexec {shlex.quote(str(binary))} "
                        f'--server-url http://127.0.0.1:{api.server_port} "$@"\n')
    launcher.chmod(0o700)
    Chat = runpy.run_path(str(folder / "gemini-chat.py"))["Chat"]
    opts = SimpleNamespace(model="gemini-3.5-flash-lite", resume=None)
    chat = Chat(str(launcher), opts)
    assert "xhigh" not in chat.efforts()
    type_line("/model gemini-4-hydrogen")
    assert "xhigh" in chat.efforts()
    busy = (503, {"error": {"code": 503, "message": "high demand", "status": "UNAVAILABLE"}})
    ok = (200, {"id": "int_test", "output_text": "Hello", "usage": {"total_tokens": 7}})
    replies.extend([busy, busy, ok])
    type_line("Oii")
    wait(lambda: chat.retry_at)
    chat.retry_at = time.monotonic()
    chat.poll()
    wait(lambda: not chat.request)
    assert len(requests) == 2 and chat.last_failed
    type_line("/fallback")
    wait(lambda: not chat.request)
    assert chat.history == [("You", "Oii"), ("Gemini", "Hello")], chat.messages
    type_line("/rename Example")
    close()
    opts.resume = "latest"
    chat = Chat(str(launcher), opts)
    assert chat.title == "Example" and chat.interaction == "int_test"
    type_line("/temperature 0.4")
    type_line("/tokens 512")
    type_line("/search")
    type_line("/thinking")
    chat.selection = 2
    chat.submit()
    replies.extend([(400, {"error": {"message": "Thinking level LOW is not supported"}}), ok])
    type_line("Next")
    wait(lambda: not chat.request)
    assert requests[-1]["previous_interaction_id"] == "int_test"
    assert requests[-1]["generation_config"] == {"temperature": 0.4, "max_output_tokens": 512}
    assert requests[-1]["tools"][0]["type"] == "google_search"
    assert "low" not in chat.efforts()
    type_line("/search")
    type_line("/system Say hello")
    type_line("/model gemini-4-hydrogen")
    sample = Path(home) / "example.txt"
    sample.write_text("sample file")
    type_line("/attach " + str(sample))
    replies.append(ok)
    type_line("Again")
    wait(lambda: not chat.request)
    assert len(requests[-1]["input"]) == 5 and "previous_interaction_id" not in requests[-1]
    assert requests[-1]["input"][-1]["content"][0]["text"] == "sample file"
    assert requests[-1]["system_instruction"].startswith("Say hello")
    type_line("/new")
    type_line("/sessions")
    chat.submit()
    assert len(chat.history) == 6
    server = Path(home) / "server.py"
    server.write_text("""
import json,sys
for line in sys.stdin:
    data=json.loads(line)
    if "id" not in data: continue
    if data["method"]=="initialize": result={"protocolVersion":"2025-06-18"}
    elif data["method"]=="tools/list": result={"tools":[{"name":"test","inputSchema":{"type":"object","properties":{}}}]}
    else:
        open("ran","w").close()
        result={"content":[{"type":"text","text":"Tool result"}]}
    print(json.dumps({"jsonrpc":"2.0","id":data["id"],"result":result}),flush=True)
""")
    (Path(home) / ".config/gemini-api/mcp.json").write_text(json.dumps(
        {"mcpServers": {"local": {"command": sys.executable, "args": [str(server)]}}}))
    type_line("/mcp local")
    wait(lambda: chat.server and chat.server.tools)
    replies.extend([(200, {"id": "tool_id", "steps": [{"type": "function_call", "id": "call",
                     "name": "test", "arguments": {}}]}), ok])
    type_line("Run")
    wait(lambda: chat.pending)
    assert not (Path(home) / "ran").exists()
    count = len(requests)
    chat.submit()
    wait(lambda: "output" in chat.pending)
    assert (Path(home) / "ran").exists() and count == len(requests)
    chat.submit()
    wait(lambda: not chat.request)
    assert requests[-1]["input"][0]["call_id"] == "call" and len(chat.history) == 8, chat.messages
    type_line("/mcp off")
    def call(name, **arguments):
        return {"type": "function_call", "id": "call_" + name, "name": name, "arguments": arguments}

    def propose(*tools):
        replies.append((200, {"id": "local_id", "steps": list(tools)}))
        type_line("Use tools")
        wait(lambda: not chat.request)

    def choose(index):
        chat.selection = index
        chat.submit()

    target = Path(home) / "efeitos/bass.rs"
    create = call("create_file", path="efeitos/bass.rs", content="fn bass() {}")
    propose(create)
    assert chat.menu == "review" and not target.exists()
    def keys(text):
        for char in text:
            chat.key(char)

    request = chat.pending
    keys("/permission\r")
    assert chat.menu == "/permissions" and chat.pending is request
    chat.key("\x1b")
    assert chat.menu == "review" and chat.pending is request
    keys("/permissions\r")
    choose(2)
    assert chat.menu == "confirm" and chat.mode == "Ask each time"
    choose(0)
    assert chat.pending is request and chat.menu == "review"
    keys("/models\r")
    chat.key("\x1b")
    keys("/context\r")
    assert chat.pending is request and not target.exists()
    keys("\x14/new\r")
    assert chat.menu == "confirm"
    choose(0)
    keys("draft text\r")
    assert chat.pending is request and chat.text == "draft text" and not target.exists()
    chat.key("\x15")
    chat.key("\x14")
    assert chat.menu == "review"
    assert chat.selection == 0 and chat.options()[0][0] == "Approve once"
    assert "file contents" not in chat.options()[0][1]
    assert chat.preview()[1].endswith("+ fn bass() {}")
    choose(1)
    assert not target.exists()
    propose(create, call("edit_file", path="efeitos/bass.rs", old_text="bass", new_text="treble"))
    replies.extend([busy, ok])
    before = len(requests)
    local_key = chat.store.key
    choose(0)
    assert len(requests) == before
    assert target.read_text() == "fn bass() {}"
    choose(0)
    wait(lambda: chat.retry_at)
    assert requests[-1]["previous_interaction_id"] == "local_id"
    stamp = target.stat().st_mtime_ns
    chat.retry_at = time.monotonic()
    chat.poll()
    wait(lambda: not chat.request)
    assert requests[-1] == requests[-2] and chat.store.key == local_key
    assert target.stat().st_mtime_ns == stamp
    assert target.read_text() == "fn treble() {}", chat.messages[-4:]
    assert len(requests[-1]["input"]) == 2
    assert chat.calls == 3 and all(r["type"] == "function_result" for r in requests[-1]["input"])
    assert "independent actions together" in requests[-1]["system_instruction"]
    propose(call("edit_file", path="efeitos/bass.rs", old_text="treble", new_text="blocked"),
            call("create_file", path="should_not_exist", content="blocked"))
    choose(1)
    assert target.read_text() == "fn treble() {}" and not Path("should_not_exist").exists()
    propose(call("run_bash", command="touch forbidden"))
    choose(1)
    assert chat.shell is None and not Path("forbidden").exists()
    key = chat.store.key
    close()
    os.chdir(target.parent)
    opts.action, opts.resume = "resume", None
    chat = Chat(str(launcher), opts)
    assert chat.menu == "/resume" and not chat.options()
    chat.clear_input()
    type_line("/rename Other directory")
    close()
    os.chdir(home)
    chat = Chat(str(launcher), opts)
    assert chat.menu == "/resume" and all("Other directory" != t for t, _ in chat.options())
    assert key in chat.matches
    chat.submit()
    assert chat.store.key == key
    close()
    os.chdir(target.parent)
    opts.resume = key
    chat = Chat(str(launcher), opts)
    assert chat.root == home
    propose(call("run_bash", command="pwd && cat efeitos/bass.rs"))
    choose(0)
    wait(lambda: chat.shell is None)
    assert home + "\nfn treble()" in chat.pending["output"], chat.pending
    replies.append(ok)
    choose(0)
    wait(lambda: not chat.request)
    assert "treble" in requests[-1]["input"][0]["result"]
    propose(call("run_bash", command="printf 'start'; printf '%040000d' 1; echo error-tail >&2; exit 17"))
    choose(0)
    wait(lambda: chat.shell is None)
    assert chat.pending["failed"] and "error-tail" in chat.pending["output"]
    log_id = chat.pending["log"].log_id
    previous = chat.pending
    keys("/permissions\r")
    choose(0)
    assert chat.pending is previous and chat.menu == "review"
    replies.append(ok)
    choose(0)
    wait(lambda: not chat.request)
    result = requests[-1]["input"][0]
    assert result["is_error"] and "Exit 17" in result["result"] and "start" in result["result"]
    propose(call("read_command_output", log_id=log_id, page="2"))
    assert "error-tail" in chat.preview()[1]
    replies.append(ok)
    choose(0)
    wait(lambda: not chat.request)
    assert "Page 2/2" in requests[-1]["input"][0]["result"]
    before = list(chat.history)
    saved_key = chat.store.key
    count = len(chat.events)
    assert count > 4
    type_line("/pin Prefer Rust and test changes")
    replies.append((200, {"output_text": "Remember test milestone."}))
    type_line("/compact")
    wait(lambda: not chat.request)
    assert chat.history == before and chat.summary == "Remember test milestone.", chat.messages[-2:]
    assert "tools" not in requests[-1] and "error-tail" not in requests[-1]["input"]
    assert not requests[-1].get("store")
    close()
    opts.resume = saved_key
    chat = Chat(str(launcher), opts)
    assert json.dumps(chat.history) == json.dumps(before) and len(chat.events) == count
    assert any("error-tail" in detail() for _, detail in chat.action_events())
    chat.toggle_actions()
    assert chat.transcript(60)
    type_line("/model gemini-3.5-flash-lite")
    replies.append(ok)
    type_line("Continue")
    wait(lambda: not chat.request)
    handoff = json.dumps(requests[-1]["input"])
    assert "Remember test milestone." in handoff and "Prefer Rust" in handoff and "error-tail" not in handoff
    assert "previous_interaction_id" not in requests[-1]
    saved_remote = chat.interaction
    replies.append((400, {"error":{"message":"Failed compaction"}}))
    type_line("/compact")
    wait(lambda: not chat.request)
    assert chat.interaction == saved_remote and chat.summary == "Remember test milestone."
    propose(call("recall_chat", query="Oii"))
    assert "Oii" in chat.preview()[1]
    choose(1)
    type_line("/compact local")
    assert chat.summary and chat.cursor_turn == len(chat.history)
    print("Passed persisted actions, model handoff, pinned notes, compact, failure recovery and recall approval.")
    type_line("/tokens reset")
    type_line("/timeout 600")
    propose(call("run_bash", command="printf once >> marker && echo checkpoint"))
    choose(0)
    wait(lambda: chat.shell is None)
    replies.append((400, {"error": {"message": "Post: context deadline exceeded"}}))
    choose(0)
    assert "600s" in chat.request.process.args
    wait(lambda: not chat.request)
    assert "timed out" in chat.messages[-1][1] and chat.tool_result
    previous_request = requests[-1]
    close()
    opts.resume = saved_key
    chat = Chat(str(launcher), opts)
    wait(lambda: chat.metadata is None)
    assert chat.timeout == 600 and chat.tool_result
    replies.append(ok)
    type_line("/retry")
    wait(lambda: not chat.request)
    assert requests[-1]["input"] == previous_request["input"]
    assert requests[-1]["previous_interaction_id"] == "local_id"
    assert requests[-1]["generation_config"]["max_output_tokens"] == 8192
    assert (Path(home) / "marker").read_text() == "once"
    assert not chat.tool_result and chat.history[-2][1] == "Use tools"
    chat.history.extend([("You", "old" * 35000), ("Gemini", "done")] +
                        [("You", "next"), ("Gemini", "keep this milestone")] * 5)
    assert len(chat.recent()) >= 12
    saved = list(chat.history)
    chat.usage = {"total_tokens": 980000}
    replies.append(ok)
    type_line("Continue task")
    wait(lambda: not chat.request)
    assert chat.cursor_turn == len(saved) - 8 and chat.history[:-2] == saved
    assert not requests[-1].get("previous_interaction_id")
    assert "keep this milestone" in json.dumps(requests[-1]["input"])
    propose(call("read_file", path="efeitos/bass.rs"))
    replies.extend([(400, {"error":{"message":"context length exceeded"}}), ok])
    choose(0)
    wait(lambda: not chat.request)
    assert requests[-2]["previous_interaction_id"] == "local_id"
    assert not requests[-1].get("previous_interaction_id")
    assert "treble" in json.dumps(requests[-1]["input"]) and not chat.tool_result
    type_line("/new")
    assert chat.timeout == 300 and not chat.history and not chat.tool_result and not chat.pins
    type_line("/resume")
    chat.clear_input()
    chat.restore(saved_key)
    assert chat.timeout == 600 and chat.history[:len(saved)] == [list(x) for x in saved]
    print("Passed timeout, approved result recovery, context rollover and session isolation.")
    type_line("/budget 1")
    propose(call("read_file", path="efeitos/bass.rs"))
    sent = len(requests)
    choose(0)
    assert chat.tool_result and chat.calls == 1 and not chat.request and len(requests) == sent
    replies.append((429, {"error": {"code":429,"message":"Rate limit exceeded. 20 requests per day"}}))
    type_line("/retry")
    wait(lambda: not chat.request)
    assert not chat.retry_at and "No automatic retry" in chat.messages[-1][1]
    assert chat.calls == 2 and chat.tool_result
    replies.append(ok)
    type_line("/retry")
    wait(lambda: not chat.request)
    assert chat.calls == 3 and requests[-1]["input"] == requests[-2]["input"]
    type_line("/budget off")
    print("Passed generation budget, batch counting and quota pause.")
    type_line("/permissions")
    choose(2)
    propose(create)
    assert not chat.pending and {x["name"] for x in requests[-1]["tools"]} == {"read_file","list_directory"}
    (Path(home) / "link").symlink_to(target.parent)
    for path in ("../outside", "link/bass.rs", "/etc/passwd"):
        propose(call("read_file", path=path))
        replies.append(ok)
        choose(0)
        wait(lambda: not chat.request)
        assert requests[-1]["input"][0]["is_error"]
    type_line("/permissions")
    choose(3)
    propose(create)
    assert "tools" not in requests[-1] and not chat.pending
    close()
    os.chdir(folder)
    api.shutdown()
    print("Passed interactive approvals, Rust file edits, batch calls, Bash, resume and permission checks.")
    print("Passed local API retry, fallback, sessions, reasoning, context, attachment and MCP approval.")
