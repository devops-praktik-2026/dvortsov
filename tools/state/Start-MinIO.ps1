[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
function Test-DockerItem {
    param([string]$Kind, [string]$Name)
    $ErrorActionPreference = 'Continue'
    & docker $Kind inspect $Name *> $null
    return ($LASTEXITCODE -eq 0)
}
$env:AWS_ACCESS_KEY_ID = 'praktikum'
$minioSecret = Read-Host 'MinIO training password (at least 8 characters)' -AsSecureString
$passwordPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($minioSecret)
try { $env:AWS_SECRET_ACCESS_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($passwordPointer) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($passwordPointer) }
if ($env:AWS_SECRET_ACCESS_KEY.Length -lt 8) { throw 'Password must contain at least 8 characters.' }
$env:MINIO_ROOT_USER = $env:AWS_ACCESS_KEY_ID
$env:MINIO_ROOT_PASSWORD = $env:AWS_SECRET_ACCESS_KEY
if (Test-DockerItem container praktikum-state) {
    Write-Host 'Existing container: enter its original password. This script does not reset it.'
    docker start praktikum-state
    if ($LASTEXITCODE -ne 0) { throw 'Cannot start MinIO.' }
} else {
    if (-not (Test-DockerItem image praktikum-minio:2025-04-22)) {
        docker build -t praktikum-minio:2025-04-22 (Join-Path $PSScriptRoot 'minio-image')
        if ($LASTEXITCODE -ne 0) { throw 'Cannot build MinIO image.' }
    }
    docker volume create praktikum-state-data
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create MinIO volume.' }
    docker run -d --name praktikum-state `
        -p 127.0.0.1:9000:9000 -p 127.0.0.1:9001:9001 `
        --env MINIO_ROOT_USER --env MINIO_ROOT_PASSWORD `
        -v praktikum-state-data:/data `
        praktikum-minio:2025-04-22 server /data --console-address ':9001'
    if ($LASTEXITCODE -ne 0) { throw 'Cannot create MinIO container.' }
}
Write-Host 'Open http://127.0.0.1:9001 and create bucket praktikum-state.'
