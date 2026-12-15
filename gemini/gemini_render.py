"""Render chat content as terminal cells without executing markup or escape codes."""
import re
import unicodedata


def clean(text):
    return "".join(c for c in text if c in "\n\t" or not unicodedata.category(c).startswith("C"))


def cell_width(c):
    if unicodedata.combining(c) or c in "\ufe0e\ufe0f":
        return 0
    return 2 if unicodedata.east_asian_width(c) in "WF" else 1


def width(text):
    return sum(map(cell_width, text))


def fit(text, limit):
    for i, c in enumerate(text):
        limit -= cell_width(c)
        if limit < 0:
            return text[:i]
    return text


INLINE = re.compile(r"(`[^`\n]+`|\*\*[^*\n]+\*\*|__[^_\n]+__|(?<!\w)\*[^*\n]+\*(?!\w)|"
                    r"\[[^\]\n]+\]\(https?://[^)\s]+\))")
TOKEN = re.compile(r"""(?P<comment>//.*|\# .*)|(?P<string>"(?:\\.|[^"\\])*"|'[^']*')|"""
                   r"(?P<number>\b\d+(?:\.\d+)?\b)|"
                   r"(?P<keyword>\b(?:pub|fn|let|use|mod|mut|struct|enum|impl|self|match|const|"
                   r"return|class|def|import|from|as|if|else|for|in|while|function|async|await|"
                   r"int|float|void|char|var|true|false|None|echo|export|sudo|pkg|git|cargo)\b)")
ITEM = re.compile(r"^( *)([-+*]|\d+[.)])\s+(.+)")


def inline(text, default="plain"):
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            yield text[pos:m.start()], default
        token = m[0]
        if token.startswith("`"):
            yield token[1:-1], "code"
        elif token.startswith("["):
            label, url = token[1:-1].split("](", 1)
            yield label + " ", "bold"
            yield url, "code"
        elif token.startswith(("**", "__")):
            value = token[2:-2]
            yield (value[1:-1], "code") if value.startswith("`") and value.endswith("`") else (value, "bold")
        else:
            yield token[1:-1], "italic"
        pos = m.end()
    if pos < len(text):
        yield text[pos:], default


def highlight(text):
    pos = 0
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            yield text[pos:m.start()], "plain"
        yield m[0], m.lastgroup
        pos = m.end()
    if pos < len(text):
        yield text[pos:], "plain"


def wrap(spans, limit, prefix="", continuation="", marker="accent", literal=False):
    """Wrap long lines by display width while keeping list indentation and code spacing."""
    line = [(prefix, marker)] if prefix else []
    used = width(prefix)
    start = used
    for text, style in spans:
        for part in re.findall(r"\s+|\S+", text):
            length = width(part)
            if not literal and length + used > limit and used > start:
                yield line
                line = [(continuation, marker)] if continuation else []
                used = start = width(continuation)
                if part.isspace():
                    continue
            offset = 0
            while length + used > limit:
                piece = fit(part[offset:offset + limit + 1], limit - used)
                if piece:
                    line.append((piece, style))
                    offset += len(piece)
                    length -= width(piece)
                yield line
                line = [(continuation, marker)] if continuation else []
                used = start = width(continuation)
            if offset < len(part):
                line.append((part[offset:], style))
                used += length
    yield line


def markdown(text, limit):
    fence = None
    for raw in clean(text).expandtabs(4).splitlines():
        stripped = raw.strip()
        if fence:
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                yield [("  ╰─", "muted")]
                fence = None
            else:
                yield from wrap(highlight(raw), limit, "  │ ", "  │ ", "muted", True)
            continue
        if stripped.startswith(("```", "~~~")):
            fence = stripped[:3]
            yield [("  ╭─ ", "muted"), (fit(stripped[3:].strip() or "code", limit - 5), "accent")]
        elif not stripped:
            yield []
        elif re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            yield [("─" * limit, "muted")]
        elif re.match(r"^#{1,6}\s+", stripped):
            yield from wrap(inline(stripped.split(maxsplit=1)[1], "heading"), limit, "  ", "  ")
        elif match := ITEM.match(raw):
            marker = match[2] if match[2][0].isdigit() else "•"
            indent = " " * min(len(match[1]) + 2, limit // 3)
            prefix = indent + marker + " "
            if len(prefix) > limit - 3:
                prefix = "  • "
            yield from wrap(inline(match[3]), limit, prefix, " " * len(prefix), "number")
        elif stripped.startswith("> "):
            yield from wrap(inline(stripped[2:]), limit, "  ▏ ", "  ▏ ")
        else:
            yield from wrap(inline(raw), limit, "  ", "  ")


def message(role, text, limit):
    if role == "Gemini":
        first = True
        for row in markdown(text, limit):
            if first and row:
                if row[0][0].startswith("  "):
                    row = [("• ", "accent"), (row[0][0][2:], row[0][1]), *row[1:]]
                first = False
            yield row
    elif role == "You":
        for i, line in enumerate(clean(text).expandtabs(4).splitlines()):
            for row in wrap(inline(line, "user"), limit, "› " if not i else "  ", "  ", "user"):
                yield [(value, "user" if style == "plain" else "user_" + style if style != "user" else style)
                       for value, style in row] + [(" " * (limit - sum(width(t) for t, _ in row)), "user")]
    else:
        for line in clean(text).expandtabs(4).splitlines():
            yield from wrap([(line, "muted")], limit, "  ", "  ")
    yield []


def actions(events, limit, expanded):
    count = len(events)
    label = "command" if all(e[0].startswith("Ran ") for e in events) else "action"
    title = f"{count} {label}{'s' if count > 1 else ''}"
    if expanded:
        yield [("  ▾ " + title, "muted")]
        for summary, detail in events:
            yield from wrap([(summary, "accent")], limit, "    ", "    ")
            for line in detail.expandtabs(4).splitlines():
                yield from wrap([(line, "muted")], limit, "    │ ", "    │ ", "muted", True)
    else:
        last = events[-1][0]
        lead = "  ▸ " + (title + " · " if count > 1 else "")
        hint = "  Ctrl+T" if limit > 40 else ""
        size = max(1, limit - len(lead) - len(hint))
        short = fit(last, size - 1) + "…" if width(last) > size else last
        yield [(lead, "muted"), (short, "plain"), (hint, "muted")]
