param(
    [ValidateRange(1, 65535)]
    [int]$Port = 6379
)

$ErrorActionPreference = 'Stop'
$projectPath = Split-Path -Parent $PSScriptRoot
$toolsPath = Join-Path $projectPath '.tools'
$archivePath = Join-Path $toolsPath 'redis-8.12.1.zip'
$extractPath = Join-Path $toolsPath 'redis'
$serverPath = Join-Path $extractPath 'Redis-8.12.1-Windows-x64-msys2\redis-server.exe'
$dataPath = Join-Path $projectPath '.redis-data'
$downloadUrl = 'https://github.com/redis-windows/redis-windows/releases/download/8.12.1/Redis-8.12.1-Windows-x64-msys2.zip'
$expectedHash = '4483FE095A9C72F1F2CDED83E219A35E24D54EDD2B5E36B25474823B5BA92723'

# Portable community build. No Windows service is installed.
if (-not (Test-Path -LiteralPath $serverPath)) {
    New-Item -ItemType Directory -Force -Path $toolsPath | Out-Null
    if (-not (Test-Path -LiteralPath $archivePath)) {
        Invoke-WebRequest -Uri $downloadUrl -OutFile $archivePath
    }
    $actualHash = (Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash
    if ($actualHash -ne $expectedHash) {
        throw 'Redis archive SHA256 mismatch.'
    }
    Expand-Archive -LiteralPath $archivePath -DestinationPath $extractPath -Force
}

New-Item -ItemType Directory -Force -Path $dataPath | Out-Null
Push-Location -LiteralPath $dataPath
try {
    & $serverPath --bind 127.0.0.1 --port $Port --appendonly yes --dir .
    if ($LASTEXITCODE -ne 0) {
        throw "Redis exited with code $LASTEXITCODE"
    }
}
finally {
    Pop-Location
}
