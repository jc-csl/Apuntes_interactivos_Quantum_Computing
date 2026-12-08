#!/usr/bin/env bash
# Crea (o repara) el entorno virtual .venv del proyecto e instala las dependencias.
# Para Codespaces, Linux y macOS. En Windows usa preparar_entorno.ps1.
#
# Uso (desde cualquier carpeta):
#   bash preparar_entorno.sh            crea .venv si no existe e instala requirements.txt
#   bash preparar_entorno.sh --aer      además instala qiskit-aer (modo simulador_ruido)
#   bash preparar_entorno.sh --recrear  borra .venv y lo crea de nuevo desde cero
#
# Después, los ejercicios se ejecutan con:
#   .venv/bin/python practicas/ibm/hello_world/hello_world.py
#   .venv/bin/python practicas/ibm/tsp/viajero_qaoa.py
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$RAIZ"

AER=0
RECREAR=0
for argumento in "$@"; do
    case "$argumento" in
        --aer) AER=1 ;;
        --recrear) RECREAR=1 ;;
        -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
        *) echo "Opción desconocida: $argumento (usa --aer, --recrear o --help)"; exit 1 ;;
    esac
done

# Python 3.10 o superior; se prefiere 3.12, la versión con la que se preparó el proyecto.
PYTHON=""
for candidato in python3.12 python3.13 python3.11 python3.10 python3 python; do
    if command -v "$candidato" >/dev/null 2>&1 &&
       "$candidato" -c 'import sys, venv, ensurepip; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
        PYTHON="$candidato"
        break
    fi
done
if [ -z "$PYTHON" ]; then
    echo "ERROR: no se encontró Python 3.10 o superior con los módulos venv y ensurepip."
    echo "       En Debian/Ubuntu: sudo apt install python3-venv"
    exit 1
fi
echo "Python elegido: $("$PYTHON" --version) ($(command -v "$PYTHON"))"

# Un .venv creado en Windows (Scripts/ en lugar de bin/) o a medias (sin pip) no sirve.
if [ -d .venv ] && ! .venv/bin/python -m pip --version >/dev/null 2>&1; then
    echo "El .venv existente no es válido en este sistema (¿creado en Windows o incompleto?); se recrea."
    RECREAR=1
fi
if [ "$RECREAR" -eq 1 ] && [ -d .venv ]; then
    echo "Borrando .venv ..."
    rm -rf -- "$RAIZ/.venv"
fi
if [ ! -x .venv/bin/python ]; then
    echo "Creando el entorno virtual .venv ..."
    "$PYTHON" -m venv .venv
fi

echo "Instalando dependencias de requirements.txt ..."
.venv/bin/python -m pip install --quiet --upgrade pip
.venv/bin/python -m pip install --quiet -r requirements.txt
if [ "$AER" -eq 1 ]; then
    echo "Instalando qiskit-aer (simulación con ruido) ..."
    .venv/bin/python -m pip install --quiet qiskit-aer
fi

echo
.venv/bin/python - <<'EOF'
import importlib
for modulo in ("qiskit", "qiskit_ibm_runtime", "matplotlib", "scipy", "dotenv", "ipykernel", "qiskit_aer"):
    try:
        version = getattr(importlib.import_module(modulo), "__version__", "instalado")
        print(f"  {modulo:<20} {version}")
    except ImportError:
        print(f"  {modulo:<20} no instalado" + ("  (opcional: --aer)" if modulo == "qiskit_aer" else ""))
EOF
echo
if [ ! -f .env ]; then
    echo "Aviso: no existe .env. Solo hace falta para ejecutar en IBM:  cp .env.example .env"
fi
echo "Entorno listo. Prueba:  .venv/bin/python practicas/ibm/hello_world/hello_world.py"
echo "En VS Code, elige el intérprete/kernel .venv/bin/python para los notebooks."
