#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$script_dir/../.."

cd "$repo_root"
docker compose up -d --build --wait

echo ""
echo "Stack gotowy:"
echo "  Backend (Swagger): http://localhost:8000/docs"
echo "  Frontend:          http://localhost:5173"
