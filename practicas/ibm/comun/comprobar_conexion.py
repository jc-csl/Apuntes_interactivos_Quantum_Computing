"""Comprobar las credenciales de .env y ver los ordenadores cuánticos accesibles SIN gastar cuota.

No envía ningún circuito: solo se conecta, lista los equipos de tu instancia y su cola.

    .venv\\Scripts\\python.exe practicas\\ibm\\comun\\comprobar_conexion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun.ejecucion import conectar_ibm  # noqa: E402

servicio = conectar_ibm()
print("Conexión correcta. Equipos accesibles con tu instancia:")
print(f"  {'Equipo':<20}{'Qubits':>7}{'En cola':>9}  Estado")
for backend in servicio.backends(simulator=False):
    estado = backend.status()
    print(f"  {backend.name:<20}{backend.num_qubits:>7}{estado.pending_jobs:>9}  "
          f"{'operativo' if estado.operational else 'fuera de servicio'}")
print("\nNo se ha enviado ningún trabajo: la cuota no ha cambiado.")
