# Termux AI Tools

Bash installers for running Codex, Claude Code, Antigravity CLI, DeepSeek Harness, OpenCode, and Cursor CLI on Android with Termux.

[Detailed English guide](GUIDE.md) · [Português (Brasil)](docs/pt-BR.md) · [Español](docs/es.md) · [Français](docs/fr.md)

## Requirements

Use an up-to-date copy of Termux with Bash, internet access, and enough free storage. Claude Code, Antigravity, OpenCode, and Cursor CLI target ARM64. DeepSeek Harness supports ARM64 and x86-64. Codex depends on package availability in your Termux repository.

## Install directly with curl

If curl is missing, run `pkg install curl`. In the same Termux session, download the shared helpers first. Keep them alongside the installer so you can run it again later.

```sh
setup_dir="$HOME/.local/share/termux-ia-installers"
base_url="https://raw.githubusercontent.com/taxddrop-bit/termux-ia-tools/main"
mkdir -p "$setup_dir" &&
curl -fsSL "$base_url/termux-agent-keys" -o "$setup_dir/termux-agent-keys" &&
curl -fsSL "$base_url/termux-agent-uninstall" -o "$setup_dir/termux-agent-uninstall"
```

Run the block for the tool you want. Each block downloads one installer and runs it after the download succeeds.

### Codex

```sh
curl -fsSL "$base_url/codex-termux-setup" -o "$setup_dir/codex-termux-setup" &&
bash "$setup_dir/codex-termux-setup" --install
```

Launch with `cdx`.

### Claude Code

```sh
curl -fsSL "$base_url/claude-termux-setup" -o "$setup_dir/claude-termux-setup" &&
bash "$setup_dir/claude-termux-setup" --install
```

Launch with `cld`.

### Antigravity CLI

```sh
curl -fsSL "$base_url/antigravity-termux-setup" -o "$setup_dir/antigravity-termux-setup" &&
bash "$setup_dir/antigravity-termux-setup" --install
```

Launch with `agy`.

### DeepSeek Harness

```sh
curl -fsSL "$base_url/deepseek-termux-setup" -o "$setup_dir/deepseek-termux-setup" &&
bash "$setup_dir/deepseek-termux-setup" --install
```

Launch with `deepseek`.

### OpenCode

```sh
curl -fsSL "$base_url/opencode-termux-setup" -o "$setup_dir/opencode-termux-setup" &&
bash "$setup_dir/opencode-termux-setup" --install
```

Launch with `opencode`.

### Cursor CLI

```sh
curl -fsSL "$base_url/cursor-termux-setup" -o "$setup_dir/cursor-termux-setup" &&
bash "$setup_dir/cursor-termux-setup" --install
```

Launch with `cursor`.

Run the saved installer with `--update`, `--status`, or `--uninstall`. To refresh the installer itself, repeat its curl command. If your launcher is missing from PATH, see the shell setup below.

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
