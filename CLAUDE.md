# Apuntes_interactivos_Quantum_Computing

Apuntes de introducción a la computación cuántica para el aula (CFGS ASIR, Centro San Luis). Autor: Juan Carlos San Román Otegi.
El plan completo, las tablas comparativas y las fases de trabajo están en [PLANIFICACION.md](PLANIFICACION.md): **léelo antes de cambiar nada**.

## Línea del curso
- «Un problema QUBO, tres máquinas»: el ejemplo A/B (beneficio 3 frente a 2) recorre todo el curso y termina con Max-Cut en un IBM real.
- **D-Wave**: solo simulación (dimod), como base para aprender QUBO.
- **Fujitsu**: solo explicación. DADK no es pública: no se instala ni se copia nada de `D:\quantum_fujitsu_dadk-tutorial\Tutorial (fujitsu)` (licencia Fujitsu), ni el token de GitLab.
- **IBM**: simulación y real (plan Open de cada alumno). Es el eje de las prácticas porque es el único con ejecución real gratuita.
- IBM parte del mismo QUBO de dimod: QUBO → Ising (x = (1 − z)/2) → Pauli (Z, X) → circuito QAOA → transpilación.
- Estilo: analogías, simuladores, gráficos y práctica; nada de física compleja.
- Lo reutilizado de `D:\quantum_annealing_dwave_dimod` (antes `quantum_computing`) lleva la nota de coautoría de J. Corrales (proyecto ANNEALING, CC BY-NC-SA).

## Entorno
- Python 3.12, un solo `.venv` en la raíz: `.\preparar_entorno.ps1` o `.venv\Scripts\python.exe -m pip install -r requirements.txt`.
- Todo se ejecuta desde la raíz: `.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py`.
- `practicas/ibm/comun/ejecucion.py` lee `.env` de la raíz del repo (`RAIZ_PROYECTO = parents[3]`).
- Nunca ejecutes en un IBM real (`--ibm` / `MODO = ibm`) sin pedirlo: consume la cuota del usuario.
