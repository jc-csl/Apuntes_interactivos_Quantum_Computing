# Planificación · Apuntes de introducción a la computación cuántica (ASIR)

**Autor:** Juan Carlos San Román Otegi · Centro San Luis
**Módulo:** Cloud, IoT and Quantum Computing · CFGS ASIR
**Repositorio:** `D:\Apuntes_interactivos_Quantum_Computing` · GitHub (público): https://github.com/jc-csl/Apuntes_interactivos_Quantum_Computing · Web: https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/

Fuentes que se reutilizan (todas en `D:\`):

| Repositorio | Qué aporta | Cómo se usa |
|---|---|---|
| `quantum_annealing_dwave_dimod` (antes `quantum_computing`; privado) | Web con modo presentación, analogías, animaciones, simuladores, QUBO explicado (ejemplo A/B) y ejercicios con dimod | **Base del curso**. Se copia y amplía. Nota de coautoría: J. Corrales (proyecto ANNEALING, CC BY-NC-SA) |
| `quantum_fujitsu_dadk-tutorial` | Manuales y ejercicios propios con DADK (CPU y DAv4) | **Solo teoría y código para leer**. No se instala DADK. No se copia `Tutorial (fujitsu)/` (licencia Fujitsu) ni el token de GitLab |
| `quantumibm` | Scripts Qiskit (Bell, Max-Cut, TSP), ruido FakeFez, credenciales `.env`, ejecuciones reales en `ibm_fez` | Prácticas de puertas, en simulación y **en real** |

---

## 1. Idea del curso: un problema, tres máquinas

Un problema de optimización se escribe **una sola vez** como QUBO. Después se le entrega a tres tipos de máquina, y cada una lo resuelve a su manera:

```
                    1 Datos → 2 Variables → 3 Objetivo → 4 Restricción → 5 H (QUBO)
                                                   │   (idéntico en las tres)
            ┌──────────────────────────────────────┼──────────────────────────────────────┐
   6a D-Wave (dimod)                     6b Fujitsu (DADK)                       6c IBM (Qiskit · QAOA)
   annealing cuántico                    annealing digital                       puertas cuánticas
   ▶ SIMULACIÓN en clase                 📖 SOLO EXPLICACIÓN                       ▶ SIMULACIÓN + ▶ REAL
            └──────────────────────────────────────┼──────────────────────────────────────┘
                                         7 Interpretar y comparar
```

Recorrido didáctico:
1. Conceptos con analogías y simuladores web.
2. QUBO con el ejemplo A/B (beneficio 3 frente a 2).
3. El mismo ejemplo A/B resuelto en D-Wave en simulación.
4. Fujitsu: «lo mismo con otra librería» (solo se explica).
5. Traducir el QUBO al idioma de IBM: QUBO → Ising → Pauli → circuito.
6. A/B en IBM: simulación y real.
7. **Max-Cut final en un IBM real**, con la tabla comparativa.

---

## 2. Tablas comparativas (contenido de la unidad «Tres máquinas»)

### 2.1 Tipo de ordenador

| | **D-Wave Advantage / Advantage2** | **Fujitsu Digital Annealer** | **IBM Quantum System Two (Heron)** |
|---|---|---|---|
| Familia | Annealer **cuántico** | Annealer **digital**, inspirado en la cuántica | Ordenador cuántico **universal de puertas** |
| ¿Es cuántico? | Sí | **No**: chip digital clásico (CMOS) que imita el annealing | Sí |
| Unidad de cálculo | Qubit superconductor (5.000+ en Advantage; 4.400+ en Advantage2) | Bit digital (decenas de miles; *verificar cifra DAv4*) | Qubit superconductor tipo transmon (156 en Heron r2) |
| Conectividad | Limitada (cada qubit con 15–20 vecinos): el problema se «incrusta» con *cadenas* de qubits | **Todos con todos** | Limitada (*heavy-hex*, 2–3 vecinos): el compilador añade puertas SWAP |
| Temperatura | ~15 mK (criostato) | Temperatura ambiente | ~15 mK (criostato) |
| Idioma nativo | Ising (h, J) | QUBO (polinomio binario) | Circuitos de puertas (operadores de Pauli) |
| Para qué sirve | Optimización | Optimización | **Cualquier algoritmo cuántico**: optimización (QAOA), química, Grover, Shor… |
| Principal problema | Ruido, cadenas rotas | Precisión de los coeficientes | **Ruido y decoherencia (era NISQ)**: cuantas más puertas, más error |
| Acceso | Nube (Leap) | Nube o clúster (en nuestro caso: VPN + SSH + Slurm) | Nube IBM Quantum Platform (**plan Open gratuito**, con cuota mensual) |
| ¿Ejecución real **sin coste**? | ✗ No: solo la simulación es gratuita; la QPU real exige cuenta Leap de pago | ✗ No: el DA real requiere contrato o acceso institucional | ✅ **Sí**: cada alumno crea su plan Open gratuito y ejecuta en una QPU real |
| ¿Software público? | ✅ Sí (Ocean, libre) | ✗ **No del todo**: la librería DADK se distribuye bajo licencia de Fujitsu, no es pública → no se usa ni en simulación | ✅ Sí (Qiskit, libre) |
| **En este curso** | ▶ Simulación (base para aprender QUBO) | 📖 Solo explicación | ▶ Simulación + ▶ **Real** → **eje de las prácticas** |

> **Por qué las prácticas se centran en IBM.** Es la única de las tres máquinas que permite una **ejecución real gratuita** con un plan Open creado por cada alumno. D-Wave y Fujitsu solo ofrecen sin coste el modelo de simulación, y en el caso de Fujitsu ni siquiera eso es abierto, porque la librería DADK no es completamente pública. Por eso:
> - **D-Wave** se usa en simulación para *aprender a formular QUBO*: su librería es libre y está muy bien explicada.
> - **Fujitsu** se *explica* para conocer el annealing digital, sin instalar nada.
> - **IBM** lleva el mismo QUBO hasta un ordenador cuántico real.

### 2.2 Librería y simulador

| | **D-Wave Ocean (dimod)** | **Fujitsu DADK** | **IBM Qiskit (QAOA)** |
|---|---|---|---|
| Licencia | Libre (Apache 2.0), `pip install` | Propietaria (Fujitsu): **no es pública**, no se instala con `pip` | Libre (Apache 2.0), `pip install` |
| Simulación gratuita en clase | ✅ | ✗ (la librería no es pública) | ✅ |
| Ejecución real gratuita | ✗ | ✗ | ✅ plan Open |
| Variable | `dimod.Binary("A")` | `Term(1, 0)` | Un qubit (posición en el circuito) |
| Modelo | `BinaryQuadraticModel` | `BinPol` | `SparsePauliOp` → circuito `qaoa_ansatz` |
| Simulador local | `SimulatedAnnealingSampler` (recocido simulado), `ExactSolver` (fuerza bruta) | `QUBOSolverCPU` (emula el DA en la CPU) | `StatevectorSampler` (ideal), `AerSimulator` + `FakeFez` (ruido de un chip real) |
| Máquina real | `DWaveSampler` (Leap) | `QUBOSolverDAv4` | `SamplerV2` sobre la QPU |
| Parámetros clave | `num_reads` (intentos), `num_sweeps` (pasos), `beta_range` (temperatura) | `number_runs`, `number_iterations` (CPU) · `time_limit_sec` (DAv4) | `reps` (capas *p*), ángulos γ y β, `shots`, `optimization_level` |
| Qué devuelve | `SampleSet`: muestras + energía + nº de veces | `SolutionList`: soluciones + energía + frecuencia | `counts`: cadenas de bits + nº de veces |
| La mejor solución | `resultado.first` | `solution_list.min_solution` | La cadena de **menor energía** entre las más medidas |
| Límite al simular en un PC del aula | Miles de variables sin problema | Miles de variables | **~25–28 qubits**: simular *n* qubits exige 2ⁿ números (30 qubits ≈ 16 GB de RAM) |

> **Idea clave del límite:** simular un annealer es fácil, porque es un algoritmo clásico que busca. Simular un ordenador de puertas es **exponencialmente caro**, y por eso hace falta el hardware real.

### 2.3 Algoritmo: cómo busca cada uno el mínimo

| | **Quantum annealing** (D-Wave) | **Digital annealing** (Fujitsu) | **QAOA** (IBM) |
|---|---|---|---|
| Analogía | Bola que rueda colina abajo y **atraviesa** las colinas por efecto túnel | Muchos exploradores que prueban **a la vez** todos los cambios de un bit, con «saltos» para escapar de los valles | **Radio con dos ruedas** (γ y β): se giran hasta que la respuesta buena «suena» más fuerte |
| Cómo funciona | Empieza con todos los qubits en superposición y va «encendiendo» el problema poco a poco (evolución adiabática) | Monte Carlo paralelo + desplazamiento de energía + *parallel tempering* (réplicas a distintas temperaturas) | **Híbrido**: el circuito cuántico prepara el estado; un optimizador clásico ajusta γ y β; se repite y se mide muchas veces |
| Lo que lo hace bueno | Túnel cuántico | Paralelismo masivo y conectividad total | Interferencia: amplifica las soluciones buenas |
| ¿Garantiza el óptimo? | No (heurística) | No (heurística) | No (aproximado: la «A» de QAOA) |
| Tamaño práctico hoy | Miles de variables | Decenas de miles de variables | **Decenas de qubits** útiles, por culpa del ruido |
| En simulación (clase) | Recocido simulado: el mismo concepto con temperatura | — | Cálculo exacto del estado (ideal) o con ruido |

### 2.4 Rendimiento en problemas de tipo annealing: datos reales del material

| Problema | Variables / qubits | D-Wave (sim, dimod) | Fujitsu (CPU, DADK) | IBM QAOA ideal | IBM **real** (`ibm_fez`) |
|---|---|---|---|---|---|
| A/B beneficio | 2 | ✔ óptimo | ✔ óptimo | ✔ | *pendiente (P1)* |
| Max-Cut red5 | 5 | ✔ | ✔ | ~70 % de cortes óptimos | **~60 %** de cortes óptimos (al azar: 12,5 %) |
| Max-Cut 7 nodos (ej. 5) | 7 | ✔ | ✔ | ✔ | *reto* |
| Max-Cut 29 / 35 / 67 nodos | 29–67 | ✔ | ✔ (ejecuciones guardadas) | ✗ no se puede simular en un PC | ✗ demasiado ruido |
| TSP 5 ciudades | 16 qubits | ✔ | ✔ | 47 % rutas válidas | **0,93 %** rutas válidas (25 veces más que al azar; 496 puertas de 2 qubits) |
| TSP 7 ciudades | 36 qubits | ✔ | ✔ | 17,5 % | **0 %**: no se distingue del azar |

**Conclusión para el alumnado:** hoy, para problemas de optimización de tamaño real, **los annealers ganan con diferencia**. QAOA en un ordenador de puertas funciona con problemas pequeños y es la vía de futuro cuando el hardware tenga menos ruido (corrección de errores). Lo valioso del curso es ver **el mismo QUBO en los tres mundos** y entender **por qué** se comporta distinto en cada uno.

### 2.5 Del QUBO a la máquina: la cadena de traducción

| | D-Wave | Fujitsu | IBM |
|---|---|---|---|
| 1 | QUBO (x ∈ {0,1}) | QUBO (x ∈ {0,1}) | QUBO (x ∈ {0,1}) |
| 2 | → Ising (h, J), lo hace el SDK | → escalado a enteros | → **Ising**: x = (1 − z)/2, z ∈ {+1, −1} |
| 3 | → *embedding* en el chip (cadenas de qubits) | → carga en el DA | → **Pauli**: H_C = Σ hᵢ·Zᵢ + Σ Jᵢⱼ·ZᵢZⱼ y mezclador H_M = Σ Xᵢ |
| 4 | → annealing | → annealing digital | → **circuito**: H inicial, RZ / RZZ (coste) y RX (mezclador), *p* capas |
| 5 | | | → **transpilación** a las puertas nativas del Heron (CZ, RZ, SX, X) + SWAP |
| 6 | muestras | soluciones | *shots* → cadenas de bits → se evalúa su energía QUBO |

---

## 3. IBM: del QUBO a las puertas, explicado

IBM Heron es un ordenador **universal de puertas**: no entiende de «energías» directamente, solo ejecuta **puertas sobre qubits**. Para usar QAOA, el QUBO se traduce por pasos. Cada paso es solo un **cambio de idioma**; el problema es el mismo.

| Idioma | Variable | Analogía | Ejemplo A/B |
|---|---|---|---|
| **QUBO** | x ∈ {0, 1} | Interruptor apagado / encendido | H = 8·x_A·x_B − 7·x_A − 6·x_B + 4 |
| **Ising** | z ∈ {+1, −1} | Imán o flecha ↑ / ↓ | H = 2·z_A·z_B + 1,5·z_A + 1·z_B − 0,5 |
| **Pauli** | operadores Z y X | Z: «etiqueta» que vale +1 si el qubit da 0 y −1 si da 1 · X: «mezclador» que mueve el qubit entre 0 y 1 | H_C = 2·ZZ + 1,5·Z_A + 1·Z_B · H_M = X_A + X_B |
| **Circuito** | puertas | Cada término se convierte en una puerta | H, H → RZZ(4γ) → RZ(3γ) en A, RZ(2γ) en B → RX(2β), RX(2β) → medir |

Regla de traducción única: **x = (1 − z)/2**. Es decir, el qubit en 0 equivale a z = +1 y el qubit en 1 a z = −1.

Comprobación de la tabla A/B (las cuatro energías coinciden en los cuatro idiomas):

| x_A x_B | z_A z_B | H QUBO | H Ising/Pauli | Medida en IBM (A = bit de la derecha) |
|---|---|---|---|---|
| 0 0 | +1 +1 | 4 | 4 | `00` |
| **1 0** | −1 +1 | **−3** | **−3** | **`01`** ← la buena |
| 0 1 | +1 −1 | −2 | −2 | `10` |
| 1 1 | −1 −1 | −1 | −1 | `11` |

**¿Por qué hacen falta Z y X?**
- Las puertas que vienen de **Z** (RZ, RZZ) solo «marcan» cada solución con una fase según su coste. Por sí solas no cambian lo que se mide.
- Las puertas **X** (RX, el mezclador) «remueven» la mezcla: hacen que las marcas **interfieran**, de modo que las soluciones de bajo coste se refuerzan y las malas se cancelan. Es la interferencia que el alumnado ya vio en la unidad 1.
- γ regula cuánto marca el coste y β cuánto se mezcla. Un optimizador clásico busca los mejores γ y β. Esa es la parte «híbrida».

**Transpilar (compilar) para el chip real.** El circuito lógico se reescribe con las puertas que el Heron sabe hacer (CZ, RZ, SX, X) y se colocan los qubits sobre el mapa físico del chip, añadiendo puertas SWAP cuando dos qubits no son vecinos. Cuantas más puertas de 2 qubits, más ruido: los 5 qubits de Max-Cut generan unas 42, y los 16 del TSP de 5 ciudades, unas 496.

**Dos errores típicos que hay que avisar:**
1. IBM lee las cadenas **de derecha a izquierda**: `01` significa A = 1, B = 0.
2. `to_ising()` de dimod usa el convenio contrario (x = (1 + s)/2), así que los términos lineales salen con el signo cambiado. Por eso se usa un único helper propio `qubo_a_pauli()` en `comun/`.

Código común a todas las prácticas de IBM:

```python
H = -3*xA - 2*xB + 4*(xA + xB - 1)**2      # pasos 1-5: el MISMO QUBO que en D-Wave
op, cte = qubo_a_pauli(H)                  # QUBO → Ising → Pauli (helper de ~10 líneas)
qc = circuito_qaoa(op, [γ], [β])           # Pauli → circuito (qaoa_ansatz de Qiskit: RZ, RZZ, RX)
# optimizar γ, β en simulación → simulador con ruido → QPU real (transpilado)
```

---

## 4. Alcance por máquina

| Máquina | Qué hace el alumnado | Instalación |
|---|---|---|
| D-Wave | Todas las prácticas QUBO en simulación (base del curso) | `dimod`, `dwave-samplers` |
| Fujitsu | Lee y compara el código DADK; una diapositiva de cómo se ejecuta en real (VPN → SSH → `sbatch` → logs). No se simula porque DADK no es pública | Nada |
| IBM | Simulación ideal, con ruido y **ejecución real** (cada alumno con su plan Open) | `qiskit`, `qiskit-ibm-runtime`, `qiskit-aer` |

Un único entorno: **Python 3.12** con un solo `requirements.txt`.

---

## 5. Temario (web con modo presentación, más los mismos apuntes en `md/`)

| # | Unidad | Origen | Qué hay que hacer |
|---|---|---|---|
| 0 | Portada, **vídeo** https://youtu.be/d8aE6t_DBW4 y mapa «un problema, tres máquinas» | Nuevo | Incrustar el vídeo |
| 1 | Conceptos básicos | `quantum_annealing_dwave_dimod` U1 | Se reutiliza (simuladores, animaciones) |
| 2 | Hardware y **tres máquinas** (tabla 2.1) | U2 + Fujitsu + IBM | Ampliar |
| 3 | Annealing: cuántico frente a digital | U3 + manuales Fujitsu | Las figuras de Fujitsu se redibujan |
| 4 | Modelo QUBO (A/B) | U4 | Se reutiliza: es la base de todo |
| 5 | Programar el QUBO: dimod, con DADK al lado (tabla 2.2) | U5 + Fujitsu | Piedra Rosetta |
| 6 | Prácticas D-Wave | U7 | Se reutiliza + notebooks nuevos |
| 7 | Fujitsu: el tercer camino (solo explicación) | `quantum_fujitsu_dadk-tutorial` | 2–3 diapositivas |
| 8 | **Tres idiomas: QUBO → Ising → Pauli** (apartado 3) | Nuevo | Simulador web «traductor» |
| 9 | Puertas y circuito de Bell | `quantumibm` | Simulador web de circuitos de 1–2 qubits |
| 10 | QAOA: de términos a puertas (tabla 2.3) | `quantumibm` | Simulador web A/B con ruedas γ/β |
| 11 | IBM real: cuenta, cuota, transpilación y cola | `quantumibm` | El paso a paso más desarrollado |
| 12 | **Max-Cut final y comparativa** (tablas 2.4 y 2.5) | Las tres fuentes | Tabla de entrega |
| 13 | Glosario unificado y test | Las tres fuentes | |

## 6. Prácticas (cada una con su `.py` y su `.ipynb`)

| P | Problema | D-Wave sim | IBM ideal | IBM ruido | IBM **real** |
|---|---|:-:|:-:|:-:|:-:|
| P0 | Entorno y prueba | ✔ | ✔ | | |
| P1 | **A/B beneficio** | ✔ | ✔ | ✔ | ✔ |
| P2 | Servidores | ✔ | | | |
| P3 | Reparto de tareas | ✔ | | | |
| P4 | Partición de VMs | ✔ | | | |
| P5 | Bell (primer circuito) | | ✔ | ✔ | ✔ |
| P6 | **Max-Cut final** (red5; reto con 7 nodos) | ✔ | ✔ | ✔ | ✔ |
| Comparativa | `un_problema_tres_maquinas.ipynb`: A/B con dimod y QAOA, con el código DADK como referencia | ✔ | ✔ | | |
| Ampliación | Max-Cut de N nodos, mochila, TSP | ✔ | ✔ | | |

Pasos de la ejecución real en IBM: cuenta IBMid → instancia plan Open → API key + CRN en `.env` → comprobar conexión sin gastar → Bell real (~2 s) → A/B real (~3 s) → Max-Cut real (~5 s) → comparar.

## 7. Sesiones orientativas (55 min)

| Sesiones | Contenido |
|---|---|
| 1–2 | U0 (vídeo) y U1 |
| 3 | U2 tres máquinas |
| 4 | U3 annealing |
| 5 | U4 QUBO A/B |
| 6 | U5 + P0 |
| 7–9 | P1–P4 en D-Wave |
| 10 | U7 Fujitsu (explicación) |
| 11 | U8 tres idiomas |
| 12 | U9 puertas + P5 en simulación |
| 13 | U10 QAOA + P1 en IBM, simulación |
| 14 | U11: cuenta IBM + P5 real |
| 15 | P1 A/B en real |
| 16–17 | U12 Max-Cut final real + comparativa |
| 18 | U13, test y entrega |

## 8. Estructura del repositorio

```text
Apuntes_interactivos_Quantum_Computing/
├── README.md · PENDIENTE.md · index.html · img/ · md/ · web/
├── practicas/
│   ├── 00_comparativa/   un_problema_tres_maquinas.ipynb
│   ├── dwave/            ej1..6 .py + .ipynb
│   ├── fujitsu/          código DADK de referencia (solo lectura, no se ejecuta)
│   └── ibm/              comun/ (ejecucion.py, qubo.py, comprobar_conexion.py), hello_world/, beneficio_qaoa/, maxcut/
├── ejercicios_extra_dwave_dimod/
├── requirements.txt · preparar_entorno.ps1/.sh · .env.example
└── .gitignore            .env, .venv, ejecuciones/
```

## 9. Fases de trabajo

| Fase | Trabajo | Resultado |
|---|---|---|
| F0 ✅ | Entorno Python 3.12 (dimod + qiskit); copiar contenido; ejecutar todos los scripts heredados | Todo funciona en un solo `.venv` (hecho el 2026-12-08: 9 scripts de D-Wave + Bell, Max-Cut y TSP en simulación ideal y con ruido) |
| F1 ✅ | Web U0–U6 (y su espejo en `md/`): reutilizar, añadir vídeo, mapa y tablas 2.1–2.2, e integrar las explicaciones didácticas del manual de IBM (detalle en 9.1) | Primera parte publicable (hecho el 2026-12-08) |
| F2 ✅ | U7 Fujitsu (explicación) y redibujo de las figuras de Fujitsu de U3 | U7 en web y `md/` (3 diapositivas), figura propia `img/dwave-vs-fujitsu-flujo.svg` en U2/U3, código DADK de referencia en `practicas/fujitsu/` y README en la raíz (hecho el 2026-12-08) |
| F3 ✅ | `qubo_a_pauli()`, `beneficio_qaoa`, Max-Cut que parte del QUBO; comprobar que `QAOAAnsatz` da el mismo circuito que el actual | Scripts IBM unificados (hecho el 2026-12-08): `comun/qubo.py` con autocomprobación; se usa la función `qaoa_ansatz` porque la clase `QAOAAnsatz` está desaconsejada desde Qiskit 2.1. Max-Cut red5 da el mismo estado (γ nuevo = 2·γ antiguo) y el mismo 41,5 % ideal; transpilado, 19 puertas de 2 qubits frente a 18. A/B: 83 % ideal y con ruido, 3 puertas de 2 qubits |
| F4 ✅ | U8–U11 + 3 simuladores web (traductor, circuitos, QAOA A/B) | U8–U11 en web y `md/` (hecho el 2026-12-08), con 5 simuladores nuevos: traductor QUBO → Ising → Pauli (8.4), circuitos de 2 qubits (9.2), ruedas γ/β con paisaje y bucle híbrido animado (10.2), calculadora de cuota (11.4) y Grover paso a paso (1.7c). La matemática de los simuladores se comprobó contra Qiskit. `comun/comprobar_conexion.py` (lista QPU y colas sin gastar cuota). Títulos con plataforma y modo (D-Wave.dimod · simulación, IBM.QAOA · simulación y real…) |
| F4b ✅ | Simuladores y animaciones nuevos (§11.3) | 7 simuladores nuevos (1.10, 3.8b, 4.5b, 7.1b, 9.3b, 10.4b, 11.3) y diapositiva 2.7d sobre la IA frente a la criptografía post-cuántica (hecho el 2026-12-08) |
| F5 ✅ | Notebooks (D-Wave, IBM, comparativa) | Hecho el 2026-12-08: `practicas/dwave/` (P0 y ejercicios 1–6, generados a partir de los `.py` y separados en los 7 pasos), `practicas/ibm/beneficio_qaoa/beneficio_qaoa.ipynb` (P1), `maxcut_qaoa.ipynb` pasado a `comun/qubo.py` (mismo 41,5 % ideal) y `practicas/00_comparativa/un_problema_tres_maquinas.ipynb`. Todos se ejecutaron en simulación; se guardan sin salidas |
| F6 ⏸ | Ejecuciones reales P5, P1 y P6; completar la tabla 2.4 con los resultados, sus pruebas e imágenes | Aplazada: se hará más adelante. U12 (Max-Cut final real) depende de ella |
| F7 ◐ | U12–U13, glosario, guía docente, README, licencia CC BY-NC-SA y declaración de uso de IA | Hecho el 2026-12-08: glosario unificado (web y `md/13`), diapositiva de fuentes y créditos, licencia, `DECLARACION_IA.md` y README. Pendiente: U12 (con F6) y guía docente (aplazada) |

### 9.1 F1 replanteada: integrar el manual de IBM en U0–U6

Fuente: `quantumibm/docs/apuntes_fp_computacion_cuantica.md` (copia en `practicas/ibm/docs/`). Sus explicaciones son más sencillas y cercanas a ASIR. Criterio: si el concepto ya existe en U1–U6, la explicación del manual **se añade** como analogía o ejemplo junto a la actual (no la sustituye); si el concepto es de IBM (puertas, QAOA, cuenta, credenciales), **se reserva** para U8–U11 (F4) y aquí solo se anticipa en una línea.

| Unidad · diapositiva | Qué se añade | Origen en el manual |
|---|---|---|
| U0 (nueva) | Portada con el título del curso «Un problema QUBO, tres máquinas»; vídeo incrustado; mapa gráfico de las tres máquinas; hoja de ruta U0–U13 con las unidades futuras marcadas | Plan §1 |
| U1 · 1.1 | «No es un PC más rápido: es un **acelerador**, como una GPU» | §1 |
| U1 · 1.2 | Moneda **apoyada** (bit) frente a moneda **girando** (qubit) y tabla bit/qubit (¿se puede leer sin cambiarlo?) | §2 |
| U1 · 1.4 | **Shots**: el ordenador cuántico devuelve **muestras**, no «la respuesta»; el simulador mide 100 *shots* | §2 |
| U1 · 1.6 | Por qué un PC solo simula ~30 qubits: 2ⁿ números, cada qubit **duplica la memoria** (columna de memoria) | §3 |
| U1 · 1.8 | Estado de Bell como ejemplo: `00` o `11` al 50 %, **nunca** `01` ni `10` (dos monedas que caen siempre iguales) | §5 |
| U1 · 1.9 | Tabla de errores del hardware real con analogías: T1 (peonza que se para), T2 (moneda que deja de girar limpia), puerta (errata al copiar), lectura (leer mal un dígito) | §6 |
| U2 · 2.2 | El circuito como **partitura**: una línea por qubit y puertas de izquierda a derecha | §4 |
| U2 · 2.5 | **Simulador de fidelidad**: (1 − error)^nº de puertas; 42 puertas CZ al 0,4 % → 84 % | §6 |
| U2 · 2.6 | El bucle híbrido de QAOA (el clásico elige γ, β; el cuántico ejecuta y mide), solo como anticipo de U10 | §7.3 |
| U2 · 2.9 (nueva) | **Tres máquinas**: tabla 2.1 y por qué IBM es el eje de las prácticas | Plan §2.1 |
| U5 · 5.5 (nueva) | **Piedra Rosetta**: tabla 2.2 (dimod · DADK · Qiskit) y la idea clave del límite de simulación | Plan §2.2 |
| U6 | Las prácticas D-Wave pasan a ser la **unidad 6**; el glosario pasa al final (futura U13) con los términos nuevos: *shot*, ruido, fidelidad, T1/T2, puerta, circuito | §10 |

Fuera de F1: §4 (puertas en detalle), §7 (QAOA), §8 (IBM como servicio cloud) y §9 (credenciales) van a U9–U11 en F4.

## 10. Pendiente de verificar

- Cuota actual del plan Open de IBM.
- Número de bits del DAv4.
- Nombre del backend de Donostia accesible con el plan Open: **el plan Open quizá no da acceso a `ibm_basquecountry`**; en ese caso se usa el equipo menos ocupado.

## 11. Simulaciones y animaciones

Criterio: cada concepto difícil debe poder **tocarse**. Un simulador vale la pena si el alumno cambia algo y ve el efecto al momento; si solo hay que mirar, basta una animación externa o una figura. Todo va en `index.html`, sin librerías externas (JS propio con canvas o SVG) y respetando el tema claro/oscuro (`redrawAll()`).

### 11.1 Lo que ya hay

| Dónde | Tipo | Qué enseña |
|---|---|---|
| 1.4 | Simulador | Medir un qubit: probabilidad, *shots* y colapso |
| 1.10 | Simulador (F4b) | Túnel frente a salto térmico con una bolita |
| 1.6 | Simulador | 2ⁿ estados: crecimiento exponencial, RAM necesaria |
| 1.7c | Simulador (F4) | Grover paso a paso: oráculo, difusión, √N y «no pasarse» |
| 1.8 | Simulador | Interferencia de ondas |
| 1.3 · 1.10 | Animaciones externas (animaciones-vr) | Esfera de Bloch, entrelazamiento y test de Bell |
| 2.5b | Simulador | El ruido se acumula: fidelidad frente a número de puertas |
| 2.7b | Animación externa | Protocolo BB84 (QKD) |
| 3.4 | Simulador | Recocido con bolita: temperatura y efecto túnel |
| U6 | Laboratorio | Laboratorio QUBO: escribir H y ver las energías |
| 8.4 | Simulador (F4) | Traductor QUBO → Ising → Pauli → circuito |
| 9.2 | Simulador (F4) | Circuitos de 2 qubits: amplitudes, probabilidades y *shots* |
| 10.2 | Simulador (F4) | QAOA del A/B: ruedas γ/β, paisaje y bucle híbrido |
| 11.4 | Simulador (F4) | Calculadora de cuota del plan Open |

### 11.2 Núcleo común

`index.html` incluye un pequeño simulador de vector de estado de 2 qubits (números complejos, H, X, Z, RX, CNOT, CZ, QAOA de 1 capa) y el paso QUBO → Ising. Se comprobó contra Qiskit (mismas probabilidades). Los simuladores nuevos deben reutilizarlo en lugar de repetir cálculos.

### 11.3 F4b ✅ (hecho el 2026-12-08)

| Dónde | Simulador | Qué aporta |
|---|---|---|
| 1.10 | **¿Saltar la montaña o atravesarla?** Bolita con salto térmico o túnel; temperatura y anchura de barrera | El túnel depende de la anchura, no de la temperatura (adaptado del 3.4) |
| 3.8b | **Cadenas de qubits**: Max-Cut de un triángulo en un chip cuadrado, con fuerza de cadena s y muestreo real | Por qué se rompen las cadenas (s < 1) y por qué Fujitsu no las necesita |
| 4.5b | **Penalización P**: deslizador con la tabla de energías del A/B | En qué valor de P la solución deja de ser válida (P = 2) |
| 7.1b | **Digital Annealer frente a recocido** en un QUBO de 48 variables | Pasos perdidos del recocido (≈ 75 %) frente a la evaluación en paralelo y el offset dinámico |
| 9.3b | **Ruido en Bell**: error de puerta, número de puertas y error de lectura | De dónde salen los 01 y 10 del equipo real; ZZ ≈ 0,96 frente a +0,98 con mitigación |
| 10.4b | **Max-Cut interactivo** de la red5 | 4 de 32 repartos son óptimos (12,5 %) frente al 41,5 % de QAOA |
| 11.3 | **SWAP animado** en una fila de 5 qubits | Una RZZ entre q0 y q4 cuesta 11 CZ en lugar de 2 |

Los modelos se comprobaron con Node: la cadena se rompe por debajo de s = 1 como predice la teoría, y el Digital Annealer gana en 17 de 20 problemas.

**Descartados:** la esfera de Bloch y el BB84 propios, porque ya los cubren las animaciones externas (animaciones-vr). Si algún día se hace un BB84 propio, debe ser **muy simple** para no duplicar la animación.

### 11.4 Ideas para más adelante
- Embedding de un problema mayor (K4, K5) en un trozo del chip real de D-Wave.
- QAOA de 2 capas en el simulador 10.2.
- Parallel tempering del Digital Annealer (réplicas a distinta temperatura).
