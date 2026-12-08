# 1 · Conceptos básicos de computación cuántica

> **Objetivo de la unidad:** entender qué es un qubit y las propiedades cuánticas (superposición, medición, interferencia, entrelazamiento, decoherencia y efecto túnel) que usan los ordenadores cuánticos. No hace falta saber física: buscamos la **idea** y su utilidad en informática.

![Propiedades físicas cuánticas](../img/propiedades-cuanticas.jpg)

---

## 1.1 ¿Qué es la computación cuántica?

La computación cuántica es un **paradigma de computación distinto** al de la informática clásica:

| Ordenador clásico (PC, móvil, servidor) | Ordenador cuántico |
|---|---|
| Unidad mínima: **bit** → vale 0 **o** 1 | Unidad mínima: **qubit** → puede ser 0, 1 **o una combinación de ambos** |
| Procesa paso a paso con puertas lógicas | Aprovecha leyes de la mecánica cuántica |
| Sirve para casi todo | Sirve para **ciertos problemas** muy concretos |

Su ventaja **no** es ser "más rápido en todo". Es que, para algunos problemas (optimización, simulación química, criptografía…), puede encontrar la solución de una forma a la que un ordenador clásico no tiene acceso, y que a este le llevaría muchísimo tiempo.

> ⚠️ **¿Ya ganan a los clásicos? Solo en tareas de laboratorio.** Se llama **ventaja cuántica** al momento en que un ordenador cuántico resuelve un problema mejor, más rápido o más barato que el mejor superordenador (**HPC**). **Estado a finales de 2026:** IBM y la Universidad de Chicago anunciaron en julio una ventaja **verificada** con 70 qubits lógicos (unos 15 minutos), y la comunidad la sigue revisando. Pero son tareas hechas a medida para ser difíciles, **no problemas útiles**. Un [rastreador público](https://quantum-advantage-tracker.github.io/) lista cada candidato y lo marca como «superado» si un algoritmo clásico lo alcanza: en **optimización** (QAOA y similares) no hay ninguno activo. En problemas reales (optimización, logística, química) **todavía no se ha demostrado**.

> **Analogía: una GPU.** Un ordenador cuántico no sirve para navegar, compilar ni montar un servidor web. Es un **acelerador especializado**: el programa corre en un PC normal y solo envía al chip cuántico la parte del cálculo para la que es bueno, igual que se envían los gráficos a la tarjeta gráfica.

> 🎬 Vídeo recomendado: [FÍSICA CUÁNTICA: los conceptos básicos en 25 minutos](https://youtu.be/bkUjjTwluQI)

## 1.2 Mecánica cuántica en una frase

La **mecánica cuántica** describe cómo se comporta la materia a escala muy pequeña (átomos, electrones, fotones). A esa escala las partículas no se comportan como "bolitas" con una posición fija, sino como **ondas de probabilidad**. Los ordenadores cuánticos sustituyen los circuitos de bits por partículas cuánticas (**qubits**) para aprovechar ese comportamiento.

Principios clave que veremos:

1. Qubit
2. Superposición
3. Medición (colapso)
4. Interferencia
5. Entrelazamiento
6. Decoherencia
7. Efecto túnel

---

## 1.3 El qubit

| ![Bit vs Qubit](../img/bit-vs-qubit.png) |
|---|
| *Un bit está en 0 o en 1. Un qubit puede estar en cualquier punto de la esfera: una mezcla de 0 y 1.* |

- Un **bit clásico** es como una **moneda apoyada en la mesa**: cara o cruz, 0 o 1.
- Un **qubit** se parece a una **moneda girando** en el aire: mientras gira no es ni cara ni cruz, sino una **combinación ponderada de 0 y 1 a la vez**. Al medir, la moneda **cae**.

| | Bit clásico · moneda apoyada | Qubit · moneda girando |
|---|---|---|
| Mientras se calcula | 0 **o** 1 | Mezcla de 0 **y** 1 (superposición) |
| Al leerlo | Lo que vale | 0 o 1 **al azar**, con ciertas probabilidades |
| ¿Se puede leer sin cambiarlo? | Sí | **No**: medir lo deja en el valor obtenido |
| Notación | `0`, `1` | \|0⟩, \|1⟩ («ket cero», «ket uno») |

Matemáticamente:

```
|ψ⟩ = α|0⟩ + β|1⟩ con |α|² + |β|² = 1
```

- α y β se llaman **amplitudes de probabilidad**.
- |α|² = probabilidad de obtener **0** al medir.
- |β|² = probabilidad de obtener **1** al medir.
- La suma vale 1 (100 %): al medir **siempre** sale 0 o 1, nunca "nada".

**Ejemplo:** si |α|² = 0,7 y |β|² = 0,3, al medir 100 qubits preparados igual saldrán ≈70 ceros y ≈30 unos.

### Hardware real
Mantener un qubit en superposición es muy difícil: hay que **aislarlo** casi por completo y **enfriarlo cerca del cero absoluto (−273 °C)**. Eso exige grandes criostatos y mucha energía.

| ![Criostato](../img/criostato-qpu.jpg) | ![Chip D-Wave](../img/dwave-chip.jpg) |
|---|---|
| *Criostato con el procesador cuántico en la parte inferior* | *Chip de un annealer cuántico D-Wave (Fuente: D-Wave)* |

---

## 1.4 La esfera de Bloch

Es la forma "visual" de representar un qubit: una **esfera de radio 1**.

- **Polo norte** = estado |0⟩
- **Polo sur** = estado |1⟩
- **Cualquier otro punto de la superficie** = una superposición.
- Los puntos **del interior** representan estados "estropeados" por el ruido (decoherencia).

![Esfera de Bloch](../img/esfera-bloch.png)

🧪 **Animación:** [Qubit — esfera de Bloch](https://jc-csl.github.io/animaciones-vr/animaciones/esfera-bloch/index.html) (animación propia del módulo).

🧪 **Simulador interactivo:** [Grok the Bloch Sphere](https://javafxpert.github.io/grok-bloch/) — mueve el vector y observa las probabilidades.

---

## 1.5 Superposición

> Un qubit puede estar en una combinación de |0⟩ y |1⟩ **al mismo tiempo**, con ciertas probabilidades.

### Una analogía física: el electrón
El modelo atómico antiguo (Bohr) dibujaba electrones girando en órbitas como planetas. La mecánica cuántica lo descarta: el electrón **no está en un punto concreto**, sino "repartido" en una **nube de probabilidad** (orbital). Solo cuando **medimos** aparece en un lugar concreto.

| ![Indeterminación](../img/orbital-indeterminacion.jpg) | ![Probabilidad](../img/orbital-probabilidad.jpg) | ![Orbital](../img/orbital-animado.gif) |
|---|---|---|

*Fuente: [Quantum Fracture (YouTube)](https://www.youtube.com/@QuantumFracture)*

### Con varios qubits: crecimiento exponencial

**3 bits clásicos** pueden guardar 8 combinaciones (000, 001, …, 111) pero **solo una cada vez**. Para pasar de 101 a 111 hay que cambiar bits uno a uno.

**3 qubits** pueden estar en superposición de **las 8 combinaciones a la vez**:

```
|ψ⟩ = α₀|000⟩ + α₁|001⟩ + … + α₇|111⟩
```

- |ψ⟩ ("ket psi") = estado total del sistema.
- |000⟩, |001⟩… = los 8 estados clásicos posibles.
- α₀, α₁… = amplitudes; la suma de sus cuadrados es 1.

**Con n qubits se representan 2ⁿ estados simultáneos.**

![Superposición de n qubits](../img/superposicion-n-qubits.jpg)

![Crecimiento 2^n](../img/crecimiento-2n.png)

| Qubits | Estados simultáneos | Memoria para simularlo en un PC |
|---:|---:|---|
| 1 | 2 | |
| 3 | 8 | |
| 10 | 1.024 | 16 KB |
| 20 | ≈ 1 millón | 16 MB |
| 30 | ≈ 1.000 millones | **16 GB**: el límite de un PC |
| 50 | ≈ 10¹⁵ (mil billones) | 16 PB: ningún superordenador |
| 100 | ≈ 10³⁰ (más que estrellas en el universo observable) | imposible |

> **¿Por qué un simulador solo llega a unos 30 qubits?** Simular n qubits exige guardar los 2ⁿ números (16 bytes cada uno). **Cada qubit más duplica la memoria.** Por eso hace falta el hardware real.

> **¿Cabe en la RAM de un superordenador?** No. Guardar los 10¹⁵ estados de 50 qubits (16 bytes cada uno) exige unos **16 PB (petabytes)**. 1 PB = 1.000 TB = **1 millón de GB**: serían 16 millones de GB, la RAM de **un millón de portátiles** de 16 GB. Los mayores superordenadores del mundo tienen menos de 10 PB de memoria en total.
>
> **¿Y los átomos?** 10¹⁵ aún es «poco»: solo la Tierra tiene unos 10⁵⁰ átomos. Pero con unos **270 qubits** hay más estados (2²⁷⁰ ≈ 10⁸¹) que **átomos en todo el universo observable** (≈ 10⁸⁰): ningún ordenador clásico podría ni siquiera escribirlos.

---

## 1.6 Medición y colapso

Al **medir** un qubit, su superposición **colapsa** a un valor clásico: 0 (con probabilidad |α|²) o 1 (con probabilidad |β|²).

- Mientras **no medimos**, el estado evoluciona de forma ordenada (*unitaria y coherente*) y podemos "moldearlo" con campos electromagnéticos (microondas, láseres…).
- Al medir obtenemos **un único resultado**. Por eso los algoritmos cuánticos se diseñan para que la respuesta correcta sea **la más probable** en el momento de medir.

> ⚠️ Idea errónea frecuente: "el ordenador cuántico prueba todas las soluciones y las lee todas a la vez". **Falso:** solo leemos una. El truco está en la interferencia.

Como cada medida es aleatoria, el circuito se ejecuta **muchas veces** y se cuentan los resultados. Cada repetición es un **shot**: con 4.000 shots se obtiene algo como «`0` salió 2.010 veces y `1`, 1.990».

> 💡 **Idea clave:** un ordenador cuántico no devuelve «la respuesta»: devuelve **muestras**. El algoritmo tiene que conseguir que la respuesta buena salga muchas más veces que las malas.

---

## 1.7 Interferencia cuántica

La superposición **sola no basta**. La verdadera ventaja aparece cuando el algoritmo usa **interferencia** para cambiar las probabilidades antes de medir:

- **Interferencia constructiva:** las amplitudes de la respuesta correcta se **suman** → aumenta su probabilidad.
- **Interferencia destructiva:** las amplitudes de las respuestas incorrectas se **cancelan** → su probabilidad baja casi a cero.

![Interferencia de ondas](../img/interferencia-ondas.jpg)

**Analogía de las olas en un estanque:** cada estado posible es un punto del agua. Si en un punto las ondas llegan "pico con valle", se anulan (incorrecto). Si llegan "pico con pico", se refuerzan (correcto).

**Analogía de los exploradores:** 1.000 exploradores (qubits en superposición) salen a la vez por todo el terreno. Cuando están en valles poco profundos sus señales de radio se cancelan; cuando encuentran el valle más profundo, se suman y atraen a los demás. Al final casi todos están en el valle más profundo: esa es la respuesta que medimos.

### Shor: el algoritmo que rompería RSA

**RSA** (y también Diffie-Hellman y las curvas elípticas) se basa en un problema **fácil en un sentido y dificilísimo al revés**: 61 × 53 = 3.233 es fácil; averiguar que 3.233 = 61 × 53 es difícil. Con dos primos de unas 300 cifras cada uno (clave **RSA-2048**), multiplicar es instantáneo, pero deshacer la multiplicación es imposible en la práctica. La clave pública es el producto; la privada, los dos primos.

**Cómo lo hace Shor.** Convierte «buscar los factores» en «buscar el **ritmo** con que se repite una secuencia de números». Los qubits prueban todas las posiciones de la secuencia a la vez y la **interferencia** hace que solo «suene» el ritmo correcto. Con ese ritmo, un PC calcula los factores en un momento.

| Romper una clave RSA-2048 | Tiempo estimado |
|---|---|
| El mayor RSA roto hasta hoy con ordenadores clásicos: RSA-250 (829 bits, 2020) | ≈ 2.700 años de CPU, repartidos en miles de procesadores |
| RSA-2048 con el mejor algoritmo clásico y un superordenador | **Miles de millones de años** (más que la edad del universo) |
| RSA-2048 con Shor en un ordenador cuántico futuro (≈ 1.400 qubits lógicos ≈ 1 millón de físicos) | **Menos de una semana** (estimación de Google, 2025) |
| Ordenadores cuánticos de hoy | No pueden: el mayor número factorizado con Shor es de juguete (21 = 3 × 7) |

> ⚠️ **¿Es «mil qubits» suficiente?** Ya hay chips con más de 1.000 qubits físicos, pero con ruido. Shor necesita unos **1.400 qubits lógicos** (sin errores), y cada uno se fabrica con cientos de qubits físicos y corrección de errores: en total, **≈ 1 millón de qubits físicos**.

> 🔴 **Por eso es urgente.** Shor da una mejora **exponencial**: no basta con alargar la clave. RSA, Diffie-Hellman y las curvas elípticas (con las que se **acuerdan las claves** y se **firman y autentican** webs, correos y actualizaciones) hay que **sustituirlos** por criptografía post-cuántica (unidad 2).

### Grover: buscar más rápido, pero «solo» al cuadrado

Busca un dato en una lista **sin ningún orden**. Un PC tiene que probar uno a uno: de media, la mitad. Grover usa la interferencia para ir «subiendo el volumen» de la respuesta correcta en cada paso y lo consigue en unos **√N pasos**: con 1.000.000 de opciones, un PC necesita ≈ 500.000 intentos y Grover ≈ 1.000.

**Ejemplo práctico: la fuerza bruta contra el cifrado simétrico.** Con **AES** se cifran los datos (discos con BitLocker, Wi-Fi WPA2/3, el tráfico de HTTPS y VPN una vez acordada la clave). Para romperlo sin la clave hay que probar todas las claves posibles:

| Clave | Combinaciones | Fuerza bruta clásica | Con Grover | Seguridad que queda |
|---|---|---|---|---|
| AES-128 | 2¹²⁸ | ≈ 2¹²⁷ intentos | ≈ 2⁶⁴ pasos | 64 bits: justo |
| **AES-256** | 2²⁵⁶ | ≈ 2²⁵⁵ intentos | ≈ 2¹²⁸ pasos | **128 bits: de sobra** |

2¹²⁸ pasos, aunque fueran mil billones por segundo, llevarían más de 10¹⁵ años.

> ✅ **Solución fácil: duplicar la clave.** Grover reduce los intentos a su raíz cuadrada, es decir, **divide a la mitad los bits de seguridad**. Pasando de AES-128 a **AES-256** se vuelve a estar como antes. Con los resúmenes (hash) pasa lo mismo: SHA-256 o SHA-384.

| | Shor | Grover |
|---|---|---|
| Mejora | **Exponencial** | Cuadrática (√N) |
| Ataca a | Clave pública: RSA, Diffie-Hellman, curvas elípticas (acordar claves, **firmar y autenticar**) | Cifrado simétrico (AES) y hash (SHA) |
| Defensa | **Cambiar de algoritmo**: criptografía post-cuántica | **Alargar la clave**: AES-256 |
| Urgencia | **Alta**: «guarda ahora, descifra después» | Baja: AES-256 ya es lo habitual |

**En resumen:** Shor obliga a **cambiar las cerraduras**; Grover solo obliga a usar una **llave más larga**.

---

## 1.8 Entrelazamiento

Es una **correlación cuántica** entre qubits: el estado de uno queda ligado al del otro, **aunque estén lejos**. Si medimos uno, sabemos al instante qué vale el otro.

| ![Fotones entrelazados](../img/entrelazamiento-fotones.jpg) | ![Qubits entrelazados](../img/entrelazamiento-qubits.jpg) |
|---|---|
| *Si el fotón 1 es rojo, el 2 es azul (y viceversa)* | *Simulación interactiva de dos qubits entrelazados* |

🧪 **Animación:** [Entrelazamiento cuántico: mide un qubit y el otro colapsa](https://jc-csl.github.io/animaciones-vr/animaciones/entrelazamiento-cuantico/index.html) · [nivel avanzado: test de Bell](https://jc-csl.github.io/animaciones-vr/animaciones/entrelazamiento-cuantico/avanzado.html)

Para qué sirve:
- Crear relaciones fuertes entre qubits (imprescindible en Shor y Grover).
- Teleportación cuántica y comunicaciones seguras.

> **Ejemplo que ejecutaremos en IBM: el estado de Bell.** Dos qubits entrelazados son como **dos monedas que siempre caen iguales**: cada una por separado sale al azar, pero juntas dan `00` la mitad de las veces y `11` la otra mitad, y **nunca** `01` ni `10`.

---

## 1.9 Decoherencia

Es la **pérdida del comportamiento cuántico**: el qubit deja de estar en superposición y se convierte en un bit clásico.

- Puede provocarse **a propósito** (al medir).
- O **por accidente**: calor, vibraciones, radiación, campos electromagnéticos…

Los estados cuánticos son **extremadamente frágiles**. La lucha contra la decoherencia (aislamiento, frío extremo, **corrección de errores**) es el gran reto para construir ordenadores cuánticos útiles.

| Error del hardware real | Qué pasa | Analogía |
|---|---|---|
| **Decoherencia T1** | El qubit en 1 «se cae» a 0 (≈ 150 µs) | Una peonza que se para |
| **Decoherencia T2** | La superposición se estropea (≈ 90 µs) | La moneda deja de girar limpia |
| **Error de puerta** | Una operación sale algo distinta (2 qubits: ≈ 0,4 %) | Una errata al copiar |
| **Error de lectura** | Se lee 1 cuando era 0, o al revés (≈ 1 %) | Leer mal un dígito |

*Cifras orientativas de un chip IBM Heron. En la unidad 2 calculamos cómo se acumulan.*

---

## 1.10 Efecto túnel cuántico

Una partícula cuántica puede **atravesar una barrera de energía** que, clásicamente, no podría superar. Es como aparecer al otro lado de una montaña **sin escalarla**.

![Túnel cuántico vs salto térmico](../img/tunel-cuantico-vs-salto-termico.png)

*Fuente: Wikipedia*

🧪 **Simulador en la web (1.10):** [¿saltar la montaña o atravesarla?](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s1-12). Una bolita en el valle poco profundo intenta pasar al profundo por **salto térmico** (depende de la altura de la barrera y de la temperatura) o por **túnel** (depende de la anchura de la barrera, no de la temperatura). En la unidad 3 ([simulador 3.4](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s3-4)) la misma bola recorre un paisaje con muchos valles.

En **optimización** imaginamos las soluciones como un **paisaje de montañas y valles** (energía = coste). El efecto túnel ayuda a escapar de un **valle poco profundo (mínimo local)** para llegar al **valle más profundo (mínimo global)**. Es la base del **Quantum Annealing** (unidad 3).

---

## 1.11 ¿Cómo "piensa" un ordenador cuántico? La analogía del laberinto

- **Ordenador clásico:** prueba los caminos uno a uno (fuerza bruta) y recuerda los callejones sin salida.
- **Ordenador cuántico:** no prueba todos los caminos a la vez. Trabaja con **amplitudes** que, como ondas, se superponen e interfieren: los caminos malos se cancelan y el bueno se refuerza, como si tuviera "vista de pájaro" del laberinto.

> Otra imagen: en vez de recorrer el laberinto pasillo a pasillo, **lo inundas de agua**: el flujo encuentra la salida de forma natural.

---

## ✅ Resumen de la unidad

| Propiedad | En una frase | ¿Para qué sirve? |
|---|---|---|
| **Qubit** | 0, 1 o mezcla de ambos | Unidad de información cuántica |
| **Superposición** | n qubits → 2ⁿ estados a la vez | Explorar muchas soluciones |
| **Medición** | Colapsa a 0 o 1 con cierta probabilidad; se repite en miles de *shots* | Obtener el resultado (muestras) |
| **Interferencia** | Sumar lo correcto, cancelar lo incorrecto | Que la buena respuesta sea la más probable |
| **Entrelazamiento** | Qubits correlacionados | Algoritmos potentes, comunicaciones seguras |
| **Decoherencia** | Pérdida de lo cuántico por ruido | El enemigo a combatir |
| **Efecto túnel** | Atravesar barreras de energía | Escapar de mínimos locales (annealing) |

### Preguntas de repaso
1. ¿Cuántos estados representa un sistema de 8 qubits en superposición?
2. Si |α|² = 0,25, ¿qué probabilidad hay de medir 1?
3. ¿Por qué decimos que la superposición "no basta" para tener ventaja cuántica?
4. ¿Qué relación tiene el efecto túnel con los problemas de optimización?
5. ¿Por qué un circuito cuántico se ejecuta miles de veces (shots)?
6. ¿Por qué un PC no puede simular 60 qubits?

<details><summary>Soluciones</summary>

1. 2⁸ = 256 estados. 2. 0,75 (75 %). 3. Porque al medir solo leemos un resultado; hace falta interferencia para que ese resultado sea el correcto. 4. Permite pasar de un mínimo local a otro mejor sin "subir" la barrera de energía. 5. Porque cada medida es aleatoria; repitiendo se obtienen las probabilidades. 6. Tendría que guardar 2⁶⁰ ≈ 10¹⁸ números: mucha más memoria de la que existe.
</details>
