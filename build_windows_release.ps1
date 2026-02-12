param(
  [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot

Write-Host "[1/2] Building backend executable..."
Set-Location (Join-Path $RepoRoot "backend")
.\build_backend_exe.ps1 -PythonExe $PythonExe

Write-Host "[2/2] Building Windows installer + portable exe..."
Set-Location (Join-Path $RepoRoot "electron")
.\build_installer.ps1

Set-Location $RepoRoot
Write-Host "Release complete. Artifacts in dist-electron/"
