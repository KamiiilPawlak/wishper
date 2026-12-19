
param(
    [Parameter(Position = 0, Mandatory = $true)]
    [ValidateSet("quality-backend", "quality-frontend", "quality", "cleanup-backend", "cleanup-frontend", "cleanup", "dev-backend", "dev-frontend", "docker-up", "docker-down", "docker-logs", "docker-migrate", "docker-reset", "env-setup", "venv", "venv-stop")]
    [string]$Command
)

$ErrorActionPreference = "Stop"
$scriptsDir = Join-Path $PSScriptRoot "scripts"

function Invoke-QualityBackend {
    & (Join-Path $scriptsDir "backend\quality-tools.ps1")
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Invoke-QualityFrontend {
    & (Join-Path $scriptsDir "frontend\quality-tools.ps1")
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Invoke-CleanupBackend {
    & (Join-Path $scriptsDir "backend\cleanup.ps1")
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Invoke-CleanupFrontend {
    & (Join-Path $scriptsDir "frontend\cleanup.ps1")
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

function Invoke-VenvActivate {
    $activateScript = Join-Path $PSScriptRoot "backend\.venv\Scripts\Activate.ps1"
    if (-not (Test-Path $activateScript)) {
        Write-Error "Nie znaleziono $activateScript. Uruchom 'uv sync' w backend/, aby utworzyc .venv."
        exit 1
    }
    & $activateScript
    Write-Host "Backend .venv aktywowane ($env:VIRTUAL_ENV)." -ForegroundColor Green
}

function Invoke-VenvDeactivate {
    if (Get-Command deactivate -ErrorAction SilentlyContinue) {
        deactivate
        Write-Host "Backend .venv deaktywowane." -ForegroundColor Yellow
    }
    else {
        Write-Warning "Brak aktywnego venv w tej sesji."
    }
}

switch ($Command) {
    "quality-backend" { Invoke-QualityBackend }
    "quality-frontend" { Invoke-QualityFrontend }
    "quality" {
        Invoke-QualityBackend
        Invoke-QualityFrontend
    }
    "cleanup-backend" { Invoke-CleanupBackend }
    "cleanup-frontend" { Invoke-CleanupFrontend }
    "cleanup" {
        Invoke-CleanupBackend
        Invoke-CleanupFrontend
    }
    "dev-backend" { & (Join-Path $scriptsDir "backend\dev.ps1") }
    "dev-frontend" { & (Join-Path $scriptsDir "frontend\dev.ps1") }
    "docker-up" { & (Join-Path $scriptsDir "docker\up.ps1") }
    "docker-down" { & (Join-Path $scriptsDir "docker\down.ps1") }
    "docker-logs" { & (Join-Path $scriptsDir "docker\logs.ps1") }
    "docker-migrate" { & (Join-Path $scriptsDir "docker\migrate.ps1") }
    "docker-reset" { & (Join-Path $scriptsDir "docker\reset.ps1") }
    "env-setup" { & (Join-Path $scriptsDir "docker\env-setup.ps1") }
    "venv" { Invoke-VenvActivate }
    "venv-stop" { Invoke-VenvDeactivate }
}
