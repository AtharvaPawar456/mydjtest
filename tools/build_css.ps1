# Rebuild mainapp/static/mainapp/css/site.css from the templates (Task 15).
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$bin = 'tools/bin/tailwindcss.exe'
if (-not (Test-Path $bin)) {
  New-Item -ItemType Directory -Force tools/bin | Out-Null
  Invoke-WebRequest -Uri 'https://github.com/tailwindlabs/tailwindcss/releases/download/v3.4.17/tailwindcss-windows-x64.exe' -OutFile $bin
}
try { python tools/collect_db_classes.py } catch { Write-Warning "could not refresh DB class safelist; using the existing one" }
& $bin -c tools/tailwind.config.js -i tools/tailwind.input.css -o mainapp/static/mainapp/css/site.css --minify
