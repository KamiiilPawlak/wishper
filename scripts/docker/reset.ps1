$ErrorActionPreference = "Stop"

$repoRoot = Join-Path $PSScriptRoot "..\.."

Write-Warning "To usunie wolumeny (baza, cache whisper/nltk, node_modules itd.) i odbuduje stack od zera."
$confirmation = Read-Host "Kontynuowac? (t/N)"
if ($confirmation -notin @("t", "T", "tak", "y", "Y", "yes")) {
    Write-Host "Przerwano." -ForegroundColor Yellow
    exit 0
}

Push-Location $repoRoot
try {
    docker compose down -v
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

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
