# Tu primer circuito cuántico en IBM: Hello World

Este tutorial te acompaña desde un circuito simulado en tu ordenador hasta su
ejecución en un ordenador cuántico real. No necesitas proporcionar tu API key
en el chat ni escribirla en ningún archivo del proyecto.

Todo el ejercicio está en la carpeta [hello_world/](../hello_world/):

| Archivo | Para qué sirve |
|---|---|
| [hello_world.py](../hello_world/hello_world.py) | Script: simulador ideal, simulador con ruido u ordenador cuántico real. También ejecuta el estado GHZ de n qubits. |
| [parametros.txt](../hello_world/parametros.txt) | Variables de la ejecución (`VARIABLE = valor   # mín | máx | normal | explicación`). |
| [parametros.txt.simulacion](../hello_world/parametros.txt.simulacion) y [parametros.txt.realquantum](../hello_world/parametros.txt.realquantum) | Plantillas recomendadas para simular y para un ordenador cuántico real. |
| [hello-world.ipynb](../hello_world/hello-world.ipynb) | Notebook interactivo del estado de Bell, **siempre en simulación**. |
| [estado_ghz.ipynb](../hello_world/estado_ghz.ipynb) | Notebook del estado GHZ, **siempre en simulación**. |
| [instrucciones.txt](../hello_world/instrucciones.txt) | Ejemplos de comandos para simulación y para `--ibm`. |
| `ejecuciones/simulacion/` y `ejecuciones/real_quantum/` | Una carpeta con fecha y hora por cada ejecución, separadas según dónde se ejecutó. |

Puedes avanzar paso a paso: primero revisaremos el circuito y su simulación, y
solo después enviaremos un trabajo a IBM con el script. Para un resumen breve
de lo necesario para el hardware real y de qué es el modo ruido, consulta la
[guía rápida de IBM Quantum](guia_rapida_ibm_quantum.md).

## 0. Qué vamos a hacer

Crearemos un **estado de Bell**, un estado entrelazado de dos qubits:

1. Preparar Python y un entorno virtual.
2. Construir el circuito y comprobar los resultados ideales en local.
3. Conectar con tu instancia de IBM Quantum.
4. Adaptar el circuito a un equipo real y enviar un trabajo.
5. Interpretar los resultados.

La simulación local no consume tiempo de IBM. El envío real sí puede consumir
la cuota del plan; revisa tu plan y su disponibilidad en la plataforma antes de
enviar el trabajo. La cola puede tardar y los equipos disponibles pueden cambiar.

## 1. Preparar el entorno en Windows

Abre la carpeta raíz del proyecto en VS Code y abre una terminal **PowerShell**
en esa carpeta (no dentro de `docs`). Comprueba Python:

```powershell
python --version
```

El proyecto se ha preparado para Python 3.12. Crea el entorno virtual e instala
las dependencias con el script incluido (sirve también para repararlo si se
borra; en Codespaces o Linux usa `bash preparar_entorno.sh`):

```powershell
.\preparar_entorno.ps1
# si Windows bloquea los scripts:
powershell -ExecutionPolicy Bypass -File .\preparar_entorno.ps1
```

Equivale a hacerlo a mano:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

No es obligatorio activar el entorno: los comandos del tutorial usan directamente
su intérprete. En VS Code puedes seleccionar `.venv\Scripts\python.exe` mediante
**Python: Select Interpreter**. El entorno no debe subirse a Git.

`qiskit` crea y simula circuitos. `qiskit-ibm-runtime` conecta con IBM y envía
trabajos. Las versiones compatibles se indican en `requirements.txt`: aquí se
utiliza `EstimatorV2` de la serie 0.47 de Runtime. `python-dotenv` permite
leer las credenciales del archivo local `.env`; `ipykernel` y `matplotlib`
permiten ejecutar y representar los ejemplos del notebook.

## 2. Entender el circuito de Bell

El circuito de Bell es un ejemplo básico de programación cuántica, a menudo
utilizado como un «hola mundo». Prepara dos qubits en uno de los cuatro
**estados de Bell**: estados de máximo entrelazamiento entre dos qubits ideales.
Este ejemplo prepara concretamente el estado llamado **Φ+**.

Su interés es que, con solo dos puertas, podemos estudiar superposición,
entrelazamiento y medición, y comparar las predicciones ideales con un
ordenador cuántico real.

### Qubits, amplitudes y medición

Un **bit clásico** tiene el valor `0` o `1`. Un **qubit** puede prepararse en
un estado que combina las posibilidades `|0⟩` y `|1⟩`; las barras son una
notación habitual para describir estados cuánticos. Al medirlo en la base
habitual, llamada **base Z**, el resultado es siempre un `0` o un `1`.

Las cantidades que acompañan a `|0⟩` y `|1⟩` se llaman **amplitudes**. Para
obtener la probabilidad de cada resultado se toma el cuadrado de la magnitud de
su amplitud. Por ejemplo, `( |0⟩ + |1⟩ ) / √2` tiene una amplitud de `1/√2`
para cada posibilidad y, por tanto, una probabilidad de `1/2` para cada
resultado. Esta combinación se llama **superposición**: no significa que una
medición devuelva simultáneamente ambos valores.

### El circuito, visualmente

![Diagrama del circuito de Bell: H en q0 y CX de q0 a q1](../imagenes/circuito_bell.svg)

Cada línea horizontal representa un qubit y el circuito se lee de izquierda a
derecha. La caja **H** es la puerta Hadamard; el punto y el símbolo ⊕ conectados
representan la puerta **CX**: el punto marca el qubit de control (`q0`) y el
símbolo ⊕ el qubit de destino (`q1`). El diagrama muestra la preparación del
estado, sin puertas de medición explícitas.

### Cómo se forma el estado, paso a paso

Una **puerta cuántica** transforma el estado de uno o más qubits. Aquí partimos
de dos qubits en cero y aplicamos las puertas H y CX, en ese orden:

1. **Estado inicial:** el estado conjunto es `|00⟩`. La primera cifra
   representa `q1` y la segunda `q0`: este es el orden usado por Qiskit al
   mostrar cadenas de bits.

2. **Hadamard, `H`, en `q0`:** transforma `|0⟩` en
   `( |0⟩ + |1⟩ ) / √2`. El estado conjunto pasa a
   `( |00⟩ + |01⟩ ) / √2`. Si midiéramos ahora `q0` en la base Z,
   obtendríamos `0` o `1` con un 50 % de probabilidad cada uno; `q1` sigue
   estando en `0`. En este punto todavía no están entrelazados.

3. **Controlada-X, `CX`, con `q0` como control y `q1` como destino:** deja
   `q1` igual en la parte del estado donde `q0` es `0` e invierte `q1` donde
   `q0` es `1`. Así, `|00⟩` permanece igual y `|01⟩` pasa a `|11⟩`.
   La puerta actúa sobre la superposición; **no mide** `q0` para decidir qué
   hacer. El estado resultante es:

   ```text
   |Φ+⟩ = ( |00⟩ + |11⟩ ) / √2
   ```

4. **Medición hipotética en la base Z:** si medimos ambos qubits en esa base,
   los resultados ideales posibles son `00` y `11`, cada uno con probabilidad
   del 50 %. `01` y `10` tienen probabilidad ideal cero. El circuito del
   ejemplo prepara el estado, pero no contiene puertas de medición explícitas:
   estas probabilidades son predicciones, no mediciones ya realizadas.

### ¿Qué significa que estén entrelazados?

En el estado ideal Φ+, los dos qubits forman un sistema conjunto cuyo estado
no se puede escribir como el producto de un estado para `q0` y otro para `q1`.
Esto no significa que los qubits desaparezcan o dejen de ser sistemas distintos:
significa que hay que describir su estado **conjuntamente**.

Si medimos `q0` en la base Z y obtenemos `0`, una medición de `q1` en la misma
base dará `0`; si obtenemos `1`, dará `1`. Cada resultado individual es
aleatorio, pero están perfectamente correlacionados en el caso ideal. La
correlación se mantiene aunque los qubits estén separados, siempre que se
preserve el estado entrelazado. En hardware real el ruido y las pérdidas pueden
reducirla.

No podemos elegir qué resultado individual obtenemos ni usar esta correlación
para enviar información más rápido que la luz: para comparar los resultados,
las personas que los miden necesitan comunicarse por un canal clásico.

### Correlaciones y observables

Ver solo resultados `00` y `11` en la base Z **no basta por sí solo** para
demostrar entrelazamiento: una mezcla clásica que produzca esas dos cadenas al
azar también puede mostrar esa correlación. Por eso es útil estudiar además
otra base de medición.

El programa calcula valores esperados de los observables `ZZ` y `XX`. En el
estado de Bell ideal ambos valen `+1`: hay correlación perfecta tanto en la
base Z como en la base X. Los valores esperados individuales `IZ`, `ZI`, `IX`
y `XI` valen `0`, pues los dos resultados posibles de cada medición individual
tienen el mismo peso. Estos valores complementarios ayudan a distinguir el
estado entrelazado de esa mezcla clásica concreta; los resultados reales
pueden desviarse de los ideales.

### El circuito en Python

El archivo `hello_world.py` crea este circuito:

```python
from qiskit import QuantumCircuit

circuit = QuantumCircuit(2)
circuit.h(0)
circuit.cx(0, 1)
print(circuit.draw())
```

`QuantumCircuit(2)` reserva dos qubits, `h(0)` aplica H al qubit 0 y
`cx(0, 1)` aplica CX usando el qubit 0 como control y el 1 como destino.
`draw()` devuelve un dibujo en texto del circuito.

## 3. Ejecutar localmente

```powershell
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py
```

El script lee [parametros.txt](../hello_world/parametros.txt) (por defecto
`CIRCUITO = bell` y `MODO = simulador`) y crea la carpeta
`practicas/ibm/hello_world/ejecuciones/simulacion/<fecha-hora>_simulador_bell/` con
`resumen.md` (informe breve con las imágenes y la conclusión),
`variables_utilizadas.txt`, `circuito.png`, `salida.txt` y `resultados.png`.
Para el estado GHZ: `--circuito ghz --qubits 5`.

### Resultado de la simulación ideal

La salida del script muestra el circuito, los valores esperados ideales frente
a los obtenidos y las cadenas medidas (en simulación, unas 50 % `00` y 50 %
`11`). El vector de estado completo se ve con la función `run_local` que usa el
[notebook](../hello_world/hello-world.ipynb). A continuación se explican las
tres partes de ese cálculo; se han añadido saltos de línea a las probabilidades.

#### 1. Dibujo del circuito

```text
Circuito de Bell:
     ┌───┐
q_0: ┤ H ├──■──
     └───┘┌─┴─┐
q_1: ─────┤ X ├
          └───┘
```

La puerta **H** actúa sobre `q_0`; el punto indica que controla la puerta
**X** aplicada a `q_1`.

#### 2. Estado y probabilidades ideales

```text
Estado ideal: Statevector([0.70710678+0.j, 0.        +0.j, 0.        +0.j,
                           0.70710678+0.j],
                          dims=(2, 2))

Probabilidades ideales: {
    np.str_('00'): np.float64(0.4999999999999999),
    np.str_('11'): np.float64(0.4999999999999999)
}
```

Los cuatro números del vector son las **amplitudes**, en el orden siguiente:

| Estado | Amplitud aproximada | Probabilidad ideal en base Z |
|---|---:|---:|
| `00` | `0.70710678` | 50 % |
| `01` | `0` | 0 % |
| `10` | `0` | 0 % |
| `11` | `0.70710678` | 50 % |

`0.70710678` aproxima `1/√2`: al elevarlo al cuadrado obtenemos aproximadamente
`0.5`, es decir, un 50 %. El sufijo `+0.j` indica que la parte imaginaria de
la amplitud es cero; `dims=(2, 2)` indica que hay dos qubits.

El valor `0.4999999999999999` es prácticamente `0.5`; la diferencia se debe
al redondeo numérico. `np.str_` y `np.float64` identifican tipos de datos de
NumPy y su representación puede variar según la versión.

#### 3. Valores esperados ideales

```text
Valores esperados ideales:
  IZ: +0.0000
  IX: +0.0000
  ZI: +0.0000
  XI: +0.0000
  ZZ: +1.0000
  XX: +1.0000
```

| Observables | Resultado ideal | Interpretación |
|---|---:|---|
| `IZ`, `ZI` | 0 | Cada qubit, observado individualmente en Z, tiene resultados equilibrados. |
| `IX`, `XI` | 0 | Lo mismo ocurre al observar individualmente en X. |
| `ZZ`, `XX` | +1 | Los resultados de ambos qubits están correlacionados en cada una de esas bases. |

`I` significa identidad (no observar ese qubit); `Z` y `X` representan
observaciones en distintas bases. Qiskit escribe el qubit 1 a la izquierda y
el qubit 0 a la derecha: `IZ` se refiere a Z en el qubit 0.

> **Importante:** todo lo anterior es un cálculo clásico ideal, no una
> ejecución en IBM ni una muestra de mediciones. En hardware real habrá ruido
> y fluctuaciones.

## 4. Preparar el acceso a IBM

En [IBM Quantum](https://quantum.cloud.ibm.com/), genera una API key en el
panel y copia el CRN desde la página de instancias. Trata ambos como datos
privados, especialmente la API key. No los pegues en el chat ni en el código;
si expones la clave, revócala y genera otra.

También puedes gestionar las claves desde [IBM Cloud IAM: Claves de API](https://cloud.ibm.com/iam/apikeys).
La siguiente captura muestra dónde encontrar la sección **Gestionar identidades
→ Claves de API** y el listado de claves existentes:

![Página de claves de API de IBM Cloud IAM](../imagenes/guia_claves_api_ibm.png)

Para crear una nueva, utiliza la opción de creación de esa página y guarda la
clave en un lugar seguro cuando se muestre. La captura muestra una clave ya
creada; su nombre no es la clave secreta y la interfaz puede variar.

### Obtener el CRN de tu instancia

En [IBM Quantum: Instances](https://quantum.cloud.ibm.com/instances), busca
tu instancia en la lista. En la columna **CRN**, sitúa el cursor sobre el
identificador y pulsa el icono **Copy CRN** para copiar el valor completo:

![Página de instancias de IBM Quantum y botón para copiar el CRN](../imagenes/guia_crn_ibm.png)

La captura es orientativa; la región, el nombre de la instancia y su cuota
pueden ser diferentes en tu cuenta. Copia el CRN completo, no solo el texto
abreviado que se muestra en la tabla.

### Guardar la clave y el CRN en el archivo local

Crea el archivo `.env` en la carpeta raíz del proyecto a partir de la plantilla
`.env.example`, que sí está en Git y solo contiene marcadores `CAMBIAR_...`
(el profesor copia en su lugar `..\quantumibm_api_key\.env.example`, que tiene
las claves reales fuera del workspace; ver la
[guía rápida](guia_rapida_ibm_quantum.md#3-lo-necesario-para-usar-un-ordenador-cuántico-real)):

```powershell
Copy-Item .env.example .env      # Linux/Codespaces: cp .env.example .env
```

Ábrelo en VS Code; contiene (además de comentarios de ayuda):

```text
IBM_QUANTUM_API_KEY=CAMBIAR_POR_TU_API_KEY
IBM_QUANTUM_CRN=CAMBIAR_POR_TU_CRN
```

Sustituye el primer `CAMBIAR_...` por **tu propia API key** y el segundo por el
**CRN completo de tu instancia**. Mantén cada valor en una sola línea, sin
espacios alrededor del `=`. Guarda el archivo con **Ctrl+S**.

> **Seguridad:** `.env` contiene la clave en texto plano en tu ordenador.
> No lo compartas, no pegues su contenido en el chat y no lo subas a Git ni
> a otros servicios. `.gitignore` lo excluye de Git, pero no cifra el archivo
> ni protege una copia compartida por otros medios. Si una clave se expone,
> revócala y genera otra.

Para que el script pueda leer este archivo, instala la nueva dependencia desde
PowerShell (aunque ya hayas instalado los paquetes anteriormente):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Al ejecutar con `--ibm`, el programa lee `.env` de la carpeta raíz del
proyecto. Las variables de entorno ya definidas en la terminal tienen
prioridad sobre las del archivo. Si falta un valor, el programa lo solicita en
terminal: la clave se escribe de forma oculta. No hace falta usar
`save_account`; el CRN se pasa explícitamente a `QiskitRuntimeService`.
La simulación local no lee el archivo ni necesita credenciales.

### Alternativa: ejecutar con Jupyter en VS Code

Para instrucciones detalladas y solución de problemas, consulta el
[manual de Jupyter en VS Code](manual_jupyter_vscode.md).

1. Instala las dependencias con el comando anterior y asegúrate de tener las
   extensiones **Python** y **Jupyter** de VS Code.
2. Abre [hello_world/hello-world.ipynb](../hello_world/hello-world.ipynb) y, en
   **Seleccionar kernel**, elige el intérprete `.venv\Scripts\python.exe`.
3. Ejecuta las celdas en orden. Los notebooks trabajan **siempre en modo
   simulación**; el envío a IBM se hace con el script (sección 5).
4. Si más adelante quieres estudiar el ejemplo GHZ, abre
   [hello_world/estado_ghz.ipynb](../hello_world/estado_ghz.ipynb). Su simulación
   local usa pocos qubits; no simules localmente el ejemplo de 100 qubits, ya
   que el vector de estado crece exponencialmente. Para ejecutarlo en IBM usa
   `hello_world.py --ibm --circuito ghz --qubits 100`.

Una vez elegido, el kernel aparece en la esquina superior derecha del notebook:

![Kernel .venv con Python 3.12.10 seleccionado](../imagenes/kernel_venv_seleccionado.png)

Al ejecutar las celdas locales en orden se obtiene el dibujo del circuito,
su estado ideal y el gráfico de observables:

![Celda que dibuja el circuito de Bell](../imagenes/jupyter_circuito_bell.png)

![Resultados de la simulación local del circuito de Bell](../imagenes/jupyter_resultado_local.png)

![Celda y vista parcial del gráfico de observables ideales](../imagenes/jupyter_grafico_local.png)

Estas capturas corresponden a cálculos locales; no se ha enviado un trabajo
a IBM. El [manual de Jupyter](manual_jupyter_vscode.md) explica cada celda.

Las credenciales proceden del mismo `.env` y tienen la misma prioridad y
precauciones descritas arriba. No escribas la clave en una celda ni guardes
salidas que contengan información sensible. Para volver a ejecutar sin enviar
trabajos, reinicia el kernel y conserva los indicadores de envío en `False`.

## 5. Ejecutar en un ordenador cuántico real

### Consultar las QPU y sus trabajos pendientes

En [Compute resources](https://quantum.cloud.ibm.com/computers) puedes
consultar el estado de cada QPU y la columna **Pending jobs**, que muestra
los trabajos pendientes:

![Recursos de IBM Quantum y trabajos pendientes por QPU](../imagenes/colas_qpu_ibm.png)

En esta captura, las tres QPU vinculadas a `open-instance` aparecen en línea
y con cero trabajos pendientes. Es una imagen de un momento concreto: las
colas y la disponibilidad cambian, y un cero no garantiza que tu trabajo
comience inmediatamente. La columna **Instance** ayuda a identificar las
QPU asociadas a tu instancia; la disponibilidad depende de tu cuenta.

Al enviar un trabajo, este puede esperar en cola. El script usa `least_busy`
para seleccionar una QPU operativa accesible y muestra su nombre y el ID del
trabajo. Puedes consultar el estado del trabajo con ese ID en la plataforma.
La simulación local no entra en una cola de IBM.

### Enviar el circuito

**Este comando envía un trabajo real**. Ejecútalo solo cuando quieras usar
tu cuota:

```powershell
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --ibm
# o con la plantilla recomendada:
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --config practicas\ibm\hello_world\parametros.txt.realquantum
```

Después de configurar las credenciales:

1. `QiskitRuntimeService` autentica y usa el CRN elegido.
2. Se usa el equipo de `NOMBRE_BACKEND` o, si es `None`, `least_busy`
   selecciona un equipo operativo accesible. Esto no garantiza ausencia de cola.
   Su nombre forma parte de la carpeta de resultados:
   `practicas/ibm/hello_world/ejecuciones/real_quantum/<fecha-hora>_<equipo>_bell/`.
3. El transpiler adapta el circuito a las instrucciones y conectividad del
   equipo. `apply_layout` adapta los observables a la misma distribución.
4. El script pide confirmación y `EstimatorV2` envía el circuito y los seis
   observables con `SHOTS` (5000) y `NIVEL_RESILIENCIA` (1), con desacoplamiento
   dinámico. Si `MEDIR_CUENTAS = True`, `SamplerV2` envía un segundo trabajo
   para obtener las cadenas `00`, `01`, `10`, `11` medidas.
5. Se imprimen los ID de los trabajos y se esperan los resultados. Al terminar
   se guarda `equipo_cuantico.txt` con el equipo, sus errores, los qubits
   físicos usados, los tiempos en cola y el tiempo cuántico facturado.

Interrumpir la espera local con Ctrl+C **no cancela necesariamente** el trabajo
en IBM. Comprueba su estado o cancélalo desde la plataforma si corresponde.
Los valores reales deberían parecerse a los ideales, pero no serán idénticos.

### Ejemplo de resultado real y conclusiones

La siguiente captura corresponde a una ejecución en la QPU
`ibm_marrakesh`. Muestra el equipo seleccionado, el identificador del trabajo
y los valores estimados:

![Ejecución del circuito de Bell en IBM y valores obtenidos](../imagenes/jupyter_resultado_ibm.png)

| Observable | Ideal | Resultado de esta ejecución |
|---|---:|---:|
| IZ | 0 | -0.0273 |
| IX | 0 | +0.0256 |
| ZI | 0 | -0.0357 |
| XI | 0 | +0.0335 |
| ZZ | +1 | +0.9840 |
| XX | +1 | +1.0503 |

Los valores individuales están próximos a cero y `ZZ` y `XX` próximos a
uno, como se espera para el estado de Bell. La estimación de `XX` supera
ligeramente 1: aunque un valor esperado físico de este observable está entre
−1 y 1, una estimación con mitigación de errores puede quedar fuera de ese
intervalo. Una única ejecución no proporciona por sí sola una evaluación
completa de la incertidumbre.

El aviso `Loading account with the given token` indica que se ha usado la
clave proporcionada en lugar de una cuenta guardada; en esta ejecución no
impidió obtener los resultados.

> La captura se tomó con una versión anterior del proyecto, en la que el
> notebook podía enviar trabajos a IBM. Ahora los notebooks trabajan siempre en
> simulación y el envío se hace con `hello_world.py --ibm`; los valores y su
> interpretación son los mismos.

## 6. El script explicado por partes

Abre [hello_world/hello_world.py](../hello_world/hello_world.py) y sigue estas
secciones en orden. Los fragmentos son extractos explicativos.

### 6.1. Parámetros externos

Las variables no están en el código: se definen en la lista `PARAMETROS`, con
su valor normal, su rango u opciones y una ayuda, y se leen de
[parametros.txt](../hello_world/parametros.txt):

```text
CIRCUITO = bell                     # opciones: bell, ghz | normal: bell | ...
NUM_QUBITS = 5                      # mín: 2 | máx: 156 | normal: 5 | solo para ghz ...
MODO = simulador                    # opciones: simulador, simulador_ruido, ibm | normal: simulador | ...
```

El módulo común [comun/ejecucion.py](../comun/ejecucion.py) valida cada valor y
aplica después los argumentos de la línea de comandos (`--ibm`, `--circuito`,
`--qubits`, `--shots`, `--backend`, `--set VARIABLE=valor`, `--config ARCHIVO`).

### 6.2. Crear el circuito: `create_circuit` y `crear_ghz`

```python
circuit = QuantumCircuit(2)
circuit.h(0)
circuit.cx(0, 1)
```

`create_circuit` construye el circuito de Bell explicado en la sección 2.
`crear_ghz(n)` generaliza la idea: H en el qubit 0 y una cadena de CX. Ninguna
de las dos se conecta a IBM.

### 6.3. Observables y resultado ideal

```python
LABELS = ("IZ", "IX", "ZI", "XI", "ZZ", "XX")
estado = Statevector.from_instruction(circuito)
valores = [estado.expectation_value(SparsePauliOp(etiqueta)).real for etiqueta in LABELS]
```

`observables` devuelve los seis observables de Bell o las correlaciones
$Z_0Z_i$ del GHZ. `valores_ideales` calcula su valor exacto con `Statevector`:
es el promedio que se esperaría de muchas mediciones, sin ruido. `run_local`
(usada por el notebook) imprime además el vector de estado y sus probabilidades.

### 6.4. Simular o enviar: `ejecutar_simulador` y `ejecutar_backend`

* En **simulación**, los valores esperados son los exactos y
  `StatevectorSampler` simula `SHOTS` mediciones del circuito.
* Con un **equipo** (real o falso con ruido), `ejecutar_backend` transpila el
  circuito, adapta los observables con `apply_layout`, envía `EstimatorV2` (y
  `SamplerV2` si `MEDIR_CUENTAS = True`) y guarda `equipo_cuantico.txt`. Con
  `MODO = ibm` pide confirmación antes de enviar.

### 6.5. Carpeta de resultados y modos

`main` lee los parámetros, elige el equipo si hace falta, crea la carpeta de la
ejecución y copia toda la salida en `salida.txt`.

| Comando | Qué hace | Carpeta |
|---|---|---|
| `python practicas/ibm/hello_world/hello_world.py` | Simulación ideal | `ejecuciones/simulacion/` |
| `python practicas/ibm/hello_world/hello_world.py --modo simulador_ruido` | Simulación con el ruido de un Heron | `ejecuciones/simulacion/` |
| `python practicas/ibm/hello_world/hello_world.py --ibm` | Trabajo real en IBM | `ejecuciones/real_quantum/` |

En PowerShell usa el intérprete del entorno virtual (`.\.venv\Scripts\python.exe`).
La línea `if __name__ == "__main__":` hace que `main()` se ejecute al lanzar el
archivo directamente, pero no al importarlo desde el notebook.

## 7. Problemas habituales

- **No se encuentra Python**: instala Python 3.12 y comprueba `python --version`.
- **No se encuentra un módulo o no existe `.venv`**: ejecuta
  `.\preparar_entorno.ps1` (Windows) o `bash preparar_entorno.sh`
  (Codespaces/Linux) y usa el intérprete de `.venv` para ejecutar el programa.
- **«fuera de rango» o «variable desconocida»**: revisa `parametros.txt`; cada
  línea indica el mínimo, el máximo y las opciones válidas.
- **Error de autenticación o instancia**: comprueba que la clave está activa,
  que el CRN corresponde a tu instancia y que tu cuenta tiene acceso. No
  compartas las credenciales al pedir ayuda.
- **No hay equipo disponible / trabajo en cola**: consulta la disponibilidad,
  el estado de la instancia y tu cuota en IBM Quantum; inténtalo más tarde.
- **Resultados distintos de los ideales**: el hardware tiene ruido y el
  estimador usa muestras; compara las tendencias en vez de exigir igualdad.

## Referencias oficiales

- [Ejecutar el primer circuito en hardware](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/hello-world)
- [Inicializar la cuenta](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/initialize-account)
- [Introducción a Estimator](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/get-started-with-estimator)
