# Basisverzeichnis im aktuellen Verzeichnis definieren
$root = Join-Path -Path (Get-Location) -ChildPath "manufacturing-traceability-platform"

# Alle zu erstellenden Ordner
$directories = @(
    (Join-Path $root "dashboard"),
    (Join-Path $root "pages"),
    (Join-Path $root "components"),
    (Join-Path $root "services"),
    (Join-Path $root "assets")
)

# Alle zu erstellenden Dateien
$files = @(
    (Join-Path $root "Home.py"),
    (Join-Path $root "pages\1_Production_Overview.py"),
    (Join-Path $root "pages\2_Quality_Overview.py"),
    (Join-Path $root "pages\3_Traceability_Search.py"),
    (Join-Path $root "pages\4_Root_Cause_Analysis.py"),
    (Join-Path $root "pages\5_SPC_Dashboard.py"),
    (Join-Path $root "components\kpi_cards.py"),
    (Join-Path $root "components\filters.py"),
    (Join-Path $root "components\charts.py"),
    (Join-Path $root "services\database.py"),
    (Join-Path $root "services\queries.py")
)

# Ordner erstellen
foreach ($dir in $directories) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}

# Dateien erstellen (überschreibt keine bereits vorhandenen Dateien)
foreach ($file in $files) {
    if (-not (Test-Path -LiteralPath $file)) {
        New-Item -ItemType File -Path $file -Force | Out-Null
    }
}

Write-Host "Projektstruktur '$root' wurde erfolgreich erstellt." -ForegroundColor Green