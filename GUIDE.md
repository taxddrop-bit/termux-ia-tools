# Termux AI Tools guide

[Quick start](README.md) · [Português (Brasil)](docs/pt-BR.md) · [Español](docs/es.md) · [Français](docs/fr.md)

## Install and launch

Follow the [quick start](README.md), then open your project directory and run its launcher. Some installers download source code and build dependencies locally. Check network access, memory, and free storage before starting a source build. Sign in through the tool's own flow and check the provider's access requirements.

| Tool | Termux integration and first use | Official sources |
| --- | --- | --- |
| Codex | Installs the Termux package and creates `cdx`. Use `cdx resume --all` to reopen a conversation. Review your active permission mode and folder trust when opening a project. | [OpenAI Codex](https://github.com/openai/codex), [Termux package recipe](https://github.com/termux/termux-packages/tree/master/packages/codex) |
| Claude Code | Installs Anthropic's npm distribution for ARM64 Linux and opens it through the Termux compatibility environment. Run `cld --version` to check the CLI, `cld mcp list` to list MCP servers, and `cld` for interactive use. | [Anthropic npm package](https://www.npmjs.com/package/@anthropic-ai/claude-code), [Claude Code setup](https://code.claude.com/docs/en/setup) |
| Antigravity CLI | Runs Google's official installer and makes `agy` available from `~/.local/bin`. The script can configure a browser bridge for Google sign-in. | [Antigravity CLI documentation](https://antigravity.google/docs/cli/install), [Google installer](https://antigravity.google/cli/install.sh) |
| DeepSeek Harness | Runs in a dedicated `deepseek-harness` container managed by `proot-distro`. Launch from your project folder using `deepseek` or `dsh web`, then use the local browser URL. The container's `/root` is separate from the Termux home. Use `dsh --help` for available modes. | [DeepSeek Harness source](https://github.com/deepseek-ai/deepseek-harness), [official npm package](https://www.npmjs.com/package/@deepseek-ai/dsh) |
| OpenCode | Builds the terminal UI from source or adapts the published ARM64 musl package. Run `opencode` in your project directory. | [OpenCode source](https://github.com/anomalyco/opencode), [OpenCode documentation](https://opencode.ai/docs/) |

The shared `termux-agent-keys` helper supports the interactive launchers where configured. **Teclado** opens the Android keyboard, and **Linha** sends `Ctrl+J` for a newline. The helper restores the previous Termux key layout on exit when possible.

## Update

Run these commands from the repository folder. Close the tool before updating it.

| Tool | Update the installation |
| --- | --- |
| Codex | `bash codex-termux-setup --update` |
| Claude Code | `bash claude-termux-setup` |
| Antigravity CLI | `bash antigravity-termux-setup` |
| DeepSeek Harness | `bash deepseek-termux-setup --update` |
| OpenCode | `bash opencode-termux-setup --update` |

DeepSeek and OpenCode also accept `--source` to build from upstream source and `--package` to use the published package. For Codex, DeepSeek, and OpenCode, use `--status` to inspect the installation and `--help` to list the options in your checkout.

## Uninstall

This checkout exposes an uninstall command for Codex. Close active Codex sessions before running it.

```sh
bash codex-termux-setup --uninstall
```

The script asks you to type `APAGAR`. Confirming removes the managed installation and the default `~/.codex` directory, including saved sessions, settings, skills, and sign-in data. Back up anything you want to keep before confirming. Check the corresponding installer before removing another tool or deleting its data manually.

## Troubleshooting

1. Confirm your architecture with `uname -m` and verify that Termux is up to date.
2. Run the installer with Bash and check the first error. For a failed build, check free storage and memory.
3. For a command lookup error, check `PATH` and try opening a new Termux session.
4. For sign-in or model access errors, check the provider's documentation and available account entitlements.
5. Remove tokens, API keys, local web URLs containing tokens, and private paths from logs before filing an issue.

These scripts adapt upstream distributions for Termux. Review their actions and download URLs before running them. This repository is independent of the upstream projects.
