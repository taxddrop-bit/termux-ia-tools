"""Read-only terminal browser for explicit tool calls and their recorded outputs."""
import curses
import json
import os
from pathlib import Path
import sys
import unicodedata


def safe(text):
    return "".join(c for c in str(text).expandtabs(4) if c == "\n" or not unicodedata.category(c).startswith("C"))


def rows(text, limit):
    for line in safe(text).split("\n"):
        start = size = 0
        for i, char in enumerate(line):
            n = 0 if unicodedata.combining(char) else 2 if unicodedata.east_asian_width(char) in "WF" else 1
            if size + n > limit:
                yield line[start:i]
                start, size = i, 0
            size += n
        yield line[start:]


def mouse():
    try:
        _, _, y, _, state = curses.getmouse()
        if state & curses.BUTTON4_PRESSED:
            return "up", y
        if state & getattr(curses, "BUTTON5_PRESSED", 0):
            return "down", y
        if state & (curses.BUTTON1_CLICKED | curses.BUTTON1_PRESSED):
            return "tap", y
    except curses.error:
        pass
    return "", -1


def enable_mouse():
    try:
        curses.mouseinterval(0)
        curses.mousemask(curses.BUTTON1_PRESSED | curses.BUTTON4_PRESSED |
                         getattr(curses, "BUTTON5_PRESSED", 0))
    except curses.error:
        pass


def browse(screen, events, selected=None):
    """Events are (label, details) pairs. Details can be lazy callables."""
    screen.keypad(True)
    screen.timeout(-1)
    index = max(0, len(events) - 1) if selected is None else selected
    detail = selected is not None and bool(events)
    offset = 0
    cached = None
    while True:
        height, cols = screen.getmaxyx()
        screen.erase()
        if cols < 12 or height < 5:
            return
        room = height - 3

        def put(row, text, style=0):
            screen.addstr(row, 0, next(rows(text, cols - 2)), style)

        if detail:
            label, body = events[index]
            if cached != (index, cols):
                lines = list(rows(body() if callable(body) else body, cols - 2))
                cached = index, cols
            offset = min(max(0, offset), max(0, len(lines) - room))
            put(0, f"‹ {index+1}/{len(events)}  {label}", curses.A_BOLD)
            for i, line in enumerate(lines[offset:offset + room], 1):
                put(i, line)
            put(height-2, f"{offset+1}–{min(offset+room, len(lines))} / {len(lines)}", curses.A_DIM)
            put(height-1, "Esc Back · ↑/↓ Scroll · ←/→ Action · q Close", curses.A_REVERSE)
        else:
            start = max(0, index - room + 1)
            put(0, f"Actions · {len(events)}", curses.A_BOLD)
            if not events:
                put(1, "No recorded actions")
            for i in range(start, min(start+room, len(events))):
                put(i-start+1, f"{i+1}  {events[i][0]}", curses.A_REVERSE if i == index else 0)
            put(height-1, "↑/↓ Select · Tap or Enter Open · Esc Close", curses.A_REVERSE)
        screen.move(0, 0)
        key = screen.get_wch()
        if key == "\x1b":
            screen.timeout(35)
            try:
                if screen.get_wch() in ("[", "O"):
                    key = {"A": curses.KEY_UP, "B": curses.KEY_DOWN, "C": curses.KEY_RIGHT,
                           "D": curses.KEY_LEFT}.get(screen.get_wch(), key)
            except curses.error:
                pass
            screen.timeout(-1)
        if key == curses.KEY_MOUSE:
            mode, y = mouse()
            if mode == "tap":
                if detail and y == 0:
                    key = "\x1b"
                elif not detail and 1 <= y <= room and start+y-1 < len(events):
                    index = start+y-1
                    key = "\n"
            elif mode in ("up", "down"):
                key = curses.KEY_UP if mode == "up" else curses.KEY_DOWN
        if key in ("q", "\x03", "\x14"):
            return
        if key in ("\x1b", curses.KEY_BACKSPACE, "\x7f"):
            if not detail:
                return
            detail = False
        elif key in ("\n", "\r", curses.KEY_ENTER) and events:
            detail = True
            offset = 0
        elif key in (curses.KEY_LEFT, curses.KEY_RIGHT) and events:
            index = min(len(events)-1, max(0, index + (1 if key == curses.KEY_RIGHT else -1)))
            offset = 0
        else:
            delta = {curses.KEY_UP: -1, curses.KEY_DOWN: 1, curses.KEY_PPAGE: -room,
                     curses.KEY_NPAGE: room, curses.KEY_HOME: -10**9, curses.KEY_END: 10**9}.get(key, 0)
            if detail:
                offset += delta
            else:
                index = max(0, min(len(events)-1, index+delta))


def codex_events(path):
    calls = {}
    with path.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if record.get("type") != "response_item":
                continue
            data = record.get("payload") or {}
            kind, cid = data.get("type"), data.get("call_id")
            if not cid:
                continue
            if kind in ("function_call", "custom_tool_call"):
                text = data.get("input") or data.get("arguments") or ""
                name = data.get("name", "tool")
                if name in ("exec_command", "shell_command", "shell"):
                    try:
                        args = json.loads(text)
                        text = args.get("cmd", args.get("command", text))
                    except (ValueError, TypeError, AttributeError):
                        pass
                calls[cid] = (name, str(text))
            elif kind in ("function_call_output", "custom_tool_call_output") and cid in calls:
                name, cmd = calls.pop(cid)
                output = data.get("output", "")
                if isinstance(output, list):
                    output = "\n".join(str(i.get("text", "")) for i in output if isinstance(i, dict))
                yield name + " · " + " ".join(cmd.split())[:160], f"{cmd}\n\n{output}"


def main():
    folder = Path(os.getenv("CODEX_HOME") or Path.home()/".codex") / "sessions"
    session = sys.argv[1] if len(sys.argv) > 1 else ""
    if session in ("--help", "-h"):
        print("Usage: cdx actions [session-id]")
        return
    files = (f for f in folder.rglob("rollout-*.jsonl") if not session or f.stem.endswith("-" + session))
    path = max(files, key=lambda f: f.stat().st_mtime_ns, default=None)
    if not path:
        raise SystemExit("No matching local Codex session.")
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise SystemExit("Open cdx actions in an interactive terminal.")
    def show(screen):
        enable_mouse()
        browse(screen, list(codex_events(path)))
    curses.wrapper(show)


if __name__ == "__main__":
    main()
