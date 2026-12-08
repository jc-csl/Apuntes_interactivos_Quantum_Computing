# Práctica: resolver Max-Cut con QAOA en un simulador y en un ordenador cuántico real

**Nivel:** FP, Administración de Sistemas Informáticos en Red (ASIR).
**Duración orientativa:** 3 sesiones de 55 minutos.
**Antes de empezar:** lee los [apuntes](apuntes_fp_computacion_cuantica.md),
sobre todo los apartados 2, 4, 6, 7 y 8.

## Objetivos

Al terminar la práctica sabrás:

1. Plantear un problema de optimización (Max-Cut) como un circuito cuántico.
2. Ejecutar el algoritmo QAOA en un **simulador ideal** e interpretar sus gráficos.
3. Ver el efecto del **ruido** con el simulador que imita un chip real de IBM.
4. Crear una cuenta en **IBM Quantum**, obtener la **API key** y el **CRN** y
   guardarlos de forma segura.
5. Enviar un trabajo a un **ordenador cuántico real**, esperar en la cola y
   analizar el resultado.

## Qué entregas

Un documento (PDF o Markdown) con:

* La **tabla comparativa** del [apartado 7](#parte-7-comparar-y-sacar-conclusiones), rellena.
* Las respuestas a las **preguntas** marcadas con ✏️ a lo largo del guion.
* Las carpetas `resumen.md` de tus ejecuciones (simulador, ruido y real) o
  capturas de sus imágenes.

## Mapa de la práctica

| Parte | Dónde se ejecuta | Coste | Sesión |
|---|---|---|---|
| 1. Preparar el entorno | Tu PC | Gratis | 1 |
| 2. El notebook paso a paso | Tu PC (simulación) | Gratis | 1 |
| 3. El script en el simulador ideal | Tu PC | Gratis | 2 |
| 4. El simulador con ruido | Tu PC | Gratis | 2 |
| 5. Cuenta, API key y CRN de IBM Quantum | Web de IBM | Gratis | 2-3 |
| 6. Ejecución en un ordenador cuántico real | Nube de IBM | ≈ 5 s de cuota | 3 |
| 7. Comparar y sacar conclusiones | — | — | 3 |

---

## Parte 1. Preparar el entorno

Abre la carpeta del proyecto en VS Code y una terminal (**Terminal → Nueva
terminal**) en la **carpeta raíz** del proyecto.

| Windows (PowerShell) | Codespaces o Linux (bash) |
|---|---|
| `.\preparar_entorno.ps1 -Aer` | `bash preparar_entorno.sh --aer` |

Tarda unos minutos: crea un entorno virtual de Python (`.venv`) e instala
Qiskit y el simulador con ruido (`qiskit-aer`). Solo se hace una vez.

> En esta guía los comandos son de **Windows (PowerShell)**. En bash cambia
> `.\.venv\Scripts\python.exe` por `.venv/bin/python` y las `\` por `/`.

Si Windows bloquea el script, usa en su lugar
`powershell -ExecutionPolicy Bypass -File .\preparar_entorno.ps1 -Aer`.

## Parte 2. El notebook paso a paso (simulación)

1. Abre [`practicas/ibm/maxcut/maxcut_qaoa.ipynb`](../maxcut/maxcut_qaoa.ipynb) en VS Code.
2. Arriba a la derecha, en **Seleccionar kernel**, elige el entorno `.venv`
   (detalle con capturas en el [manual de Jupyter](manual_jupyter_vscode.md)).
3. Ejecuta las celdas **en orden** con **Shift+Enter** y lee las explicaciones
   que hay entre ellas.

El notebook recorre todo el algoritmo con la red `red5` (5 nodos, 6 enlaces):
la solución por fuerza bruta, el circuito, el paisaje de ángulos, la
optimización y la medida.

✏️ **Preguntas:**

1. ¿Cuántas divisiones posibles tiene `red5`? ¿Cuántos enlaces corta la mejor?
   ¿Por qué no se pueden cortar los 6?
2. Cambia `GRAFO = "anillo6"` y, **antes de ejecutar**, escribe la división
   óptima como cadena de bits. ¿Acertaste?
3. Con `anillo6`, ¿qué probabilidad de acierto da QAOA con `CAPAS = 1`, `2` y `3`?

## Parte 3. El script en el simulador ideal

El script hace lo mismo que el notebook, pero además guarda los resultados en
una carpeta con un informe (`resumen.md`). Usamos la **plantilla de
simulación**: la red `red5` con **2 capas**, el mismo circuito que enviaremos
después al ordenador real.

```powershell
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --config practicas\ibm\maxcut\parametros.txt.simulacion
```

Tarda unos segundos. Abre la carpeta nueva de
`practicas\ibm\maxcut\ejecuciones\simulacion\` y su **`resumen.md`** con **Ctrl+Shift+V**
(vista previa). Tiene tres imágenes; así se leen:

### Imagen 1: el problema (`grafo.png`)

![La red y su mejor división](../imagenes/maxcut_grafo.png)

* **Izquierda:** la red. Cada círculo es un **nodo** (un qubit) y cada línea un
  **enlace**.
* **Derecha:** la mejor división, calculada probando las 32 posibles.
  **Azul** = grupo A (bit 0), **naranja** = grupo B (bit 1). **Línea roja
  discontinua** = enlace **cortado**; **gris** = no cortado.
* Se cortan 5 de 6 enlaces: los nodos 0, 1 y 2 forman un **triángulo**, y en un
  triángulo siempre hay dos nodos en el mismo grupo.

### Imagen 2: el paisaje, dónde están los mejores ángulos (`paisaje.png`)

![Paisaje de QAOA con 1 capa](../imagenes/maxcut_paisaje.png)

* Cada punto es una pareja de ángulos: **γ** (eje horizontal, cuánto se premia
  cortar enlaces) y **β** (eje vertical, cuánto se mezclan las divisiones).
* El **color** es el **corte medio** que se obtiene con esos ángulos:
  **amarillo** = buenos (se cortan muchos enlaces), **verde azulado** = como el
  azar (la línea blanca de la barra, 3 enlaces), **morado** = malos (peor que
  el azar).
* La **estrella roja** es el mejor punto. A partir de ahí, el optimizador afina
  los ángulos. El mapa es de 1 capa; con 2 capas hay 4 ángulos y no se puede
  dibujar, pero la idea es la misma.

### Imagen 3: el resultado (`resultados.png`)

![Resultado en el simulador ideal](../imagenes/maxcut_resultados_ideal.png)

* **Barras:** las divisiones que más han salido en 4000 medidas. **Rojas** =
  óptimas. Entre paréntesis, los enlaces que corta cada una. Si QAOA funciona,
  las rojas son las más altas.
* **Red de la derecha:** la mejor división medida, con los colores de la imagen 1.
* Recuerda: en las cadenas, el **nodo 0 es el bit de la derecha**.

La **tabla** del `resumen.md` compara tres columnas:

| Columna | Significado |
|---|---|
| **Al azar** | Lo que saldría lanzando una moneda por nodo, sin ordenador cuántico. |
| **QAOA ideal** | Lo que daría un ordenador cuántico perfecto (cálculo exacto). |
| **Medido** | Lo obtenido en esta ejecución. |

Resultado de referencia: un corte óptimo el **≈ 70 %** de las veces, frente al
**12,5 %** del azar.

✏️ **Preguntas:**

4. ¿Cuántas veces más a menudo encuentra QAOA un corte óptimo que el azar?
5. ¿Por qué la columna «Medido» no coincide exactamente con «QAOA ideal», si el
   simulador no tiene ruido?

## Parte 4. El simulador con ruido

Ahora el mismo circuito, simulando los errores de un procesador real de IBM
(Heron r2, el modelo `FakeFez`):

```powershell
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --config practicas\ibm\maxcut\parametros.txt.simulacion --modo simulador_ruido
```

Tarda 1 o 2 minutos. Ahora el `resumen.md` incluye también el apartado
**Equipo simulado**: errores del chip, qubits físicos usados y el **circuito
transpilado**.

![Resultado con ruido](../imagenes/maxcut_resultados_ruido.png)

Resultado de referencia: **≈ 64 %** de cortes óptimos (ideal 70 %). Las 12
puertas RZZ del circuito se convierten en **42 puertas CZ** al transpilar, con
una fidelidad estimada del **84 %**.

✏️ **Preguntas:**

6. ¿Cuántas puertas de 2 qubits tiene el circuito transpilado? ¿Por qué son más
   que los 12 enlaces × capas del circuito original?
7. ¿Cuánto empeora la probabilidad de acierto respecto al ideal? ¿Sigue siendo
   claramente mejor que el azar?
8. Repite con `--capas 1` (añádelo al final del comando). ¿Qué funciona mejor
   con ruido, 1 o 2 capas? ¿Por qué no compensaría poner 10 capas?

## Parte 5. Cuenta, API key y CRN de IBM Quantum

Para usar un ordenador cuántico real necesitas **tu propia** cuenta. El plan
**Open** es gratuito y da unos **10 minutos de tiempo cuántico cada 28 días**;
esta práctica gasta unos 5 segundos.

> La web de IBM cambia a menudo: si un botón no coincide exactamente, busca la
> opción equivalente. Las condiciones actuales del plan están en
> [IBM Quantum Platform](https://quantum.cloud.ibm.com/).

### 5.1 Crear la cuenta (IBMid)

1. Entra en [quantum.cloud.ibm.com](https://quantum.cloud.ibm.com/) y elige
   **Create an IBMid** / **Sign up**.
2. Rellena tus datos y **verifica el correo** con el código que te envían.
3. Inicia sesión. Si te pide crear una cuenta de IBM Cloud, sigue los pasos: la
   cuenta y el plan Open son gratuitos.

### 5.2 Crear la instancia (plan Open)

1. En la plataforma, ve a **Instances** → **Create instance**.
2. Ponle un nombre (por ejemplo, `practica-asir`), elige el plan **Open** y la
   región que ofrezca (normalmente `us-east`).
3. Crea la instancia. Desde ahí verás tu cuota disponible.

### 5.3 Obtener la API key

1. Crea una clave desde la página principal de la plataforma (**API key** →
   **Create**) o en [IBM Cloud → Claves de API](https://cloud.ibm.com/iam/apikeys).
2. **Cópiala en ese momento**: la clave completa (unos 44 caracteres) **solo se
   muestra una vez**. El nombre que aparece en la tabla **no** es la clave.

![Página de claves de API de IBM Cloud](../imagenes/guia_claves_api_ibm.png)

### 5.4 Obtener el CRN

En [Instances](https://quantum.cloud.ibm.com/instances), sitúa el cursor sobre
el CRN de tu instancia y pulsa **Copy CRN**. Empieza por
`crn:v1:bluemix:public:quantum-computing:`.

![Copiar el CRN de la instancia](../imagenes/guia_crn_ibm.png)

### 5.5 Guardar las credenciales en `.env`

En la carpeta raíz del proyecto:

```powershell
Copy-Item .env.example .env
```

Abre `.env` y sustituye los marcadores por tus valores, sin comillas ni espacios:

```text
IBM_QUANTUM_API_KEY=CAMBIAR_POR_TU_API_KEY     <- pega aquí tu API key
IBM_QUANTUM_CRN=CAMBIAR_POR_TU_CRN             <- pega aquí tu CRN
```

Guarda con **Ctrl+S**.

> 🔒 **Seguridad.** `.env` está en `.gitignore`: Git no lo sube. **No** lo
> compartas, **no** pegues la clave en chats ni capturas. Si se publica por
> error, **revócala** en IBM Cloud y crea otra (apuntes, apartado 9).

✏️ **Pregunta:**

9. ¿Por qué el repositorio incluye `.env.example` y no `.env`? ¿Qué pasaría si
   alguien subiera su `.env` a un repositorio público?

## Parte 6. Ejecución en un ordenador cuántico real

### 6.1 Comprobar la conexión sin gastar cuota

Lanza la plantilla real. El script se conecta, elige el equipo, optimiza los
ángulos y transpila; **antes de enviar** te pregunta si continuar. Si contestas
**N**, no se envía nada y no se gasta cuota: sirve para comprobar que las
credenciales funcionan.

```powershell
.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --config practicas\ibm\maxcut\parametros.txt.realquantum
```

Si ves `Equipo: ibm_... <- ORDENADOR CUÁNTICO REAL` y la pregunta
`¿Continuar? [s/N]`, todo está bien. (Contestar N deja una carpeta incompleta
en `ejecuciones\real_quantum\`; puedes borrarla.) Si sale un error de
credenciales, revisa la [tabla de problemas](#problemas-frecuentes).

### 6.2 Enviar el trabajo

Repite el comando y contesta **s**. Verás:

1. `Trabajo enviado. ID: ...`: el identificador de tu trabajo (*job*).
2. Una línea que se actualiza: `en cola` → `ejecutándose`. La **cola** puede
   durar de segundos a horas, según lo ocupado que esté el equipo, y **no se
   cobra**. Puedes ver tu trabajo en la web, en
   [Workloads](https://quantum.cloud.ibm.com/workloads).
3. Al terminar, el **tiempo cuántico facturado** (unos segundos) y los resultados.

> Si tienes que cerrar la terminal mientras espera, el trabajo **sigue en IBM**
> y puedes consultarlo en la web con su ID.

### 6.3 Analizar el resultado

Abre la carpeta nueva de `practicas\ibm\maxcut\ejecuciones\real_quantum\` (lleva el nombre
del equipo) y su `resumen.md`. Además de las tres imágenes de la parte 3, el
apartado **Ordenador cuántico utilizado** indica el equipo, el procesador, los
qubits físicos usados, el tiempo en cola y el tiempo facturado. El detalle
completo está en `equipo_cuantico.txt`.

Resultado esperado: entre el ideal (70 %) y algo por debajo del simulador con
ruido (64 %). El hardware real tiene efectos que el modelo de ruido no incluye y
cambia de un día a otro, porque el chip se recalibra.

✏️ **Preguntas:**

10. ¿En qué equipo se ejecutó? ¿Qué procesador tiene y cuántos qubits?
11. ¿Cuánto tiempo estuvo en cola? ¿Cuánto tiempo cuántico se facturó? ¿Cuánto
    te queda de cuota este mes?
12. ¿El resultado se distingue claramente del azar? ¿Se parece más al
    simulador ideal o al simulador con ruido?

## Parte 7. Comparar y sacar conclusiones

Rellena la tabla con tus tres ejecuciones (los datos están en cada `resumen.md`):

| | Simulador ideal | Simulador con ruido | Ordenador real |
|---|---:|---:|---:|
| Equipo | — | `fake_fez` | |
| Probabilidad de un corte óptimo (azar: 12,5 %) | | | |
| Corte medio (máximo 5; azar 3,0) | | | |
| Ratio de aproximación | | | |
| Puertas de 2 qubits del circuito transpilado | — | | |
| Fidelidad estimada | — | | |
| Tiempo en cola | — | — | |
| Tiempo cuántico facturado | — | — | |

✏️ **Conclusiones** (responde en 5-10 líneas):

13. ¿Funciona QAOA en el ordenador real con este problema? Justifícalo con los
    números de la tabla.
14. ¿Qué limita hoy el tamaño de los problemas que se pueden resolver en un
    ordenador cuántico real?
15. ¿Por qué se optimizan los ángulos en el simulador y solo se envía al
    ordenador real el circuito final?

### Ampliación (opcional)

* **Reto:** repite la parte 6 con `--grafo red8` (8 qubits, unas 80 puertas de 2
  qubits). ¿Se distingue todavía del azar (3,1 %)?
* Prueba redes aleatorias: `--grafo aleatorio --set NUM_NODOS=8 --set SEMILLA=3`.
* Todas las opciones del script están en [`practicas/ibm/maxcut/instrucciones.txt`](../maxcut/instrucciones.txt).

## Evaluación orientativa

| Criterio | Peso |
|---|---:|
| Entorno preparado y ejecuciones en simulador (partes 1-4) | 30 % |
| Cuenta y credenciales configuradas de forma segura (parte 5) | 15 % |
| Ejecución real completada y analizada (parte 6) | 20 % |
| Tabla comparativa y respuestas a las preguntas | 25 % |
| Conclusiones razonadas con datos | 10 % |

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `..venvScriptspython.exe: command not found` | Estás en bash con comandos de Windows: usa `.venv/bin/python` y `/`. |
| `No module named 'qiskit'` | No has preparado el entorno (parte 1) o no usas el Python de `.venv`. |
| `Tu .env aún tiene los valores CAMBIAR_...` | Sustituye los marcadores de `.env` por tu API key y tu CRN (parte 5.5). |
| `contiene el ID de la clave (ApiKey-...)` | Has copiado el ID, no la clave. Crea una clave nueva y copia el valor que se muestra una sola vez. |
| `IBM no reconoce la API key` | Clave incompleta, con espacios o revocada. Vuelve a copiarla o crea otra. |
| `El CRN de .env no corresponde...` | Copia el CRN completo con **Copy CRN**, no el texto abreviado de la tabla. |
| `No se puede usar 'ibm_...'` | Tu instancia no tiene acceso a ese equipo; quita `--backend` y se usará el menos ocupado. |
| El trabajo lleva mucho tiempo en cola | Es normal en horas punta. Puedes cerrar y consultarlo en *Workloads*, o cancelarlo (cancelar en cola no cuesta nada). |
| El simulador con ruido tarda mucho | Es normal (1-2 min con 5 qubits). Con `red8` puede tardar más. |

---

## Notas para el profesorado

* **Cada alumno usa su propia cuenta Open** (10 min de cuota por cuenta; la
  práctica gasta ≈ 5 s). No se comparte la clave del profesor.
* Las credenciales del profesor están **fuera del repositorio**, en
  `D:\quantumibm_api_key\`. Para una demostración:
  `Copy-Item ..\quantumibm_api_key\.env.example .env`.
* Las partes 1-4 no necesitan cuenta ni conexión a IBM: si falla el registro o
  la cola está saturada, la práctica se puede evaluar con el simulador con ruido.
* Las instancias Open están en `us-east` y no permiten **sesiones**; el script
  no las usa (envía un único trabajo).
