# Ejercicios extra · D-Wave / dimod (simulación)

Ejercicios de ampliación con el mismo método del curso: QUBO escrito con `dimod` y resuelto con el
recocido simulado de D-Wave (`SimulatedAnnealingSampler`). No usan ningún ordenador cuántico real ni cuenta.

| Script | Problema | Óptimo esperado |
|---|---|---|
| `ejercicio_mochila_dimod.py` | Mochila: material para un armario de red de capacidad 5 (restricción ≤ con bits de holgura) | Switch + Punto de acceso + Cableado = 15 |
| `ejercicio_tsp_dimod.py` | Viajante (TSP) de 4 ciudades, 16 variables | Distancia 14 (A→B→C→D→A) |
| `max_cut_n_nodos_original.py` | Max-Cut de N nodos sobre un grafo aleatorio, con dibujo | Depende del grafo generado |

## Cómo ejecutarlos

1. Prepara el entorno una sola vez, desde la raíz del proyecto: `.\preparar_entorno.ps1` (Linux/macOS: `./preparar_entorno.sh`).
2. Ejecuta cada script desde la raíz del proyecto:

   ```powershell
   .\.venv\Scripts\python.exe ejercicios_extra_dwave_dimod\ejercicio_mochila_dimod.py
   .\.venv\Scripts\python.exe ejercicios_extra_dwave_dimod\ejercicio_tsp_dimod.py
   .\.venv\Scripts\python.exe ejercicios_extra_dwave_dimod\max_cut_n_nodos_original.py
   ```

   En Linux/macOS: `.venv/bin/python ejercicios_extra_dwave_dimod/<script>.py`.

3. Max-Cut es interactivo: pide el número de nodos (Enter = 10). Guarda el dibujo en `png/` y espera Enter para cerrarlo.

El recocido es aleatorio: si no sale el óptimo, vuelve a ejecutarlo o sube `num_reads`.
