prefix=${PREFIX:-/data/data/com.termux/files/usr}
termux_home=${TERMUX__HOME:-$HOME}

termux_properties_file() {
    local properties=$termux_home/.termux/termux.properties
    if [[ ! -e $properties && ! -L $properties && -f $termux_home/.config/termux/termux.properties ]]; then
        properties=$termux_home/.config/termux/termux.properties
    fi
    realpath -m -- "$properties"
}

sync_cdx_keys() (
    local mode=$1 properties previous shift_layout layout staged=''
    local first_keys='extra-keys = [[{"key":"KEYBOARD","display":"Teclado"},"ESC","/",{"key":"-","popup":"|"},"HOME","UP","END","PGUP"],["TAB","CTRL",'
    local last_keys='"ALT","LEFT","DOWN","RIGHT","PGDN"]]'
    properties=$(termux_properties_file) || return
    previous=$first_keys$last_keys
    shift_layout=$first_keys'"SHIFT",'$last_keys
    layout=$first_keys'{"macro":"CTRL j","display":"Linha"},'$last_keys

    if [[ $mode == hide && ! -f $properties ]]; then
        return 0
    fi

    mkdir -p -- "${properties%/*}" || return
    staged=$(mktemp "$properties.XXXXXX") || return
    trap 'rm -f -- "$staged"' EXIT
    if [[ -f $properties ]]; then
        awk -v old="$previous" -v shift="$shift_layout" -v current="$layout" '
            $0 != old && $0 != shift && $0 != current
        ' "$properties" > "$staged" || return
        chmod --reference="$properties" -- "$staged" || return
    fi
    if [[ $mode == show ]] && ! grep -Eq '^[[:blank:]]*extra-keys([[:blank:]=:]|$)' "$staged"; then
        printf '%s\n' "$layout" >> "$staged" || return
    fi
    if ! cmp -s -- "$staged" "$properties"; then
        mv -fT -- "$staged" "$properties" || return
        "$prefix/bin/termux-reload-settings"
    fi
)

run_with_cdx_keys() {
    local state=$prefix/tmp/cdx-keys-$UID lock active result
    if ! mkdir -p -m 700 -- "$state" ||
        ! { exec {lock}> "$state/update.lock" {active}> "$state/active.lock"; } ||
        ! flock -x "$lock" || ! flock -s "$active"; then
        "$@"
        return $?
    fi
    sync_cdx_keys show || printf 'Não foi possível atualizar as teclas extras do Termux.\n' >&2
    flock -u "$lock"

    trap "if flock -x $lock; then
              flock -u $active
              if flock -xn $active; then sync_cdx_keys hide || :; fi
          fi" EXIT
    trap 'exit 129' HUP
    trap 'exit 143' TERM
    "$@" {active}>&- {lock}>&-
    result=$?
    return "$result"
}

