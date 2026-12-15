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
    tool("run_bash", "Run one noninteractive Bash command from the workspace, with user approval.",
         command="Exact Bash command to run, up to 60 seconds"),
]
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
    if not spec or set(args) != set(spec["parameters"]["required"]) or not all(
            isinstance(v, str) and "\x00" not in v for v in args.values()):
        raise ValueError("Invalid or disabled tool request.")
    if Path(root).resolve(strict=True) != Path(root):
        raise ValueError("Session directory has changed.")
    if name == "run_bash":
        return Command(root, args["command"])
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


class Command:
    def __init__(self, root, command):
        env = {k: os.environ[k] for k in ("HOME", "PATH", "PREFIX", "TMPDIR", "LANG", "ANDROID_ROOT",
               "ANDROID_DATA", "LD_LIBRARY_PATH", "TERM", "JAVA_HOME") if k in os.environ}
        self.output = tempfile.TemporaryFile()
        self.started = time.monotonic()
        self.process = subprocess.Popen([os.environ["PREFIX"] + "/bin/bash", "--noprofile",
            "--norc", "-c", command], cwd=root, env=env, stdin=subprocess.DEVNULL,
            stdout=self.output, stderr=subprocess.STDOUT, start_new_session=True)

    def cancel(self):
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.process.wait()
        self.output.close()

    def poll(self):
        if self.process.poll() is None:
            if time.monotonic() - self.started > 60 or os.fstat(self.output.fileno()).st_size > 4194304:
                self.cancel()
                return "Stopped: time or output limit reached."
            return None
        self.output.seek(0)
        data = self.output.read(32001)
        self.output.close()
        return f"Exit {self.process.returncode}\n" + data[:32000].decode(errors="replace") + (
            "\n[truncated]" if len(data) > 32000 else "")
