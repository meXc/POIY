# Build POIFinder.exe (one-file Windows executable) from the uv workspace.
# Run from the repo root: pwsh -File build.ps1
if (-not (Test-Path "packages/poi-finder/src/poi_finder/app.py")) {
    Write-Error "Run from the repo root (packages/poi-finder/src/poi_finder/app.py not found)."
    exit 1
}
uv run pyinstaller --onefile --name POIFinder --noconfirm --distpath dist `
    --paths packages/poi-finder/src --paths packages/poi-core/src `
    --hidden-import poi_core `
    --hidden-import PIL.ImageTk `
    --hidden-import PIL._tkinter_finder `
    packages/poi-finder/src/poi_finder/app.py
if ($LASTEXITCODE -eq 0) {
    Write-Host "Built dist/POIFinder.exe (unsigned; antivirus may flag one-file exes)."
}
