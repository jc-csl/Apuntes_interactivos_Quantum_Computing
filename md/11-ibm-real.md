# 11 · IBM.Runtime · Un ordenador cuántico real de IBM (ejecución real)

> **Objetivo de la unidad:** usar IBM Quantum como un servicio en la nube. Para un técnico de sistemas casi todo resulta familiar: cuenta, instancia, clave de API, colas y facturación por uso.
>
> 🧪 **Simulador en la web (11.4):** calculadora de cuota del plan Open.

---

## 11.1 IBM Quantum como servicio cloud

| Concepto IBM | Qué es | Equivalente que ya conoces |
|---|---|---|
| **IBMid** | Tu usuario en IBM Cloud | Cuenta de un proveedor cloud |
| **Instancia** | Contenedor de recursos con un plan, una cuota y una región | Suscripción o proyecto |
| **Plan Open** | Plan gratuito con una cuota mensual de tiempo de QPU (del orden de 10 minutos) | Capa gratuita (*free tier*) |
| **CRN** | Identificador único de tu instancia (`crn:v1:bluemix:…`) | ARN de AWS, ID de suscripción |
| **API key** | Clave secreta para que un programa actúe en tu nombre | Token de API, clave de acceso |
| **QPU / backend** | El ordenador cuántico concreto (ibm_fez, ibm_kingston…) | El servidor destino |
| **Job y cola** | Un envío de circuitos; espera su turno. La espera no se cobra | Un trabajo de Slurm (unidad 7) o de impresión |
| **Sampler** | Mide un circuito y devuelve cuántas veces salió cada cadena | Una llamada a la API |

```text
.env (API key + CRN) ──► conectar ──► elegir QPU (la menos ocupada) ──► transpilar para ese chip
   ──► enviar el job (Sampler) ──► esperar en cola ──► ejecutar (se cobra) ──► recibir los conteos
```

---

## 11.2 Cuenta, API key y CRN

1. Crea tu cuenta **IBMid** y entra en [quantum.cloud.ibm.com](https://quantum.cloud.ibm.com). Crea una **instancia** con el plan **Open** (gratuito).
2. Crea una **API key** en IBM Cloud → *Claves de API*. Se muestra **una sola vez**: cópiala.
3. Copia el **CRN** de tu instancia en *Instances* con el botón *Copy CRN*.
4. En la carpeta raíz del proyecto, crea `.env` a partir de la plantilla y pega tus dos valores:

```powershell
Copy-Item .env.example .env        # Linux: cp .env.example .env
# contenido de .env (una línea cada uno, sin espacios ni comillas)
IBM_QUANTUM_API_KEY=tu_clave
IBM_QUANTUM_CRN=crn:v1:bluemix:public:quantum-computing:...
```

> ⚠️ **La API key es una contraseña.** Quien la tenga puede gastar tu cuota. `.gitignore` evita que `.env` se suba a GitHub, pero no lo cifra: no lo compartas ni lo pegues en un chat. Si se expone, revócala y crea otra.

![Claves de API en IBM Cloud](../practicas/ibm/imagenes/guia_claves_api_ibm.png)

![Copiar el CRN de la instancia](../practicas/ibm/imagenes/guia_crn_ibm.png)

---

## 11.3 Transpilar: del circuito al chip

El chip Heron solo sabe hacer unas pocas **puertas nativas** (CZ, RZ, SX, X) y solo entre **qubits vecinos**: cada qubit está unido a 2 o 3 (red *heavy-hex*). Antes de enviar, Qiskit **transpila** el circuito:

1. Cambia cada puerta por puertas nativas (una RZZ se convierte en 2 CZ y unos giros).
2. Coloca los qubits lógicos sobre qubits físicos del chip.
3. Si dos qubits que deben interactuar no son vecinos, añade **SWAP** (intercambios), y cada SWAP son 3 CZ más.

> **Como un compilador.** El código fuente (circuito lógico) se traduce al juego de instrucciones de una CPU concreta (el chip). El resultado es más largo, y cada puerta de más es una ocasión de error (simulador de fidelidad, unidad 2).

🧪 **Simulador en la web (11.3):** [SWAP animado](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s11-3). Elige dos qubits en una fila de 5 y mira cómo el transpilador los acerca: entre q0 y q4 hacen falta 3 SWAP, es decir, 3 × 3 + 2 = **11 CZ** en lugar de 2.

| Circuito | Puertas de 2 qubits lógicas | En el chip (FakeFez) |
|---|---|---|
| A/B · 2 qubits | 1 RZZ | 3 |
| Max-Cut red5 · 5 qubits | 6 RZZ | 19 |
| TSP 5 ciudades · 16 qubits | muchas | 496: el ruido borra la señal |

---

## 11.4 Cola y cuota: ¿cuánto gasta una ejecución?

Aproximación para un chip Heron: **unos 2 s fijos por trabajo + 0,3 ms por shot**. Un trabajo de 4.000 shots gasta ≈ 3,2 s; con 10 minutos al mes caben unos 187. El valor real facturado queda en `equipo_cuantico.txt`; consulta tu cuota en la plataforma.

> **Lo que no se cobra:** el tiempo en cola, la transpilación y todo lo que se hace en el simulador. Cancelar un trabajo en cola no cuesta nada. **Ctrl+C no cancela** el trabajo en IBM.

![Compute resources: QPU accesibles y su cola](../practicas/ibm/imagenes/colas_qpu_ibm.png)

**Antes de enviar a un equipo real**
- [ ] El mismo ejercicio funciona en `simulador`.
- [ ] Lo has probado en `simulador_ruido`.
- [ ] Circuito corto: 1 capa y pocos qubits.
- [ ] Shots razonables: entre 1.000 y 20.000.
- [ ] `CONFIRMAR_ENVIO = True`: el script pregunta antes de gastar.

---

## 11.5 Ejecución real paso a paso

| Paso | Comando (desde la carpeta raíz) | Cuota |
|---|---|---|
| 1. Comprobar la conexión y ver las colas | `.\.venv\Scripts\python.exe practicas\ibm\comun\comprobar_conexion.py` | 0 s |
| 2. Bell real (práctica 5) | `.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --ibm` | ≈ 2-5 s |
| 3. A/B real (práctica 1) | `.\.venv\Scripts\python.exe practicas\ibm\beneficio_qaoa\beneficio_qaoa.py --ibm` | ≈ 2-3 s |
| 4. Max-Cut real (práctica 6, unidad 12) | `.\.venv\Scripts\python.exe practicas\ibm\maxcut\maxcut_qaoa.py --ibm` | ≈ 3-5 s |
| 5. Comparar | Ideal · con ruido · real, en la tabla de la unidad 12 | — |

**Qué queda guardado:** `ejecuciones/real_quantum/AAAA-MM-DD_HH-MM-SS_<equipo>_…/` con `resumen.md`, `salida.txt`, `variables_utilizadas.txt` (para repetir con `--config`) y `equipo_cuantico.txt`: equipo, qubits físicos usados, errores medianos, ID del trabajo, tiempo en cola y tiempo cuántico facturado.

| Problema | Solución |
|---|---|
| Error de autenticación | Revisa `.env`: la clave entera y el CRN completo. |
| «No se puede usar 'nombre'» | Tu instancia no tiene ese equipo: elige uno de la lista. |
| El trabajo no empieza | Está en cola: consulta su ID en la plataforma. |
| Real mucho peor que simulado | Es el ruido: menos capas o menos qubits. |
