#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
assembler="$script_dir/src/assembler.py"

if command -v py >/dev/null 2>&1; then
    exec py -3 -X utf8 "$assembler" "$@"
fi
if command -v python3 >/dev/null 2>&1; then
    exec python3 -X utf8 "$assembler" "$@"
fi
if command -v python >/dev/null 2>&1; then
    exec python -X utf8 "$assembler" "$@"
fi

printf 'Требуется Python 3.\n' >&2
exit 127
