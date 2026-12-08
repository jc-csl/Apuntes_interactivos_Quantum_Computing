# Manual: ejecutar un notebook Jupyter en VS Code

Este manual explica cómo ejecutar paso a paso el
[notebook del circuito de Bell](../hello_world/hello-world.ipynb) en tu
ordenador. Lo explicado sirve igual para los demás notebooks del proyecto
([estado_ghz.ipynb](../hello_world/estado_ghz.ipynb) y
[viajero_qaoa.ipynb](../tsp/viajero_qaoa.ipynb)). Los notebooks trabajan
**siempre en modo simulación**; la ejecución en IBM Quantum se hace con los
scripts `.py` de cada carpeta. Para la explicación
cuántica y la configuración de credenciales, consulta el
[tutorial del circuito de Bell](tutorial_circuito_bell.md).

## 1. Qué es un notebook

Un archivo `.ipynb` combina **celdas de texto**, con explicaciones e imágenes,
y **celdas de código**, que puedes ejecutar individualmente. El resultado
aparece debajo de cada celda de código.

El **kernel** es el proceso de Python que ejecuta esas celdas y conserva sus
variables mientras está activo. Por eso es importante ejecutarlas en orden:
una celda posterior puede necesitar un circuito creado por una anterior.

## 2. Preparar VS Code y el entorno

1. Abre en VS Code la carpeta raíz del proyecto `E:\quantumibm`.
2. Comprueba que tienes instaladas y habilitadas las extensiones **Python** y
   **Jupyter** de Microsoft. Si VS Code muestra la opción de la captura,
   pulsa **Install/Enable suggested extensions: Python + Jupyter** y sigue las
   indicaciones para instalarlas o habilitarlas:

   ![Selector de kernel que sugiere instalar o habilitar Python y Jupyter](../imagenes/seleccion_kernel_vscode.png)

3. Las dependencias del proyecto deben estar instaladas en `.venv`. Si ya
   ejecutaste el siguiente comando correctamente, no necesitas repetirlo:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   Ejecuta el comando desde la carpeta raíz, no desde `docs`. El archivo de
   dependencias incluye `ipykernel`, necesario para usar el entorno como
   kernel, además de los paquetes para Qiskit y gráficos.

## 3. Abrir el notebook y seleccionar el kernel

1. En el explorador de VS Code, abre
   [hello_world/hello-world.ipynb](../hello_world/hello-world.ipynb). Debe aparecer como notebook con
   celdas, no como texto JSON.
2. Pulsa **Select Kernel** o **Seleccionar kernel** en la esquina superior
   derecha.
3. Si aparece la pantalla de la captura anterior, instala o habilita las
   extensiones sugeridas. Después vuelve a abrir el selector de kernel.
4. Selecciona **Python Environments** o **Entornos de Python** y elige el
   entorno del proyecto, normalmente `.venv` con Python 3.12. La ruta del
   intérprete es `E:\quantumibm\.venv\Scripts\python.exe`.
5. Si el entorno no aparece, usa la opción para elegir o introducir la ruta
   del intérprete si está disponible y selecciona ese archivo. Si acabas de
   instalar las extensiones o el entorno, recarga la ventana de VS Code e
   inténtalo de nuevo.

Seleccionar `.venv` importa porque es donde instalaste Qiskit y los demás
paquetes. El nombre exacto de las opciones puede variar según la versión y el
idioma de VS Code.

Cuando esté seleccionado, en la esquina superior derecha del notebook debería
aparecer el nombre del entorno y su versión, como en esta captura:

![Kernel .venv con Python 3.12.10 seleccionado en el notebook](../imagenes/kernel_venv_seleccionado.png)

En este ejemplo se muestra **.venv (3.12.10) (Python 3.12.10)**: confirma
visualmente que se ha elegido el entorno virtual del proyecto.

## 4. Ejecutar el circuito de Bell en local

Lee las celdas de texto y ejecuta las celdas de código **una a una**, en
orden, pulsando el botón **▶** que aparece junto a cada una. También puedes
seleccionar una celda y pulsar **Mayús+Entrar**. Espera a que termine antes
de continuar. Las celdas de texto explicativas no envían trabajos ni requieren
ejecutar código.

### Paso 1: crear y dibujar el circuito

Ejecuta la primera celda de código, que comienza así:

```python
from hello_world import LABELS, create_circuit, run_local
```

La celda importa funciones del script, crea `circuito_bell` y muestra un dibujo
de las puertas H y CX. Esta celda no conecta con IBM.

![Primera celda de Jupyter y circuito de Bell dibujado](../imagenes/jupyter_circuito_bell.png)

### Paso 2: calcular el resultado ideal

Ejecuta la celda siguiente:

```python
run_local(circuito_bell)
```

Deberías ver las probabilidades ideales de `00` y `11`, próximas al 50 % cada
una, y los valores esperados: `IZ`, `IX`, `ZI` y `XI` cercanos a 0; `ZZ` y
`XX` cercanos a 1. Son cálculos locales, no mediciones reales. En el
[tutorial](tutorial_circuito_bell.md) encontrarás la interpretación.

![Celda de simulación local con el estado y los valores esperados ideales](../imagenes/jupyter_resultado_local.png)

### Paso 3: visualizar el gráfico

Ejecuta la celda que comienza con `import matplotlib.pyplot as plt`. Aparecerá
un gráfico de barras con los valores esperados ideales. Se calcula en tu
ordenador y tampoco consume cuota de IBM.

![Celda que genera el gráfico de los observables ideales](../imagenes/jupyter_grafico_local.png)

La captura muestra solo una parte del gráfico. En el notebook completo,
las barras de `ZZ` y `XX` alcanzan aproximadamente 1; los demás valores
son cercanos a 0.

> **Para por ahora aquí** si solo quieres completar la simulación local. No
> necesitas credenciales para estos tres pasos.

## 5. Ejecución en IBM: con el script, no con el notebook

El notebook trabaja **siempre en simulación**. Para enviar el circuito a un
ordenador cuántico de IBM usa el script de la misma carpeta:

```powershell
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --ibm
```

El script lee sus variables de `practicas/ibm/hello_world/parametros.txt`, pide confirmación
antes de enviar y guarda la ejecución en
`practicas/ibm/hello_world/ejecuciones/real_quantum/<fecha-hora>_<equipo>_bell/`, con el
equipo usado, los tiempos y los resultados. Antes, configura `.env` (copia
`.env.example`) siguiendo el
[tutorial](tutorial_circuito_bell.md#4-preparar-el-acceso-a-ibm) o la
[guía rápida de IBM Quantum](guia_rapida_ibm_quantum.md).

Antes de enviar, puedes consultar [Compute resources](https://quantum.cloud.ibm.com/computers).
La columna **Pending jobs** muestra los trabajos pendientes de cada QPU y
**Instance** indica su instancia asociada:

![Recursos de IBM Quantum y trabajos pendientes por QPU](../imagenes/colas_qpu_ibm.png)

La disponibilidad y las colas cambian: cero trabajos pendientes no garantiza
una ejecución inmediata. Interrumpir el script **no cancela necesariamente**
un trabajo ya enviado; consulta su estado con el ID que se muestra.

### Ejemplo de ejecución real

La siguiente captura se tomó con una versión anterior del proyecto, en la que
el notebook podía enviar trabajos a IBM:

![Resultado del trabajo de Bell en la QPU ibm_marrakesh](../imagenes/jupyter_resultado_ibm.png)

En esta ejecución los valores individuales son cercanos a cero, mientras que
`ZZ` y `XX` están próximos a uno. `XX` resulta ligeramente mayor que uno:
una estimación con mitigación de errores puede superar el intervalo físico
de −1 a 1. Consulta los valores y su interpretación en el
[tutorial de Bell](tutorial_circuito_bell.md#ejemplo-de-resultado-real-y-conclusiones).

## 6. Reiniciar y resolver problemas

- **El selector ofrece instalar Python y Jupyter:** instala o habilita las
  extensiones como en el paso 2 y vuelve a seleccionar el kernel.
- **No aparece `.venv`:** comprueba que existe
  `.venv\Scripts\python.exe` (Windows) o `.venv/bin/python` (Codespaces) en la
  carpeta raíz del proyecto y vuelve a buscar el entorno. Si no existe o está
  roto, ejecuta `.\preparar_entorno.ps1` (Windows) o `bash preparar_entorno.sh`
  (Codespaces/Linux) desde la carpeta raíz.
- **`ModuleNotFoundError`:** verifica que el kernel seleccionado sea `.venv`
  y que `pip install -r requirements.txt` haya terminado correctamente.
- **`NameError` para `circuito_bell`:** ejecuta primero la celda que crea el
  circuito. Si reiniciaste el kernel, vuelve a ejecutar las celdas en orden.
- **Quieres empezar de nuevo:** usa **Restart Kernel / Reiniciar kernel**.
  Se perderán las variables en memoria; vuelve a ejecutar las celdas en orden.
- **No aparece una imagen:** comprueba que la carpeta `imagenes` sigue en la
  raíz del proyecto (los notebooks la enlazan como `../imagenes/`).

Puedes guardar el notebook con **Ctrl+S**. Evita guardar o compartir salidas
que contengan datos sensibles y nunca escribas la clave en una celda.
