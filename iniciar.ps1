[CmdletBinding()]
param(
    [int]$Puerto = 8000,
    [switch]$Reinstalar
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$Raiz = Split-Path -Parent $MyInvocation.MyCommand.Path
$Entorno = Join-Path $Raiz '.venv'
$PythonEntorno = Join-Path $Entorno 'Scripts\python.exe'
$Requisitos = Join-Path $Raiz 'requirements.txt'

Set-Location -LiteralPath $Raiz

function Buscar-Python {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        return @($python.Source)
    }

    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        return @($py.Source, '-3')
    }

    throw 'No se encontró Python 3. Instálalo desde https://www.python.org/downloads/'
}

if (-not (Test-Path -LiteralPath $PythonEntorno)) {
    Write-Host 'Creando el entorno virtual .venv...' -ForegroundColor Cyan
    $PythonBase = Buscar-Python
    if ($PythonBase.Count -eq 1) {
        & $PythonBase[0] -m venv $Entorno
    }
    else {
        & $PythonBase[0] $PythonBase[1] -m venv $Entorno
    }
}

if (-not (Test-Path -LiteralPath $PythonEntorno)) {
    throw 'No se pudo crear el entorno virtual.'
}

$MarcaInstalacion = Join-Path $Entorno '.requirements-installed'
$DebeInstalar = $Reinstalar -or
    -not (Test-Path -LiteralPath $MarcaInstalacion) -or
    ((Get-Item -LiteralPath $Requisitos).LastWriteTimeUtc -gt
     (Get-Item -LiteralPath $MarcaInstalacion).LastWriteTimeUtc)

if ($DebeInstalar) {
    Write-Host 'Instalando dependencias...' -ForegroundColor Cyan
    & $PythonEntorno -m pip install --upgrade pip
    & $PythonEntorno -m pip install -r $Requisitos
    if ($LASTEXITCODE -ne 0) {
        throw 'Falló la instalación de dependencias.'
    }
    New-Item -ItemType File -Path $MarcaInstalacion -Force | Out-Null
}

$Url = "http://127.0.0.1:$Puerto"
$ComandoNavegador = @"
`$url = '$Url'
for (`$intento = 0; `$intento -lt 60; `$intento++) {
    try {
        Invoke-WebRequest -Uri "`$url/api/health" -UseBasicParsing -TimeoutSec 1 | Out-Null
        Start-Process `$url
        exit 0
    }
    catch {
        Start-Sleep -Milliseconds 500
    }
}
"@

Write-Host "Iniciando VIGÍA en $Url" -ForegroundColor Green
Write-Host 'Pulsa Ctrl+C para detener el servidor.' -ForegroundColor DarkGray

# Este ayudante espera a que FastAPI responda antes de abrir el navegador.
Start-Process powershell.exe `
    -WindowStyle Hidden `
    -ArgumentList @('-NoProfile', '-Command', $ComandoNavegador) | Out-Null

& $PythonEntorno -m uvicorn backend.main:app `
    --host 127.0.0.1 `
    --port $Puerto `
    --reload

