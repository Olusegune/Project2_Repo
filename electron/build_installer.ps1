$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")

if (-not (Test-Path ".\backend\dist\backend_server.exe")) {
  throw "Missing backend/dist/backend_server.exe. Build backend first via backend/build_backend_exe.ps1"
}

npm install
npm run build:win

Write-Host "Build outputs located in dist-electron/"
Write-Host "Portable exe: dist-electron/VictorVerseHeroBuilder.exe"
Write-Host "Installer exe: dist-electron/VictorVerseHeroBuilder-Setup.exe"
