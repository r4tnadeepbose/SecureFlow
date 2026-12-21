# SecureFlow - PowerShell Security Scanner
# Replaces `make` on Windows. Run individual scans or all at once.

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$repoRoot = Split-Path -Parent $scriptDir
$scriptsDir = "$repoRoot\scripts"
$pythonScripts = "C:\Users\boser\AppData\Local\Python\pythoncore-3.15-64\Scripts"

# Add Python Scripts to PATH for this session
$env:PATH = "$pythonScripts;$env:PATH"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  SecureFlow Security Scanner (Windows)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Convert repo root to forward slashes for Python compatibility
$repoRootFwd = $repoRoot.Replace("\", "/")

function Invoke-SecretScan {
    Write-Host "`n[1/3] Secret Scan (Gitleaks-style)" -ForegroundColor Yellow
    python "$scriptsDir\scan-secrets.py" --ci
}

function Invoke-Sast {
    Write-Host "`n[2/3] SAST Scan (Semgrep)" -ForegroundColor Yellow
    & "$pythonScripts\semgrep.exe" --config "$repoRoot\security\semgrep\rules.yml" --error "$repoRoot\06-Application-Security/"
}

function Invoke-IacScan {
    Write-Host "`n[3/3] IaC Scan (Checkov)" -ForegroundColor Yellow
    $tfDir = "$repoRootFwd/03-IaC/terraform"
    $checkovCfg = "$repoRootFwd/03-IaC/terraform/checkov.yaml"
    python -c @"
import sys
sys.argv = ['checkov', '-d', '$tfDir', '-c', '$checkovCfg', '--framework', 'terraform']
from checkov.main import Checkov
sys.exit(Checkov().run())
"@
}

function Invoke-All {
    $failed = $false

    Write-Host "`n>>> Running all security scans..." -ForegroundColor Cyan

    Write-Host "`n[1/3] Secret Scan" -ForegroundColor Yellow
    python "$scriptsDir\scan-secrets.py" --ci
    if ($LASTEXITCODE -ne 0) { $failed = $true }

    Write-Host "`n[2/3] SAST Scan" -ForegroundColor Yellow
    & "$pythonScripts\semgrep.exe" --config "$repoRoot\security\semgrep\rules.yml" --error "$repoRoot\06-Application-Security/"
    if ($LASTEXITCODE -ne 0) { $failed = $true }

    Write-Host "`n[3/3] IaC Scan" -ForegroundColor Yellow
    $tfDir = "$repoRootFwd/03-IaC/terraform"
    $checkovCfg = "$repoRootFwd/03-IaC/terraform/checkov.yaml"
    python -c @"
import sys
sys.argv = ['checkov', '-d', '$tfDir', '-c', '$checkovCfg', '--framework', 'terraform']
from checkov.main import Checkov
sys.exit(Checkov().run())
"@
    if ($LASTEXITCODE -ne 0) { $failed = $true }

    Write-Host "`n========================================" -ForegroundColor Cyan
    if ($failed) {
        Write-Host "RESULT: ONE OR MORE SCANS FAILED (security issues found)" -ForegroundColor Red
    } else {
        Write-Host "RESULT: ALL SCANS PASSED" -ForegroundColor Green
    }
    Write-Host "========================================`n" -ForegroundColor Cyan
}

# Parse arguments
$command = $args[0] -replace "--",""

switch ($command) {
    "secrets" { Invoke-SecretScan }
    "sast"    { Invoke-Sast }
    "iac"     { Invoke-IacScan }
    "all"     { Invoke-All }
    default {
        Write-Host "`nUsage: .\scripts\run-scans.ps1 <secrets|sast|iac|all>"
        Write-Host "  secrets - Scan for hardcoded passwords/keys"
        Write-Host "  sast    - Semgrep SAST scan"
        Write-Host "  iac     - Checkov IaC scan"
        Write-Host "  all     - Run all three scans`n"
    }
}
