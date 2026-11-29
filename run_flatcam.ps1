$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $root '.venvqt6\Scripts\python.exe'
$entry = Join-Path $root 'FlatCAM.py'

if (-not (Test-Path -LiteralPath $python)) {
    Write-Error "Không tìm thấy Python environment: $python"
    exit 1
}

if (-not (Test-Path -LiteralPath $entry)) {
    Write-Error "Không tìm thấy file chạy: $entry"
    exit 1
}

Set-Location -LiteralPath $root
& $python $entry @args
exit $LASTEXITCODE
