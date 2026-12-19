param(
    [Parameter(Position = 0)]
    [string]$Service
)

$ErrorActionPreference = "Stop"

$repoRoot = Join-Path $PSScriptRoot "..\.."

Push-Location $repoRoot
try {
    if ($Service) {
        docker compose logs -f $Service
    }
    else {
        docker compose logs -f
    }
}
finally {
    Pop-Location
}
