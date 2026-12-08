# 2 · Hardware cuántico y las tres máquinas del curso

> **Objetivo de la unidad:** conocer los tipos de qubits, los dos grandes modelos de ordenador cuántico (**puertas lógicas** y **annealing**), los fabricantes principales, en qué punto real está la tecnología hoy y cómo son las tres máquinas del curso: **D-Wave, Fujitsu e IBM**.

---

## 2.1 Tipos de qubits

Los qubits se fabrican con sistemas físicos que muestran comportamiento cuántico. Cada tecnología tiene ventajas e inconvenientes:

| Tipo | Cómo es | ✅ Ventaja | ❌ Inconveniente | Quién lo usa |
|---|---|---|---|---|
| **Superconductores** | Circuitos que conducen sin resistencia a ≈ −273 °C | Muy rápidos, control preciso | Necesitan criostatos enormes | IBM, Google, Rigetti, D-Wave |
| **Iones atrapados** | Átomos cargados sujetos con campos y controlados con láser | Muy fiables, poco error | Más lentos | Quantinuum, IonQ |
| **Átomos neutros** | Átomos colocados con "pinzas" láser | Escalan a muchos qubits | Tecnología joven | Pasqal, QuEra |
| **Fotones** | Partículas de luz | Viajan por fibra óptica | Difíciles de hacer interactuar | Comunicación y criptografía cuántica |
| **Puntos cuánticos** | Un electrón atrapado en un semiconductor | Compatible con fábricas de chips actuales | Muy experimental | Intel y centros de investigación |

---

## 2.2 Dos modelos de ordenador cuántico

| | **Puertas lógicas (gate-based)** | **Quantum Annealing** |
|---|---|---|
| Idea | "Ordenador cuántico universal": circuitos de puertas cuánticas | Máquina especializada en buscar el **mínimo de energía** |
| Sirve para | Cualquier algoritmo cuántico (Shor, Grover, química…) | **Optimización** (problemas QUBO / Ising) |
| Qubits hoy | Decenas o cientos de alta calidad | Miles |
| Sensibilidad al ruido | Muy alta: un error estropea el cálculo | Más robusto |
| Ejemplos | IBM, Google, Quantinuum, IonQ | **D-Wave** (cuántico) · **Fujitsu Digital Annealer** (digital, inspirado en lo cuántico) |

Un circuito de puertas se lee como una **partitura**: una línea por qubit y las puertas, como notas, de izquierda a derecha. Al final se mide.

```text
q0: ──H──■──M──   H: lanza la moneda (superposición)
         │
q1: ─────X──M──   ■─X: une q0 con q1 (entrelazamiento)
```

### ¿Por qué el annealing tiene muchos más qubits?
- **Tarea más simple:** solo busca el valle más bajo de un paisaje de energía; no tiene que ejecutar cualquier algoritmo.
- **Conectividad limitada:** cada qubit se conecta solo con unos vecinos (topologías *Pegasus* y *Zephyr* en D-Wave). Eso facilita fabricar chips grandes.
- **Más tolerante al ruido:** aunque haya algo de ruido térmico, el sistema tiende a caer hacia el mínimo de energía.

> **Resumen:** el annealing sacrifica **versatilidad** a cambio de **escala** para especializarse en resolver problemas QUBO.

---

## 2.3 Principales fabricantes (datos a finales de 2025 – 2026)

> ⚠️ Este sector cambia cada pocos meses. Las cifras son orientativas: comprueba la web del fabricante antes de usarlas.

| Proveedor | Modelo | Familia / chip | Qubits (aprox.) | Tecnología | Uso principal |
|---|---|---|---|---|---|
| **IBM** | Puertas | Heron r2 · Nighthawk · Condor | 156 · 120 · 1.121 (demo de escala) | Superconductores | I+D, algoritmos generales, química |
| **Google** | Puertas | Willow | 105 | Superconductores | Investigación, corrección de errores |
| **Quantinuum** | Puertas | Helios (antes H2) | 98 (H2: 56) | Iones atrapados | Máxima fidelidad, qubits lógicos |
| **IonQ** | Puertas | Forte / Tempo | 36 – 64 (#AQ) | Iones atrapados | Aplicaciones comerciales, ML cuántico |
| **Rigetti** | Puertas | Ankaa-3 / Cepheus | 84 – 108 | Superconductores | I+D, algoritmos híbridos |
| **Pasqal** | Puertas / analógico | Átomos neutros | 100 – 1.000 átomos | Átomos neutros (láser) | Simulación de materiales |
| **D-Wave** | **Annealing** | Advantage · **Advantage2** | 5.000+ · 4.400+ | Superconductores | Optimización: logística, finanzas |
| **Fujitsu** | **Digital Annealer** | DA (4ª generación) | Hasta 100.000 bits *digitales* | CMOS (no cuántico) | Optimización masiva |

**Datos a destacar**

- **D-Wave Advantage2** (disponible desde mayo de 2025): más de 4.400 qubits y topología *Zephyr*, en la que **cada qubit se conecta con 20** (antes 15). Se usa a través del servicio en la nube **Leap**.
- **Fujitsu Digital Annealer**: no usa qubits sino **circuitos digitales** que imitan el annealing. Funciona **a temperatura ambiente** y todas sus variables están conectadas entre sí (**all-to-all**).
- **IBM en Euskadi:** en octubre de 2025 se inauguró en Donostia el **IBM Quantum System Two** del *IBM-Euskadi Quantum Computational Center*, con procesador **Heron de 156 qubits**; el primero de este tipo en Europa.

| ![Esquema del Digital Annealer de Fujitsu](../img/fujitsu-da-esquema.svg) | ![Chip D-Wave](../img/dwave-chip.jpg) |
|---|---|
| *Digital Annealer de Fujitsu: esquema propio* | *Procesador de D-Wave (Fuente: D-Wave)* |

---

## 2.4 Era NISQ: el estado real de la tecnología

Los ordenadores de puertas actuales pertenecen a la era **NISQ** (*Noisy Intermediate-Scale Quantum* = cuántico ruidoso de escala intermedia):

- **Ruido:** los qubits pierden su información muy rápido (decoherencia).
- **Escala:** 100–150 qubits es mucho, pero para romper claves o diseñar fármacos harán falta **miles o millones** de qubits con **corrección de errores**.

### Conceptos clave
| Concepto | Significado |
|---|---|
| **Qubit físico** | El qubit real del chip, con errores |
| **Qubit lógico** | Un qubit "fiable" construido con varios qubits físicos y corrección de errores |
| **Utilidad cuántica** | El ordenador cuántico da resultados fiables en problemas que un simulador clásico de fuerza bruta no puede abordar |
| **Ventaja cuántica** | El ordenador cuántico resuelve un problema **mejor, más rápido o más barato** que cualquier método clásico conocido |

IBM prevé las primeras ventajas cuánticas verificadas hacia **finales de 2026** y un ordenador **tolerante a fallos** (IBM Quantum Starling, 200 qubits lógicos) hacia **2029**.

### El ruido se acumula: la fidelidad

Cada puerta tiene una pequeña probabilidad de fallar (tabla de errores de la unidad 1). Una estimación sencilla de la probabilidad de que el circuito salga **sin ningún error** (**fidelidad**) es multiplicar (1 − error) de todas sus puertas:

```text
fidelidad ≈ (1 − error) ^ nº de puertas
```

| Circuito | Puertas de 2 qubits (error 0,4 %) | Fidelidad |
|---|---:|---:|
| Estado de Bell | 1 | 99,6 % |
| Max-Cut de 5 nodos | 42 | ≈ 84 % |
| Viajante de 5 ciudades | 496 | ≈ 14 % |

- **Cuanto más largo el circuito, peor:** los errores se acumulan.
- **Compara siempre con el ideal y con el azar.** Si el resultado real se parece al azar, el ruido ha borrado la señal.
- Para practicar sin gastar cuota existe el **simulador con ruido**: simula en el PC con los errores medidos en un chip real.

🧪 En la web hay un simulador para mover el número de puertas y el error y ver cómo cae la fidelidad.

---

## 2.5 El modo híbrido: cómo se usa hoy

Hoy no se espera que el ordenador cuántico lo haga todo. Se **reparte el trabajo**:

```text
 ┌──────────────────────┐   matriz QUBO    ┌─────────────────────┐
 │  CPU clásica         │ ───────────────▶ │  QPU / Annealer     │
 │  · lógica y datos    │                  │  · búsqueda masiva  │
 │  · restricciones     │ ◀─────────────── │    del mínimo       │
 │  · ajusta parámetros │   soluciones     └─────────────────────┘
 └──────────────────────┘   (se repite)
```

1. **CPU clásica:** prepara los datos, las restricciones y construye el modelo.
2. **QPU / Annealer:** recibe el QUBO y busca soluciones de mínima energía.
3. **Iteración:** la CPU analiza el resultado, ajusta y vuelve a preguntar.

En los ordenadores de puertas se usan algoritmos híbridos equivalentes:
- **QAOA** (*Quantum Approximate Optimization Algorithm*): optimización (rutas, logística, finanzas). Es "el QUBO de los ordenadores de puertas". El clásico elige dos ángulos, γ y β (las dos **ruedas de una radio**); el cuántico ejecuta el circuito y mide; se repite hasta que la respuesta buena «suena» más fuerte. Lo haremos en la unidad 10.
- **VQE** (*Variational Quantum Eigensolver*): química, energía de moléculas.

### ¿Hay aplicaciones reales?
Sí, con matices:
- **Logística y flotas:** pruebas de optimización de rutas de tráfico (p. ej. Volkswagen con D-Wave).
- **Finanzas:** selección de carteras con miles de activos y restricciones de riesgo.
- **Fármacos:** plegamiento de proteínas (un problema de energía mínima).

> Muchas veces la "ventaja" no es resolver algo imposible, sino encontrar una solución **un 1–2 % mejor** o más rápido. En industrias que mueven miles de millones, ese 1 % ya compensa.

### El ordenador cuántico NO siempre es mejor
- No todos los problemas se benefician.
- Para la mayoría de tareas, un ordenador normal es más práctico y barato.
- El reto es diseñar algoritmos que aprovechen **superposición + interferencia**.

---

## 2.6 Criptografía y computación cuántica

| Concepto | Qué es |
|---|---|
| **Amenaza** | El algoritmo de **Shor** podría romper RSA y la criptografía de clave pública actual cuando existan ordenadores cuánticos grandes y tolerantes a fallos (todavía no existen). |
| **QKD** (*Quantum Key Distribution*) | Hace el trabajo de **Diffie-Hellman** (acordar una clave) con fotones: protocolo **BB84**. Si alguien espía, el estado de los fotones cambia (teorema de no clonación) y se detecta. Seguridad basada en **leyes físicas**. Necesita hardware especial. |
| **PQC** (*Post-Quantum Cryptography*) | Algoritmos **clásicos** basados en problemas matemáticos que resisten a los ordenadores cuánticos (p. ej. retículos o *lattices*). **Se instala por software** en servidores y navegadores actuales. |

> 💡 Para un técnico ASIR, **PQC** es lo más cercano: ya se está desplegando en TLS, VPN y SSH.

### 2.6.1 QKD: acordar una clave con fotones

**Hoy**, cuando abres una web HTTPS, una VPN o una sesión SSH, los dos extremos acuerdan una clave secreta con **Diffie-Hellman** (DH o su versión con curvas elípticas, ECDH) sin enviarla nunca. Su seguridad es **matemática**: calcular la clave exigiría resolver un problema muy difícil… que el algoritmo de **Shor rompe**.

> ⚠️ **Guarda ahora, descifra después.** Un atacante puede grabar hoy el tráfico cifrado y descifrarlo dentro de unos años, cuando tenga un ordenador cuántico. Por eso el cambio corre prisa para los datos que deben seguir secretos mucho tiempo.

**QKD** hace el **mismo trabajo que Diffie-Hellman**, pero la seguridad la ponen las **leyes de la física**, que ningún ordenador puede romper:

- **Medir altera**: leer un fotón en la base equivocada lo cambia (colapso, unidad 1).
- **No se puede copiar** un qubit desconocido (teorema de no clonación): el espía no puede quedarse una copia y reenviar el original.

Resultado: si alguien escucha, **deja huella** en forma de errores, y la clave se tira.

| # | Protocolo BB84 (1984) |
|---|---|
| 1 | **Alice** envía fotones con bits al azar, cada uno en una base al azar: **+** (↑ = 0, → = 1) o **×** (↗ = 0, ↘ = 1). |
| 2 | **Bob** mide cada fotón en una base elegida al azar. |
| 3 | Por un canal público dicen **qué base** usaron (no el bit) y se quedan con los fotones en que coinciden: ≈ la mitad. Esa es la clave. |
| 4 | Comparan en público un trozo de la clave. Sin espía, coincide al 100 %. |
| 5 | Si **Eve** leyó y reenvió los fotones, se equivoca de base la mitad de las veces y aparece un **≈ 25 % de errores**: se detecta y la clave se descarta. |

🧪 **Animación:** [BB84: distribución cuántica de claves](https://jc-csl.github.io/animaciones-vr/animaciones/bb84-qkd/index.html) (envía fotones, activa a Eve y mira cómo suben los errores).

> **¿Sustituirá QKD a Diffie-Hellman?** En enlaces **críticos** (bancos, gobiernos, centros de datos unidos por fibra o por satélite) ya se usa para eso. Pero necesita **hardware especial**, fibra dedicada (unos 100 km por tramo) y un canal clásico autenticado. Para Internet en general, el sustituto de Diffie-Hellman será la **criptografía post-cuántica**.

### 2.6.2 Criptografía post-cuántica (PQC): el cambio que ya ha empezado

Algoritmos **clásicos**, basados en problemas matemáticos que tampoco sabe resolver un ordenador cuántico (por ejemplo, **retículos**). Se instalan **por software**: no hace falta ningún hardware cuántico.

| Para qué | Hoy | ¿Lo rompe un ordenador cuántico? | Sustituto (estándares NIST, 2024) |
|---|---|---|---|
| Acordar la clave de sesión | Diffie-Hellman, ECDH (X25519), RSA | **Sí** (Shor) | **ML-KEM** (antes Kyber) · FIPS 203 |
| Firma digital y certificados | RSA, ECDSA | **Sí** (Shor) | **ML-DSA** (Dilithium) · FIPS 204 · **SLH-DSA** (SPHINCS+) · FIPS 205 |
| Cifrar los datos | AES | Lo **debilita** (Grover) | **AES-256**: basta con usar claves largas |
| Resúmenes (hash) | SHA-2 | Lo **debilita** (Grover) | SHA-256 / SHA-384 siguen sirviendo |

**Ya está en tu equipo.** Chrome, Firefox y Cloudflare negocian TLS en **modo híbrido** (X25519 + ML-KEM): si uno de los dos falla, el otro sigue protegiendo. OpenSSH 10 usa por defecto `mlkem768x25519-sha256`. Compruébalo:

```bash
ssh -Q kex | grep mlkem          # OpenSSH 9.9 o posterior
openssl list -kem-algorithms     # OpenSSL 3.5 o posterior
```

| | QKD | PQC |
|---|---|---|
| Seguridad basada en | Física | Matemáticas |
| Necesita | Fotones, fibra o satélite | Una actualización de software |
| Alcance | Enlaces punto a punto | Toda Internet |
| Coste | Alto | Bajo |
| Quién | Enlaces críticos | Todos |

> 💡 **Para un técnico ASIR.** Hacer **inventario** de dónde se usa RSA, DH y ECC (certificados, VPN, SSH, firmas), actualizar a versiones con PQC y diseñar con **cripto-agilidad** (poder cambiar de algoritmo sin rehacer el sistema). El NIST propone retirar RSA y las curvas elípticas entre **2030 y 2035**.

### 2.6.3 Noticia: ¿puede la IA romper la criptografía post-cuántica? (diciembre de 2026)

**Qué pasó.** El 1 de diciembre de 2026 Anthropic publicó **cuatro artículos teóricos**: un modelo Claude todavía no publicado encontró una forma **nueva** de atacar las matemáticas de los **retículos estructurados**, en las que se basan **ML-KEM** y **ML-DSA**.

| Lo que **no** significa | Lo que **sí** significa |
|---|---|
| No se ha roto **ninguna clave**. | Es la primera vez que una IA aporta **criptoanálisis nuevo** contra estos estándares. |
| El ataque necesitaría un **ordenador cuántico grande** y es muchísimo más lento que los ataques ya conocidos. | Baja la **confianza a largo plazo** en los retículos: es una señal de que se podrían encontrar debilidades. |
| Hoy no tiene consecuencias prácticas, según la propia Anthropic. | La IA acelera la investigación de **atacantes y defensores**. |

> **Analogía.** En una presa recién construida se descubre una grieta microscópica. No se va a romper mañana, pero los ingenieros la vigilan y preparan un plan B.

**¿Por qué se asustaron los mercados?** La noche antes circuló un rumor en X, repetido por Elon Musk, de que un laboratorio de IA «había roto RSA-2048». Era **falso**, pero la banca, el comercio electrónico, las criptomonedas y las actualizaciones de software dependen del cifrado. Si el cifrado cae, cae la confianza. Por eso los inversores corrieron hacia las empresas que venden seguridad: Palo Alto Networks subió un 10 % y Cloudflare un 12 % en un día. También se movieron las empresas cuánticas y la propia Anthropic. Cuando cunde el miedo, los precios suben y bajan mucho en pocos días.

**Qué se recomienda: seguir migrando.** RSA y las curvas elípticas caen con **mucho menos** que este ataque, así que quedarse en ellos es peor. La NSA pidió actualizar «con urgencia». Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI y Oracle apoyaron **acelerar** el paso a los estándares del NIST.

**La lección para ASIR: no poner todos los huevos en la misma cesta.**
- **Híbrido**: X25519 + ML-KEM. Si cae uno, protege el otro.
- Mezclar **matemáticas distintas**: firmas basadas en *hash* (SLH-DSA) junto a ML-DSA.
- **Cripto-agilidad**: poder cambiar de algoritmo sin rehacer el sistema.

*Fuentes (diciembre de 2026): [Fortune](https://fortune.com/2026/12/01/elon-musk-rsa-encryption-rumor-anthropic-claude-post-quantum-lattice-cryptography/) · [Malwarebytes](https://www.malwarebytes.com/blog/ai/2026/12/can-ai-break-post-quantum-encryption-heres-what-anthropic-found) · [CNBC](https://www.cnbc.com/2026/12/03/tech-microsoft-anthropic-quantum-crypto-nsa-warning.html) · [Bloomberg Línea](https://www.bloomberglinea.com/tecnologia/anthropic-detecta-fallos-en-sistemas-de-cifrado-pero-descarta-una-amenaza-inmediata/). Las cifras de bolsa varían entre fuentes.*


---

## 2.7 Retos para que los ordenadores cuánticos sean útiles

1. **Más qubits por procesador** (escalar el chip).
2. **Hardware más pequeño y eficiente** (refrigeración, electrónica, consumo).
3. **Corrección de errores** (convertir qubits físicos en lógicos fiables).
4. **Nuevos algoritmos** que demuestren ventaja frente a lo clásico.
5. **Software y middleware** estable (SDK como Qiskit, Ocean, DADK).
6. **Integración con supercomputación** (HPC + QPU trabajando juntos).

---

## 2.8 Entornos de desarrollo (SDK)

| Fabricante | SDK | Modelo | Lenguaje |
|---|---|---|---|
| IBM | **Qiskit** | Puertas | Python |
| Microsoft | **Azure Quantum / QDK (Q#)** | Puertas / híbrido | Q#, Python |
| Google | **Cirq** | Puertas | Python |
| D-Wave | **Ocean SDK** (dimod, dwave-samplers, dwave-system) | Annealing / híbrido | Python |
| Fujitsu | **DADK** (Digital Annealer Development Kit) | Digital Annealer | Python |

En este módulo usamos **D-Wave Ocean (dimod)** para aprender a escribir el QUBO (software libre, se instala con `pip`) y **Qiskit** para llevarlo a un ordenador de IBM. De **DADK** (Fujitsu) solo leemos código: no es pública.

![El mismo QUBO en D-Wave y en Fujitsu](../img/dwave-vs-fujitsu-flujo.svg)

---

## 2.9 Las tres máquinas del curso, cara a cara

| | **D-Wave Advantage / Advantage2** | **Fujitsu Digital Annealer** | **IBM Quantum System Two (Heron)** |
|---|---|---|---|
| Familia | Annealer **cuántico** | Annealer **digital**, inspirado en la cuántica | Ordenador cuántico **universal de puertas** |
| ¿Es cuántico? | Sí | **No**: chip clásico (CMOS) que imita el annealing | Sí |
| Unidad de cálculo | Qubit superconductor (5.000+ · 4.400+) | Bit digital (decenas de miles) | Qubit superconductor (156 en Heron r2) |
| Conectividad | Limitada (15–20 vecinos): el problema se «incrusta» con cadenas de qubits | **Todos con todos** | Limitada (2–3 vecinos): el compilador añade puertas SWAP |
| Temperatura | ≈ 15 mK (criostato) | Ambiente | ≈ 15 mK (criostato) |
| Idioma nativo | Ising (h, J) | QUBO | Circuitos de puertas (Pauli) |
| Para qué sirve | Optimización | Optimización | **Cualquier algoritmo**: QAOA, química, Grover, Shor… |
| Principal problema | Ruido, cadenas rotas | Precisión de los coeficientes | **Ruido y decoherencia**: cuantas más puertas, más error |
| Acceso | Nube (Leap) | Nube o clúster | Nube IBM Quantum Platform |
| ¿Ejecución real gratis? | ✗ Solo simulación | ✗ Contrato o acceso institucional | ✅ Plan Open de cada alumno |
| ¿Software público? | ✅ Ocean | ✗ DADK tiene licencia de Fujitsu | ✅ Qiskit |
| **En este curso** | ▶ Simulación: base para aprender QUBO | 📖 Solo explicación | ▶ Simulación + ▶ **real**: eje de las prácticas |

> **¿Por qué las prácticas se centran en IBM?** Es la única de las tres que permite una **ejecución real gratuita**. D-Wave se usa en simulación para aprender a formular el QUBO (librería libre y muy clara), Fujitsu se explica sin instalar nada, e IBM lleva el mismo QUBO hasta un ordenador cuántico real.

---

### Fuentes
- [IBM — ¿Qué es la computación cuántica?](https://www.ibm.com/es-es/think/topics/quantum-computing)
- [D-Wave — Advantage2 disponible (mayo 2025)](https://www.businesswire.com/news/home/20250520948155/en/)
- [D-Wave — Topología Zephyr](https://support.dwavesys.com/hc/en-us/articles/32105885880087-D-Wave-s-Advantage2-Quantum-Computer-Now-Generally-Available)
- [Fujitsu — Digital Annealer](https://www.fujitsu.com/es/services/business-services/digital-annealer/what-is-digital-annealer)
- [IBM — Nighthawk (nov 2025)](https://www.constellationr.com/insights/news/ibm-launches-ibm-quantum-nighthawk-processor)
