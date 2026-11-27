# Geliştirme ortamını kurar: .venv + paket (düzenlenebilir) + test bağımlılıkları, sonra testleri çalıştırır.
# Kullanım:  powershell -ExecutionPolicy Bypass -File scripts/setup_dev.ps1

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv")) {
    python -m venv .venv
    Write-Host "[+] .venv oluşturuldu" -ForegroundColor Green
}

& .venv\Scripts\python -m pip install --upgrade pip | Out-Null
& .venv\Scripts\python -m pip install -e ".[dev]"
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    Write-Host "[+] .env, .env.example'dan kopyalandı" -ForegroundColor Cyan
}

& .venv\Scripts\python -m pytest -q
Write-Host ""
Write-Host "Hazır. Siteyi açmak için:  .venv\Scripts\turkciv serve" -ForegroundColor Green
Write-Host "Veriyi yeniden üretmek için: .venv\Scripts\turkciv build" -ForegroundColor Green
