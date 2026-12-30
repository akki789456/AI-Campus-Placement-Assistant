# Run the DESKTOP APP (Windows PowerShell):  .\run_app.ps1
Set-Location "$PSScriptRoot\backend"
if (-not (Test-Path "venv")) { python -m venv venv }
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-desktop.txt
if (-not (Test-Path ".env")) {
    $key = Read-Host "Paste your Groq key (gsk_...) or Gemini key (AIza...), or press Enter to run without AI"
    if ($key -like "gsk_*")      { "GROQ_API_KEY=$key"   | Set-Content -Encoding ascii .env }
    elseif ($key -like "AIza*")  { "GEMINI_API_KEY=$key" | Set-Content -Encoding ascii .env }
}
python desktop.py
