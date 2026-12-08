# Fujitsu · código DADK de referencia (solo lectura)

Estos ficheros **no se ejecutan en el curso**: la librería DADK tiene licencia de Fujitsu, no es pública y no está en `requirements.txt`. Se leen en la unidad 7 para compararlos con el mismo ejemplo A/B en dimod (`practicas/dwave/ejercicio1_beneficio.py`).

| Fichero | Qué muestra |
|---|---|
| `mejor_beneficio_cpu.py` | El QUBO A/B con `Term` y `QUBOSolverCPU` (el Digital Annealer emulado en la CPU) |
| `mejor_beneficio_dav4.py` | El **mismo** QUBO; solo cambia el solver: `QUBOSolverDAv4` (máquina real) |
| `submit.sh` | Trabajo de Slurm que lo lanza en el clúster: `sbatch submit.sh` |

Código propio del profesorado (repositorio `quantum_fujitsu_dadk-tutorial`). No incluye nada del tutorial oficial de Fujitsu.
