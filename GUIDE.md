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
| Cursor CLI | Adapts the official Linux ARM64 release for Termux. Run `cursor` from your project. To reopen a saved chat, use `cursor --resume=CHAT_ID`. | [Cursor CLI](https://cursor.com/cli), [official release installer](https://cursor.com/install) |
| Gemini API CLI | Builds the official Go source for Android. Run `gemini-api auth login` for API-key setup or browse native commands with `gemini-api explore --dry-run`. Chat is optional. | [Google Gemini API CLI](https://github.com/google-gemini/gemini-api-cli) |

The shared `termux-agent-keys` helper supports the interactive launchers where configured. **KEYBOARD** opens the Android keyboard, and **JMP** sends `Ctrl+J` for a newline. The helper restores the previous Termux key layout on exit when possible.

## Inspect saved Codex actions

Run `cdx actions` in another Termux session to open a read-only list from the most recently updated local Codex session. Pass a session ID with `cdx actions ID` to choose a specific conversation. Use arrows and Enter or tap an entry. Press Escape to go back or q to close. The viewer reads recorded tool calls and outputs under `CODEX_HOME/sessions`. It cannot recover missing or truncated output. It runs separately from the native Codex screen and never executes recorded commands.

## Update

Run these commands from the repository folder. Close the tool before updating it.

| Tool | Update the installation |
| --- | --- |
| Codex | `bash codex/codex-termux-setup --update` |
| Claude Code | `bash claude-code/claude-termux-setup --update` |
| Antigravity CLI | `bash antigravity/antigravity-termux-setup --update` |
| DeepSeek Harness | `bash deepseek/deepseek-termux-setup --update` |
| OpenCode | `bash opencode/opencode-termux-setup --update` |
| Cursor CLI | `bash cursor/cursor-termux-setup --update` |
| Gemini API CLI | `bash gemini/gemini-termux-setup --update` |

DeepSeek and OpenCode also accept `--source` to build from upstream source and `--package` to use the published package. Use `--status` to inspect the installation and `--help` to list the options in your checkout.

## Uninstall

Close active terminal sessions first. From the checkout, run the command for the installed tool.

```sh
bash codex/codex-termux-setup --uninstall
bash claude-code/claude-termux-setup --uninstall
bash antigravity/antigravity-termux-setup --uninstall
bash deepseek/deepseek-termux-setup --uninstall
bash opencode/opencode-termux-setup --uninstall
bash cursor/cursor-termux-setup --uninstall
bash gemini/gemini-termux-setup --uninstall
```

Choose **1** to remove the program and retain local user data, **2** to remove the program and delete the listed data after typing `DELETE`, or **0** to cancel. Option 2 also deletes DeepSeek's dedicated Debian container, including files stored inside it. OpenCode stops its managed background service after confirmation. DeepSeek asks before stopping sessions in its container.

## Cursor CLI on Termux

Cursor uses `~/.local/share/cursor-termux` for releases and `~/.local/state/cursor-termux` for its default profile. The launcher uses the Termux temporary directory for persistent chats and limits automatic skill discovery to Cursor's own skill catalog. Run `bash cursor/cursor-termux-setup --launcher-only` to refresh the launcher without downloading a release again. The separate Grok CLI has its own sign-in and chats and can still be opened with `grok` if installed.

## Gemini API CLI on Termux

The launcher uses the official `gemini-api` command. The installer compiles the release for Android using the Termux Go toolchain. The guided API-key setup uses `termux-open-url` to open Google AI Studio. Termux without a desktop keyring saves credentials in the CLI configuration at `~/.config/gemini-api/config.yaml`. Use `gemini-api whoami` to inspect the active credential source and `gemini-api auth logout` to clear the stored credential.

### Native commands and Explore

The launcher forwards every command except the top-level `chat` extension to the compiled [Google Gemini API CLI](https://github.com/google-gemini/gemini-api-cli). The Go client handles authentication, models, generation, media, file operations and the interactive explorer directly. These commands do not start the Python chat or use its approval menus. Review any files you choose to upload. Available commands vary by CLI release. Live access depends on the project, model and quota.

```sh
gemini-api --help
gemini-api explore --dry-run
gemini-api generate "Hello from Termux" --dry-run
gemini-api image --help
gemini-api image sky --dry-run
```

In Explore, press `/` to search, use the arrows to highlight an operation and press Enter to select it. For example, select `models get` and enter a model ID such as `gemini-4-hydrogen`. The explorer hands off one operation and returns to the shell. Examples are suggestions. Selecting a command does not supply its example arguments. A missing required field such as `base_agent` belongs to the selected operation. Check that operation's help or select a different one.

Use `gemini-api explore` without `--dry-run` only when ready to run the selected operation. A dry run previews the request locally and cannot verify quota or model access.

#### Image inputs and errors

To preview an edit, replace `sky.jpg` with an existing image. For a follow-up edit, use the actual API interaction ID returned by an earlier image request. A local chat session ID cannot substitute for it.

```sh
gemini-api image "Make the sky stormy" --input ./sky.jpg --dry-run
gemini-api image "Make the sky stormy" --previous-interaction-id "${IMAGE_ID:?Set IMAGE_ID to the previous image interaction ID}" --dry-run
```

- `flag needs an argument` means the option has no value. For a new image, omit the entire option.
- HTTP 429 with **0 requests per day** means that model has no free allowance for this project. Waiting for a reset will still leave a zero allowance. Check [AI Studio limits](https://aistudio.google.com/rate-limit) for an eligible image model or plan. A successful text request does not establish image access.

### Interactive Gemini chat

Run `gemini-api chat` in Termux. This project adds a Python curses chat to Google's API client. The upstream `gemini-api explore` command browses individual API operations. A pipe or a dumb terminal selects a basic line mode without the interactive features below.

The terminal formats headings, emphasis, lists, links and fenced code blocks. Consecutive tool actions appear as a compact group. Press Ctrl+T or run `/transcript` to inspect commands, output and file changes. Use PgUp or PgDn to scroll and Escape to return to the bottom. While a request is pending, Ctrl+T opens its approval preview instead. Tap a group or enter `/actions` for a list of individual actions. Tap a line or press Enter to inspect its recorded details. Left and right switch actions, Escape goes back and q closes the viewer. Touch support depends on the terminal. This view never approves or runs a command.

The installer compiles Google's Go client for Android. Python runs the local interactive interface, manages sessions and approvals, and invokes the compiled client for API requests. The model runs remotely. Chat messages are rendered as terminal text. Code blocks are never executed by the renderer.

Press `/` to see commands, use the arrows and Enter to select, and press Escape to close a menu. Alt+Enter adds a line. Ctrl+C cancels a pending generation. The default model is `gemini-3.5-flash-lite`. Availability, limits and charges depend on your API project and the selected model.

| Command | Action |
| --- | --- |
| `/models`, `/thinking` | Choose a model or a [documented reasoning level](https://aistudio.google.com/docs/thinking). Unknown models use automatic reasoning. |
| `/retry`, `/fallback` | Resend an unanswered prompt on the current model or switch to Flash-Lite and resend. |
| `/sessions`, `/rename TITLE`, `/new` | Filter saved chats, rename the current one or start a separate chat. |
| `/context`, `/id` | Inspect the settings, last reported usage and local or remote IDs. |
| `/fork`, `/export` | Branch a conversation or save completed text turns as Markdown under `~/.config/gemini-api/exports/`. |
| `/system TEXT` | Set system instructions. Use `/system reset` to clear them. |
| `/temperature 0.5`, `/top_p 0.9`, `/tokens 1024` | Set sampling and output limits. Use `reset` instead of a number to remove an override. |
| `/search` | Toggle Google Search grounding. This may incur extra charges. |
| `/attach PATH` | Queue one UTF-8 text file, PDF, image, audio or video up to 8 MiB. Clear it with `/attach off`. Supported formats depend on the model. |

### API requests and approval

One prompt can require multiple generation requests. Approval happens locally. The client asks Gemini to group independent actions, reviews each separately and sends one result batch linked to the existing interaction. Dependent steps may require more requests. The task timer spans approval waits. The HTTP timer restarts for each request.

- `/context` shows generation attempts for the current or last task, including retries. This local counter excludes model metadata and manual summaries. It cannot determine remaining project quota.
- `/budget 2` allows two generation attempts per prompt or explicit retry in this chat. Once reached, the client pauses before the next request. Already approved actions may have run. Use `/retry` to continue with the saved results. `/budget off` restores the default without a local cap.
- Quota errors stop automatic retries. Check the [AI Studio usage dashboard](https://aistudio.google.com/rate-limit) for the project's actual limits.

Each generation has a 300-second HTTP timeout. Use `/timeout 600` to change it for this session (30–900 seconds) or `/timeout reset`. The model limits in the header describe capacity. Use `/context` for reported usage. The chat uses the advertised output limit when available unless you set a lower cap with `/tokens`. A higher cap can allow longer, more expensive responses. The chat retries temporary overload once after three seconds. A timeout requires a manual retry because the server might already have processed the first request. A rejected thinking level triggers one attempt with automatic reasoning.

The interactive client saves plain text, settings, interaction IDs, action records, summaries, pinned notes and the latest unanswered prompt in `~/.config/gemini-api/chats.sqlite3`. Use `gemini-api chat --resume latest` or `gemini-api chat --resume ID` to reopen a session. New launches without these flags open a blank chat. Sessions created before this feature have no local transcript. An upstream interaction ID can still continue a conversation while Google retains it.

Requests use server-side storage. Changing models or system instructions, branching, or recovering from an expired interaction replays recent complete text turns within a conservative budget of up to 768,000 UTF-8 bytes, reduced for smaller models. Replayed input counts toward usage. Ordinary history replay excludes attachments and raw tool output. After you approve sharing a complete batch of results, the chat saves those results and the interaction ID until the next response. If a request times out, reopen the same chat and use `/retry` to resend that batch without executing commands again. If the interaction expired or exceeded its context, the chat can include a bounded excerpt of that approved batch in a fresh request. Older interrupted sessions can only recover recorded outcomes. Reattach files when needed. Uninstall option 2 removes the local database, exports and configuration. It does not delete server-side interactions.

### Saved work and context

New actions are saved during the turn, including approved file operations, reviewed command results, errors and available progress messages. The local database can contain sensitive command lines, file contents and output. It is private to the Termux environment and unencrypted. Discarded Bash and MCP output is excluded. Previous versions did not save tool records. Closing a chat does not preserve a running process, carry approvals over or restart actions.

- `/compact` requests a summary using the current model. This uses API quota. The request includes conversation excerpts, pinned notes and brief action outcomes. The client keeps the previous context if the request fails.
- `/compact local` compacts offline using selected text excerpts. Automatic local compaction runs before the next message at 85% of reported model capacity or when local replay overflows. It keeps up to four recent complete exchanges verbatim within a smaller budget, summarizes earlier turns using excerpts and retains the original transcript. On a context length rejection the client tries a fresh context once. A network timeout does not trigger compaction.
- `/pin TEXT` replaces the session note. Use `/pin reset` to clear it. Use `/memory` to inspect notes and the summary.
- `/context` shows the directory, mode, saved actions, failures, compacted turns, replayable turns and last API usage.
- On model changes and local recovery the chat includes the summary, pinned notes, recent text and short action outcomes. The model can propose a keyword search using `recall_chat` in Ask each time mode. Review the excerpts before sharing. Summaries can omit details. The original chat stays available for review.

### Workspace and permissions

Start `gemini-api chat` from your project directory. Use `/pwd` to inspect the session directory and `/permissions` to change the tools available to Gemini. Each proposed action requires a separate approval, including each entry in a batch. Select with the arrows and press Enter. **Approve once** is first and initially selected. Enter approves the displayed action. Press ↓ then Enter to deny. Use PgUp and PgDn to read long previews. Escape hides the preview while keeping the action paused. Ctrl+T opens it again. Denial skips that action and discards the rest of the batch. Previously approved changes remain in place.

| Mode | Tools available for approval |
| --- | --- |
| Ask each time (default) | Files, Bash and explicitly connected MCP tools |
| Files only | List, read, create directories, create and edit UTF-8 files |
| Read only | List directories and read UTF-8 files |
| Chat only | No local tools |

The chat waits locally while approval is pending. For a batch, the client collects the approved results before continuing the same interaction with Gemini. If the service is busy during this step, the automatic retry resends the results without repeating local actions.

Approving a file operation also sends its result to Gemini, including any requested file contents. Built-in file tools require paths under the session directory and reject symbolic links and parent traversal. File creation can create missing parent directories. Edits replace one exact, unique match. You can still select a file yourself with `/attach`.

Review the **entire Bash command**, including chained commands, before approving it. Bash starts in the saved directory, runs without a sandbox and has Termux access to files outside the project and the network. Each command runs in a fresh, noninteractive shell with a 60-second default timeout. Longer builds can request up to 600 seconds. Review the time limit along with the command. Use Ctrl+C to stop it. A second prompt controls whether to send its output to Gemini. Discarding output cannot undo an approved command. Tools depend on function calling support in the selected model.

Run `gemini-api chat resume` without an ID to open the current directory’s chat picker. Type to filter by title or model. Select a row with the arrow keys and press Enter. The most recently updated chat appears first. Escape opens a fresh prompt. The interactive `/resume` command uses the session directory. Use `/sessions` for every directory, including legacy chats without a saved path. With redirected output, `gemini-api chat resume` lists IDs, models and titles for the current directory.

Command results include the working directory, duration, exit status and separate stdout and stderr. A nonzero status is reported to the model as a tool error. Long logs show their beginning and end. Gemini can request additional pages with `read_command_output`, each subject to approval. The client retains up to four long logs in memory. The 4 MiB output limit may stop a running process or truncate oversized output.

You can open `/permissions` (or `/permission`), `/help` and other menus while reviewing an action. Browsing leaves it pending. Incompatible changes require confirmation before discarding requests. Ctrl+T returns to the review and preserves draft input. Check `/context` for action and failure counts for the open chat.

After `exit`, `/exit` or Ctrl+C at an idle prompt, the terminal prints `gemini-api chat resume SESSION_ID` for the saved chat. Running that command restores the history, workspace path and permission mode. Older chats without a saved path use the directory where you reopen them. Use `/new` to start another chat in the launch directory. Local tool approvals expire after each action.

### Local MCP tools

Create `~/.config/gemini-api/mcp.json` with a trusted stdio server. Replace the example path with your server's entry point.

```json
{
  "mcpServers": {
    "example": {
      "command": "node",
      "args": ["/absolute/path/to/server.js"]
    }
  }
}
```

Run `/mcp` to list configured servers and `/mcp example` to launch one. The program runs immediately with Termux permissions and can access local files. Its tool definitions go to Gemini with the next request. Review the proposed tool and arguments before selecting **Approve once**. Review the result before selecting **Share output**. You can also press Escape and enter `/approve`, `/share` or `/deny`. Tool results are limited to 32,000 characters. One server can be connected at a time. Multiple tool calls are reviewed sequentially. Use `/mcp off` to disconnect. Servers do not start automatically on resume.

The dry run performs local validation. Live requests require Google Gemini API credentials and access to the model or feature you select. The CLI is an API client with an interactive explorer. It can expose its bundled skill to a coding agent through the upstream `install-skill` command.

## Troubleshooting

1. Confirm your architecture with `uname -m` and verify that Termux is up to date.
2. Run the installer with Bash and check the first error. For a failed build, check free storage and memory.
3. For a command lookup error, check `PATH` and try opening a new Termux session.
4. For sign-in or model access errors, check the provider's documentation and available account entitlements.
5. Remove tokens, API keys, local web URLs containing tokens, and private paths from logs before filing an issue.

These scripts adapt upstream distributions for Termux. Review their actions and download URLs before running them. This repository is independent of the upstream projects.
