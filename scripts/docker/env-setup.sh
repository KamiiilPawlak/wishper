#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$script_dir/../.."

copy_if_missing() {
    local example="$1"
    local target="$2"

    if [ -f "$target" ]; then
        echo "Pomijam $target (juz istnieje)."
        return
    fi

    if [ ! -f "$example" ]; then
        echo "Brak $example, pomijam." >&2
        return
    fi

    cp "$example" "$target"
    echo "Utworzono $target."
}

copy_if_missing "$repo_root/.env.example" "$repo_root/.env"
copy_if_missing "$repo_root/backend/.env.example" "$repo_root/backend/.env"
