"""Session-scoped Termux tools. Bash is explicitly approved and runs without a sandbox."""
from contextlib import contextmanager
import os
from pathlib import Path
import secrets
import signal
import stat
import subprocess
import tempfile
import time

MODES = {
    "Ask each time": "Review each file action and Bash command",
    "Files only": "Review file operations. Bash and MCP disabled",
    "Read only": "Review directory listings and reads only",
    "Chat only": "Disable local tools and MCP",
}


def tool(name, description, **fields):
    return {"type": "function", "name": name, "description": description,
            "parameters": {"type": "object", "properties": {
                k: {"type": "string", "description": v} for k, v in fields.items()},
                "required": list(fields)}}


PATH = "Relative path under the session directory, without .. or symlinks"
TOOLS = [
    tool("list_directory", "List a directory. Use . for the workspace root.", path=PATH),
    tool("read_file", "Read a UTF-8 file, up to 32000 characters.", path=PATH),
    tool("make_directory", "Create a directory including missing parents.", path=PATH),
    tool("create_file", "Create a new UTF-8 file including parents. Never overwrites.",
         path=PATH, content="Complete file contents"),
    tool("edit_file", "Replace one unique exact substring in an existing UTF-8 file.",
         path=PATH, old_text="Exact nonempty text to match", new_text="Replacement"),
    tool("run_bash", "Run Bash in a fresh noninteractive shell in the session directory. Returns exit code, stdout and stderr.",
         command="Exact Bash command to run"),
]
TOOLS[-1]["parameters"]["properties"]["timeout_seconds"] = {
    "type": "integer", "minimum": 1, "maximum": 600,
    "description": "Optional runtime for long builds, from 1 to 600 seconds. Default 60."
}
NAMES = {item["name"] for item in TOOLS}


def available(mode):
    return TOOLS[:dict(zip(MODES, (6, 5, 2, 0)))[mode]]


@contextmanager
def directory(root, parts, create=False):
    flags = os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY
    fd = os.open(root, flags)
    try:
        for part in parts:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def read(fd, name, edit=False):
    flags = os.O_NOFOLLOW | os.O_RDONLY | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=fd), encoding="utf-8", newline="") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Only regular files are supported.")
        if edit and info.st_size > 4 * 1024 * 1024:
            raise ValueError("File exceeds the 4 MiB edit limit.")
        text = f.read() if edit else f.read(32001)
        return text, info


def execute(root, mode, name, args):
    spec = next((item for item in available(mode) if item["name"] == name), None)
    args = dict(args)
    timeout = args.pop("timeout_seconds", 60) if name == "run_bash" else 60
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError("Expected a timeout of 1 to 600 seconds.")
    if not spec or set(args) != set(spec["parameters"]["required"]) or not all(
            isinstance(v, str) and "\x00" not in v for v in args.values()):
        raise ValueError("Invalid or disabled tool request.")
    if Path(root).resolve(strict=True) != Path(root):
        raise ValueError("Session directory has changed.")
    if name == "run_bash":
        return Command(root, args["command"], timeout)
    path = Path(args["path"])
    if path.is_absolute() or ".." in path.parts or not args["path"]:
        raise ValueError("Expected a workspace-relative path.")
    folder = name in ("list_directory", "make_directory")
    if not folder and not path.name:
        raise ValueError("Expected a file name.")
    parts = path.parts if folder else path.parent.parts
    with directory(root, parts, name in ("create_file", "make_directory")) as fd:
        if name == "make_directory":
            return "Directory ready."
        if name == "list_directory":
            with os.scandir(fd) as entries:
                lines = []
                for entry in entries:
                    if len(lines) == 500:
                        lines.append("[listing truncated]")
                        break
                    lines.append(entry.name + ("/" if entry.is_dir(follow_symlinks=False) else ""))
                return "\n".join(sorted(lines))[:32000] or "[empty directory]"
        if name == "read_file":
            text, _ = read(fd, path.name)
            return text[:32000] + ("\n[truncated]" if len(text) > 32000 else "")
        create = name == "create_file"
        if create:
            text = args["content"]
        else:
            text, info = read(fd, path.name, True)
            if not args["old_text"] or text.count(args["old_text"]) != 1:
                raise ValueError("Expected exactly one match. Read the file first.")
            text = text.replace(args["old_text"], args["new_text"], 1)
        target = path.name if create else ".gemini-" + secrets.token_hex(12)
        out = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
        try:
            with os.fdopen(out, "w", encoding="utf-8") as stream:
                stream.write(text)
                if not create:
                    os.fchmod(stream.fileno(), info.st_mode & 0o777)
            if not create:
                current = os.stat(path.name, dir_fd=fd, follow_symlinks=False)
                if (info.st_ino, info.st_mtime_ns) != (current.st_ino, current.st_mtime_ns):
                    raise ValueError("File changed while editing.")
                os.replace(target, path.name, src_dir_fd=fd, dst_dir_fd=fd)
        except Exception:
            os.unlink(target, dir_fd=fd)
            raise
        return "Created file." if create else "Edited file."


# Keep long logs local. Only explicitly reviewed pages are sent to the model.
PAGE = 24000
OUTPUT_LIMIT = 4 * 1024 * 1024
OUTPUT_TOOL = tool("read_command_output", "Review a numbered page of an earlier long Bash log without running it again.",
                   log_id="Log ID returned by run_bash", page="Page number starting at 1")
RECALL_TOOL = tool("recall_chat", "Search earlier messages or action labels in this chat by keyword. "
                   "The user must review and approve the excerpts.", query="Specific search term")
NAMES.update(("read_command_output", "recall_chat"))


class Command:
    def __init__(self, root, command, timeout=60):
        self.timeout = timeout
        keys = ("HOME", "PATH", "PREFIX", "TMPDIR", "LANG", "ANDROID_ROOT", "ANDROID_DATA",
                "ANDROID_ART_ROOT", "ANDROID_TZDATA_ROOT", "ANDROID_I18N_ROOT", "TERMUX_VERSION",
                "TERMUX__PREFIX", "TERMUX__HOME", "LD_LIBRARY_PATH", "TERM", "JAVA_HOME",
                "ANDROID_HOME", "ANDROID_SDK_ROOT", "CARGO_HOME", "RUSTUP_HOME", "GOPATH",
                "GOROOT", "CC", "CXX", "PKG_CONFIG_PATH", "VIRTUAL_ENV", "SSL_CERT_FILE")
        env = {k: os.environ[k] for k in keys if k in os.environ}
        preload = os.environ.get("LD_PRELOAD", "")
        if preload.startswith(env["PREFIX"] + "/lib/libtermux-exec") and preload.endswith(".so") and ":" not in preload and " " not in preload:
            env["LD_PRELOAD"] = preload
        self.root = root
        self.output = tempfile.TemporaryFile()
        self.stderr = tempfile.TemporaryFile()
        self.started = time.monotonic()
        self.failed = False
        self.log_id = secrets.token_hex(4)
        self.log = ""
        self.process = subprocess.Popen([env["PREFIX"] + "/bin/bash", "--noprofile",
            "--norc", "-c", command], cwd=root, env=env, stdin=subprocess.DEVNULL,
            stdout=self.output, stderr=self.stderr, start_new_session=True)

    def stop(self):
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.process.wait()

    def cancel(self):
        self.stop()
        self.output.close()
        self.stderr.close()

    def sizes(self):
        return tuple(os.fstat(stream.fileno()).st_size for stream in (self.output, self.stderr))

    @staticmethod
    def capture(stream, size, budget):
        try:
            if size <= budget:
                data = os.pread(stream.fileno(), size, 0)
            else:
                half = budget // 2
                data = (os.pread(stream.fileno(), half, 0) +
                        b"\n[output limit exceeded: middle unavailable]\n" +
                        os.pread(stream.fileno(), half, size - half))
            return data.decode("utf-8", errors="replace")
        finally:
            stream.close()

    def poll(self):
        reason = ""
        if self.process.poll() is None:
            if time.monotonic() - self.started > self.timeout:
                reason = "Time limit reached"
            elif sum(self.sizes()) > OUTPUT_LIMIT:
                reason = "Output limit exceeded"
            else:
                return None
            self.stop()
        stdout_size, stderr_size = self.sizes()
        status = self.process.returncode
        self.failed = status != 0 or bool(reason)
        self.elapsed = time.monotonic() - self.started
        self.header = (f"Exit {status}" + (f" · {reason}" if reason else "") +
                       f" · {self.elapsed:.2f}s\nWorking directory: {self.root}\n"
                       f"stdout: {stdout_size} bytes · stderr: {stderr_size} bytes")
        limit = OUTPUT_LIMIT
        if stdout_size + stderr_size > limit:
            self.header += " · truncated locally"
            limit //= 2
        stdout = self.capture(self.output, stdout_size, limit)
        stderr = self.capture(self.stderr, stderr_size, limit)
        self.log = f"[stdout]\n{stdout or '(empty)'}\n[stderr]\n{stderr or '(empty)'}"
        if len(self.log) <= 32000:
            return self.header + "\n" + self.log
        self.pages = (len(self.log) + PAGE - 1) // PAGE
        return (f"{self.header}\nLong output: read_command_output log_id={self.log_id} pages 1–{self.pages}.\n"
                + self.log[:12000] + "\n[… middle available in pages …]\n" + self.log[-12000:])

    def page(self, number):
        index = int(number)
        if not 1 <= index <= self.pages:
            raise ValueError(f"Choose a page from 1 to {self.pages}.")
        return f"{self.header}\nPage {index}/{self.pages}\n" + self.log[(index-1)*PAGE:index*PAGE]
