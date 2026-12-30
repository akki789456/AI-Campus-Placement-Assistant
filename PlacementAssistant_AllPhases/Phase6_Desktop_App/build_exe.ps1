# Build PlacementAssistant.exe (Windows PowerShell):  .\build_exe.ps1
# Output: backend\dist\PlacementAssistant.exe  (+ a copy of your .env next to it)
Set-Location "$PSScriptRoot\backend"
if (-not (Test-Path "venv")) { python -m venv venv }
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-desktop.txt pyinstaller
pyinstaller --noconfirm --onefile --windowed --name PlacementAssistant `
  --add-data "..\frontend;frontend" `
  --add-data "app\data;app\data" `
  --collect-submodules uvicorn `
  --collect-data pdfminer `
  --collect-submodules webview `
  --collect-submodules google.genai `
  desktop.py
if (Test-Path ".env") { Copy-Item .env dist\.env -Force }
Write-Host "`nDone: $PSScriptRoot\backend\dist\PlacementAssistant.exe" -ForegroundColor Green
Write-Host "Keep .env in the same folder as the .exe for AI features." -ForegroundColor Yellow
