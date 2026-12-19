$ErrorActionPreference = "Stop"

$repoRoot = Join-Path $PSScriptRoot "..\.."

$pairs = @(
    @{ Example = Join-Path $repoRoot ".env.example"; Target = Join-Path $repoRoot ".env" },
    @{ Example = Join-Path $repoRoot "backend\.env.example"; Target = Join-Path $repoRoot "backend\.env" }
)

foreach ($pair in $pairs) {
    if (Test-Path $pair.Target) {
        Write-Host "Pomijam $($pair.Target) (juz istnieje)." -ForegroundColor Yellow
        continue
    }

    if (-not (Test-Path $pair.Example)) {
        Write-Warning "Brak $($pair.Example), pomijam."
        continue
    }

    Copy-Item -Path $pair.Example -Destination $pair.Target
    Write-Host "Utworzono $($pair.Target)." -ForegroundColor Green
}
