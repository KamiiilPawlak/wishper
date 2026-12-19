$ErrorActionPreference = "Stop"

$repoRoot = Join-Path $PSScriptRoot "..\.."

Push-Location $repoRoot
try {
    docker compose exec backend uv run alembic upgrade head
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
finally {
    Pop-Location
}
