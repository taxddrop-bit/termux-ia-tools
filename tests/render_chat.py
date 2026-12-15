"""Exercise Gemini's terminal transcript without a network connection."""
from pathlib import Path
import runpy
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gemini"))
import gemini_render as render

Chat = runpy.run_path(str(Path(sys.path[0]) / "gemini-chat.py"))["Chat"]
chat = Chat.__new__(Chat)
chat.rendered = None
chat.expanded = False
chat.events = []
chat.history = []
chat.unsaved = {}
chat.model = "test"
chat.root = "."
chat.save = lambda: None
chat.messages = [("You", "Crie os arquivos em `efeitos/`.")]
chat.activity("Ran ls efeitos", "Amplify.rs")
chat.activity("Created efeitos/Delay.rs", "fn example() {}")
sample = """### Exemplo de uso
1. **`efeitos/Amplify.rs`** com *clipping* e **ganho**.
   * Atraso e distorção
2. [Guia](https://example.org/docs)

```rust
fn main() {
    let audio = "áudio 你好";
    // Preserve ** and # and ` literally
}
```
"""
chat.messages.append(("Gemini", sample))


def view(cols):
    lines = chat.transcript(cols)
    assert all(sum(render.width(t) for t, _ in row) <= cols-4 for row in lines)
    return "\n".join("".join(t for t, _ in row) for row in lines)


for cols in (24, 32, 48, 76, 104):
    preview = view(cols)
    assert "###" not in preview and "```" not in preview and "**ganho**" not in preview
    assert "2 actions" in preview
    assert "fn example" not in preview
    chat.toggle_actions()
    assert "fn example" in view(cols)
    chat.toggle_actions()
assert "│     let audio" in view(100) and "你好" in view(100)
assert "Amplify.rs" in view(100) and "Exemplo de uso" in view(100)
print(view(90))
chat.messages = [("Gemini", sample)] * 100
start = time.perf_counter()
chat.transcript(96)
cold = time.perf_counter() - start
start = time.perf_counter()
for _ in range(1000):
    chat.transcript(96)
print(f"100 samples: {cold*1000:.2f} ms first render, {(time.perf_counter()-start)*1000:.2f} ms for 1000 cached lookups")
