# Apuntes: computación cuántica para FP (nivel ASIR)

Lo **mínimo** que necesitas saber para entender y ejecutar la
[práctica de Max-Cut](practica_fp_maxcut.md) en un simulador y en un ordenador
cuántico real de IBM. No hace falta saber física: usamos analogías y casi
ninguna fórmula.

**Tiempo de lectura:** unos 45 minutos. Al final tienes un glosario y un test
de autoevaluación.

## Índice

1. [¿Para qué un ordenador cuántico?](#1-para-qué-un-ordenador-cuántico)
2. [Del bit al qubit](#2-del-bit-al-qubit)
3. [Varios qubits](#3-varios-qubits)
4. [Puertas y circuitos](#4-puertas-y-circuitos)
5. [Entrelazamiento e interferencia](#5-entrelazamiento-e-interferencia)
6. [El ruido: por qué el hardware real se equivoca](#6-el-ruido-por-qué-el-hardware-real-se-equivoca)
7. [Problemas de optimización y QAOA](#7-problemas-de-optimización-y-qaoa)
8. [Cómo se trabaja con IBM Quantum](#8-cómo-se-trabaja-con-ibm-quantum)
9. [Seguridad de las credenciales](#9-seguridad-de-las-credenciales)
10. [Glosario](#10-glosario)
11. [Test de autoevaluación](#11-test-de-autoevaluación)

---

## 1. ¿Para qué un ordenador cuántico?

Un ordenador cuántico **no** es un PC más rápido. No sirve para navegar,
compilar ni montar un servidor web. Es un **acelerador especializado**, como lo
es una GPU para los gráficos: el programa corre en un ordenador normal y solo
envía al chip cuántico la parte del cálculo para la que es bueno.

¿Y en qué es bueno? En problemas donde el número de combinaciones crece de forma
explosiva:

* **Optimización:** elegir la mejor combinación entre muchísimas (rutas, horarios,
  repartos de carga). Es lo que haremos en la práctica.
* **Simulación de moléculas y materiales:** química, fármacos, baterías.
* **Criptografía:** en el futuro, un ordenador cuántico grande podría romper RSA.
  Por eso ya existe la **criptografía post-cuántica**, un tema que sí afecta a un
  administrador de sistemas.

**Hoy** los ordenadores cuánticos son **experimentales**: tienen pocos cientos de
qubits y cometen errores. Se usan para investigar y aprender, que es lo que
vamos a hacer.

## 2. Del bit al qubit

Un **bit** clásico vale 0 o 1, como una **moneda apoyada en la mesa**: cara o
cruz.

Un **qubit** se parece más a una **moneda girando** en el aire: mientras gira
no es ni cara ni cruz, sino una mezcla de las dos con ciertas probabilidades. A
eso se le llama **superposición**.

Cuando **medimos** el qubit, la moneda cae: obtenemos 0 o 1, nunca «un poco de
cada». Y el qubit se queda en el valor medido: la superposición se pierde.

| | Bit clásico | Qubit |
|---|---|---|
| Valores mientras se calcula | 0 **o** 1 | Mezcla de 0 **y** 1 (superposición) |
| Al leerlo | Lo que vale | 0 o 1 **al azar**, con ciertas probabilidades |
| ¿Se puede leer sin cambiarlo? | Sí | No: medir lo «colapsa» al valor obtenido |
| Notación | `0`, `1` | $\lvert 0\rangle$, $\lvert 1\rangle$ (se lee «ket cero», «ket uno») |

Como el resultado de medir es **aleatorio**, un circuito cuántico se ejecuta
**muchas veces** y se cuentan los resultados. Cada repetición se llama **shot**.
Con 4000 shots obtienes algo como: «`00` salió 2010 veces y `11` salió 1990
veces», es decir, un histograma de probabilidades.

> **Idea clave:** un ordenador cuántico no devuelve «la respuesta», devuelve
> **muestras**. El algoritmo debe conseguir que la respuesta buena salga muchas
> más veces que las malas.

## 3. Varios qubits

Con varios qubits la superposición abarca **todas las combinaciones a la vez**:

| Qubits | Combinaciones posibles ($2^n$) | Ejemplo |
|---:|---:|---|
| 1 | 2 | `0`, `1` |
| 2 | 4 | `00`, `01`, `10`, `11` |
| 5 | 32 | las divisiones de la red de la práctica |
| 10 | 1024 | |
| 50 | ≈ $10^{15}$ | ya no cabe en la memoria de un superordenador |

Esto explica dos cosas:

* **Por qué interesa:** el estado de 50 qubits contiene más información de la
  que un ordenador normal puede guardar.
* **Por qué un simulador solo llega a unos 30 qubits:** simular $n$ qubits
  necesita guardar $2^n$ números. Cada qubit más **duplica** la memoria.

Pero cuidado: al medir solo obtienes **una** combinación. El «truco» de los
algoritmos cuánticos no es probarlo todo a la vez y leerlo todo (eso no se
puede), sino usar la **interferencia** (apartado 5) para que la combinación
buena sea la más probable.

**Cómo se lee una cadena en Qiskit:** el **qubit 0 está a la derecha**. En
`01101`, el qubit 0 vale 1, el qubit 1 vale 0, el qubit 2 vale 1, etc. Igual
que en un número binario, donde el bit de menos peso está a la derecha.

## 4. Puertas y circuitos

Un programa cuántico es un **circuito**: una línea horizontal por qubit y,
encima, **puertas** que se aplican de **izquierda a derecha**, como notas en
una partitura. Al final se mide.

```text
q0: ──H──■──────M──      H: pone q0 en superposición
         │                ■─X: CNOT, conecta q0 con q1
q1: ─────X──────M──      M: medida (moneda que cae)
```

Puertas que vas a ver:

| Puerta | Qubits | Qué hace (intuición) |
|---|---|---|
| **X** | 1 | La NOT de toda la vida: cambia 0 ↔ 1. |
| **H** (Hadamard) | 1 | «Lanza la moneda»: pone el qubit en 50 % 0 y 50 % 1. |
| **RX(θ)** | 1 | Gira el qubit un ángulo θ. Con θ pequeño apenas cambia; con θ = π es una X. |
| **CNOT** (CX) | 2 | NOT controlada: si el primer qubit es 1, invierte el segundo. |
| **RZZ(θ)** | 2 | Marca con un giro (fase) si dos qubits son iguales o distintos. Es la puerta de coste de Max-Cut. |
| **CZ** | 2 | La puerta de 2 qubits que el chip de IBM sabe hacer directamente. |
| **Medida** | 1 | Lee el qubit: devuelve 0 o 1. |

Las puertas de **2 qubits** son las importantes: crean las relaciones entre
qubits y son también las que **más fallan** en el hardware real.

**Transpilar.** El chip solo sabe hacer unas pocas puertas «nativas» (en IBM
Heron: `cz`, `rz`, `sx`, `x`) y solo entre qubits **vecinos** del chip. Antes de
enviar el circuito, Qiskit lo **traduce** (transpila): cambia cada puerta por
puertas nativas y añade intercambios (SWAP) cuando dos qubits no están
conectados. Es como compilar código fuente al juego de instrucciones de una CPU
concreta. El circuito resultante es **más largo**: en la práctica, 12 puertas
RZZ se convierten en 42 puertas CZ.

## 5. Entrelazamiento e interferencia

**Entrelazamiento.** Dos qubits pueden quedar «enlazados» de forma que sus
medidas salen **correlacionadas** aunque cada una por separado sea aleatoria.
Con el circuito `H` + `CNOT` de arriba (el **estado de Bell**) se obtiene `00`
la mitad de las veces y `11` la otra mitad, pero **nunca** `01` ni `10`. Lo
practicaste, o puedes practicarlo, en el
[tutorial del circuito de Bell](tutorial_circuito_bell.md).

**Interferencia.** Cada combinación tiene una especie de «onda» asociada (su
amplitud). Igual que dos olas en el agua se suman si coinciden o se anulan si
van a contrapié, las puertas hacen que las ondas de las **combinaciones buenas
se sumen** y las de las **malas se cancelen**. Esa es la verdadera fuente de
ventaja de un algoritmo cuántico.

## 6. El ruido: por qué el hardware real se equivoca

Los qubits de IBM son circuitos superconductores enfriados casi al cero
absoluto (−273 °C). Aun así, son muy frágiles:

| Error | Qué pasa | Analogía |
|---|---|---|
| **Decoherencia T1** | El qubit en 1 se «cae» a 0 con el tiempo (≈ 150 µs). | Una peonza que se para. |
| **Decoherencia T2** | La superposición se estropea y se comporta como una moneda normal (≈ 90 µs). | La moneda deja de girar «limpia». |
| **Error de puerta** | Una puerta hace una operación algo distinta. Las de 2 qubits fallan ≈ 0,4 % de las veces. | Una errata al copiar. |
| **Error de lectura** | Se lee 1 cuando era 0, o al revés (≈ 1 %). | Leer mal un dígito. |

Consecuencias prácticas:

* **Cuanto más largo el circuito, peor.** Los errores se acumulan. Una
  estimación sencilla de la probabilidad de que el circuito salga **sin ningún
  error** (fidelidad) es multiplicar $(1 - \text{error})$ de todas sus puertas.
  Con 42 puertas CZ: $0{,}996^{42} \approx 0{,}84$, es decir, ≈ 84 %.
* **Hay que comparar siempre con el ideal y con el azar.** Si el resultado del
  ordenador real se parece al azar, el ruido ha borrado la señal.
* **Mitigación de errores:** técnicas que reducen el efecto del ruido sin
  eliminarlo (desacoplamiento dinámico, *twirling*...). El script las activa
  solas en el ordenador real.

Para practicar sin gastar cuota existe el **simulador con ruido**: simula el
circuito en tu PC añadiendo errores con las cifras medidas en un chip real.
Más detalle en la [guía rápida](guia_rapida_ibm_quantum.md#2-qué-es-el-modo-ruido).

## 7. Problemas de optimización y QAOA

### 7.1 Optimización combinatoria

Un problema de **optimización combinatoria** consiste en elegir la **mejor**
combinación entre un número enorme de posibles. Ejemplos cercanos a ASIR:

* Dividir una red en dos segmentos de forma que el tráfico entre ellos sea el
  mínimo (o el máximo, según el objetivo).
* Repartir máquinas virtuales entre servidores para equilibrar la carga.
* Asignar turnos de guardia o franjas de copias de seguridad sin conflictos.

### 7.2 Max-Cut, el problema de la práctica

Tenemos una red: **nodos** unidos por **enlaces**. Hay que repartir los nodos en
**dos grupos (A y B)** cortando el **máximo número de enlaces** (un enlace está
cortado si une un nodo de A con uno de B).

* Cada nodo es un **qubit**: `0` = grupo A, `1` = grupo B.
* Cada combinación de bits es una **división** de la red.
* Con $n$ nodos hay $2^n$ divisiones: con 5 nodos se pueden probar todas
  (**fuerza bruta**); con 50, no.

### 7.3 QAOA: un algoritmo híbrido

**QAOA** (*Quantum Approximate Optimization Algorithm*) combina un ordenador
clásico y uno cuántico en un **bucle**:

```text
         ┌──────────────────────────────┐
         │  ORDENADOR CLÁSICO           │
         │  elige los ángulos γ y β     │◄─────────────┐
         └──────────────┬───────────────┘              │
                        │ ángulos                      │ «nota»: corte medio
                        ▼                              │
         ┌──────────────────────────────┐              │
         │  ORDENADOR CUÁNTICO          │              │
         │  ejecuta el circuito y mide  ├──────────────┘
         └──────────────────────────────┘
   Se repite hasta que la nota no mejora. Al final: medir y elegir la mejor división.
```

El circuito QAOA tiene tres bloques:

1. **H en todos los qubits:** todas las divisiones a la vez, por igual (como
   lanzar una moneda por nodo).
2. **Bloque de coste**, una puerta **RZZ(2γ)** por enlace: «marca» cada división
   según los enlaces que corta.
3. **Mezclador**, una puerta **RX(2β)** por nodo: hace **interferir** las
   divisiones para que las buenas se refuercen.

Los bloques 2 y 3 forman una **capa** y se pueden repetir *p* veces. **γ
(gamma)** y **β (beta)** son los **ángulos**: las «ruedas» que el ordenador
clásico ajusta. Más capas dan mejor resultado en un ordenador perfecto, pero
más puertas y, por tanto, más ruido en uno real.

**El paisaje.** Con una capa solo hay dos ángulos, así que se puede pintar un
**mapa de calor**: cada punto es una pareja (γ, β) y su color indica lo buena
que es (**amarillo** = muchos enlaces cortados, **morado** = pocos). Buscar los
mejores ángulos es buscar la **zona más amarilla**. Lo verás en la práctica.

**En la práctica** optimizamos los ángulos en el **simulador** (gratis) y solo
enviamos al ordenador real el **circuito final**. Así se gastan unos pocos
segundos de cuota.

## 8. Cómo se trabaja con IBM Quantum

IBM ofrece sus ordenadores cuánticos como un **servicio en la nube**, de forma
muy parecida a cualquier proveedor cloud que conozcas (AWS, Azure...):

| Concepto IBM | Qué es | Equivalente que ya conoces |
|---|---|---|
| **IBMid / cuenta** | Tu usuario en IBM Cloud | Cuenta de un proveedor cloud |
| **Instancia** | Contenedor de recursos con un **plan** (cuota) y una región | Suscripción o proyecto |
| **Plan Open** | Plan gratuito: unos **10 minutos de QPU** cada 28 días | Capa gratuita (*free tier*) |
| **CRN** | Identificador único de tu instancia (`crn:v1:bluemix:...`) | ARN de AWS, ID de suscripción |
| **API key** | Clave secreta para que un programa actúe en tu nombre | Token de API, clave de acceso |
| **QPU / backend** | El ordenador cuántico concreto (`ibm_fez`, `ibm_torino`...) | El servidor o la máquina destino |
| **Job (trabajo)** | Un envío de circuitos para ejecutar | Un trabajo en una cola de impresión o un *batch* |
| **Cola** | Los trabajos esperan turno; la espera **no** se cobra | Cola de un sistema de colas (*scheduler*) |
| **Cuota** | Solo se cobra el **tiempo cuántico** (≈ 0,3 ms por shot + unos segundos por trabajo) | Facturación por uso |
| **Qiskit** | Librería de Python para crear y enviar circuitos | Un SDK |
| **Sampler** | La «primitiva» de Qiskit que mide un circuito y devuelve cuántas veces salió cada cadena | Una llamada a la API |

El flujo completo de una ejecución real, que el script hace por ti:

```text
.env (API key + CRN) ──► conectar a IBM ──► elegir QPU (la menos ocupada)
      ──► transpilar el circuito para ese chip ──► enviar job (Sampler)
      ──► esperar en cola ──► ejecutar (se cobra) ──► recibir los conteos
```

Puedes ver los equipos, sus colas y tus trabajos en
[quantum.cloud.ibm.com](https://quantum.cloud.ibm.com/) (apartados *Compute
resources* y *Workloads*).

## 9. Seguridad de las credenciales

La **API key** es como una contraseña: quien la tenga puede gastar la cuota de
tu instancia. Buenas prácticas, las mismas que para cualquier credencial de
sistemas:

* Guárdala en un archivo **`.env`** local, **nunca** dentro del código.
* El archivo `.env` está en **`.gitignore`**: Git no lo sube. En el repositorio
  solo está `.env.example`, una **plantilla** con valores `CAMBIAR_...`.
* No la pegues en chats, foros ni capturas de pantalla.
* Si se publica por error (por ejemplo, en GitHub), **revócala** y crea otra:
  borrar el archivo no basta, porque queda en el **historial** de Git.
* Cada persona usa **su propia** clave (principio de mínimo privilegio y
  trazabilidad).

## 10. Glosario

| Término | Significado |
|---|---|
| **Qubit** | Unidad de información cuántica; puede estar en superposición de 0 y 1. |
| **Superposición** | Estado «mezcla» de varias combinaciones a la vez, hasta que se mide. |
| **Medida** | Lectura de un qubit; da 0 o 1 al azar y destruye la superposición. |
| **Shot** | Una ejecución + medida del circuito. Se hacen miles. |
| **Puerta** | Operación sobre uno o dos qubits (H, X, RX, CNOT, RZZ, CZ...). |
| **Circuito** | Secuencia de puertas sobre unos qubits, terminada en medidas. |
| **Profundidad** | Número de «pasos» del circuito; más profundidad = más tiempo = más ruido. |
| **Entrelazamiento** | Correlación entre qubits que no tiene equivalente clásico. |
| **Interferencia** | Suma o cancelación de amplitudes; refuerza las respuestas buenas. |
| **Decoherencia** | Pérdida de la información cuántica con el tiempo (T1, T2). |
| **Ruido** | Conjunto de errores del hardware real. |
| **Fidelidad** | Probabilidad estimada de que el circuito se ejecute sin errores. |
| **Transpilar** | Traducir el circuito a las puertas y conexiones de un chip concreto. |
| **QPU** | *Quantum Processing Unit*: el procesador cuántico. |
| **Backend** | El equipo (real o simulado) donde se ejecuta el circuito. |
| **Simulador** | Programa que calcula en un PC lo que haría un ordenador cuántico perfecto. |
| **Simulador con ruido** | Simulador que añade los errores medidos en un chip real. |
| **QAOA** | Algoritmo cuántico-clásico para problemas de optimización. |
| **Capa (p)** | Una repetición del bloque de coste + mezclador en QAOA. |
| **γ, β** | Los ángulos de QAOA que ajusta el ordenador clásico. |
| **Corte** | Enlace que une nodos de grupos distintos (Max-Cut). |
| **Fuerza bruta** | Probar todas las combinaciones; solo viable con problemas pequeños. |
| **Job** | Trabajo enviado a IBM. |
| **CRN** | Identificador de tu instancia de IBM Quantum. |
| **API key** | Clave secreta de acceso a IBM Cloud. |

## 11. Test de autoevaluación

1. ¿Por qué un circuito cuántico se ejecuta miles de veces (shots)?
2. Un circuito con 6 qubits, ¿cuántas combinaciones puede tener en superposición?
3. En la cadena `10010` medida en Qiskit, ¿cuánto vale el qubit 0? ¿Y el qubit 4?
4. ¿Qué puerta pone un qubit en 50 % 0 y 50 % 1?
5. ¿Por qué un simulador normal no puede simular 60 qubits?
6. ¿Qué es transpilar y por qué el circuito transpilado es más largo?
7. ¿Por qué los circuitos largos dan peores resultados en el hardware real?
8. En QAOA, ¿qué hace el ordenador clásico y qué hace el cuántico?
9. ¿Qué se cobra en IBM Quantum: el tiempo en cola o el tiempo cuántico?
10. Has subido tu API key a GitHub por error. ¿Basta con borrar el archivo y hacer otro commit?

<details>
<summary>Soluciones</summary>

1. Porque cada medida da un resultado **aleatorio**; repitiendo se obtienen las
   **probabilidades** de cada resultado.
2. $2^6 = 64$.
3. El qubit 0 es el bit de la **derecha**: vale **0**. El qubit 4 es el de la
   izquierda: vale **1**.
4. **H** (Hadamard).
5. Porque necesitaría guardar $2^{60} \approx 10^{18}$ números: mucha más memoria
   de la que existe en cualquier ordenador.
6. Traducir el circuito a las puertas nativas del chip y a sus conexiones; se
   alarga porque cada puerta se descompone en varias nativas y se añaden SWAP
   entre qubits que no son vecinos.
7. Porque cada puerta añade una probabilidad de error y la decoherencia actúa
   durante todo el tiempo: los errores se acumulan.
8. El clásico **elige y ajusta los ángulos** (γ, β); el cuántico **ejecuta el
   circuito y mide**, y devuelve la «nota» (corte medio) de esos ángulos.
9. Solo el **tiempo cuántico** (ejecución en el chip). La cola no se cobra.
10. **No**: la clave queda en el historial de Git. Hay que **revocarla** en IBM
    Cloud y crear otra.

</details>

---

**Siguiente paso:** la [práctica de Max-Cut](practica_fp_maxcut.md).

**Referencias:** [IBM Quantum Platform](https://quantum.cloud.ibm.com/) ·
[Documentación de Qiskit](https://quantum.cloud.ibm.com/docs) ·
[Guía rápida de este proyecto](guia_rapida_ibm_quantum.md)
