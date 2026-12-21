# SecureFlow - Windows local security scan runner
# Produces JSON reports in ./reports for the security gate.

param(
  [ValidateSet('secrets','sast','iac','all')]
  [string]$Scan = 'all'
)

$ErrorActionPreference = 'Stop'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$repoRoot = Split-Path -Parent $scriptDir
$reports = Join-Path $repoRoot 'reports'
$pythonScripts = "C:\Users\boser\AppData\Local\Python\pythoncore-3.15-64\Scripts"
$env:PATH = "$pythonScripts;$env:PATH"
New-Item -ItemType Directory -Force -Path $reports | Out-Null

function Run-Secrets {
  Write-Host "`n[1/4] Secret scan" -ForegroundColor Yellow
  python "$repoRoot\scripts\scan-secrets.py" --path "$repoRoot" --report "$reports\gitleaks-results.json"
  if ($LASTEXITCODE -ne 0) { $script:failed = $true }
}

function Run-SAST {
  Write-Host "`n[2/4] SAST (Semgrep)" -ForegroundColor Yellow
  & "$pythonScripts\semgrep.exe" --config "$repoRoot\security\semgrep\rules.yml" --json --output "$reports\semgrep-results.json" "$repoRoot\application" "$repoRoot\06-Application-Security"
  if ($LASTEXITCODE -ne 0) { $script:failed = $true }
}

function Run-IaC {
  Write-Host "`n[3/4] IaC (Checkov)" -ForegroundColor Yellow
  $tfDir = ($repoRoot + '\terraform')
  $out = Join-Path $reports 'checkov-results.json'
  python -c "import sys,json; sys.argv=['checkov','-d',r'$tfDir','--framework','terraform','-o','json']; from checkov.main import Checkov; Checkov().run()" 2>$null | python -c "import sys; s=sys.stdin.read(); i=s.find('{'); open(r'$out','w',encoding='utf-8').write(s[i:] if i>=0 else s)" 
  if (-not (Test-Path $out) -or ((Get-Item $out).Length -lt 2)) { $script:failed = $true }
}

function Run-Gate {
  Write-Host "`n[4/4] Security gate" -ForegroundColor Yellow
  python "$repoRoot\scripts\security_gate.py" --policy "$repoRoot\security\policies\security-policy.local.yml" --reports "$reports" --build local
  if ($LASTEXITCODE -ne 0) { $script:failed = $true }
}

$failed = $false
switch ($Scan) {
  'secrets' { Run-Secrets }
  'sast'    { Run-SAST }
  'iac'     { Run-IaC }
  'all'     { Run-Secrets; Run-SAST; Run-IaC; Run-Gate }
}

Write-Host ""
if ($failed) { Write-Host "RESULT: FAILED (findings or gate block)" -ForegroundColor Red; exit 1 }
Write-Host "RESULT: PASSED" -ForegroundColor Green
