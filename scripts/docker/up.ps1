$ErrorActionPreference = "Stop"

$repoRoot = Join-Path $PSScriptRoot "..\.."

Push-Location $repoRoot
try {
    docker compose up -d --build --wait
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host ""
    Write-Host "Stack gotowy:" -ForegroundColor Green
    Write-Host "  Backend (Swagger): http://localhost:8000/docs"
    Write-Host "  Frontend:          http://localhost:5173"
}
finally {
    Pop-Location
}
