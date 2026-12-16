#!/data/data/com.termux/files/usr/bin/bash
# Check every bootstrap download using the checkout as a local mirror.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
export checkout=$PWD
stub=$(mktemp -d)
trap 'rm -rf -- "$stub"' EXIT
cat > "$stub/curl" <<'CURL'
#!/data/data/com.termux/files/usr/bin/bash
set -eu
url=${@: -3:1}
file=${url#*/refs/heads/main/}
cp "$checkout/$file" "${!#}"
CURL
chmod +x "$stub/curl"
export PATH="$stub:$PATH"
for script in install-termux */*-setup shared/termux-agent-*; do bash -n "$script"; done
for name in codex cdx claude cld antigravity agy deepseek dsh opencode cursor gemini gemini-api; do
    bash install-termux "$name" --help >/dev/null
    printf 'Verified %s\n' "$name"
done

# Exercise launcher names without touching installed packages or real profiles.
export HOME="$stub/home" TERMUX__HOME="$stub/home" PREFIX="$stub/prefix"
mkdir -p "$HOME/.local/bin" "$PREFIX/bin"
export PATH="$HOME/.local/bin:$PATH"
source shared/termux-agent-command
source shared/termux-agent-keys
printf '#!%s\nprintf "%%s\\n" "$@"\n' "$BASH" > "$stub/target"
chmod +x "$stub/target"
install_agent_command codex "$stub/target"
install_agent_command codex "$stub/target"
args=(resume --model "a b" -- 'literal $x' "it's here" "")
cmp <(codex "${args[@]}") <("$stub/target" "${args[@]}")
remove_agent_command codex "$stub/target"
[[ ! -L $HOME/.local/bin/codex ]]
touch "$HOME/.local/bin/codex"
install_agent_command codex "$stub/target" 2>/dev/null
remove_agent_command codex "$stub/target"
[[ -f $HOME/.local/bin/codex && ! -L $HOME/.local/bin/codex ]]

printf '#!%s\nexit 0\n' "$BASH" > "$PREFIX/bin/termux-reload-settings"
chmod +x "$PREFIX/bin/termux-reload-settings"
sync_cdx_keys show
props=$(termux_properties_file)
grep -Fq '"display":"KEYBOARD"' "$props"
grep -Fq '"macro":"CTRL j","display":"JMP"' "$props"
sed -i 's/"display":"KEYBOARD"/"display":"Teclado"/;s/"JMP"/"Linha"/' "$props"
sync_cdx_keys show
grep -Fq '"display":"JMP"' "$props"
[[ $(wc -l < "$props") == 1 ]]
sync_cdx_keys hide
[[ ! -s $props ]]
echo 'extra-keys = [["CTRL","ESC"]]' > "$props"
cp "$props" "$stub/custom"
sync_cdx_keys show
sync_cdx_keys hide
cmp "$props" "$stub/custom"
echo 'Verified command arguments and key layout migration'

# Compare both DeepSeek names without starting a container or browser.
mkdir -p "$HOME/.local/share/deepseek-harness"
ln -s packages/1.0.0 "$HOME/.local/share/deepseek-harness/current"
sed -n "/^    cat > .*<<'LAUNCHER'$/,/^LAUNCHER$/p" deepseek/deepseek-termux-setup | sed '1d;$d' > "$HOME/.local/bin/dsh"
chmod +x "$HOME/.local/bin/dsh"
ln -s dsh "$HOME/.local/bin/deepseek"
cp "$stub/target" "$stub/proot-distro"
for option in --help --version --no-open --port; do
    deepseek "$option" 3080 > "$stub/full"
    dsh "$option" 3080 > "$stub/short"
    cmp "$stub/full" "$stub/short"
done
deepseek > "$stub/full"
dsh > "$stub/short"
cmp "$stub/full" "$stub/short"
grep -qx web "$stub/full"
echo 'Verified DeepSeek command parity'
