# 9 · IBM.Qiskit · Puertas y el circuito de Bell (simulación y real)

> **Objetivo de la unidad:** un programa cuántico es un **circuito**: una línea por qubit y puertas de izquierda a derecha, como una partitura. Aquí construimos el primero y lo ejecutamos en IBM.
>
> 🧪 **Simulador en la web (9.2):** monta un circuito de 2 qubits con hasta 6 puertas y mira las amplitudes, las probabilidades y 1000 shots.

---

## 9.1 Las puertas que vamos a usar

```text
q0: ──H──■──M──      H: pone q0 en superposición
         │           ■─⊕: CNOT, conecta q0 con q1
q1: ─────⊕──M──      M: medida (la moneda cae)
```

| Puerta | Qubits | Qué hace (intuición) |
|---|---|---|
| **X** | 1 | La NOT de siempre: cambia 0 ↔ 1. |
| **H** (Hadamard) | 1 | «Lanza la moneda»: 50 % 0 y 50 % 1. Aplicada dos veces, deshace la moneda (interferencia). |
| **Z** | 1 | Cambia el signo (la fase) del 1. No se ve al medir… hasta que interfiere. |
| **RX(θ) · RZ(θ)** | 1 | Giran el qubit un ángulo θ en la esfera de Bloch. RX(π) = X. |
| **CNOT** (CX) | 2 | NOT controlada: si el primer qubit es 1, invierte el segundo. |
| **CZ** | 2 | Cambia el signo si los dos son 1. Es la puerta de 2 qubits que el chip de IBM hace directamente. |
| **RZZ(θ)** | 2 | Marca con una fase si dos qubits son iguales o distintos: la puerta de coste de QAOA. |

- Las de **2 qubits** son las importantes: crean las relaciones entre qubits (entrelazamiento) y son también las que más fallan en el hardware real (≈ 0,4 % cada una, unidad 2).
- **Míralas girar:** cada puerta de 1 qubit es un giro en la esfera de Bloch. 🧪 [Animación: qubit en la esfera de Bloch](https://jc-csl.github.io/animaciones-vr/animaciones/esfera-bloch/index.html)
- **Como un compilador:** el chip solo sabe hacer unas pocas puertas «nativas» (en IBM Heron: CZ, RZ, SX y X). Qiskit traduce el resto antes de enviar el circuito (unidad 11).

---

## 9.2 Simulador de circuitos (en la web)

Elige una puerta en cada paso, de izquierda a derecha, o carga un ejemplo (Superposición, Bell, Bell «opuesto», H·H, H·Z·H).

1. Consigue que salga **siempre** `11`. ¿Cuántas puertas necesitas?
2. Carga *H·H*: dos «monedas» seguidas devuelven el 0 con certeza. Es **interferencia**: los caminos hacia el 1 se cancelan.
3. Carga *H·Z·H*: la Z no se ve al medir, pero cambia el resultado. Una **fase** invisible decide qué sale: así trabaja QAOA.

---

## 9.3 El estado de Bell, paso a paso

| Paso | Estado (q1 q0) | Qué ha pasado |
|---|---|---|
| Inicio | \|00⟩ | Los dos qubits en 0. |
| H en q0 | (\|00⟩ + \|01⟩)/√2 | q0 es una moneda girando; q1 sigue en 0. |
| CNOT | (\|00⟩ + \|11⟩)/√2 | Si q0 es 1, q1 también: quedan **entrelazados**. |
| Medir | `00` o `11` | 50 % cada uno; nunca `01` ni `10`. |

> **Dos monedas que caen siempre iguales.** Cada qubit por separado sale al azar, pero al compararlos coinciden siempre. Eso es el entrelazamiento (unidad 1). 🧪 [Animación: mide un qubit y el otro colapsa](https://jc-csl.github.io/animaciones-vr/animaciones/entrelazamiento-cuantico/index.html)

![Circuito de Bell](../practicas/ibm/imagenes/circuito_bell.svg)

Resultado real en **ibm_marrakesh** (5.000 shots, con mitigación de errores). Los valores esperados resumen las correlaciones: ZZ = +1 significa «siempre iguales».

| Observable | Ideal | Real |
|---|---|---|
| ZI, IZ (cada qubit solo) | 0 | −0,04 · −0,03 |
| ZZ (¿iguales en 0/1?) | +1 | +0,98 |
| XX (¿iguales en la otra base?) | +1 | +1,05 |

Un valor por encima de 1 es posible tras la mitigación de errores: es una estimación, no una medida directa.

---

## 9.3b Simulador: ruido en Bell (en la web)

[¿De dónde salen los 01 y 10 del ordenador real?](https://jc-csl.github.io/Apuntes_interactivos_Quantum_Computing/#s9-3b) Tres deslizadores: error por puerta de 2 qubits (≈ 0,4 % en un Heron), número de puertas y error de lectura (≈ 1 %). Con los valores típicos salen 01 o 10 ≈ 2 % de las veces y ZZ ≈ 0,96; el ibm_marrakesh dio +0,98 gracias a la **mitigación de errores**. Con 30 puertas se ve cómo el ruido borra el entrelazamiento.

---

## 9.4 Práctica 5 · Bell en simulación y en un ordenador real

Script: [practicas/ibm/hello_world/hello_world.py](../practicas/ibm/hello_world/hello_world.py). Desde la carpeta raíz del proyecto:

```powershell
# 1. Simulador ideal (gratis)
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py
# 2. Simulador con el ruido de un chip real (gratis)
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --modo simulador_ruido
# 3. Ordenador cuántico REAL (gasta ≈ 2-5 s de cuota; unidad 11)
.\.venv\Scripts\python.exe practicas\ibm\hello_world\hello_world.py --ibm
```

Cada ejecución crea una carpeta en `ejecuciones/` con `resumen.md`, `salida.txt`, los gráficos y, si se usa un equipo, `equipo_cuantico.txt`. También hay un notebook, siempre en simulación: `hello-world.ipynb` (y `estado_ghz.ipynb` con 3 o más qubits).

| Entrega | Qué comprobar |
|---|---|
| 1. Ideal | `00` y `11` ≈ 50 %; `01` y `10` = 0. |
| 2. Con ruido | Aparecen algunos `01` y `10`: ¿qué porcentaje? |
| 3. Real | Equipo, ID del trabajo, tiempo en cola y tiempo cuántico facturado (`equipo_cuantico.txt`). |
| 4. Conclusión | ¿Cuánto se parece el real al ideal? ¿De dónde vienen los `01` y `10`? |

> ⚠️ Antes del paso 3 hace falta la cuenta de IBM y el archivo `.env` con tu API key y tu CRN (unidad 11). El script pide confirmación antes de gastar cuota.
