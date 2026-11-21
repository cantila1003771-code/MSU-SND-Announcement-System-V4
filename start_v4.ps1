<#
MSU SND V4 local development helper (MySQL Server, 127.0.0.1:3308).
Usage after reviewing the README:
  .\start_v4.ps1 -Initialize   # first run after applying this update
  .\start_v4.ps1               # subsequent runs

Do not commit or share database passwords. The password is requested each run,
and kept only in this PowerShell process for the Django server.
#>
param([switch]$Initialize)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = '.\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) {
    Write-Error 'Virtual environment missing. Create it with: py -m venv .venv (then install requirements.txt)'
    exit 1
}
$env:DJANGO_DEBUG = '1'
$env:MYSQL_DATABASE = 'msu_snd_announcement_db'
$env:MYSQL_USER = 'msu_snd'
$env:MYSQL_HOST = '127.0.0.1'
$env:MYSQL_PORT = '3308'
$securePassword = Read-Host 'Enter MySQL msu_snd password (hidden)' -AsSecureString
$credential = [System.Net.NetworkCredential]::new('msu_snd', $securePassword)
$env:MYSQL_PASSWORD = $credential.Password
try {
    & $python manage.py check
    if ($LASTEXITCODE -ne 0) { throw 'Django system check failed.' }
    if ($Initialize) {
        & $python manage.py migrate
        if ($LASTEXITCODE -ne 0) { throw 'Migration failed. No reset or deletion was attempted.' }
        & $python manage.py seed_categories
        if ($LASTEXITCODE -ne 0) { throw 'Category initialization failed.' }
    }
    Write-Host 'Running MSU SND V4 on http://127.0.0.1:8000/ (Ctrl+C to stop)'
    & $python manage.py runserver
} finally {
    Remove-Item Env:MYSQL_PASSWORD -ErrorAction SilentlyContinue
}
