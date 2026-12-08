# Introducción a la Computación Cuántica · Un problema QUBO, tres máquinas

**Módulo:** Cloud, IoT and Quantum Computing · **Ciclo:** CFGS Administración de Sistemas Informáticos en Red (ASIR)

🌐 **Web con modo presentación:** https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/ · Los mismos apuntes en Markdown están en [`md/`](md/).

*Proyecto "ANNEALING: Computación Cuántica para problemas de Optimización" — Viceconsejería de Formación Profesional de Euskadi (curso 2025-26). Autores: Jaime Corrales y Juan Carlos San Román.*

![Semáforo IA verde](img/ia-verde.png)

> **Declaración de uso de IA** (Guía de uso de la IA en el aula · Centro San Luis · nivel verde): este material parte de los apuntes propios del profesorado. Se ha utilizado IA para la mejora de redacción, el formateo, la generación de gráficos explicativos y los simuladores, con revisión y validación del profesorado.

## Índice

| # | Unidad | Contenido |
|---|---|---|
| 0 | [Un problema QUBO, tres máquinas](md/00-un-problema-tres-maquinas.md) | Vídeo, mapa del curso (D-Wave, Fujitsu, IBM) y el ejemplo A/B |
| 1 | [Conceptos básicos de computación cuántica](md/01-fundamentos-computacion-cuantica.md) | Qubit (moneda girando), esfera de Bloch, superposición, medición y *shots*, interferencia, Shor y Grover (simulador paso a paso), entrelazamiento (Bell), decoherencia y errores, efecto túnel |
| 2 | [Hardware cuántico y las tres máquinas](md/02-hardware-y-estado-actual.md) | Tipos de qubits, puertas vs annealing, fabricantes, NISQ y fidelidad, modo híbrido, ciberseguridad cuántica (QKD/BB84, PQC y la IA frente a los retículos), SDK, D-Wave · Fujitsu · IBM cara a cara |
| 3 | [Quantum Annealing · D-Wave y Fujitsu (teoría)](md/03-quantum-annealing.md) | Paisaje de energía, clásico vs cuántico, temperatura, iteraciones y runs, D-Wave vs Fujitsu |
| 4 | [El modelo QUBO · común a las tres (teoría)](md/04-modelo-qubo.md) | Vocabulario, receta de formulación, ejemplo paso a paso, matriz Q, penalizaciones |
| 5 | [D-Wave.dimod · Programar QUBO (simulación)](md/05-programacion-dimod.md) | dimod.Binary, BinaryQuadraticModel, SimulatedAnnealingSampler, ExactSolver, parámetros, piedra Rosetta dimod · DADK · Qiskit |
| 6 | [D-Wave.dimod · Prácticas (simulación)](md/06-practicas-dwave.md) | Entorno (tabla de comandos Windows/Linux), simulador web, método de 7 pasos, 5 ejercicios guiados + 1 de ampliación con código comentado |
| 7 | [Fujitsu.DADK · El tercer camino (solo explicación)](md/07-fujitsu-tercer-camino.md) | Digital Annealer (solo explicación): paralelismo, offset dinámico y réplicas; el A/B en DADK al lado de dimod; ejecución real con VPN → SSH → Slurm |
| 8 | [IBM.Qiskit · Tres idiomas: QUBO → Ising → Pauli (simulación)](md/08-tres-idiomas-qubo-ising-pauli.md) | La regla x = (1 − z)/2, cada término una puerta, `qubo_a_pauli()`; simulador traductor en la web |
| 9 | [IBM.Qiskit · Puertas y circuito de Bell (simulación y real)](md/09-puertas-y-bell.md) | H, X, Z, CNOT, CZ, RZZ; simulador de circuitos de 2 qubits; práctica 5 (Bell) |
| 10 | [IBM.QAOA · De términos a puertas (simulación y real)](md/10-qaoa.md) | Las ruedas γ y β y el bucle híbrido (simulador con paisaje), práctica 1 (A/B) y Max-Cut |
| 11 | [IBM.Runtime · Un ordenador cuántico real (ejecución real)](md/11-ibm-real.md) | Cuenta, API key y CRN en `.env`, transpilación, cola, calculadora de cuota y ejecución paso a paso |
| 12 | *En preparación* | Max-Cut final en un IBM real: ideal · con ruido · real |
| 13 | [Glosario](md/13-glosario.md) | Términos clave (se completa con cada unidad) |

## Material descargable

Cada práctica tiene su script `.py` y su cuaderno `.ipynb` (los cuadernos siempre simulan).

| Fichero | Descripción |
|---|---|
| `practicas/dwave/prueba_entorno.py` · `.ipynb` | Comprobación del entorno (Práctica 0) |
| `practicas/dwave/ejercicio1_beneficio.py` · `.ipynb` | Elegir el proyecto con más beneficio (2 variables) |
| `practicas/dwave/ejercicio2_servidores.py` · `.ipynb` | Dejar encendidos 2 de 4 servidores (4 variables) |
| `practicas/dwave/ejercicio3_tareas.py` · `.ipynb` | Repartir tareas entre dos técnicos (6 variables) |
| `practicas/dwave/ejercicio4_particion.py` · `.ipynb` | Equilibrar VMs entre dos hosts (4 variables) |
| `practicas/dwave/ejercicio5_maxcut.py` · `.ipynb` | Max-Cut de una red de 7 equipos (7 variables) |
| `practicas/dwave/ejercicio6_maxcut_n_nodos.py` · `.ipynb` | Ampliación: Max-Cut de N nodos |
| `practicas/00_comparativa/un_problema_tres_maquinas.ipynb` | El A/B en las tres máquinas: dimod, código DADK de referencia y QAOA ideal y con ruido |
| `practicas/ibm/beneficio_qaoa/` | El mismo QUBO A/B en IBM con QAOA: simulador ideal, con ruido o real (`--ibm`); cuaderno con el paisaje de γ y β |
| `practicas/ibm/maxcut/` | Max-Cut con QAOA a partir del QUBO de dimod |
| `practicas/ibm/comun/comprobar_conexion.py` | Comprueba la conexión con IBM (`.env`) y lista las QPU con su cola; no envía trabajos ni gasta cuota |
| `practicas/ibm/comun/qubo.py` | QUBO → Ising → Pauli → circuito QAOA (autocomprobación: `python practicas/ibm/comun/qubo.py`) |
| `practicas/fujitsu/` | Código DADK del ejemplo A/B (CPU y DAv4) y `submit.sh`: solo lectura (unidad 7) |
| `ejercicios_extra_dwave_dimod/` | Ejercicios extra con D-Wave/dimod (simulación): mochila con holgura, TSP y Max-Cut de N nodos |

## Guía rápida para el profesorado

| Sesión | Contenido | Material |
|---|---|---|
| 1 | Unidad 0 (vídeo y mapa) y unidad 1: conceptos cuánticos (simuladores de qubit, 2ⁿ e interferencia) | Web, modo presentación |
| 2 | Unidad 2: hardware, simulador de fidelidad y las tres máquinas | Web |
| 3 | Unidad 3: annealing (simulador de recocido) | Web |
| 4 | Unidad 4: modelo QUBO, ejemplo A/B a mano y en el simulador web | Web, laboratorio QUBO |
| 5 | Unidad 5 + Práctica 0: instalar entorno y ejecutar `prueba_entorno.py` | Tabla de comandos |
| 6 | Ejercicios 1–2 (proyecto, servidores) | `practicas/dwave/` |
| 7 | Ejercicios 3–4 (tareas, VMs) | `practicas/dwave/` |
| 8 | Ejercicio 5 (Max-Cut), ampliación 6 y entrega | `practicas/dwave/` |
| 9 | Unidad 7: Fujitsu, el tercer camino (solo explicación) | Web, `practicas/fujitsu/` |
| 10 | Unidad 8: tres idiomas (simulador traductor) y `qubo.py` | Web, `practicas/ibm/comun/` |
| 11 | Unidad 9: puertas, simulador de circuitos y práctica 5 (Bell) en simulación | Web, `practicas/ibm/hello_world/` |
| 12 | Unidad 10: QAOA (simulador de ruedas γ/β), práctica 1 y Max-Cut en simulación | Web, `practicas/ibm/beneficio_qaoa/`, `practicas/ibm/maxcut/` |
| 13 | Unidad 11: cuenta IBM, `.env`, transpilación, cuota; práctica 5 real | Web, `comprobar_conexion.py` |
| 14 | Práctica 1 (A/B) en un IBM real | `practicas/ibm/beneficio_qaoa/` |

Decisión de diseño: se usa **un único simulador**, el `SimulatedAnnealingSampler` de D-Wave Ocean, y el modelo se escribe siempre de forma **simbólica** (`dimod.Binary`, sumas, productos y cuadrados), sin construir matrices a mano. La matriz Q se explica en la unidad 4 solo como forma de leer el modelo.

## Correcciones respecto a los documentos originales
- Ejemplo A/B (unidad 4): el texto decía "escoger el proyecto **B** que tiene beneficio 3"; es el **A**. La matriz Q correcta es **Q₁₁ = −7, Q₂₂ = −6, Q₁₂ = 8** (constante +4), coherente con H = 8x₁x₂ − 7x₁ − 6x₂ + 4.
- Notebook original, ejercicio de la mochila (ahora en `ejercicios_extra_dwave_dimod`): el óptimo es **Switch + Punto de acceso + Cableado = 15**, no Router + Switch = 14.
- Notebook original, ejercicio TSP (ahora en `ejercicios_extra_dwave_dimod`): la distancia óptima es **14** (A→B→C→D→A), no 18.
- Glosario: el D-Wave Advantage tiene **5.000+** qubits y el Advantage2 **4.400+** (no 2.048, que correspondía al antiguo D-Wave 2000Q).

## Bibliografía y enlaces
- **Conceptos:** IBM — [¿Qué es la computación cuántica?](https://www.ibm.com/es-es/think/topics/quantum-computing) · Patrick, Alan H. *Quantum for Everyone* (2025) · Vídeos: [introducción](https://youtu.be/d8aE6t_DBW4), [física cuántica en 25 minutos](https://youtu.be/bkUjjTwluQI) ([Quantum Fracture](https://www.youtube.com/@QuantumFracture)).
- **Animaciones:** [Esfera de Bloch](https://jc-csl.github.io/animaciones-vr/animaciones/esfera-bloch/index.html) · [Entrelazamiento](https://jc-csl.github.io/animaciones-vr/animaciones/entrelazamiento-cuantico/index.html) · [BB84](https://jc-csl.github.io/animaciones-vr/animaciones/bb84-qkd/index.html) (animaciones-vr) · [Grok the Bloch Sphere](https://javafxpert.github.io/grok-bloch/).
- **D-Wave:** [Introducción al Quantum Annealing](https://docs.dwavequantum.com/en/latest/quantum_research/quantum_annealing_intro.html) · [dimod simbólico](https://docs.dwavequantum.com/en/latest/concepts/symbolic_math.html) · [dwave-samplers](https://github.com/dwavesystems/dwave-samplers) · [Advantage2 (2025)](https://www.businesswire.com/news/home/20250520948155/en/).
- **Fujitsu:** [Digital Annealer](https://global.fujitsu/en-us/local/technology/research/areas/digital-annealer) · tutorial DADK de Fujitsu (solo consulta: no se copia ni se distribuye).
- **IBM:** [IBM Quantum Platform](https://quantum.cloud.ibm.com/) · [Qiskit](https://github.com/Qiskit/qiskit) · [Rastreador de ventaja cuántica](https://quantum-advantage-tracker.github.io/) · [IBM y la Universidad de Chicago (2026)](https://dataconomy.com/2026/11/25/ibm-and-university-of-chicago-claim-verified-quantum/).
- **Ciberseguridad:** NIST [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) · [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) · [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) · IA y retículos (diciembre de 2026): [Fortune](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/), [Malwarebytes](https://www.malwarebytes.com/blog/ai/2026/12/can-ai-break-post-quantum-encryption-heres-what-anthropic-found), [CNBC](https://www.cnbc.com/2026/12/03/tech-microsoft-anthropic-quantum-crypto-nsa-warning.html), [Bloomberg Línea](https://www.bloomberglinea.com/tecnologia/anthropic-detecta-fallos-en-sistemas-de-cifrado-pero-descarta-una-amenaza-inmediata/).
- **Material de partida:** apuntes y prácticas del proyecto ANNEALING (`quantum_annealing_dwave_dimod`, J. Corrales y J. C. San Román) y manual de IBM Quantum para FP (`quantumibm`).

## Licencia
[CC BY-NC-SA 4.0](licencia_cc_by_nc_sa_4_0.md): puedes compartir y adaptar este material citando a los autores, sin uso comercial y con la misma licencia.

---

> **Declaración de uso de IA** (Guía de uso de la IA en el aula · Centro San Luis · **nivel verde**): el material parte de los apuntes y prácticas propios del profesorado. Se ha usado IA generativa (Claude, de Anthropic, con Claude Code) como asistente para la redacción y el formato, los diagramas, los simuladores interactivos, los notebooks y la búsqueda de noticias recientes, con revisión y validación del profesorado. Detalle en [DECLARACION_IA.md](DECLARACION_IA.md).
