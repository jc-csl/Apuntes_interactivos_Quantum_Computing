# Guía rápida: ejecutar en IBM Quantum y qué es el «modo ruido»

Lo imprescindible para pasar de la simulación a un ordenador cuántico real de
IBM con los ejercicios de este proyecto ([hello_world](../hello_world/) y
[tsp](../tsp/)). La teoría de cada ejercicio está en su manual.

## 1. Tres formas de ejecutar

| `MODO` | Dónde se ejecuta | Ruido | Coste | Carpeta de resultados |
|---|---|---|---|---|
| `simulador` | Tu ordenador | Ninguno: resultado matemático ideal | Gratis | `ejecuciones/simulacion/` |
| `simulador_ruido` | Tu ordenador, imitando un equipo de IBM | Modelo de ruido realista | Gratis, pero lento | `ejecuciones/simulacion/` |
| `ibm` | Ordenador cuántico real de IBM | El real | Consume cuota y espera en cola | `ejecuciones/real_quantum/` |

Los notebooks (`.ipynb`) trabajan **siempre en simulación**. El hardware real
se usa solo desde los scripts `.py`.

## 2. ¿Qué es el modo ruido?

Un ordenador cuántico real no es ideal: los qubits pierden información y las
operaciones fallan con cierta probabilidad. El modo `simulador_ruido` simula
el circuito en tu ordenador añadiendo esos fallos, con las cifras medidas en
un equipo real. `FakeFez`, el equipo usado por defecto, es una **instantánea
de calibración** del procesador Heron r2 `ibm_fez`, de 156 qubits: la misma
familia que el IBM Quantum System Two de Donostia.

Sí, tiene que ver con la **decoherencia**, pero no es lo único. El modelo
incluye tres tipos de error:

| Error | Qué es | Valor típico (Heron, mediana) |
|---|---|---|
| **Decoherencia T1** (relajación) | El qubit en $\lvert 1\rangle$ pierde energía y cae a $\lvert 0\rangle$. | T1 ≈ 145 µs |
| **Decoherencia T2** (desfase) | La superposición pierde su fase relativa y se comporta como una mezcla clásica. | T2 ≈ 90 µs |
| **Error de puerta** | Cada puerta tiene una probabilidad de aplicar una operación equivocada; las de 2 qubits (CZ) fallan mucho más que las de 1. | CZ ≈ 0,4 %; 1 qubit ≈ 0,02 % |
| **Error de lectura** | Se mide 1 cuando era 0, o al revés. | ≈ 0,8 % |

La decoherencia actúa **durante todo el tiempo** que dura el circuito, por eso
los circuitos largos sufren más. Los errores de puerta se acumulan con cada
puerta.

**¿Por qué es probabilístico?** El simulador (Qiskit Aer) **sortea en cada
shot** qué errores ocurren, según esas probabilidades. Por eso dos ejecuciones
con ruido dan resultados ligeramente distintos, igual que en el hardware.

**Además**, el circuito se **transpila** como para el equipo real: se traduce
a sus puertas nativas (`cz`, `rz`, `sx`, `x`) y se añaden SWAP para respetar
qué qubits están conectados. Así se ve cuántas puertas reales tendrá.

**Lo que no incluye el modelo:** interferencias entre qubits vecinos
(*crosstalk*), cambios de calibración (el equipo real se recalibra a diario),
fugas a otros niveles de energía y otros efectos. En el hardware real el
resultado suele ser algo peor o distinto.

**Regla práctica para estimar la calidad.** La fidelidad del circuito es
aproximadamente el producto de $(1-\text{error})$ de todas sus puertas:

| Circuito | Puertas de 2 qubits tras transpilar | Fidelidad estimada |
|---|---:|---:|
| Bell | 1 | ≈ 99 % |
| TSP nivel 1 (4 ciudades, p = 1) | ≈ 170 | ≈ 55 % |
| TSP nivel 3 (6 ciudades, p = 1) | ≈ 1100 | ≈ 0,7 % |

**Limitación:** simular con ruido es costoso en un ordenador clásico. Es
práctico hasta unos 9-12 qubits; por encima puede tardar muchísimo.

Instalación (una vez): `.\.venv\Scripts\python.exe -m pip install qiskit-aer`

## 3. Lo necesario para usar un ordenador cuántico real

1. **Cuenta e instancia** en [IBM Quantum Platform](https://quantum.cloud.ibm.com).
   La instancia determina el plan, la cuota y a qué equipos tienes acceso.
2. **Credenciales**: crea `.env` en la carpeta raíz. `.env` nunca se sube a Git.
   * **Profesor:** las claves reales se guardan **fuera del workspace**, en
     `D:\quantumibm_api_key\.env.example`, para que no lleguen a GitHub aunque
     se suba el proyecto. Cópialas:
     ```powershell
     Copy-Item ..\quantumibm_api_key\.env.example .env
     ```
   * **Alumno:** copia la plantilla del proyecto y sustituye
     `CAMBIAR_POR_TU_API_KEY` y `CAMBIAR_POR_TU_CRN` por tus valores:
     ```powershell
     Copy-Item .env.example .env      # Linux/Codespaces: cp .env.example .env
     ```
   Si dejas los `CAMBIAR_...`, el script avisa y no envía nada.
   * `IBM_QUANTUM_API_KEY`: créala en [IBM Cloud → API keys](https://cloud.ibm.com/iam/apikeys).
   * `IBM_QUANTUM_CRN`: en [Instances](https://quantum.cloud.ibm.com/instances), **Copy CRN**.
3. **Cuota**: se descuenta el **tiempo cuántico** de cada trabajo, no el tiempo
   en cola (cancelar en cola no cuesta nada). El plan Open tiene una cuota
   mensual limitada (del orden de minutos); consulta la tuya en la plataforma.

   | Shots | Tiempo cuántico aproximado por trabajo |
   |---:|---|
   | 2000-5000 | ≈ 5 s |
   | 10 000 | ≈ 5-10 s |
   | 20 000 | ≈ 10-20 s |

   Cada shot cuesta unos 0,3 ms en un Heron, más unos segundos fijos por trabajo.
   **Para ahorrar**, añade `--shots N` al comando: tiene prioridad sobre el
   archivo de parámetros. El valor real facturado queda en `resumen.md` y en
   `equipo_cuantico.txt`.
4. **Equipo**: con `NOMBRE_BACKEND = None` se usa el menos ocupado de tu
   instancia. Para el **System Two de Donostia**, escribe su nombre exacto tal
   como aparece en [Compute resources](https://quantum.cloud.ibm.com/computers)
   (por ejemplo `ibm_basquecountry`; compruébalo, depende de tu instancia). Si
   no tienes acceso, el script muestra la lista de equipos disponibles.
5. **Cola**: el trabajo puede esperar minutos u horas. Su ID aparece en pantalla
   y en `salida.txt`. Ctrl+C **no cancela** el trabajo en IBM.
6. **Sesiones**: el plan Open no admite `Session`. Cada trabajo hace su propia
   cola, por eso los scripts optimizan en local y envían **un solo trabajo**.

### Antes de enviar

* [ ] El mismo ejercicio funciona en `simulador`.
* [ ] Lo has probado en `simulador_ruido` si es pequeño.
* [ ] El circuito es corto: en el TSP, `CAPAS_QAOA = 1`.
* [ ] Shots razonables: entre 4000 y 20 000.
* [ ] `CONFIRMAR_ENVIO = True`: el script pregunta antes de gastar cuota.

### Mitigación de errores que aplican los scripts

| Opción | Qué hace |
|---|---|
| Desacoplamiento dinámico (XY4) | Aplica pulsos a los qubits que esperan para reducir el desfase (T2). |
| Twirling de puertas (TSP) | Aleatoriza los errores para que se promedien en lugar de acumularse en una dirección. |
| `NIVEL_RESILIENCIA = 1` (hello_world) | Corrige estadísticamente los errores de lectura (TREX). |

## 4. Comandos

Desde la carpeta raíz del proyecto, con las plantillas recomendadas:

```powershell
# Bell en un ordenador cuántico real
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --config practicas\ibm\hello_world\parametros.txt.realquantum

# Problema del viajero, nivel 1, en un ordenador cuántico real
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --config practicas\ibm\tsp\parametros.txt.realquantum

# Equipo concreto y reto del nivel 3
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --ibm --ciudades 6 --capas 1 --shots 20000 --backend ibm_basquecountry
```

Cada carpeta tiene un `instrucciones.txt` con más ejemplos.

## 5. Qué queda guardado de una ejecución real

`ejecuciones/real_quantum/AAAA-MM-DD_HH-MM-SS_<equipo>_<ejercicio>/`:

| Archivo | Contenido |
|---|---|
| `resumen.md` | Informe breve: imágenes, qubits, tiempo, **ordenador usado** e **indicadores de ruido** (señal conservada, fidelidad estimada, % de mediciones que el ruido estropea). Empieza por aquí |
| `equipo_cuantico.txt` | Equipo, procesador, errores medianos, T1/T2, **qubits físicos usados**, puertas tras transpilar, y por cada trabajo: **ID**, horas de creación, inicio y fin, **tiempo en cola** y **tiempo cuántico facturado** |
| `salida.txt` | Toda la salida en texto plano |
| `variables_utilizadas.txt` | Parámetros usados; sirve para repetir la ejecución con `--config` |
| PNG | Esquema del problema y resultados |

## 6. Problemas frecuentes

| Síntoma | Solución |
|---|---|
| Error de autenticación | Revisa `.env`: la clave entera, sin comillas ni espacios, y el CRN completo. |
| «No se puede usar 'nombre'» | El equipo no existe o tu instancia no tiene acceso. Elige uno de la lista mostrada. |
| El trabajo no empieza | Está en cola. Consulta su estado en la plataforma con el ID. |
| `Session` no permitida | El plan Open no la admite: deja `USAR_SESION = False`. |
| Resultado real mucho peor que el simulado | Es el ruido: reduce puertas (menos capas o ciudades) o compáralo con `simulador_ruido`. |
| `ModuleNotFoundError: qiskit_aer` | `pip install qiskit-aer` (solo para `simulador_ruido`). |
