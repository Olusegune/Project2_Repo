param(
  [string]$PythonExe = "python"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

& $PythonExe -m pip install -r requirements.txt pyinstaller
& $PythonExe -m PyInstaller --noconfirm --onefile --name backend_server --paths .. app.py

Write-Host "Built backend exe at backend/dist/backend_server.exe"
