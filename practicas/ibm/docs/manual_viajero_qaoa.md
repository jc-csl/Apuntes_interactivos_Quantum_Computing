# Manual: el problema del viajero con QAOA en IBM Quantum

Este manual acompaña al ejercicio del **problema del viajero** (TSP, *Travelling
Salesperson Problem*) resuelto con el algoritmo cuántico **QAOA**. Explica el
problema, la física y las matemáticas que hay detrás, cómo ejecutar el ejercicio
en simulador y cómo lanzarlo en un ordenador cuántico real de IBM, como el
IBM Quantum System Two de Donostia-San Sebastián.

## Índice

1. [Contenido del ejercicio](#1-contenido-del-ejercicio)
2. [Preparación del entorno](#2-preparación-del-entorno)
3. [El problema](#3-el-problema)
4. [De rutas a qubits: la formulación](#4-de-rutas-a-qubits-la-formulación)
5. [El algoritmo QAOA](#5-el-algoritmo-qaoa)
6. [Niveles recomendados](#6-niveles-recomendados)
7. [El notebook paso a paso](#7-el-notebook-paso-a-paso)
8. [El script `viajero_qaoa.py`](#8-el-script-viajero_qaoapy)
9. [Ejecución en un ordenador cuántico real](#9-ejecución-en-un-ordenador-cuántico-real)
10. [Cómo interpretar los resultados](#10-cómo-interpretar-los-resultados)
11. [Conclusiones importantes del ejercicio](#11-conclusiones-importantes-del-ejercicio)
12. [Resolución de problemas](#12-resolución-de-problemas)
13. [Ejercicios y ampliaciones](#13-ejercicios-y-ampliaciones)
14. [Referencias](#14-referencias)

Para ejecutar en IBM y entender qué es el modo ruido de forma breve, consulta la
[guía rápida de IBM Quantum](guia_rapida_ibm_quantum.md).

---

## 1. Contenido del ejercicio

Todo el ejercicio está en la carpeta [tsp/](../tsp/):

| Archivo | Para qué sirve |
|---|---|
| [viajero_qaoa.ipynb](../tsp/viajero_qaoa.ipynb) | Notebook didáctico: explica y ejecuta el ejercicio **por bloques**, siempre en **modo simulación** (ideal y, opcionalmente, con ruido). |
| [viajero_qaoa.py](../tsp/viajero_qaoa.py) | Script: simulador ideal, simulador con ruido u **ordenador cuántico real de IBM**. |
| [parametros.txt](../tsp/parametros.txt) | Variables de la ejecución, en formato `VARIABLE = valor   # mín | máx | normal | explicación`. |
| [parametros.txt.simulacion](../tsp/parametros.txt.simulacion) | Plantilla recomendada para simular (nivel 2, 3 capas). |
| [parametros.txt.realquantum](../tsp/parametros.txt.realquantum) | Plantilla recomendada para un ordenador cuántico real (nivel 1, 1 capa). |
| [instrucciones.txt](../tsp/instrucciones.txt) | Ejemplos de comandos para el modo simulación y el modo `--ibm`. |
| `ejecuciones/simulacion/` | Una carpeta por cada ejecución en simulador, con su fecha y hora. |
| `ejecuciones/real_quantum/` | Una carpeta por cada ejecución en un ordenador cuántico real, con el nombre del equipo. |

El código compartido con los demás ejercicios (lectura de parámetros, carpetas
de ejecución, credenciales) está en [comun/ejecucion.py](../comun/ejecucion.py).
Las figuras de este manual están en [imagenes/](../imagenes/) (`viajero_*.png`).

El flujo es el mismo en los dos archivos:

```text
ciudades y distancias ─► fuerza bruta (respuesta exacta)
        │
        ▼
QUBO (km + penalizaciones) ─► Hamiltoniano de Ising ─► circuito QAOA(γ, β)
                                                              │
               optimizador clásico (COBYLA) ◄── CVaR ◄── simulador exacto
                                                              │
                                ángulos óptimos ─► simulador / QPU IBM ─► rutas medidas
```

## 2. Preparación del entorno

El proyecto incluye dos scripts que crean el entorno virtual `.venv` e instalan
`requirements.txt`. Sirven tanto en un ordenador Windows como en Codespaces,
con el mismo código. Úsalos también si `.venv` se borra o se estropea:

```powershell
# Windows (PowerShell), desde la carpeta raíz del proyecto
.\preparar_entorno.ps1 -Aer
# si Windows bloquea los scripts:
powershell -ExecutionPolicy Bypass -File .\preparar_entorno.ps1 -Aer
```

```bash
# Codespaces, Linux o macOS
bash preparar_entorno.sh --aer
```

La opción `-Aer` / `--aer` instala también `qiskit-aer`, necesario solo para el
modo `simulador_ruido`. Con `-Recrear` / `--recrear` se borra `.venv` y se crea
de nuevo. Un `.venv` creado en otro sistema operativo o incompleto se detecta y
se recrea automáticamente.

`requirements.txt` incluye `qiskit` (circuitos y simulación ideal; instala
también `numpy` y `scipy`), `qiskit-ibm-runtime` (conexión con IBM),
`python-dotenv` (lee `.env`), `matplotlib` (gráficos) e `ipykernel` (notebooks).

En los comandos de este manual, `.\.venv\Scripts\python.exe` es la ruta en
Windows; en Codespaces o Linux usa `.venv/bin/python` y `/` en lugar de `\`.

### Credenciales

Solo para el ordenador cuántico real. Copia la plantilla y cambia los
marcadores `CAMBIAR_...` por tus valores (el profesor copia en su lugar
`..\quantumibm_api_key\.env.example`, con las claves reales fuera del workspace):

```powershell
Copy-Item .env.example .env      # Linux/Codespaces: cp .env.example .env
```

```text
IBM_QUANTUM_API_KEY=CAMBIAR_POR_TU_API_KEY
IBM_QUANTUM_CRN=CAMBIAR_POR_TU_CRN
```

El script lee `.env` de la raíz del proyecto. Si falta un valor, lo pide en la
terminal (la clave no se muestra al escribirla). **Nunca subas `.env` a Git**:
ya está en `.gitignore`. `.env.example` sí se sube, porque no contiene datos.
Para obtener la API key y el CRN consulta la
[guía rápida](guia_rapida_ibm_quantum.md) o el
[tutorial del circuito de Bell](tutorial_circuito_bell.md).

## 3. El problema

> Un viajero sale de la ciudad **A**, debe visitar todas las demás ciudades una
> sola vez y volver a A recorriendo el **mínimo número de kilómetros**.

Las ciudades se representan como **círculos** en un mapa de 100 × 100 km (A en
naranja). La distancia entre dos ciudades es la distancia en línea recta,
redondeada a km. Las posiciones se generan al azar con una **semilla**, así que
el mismo valor de `SEMILLA` produce siempre el mismo mapa.

![Mapa de 4 ciudades con sus distancias](../imagenes/viajero_mapa.png)

Con la semilla 7 y 4 ciudades la matriz de distancias es:

|   | A | B | C | D |
|---|---:|---:|---:|---:|
| **A** | 0 | 69 | 33 | 62 |
| **B** | 69 | 0 | 80 | 97 |
| **C** | 33 | 80 | 0 | 30 |
| **D** | 62 | 97 | 30 | 0 |

### Cuántas rutas hay

Como A está fija, una ruta es un **orden** de las otras $N-1$ ciudades: hay
$(N-1)!$ órdenes. Al ser un ciclo, cada recorrido aparece dos veces (un sentido
y el contrario), así que siempre hay al menos **dos órdenes óptimos**.

| Ciudades | Órdenes $(N-1)!$ | Qubits $(N-1)^2$ |
|---:|---:|---:|
| 4 | 6 | 9 |
| 5 | 24 | 16 |
| 6 | 120 | 25 |
| 7 | 720 | 36 |
| 10 | 362 880 | 81 |
| 20 | ≈ 1,2·10¹⁷ | 361 |

El crecimiento factorial es lo que hace difícil el TSP. Con los tamaños de este
ejercicio la **fuerza bruta** clásica tarda milisegundos: la usamos para conocer
la respuesta exacta y evaluar el resultado cuántico. El objetivo del ejercicio
no es ganar al ordenador clásico, sino **aprender a formular un problema de
optimización para un ordenador cuántico** y medir cómo se comporta el hardware.

Opción alternativa: con `CIUDADES_REALES = True` el script usa ciudades reales
(Donostia como A, Bilbao, Vitoria-Gasteiz, Pamplona, Baiona, Eibar, Tolosa y
Zarautz) con distancias en línea recta.

## 4. De rutas a qubits: la formulación

### 4.1 Codificación

Se usa una variable binaria por pareja *(ciudad, posición)*:

$$x_{c,t} = 1 \iff \text{la ciudad } c \text{ se visita en la posición } t, \qquad c=1..m,\; t=0..m-1,\; m=N-1$$

Cada variable es un qubit, con índice $k = (c-1)\,m + t$. Una ruta válida es una
**matriz de permutación**: un único 1 en cada fila (cada ciudad una vez) y en
cada columna (una ciudad por posición).

![Codificación de la ruta óptima en una matriz de qubits](../imagenes/viajero_codificacion.png)

En Qiskit las cadenas medidas se escriben con el **qubit 0 a la derecha**. La
ruta óptima `A → B → D → C → A` corresponde a la cadena `010100001`.

### 4.2 Función de coste (QUBO)

Un **QUBO** es un polinomio de grado 2 en variables binarias. El nuestro suma
la distancia recorrida (dividida por la distancia máxima, para que valga como
mucho 1 por tramo)

$$C_{dist} = \sum_c d_{A,c}\,x_{c,0} \;+\; \sum_{t=0}^{m-2}\sum_{i\neq j} d_{ij}\,x_{i,t}\,x_{j,t+1} \;+\; \sum_c d_{c,A}\,x_{c,m-1}$$

y unas **penalizaciones** que valen 0 si se cumplen las reglas:

$$C_{pen} = P\sum_{c}\Big(1-\sum_t x_{c,t}\Big)^2 \;+\; P\sum_{t}\Big(1-\sum_c x_{c,t}\Big)^2$$

* El primer término exige que cada ciudad se visite exactamente una vez.
* El segundo, que en cada posición haya exactamente una ciudad.
* Si $P$ es mayor que la distancia normalizada máxima (1), cualquier asignación
  inválida cuesta más que cualquier ruta. Por defecto `FACTOR_PENALIZACION = 2`.

Al desarrollar el cuadrado se usa que $x^2=x$:
$(1-\sum_k x_k)^2 = 1 - \sum_k x_k + 2\sum_{k<l}x_kx_l$.

Comprobación incluida en el notebook: en las rutas válidas, energía × $d_{max}$
= km exactos.

Si `VOLVER_AL_ORIGEN = False`, desaparece el último término de $C_{dist}$ y el
recorrido es un camino abierto que empieza en A.

### 4.3 Hamiltoniano de Ising

El ordenador cuántico mide en la base $Z$, cuyo valor es $z=+1$ para $|0\rangle$
y $z=-1$ para $|1\rangle$. Con el cambio $x=(1-z)/2$ el QUBO se convierte en un
**Hamiltoniano de Ising**:

$$H_C = \text{cte} + \sum_k h_k Z_k + \sum_{k<l} J_{kl}\, Z_k Z_l$$

Su estado de mínima energía es la ruta óptima. Los coeficientes se dividen por
el mayor de ellos para que los ángulos del circuito tengan una escala similar
en todos los tamaños. Con 4 ciudades y el mezclador XY, $H_C$ tiene 30
términos (9 $Z$ y 21 $ZZ$).

## 5. El algoritmo QAOA

### 5.1 Idea

QAOA prepara el estado

$$|\psi(\boldsymbol\gamma,\boldsymbol\beta)\rangle = \prod_{k=1}^{p} e^{-i\beta_k H_M}\, e^{-i\gamma_k H_C}\;|\psi_0\rangle$$

aplicando $p$ capas («capas» = `CAPAS_QAOA`) de dos operadores:

* **Coste** $e^{-i\gamma H_C}$: puertas `RZZ(2γJ)` y `RZ(2γh)`. Cada cadena de bits
  recibe una fase proporcional a su energía.
* **Mezcla** $e^{-i\beta H_M}$: hace interferir unas cadenas con otras; con los
  ángulos adecuados, la probabilidad se concentra en las de baja energía.

Es una versión discreta y corta del **recocido cuántico**: si $p\to\infty$ y los
ángulos varían lentamente, el estado sigue al fundamental (teorema adiabático).
Con $p$ pequeño, un **optimizador clásico** ajusta los $2p$ ángulos: es un
algoritmo **híbrido cuántico-clásico**.

### 5.2 Dos mezcladores

| | Mezclador **X** (QAOA de libro) | Mezclador **XY** (recomendado) |
|---|---|---|
| Estado inicial | $\lvert+\rangle^{\otimes n}$: las $2^n$ cadenas | un **estado W** por posición: superposición de las $m$ ciudades |
| Puerta de mezcla | `RX(2β)` en cada qubit | `XX+YY(2β)` entre ciudades de una misma posición (anillo) |
| Regla «una ciudad por posición» | penalizada | se cumple siempre: no hace falta penalizarla |
| Estados relevantes | $2^n$ | $m^m$ |
| 6 ciudades | 33 554 432 estados, 120 válidos | 3125 estados, 120 válidos |

La puerta `XX+YY` intercambia $|01\rangle \leftrightarrow |10\rangle$ y deja
$|00\rangle$ y $|11\rangle$ igual: conserva el número de unos de cada columna.
El circuito nunca sale del subespacio «una ciudad por posición» (en un equipo
ideal). Es la idea del *Quantum Alternating Operator Ansatz* de Hadfield et al.

El estado W de $k$ qubits, $(|10..0\rangle + |01..0\rangle + \dots)/\sqrt{k}$,
se prepara con una `X`, y $k-1$ parejas `CRY` + `CX` que van repartiendo la
probabilidad.

En nuestras pruebas (simulación ideal, $p=2$, 4 ciudades) el mezclador X
consigue un 31 % de rutas válidas y el XY un 94 %. Con 6 ciudades la diferencia
es enorme: el X apenas supera al azar y el XY da un 56 % de rutas válidas.

### 5.3 Función objetivo: CVaR

En lugar de la energía media, se minimiza el **CVaR** (*Conditional Value at
Risk*): la energía media del mejor $\alpha$ de las mediciones
(`CVAR_ALPHA = 0.5`). Premia concentrar probabilidad en rutas muy buenas, que es
lo que importa porque al final nos quedamos con la mejor ruta medida.

Si $\alpha$ es muy pequeño aparece un efecto de **saturación**: en cuanto la ruta
óptima acumula una probabilidad $\alpha$, el CVaR ya vale la energía del óptimo
y el optimizador deja de mejorar. Con $\alpha = 0{,}25$ el óptimo se estancaba
cerca del 25 %; con $\alpha = 0{,}5$ se obtuvieron los mejores resultados en
todos los tamaños probados.

![Paisaje del CVaR para p = 1](../imagenes/viajero_paisaje.png)

### 5.4 Simulación exacta y optimización

Optimizar requiere evaluar el circuito cientos o miles de veces. Ambos archivos
incluyen un **simulador exacto a medida** (NumPy):

* el operador de coste es diagonal: basta multiplicar cada amplitud por $e^{-i\gamma E}$;
* el mezclador se aplica como rotaciones de 2×2;
* con el mezclador XY trabaja solo en el subespacio de $m^m$ estados.

El notebook comprueba que coincide con `Statevector` de Qiskit aplicado al
circuito real (diferencia ≈ 10⁻¹⁶). Gracias al subespacio XY, los ángulos se
optimizan en local incluso para 7 ciudades (36 qubits) en unos 20 segundos.

El optimizador es **COBYLA** (sin gradientes), lanzado desde una **rampa lineal**
(γ crece y β decrece, como en un recocido) y desde varios puntos aleatorios.

### 5.5 Medición y decodificación

Con los ángulos óptimos se ejecuta el circuito y se mide `SHOTS` veces. Cada
cadena se decodifica: si no es una matriz de permutación se descarta; si lo es,
se calcula su longitud. El resultado del algoritmo es **la ruta más corta entre
las medidas**.

## 6. Niveles recomendados

### Fórmula: de ciudades a qubits

$$\text{qubits} = (N-1)^2 \qquad\text{(una variable por pareja ciudad-posición; A queda fija como salida)}$$

| `NUM_CIUDADES` | 3 (mín.) | 4 | 5 | 6 | 7 | 8 (máx.) |
|---|---:|---:|---:|---:|---:|---:|
| Qubits | 4 | 9 | 16 | 25 | 36 | 49 |
| Estados del subespacio XY, $(N-1)^{N-1}$ | 4 | 27 | 256 | 3125 | 46 656 | 823 543 |
| Tiempo en simulador (p = 2) | < 1 s | ~2 s | ~3 s | ~4 s | ~20 s | ~8 min |

El máximo es 8 porque el simulador exacto trabaja con $(N-1)^{N-1}$ estados:
con 9 ciudades serían 16,8 millones (unas 20 veces más que con 8) y no cabe en
memoria a un ritmo razonable. `parametros.txt` muestra los qubits de cada valor
en su comentario (`mín: 3 (4 qubits) | máx: 8 (49 qubits) | normal: 4 (9 qubits)`),
y `salida.txt` los indica al principio de cada ejecución.

### Niveles

| | Nivel 1 · Básico | Nivel 2 · Intermedio | Nivel 3 · Reto QPU | Extremo | Máximo |
|---|---:|---:|---:|---:|---:|
| `NUM_CIUDADES` | **4** | **5** | **6** | 7 | 8 |
| Qubits | 9 | 16 | 25 | 36 | 49 |
| Órdenes de visita | 6 | 24 | 120 | 720 | 5040 |
| Estados del subespacio XY | 27 | 256 | 3125 | 46 656 | 823 543 |
| Optimización local (p = 2) | ~2 s | ~2 s | ~4 s | ~20 s | ~8 min |
| Puertas 2q tras transpilar, p = 1 | ~170 | ~500 | ~1100 | — | — |
| Puertas 2q tras transpilar, p = 2 | ~340 | ~1000 | ~2400 | ~4500 | — |
| Fidelidad estimada, p = 1 | ~55 % | — | ~0,7 % | — | — |
| Rutas válidas, ideal p = 2 | 96 % | 76 % | 55 % | 38 % | 24 % |
| Ruta óptima, ideal p = 2 | 33 % | 7 % | 1,2 % | 0,1 % | 0,03 % |
| ¿Óptimo encontrado? (ideal) | sí | sí | sí | sí | sí |

Puertas y fidelidad: transpilación con nivel 3 para `FakeFez` (copia local de
un Heron r2 de 156 qubits); la fidelidad es el producto de $(1-\text{error})$ de
cada puerta, una estimación pesimista pero orientativa. Mapa con `SEMILLA = 7`.

* **Nivel 1** sirve para aprender el flujo completo. En un QPU real el circuito
  es lo bastante corto para que el óptimo aparezca con claridad.
* **Nivel 2** muestra cómo crece el problema. En hardware conviene `CAPAS_QAOA = 1`.
* **Nivel 3** es el experimento interesante para el **IBM Quantum System Two de
  Donostia**: 25 qubits y más de mil puertas de dos qubits. Está en el límite de
  lo que el hardware actual ejecuta con calidad; sirve para medir tiempo
  cuántico, cola, uso de qubits y degradación por ruido frente a la predicción
  ideal, que el script calcula siempre.

![Nivel 3 en simulador: la ruta óptima de 243 km encontrada por QAOA](../imagenes/viajero_mapa_6.png)

![Nivel 3: probabilidad de cada una de las 120 rutas (en rojo, las dos óptimas)](../imagenes/viajero_probabilidades_6.png)

## 7. El notebook paso a paso

Abre [tsp/viajero_qaoa.ipynb](../tsp/viajero_qaoa.ipynb) en VS Code, selecciona el
kernel `.venv` (ver [manual de Jupyter](manual_jupyter_vscode.md)) y ejecuta
las celdas **en orden** con Mayús+Intro. El notebook trabaja **siempre en modo
simulación**, así que *Ejecutar todo* es seguro. El ordenador cuántico real se
usa con el script (sección 8).

| Sección | Qué se hace | Qué observar |
|---|---|---|
| 0. Configuración | Variables del ejercicio | Cambia `NUM_CIUDADES` y vuelve a ejecutar desde aquí |
| 1. Ciudades | Mapa y matriz de distancias | Círculos y km de cada tramo |
| 2. Fuerza bruta | Todas las rutas | Siempre dos óptimos (ida y vuelta) |
| 3. Codificación | Ruta ↔ cadena de bits | Solo $(N-1)!$ de $2^n$ cadenas son rutas |
| 4. QUBO | Distancias + penalizaciones | Energía × $d_{max}$ = km |
| 5. Ising | `SparsePauliOp` | Términos Z y ZZ |
| 6. Circuito | Estado W, coste y mezcla | Número de puertas de 2 qubits |
| 7. Simulador | Simulador exacto vs Qiskit | Diferencia ≈ 10⁻¹⁶ |
| 8. Paisaje | CVaR sobre (γ, β) con p = 1 | Zonas oscuras = buenos ángulos |
| 9. Optimización | COBYLA desde varios puntos | Curva de convergencia |
| 10. Medición | `StatevectorSampler` y análisis | Rutas válidas, óptimo, mejor ruta |
| 11. X vs XY | Comparación de mezcladores | Ventaja del XY |
| 12. Transpilación | Circuito para un Heron (sin conexión) | Puertas, profundidad, fidelidad |
| 13. Ruido *(opcional)* | `FakeFez` + Aer | Pérdida de calidad por ruido |
| 14. Hardware real | Cómo pasar al script con `--ibm` | — |
| 15. Ejercicios | Propuestas | |

Resultado típico del nivel 1 en el simulador ideal:

![Resultado del nivel 1 en el simulador](../imagenes/viajero_resultado_4.png)

## 8. El script `viajero_qaoa.py`

### 8.1 Uso

Desde la carpeta raíz del proyecto ([tsp/instrucciones.txt](../tsp/instrucciones.txt)
tiene más ejemplos):

```powershell
# Simulación con practicas/ibm/tsp/parametros.txt
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py

# Plantillas recomendadas
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --config practicas\ibm\tsp\parametros.txt.simulacion
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --config practicas\ibm\tsp\parametros.txt.realquantum

# Cambiar variables sin editar el archivo
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --ciudades 5 --capas 3
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --modo simulador_ruido --capas 1
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --set CIUDADES_REALES=True --ciudades 6

# Ordenador cuántico real
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --ibm --capas 1
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --ibm --ciudades 6 --capas 1 --shots 20000 --backend ibm_basquecountry
```

Argumentos: `--ibm`, `--modo`, `--ciudades`, `--capas`, `--shots`, `--backend`,
`--semilla`, `--mezclador`, `--estrategia`, `--set VARIABLE=valor` (cualquier
variable, repetible), `--config ARCHIVO` y `--sin-graficos`. Tienen prioridad
sobre el archivo de parámetros.

> **`--config` sustituye a `parametros.txt`.** Con
> `--config practicas\ibm\tsp\parametros.txt.simulacion` se leen **solo** los valores de la
> plantilla (5 ciudades) y se ignoran los cambios hechos en `parametros.txt`.
> Para usar tu `parametros.txt`, ejecuta sin `--config`. La segunda línea de
> `salida.txt` indica siempre qué archivo de parámetros se ha leído.

### 8.2 Configuración: `parametros.txt`

Las variables no están en el código: se leen de
[tsp/parametros.txt](../tsp/parametros.txt). Cada línea indica el valor, su
rango lógico y el valor normal (por defecto):

```text
NUM_CIUDADES = 4                    # mín: 3 | máx: 8 | normal: 4 | ciudades incluida la salida A; ...
CAPAS_QAOA = 2                      # mín: 1 | máx: 5 | normal: 2 | capas p; ... En QPU real usa 1 ...
MODO = simulador                    # opciones: simulador, simulador_ruido, ibm | normal: simulador | ...
```

El script **comprueba** cada valor: un número fuera de rango, una opción
inexistente o una variable mal escrita detienen la ejecución con un mensaje
claro (por ejemplo `CAPAS_QAOA = 9 fuera de rango (mín: 1 | máx: 5 | normal: 2)`
o `variable desconocida 'CAPA'`). Si `parametros.txt` no existe, se crea con los
valores normales.

| Variable | Normal | Rango u opciones | Significado |
|---|---|---|---|
| `NUM_CIUDADES` | 4 (9 qubits) | 3 (4 qubits) - 8 (49 qubits) | Tamaño; qubits = (N-1)²; ver la sección 6 |
| `SEMILLA` | 7 | 0-99999 | Mapa aleatorio reproducible |
| `VOLVER_AL_ORIGEN` | True | True/False | Ciclo (vuelve a A) o camino abierto |
| `CIUDADES_REALES` | False | True/False | Ciudades vascas reales en lugar de A, B, C... |
| `MODO` | simulador | simulador, simulador_ruido, ibm | Dónde se ejecuta |
| `NOMBRE_BACKEND` | None | texto | Equipo de IBM; None = el menos ocupado |
| `BACKEND_FALSO` | FakeFez | FakeFez, FakeMarrakesh... | Equipo imitado en simulador_ruido |
| `SHOTS` | 4000 | 100-100000 | Mediciones del circuito final |
| `NIVEL_TRANSPILACION` | 3 | 0-3 | 3 minimiza puertas |
| `CONFIRMAR_ENVIO` | True | True/False | Pregunta antes de gastar cuota |
| `USAR_SESION` | False | True/False | `Session` de Runtime para optimizar_qpu |
| `MEZCLADOR` | xy | xy, x | xy recomendado |
| `CAPAS_QAOA` | 2 | 1-5 | Capas p; en hardware real, 1 desde 5 ciudades |
| `ESTRATEGIA_PARAMETROS` | auto | auto, optimizar_simulador, rampa, optimizar_qpu | Cómo se obtienen los ángulos |
| `CVAR_ALPHA` | 0.5 | 0.05-1.0 | Fracción del CVaR (1.0 = media clásica) |
| `FACTOR_PENALIZACION` | 2.0 | 1.1-5.0 | Peso de las reglas frente a la distancia máxima |
| `DELTA_GAMMA`, `DELTA_BETA` | 1.5, 0.6 | 0.5-3.0, 0.1-1.2 | Amplitud de la rampa lineal |
| `MAX_ITERACIONES` | 300 | 50-2000 | COBYLA por arranque (simulador) |
| `REINICIOS_OPTIMIZADOR` | 4 | 0-20 | Arranques aleatorios extra |
| `MAX_ITERACIONES_QPU` | 20 | 5-100 | Trabajos con optimizar_qpu |
| `LIMITE_QUBITS_SIMULADOR` | 20 | 9-24 | Máximo para el mezclador X en simulador |
| `LIMITE_QUBITS_QISKIT` | 16 | 9-20 | Por encima, se muestrea con el simulador NumPy |
| `NUM_RUTAS_GRAFICO` | 6 | 1-9 | Rutas en `mejores_rutas.png` |
| `MOSTRAR_GRAFICOS` | False | True/False | Abre ventanas además de guardar los PNG |
| `CARPETA_EJECUCIONES` | ejecuciones | texto | Carpeta de resultados dentro de `practicas/ibm/tsp/` |

**Plantillas.** [parametros.txt.simulacion](../tsp/parametros.txt.simulacion)
(nivel 2, 3 capas) y [parametros.txt.realquantum](../tsp/parametros.txt.realquantum)
(nivel 1, 1 capa, 10 000 shots, `MODO = ibm`) son las configuraciones
recomendadas para una ejecución normal. Úsalas con `--config` o cópialas sobre
`parametros.txt`.

### 8.3 Estrategias para los ángulos

* **`auto`** (por defecto): optimiza en el simulador exacto si cabe en memoria
  (hasta 8 ciudades con XY, 20 qubits con X); si no, usa la rampa.
* **`optimizar_simulador`**: el bucle híbrido se hace en local y la QPU solo
  ejecuta **un trabajo** final. Es lo más económico y lo recomendado.
* **`rampa`**: ángulos fijos sin optimizar (γ sube hasta `DELTA_GAMMA`, β baja
  desde `-DELTA_BETA`). Útil cuando no se puede simular.
* **`optimizar_qpu`**: bucle híbrido real; cada evaluación es un trabajo en la
  QPU (hasta `MAX_ITERACIONES_QPU + 1` trabajos). Parte de los ángulos
  optimizados en el simulador (si cabe en memoria), da pasos pequeños para
  adaptarlos al ruido del equipo y se queda con la mejor evaluación medida.
  Muy costoso en tiempo y cuota. Con
  `USAR_SESION = True` las iteraciones no vuelven a la cola, pero las sesiones
  no están disponibles en el plan Open.

### 8.4 Resultados de cada ejecución

Cada ejecución crea su propia carpeta con la fecha y la hora, separada según
dónde se ejecutó:

```text
practicas/ibm/tsp/ejecuciones/
├── simulacion/
│   ├── 2026-11-27_10-48-35_simulador_4ciudades/
│   └── 2026-11-27_10-48-46_ruido_fake_fez_4ciudades/
└── real_quantum/
    └── 2026-12-01_09-30-12_ibm_basquecountry_6ciudades/    ← nombre del equipo real
```

| Archivo | Contenido |
|---|---|
| `resumen.md` | **Informe breve** de la ejecución: esquema del problema y mejores rutas insertados, número de ciudades, qubits, tiempo de ejecución del script, tabla QAOA frente al azar y conclusión. En VS Code se abre con la vista previa (Ctrl+Shift+V) |
| `variables_utilizadas.txt` | Valores usados, en el mismo formato que `parametros.txt`, más datos calculados (tipo de ejecución, óptimo exacto, ángulos, mejor ruta, tiempo). Sirve para repetir la ejecución: `--config <carpeta>/variables_utilizadas.txt` |
| `problema.png` | Esquema del problema: ciudades como círculos, **distancia en km entre cada par**, matriz de distancias y tamaño (órdenes, qubits) |
| `salida.txt` | Toda la salida en texto plano: problema, solución exacta, modelo cuántico, ejecución, resultados y conclusión |
| `mejores_rutas.png` | La **mejor ruta medida** y las **siguientes mejores**, con los km de cada tramo, el total, la diferencia con el óptimo y su frecuencia. El subtítulo indica ciudades, qubits, dónde se ejecutó y el tiempo de ejecución |
| `probabilidades.png` | Probabilidad medida de cada orden de visita, del más corto al más largo |
| `equipo_cuantico.txt` | Solo si se usa un equipo: nombre, procesador, errores, T1/T2, qubits físicos usados, ID de cada trabajo, tiempo en cola y tiempo cuántico facturado |

Durante la ejecución, una línea de la terminal se **actualiza en el mismo sitio**
con el arranque del optimizador, el tiempo transcurrido y una estimación del
tiempo restante; al empezar se imprime además una estimación máxima. Con un
equipo de IBM, la misma línea muestra el estado del trabajo (en cola,
ejecutándose). Esa línea no se copia en `salida.txt`.

```text
Estimación: 14.5 ms por evaluación × hasta 1500 evaluaciones (5 arranques × 300) -> como máximo ≈ 22 s
  Optimizando: arranque 3/5 · evaluación 688 · 9 s transcurridos · quedan ≈ 11 s
```

**Indicadores de funcionamiento** (sección 6 de `salida.txt` y tabla del
`resumen.md`). Comparan lo medido con lo ideal sin ruido y con el azar:

| Indicador | Qué indica |
|---|---|
| Rutas válidas y ruta óptima | Medido frente a la predicción ideal y al azar |
| Respetan «una ciudad por posición» | El circuito XY ideal lo cumple siempre (100 %): lo que falta es efecto directo del **ruido** |
| Fidelidad estimada del circuito | Producto de $(1-\text{error})$ de todas las puertas y medidas: probabilidad de ejecutarse sin ningún error |
| Señal ideal conservada | $(\text{medido} - \text{azar}) / (\text{ideal} - \text{azar})$ de las rutas válidas: 100 % = sin ruido, 0 % = solo ruido |

En la simulación con ruido de 4 ciudades, la fidelidad estimada (51,6 %) y la
señal conservada medida (51,7 %) coinciden: la fidelidad es un buen predictor.

Para ejecuciones antiguas sin `resumen.md`:
`viajero_qaoa.py --resumen <carpeta>` lo crea a partir de su `salida.txt`.

Extracto de `salida.txt` (nivel 1, simulador):

```text
5. RESULTADOS
-------------
Mediciones totales: 4000

                                          QAOA       al azar
Rutas válidas                          96.45 %        1.17 %
Ruta óptima                            32.63 %        0.39 %
Ruta óptima entre las válidas          33.83 %       33.33 %
Amplificación de la ruta óptima frente al azar: x84

Mejores recorridos medidos, de menor a mayor distancia (cada recorrido incluye su sentido contrario):
  Nº  Ruta                      km  diferencia      medida
  1   A -> C -> D -> B -> A    229      óptima     32.63 %
  2   A -> B -> C -> D -> A    241      +12 km     31.87 %
  3   A -> D -> B -> C -> A    272      +43 km     31.95 %

6. CONCLUSIÓN
-------------
Mejor ruta encontrada por QAOA: A -> C -> D -> B -> A
Distancia: 33 + 30 + 97 + 69 = 229 km (medida 32.63 %)
Óptimo exacto: 229 km
Resultado: ÓPTIMO ENCONTRADO
```

## 9. Ejecución en un ordenador cuántico real

### 9.1 El IBM Quantum System Two de Donostia

El ordenador cuántico instalado en Donostia-San Sebastián es un IBM Quantum
System Two con un procesador **Heron** de 156 qubits. Para usarlo:

1. Entra en [Compute resources](https://quantum.cloud.ibm.com/computers) con tu
   cuenta y comprueba el **nombre exacto** del equipo y si tu instancia tiene
   acceso (depende del plan y de la instancia asociada al CRN).
2. Escríbelo en `NOMBRE_BACKEND` (por ejemplo `"ibm_basquecountry"`) o pásalo
   con `--backend`. Si el nombre no existe o no es accesible, el script muestra
   la lista de equipos disponibles para tu instancia.
3. Con `NOMBRE_BACKEND = None` se usa el equipo operativo menos ocupado.

### 9.2 Lista de comprobación antes de enviar

* [ ] El simulador ideal funciona con la misma configuración.
* [ ] Partes de la plantilla [parametros.txt.realquantum](../tsp/parametros.txt.realquantum).
* [ ] Para el nivel 1, has probado `--modo simulador_ruido`.
* [ ] `CAPAS_QAOA = 1` para los niveles 2 y 3.
* [ ] Has revisado tu cuota disponible en la plataforma y elegido los shots
  (sección 9.5; `--shots 10000` para ahorrar).
* [ ] `.env` contiene la API key y el CRN.

El script pide confirmación (`CONFIRMAR_ENVIO`) antes de enviar el trabajo.

### 9.3 Qué hace el script en modo `ibm`

1. Conecta con `QiskitRuntimeService` usando `.env` y elige el equipo **antes**
   de crear la carpeta de resultados, para que su nombre forme parte de ella:
   `practicas/ibm/tsp/ejecuciones/real_quantum/AAAA-MM-DD_HH-MM-SS_<equipo>_<N>ciudades/`.
2. Optimiza los ángulos en local (sin gastar tiempo de QPU).
3. Transpila el circuito para el equipo elegido (`NIVEL_TRANSPILACION = 3`) e
   informa de qubits, profundidad y puertas de dos qubits.
4. Envía **un trabajo** con `SamplerV2`, con desacoplamiento dinámico (XY4) y
   *twirling* de puertas para reducir el efecto del ruido.
5. Espera el resultado e informa de tres tiempos:
   * **tiempo de espera**: lo que ha esperado tu ordenador (incluye cola);
   * **tiempo en cola**: desde la creación del trabajo hasta que empieza a ejecutarse;
   * **tiempo cuántico facturado** (`job.usage()`): lo que descuenta de tu cuota.
6. Decodifica las mediciones, compara con la fuerza bruta y guarda los gráficos.
7. Guarda `equipo_cuantico.txt`: equipo, procesador, errores medianos de las
   puertas y de la lectura, T1/T2, **qubits físicos usados**, puertas tras
   transpilar y, por cada trabajo, su ID, horas de creación, inicio y fin,
   tiempo en cola y tiempo cuántico facturado. `salida.txt` indica al principio
   `Tipo de ejecución: ORDENADOR CUÁNTICO REAL: <equipo>`.

El ID del trabajo aparece en pantalla: si interrumpes el script, el trabajo
sigue en IBM y puedes consultarlo en la plataforma.

### 9.4 Experimento recomendado para el nivel 3

```powershell
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --ibm --ciudades 6 --capas 1 --shots 20000 --backend <nombre_del_equipo>
```

* **Qué se mide**: tiempo cuántico, tiempo en cola, número de qubits físicos y
  puertas tras transpilar, y la calidad de la solución.
* **Qué esperar**: la predicción ideal con p = 1 es ~29 % de rutas válidas y
  ~0,55 % de óptimo. Con unas 1100 puertas de dos qubits el ruido reduce mucho
  esas cifras; el criterio de éxito razonable es medir **rutas válidas muy por
  encima del azar** (0,00036 %) y, si hay suerte, la ruta óptima. Por eso se
  recomiendan más shots: cada ruta válida medida es información útil.
* **Tiempo cuántico**: depende del equipo, los shots y el *twirling*; para un
  trabajo de este tamaño suele estar en el orden de segundos a decenas de
  segundos. El script muestra el valor real facturado.
* Compara el resultado con el del nivel 1 en el mismo equipo para ver cómo se
  degrada la calidad al crecer el circuito.

### 9.5 Coste en tiempo cuántico y cómo ahorrar

Solo se cobra el tiempo que el procesador está ocupado con tu trabajo, no la
espera en cola. En un Heron cada shot cuesta unos 0,3 ms (circuito y reinicio
de los qubits), más unos segundos fijos por trabajo (preparación y *twirling*):

| Shots | Tiempo cuántico aproximado | Rutas válidas esperadas con 5 ciudades |
|---:|---|---:|
| 4000 | ≈ 5 s | ~300 |
| 10 000 | ≈ 5-10 s | ~800 |
| 20 000 (plantilla) | ≈ 10-20 s | ~1600 |

Para ahorrar cuota sin editar la plantilla, añade `--shots` al comando:

```powershell
.\.venv\Scripts\python.exe practicas\ibm\tsp\viajero_qaoa.py --config practicas\ibm\tsp\parametros.txt.realquantum --shots 10000
```

El tiempo real facturado aparece en `resumen.md` y en `equipo_cuantico.txt`.

### 9.6 Coste de las estrategias

| Estrategia | Trabajos en QPU | Comentario |
|---|---:|---|
| `optimizar_simulador` / `rampa` | 1 | Recomendado |
| `optimizar_qpu` sin sesión | hasta 21 | Cada iteración vuelve a la cola |
| `optimizar_qpu` con sesión | hasta 21 | Sin colas intermedias; no disponible en el plan Open |

## 10. Cómo interpretar los resultados

El script y el notebook muestran tres métricas, comparadas con dos referencias:

| Métrica | Significado | Referencia «al azar» |
|---|---|---|
| Rutas válidas | % de mediciones que son una ruta | cadenas de bits aleatorias: $(N-1)!/2^n$ |
| Ruta óptima | % de mediciones que son un óptimo | $n_{opt}/2^n$ |
| Óptimo entre rutas válidas | ¿prefiere QAOA las rutas cortas? | ruta válida aleatoria: $n_{opt}/(N-1)!$ |

Conclusiones de las simulaciones (honestas):

* **QAOA concentra la probabilidad en rutas válidas** muchísimo más que el azar:
  de un 1,2 % a un 96 % con 4 ciudades, y de un 0,00036 % a un 55 % con 6. El
  óptimo se amplifica por factores de decenas (4 ciudades) a cientos de miles
  (6 ciudades).
* **La preferencia por rutas cortas entre las válidas es leve** con pocas capas:
  con 4 ciudades las rutas miden 229, 241 y 272 km y QAOA las reparte casi por
  igual; con 5 y 6 ciudades el óptimo sale algo más que al azar (9,8 % frente a
  8,3 %; 2,7 % frente a 1,7 %). Las diferencias de km son pequeñas frente a las
  penalizaciones. Es una limitación conocida de QAOA con pocas capas en el TSP.
* En la práctica se **muestrea y se elige la mejor ruta medida**; así se encuentra
  el óptimo en todos los niveles en simulación.
* En hardware real el **ruido** reduce el porcentaje de rutas válidas. Con el
  modelo de ruido de un Heron (nivel 1, p = 1) se pasa del 75 % ideal a un ~39 %,
  y el óptimo sigue apareciendo:

![Nivel 1 con el modelo de ruido de un Heron](../imagenes/viajero_ruido_4.png)

## 11. Conclusiones importantes del ejercicio

Lo que conviene saber antes de sacar conclusiones o de ejecutar en hardware:

1. **El mezclador X estándar no sirve a partir de 6 ciudades.** Con 25 qubits la
   QAOA de libro, con 2-3 capas, da resultados **iguales al azar**: las 120 rutas
   válidas se pierden entre 33 millones de cadenas de bits. Por eso el
   ejercicio usa por defecto el **mezclador XY** con estado inicial W, que
   respeta siempre «una ciudad por posición». Funciona mucho mejor y permite
   optimizar los ángulos en local en segundos incluso con 6-7 ciudades (solo
   $m^m$ estados relevantes). El mezclador X sigue disponible
   (`MEZCLADOR = x`) para comparar.
2. **QAOA aprende sobre todo a respetar las reglas, no tanto a preferir rutas
   cortas.** Multiplica muchísimo la probabilidad de medir rutas válidas
   frente al azar, pero entre las válidas la preferencia por las cortas es
   leve. Con 6 ciudades, la óptima aparece un 2,7 % de las veces entre las
   rutas válidas, frente a un 1,7 % al azar. El óptimo se encuentra porque se
   **mide muchas veces y se elige la mejor ruta medida**.
3. **El nivel 3 en hardware real está al límite.** Con unas 1100 puertas de dos
   qubits, la fidelidad estimada es de solo un ~0,7 %. En un QPU real, como el
   de Donostia, lo razonable es esperar **rutas válidas muy por encima del
   azar**, no necesariamente el óptimo. El nivel 1 (~170 puertas, ~55 %) sí
   suele mostrar el óptimo con claridad.
4. **Nombre del equipo de Donostia.** `ibm_basquecountry` es un ejemplo **no
   verificado**. Compruébalo en
   [Compute resources](https://quantum.cloud.ibm.com/computers); el acceso
   depende de tu instancia. Si el nombre no es válido, el script muestra la
   lista de equipos accesibles.
5. **Modo con ruido.** Necesita `qiskit-aer`, que no está en `requirements.txt`
   (instálalo con `preparar_entorno -Aer`/`--aer`). Solo es práctico con
   4 ciudades: por encima la simulación con ruido es muy lenta. Qué es y qué
   errores modela: [guía rápida](guia_rapida_ibm_quantum.md#2-qué-es-el-modo-ruido).
6. **Notebooks y scripts.** Los notebooks trabajan siempre en simulación; el
   hardware real se usa solo desde `viajero_qaoa.py`, que deja registro de cada
   ejecución en `ejecuciones/real_quantum/`.
7. **Escala del problema.** Con 4-6 ciudades la fuerza bruta clásica tarda
   milisegundos: el objetivo es aprender a formular problemas para un
   ordenador cuántico y medir el comportamiento del hardware, no superar al
   ordenador clásico.

## 12. Resolución de problemas

| Problema | Solución |
|---|---|
| `ModuleNotFoundError: qiskit_aer` | Solo para `simulador_ruido`: `pip install qiskit-aer` |
| «Demasiado grande para el simulador exacto» | Usa `MEZCLADOR = "xy"`, menos ciudades, `ESTRATEGIA = "rampa"` o `MODO = "ibm"` |
| La simulación con ruido tarda mucho | Es normal por encima de 9 qubits; úsala solo en el nivel 1 |
| «No se puede usar 'nombre'» | El equipo no existe o tu instancia no tiene acceso; usa uno de la lista que se muestra |
| Error de autenticación | Revisa `IBM_QUANTUM_API_KEY` e `IBM_QUANTUM_CRN` en `.env` |
| El trabajo tarda mucho | Está en cola; consulta su estado en la plataforma con el ID mostrado |
| Session no permitida | El plan Open no admite sesiones: `USAR_SESION = False` |
| No aparece ninguna ruta válida en QPU | Circuito demasiado ruidoso: baja a `CAPAS_QAOA = 1`, menos ciudades o más shots |
| Quiero ver los gráficos en ventanas | `--set MOSTRAR_GRAFICOS=True`; siempre se guardan en la carpeta de la ejecución |
| «fuera de rango» o «variable desconocida» | Revisa `parametros.txt`: cada línea indica mín, máx y opciones válidas |
| No existe `.venv` o está roto | `.\preparar_entorno.ps1` (Windows) o `bash preparar_entorno.sh` (Codespaces/Linux) |

## 13. Ejercicios y ampliaciones

1. **Semillas**: cambia `SEMILLA` y busca mapas donde el óptimo destaque más.
2. **Capas**: compara p = 1, 2 y 3 en simulador y en puertas transpiladas.
3. **CVaR**: prueba α = 1, 0,5 y 0,1 y explica la saturación.
4. **Penalización**: prueba `FACTOR_PENALIZACION` 1,1 y 4.
5. **Camino abierto**: `VOLVER_AL_ORIGEN = False`. ¿Sigue habiendo dos óptimos?
6. **Ciudades reales**: `CIUDADES_REALES = True` con 5 o 6 ciudades vascas.
7. **Hardware**: ejecuta el nivel 1 y el nivel 3 en el mismo equipo y compara
   tiempo cuántico, puertas y porcentaje de rutas válidas.
8. **Mezclador X frente a XY en hardware**: mismo nivel 1, mismo equipo.
9. **Ampliación avanzada**: los procesadores Heron admiten *puertas
   fraccionarias* (`RZZ` nativa), que reducen el número de puertas de QAOA
   (`service.backend(nombre, use_fractional_gates=True)`). Investiga su efecto.
10. **Post-procesado**: aplica una búsqueda local clásica (2-opt) a las rutas
    medidas y compara con aplicarla a rutas aleatorias.

## 14. Referencias

* E. Farhi, J. Goldstone, S. Gutmann (2014). *A Quantum Approximate
  Optimization Algorithm*. arXiv:1411.4028.
* S. Hadfield et al. (2019). *From the Quantum Approximate Optimization
  Algorithm to a Quantum Alternating Operator Ansatz*. Algorithms 12, 34.
* A. Lucas (2014). *Ising formulations of many NP problems*. Frontiers in
  Physics 2, 5.
* P. Barkoutsos et al. (2020). *Improving Variational Quantum Optimization
  using CVaR*. Quantum 4, 256.
* [Tutorial de QAOA de IBM Quantum](https://quantum.cloud.ibm.com/docs/en/tutorials/quantum-approximate-optimization-algorithm)
* [Documentación de Qiskit Runtime: SamplerV2](https://quantum.cloud.ibm.com/docs/en/guides/get-started-with-primitives)
* [Tutorial del circuito de Bell de este proyecto](tutorial_circuito_bell.md)
