# Termux AI Tools

Bash installers for running Codex, Claude Code, Antigravity CLI, DeepSeek Harness, OpenCode, Cursor CLI, and Gemini API CLI on Android with Termux.

[Detailed English guide](GUIDE.md) · [Português (Brasil)](docs/pt-BR.md) · [Español](docs/es.md) · [Français](docs/fr.md)

## Requirements

Use an up-to-date copy of Termux with Bash, internet access, and enough free storage. Claude Code, Antigravity, OpenCode, and Cursor CLI target ARM64. DeepSeek Harness and Gemini API CLI support ARM64 and x86-64. Codex depends on package availability in your Termux repository.

## Install directly with curl

Copy the command for the tool you want. The installer downloads its own helpers. If Termux does not have curl yet, run `pkg install curl` once.

### Codex

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- codex
```

Launch with `codex` or `cdx`. Browse recorded tool output with `cdx actions`.

### Claude Code

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- claude
```

Launch with `claude` or `cld`.

### Antigravity CLI

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- antigravity
```

Launch with `antigravity` or `agy`.

### DeepSeek Harness

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- deepseek
```

Launch with `deepseek`.

### OpenCode

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- opencode
```

Launch with `opencode`.

### Cursor CLI

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- cursor
```

Launch with `cursor`.

### Gemini API CLI

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- gemini
```

The installer builds Google's Go CLI natively for Android. Use `gemini-api --help` for the installed command list and `gemini-api explore --dry-run` to browse and preview operations. Standard commands such as `generate`, `image`, `analyze` and `models` run directly without starting chat. Configure your API key with `gemini-api auth login` for live requests. See [native commands and image examples](GUIDE.md#native-commands-and-explore).

`gemini-api chat` is an optional Termux extension for interactive conversations, approved workspace edits and Bash commands. Run `gemini-api chat resume` to browse chats saved in the current directory. Use `/sessions` to browse every directory and `/permissions` to control file and Bash access. Each tool action requires approval. Use `/actions` to inspect saved commands and `/compact` to summarize the chat. See the [interactive chat guide](GUIDE.md#interactive-gemini-chat) for model settings, attachments, retries and MCP.

Append `--update`, `--status`, or `--uninstall` after the tool name to manage an installation. To see the tool's options, append `--help`.

## Install from a Git checkout

Install Git with `pkg install git` if needed.

```sh
git clone https://github.com/taxddrop-bit/termux-ia-tools.git
cd termux-ia-tools
```

Review your chosen installer before running it. Keep the repository files together so the launchers can use the shared keyboard and uninstall helpers.

| Tool | Install from the repository | Launch from your project |
| --- | --- | --- |
| Codex | `bash codex/codex-termux-setup` | `codex` / `cdx` |
| Claude Code | `bash claude-code/claude-termux-setup` | `claude` / `cld` |
| Antigravity CLI | `bash antigravity/antigravity-termux-setup` | `antigravity` / `agy` |
| DeepSeek Harness | `bash deepseek/deepseek-termux-setup` | `deepseek` or `dsh web` |
| OpenCode | `bash opencode/opencode-termux-setup` | `opencode` |
| Cursor CLI | `bash cursor/cursor-termux-setup --install` | `cursor` |
| Gemini API CLI | `bash gemini/gemini-termux-setup --install` | `gemini` / `gemini-api` |

If an installed command under `~/.local/bin` is missing from your shell, run this command and add it to your shell startup file.

```sh
export PATH="$HOME/.local/bin:$PATH"
```

To update this checkout, run `git pull` from the repository. See the [guide](GUIDE.md) for updating and uninstalling the tools, and for upstream sources.

## Repository layout

Each tool has its own installer directory. The curl commands above use the same files as a checkout.

| Directory | Contents |
| --- | --- |
| [codex](codex/), [claude-code](claude-code/), [antigravity](antigravity/) | Installers and launcher generation for `cdx`, `cld` and `agy` |
| [deepseek](deepseek/), [opencode](opencode/), [cursor](cursor/) | Installers and runtime adaptations for DeepSeek, OpenCode and Cursor |
| [gemini](gemini/) | Go CLI build script and Python terminal chat |
| [shared](shared/) | Keyboard, history and uninstall helpers |
| [docs](docs/), [tests](tests/), [licenses](licenses/) | Translations, offline tests and third-party licenses |

## License

Copyright © 2026 taxddrop-bit and contributors. The original code and documentation are released under [GNU GPL version 3 only](LICENSE). See the [license and terms index](licenses/README.md) for all seven upstream tools.
