# Starts the app locally and opens a free Cloudflare quick tunnel.
# The public link works only while this window stays open.
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    throw "Create the virtual environment first: python -m venv .venv"
}

$tools = Join-Path $root ".tools"
$cloudflared = Join-Path $tools "cloudflared.exe"
if (-not (Test-Path $cloudflared)) {
    New-Item -ItemType Directory -Force $tools | Out-Null
    Write-Host "Downloading cloudflared..."
    Invoke-WebRequest `
        "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" `
        -OutFile $cloudflared
}

$listening = Get-NetTCPConnection -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) {
    Write-Host "Starting the app on port 5000..."
    Start-Process -FilePath $python `
        -ArgumentList "-m", "flask", "--app", "web_app.app", "run", "--port", "5000" `
        -WorkingDirectory $root
    Start-Sleep -Seconds 3
}

Write-Host ""
Write-Host "Starting a free public tunnel. Keep this window open."
Write-Host "Copy the https://...trycloudflare.com link printed below."
Write-Host ""
& $cloudflared tunnel --url http://127.0.0.1:5000 --no-autoupdate
