# Proje iskeletini oluşturur (yalnızca eksik klasör/dosyaları ekler, var olanlara dokunmaz).
# Kullanım:  powershell -ExecutionPolicy Bypass -File scripts/scaffold.ps1

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

# Klasörler
$folders = @(
    "app",
    "config",
    "docs",
    "docs_untracked",
    "query",
    "scripts",
    "src",
    "tests"
)

foreach ($folder in $folders) {
    if (-not (Test-Path $folder)) {
        New-Item -ItemType Directory -Force -Path $folder | Out-Null
        Write-Host "[+] Klasör oluşturuldu: $folder" -ForegroundColor Green
    }
}

# Temel Dosyalar
$files = @(
    ".dockerignore",
    ".env.example",
    ".env.prod.example",
    ".gitattributes",
    ".gitignore",
    "Dockerfile",
    "README.md",
    "requirements.txt",
    "setup.py"
)

foreach ($file in $files) {
    if (-not (Test-Path $file)) {
        New-Item -ItemType File -Path $file | Out-Null
        Write-Host "[+] Dosya oluşturuldu: $file" -ForegroundColor Cyan
    }
}
