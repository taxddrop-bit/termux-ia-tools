"""Opt-in stdio MCP client. Only explicitly configured local programs can run."""
import json
import os
import queue
import signal
import subprocess
import threading
import time


class Server:
    def __init__(self, name, config):
        self.name = name
        self.tools = {}
        self.responses = queue.Queue()
        self.sequence = 0
        self.deadline = time.monotonic() + 30
        args = config.get("args", [])
        if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
            raise ValueError("Expected an array of arguments.")
        env = {k: os.environ[k] for k in ("HOME", "PATH", "PREFIX", "TMPDIR", "LANG",
               "ANDROID_ROOT", "ANDROID_DATA", "LD_LIBRARY_PATH") if k in os.environ}
        env.update(config.get("env", {}))
        self.process = subprocess.Popen([config["command"], *args], cwd=os.path.expanduser("~"),
            env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, start_new_session=True)
        threading.Thread(target=self.initialize, daemon=True).start()

    def rpc(self, method, params, notify=False):
        self.sequence += 1
        packet = {"jsonrpc": "2.0", "method": method, "params": params}
        if not notify:
            packet["id"] = self.sequence
        self.process.stdin.write(json.dumps(packet).encode() + b"\n")
        self.process.stdin.flush()
        if notify:
            return
        while True:
            line = self.process.stdout.readline(4194305)
            if not line or len(line) > 4194304:
                raise ValueError("Server stopped or exceeded the 4 MiB response limit.")
            msg = json.loads(line)
            if "method" in msg:
                if "id" in msg:
                    answer = {"id": msg["id"], "jsonrpc": "2.0"}
                    if msg["method"] == "ping":
                        answer["result"] = {}
                    else:
                        answer["error"] = {"code": -32601, "message": "Not supported"}
                    self.process.stdin.write(json.dumps(answer).encode() + b"\n")
                    self.process.stdin.flush()
                continue
            if msg.get("id") == self.sequence:
                if "error" in msg:
                    raise ValueError(str(msg["error"]))
                return msg["result"]

    def initialize(self):
        try:
            info = self.rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "termux-gemini-chat", "version": "1"}})
            if info["protocolVersion"] not in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"):
                raise ValueError("Unsupported MCP protocol version.")
            self.rpc("notifications/initialized", {}, True)
            tools = {}
            params = {}
            for _ in range(20):
                page = self.rpc("tools/list", params)
                for item in page["tools"]:
                    name = item["name"]
                    tools[name] = {"type": "function", "name": name,
                        "description": item.get("description") or name,
                        "parameters": item["inputSchema"]}
                if not page.get("nextCursor"):
                    break
                params = {"cursor": page["nextCursor"]}
            self.responses.put(("ready", tools))
        except Exception as error:
            self.responses.put(("error", str(error)))

    def call(self, name, arguments):
        if name not in self.tools or not isinstance(arguments, dict):
            raise ValueError("Invalid MCP call.")
        self.deadline = time.monotonic() + 60
        def worker():
            try:
                result = self.rpc("tools/call", {"name": name, "arguments": arguments})
                self.responses.put(("result", json.dumps(result, ensure_ascii=False)[:32000]))
            except Exception as error:
                self.responses.put(("error", str(error)))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            event = self.responses.get_nowait()
            self.deadline = None
            return event
        except queue.Empty:
            if self.deadline and time.monotonic() > self.deadline:
                return "error", "Server timed out."
            if self.process.poll() is not None:
                return "error", "Server disconnected."
            return None

    def close(self):
        if self.process.poll() is None:
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
                self.process.wait(timeout=0.4)
            except subprocess.TimeoutExpired:
                os.killpg(self.process.pid, signal.SIGKILL)
                self.process.wait()
            except ProcessLookupError:
                pass
        self.process.stdin.close()
        self.process.stdout.close()
