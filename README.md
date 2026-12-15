# Termux AI Tools

Bash installers for running Codex, Claude Code, Antigravity CLI, DeepSeek Harness, OpenCode, and Cursor CLI on Android with Termux.

[Detailed English guide](GUIDE.md) · [Português (Brasil)](docs/pt-BR.md) · [Español](docs/es.md) · [Français](docs/fr.md)

## Requirements

Use an up-to-date copy of Termux with Bash, internet access, and enough free storage. Claude Code, Antigravity, OpenCode, and Cursor CLI target ARM64. DeepSeek Harness supports ARM64 and x86-64. Codex depends on package availability in your Termux repository.

## Install directly with curl

Copy the command for the tool you want. The installer downloads its own helpers. If Termux does not have curl yet, run `pkg install curl` once.

### Codex

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- codex
```

Launch with `cdx`.

### Claude Code

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- claude
```

Launch with `cld`.

### Antigravity CLI

```sh
curl -fsSL https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/refs/heads/main/install-termux | bash -s -- antigravity
```

Launch with `agy`.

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
| Codex | `bash codex-termux-setup` | `cdx` |
| Claude Code | `bash claude-termux-setup` | `cld` |
| Antigravity CLI | `bash antigravity-termux-setup` | `agy` |
| DeepSeek Harness | `bash deepseek-termux-setup` | `deepseek` or `dsh web` |
| OpenCode | `bash opencode-termux-setup` | `opencode` |
| Cursor CLI | `bash cursor-termux-setup --install` | `cursor` |

If an installed command under `~/.local/bin` is missing from your shell, run this command and add it to your shell startup file.

```sh
export PATH="$HOME/.local/bin:$PATH"
```

To update this checkout, run `git pull` from the repository. See the [guide](GUIDE.md) for updating and uninstalling the tools, and for upstream sources.

## License

This repository currently has no published license. Each upstream product has its own license and terms.
