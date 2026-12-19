#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
scripts_dir="$script_dir/scripts"

usage() {
    echo "Usage: $0 {quality-backend|quality-frontend|quality|cleanup-backend|cleanup-frontend|cleanup|dev-backend|dev-frontend|docker-up|docker-down|docker-logs|docker-migrate|docker-reset|env-setup} [args...]"
    exit 1
}

[ $# -ge 1 ] || usage

cmd="$1"
shift

case "$cmd" in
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
        "$scripts_dir/docker/up.sh"
        ;;
    docker-down)
        "$scripts_dir/docker/down.sh"
        ;;
    docker-logs)
        "$scripts_dir/docker/logs.sh" "$@"
        ;;
    docker-migrate)
        "$scripts_dir/docker/migrate.sh"
        ;;
    docker-reset)
        "$scripts_dir/docker/reset.sh"
        ;;
    env-setup)
        "$scripts_dir/docker/env-setup.sh"
        ;;
    *)
        usage
        ;;
esac
