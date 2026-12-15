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
for name in codex claude antigravity deepseek opencode cursor gemini; do
    bash install-termux "$name" --help >/dev/null
    printf 'Verified %s\n' "$name"
done
