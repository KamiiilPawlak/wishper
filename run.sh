#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
scripts_dir="$script_dir/scripts"

usage() {
    echo "Usage: $0 {quality-backend|quality-frontend|quality|cleanup-backend|cleanup-frontend|cleanup|dev-backend|dev-frontend|docker-up}"
    exit 1
}

[ $# -eq 1 ] || usage

case "$1" in
    quality-backend)
        "$scripts_dir/backend/quality-tools.sh"
        ;;
    quality-frontend)
        "$scripts_dir/frontend/quality-tools.sh"
        ;;
    quality)
        "$scripts_dir/backend/quality-tools.sh"
        "$scripts_dir/frontend/quality-tools.sh"
        ;;
    cleanup-backend)
        "$scripts_dir/backend/cleanup.sh"
        ;;
    cleanup-frontend)
        "$scripts_dir/frontend/cleanup.sh"
        ;;
    cleanup)
        "$scripts_dir/backend/cleanup.sh"
        "$scripts_dir/frontend/cleanup.sh"
        ;;
    dev-backend)
        "$scripts_dir/backend/dev.sh"
        ;;
    dev-frontend)
        "$scripts_dir/frontend/dev.sh"
        ;;
    docker-up)
        "$scripts_dir/docker-up.sh"
        ;;
    *)
        usage
        ;;
esac
