#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$script_dir/../.."

echo "UWAGA: to usunie wolumeny (baza, cache whisper/nltk, node_modules itd.) i odbuduje stack od zera." >&2
read -r -p "Kontynuowac? (t/N) " confirmation
case "$confirmation" in
    t|T|tak|y|Y|yes) ;;
    *)
        echo "Przerwano."
        exit 0
        ;;
esac

cd "$repo_root"
docker compose down -v
docker compose up -d --build --wait

echo ""
echo "Stack gotowy:"
echo "  Backend (Swagger): http://localhost:8000/docs"
echo "  Frontend:          http://localhost:5173"
