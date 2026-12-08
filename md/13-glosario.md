# 13 · Glosario

Se completa a medida que avanzan las unidades. Ordenado por bloques. Las definiciones están simplificadas para el nivel del ciclo.

## A. Fundamentos cuánticos

| Término | Definición |
|---|---|
| **Computación cuántica** | Paradigma de computación que usa principios de la mecánica cuántica (superposición, entrelazamiento, interferencia) para resolver ciertos problemas que son ineficientes o imposibles para ordenadores clásicos. |
| **Qubit (cúbit)** | Unidad básica de información cuántica. Puede valer 0, 1 o una superposición de ambos con ciertas amplitudes de probabilidad. |
| **Amplitud de probabilidad** | Número (α, β) asociado a cada estado. Su cuadrado es la probabilidad de obtener ese estado al medir. |
| **Superposición** | Capacidad de un sistema cuántico de estar en varios estados a la vez. n qubits → 2ⁿ estados simultáneos. |
| **Esfera de Bloch** | Representación de un qubit como un punto en una esfera de radio 1: polo norte = \|0⟩, polo sur = \|1⟩. |
| **Medición** | Al medir, la superposición colapsa a un valor clásico (0 o 1) con cierta probabilidad. Destruye la superposición. |
| **Interferencia** | Las amplitudes se combinan como ondas: se refuerzan (constructiva) o se cancelan (destructiva). Permite favorecer la respuesta correcta. |
| **Entrelazamiento** | Correlación cuántica entre qubits: el estado de uno depende del otro aunque estén lejos. |
| **Decoherencia** | Pérdida del comportamiento cuántico por medición o por ruido del entorno. Principal enemigo del hardware cuántico. |
| **Túnel cuántico** | Una partícula atraviesa una barrera de energía que clásicamente no podría superar. Ayuda a salir de mínimos locales. |
| **Qubit físico / lógico** | Físico: el qubit real del chip. Lógico: qubit fiable formado por varios físicos con corrección de errores. |
| **NISQ** | *Noisy Intermediate-Scale Quantum*: era actual de ordenadores cuánticos con ruido y tamaño medio. |
| **Ventaja cuántica** | Resolver un problema mejor, más rápido o más barato que cualquier método clásico conocido. En 2026 hay anuncios en tareas de laboratorio, pero no en problemas útiles como la optimización. |
| **QPU** | *Quantum Processing Unit*: procesador cuántico. |
| **Shot** | Una ejecución + medida del circuito. Se hacen miles para obtener las probabilidades. |
| **Puerta cuántica** | Operación sobre uno o dos qubits (H, X, CNOT…). Las de 2 qubits son las que más fallan. |
| **Circuito** | Secuencia de puertas sobre unos qubits, leída como una partitura y terminada en medidas. |
| **Ruido** | Conjunto de errores del hardware real: decoherencia, errores de puerta y de lectura. |
| **T1 / T2** | Tiempos de decoherencia: T1, el 1 se cae a 0 (peonza que se para); T2, se estropea la superposición. |
| **Fidelidad** | Probabilidad estimada de que un circuito salga sin errores: (1 − error)^nº de puertas. |
| **Simulador con ruido** | Simulador que añade en el PC los errores medidos en un chip real. Sirve para practicar sin gastar cuota. |

## B. Annealing y hardware

| Término | Definición |
|---|---|
| **Quantum Annealing** | Computación cuántica especializada en optimización: busca el mínimo global de un paisaje de energía usando superposición y efecto túnel. |
| **Simulated Annealing** | Algoritmo clásico que imita el recocido de metales: acepta empeorar con una probabilidad que depende de la temperatura. |
| **Digital Annealer (Fujitsu)** | Hardware digital CMOS inspirado en el annealing. Funciona a temperatura ambiente, hasta 100.000 variables conectadas todas con todas. |
| **D-Wave** | Empresa canadiense pionera en ordenadores cuánticos de annealing (Advantage: 5.000+ qubits; Advantage2: 4.400+ qubits). |
| **Leap** | Servicio en la nube de D-Wave para acceder a sus QPU y solvers híbridos. |
| **Topología (Pegasus / Zephyr)** | Forma en que se conectan los qubits en un chip D-Wave (Zephyr: cada qubit con 20 vecinos). |
| **Embedding** | Representar una variable del problema con varios qubits físicos encadenados cuando el chip no tiene las conexiones necesarias. |
| **Cadena (chain)** | Grupo de qubits de D-Wave que representan una sola variable. Si sus qubits no coinciden, la cadena «se rompe» y la respuesta no sirve (simulador 3.8b). |
| **Paisaje de energía** | Representación de todas las soluciones con su energía: valles = buenas soluciones, picos = malas. |
| **Mínimo local / global** | Local: valle que no es el más profundo. Global: la mejor solución posible. |
| **Temperatura (T)** | Parámetro del annealing: alta → explora (acepta empeorar); baja → afina. |
| **Iteraciones** | Pasos de búsqueda dentro de una ejecución. |
| **Runs** | Ejecuciones independientes del solver sobre el mismo problema. |
| **Frecuencia** | Número de runs que acabaron en la misma solución. |
| **Offset dinámico** | Truco del Digital Annealer: si ningún cambio de bit se acepta, sube la energía de referencia para escapar del valle. |
| **Parallel tempering** | Varias réplicas del problema a distinta temperatura que se intercambian: unas exploran y otras afinan. |
| **Híbrido** | Trabajo combinado: CPU clásica prepara/ajusta y QPU busca soluciones. |
| **QAOA / VQE** | Algoritmos híbridos para ordenadores de puertas: optimización (QAOA) y química (VQE). |

## C. Modelado QUBO

| Término | Definición |
|---|---|
| **QUBO** | *Quadratic Unconstrained Binary Optimization*: minimizar una función cuadrática de variables binarias; las restricciones se meten como penalizaciones. |
| **Modelo Ising** | Equivalente a QUBO con variables z = +1/−1. Se pasa de uno a otro con x = (1 − z)/2 (unidad 8). |
| **Variable binaria** | Decisión SÍ/NO: 0 o 1. Cumple x² = x. |
| **Max-Cut** | Repartir los nodos de una red en dos grupos cortando el máximo de enlaces. Problema de prueba del curso en D-Wave e IBM. |
| **Función objetivo** | Expresión de lo que se quiere optimizar (coste, distancia, −beneficio…). |
| **Penalización** | Término P·(restricción)² que suma energía a las soluciones que no cumplen. |
| **P** | Peso de la penalización. Debe superar el máximo beneficio obtenible incumpliendo. |
| **Hamiltoniano (H)** | Función de energía total: objetivo + penalizaciones. |
| **Energía** | Valor de H en una combinación. Menor = mejor. |
| **Matriz Q** | Representación de H: diagonal = términos lineales; fuera de la diagonal = interacciones xᵢxⱼ. |
| **Offset / constante** | Término sin variables. No cambia la solución óptima, solo desplaza las energías. |
| **Variable de holgura (slack)** | Bits extra que convierten una desigualdad (≤) en igualdad (=). |
| **Factible** | Solución que cumple todas las restricciones (penalización = 0). |

## D. Ciberseguridad cuántica

| Término | Definición |
|---|---|
| **Diffie-Hellman** | Método con el que dos equipos acuerdan una clave secreta sin enviarla (TLS, VPN, SSH). El algoritmo de Shor lo rompe. |
| **QKD** | *Quantum Key Distribution*: acordar una clave con fotones. La seguridad la dan las leyes físicas: espiar introduce errores detectables. |
| **BB84** | Primer protocolo de QKD (1984): bits en dos bases al azar; si un espía mide y reenvía, aparece ≈ 25 % de errores. |
| **No clonación** | Teorema cuántico: no se puede copiar un qubit desconocido. Impide que un espía se quede con una copia de la clave. |
| **PQC** | Criptografía post-cuántica: algoritmos clásicos que resisten a los ordenadores cuánticos. Se instala por software. |
| **ML-KEM / ML-DSA** | Estándares PQC del NIST (2024): ML-KEM sustituye a Diffie-Hellman para acordar claves; ML-DSA, a RSA/ECDSA para firmar. |
| **Guarda ahora, descifra después** | Grabar hoy tráfico cifrado para descifrarlo cuando haya ordenadores cuánticos. Motivo para migrar ya a PQC. |
| **Retículo (lattice)** | Problema matemático en el que se basan ML-KEM y ML-DSA. En diciembre de 2026 una IA encontró un ataque teórico nuevo, todavía muy lejos de ser práctico (2.6.3). |
| **Cripto-agilidad** | Diseñar los sistemas para poder cambiar de algoritmo criptográfico sin rehacerlos. Se combina con esquemas híbridos (X25519 + ML-KEM). |

## E. Software

| Término | Definición |
|---|---|
| **Ocean SDK** | Conjunto de librerías Python de D-Wave: `dimod`, `dwave-samplers`, `dwave-system`, `dwave-networkx`. Software libre. |
| **dimod.Binary** | Variable binaria simbólica: se suma, multiplica y eleva al cuadrado como en papel. |
| **SimulatedAnnealingSampler** | Recocido simulado rápido (`dwave-samplers`): `num_reads` runs de `num_sweeps` iteraciones. |
| **ExactSolver** | Fuerza bruta de dimod: prueba las 2ⁿ combinaciones. Solo para problemas pequeños. |
| **DADK** | *Digital Annealer Development Kit*: librería equivalente de Fujitsu para su Digital Annealer. |
| **QUBOSolverCPU / QUBOSolverDAv4** | Solvers de DADK: el primero emula el Digital Annealer en la CPU; el segundo envía el QUBO a la máquina real y se controla con `time_limit_sec`. |
| **BinPol / Term** | Clases de DADK para polinomios binarios y monomios (equivalen a la expresión simbólica de dimod). |
| **Slurm** | Gestor de colas de un clúster: `sbatch` envía un trabajo, `squeue` muestra la cola y `scancel` lo cancela. |
| **dimod** | Librería de D-Wave para definir modelos (BQM, QUBO, Ising, CQM). |
| **BQM / CQM** | *Binary Quadratic Model* (QUBO/Ising) / *Constrained Quadratic Model* (permite restricciones explícitas, solvers híbridos). |
| **Sampler** | Objeto que resuelve un modelo: `ExactSolver` (fuerza bruta), `SimulatedAnnealingSampler`, `DWaveSampler` (QPU real), `LeapHybridSampler`… |
| **SampleSet** | Resultado de un sampler: soluciones, energías y número de apariciones. |
| **Jupyter Notebook (.ipynb)** | Cuaderno interactivo que mezcla código, texto, fórmulas y resultados. |
| **Qiskit / Cirq / Q#** | SDK de IBM, Google y Microsoft para ordenadores de puertas. |

## F. IBM: circuitos y ejecución real

| Término | Definición |
|---|---|
| **Operador de Pauli** | Z (vale +1 si el qubit da 0 y −1 si da 1) y X (mezclador). El QUBO traducido es una suma de Z y Z·Z. |
| **Puerta H** | Hadamard: «lanza la moneda» (50 % 0, 50 % 1). Dos seguidas se anulan: interferencia. |
| **CNOT / CZ** | Puertas de 2 qubits. CNOT invierte el segundo si el primero es 1; CZ es la nativa del chip Heron. |
| **RZ / RZZ / RX** | Giros: RZ y RZZ forman el bloque de coste de QAOA (vienen de Z y Z·Z); RX es el mezclador. |
| **Estado de Bell** | (\|00⟩ + \|11⟩)/√2: dos qubits entrelazados que al medir dan siempre lo mismo. |
| **Amplificación (Grover)** | Cada paso de Grover sube la amplitud de la respuesta buena reflejando respecto a la media. |
| **QAOA** | *Quantum Approximate Optimization Algorithm*: circuito de capas coste + mezclador cuyos ángulos ajusta un ordenador clásico. |
| **γ y β** | Los dos ángulos («ruedas») de cada capa de QAOA: γ para el coste y β para el mezclador. |
| **Bucle híbrido** | El ordenador clásico elige γ y β, el cuántico ejecuta y mide, y se repite hasta que no mejora. |
| **Transpilar** | Traducir el circuito a las puertas nativas del chip (CZ, RZ, SX, X) y a sus qubits vecinos, añadiendo SWAP. |
| **SWAP** | Intercambio de dos qubits para acercarlos en el chip. Cuesta 3 puertas CZ: más ruido. |
| **Heavy-hex** | Forma de conectar los qubits en los chips de IBM: cada uno con 2 o 3 vecinos. |
| **Plan Open** | Plan gratuito de IBM Quantum con una cuota mensual de tiempo de QPU. |
| **CRN / API key** | CRN: identificador de tu instancia. API key: la clave secreta para usarla. Van en `.env` y nunca a GitHub. |
| **Job y cola** | Trabajo enviado a una QPU; espera turno en la cola. Solo se cobra el tiempo de ejecución. |
| **SamplerV2 (Qiskit)** | Mide un circuito y devuelve cuántas veces salió cada cadena (conteos). |
| **Mitigación de errores** | Técnicas que corrigen en parte, por software, los errores de un ordenador cuántico real (por ejemplo, de lectura). No es corrección de errores completa. |
| **Error de lectura** | Al medir, el chip lee a veces un 0 como 1 o al revés (≈ 1 %). |
| **FakeFez** | Copia local de un chip Heron de IBM con su modelo de ruido: permite simular «como en el real» sin gastar cuota. |
| **qubo_a_pauli()** | Función del curso (`practicas/ibm/comun/qubo.py`) que traduce un QUBO de dimod a operadores de Pauli para IBM. |
