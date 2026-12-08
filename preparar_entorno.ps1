<#
Crea (o repara) el entorno virtual .venv del proyecto e instala las dependencias.
Para Windows (PowerShell). En Codespaces, Linux y macOS usa preparar_entorno.sh.

Uso, desde la carpeta raíz del proyecto:
  .\preparar_entorno.ps1             crea .venv si no existe e instala requirements.txt
  .\preparar_entorno.ps1 -Aer        además instala qiskit-aer (modo simulador_ruido)
  .\preparar_entorno.ps1 -Recrear    borra .venv y lo crea de nuevo desde cero

Si Windows bloquea la ejecución de scripts, lánzalo así (solo afecta a esta ejecución):
  powershell -ExecutionPolicy Bypass -File .\preparar_entorno.ps1

Después, los ejercicios se ejecutan con:
  .\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py
  .\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py
#>
param(
    [switch]$Aer,
    [switch]$Recrear
)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
$Venv = Join-Path $PSScriptRoot ".venv"
$PythonVenv = Join-Path $Venv "Scripts\python.exe"

function Invoke-Comprobado {
    param([string]$Programa, [string[]]$Argumentos)
    & $Programa @Argumentos
    if ($LASTEXITCODE -ne 0) { throw "Falló: $Programa $($Argumentos -join ' ')" }
}

# Python 3.10 o superior; se prefiere 3.12 (lanzador py), la versión del proyecto.
$Python = $null
$Candidatos = @(@("py", "-3.12"), @("py", "-3.13"), @("py", "-3.11"), @("py", "-3"), @("python"))
foreach ($c in $Candidatos) {
    $exe = $c[0]
    $extra = @($c | Select-Object -Skip 1)
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
    & $exe @extra -c "import sys, venv, ensurepip; sys.exit(0 if sys.version_info >= (3, 10) else 1)" 2>$null
    if ($LASTEXITCODE -eq 0) { $Python = $c; break }
}
if (-not $Python) {
    Write-Host "ERROR: no se encontró Python 3.10 o superior." -ForegroundColor Red
    Write-Host "       Instálalo desde https://www.python.org/downloads/ (marca 'Add python.exe to PATH')."
    exit 1
}
$PyExe = $Python[0]
$PyArgs = @($Python | Select-Object -Skip 1)
Write-Host "Python elegido: $(& $PyExe @PyArgs --version)"

# Un .venv creado en Linux/Codespaces (con bin/ en lugar de Scripts\) no sirve aquí.
if (Test-Path $Venv) {
    $valido = $false
    if (Test-Path $PythonVenv) {
        & $PythonVenv -m pip --version *> $null
        $valido = ($LASTEXITCODE -eq 0)
    }
    if (-not $valido) {
        Write-Host "El .venv existente no es válido en Windows (¿creado en Linux o incompleto?); se recrea."
        $Recrear = $true
    }
}
if ($Recrear -and (Test-Path $Venv)) {
    Write-Host "Borrando .venv ..."
    Remove-Item -LiteralPath $Venv -Recurse -Force
}
if (-not (Test-Path $PythonVenv)) {
    Write-Host "Creando el entorno virtual .venv ..."
    Invoke-Comprobado $PyExe ($PyArgs + @("-m", "venv", ".venv"))
}

Write-Host "Instalando dependencias de requirements.txt ..."
Invoke-Comprobado $PythonVenv @("-m", "pip", "install", "--quiet", "--upgrade", "pip")
Invoke-Comprobado $PythonVenv @("-m", "pip", "install", "--quiet", "-r", "requirements.txt")
if ($Aer) {
    Write-Host "Instalando qiskit-aer (simulación con ruido) ..."
    Invoke-Comprobado $PythonVenv @("-m", "pip", "install", "--quiet", "qiskit-aer")
}

Write-Host ""
$Comprobacion = @'
import importlib
for modulo in ("qiskit", "qiskit_ibm_runtime", "matplotlib", "scipy", "dotenv", "ipykernel", "qiskit_aer"):
    try:
        version = getattr(importlib.import_module(modulo), "__version__", "instalado")
        print(f"  {modulo:<20} {version}")
    except ImportError:
        print(f"  {modulo:<20} no instalado" + ("  (opcional: -Aer)" if modulo == "qiskit_aer" else ""))
'@
& $PythonVenv -c $Comprobacion
Write-Host ""
if (-not (Test-Path (Join-Path $PSScriptRoot ".env"))) {
    Write-Host "Aviso: no existe .env. Solo hace falta para ejecutar en IBM:  Copy-Item .env.example .env"
}
Write-Host "Entorno listo. Prueba:  .\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py"
Write-Host "En VS Code, elige el intérprete/kernel .venv\Scripts\python.exe para los notebooks."
