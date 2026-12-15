"""Exercise the installed Termux launcher with disposable sessions and a mock model."""
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import struct
import subprocess
import sys
import tempfile
import termios
import time

release = Path.home() / ".local/share/gemini-api-termux/current"
launcher = release / "launch"


def run(args, cwd, keys, columns=80):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 31, columns, 0, 0))
    process = subprocess.Popen(args, cwd=cwd, env=env, stdin=slave, stdout=slave, stderr=slave)

    def read(delay):
        buffer = bytearray()
        end = time.monotonic() + delay
        while time.monotonic() < end:
            if select.select([master], [], [], 0.04)[0]:
                buffer.extend(os.read(master, 65536))
        return buffer.decode(errors="replace")
    try:
        data = [read(1.2)]
        for key in keys:
            os.write(master, key)
            data.append(read(0.55))
        assert process.wait(timeout=2) == 0, data[-1][-400:]
        return data
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        os.close(master)
        os.close(slave)


with tempfile.TemporaryDirectory() as temp:
    home = Path(temp)
    env = dict(os.environ, HOME=temp, TERM="xterm-256color", XDG_CONFIG_HOME=temp)
    for key in list(env):
        if key.startswith(("GEMINI_", "GOOGLE_")):
            del env[key]
    project = home / "project"
    project.mkdir()
    cli = home / "mock"
    cli.write_text("#!" + sys.executable + "\n" + r'''
import json,sys
if sys.argv[1] == "models":
    print("[]")
elif "--previous-interaction-id" in sys.argv:
    print(json.dumps({"id":"done","output_text":"### Áudio\n**Pronto**\n```rust\nfn main() {}\n```"}))
else:
    print(json.dumps({"id":"tool","steps":[{"type":"function_call","name":"create_file","id":"id",
        "arguments":{"path":"efeitos/test.rs","content":"// variável\nfn bass() {}"}}]}))
''')
    cli.chmod(0o700)
    frames = run([sys.executable, "-B", release / "gemini-chat.py", cli], project,
                 [b"ProjectA\r", b"\r", b"\x14", b"\x14", b"exit\r"])
    assert "Approve once" in frames[1] and "variável" in frames[1]
    assert "Pronto" in frames[2] and "**Pronto**" not in frames[2] and "###" not in frames[2]
    assert "bass" in frames[3] and (project / "efeitos/test.rs").is_file()
    key = re.search(r"gemini-api chat resume ([0-9a-f]{32})", frames[-1])[1]
    run([launcher, "chat"], home, [b"/rename OtherFolder\r", b"/exit\r"])
    frames = run([launcher, "chat", "resume"], project, [b"proj", b"\r", b"exit\r"], 48)
    assert "ProjectA" in frames[0] and "OtherFolder" not in frames[0]
    assert "Pronto" in frames[2] and key in frames[-1]
    frames = run([launcher, "chat", "resume", key], project, [b"/actions\r", b"\r", b"q", b"exit\r"])
    assert "test.rs" in frames[1] and "bass" in frames[2], repr(frames[1:3])[:700]
    codex = home / ".codex" / "sessions"
    codex.mkdir(parents=True)
    (codex / "rollout-test-123.jsonl").write_text(
        '{"type":"response_item","payload":{"type":"function_call","name":"exec_command","call_id":"x","arguments":"pwd"}}\n'
        '{"type":"response_item","payload":{"type":"function_call_output","call_id":"x","output":"sample directory"}}\n')
    env["CODEX_HOME"] = str(codex.parent)
    frames = run(["cdx", "actions", "123"], project, [b"\x1b[<0;3;2M", b"q"])
    assert "pwd" in frames[0] and "sample directory" in frames[1], frames
    listing = subprocess.check_output([launcher, "chat", "resume"], cwd=project, env=env, text=True)
    assert "ProjectA" in listing and "OtherFolder" not in listing
    print("Passed terminal approval, Markdown, Ctrl+T, directory picker and noninteractive listing.")
